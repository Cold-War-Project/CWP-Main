"""Builds the concrete widget tree of a window: types, templates, blocks, overrides and list items worked out."""

from __future__ import annotations

from typing import Any, Iterator

from data import Report, Scope
from gui_parser import Statement
from library import Definition, Library

# Overrides in force at one place: block name -> (body, overrides in force where that body was written, its file)
Overrides = dict[str, tuple[list[Statement], "Overrides", str]]

_MAX_DEPTH = 60

# Blocks that hold plain values or belong to interaction and animation: never widgets, never worth a warning
_VALUE_BLOCKS = {
	"size", "position", "margin", "minimumsize", "maximumsize", "spriteborder", "framesize", "color", "tintcolor",
	"fonttintcolor", "translate_uv", "bezier", "offset", "format_override", "camera_position", "camera_look_at",
	"camera_near_far", "fade_from_point", "fade_to_point", "click_modifiers", "soundparam", "scrollbar_steps",
}  # fmt: skip
_IGNORED_BLOCKS = {
	"tooltipwidget", "start_sound", "soundeffect", "attachto", "button_trigger", "tooltip_properties",
	"plotpoints", "drag_drop_args", "buttonText", "texts",
}  # fmt: skip
# Named parts of a widget that are not laid out like its children
_PART_BLOCKS = {"scrollwidget", "scrollbar_vertical", "scrollbar_horizontal", "marker", "slider", "track"}
_LISTED = {"onclick", "onrightclick", "datacontext", "on_finish"}
# Templates with the side panels of ingame_hud. The game shows one when it is opened, so a picture of the whole
# interface has none; to see a panel, draw its type.
_OPENED_BY_THE_GAME = ("information_panels", "information_panels_fullscreens", "map_list_panels")
# What a widget keeps from the animation that brings it onto the screen
_RESTING = ("alpha", "scale", "size", "position", "position_x", "position_y")
_NO_LENGTH = ("0", "0.0")


class Widget:
	"""One widget with its final properties. pos and size are filled in by layout.py, in its parent's units."""

	def __init__(self, kind: str, scope: Scope, file: str, line: int):
		self.base = kind
		self.kinds: list[str] = []
		self.scope = scope
		self.file = file
		self.line = line
		self.props: dict[str, Any] = {}
		self.values: list[Any] = []
		self.backgrounds: list[Widget] = []
		self.modify: list[Widget] = []
		self.children: list[Widget] = []
		self.parts: dict[str, Widget] = {}
		self.has_tooltip = False
		self.parent: Widget | None = None
		self.visible = True
		self.enabled = True
		self.pos = [0.0, 0.0]
		self.size = [0.0, 0.0]
		self.scale = 1.0
		self.text_layout: Any = None
		self.arranged_for: tuple[Any, ...] | None = None
		self.known_sizes: dict[tuple[Any, ...], tuple[float, float]] = {}
		self.states: list[dict[str, Any]] = []
		self._pending: list[tuple[str, list[Statement], Overrides, str, int]] = []
		self._item: tuple[list[Statement], Overrides, str] | None = None

	@property
	def name(self) -> str:
		return str(self.props.get("name", "")) or (self.kinds[0] if self.kinds else self.base)

	def set(self, key: str, value: Any) -> None:
		_put(self.props, key, value)

	def flag(self, key: str, default: bool = False) -> bool:
		return self.scope.truth(self.props[key]) if key in self.props else default

	def number(self, key: str, default: float = 0.0) -> float:
		return self.scope.number(self.props[key], default, key) if key in self.props else default

	def pair(self, key: str) -> list[Any]:
		"""Two values as written, for size and the like; an expression may give both at once."""
		value = self.props.get(key)
		if isinstance(value, str) and value.startswith("["):
			value = self.scope.evaluate(value)
		if isinstance(value, (list, tuple)):
			return (list(value) + [None, None])[:2]
		return [None, None]

	def word(self, key: str) -> str:
		value = self.props.get(key, "")
		return value.lower() if isinstance(value, str) else ""

	def margins(self) -> list[float]:
		"""Left, top, right, bottom."""
		sides = [0.0, 0.0, 0.0, 0.0]
		names = {"margin_left": 0, "margin_top": 1, "margin_right": 2, "margin_bottom": 3}
		for key in self.props:
			if key == "margin":
				across, down = (self.scope.number(part, 0.0, "margin") for part in self.pair("margin"))
				sides = [across, down, across, down]
			elif key in names:
				sides[names[key]] = self.number(key)
		return sides

	def settle(self) -> None:
		"""Nothing moves in a picture, but what fades or slides in is drawn the way it ends up.

		Follows the states that run by themselves when the widget appears, up to the one that fades it out again. A `_show`
		of no length ends there: in our windows its `next` was never reached (seen in the game).
		"""
		by_name = {state["name"]: state for state in self.states if "name" in state}
		created = [state for state in self.states if state.get("trigger_on_create") == "yes"]
		first = created + [by_name[name] for name in ("_show", "show") if name in by_name]
		for start in first:
			state: dict[str, Any] | None = start
			passed: list[dict[str, Any]] = []
			while state and state not in passed and not (passed and _stays_dark(state, by_name, passed)):
				passed.append(state)
				for key in _RESTING:
					if key in state:
						self.set(key, state[key])
				if "[PdxGuiWidget.Hide]" in state.get("on_finish", ()):  # the greeting at the start of a game
					self.set("visible", "no")
				if state.get("name") == "_show" and state.get("duration") in _NO_LENGTH and state not in created:
					break
				state = by_name.get(state.get("next"))

	def walk(self) -> Iterator[Widget]:
		yield self
		for child in self.children + list(self.parts.values()):
			yield from child.walk()


