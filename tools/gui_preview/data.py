"""Works out "[...]" expressions from the values in the --data file.

What the file does not say is looked at four ways: plain functions (And, Not, EqualTo_int32, ...) are computed;
interface variables, script values and script variables that are not listed count as "not set"; the game's own interface
stands as in normal play; everything else is UNKNOWN. A caller decides what UNKNOWN means for its property (visible:
yes) and reports it once.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable


class _Unknown:
	def __repr__(self) -> str:
		return "UNKNOWN"

	def __bool__(self) -> bool:
		raise TypeError("UNKNOWN has no truth value: handle it first")


UNKNOWN: Any = _Unknown()

# The interface defines vanilla .gui files ask for (common/defines/00_interfaces.txt)
_DEFINES = {"LENS_TOOLBAR_MARGIN_LEFT": 53, "SCROLLBAR_WIDTH": 8, "LENS_TOOLBAR_MARGIN_RIGHT": 45}

_LITERAL = re.compile(r"^\((\w+)\)(.*)$", re.S)
_COMPARISONS: dict[str, Callable[[Any, Any], bool]] = {
	"EqualTo": lambda a, b: a == b,
	"NotEqualTo": lambda a, b: a != b,
	"GreaterThan": lambda a, b: a > b,
	"LessThan": lambda a, b: a < b,
	"GreaterThanOrEqualTo": lambda a, b: a >= b,
	"LessThanOrEqualTo": lambda a, b: a <= b,
}
_ARITHMETIC: dict[str, Callable[..., Any]] = {
	"Add": lambda a, b: a + b,
	"Subtract": lambda a, b: a - b,
	"Multiply": lambda a, b: a * b,
	"Divide": lambda a, b: a / b if b else 0,
	"Min": min,
	"Max": max,
	"Negate": lambda a: -a,
	"Abs": abs,
}
_LIST_PARTS: dict[str, Callable[..., list[Any]]] = {
	"DataModelFirst": lambda items, count: items[:count],
	"DataModelLast": lambda items, count: items[-count:],
	"DataModelSkipFirst": lambda items, count: items[count:],
	"DataModelSubSpan": lambda items, start, count: items[start : start + count],
}
_OBJECT_KINDS = {"Country", "State", "StateRegion", "StrategicRegion", "War", "Character", "JournalEntry"}
_CONVERSIONS = {
	"FixedPointToFloat", "IntToFixedPoint", "IntToFloat", "FloatToFixedPoint", "FloatToInt", "IntToUnsigned",
	"IntToUint32", "Uint32ToInt", "UnsignedToInt",
}  # fmt: skip


# --- reading an expression ------------------------------------------------------------------------------------


@dataclass
class Literal:
	value: Any
	source: str


@dataclass
class Chain:
	"""A.B('x').C as a list of (name, arguments); arguments is None without brackets."""

	calls: list[tuple[str, list[Literal | Chain] | None]]
	source: str = ""

	def source_text(self) -> str:
		return ".".join(
			name if args is None else f"{name}({','.join(arg.source for arg in args)})" for name, args in self.calls
		)


class _ExpressionReader:
	def __init__(self, text: str):
		self.text = text
		self.at = 0

	def _skip_space(self) -> None:
		while self.at < len(self.text) and self.text[self.at].isspace():
			self.at += 1

	def _peek(self) -> str:
		self._skip_space()
		return self.text[self.at] if self.at < len(self.text) else ""

	def item(self) -> Literal | Chain:
		if self._peek() == "'":
			end = self.text.find("'", self.at + 1)
			end = len(self.text) if end < 0 else end
			raw = self.text[self.at + 1 : end]
			self.at = end + 1
			return Literal(parse_literal(raw), f"'{raw}'")
		return self.chain()

	def chain(self) -> Chain:
		calls = []
		while True:
			self._skip_space()
			start = self.at
			while self.at < len(self.text) and self.text[self.at] not in "().,'|" and not self.text[self.at].isspace():
				self.at += 1
			name, arguments = self.text[start : self.at], None
			if self._peek() == "(":
				self.at += 1
				arguments = []
				while self._peek() not in (")", ""):
					before = self.at
					arguments.append(self.item())
					if self._peek() == ",":
						self.at += 1
					if self.at == before:  # nothing readable here, do not loop for ever
						self.at += 1
				self.at += 1
			calls.append((name, arguments))
			if self._peek() != ".":
				break
			self.at += 1
		chain = Chain(calls)
		chain.source = chain.source_text()
		return chain


def parse_literal(raw: str) -> Any:
	"""'(int32)3' -> 3, '(CFixedPoint)0.5' -> 0.5, '(CVector4f){1 0 0 1}' -> [1, 0, 0, 1], 'text' -> 'text'."""
	match = _LITERAL.match(raw.strip())
	if not match:
		return raw
	kind, rest = match.group(1), match.group(2).strip()
	if kind.startswith("CVector"):
		return [float(number) for number in re.findall(r"-?\d+(?:\.\d+)?", rest)]
	if kind == "bool":
		return rest in ("yes", "true", "1")
	try:
		number = float(rest)
	except ValueError:
		return rest
	return int(number) if number.is_integer() else number


def split_expression(text: str) -> tuple[str, str]:
	"""Separate "[Value|0+]" into the expression and its number format."""
	inside = text.strip()
	if inside.startswith("[") and inside.endswith("]"):
		inside = inside[1:-1]
	depth, quoted, cut = 0, False, None
	for index, sign in enumerate(inside):
		if sign == "'":
			quoted = not quoted
		elif quoted:
			continue
		elif sign == "(":
			depth += 1
		elif sign == ")":
			depth -= 1
		elif sign == "|" and depth == 0:
			cut = index
			break
	return (inside, "") if cut is None else (inside[:cut], inside[cut + 1 :])


# --- the data file --------------------------------------------------------------------------------------------


def _is_object(value: Any) -> bool:
	return isinstance(value, str) and value.startswith("@") and len(value) > 1


def _as_value(value: Any) -> Any:
	if isinstance(value, str) and value in ("yes", "no"):
		return value == "yes"
	return value


class _Table:
	"""Values by expression. Keys match exactly (spaces do not count) or as a regular expression."""

	def __init__(self, raw: dict[str, Any]):
		self.exact: dict[str, Any] = {}
		self.patterns: list[tuple[re.Pattern[str], Any]] = []
		for key, value in raw.items():
			plain = split_expression(key)[0]
			self.exact[_ExpressionReader(plain).item().source] = value
			self.exact.setdefault(plain, value)
			if re.search(r"\.\*|\.\+|\\|\[|\^|\$|\|", key):
				try:
					self.patterns.append((re.compile(key), value))
				except re.error:
					pass

	def find(self, source: str) -> Any:
		if source in self.exact:
			return _as_value(self.exact[source])
		for pattern, value in self.patterns:
			if pattern.fullmatch(source):
				return _as_value(value)
		return UNKNOWN


# The interface in normal play: nothing open on top, the first tab chosen. Were all of this true like other unknown
# conditions, templates such as hud_visibility and fullscreen_hide would hide every part of the game's own interface.
_NORMAL_PLAY = _Table(
	{
		"IsInGame": True,
		"GetMetaPlayer.GetPlayedOrObservedCountry.IsValid": True,
		"GetMetaPlayer.IsObserver": False,
		"IsPauseMenuShown": False,
		"IsGameOverScreenShown": False,
		"IsSaving": False,
		"InDebugMode": False,
		r"Game(IsMultiplayer|HasMultiplePlayers)": False,
		r"InformationPanelBar\.IsPanelOpen\(.*\)": False,
		r"LensToolbar\.IsLensOpen\(.*\)": False,
		r"LensToolbar\.IsAnyLensOpen|MapListPanelManager\.IsVisible": False,
		r"IsMapMode(Index)?Selected\(.*\)": False,
		"InformationPanel.IsTabSelected('default')": True,
		r"InformationPanel\.IsTabSelected\(.*\)": False,
	}
)


@dataclass
class Report:
	"""Everything the user should hear about, each line once, in the order it came up."""

	lines: dict[str, list[str]] = field(default_factory=dict)

	def add(self, topic: str, text: str) -> None:
		entries = self.lines.setdefault(topic, [])
		if text not in entries:
			entries.append(text)


class Scope:
	"""One place to look values up: the whole data file, or one item of a list on top of its parent."""

	screen = (1920, 1080)  # the same for every scope of a drawing; render.py sets it

	def __init__(self, raw: dict[str, Any], parent: Scope | None, report: Report):
		self.parent = parent
		self.report = report
		self.values = _Table(raw.get("values", {}))
		self.lists = _Table(raw.get("lists", {}))
		self.vars: dict[str, Any] = raw.get("vars", {})
		self.scripted: dict[str, Any] = raw.get("scripted", {})
		self.flags: dict[str, Any] = raw.get("flags", {})
		self.objects: dict[str, Any] = raw.get("objects", {})
		self.is_object = "object" in raw
		self.default_visible = raw.get("default_visible", parent.default_visible if parent else True)
		self.guessed_lists = parent.guessed_lists + 1 if parent else 0

	@staticmethod
	def from_file(path: Path | None, report: Report) -> Scope:
		try:
			raw = json.loads(path.read_text(encoding="utf-8-sig")) if path else {}
		except json.JSONDecodeError as error:
			raise SystemExit(f"{path}: {error}") from None
		return Scope(raw, None, report)

	def for_item(self, raw: Any, index: int) -> Scope:
		"""The scope of one list item. An item is {"values": ...} or, shorter, just the values, or "@name", an object."""
		if _is_object(raw):
			return self.for_object(raw, {"PdxGuiWidget.GetIndexInDataModel": index, "Scope": raw})
		if not isinstance(raw, dict):
			raw = {}
		elif not {"values", "vars", "scripted", "lists", "flags"} & raw.keys():
			raw = {"values": raw}
		values = {"PdxGuiWidget.GetIndexInDataModel": index, **raw.get("values", {})}
		return Scope({**raw, "values": values}, self, self.report)

	def for_object(self, name: str, more: dict[str, Any] | None = None) -> Scope:
		"""The scope inside a widget whose datacontext is the object "@name" of the data file."""
		values = {**self._find_plain("objects", name[1:]), **(more or {})}
		kind = next((key.split(".")[0] for key in values if re.match(r"[A-Z]\w*\.", key)), "Country")
		values |= {f"{kind}.Self": name, f"{kind}.AccessSelf": name, f"{kind}.IsValid": True, "object kind": kind}
		return Scope({"values": values, "object": name}, self, self.report)

	def with_context(self, expression: str) -> Scope:
		"""The scope below `datacontext = "[expression]"`."""
		found = self.evaluate(expression)
		if not _is_object(found):
			return self
		scope = self.for_object(found)
		first, *rest = _ExpressionReader(split_expression(expression)[0]).item().calls
		if first[0] == scope.values.find("object kind") and any(name not in ("Self", "AccessSelf") for name, _ in rest):
			self.report.add("a datacontext that begins with its own kind of object is empty in the game", expression)
		return scope

	def _variable(self, name: str, kind: str = "") -> Any:
		"""A script variable. One of an object is never looked for in the object around it, unless the expression asks
		for another kind of object: State.MakeScope.Var('x') inside a country that stands inside a state."""
		scope: Scope = self
		while scope.parent:
			other = scope.is_object and kind in _OBJECT_KINDS and scope.values.find("object kind") not in (kind, UNKNOWN)
			found = UNKNOWN if other else scope.values.find(name)
			if found is not UNKNOWN:
				return found
			scope = scope.root if scope.is_object and not other else scope.parent
		return scope.values.find(name)

	@property
	def root(self) -> Scope:
		return self.parent.root if self.parent else self

	def _find(self, table: str, source: str) -> Any:
		scope: Scope | None = self
		while scope:
			found = getattr(scope, table).find(source)
			if found is not UNKNOWN:
				return found
			scope = scope.parent
		return UNKNOWN

	def _find_plain(self, table: str, key: str) -> Any:
		scope: Scope | None = self
		while scope:
			entries = getattr(scope, table)
			if key in entries:
				return _as_value(entries[key])
			scope = scope.parent
		return UNKNOWN

	# --- evaluation

	def evaluate(self, expression: str) -> Any:
		"""The value of "[...]", or UNKNOWN. The number format after | is left out."""
		return self._item(_ExpressionReader(split_expression(expression)[0]).item())

	def _item(self, item: Literal | Chain) -> Any:
		if isinstance(item, Literal):
			return item.value
		found = self._find("values", item.source)
		if found is UNKNOWN:
			found = _NORMAL_PLAY.find(item.source)
		if found is not UNKNOWN:
			return self.evaluate(found) if isinstance(found, str) and found.startswith("[") else found
		calls = item.calls
		last_name, last_arguments = calls[-1]
		for cut in range(len(calls) - 1, 0, -1):
			start = Chain(calls[:cut]).source_text()
			found = self._find("values", start)
			if _is_object(found):
				return self._inside(found, calls[cut:])

		if calls[0][0] == "GetVariableSystem" and len(calls) > 1:
			return self._interface_variable(calls[1][0], calls[1][1] or [])
		if calls[0][0] == "GetScriptedGui" and len(calls) > 1 and calls[0][1]:
			return self._scripted_gui(self._item(calls[0][1][0]), last_name)
		if last_name == "ScriptValue" and last_arguments:
			return self._find("values", str(self._item(last_arguments[0])))
		for position, (name, arguments) in enumerate(calls):
			if name in ("Var", "GetVariable", "GetGlobalVariable") and arguments:
				value = self._variable(str(self._item(arguments[0])), calls[0][0])
				after = calls[position + 1 :]
				if after and after[0][0] == "IsSet":
					return value is not UNKNOWN and value is not False
				return self._inside(value, after) if _is_object(value) else value
		if last_arguments is not None and (len(calls) == 1 or calls[0] == ("LabelingHelper", None)):
			return self._function(last_name, last_arguments)
		return UNKNOWN

	def _inside(self, name: str, calls: list[tuple[str, list[Literal | Chain] | None]]) -> Any:
		"""The rest of a chain that began with an object: GetGlobalVariable('x').GetCountry.GetName."""
		if calls and re.fullmatch(r"Get(Country|StateRegion|State|War|Character|Self)|AccessSelf|Self", calls[0][0]) and not calls[0][1]:
			calls = calls[1:]
		if not calls:
			return name
		scope = self.for_object(name)
		rest = Chain([(str(scope.values.find("object kind")), None), *calls])
		rest.source = rest.source_text()
		return scope._item(rest)

	def _interface_variable(self, function: str, arguments: list[Literal | Chain]) -> Any:
		names = [self._item(argument) for argument in arguments]
		if not names or UNKNOWN in names:
			return UNKNOWN
		value = self._find_plain("vars", str(names[0]))
		if value is UNKNOWN or value is None or value is False:
			value = None
		if function == "Exists":
			return value is not None
		if function == "HasValue":
			return value is not None and str(value) == str(names[1])
		return "" if value is None else value

	def _scripted_gui(self, name: str, function: str) -> Any:
		answer = self._find_plain("scripted", name)
		if isinstance(answer, dict):
			answer = answer.get(function, UNKNOWN)
		if answer is not UNKNOWN:
			return answer
		self.report.add("scripted guis taken as shown and valid", name)
		return True

	def _function(self, name: str, arguments: list[Literal | Chain]) -> Any:
		values = [self._item(argument) for argument in arguments]
		if re.fullmatch(r"(And|Or)\d*", name):
			decisive = name.startswith("Or")
			if any(value is not UNKNOWN and bool(value) == decisive for value in values):
				return decisive
			settled = [self._condition(argument, value) for argument, value in zip(arguments, values)]
			return any(settled) if decisive else all(settled)
		if name == "Not" and values:
			return not self._condition(arguments[0], values[0])
		if name in ("IsDataModelEmpty", "DataModelHasItems", "GetDataModelSize", "IsEmpty") and arguments:
			count = len(self.items(f"[{arguments[0].source}]"))
			return count if name == "GetDataModelSize" else (count > 0) == (name == "DataModelHasItems")
		if name == "GetDefine" and len(values) > 1:
			return _DEFINES.get(values[1], UNKNOWN)
		if name == "Select" or name.startswith("Select_") or name in ("SelectLocalization", "SelectIcon"):
			return UNKNOWN if len(values) < 3 else values[1] if self._condition(arguments[0], values[0]) else values[2]
		if name in ("TransparentIfFalse", "TransparentIfTrue") and values:
			return 1.0 if self._condition(arguments[0], values[0]) == (name == "TransparentIfFalse") else 0.0
		if name in ("AddTextIf", "AddLocalizationIf") and len(values) > 1:
			return values[1] if self._condition(arguments[0], values[0]) else ""
		if name == "StringIsEmpty" and values:
			return values[0] == ""  # an unknown text is drawn with a stand-in, so it is not empty
		if UNKNOWN in values:
			return UNKNOWN
		if name == "ObjectsEqual" and any(_is_object(value) for value in values):
			return values[0] == values[1]
		if name in ("ScaleToFitElementInside", "ScaleToFitElementOutside") and len(values) == 2:
			fits = [side / wanted for side, wanted in zip(Scope.screen, values)]
			return min(fits) if name == "ScaleToFitElementInside" else max(fits)
		kind = name.split("_")[0]
		try:
			if kind in _COMPARISONS:
				return _COMPARISONS[kind](values[0], values[1])
			if kind in _ARITHMETIC:
				return _ARITHMETIC[kind](*values)
			if kind in _CONVERSIONS:
				return values[0]
			if kind == "FixedPointToInt":
				return int(values[0])
			if kind in ("IsZero", "NotZero"):
				return (values[0] == 0) == (kind == "IsZero")
			if kind in ("GreaterThanZero", "LessThanZero"):
				return values[0] > 0 if kind == "GreaterThanZero" else values[0] < 0
		except (TypeError, IndexError):
			return UNKNOWN
		if name == "TransparentIfZero":
			return 1.0 if values[0] else 0.0
		if name == "ConcatIfNeitherEmpty" and "" in values:
			return ""
		if name in ("Concatenate", "ConcatIfNeitherEmpty"):
			return "".join(str(value) for value in values)
		if name in ("Localize", "CapitalizeOnlyFirst"):
			return values[0]
		return UNKNOWN

	def _condition(self, argument: Literal | Chain, value: Any) -> bool:
		"""An unknown condition counts as true wherever it stands, so that of X and Not(X) only one is drawn."""
		return self._assumed(argument.source) if value is UNKNOWN else bool(value)

	def _assumed(self, source: str) -> bool:
		self.report.add(f"assumed {'true' if self.default_visible else 'false'}", source)
		return self.default_visible

	# --- what widgets ask for

	def truth(self, value: Any) -> bool:
		"""yes/no or an expression, for visible, enabled and the like."""
		if not isinstance(value, str):
			return bool(value)
		if not value.startswith("["):
			return value != "no"
		result = self.evaluate(value)
		return self._assumed(split_expression(value)[0].strip()) if result is UNKNOWN else bool(result)

	def number(self, value: Any, default: float, topic: str) -> float:
		if isinstance(value, (int, float)):
			return float(value)
		if not isinstance(value, str):
			return default
		if value.startswith("["):
			result = self.evaluate(value)
			if isinstance(result, (int, float)):
				return float(result)
			self.report.add(f"no number given, used {default:g} ({topic})", value)
			return default
		try:
			return float(value.rstrip("%"))
		except ValueError:
			return default

	def items(self, expression: str) -> list[Any]:
		"""The raw item descriptions of a datamodel.

		A list the data file does not know gets three plain items, inside another such list two, then one.
		"""
		chain = _ExpressionReader(split_expression(expression)[0]).item()
		found = self._find("lists", chain.source)
		if found is UNKNOWN and isinstance(chain, Chain) and chain.calls[-1][0] in _LIST_PARTS:
			whole, *numbers = chain.calls[-1][1] or [chain]
			counts = [self._item(number) for number in numbers]
			if all(isinstance(count, int) for count in counts):
				return _LIST_PARTS[chain.calls[-1][0]](self.items(f"[{whole.source}]"), *counts)
		if found is UNKNOWN and isinstance(chain, Chain) and chain.calls[-1][0] == "DataModelRepeatedItem":
			count = self._item((chain.calls[-1][1] or [chain])[0])
			found = count if isinstance(count, int) else UNKNOWN
		if found is UNKNOWN:
			found = max(1, 3 - self.guessed_lists)
			self.report.add("lists without data, drawn with a few items", expression)
		return [None] * found if isinstance(found, int) else list(found)

	def flag_color(self, name: str) -> Any:
		return self._find_plain("flags", name)