def _fades(state: dict[str, Any]) -> bool:
	"""A state that makes the widget dark, at the end of its life or for the dark half of a blinking lamp."""
	alpha = state.get("alpha", 1)
	return not str(alpha).startswith("[") and float(alpha) < 0.5


def _stays_dark(state: dict[str, Any], by_name: dict[str, dict[str, Any]], passed: list[dict[str, Any]]) -> bool:
	"""False for a flicker: the states after a dark one end in a light one that has not been there yet."""
	seen: list[dict[str, Any]] = []
	while state and _fades(state) and state not in seen:
		seen.append(state)
		state = by_name.get(state.get("next"))
	return bool(seen) and (not state or state in passed or state in seen)


def _put(values: dict[str, Any], key: str, value: Any) -> None:
	"""Set and move to the end, so that the order of the dict is the order of the last assignments."""
	values.pop(key, None)
	values[key] = value


class _Gathered:
	"""What one body says, with its blocks and templates worked out."""

	def __init__(self) -> None:
		self.from_templates: dict[str, Any] = {}
		self.own: dict[str, Any] = {}
		self.bare: list[Any] = []
		self.states: list[dict[str, Any]] = []
		self.pending: list[tuple[str, list[Statement], Overrides, str, int]] = []
		self.item: tuple[list[Statement], Overrides, str] | None = None

	def _merge(self, target: dict[str, Any], source: dict[str, Any]) -> None:
		for key, value in source.items():
			_put(target, key, target.get(key, []) + value if key in _LISTED else value)

	def inline(self, block: _Gathered) -> None:
		"""A block counts as if its text stood in the body."""
		self._merge(self.from_templates, block.from_templates)
		self._merge(self.own, block.own)
		self._add_rest(block)

	def take_template(self, template: _Gathered) -> None:
		self._merge(self.from_templates, template.from_templates)
		self._merge(self.from_templates, template.own)
		self._add_rest(template)

	def _add_rest(self, other: _Gathered) -> None:
		self.bare += other.bare
		self.states += other.states
		self.pending += other.pending
		self.item = other.item or self.item


class Builder:
	def __init__(self, library: Library, report: Report):
		self.library = library
		self.report = report
		self.file = ""

	def build(self, kind: str, body: list[Statement], scope: Scope, file: str, line: int = 0) -> Widget:
		"""The widget `kind = { body }`, with everything below it. It is shown even when its own `visible` says no."""
		self.file = file
		return self._build(kind, body, {}, scope, file, line, None, 0)

	def _build(
		self, kind: str, body: list[Statement], env: Overrides, scope: Scope, file: str, line: int,
		parent: Widget | None, depth: int,
	) -> Widget:  # fmt: skip
		widget = Widget(kind, scope, file, line)
		widget.parent = parent
		if depth > _MAX_DEPTH:
			self.report.add("nested too deep, cut off", f"{file}:{line}: {kind}")
			return widget
		self._instance(widget, kind, body, env, file, 0)
		for expression in widget.props.get("datacontext", ()):
			widget.scope = widget.scope.with_context(expression)
		widget.settle()
		widget.visible = parent is None or widget.flag("visible", True)
		if not widget.visible and file == self.file and str(widget.props["visible"]).startswith("["):
			self.report.add("hidden, visible is false", f"{file}:{line}: {widget.name} {widget.props['visible']}")
		widget.enabled = widget.flag("enabled", True)
		if parent and parent.flag("distribute_visual_state", True) and widget.flag("inherit_visual_state", True):
			widget.enabled &= parent.enabled
		if widget.visible:
			self._build_parts(widget, depth)
		return widget

	def _instance(
		self, widget: Widget, kind: str, body: list[Statement], env: Overrides, file: str, level: int
	) -> None:  # fmt: skip
		"""Apply the type `kind` and then the body that was written for this widget."""
		inner = self._with_overrides(body, env, file)
		definition = self.library.types.get(kind)
		widget.kinds.append(kind)
		widget.base = kind
		if definition and level < _MAX_DEPTH:
			if definition.base == kind:  # `type icon = icon { }` adds defaults to the engine's own widget
				self._take_over(widget, definition.body, inner, definition.file)
			else:
				self._instance(widget, definition.base, definition.body, inner, definition.file, level + 1)
		self._take_over(widget, body, env, file)

	def _with_overrides(self, body: list[Statement], env: Overrides, file: str) -> Overrides:
		"""The overrides seen by the type and the templates of a widget with this body.

		An override from further out wins over one written closer to the block. The body of an override is worked
		out with the overrides in force where it was written.
		"""
		own: Overrides = {}
		self._collect(body, env, own, file, 0)
		return {**own, **env} if own else env

	def _collect(self, body: list[Statement], env: Overrides, own: Overrides, file: str, level: int) -> None:
		if level > 20:
			return
		for key, value, _ in body:
			if key == "blockoverride":
				own[value[0]] = (value[1], env, file)
			elif key == "block":
				inside, its_env, its_file = env.get(value[0], (value[1], env, file))
				self._collect(inside, its_env, own, its_file, level + 1)
			elif key == "using" and isinstance(value, str) and value in self.library.templates:
				self._collect_template(self.library.templates[value], env, own, level)

	def _collect_template(self, template: Definition, env: Overrides, own: Overrides, level: int) -> None:
		found: Overrides = {}
		self._collect(template.body, env, found, template.file, level + 1)
		for name, entry in found.items():
			own.setdefault(name, entry)

	def _take_over(self, widget: Widget, body: list[Statement], env: Overrides, file: str) -> None:
		gathered = self._gather(widget, body, env, file)
		for source in (gathered.from_templates, gathered.own):
			for key, value in source.items():
				if key in _LISTED:
					widget.props[key] = widget.props.get(key, []) + value
				else:
					widget.set(key, value)
		widget.values += gathered.bare
		widget.states += gathered.states
		widget._pending += gathered.pending
		if gathered.item:
			widget._item = gathered.item

	def _gather(self, widget: Widget, body: list[Statement], env: Overrides, file: str) -> _Gathered:
		"""Sort the statements of one body. Blocks follow `env`, templates also the overrides of the body itself.

		A property written in the body beats the same property from a template, even when `using` comes later:
		vanilla's fontsize_small is `fontsize = 12` followed by a template with 15, and draws at 12.
		"""
		out = _Gathered()
		inner = self._with_overrides(body, env, file)
		for key, value, line in body:
			if key is None:
				out.bare.append(value)
			elif key == "block":
				inside, its_env, its_file = env.get(value[0], (value[1], env, file))
				out.inline(self._gather(widget, inside, its_env, its_file))
			elif key == "blockoverride":
				continue
			elif key == "using":
				template = self.library.templates.get(value) if isinstance(value, str) else None
				if value in _OPENED_BY_THE_GAME:
					continue
				if template:
					out.take_template(self._gather(widget, template.body, inner, template.file))
				else:
					self.report.add("unknown templates", f"{file}:{line}: using = {value}")
			elif key == "state" and isinstance(value, list):
				found = self._gather(widget, value, env, file)
				out.states.append({**found.from_templates, **found.own})
			elif isinstance(value, list):
				self._gather_block(out, widget, key, value, env, file, line)
			elif key in _LISTED:
				out.own.setdefault(key, []).append(value)
			else:
				_put(out.own, key, value)
		return out

	def _gather_block(
		self, out: _Gathered, widget: Widget, key: str, value: list[Statement], env: Overrides, file: str, line: int
	) -> None:
		if key == "tooltipwidget":
			widget.has_tooltip = True
		elif key in _IGNORED_BLOCKS:
			return
		elif key == "item":
			out.item = (value, env, file)
		elif key in _VALUE_BLOCKS:
			_put(out.own, key, self._plain_values(value, env))
		elif key in _PART_BLOCKS or key in ("background", "modify_texture") or self.library.is_widget(key):
			out.pending.append((key, value, env, file, line))
		elif value and all(entry[0] is None for entry in value):
			_put(out.own, key, [entry[1] for entry in value])
		elif value and self._looks_like_widget(value):
			self.report.add("unknown types", f"{file}:{line}: {key}")
		# Anything else is a property block this tool has no use for

	@staticmethod
	def _looks_like_widget(value: list[Statement]) -> bool:
		return any(key in ("size", "position", "parentanchor", "block", "blockoverride", "text") for key, _, _ in value)

	def _plain_values(self, body: list[Statement], env: Overrides) -> list[Any]:
		out: list[Any] = []
		for key, value, _ in body:
			if key is None:
				out.append(value)
			elif key == "block":
				inside, its_env, _ = env.get(value[0], (value[1], env, ""))
				out += self._plain_values(inside, its_env)
		return out

	def _build_parts(self, widget: Widget, depth: int) -> None:
		for key, body, env, file, line in widget._pending:
			part = self._build(key, body, env, widget.scope, file, line, widget, depth + 1)
			if key == "background":
				widget.backgrounds.append(part)
			elif key == "modify_texture":
				widget.modify.append(part)
			elif key in _PART_BLOCKS:
				widget.parts[key] = part
			else:
				widget.children.append(part)
		if widget._item and "datamodel" in widget.props:
			body, env, file = widget._item
			for index, raw in enumerate(widget.scope.items(str(widget.props["datamodel"]))):
				scope = widget.scope.for_item(raw, index)
				holder = self._build("item", body, env, scope, file, widget.line, widget, depth + 1)
				for child in holder.children:
					child.parent = widget
				widget.children += holder.children
		widget._pending = []


def find_widget(statements: list[Statement], library: Library, name: str) -> tuple[str, list[Statement], int] | None:
	"""A widget by its name in a file, or a type by its name: (kind, body, line)."""

	def search(body: list[Statement], level: int) -> tuple[str, list[Statement], int] | None:
		for key, value, line in body:
			if isinstance(value, list) and key and library.is_widget(key):
				if any(inner_key == "name" and inner == name for inner_key, inner, _ in value):
					return key, value, line
		for key, value, line in body:
			inside = value if isinstance(value, list) else value[-1] if isinstance(value, tuple) else None
			if isinstance(inside, list) and level < 30:
				found = search(inside, level + 1)
				if found:
					return found
		return None

	top = [entry for entry in statements if entry[0] not in ("types", "template")]
	found = search(top, 0)
	if found:
		return found
	if library.is_widget(name):
		return name, [], 0
	return search(statements, 0)
