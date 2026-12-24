"""Turns localization keys into styled text and breaks it into lines."""

from __future__ import annotations

import re
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont

from data import UNKNOWN, Report, Scope, split_expression
from gui_parser import parse
from library import Library, Localization, read_text
from sprites import TextureStore

Color = tuple[float, float, float, float]

# What is left when the vanilla text formats cannot be read
_FALLBACK_FORMATS = {
	"default_text": "color:{0.76,0.74,0.72};shadow",
	"header": "white;bold;shadow",
	"title": "color:{0.6,0.57,0.55};shadow",
	"variable": "white;bold;shadow",
	"v": "variable",
	"white": "color:{0.94,0.95,0.88}",
	"p": "positive_value",
	"n": "negative_value",
	"positive_value": "color:{0.39,0.67,0.33};bold;shadow",
	"negative_value": "color:{0.88,0.34,0.34};bold;shadow",
	"b": "bold;shadow",
}

_BOLD, _ITALIC = 1, 2


@dataclass(frozen=True)
class Style:
	family: str
	size: float
	weight: int = 0
	underline: bool = False
	color: Color = (0.76, 0.74, 0.72, 1.0)
	shadow: bool = False
	backup: int = 0  # which font of the family: 0 is its own, the others lend signs that it lacks


@dataclass
class Run:
	"""A piece of one line: text in one style, or an icon."""

	text: str
	style: Style
	icon: str = ""
	width: float = 0.0


@dataclass
class Line:
	"""`width` goes from the first inked column to the last; `lead` is the empty space before the first."""

	runs: list[Run]
	width: float
	lead: float = 0.0


@dataclass
class TextLayout:
	"""Lines follow each other in whole pixels, although font size times line height has a fraction."""

	lines: list[Line]
	baseline: float
	line_height: float
	size: float
	cut: bool = False

	@property
	def step(self) -> int:
		return int(self.line_height)

	@property
	def width(self) -> float:
		return max((line.width for line in self.lines), default=0.0)

	@property
	def height(self) -> float:
		return self.step * (len(self.lines) - 1) + self.line_height if self.lines else 0.0


class Fonts:
	"""Font families of fonts.font. The first font file of a style decides; others only lend missing signs."""

	def __init__(self, library: Library, report: Report):
		self.folders = library.folders
		self.report = report
		self._styles: dict[tuple[str, int], list[Path]] = {}
		self._has: dict[tuple[Path, str], bool] = {}
		self._open: dict[tuple[Path, int], ImageFont.FreeTypeFont] = {}
		self._shares: dict[Path | None, tuple[float, float]] = {}
		self._bearings: dict[tuple[Path | None, float, str], tuple[int, int]] = {}
		path = self.folders.fonts_font()
		if path:
			self._read(path)
		self._any = next((paths[0] for paths in self._styles.values()), None) or self._any_font()

	def _read(self, path: Path) -> None:
		statements, _ = parse(read_text(path), "fonts.font")
		files: dict[str, list[str]] = {}
		for key, value, _ in statements:
			if key == "fontfiles":
				fields = {k: v for k, v, _ in value}
				for group_key, group, _ in value:
					names = {k: v for k, v, _ in group} if group_key == "group" else {}
					if any(item == "l_english" for _, item, _ in names.get("languages", [])):
						files[fields["name"]] = [item for _, item, _ in names["files"]]
		for key, value, _ in statements:
			if not isinstance(value, list) or key == "fontfiles":
				continue
			family = next((v for k, v, _ in value if k == "name"), None)
			for _, style, _ in value:
				if not isinstance(style, list):
					continue
				fields = {k: v for k, v, _ in style}
				found = [self.folders.font(source) for source in files.get(str(fields.get("fontfiles")), [])]
				paths = [font for font in found if font]
				if family and paths:
					self._styles[(family, self._weight(fields))] = paths

	@staticmethod
	def _weight(fields: dict[str, Any]) -> int:
		text = " ".join(str(value).lower() for key, value in fields.items() if key != "fontfiles")
		if "bold" not in text and "italic" not in text:
			text = str(fields.get("fontfiles", "")).lower()
		return (_BOLD if "bold" in text else 0) | (_ITALIC if "italic" in text else 0)

	def _any_font(self) -> Path | None:
		for folder in self.folders.mods + [self.folders.vanilla_fonts]:
			for path in sorted(folder.rglob("*.ttf")) if folder else []:
				return path
		return None

	def _path(self, style: Style) -> Path | None:
		for weight in (style.weight, style.weight & _BOLD, 0):
			if (style.family, weight) in self._styles:
				paths = self._styles[(style.family, weight)]
				return paths[min(style.backup, len(paths) - 1)]
		return self._any

	def backup(self, style: Style, sign: str) -> int:
		"""The number of the first font of the family that has a sign, 0 if none has it."""
		first = None
		for number in range(12):
			path = self._path(replace(style, backup=number))
			if path is None or path == first:
				break
			first = first or path
			if (path, sign) not in self._has:
				font = self._at(path, 32)
				self._has[(path, sign)] = bytes(font.getmask(sign)) != bytes(font.getmask("\uffff"))
			if self._has[(path, sign)]:
				return number
		return 0

	def metrics(self, style: Style) -> tuple[float, float]:
		"""Baseline below the top of a line, and height of a line, with their fractions."""
		path = self._path(style)
		if path not in self._shares:
			ascent, descent = self._at(path, 1000).getmetrics()
			self._shares[path] = (ascent / 1000, (ascent + descent) / 1000)
		baseline, height = self._shares[path]
		return baseline * style.size, height * style.size

	def bearings(self, style: Style, sign: str) -> tuple[int, int]:
		"""Empty columns to the left and to the right of a letter inside its advance."""
		key = (self._path(style), style.size, sign)
		if key not in self._bearings:
			font = self.get(style)
			pad = 8
			picture = Image.new("L", (self.width(style, sign) + 2 * pad, int(2 * style.size) + 8))
			ImageDraw.Draw(picture).text((pad, int(1.5 * style.size)), sign, font=font, fill=255, anchor="ls")
			box = picture.getbbox()
			right = self.width(style, sign) + pad
			self._bearings[key] = (box[0] - pad, right - box[2]) if box else (0, 0)
		return self._bearings[key]

	def width(self, style: Style, text: str) -> int:
		"""Advance of a text in whole pixels.

		Pillow's basic layout adds kerning, which is in whole pixels too, as 1/64 pixels: "Fo" is 22 - 1/64 wide
		for it and 21 in the game.
		"""
		length = self.get(style).getlength(text)
		return round(length) + round((length - round(length)) * 64)

	def kerned_parts(self, style: Style, text: str) -> list[tuple[int, str]]:
		"""(place, letters) for the parts of a text between which kerning moves the letters."""
		length = self.get(style).getlength(text)
		if length == round(length):
			return [(0, text)]
		parts, start, place = [], 0, 0
		for index in range(1, len(text) + 1):
			last = index == len(text)
			if last or self.width(style, text[index - 1 : index + 1]) != self.width(style, text[index - 1]) + self.width(
				style, text[index]
			):
				parts.append((place, text[start:index]))
				start, place = index, self.width(style, text[: index + 1]) - (0 if last else self.width(style, text[index]))
		return parts

	def letters(self, style: Style, text: str) -> list[tuple[int, str]]:
		"""(place, letter) for every letter: enlarged text keeps the spacing, and so the lines, of its real size."""
		return [(self.width(style, text[: end + 1]) - self.width(style, sign), sign) for end, sign in enumerate(text)]

	def get(self, style: Style, zoom: float = 1.0) -> ImageFont.FreeTypeFont:
		return self._at(self._path(style), max(1, round(style.size * zoom)), style.family)

	def _at(self, path: Path | None, pixels: int, family: str = "") -> ImageFont.FreeTypeFont:
		if path is None:
			self.report.add("fonts not found", family)
			return ImageFont.load_default(pixels)
		if (path, pixels) not in self._open:
			# The game spaces letters by whole pixels, which is what Pillow's basic layout does
			self._open[(path, pixels)] = ImageFont.truetype(path, pixels, layout_engine=ImageFont.Layout.BASIC)
		return self._open[(path, pixels)]


_COLOR = re.compile(r"\{([^}]*)\}")
_MARKUP = re.compile(
	r"""(?P<newline>\\n|\n)
	|(?P<end>\#!)
	|\#(?P<format>[A-Za-z_][^\s#!]*)[ ]?
	|@(?P<icon>[A-Za-z_][\w]*|\[[^\]]*\])!
	|\$(?P<key>[^$\s|]+)(?:\|[^$]*)?\$
	|(?P<expression>\[[^\]]*\])
	|(?P<text>[^\\\n\#@$\[]+|.)""",
	re.X | re.S,
)
# Data functions that return words; any other unknown one is drawn as a number
_TEXT_FUNCTION = re.compile(
	r"(Name\w*|Title\w*|Desc\w*|Text\w*|Custom\w*|Label\w*|Adjective\w*|Flavor|Key|Type|String|Loc\w*|Date\w*)(\(.*\))?$", re.S
)
# What stays together on a line: a word, or its part up to a hyphen
_PIECE = re.compile(r"\s+|[^\s-]+-(?=[^\W\d_])|\S+")
CUSTOM_FUNCTION = re.compile(r"\bGetCustom\(\s*'([^']+)'\s*\)$")
_NAME_FUNCTION = re.compile(r"^Get\w+\('([^']+)'\)\.(?:GetName\w*|GetTitle\w*)$")


class TextEngine:
	def __init__(self, library: Library, loc: Localization, textures: TextureStore, report: Report):
		self.library = library
		self.loc = loc
		self.textures = textures
		self.report = report
		self.fonts = Fonts(library, report)
		self.formats = {**_FALLBACK_FORMATS, **library.formats}

	# --- formats

	def apply_format(self, style: Style, text: str, level: int = 0) -> Style:
		"""`#name`, or a list like `#bold;color:{1,0,0}`, on top of a style."""
		if level > 8:
			return style
		for part in re.split(r";(?![^{]*\})", text.lstrip("#")):
			name = part.strip().lower()
			if name in self.formats:
				style = self.apply_format(style, self.formats[name], level + 1)
			elif name in ("bold", "extrabold", "semibold", "medium_bold"):
				style = replace(style, weight=style.weight | _BOLD)
			elif name == "italic":
				style = replace(style, weight=style.weight | _ITALIC)
			elif name == "underline":
				style = replace(style, underline=True)
			elif name.startswith("color:"):
				match = _COLOR.search(name)
				numbers = [float(number) for number in re.findall(r"-?[\d.]+", match.group(1))] if match else []
				if len(numbers) in (3, 4):
					style = replace(style, color=tuple((numbers + [1.0])[:4]))
			elif name.startswith("glow_color:"):
				style = replace(style, shadow=True)
			elif name.startswith("size:"):
				digits = re.findall(r"[\d.]+", name)
				style = replace(style, size=float(digits[0])) if digits else style
		return style

	# --- contents

	def runs(self, text: str, style: Style, scope: Scope, level: int = 0) -> list[Run]:
		"""Styled pieces of a text with its [data], $keys$ and @icons! filled in. A run "\\n" starts a line."""
		out: list[Run] = []
		stack = [style]
		for match in _MARKUP.finditer(text):
			kind = match.lastgroup
			value = match.group(kind) if kind else ""
			if kind == "newline":
				out.append(Run("\n", stack[-1]))
			elif kind == "end":
				if len(stack) > 1:
					stack.pop()
			elif kind == "format":
				stack.append(self.apply_format(stack[-1], value))
			elif kind == "icon":
				name = self._expression(value, scope)[0] if value.startswith("[") else value
				out.append(Run("", stack[-1], icon=name))
			elif kind == "key":
				inside = self.loc.get(value)
				if inside is None:
					found = scope.evaluate(value)
					inside = value if found is UNKNOWN else str(found)
				out += self.runs(inside, stack[-1], scope, level + 1) if level < 8 else []
			elif kind == "expression":
				shown, extra = self._expression(value, scope)
				inner = self.apply_format(stack[-1], extra) if extra else stack[-1]
				out += self.runs(shown, inner, scope, level + 1) if level < 8 else [Run(shown, inner)]
			else:
				out += self._by_font(value, stack[-1])
		return out

	def _by_font(self, text: str, style: Style) -> list[Run]:
		if text.isascii():
			return [Run(text, style)]
		out: list[Run] = []
		for sign in text:
			backup = 0 if sign.isspace() else self.fonts.backup(style, sign)
			if out and out[-1].style.backup == backup:
				out[-1].text += sign
			else:
				out.append(Run(sign, replace(style, backup=backup)))
		return out

	def _expression(self, expression: str, scope: Scope) -> tuple[str, str]:
		"""The text for [...] and the format it brings along."""
		inside, number_format = split_expression(expression)
		inside = inside.strip()
		value = scope.evaluate(inside)
		if value is UNKNOWN and inside.startswith("concept_") and "(" not in inside:
			return self.loc.get(inside) or inside, "tooltippable_concept"
		if value is UNKNOWN and inside.startswith("Concept("):
			parts = re.findall(r"'([^']*)'", inside)
			return parts[1] if len(parts) > 1 else inside, "tooltippable_concept"
		if value is UNKNOWN:
			match = _NAME_FUNCTION.match(re.sub(r"\s+", "", inside))
			if match and self.loc.get(match.group(1)):
				return str(self.loc.get(match.group(1))), ""
			custom = CUSTOM_FUNCTION.search(inside)
			longest = self.loc.custom(custom.group(1)) if custom else None
			if longest:
				self.report.add("custom texts without a value, the longest is shown", f"[{inside}]")
				return longest, ""
			self.report.add("no value given, placeholder shown", f"[{inside}]")
			return (self._short_name(inside), "") if _TEXT_FUNCTION.search(inside) else ("0", "")
		if isinstance(value, str):
			return self.loc.get(value) or value, "v" if "v" in number_format.lower() else ""
		return format_value(value, number_format)

	@staticmethod
	def _short_name(expression: str) -> str:
		"""A readable stand-in for an unknown text: GetCustom('x') -> x, Country.GetName -> Country."""
		quoted = re.findall(r"'([^']+)'", expression)
		if quoted:
			return quoted[-1]
		names = re.findall(r"[A-Za-z_]\w*", expression)
		name = names[-2] if len(names) > 1 and names[-1].startswith("Get") else names[-1] if names else "?"
		return name.removeprefix("Get")

	def widget_text(self, props: dict[str, Any], scope: Scope) -> tuple[str, str]:
		"""(the text before markup is read, its key). The property written last counts."""
		key = next((name for name in reversed(list(props)) if name in ("text", "raw_text")), None)
		if key is None or not isinstance(props[key], str) or not props[key]:
			return "", ""
		text = props[key]
		if key == "text" and not text.startswith("["):
			found = self.loc.get(text)
			if found is None and not re.search(r"[\s\[#]", text):
				self.report.add("text keys without English text", text)
			return found if found is not None else text, text
		if key == "text":
			value = scope.evaluate(text)
			if isinstance(value, str):
				return self.loc.get(value) or value, value
		return text, text

	def plain(self, text: str, style: Style, scope: Scope) -> str:
		return "".join(f"@{run.icon}!" if run.icon else run.text for run in self.runs(text, style, scope))

	# --- lines

	def icon_box(self, name: str, style: Style) -> tuple[dict[str, Any], int, int, float]:
		"""(entry of texticons.gui, width, height, how far it hangs below the baseline) of a text icon.

		An entry gives size and offset for letters of its own `fontsize`; both grow and shrink with the text.
		"""
		sizes = self.library.texticons.get(name)
		if not sizes:
			return {}, round(style.size), round(style.size), 0.0
		entry = min(sizes, key=lambda size: abs(float(size.get("fontsize", 17)) - style.size))
		scale = style.size / (float(entry.get("fontsize", 17)) or 17)
		size = entry.get("size") or entry.get("framesize")
		if not size:
			texture = self.textures.get(str(entry.get("texture", "")))
			size = (texture.width, texture.height) if texture else (entry.get("fontsize", 17),) * 2
		width, height = (max(1, round(float(part) * scale)) for part in size)
		return entry, width, height, float(entry.get("offset", ("0", "0"))[1]) * scale

	def _width(self, run: Run) -> float:
		return self.icon_box(run.icon, run.style)[1] if run.icon else self.fonts.width(run.style, run.text)

	def _line(self, runs: list[Run]) -> Line:
		"""The game measures a line, and puts it in its box, by its ink: without the empty columns at both ends."""
		if not runs:
			return Line([], 0.0)
		first, last = runs[0], runs[-1]
		lead = 0 if first.icon else self.fonts.bearings(first.style, first.text[0])[0]
		trail = 0 if last.icon else self.fonts.bearings(last.style, last.text[-1])[1]
		return Line(runs, sum(run.width for run in runs) - lead - trail, lead)

	def break_lines(self, runs: list[Run], limit: float | None) -> list[Line]:
		"""Lines no wider than `limit`, broken between words; without a limit only at line breaks."""
		lines: list[Line] = []
		current: list[Run] = []

		def finish() -> None:
			nonlocal current
			while current and not current[-1].icon and not current[-1].text.strip():
				current.pop()
			lines.append(self._line(_joined(current, self._width)))
			current = []

		for run in runs:
			if run.text == "\n" and not run.icon:
				finish()
				continue
			pieces = [run] if run.icon else [Run(part, run.style) for part in _PIECE.findall(run.text)]
			for piece in pieces:
				piece.width = self._width(piece)
				solid = bool(piece.icon or piece.text.strip())
				if limit is not None and current and solid and self._line(current + [piece]).width > limit:
					# Punctuation that follows a coloured number belongs to the word before it
					glued = _last_word(current)
					if glued and len(glued) < len(current):
						del current[-len(glued) :]
					else:
						glued = []
					finish()
					current = glued
				if not current and lines and not solid:
					continue
				current.append(piece)
		finish()
		return lines

	def elide(self, line: Line, limit: float) -> Line:
		"""Cut a line and end it with dots, as `elide = right` does."""
		runs = [replace(run) for run in line.runs]
		while runs:
			last = runs[-1]
			dots = Run("...", last.style)
			dots.width = self._width(dots)
			while last.text:
				last.width = self._width(last)
				cut = self._line(runs + [dots])
				if cut.width <= limit:
					return cut
				last.text = last.text[:-1].rstrip()
			runs.pop()
		return Line([], 0.0)

	def fit(
		self, text: str, style: Style, scope: Scope, width: float | None, height: float | None, multiline: bool,
		smallest: float | None,
	) -> TextLayout:  # fmt: skip
		"""Lay the text out in a box, in smaller letters down to `smallest` while it does not fit."""
		size = style.size
		while True:
			sized = replace(style, size=size)
			runs = self.runs(text, sized, scope)
			lines = self.break_lines(runs, width if multiline else None)
			result = TextLayout(lines, *self.fonts.metrics(sized), size)
			too_wide = width is not None and result.width > width + 0.5
			too_high = height is not None and multiline and result.height > height + 0.5
			if not (too_wide or too_high) or smallest is None or size - 1 < smallest:
				result.cut = too_wide or too_high
				return result
			size -= 1


def _last_word(runs: list[Run]) -> list[Run]:
	"""The runs at the end between which no line may break."""
	count = 0
	for run in reversed(runs):
		if run.icon or run.text.isspace() or run.text.endswith("-"):
			break
		count += 1
	return runs[-count:] if count else []


def _joined(runs: list[Run], measure: Any) -> list[Run]:
	"""Neighbours in one style become one run, so that kerning across words is right."""
	out: list[Run] = []
	for run in runs:
		if out and not run.icon and not out[-1].icon and out[-1].style == run.style:
			out[-1] = Run(out[-1].text + run.text, run.style)
			out[-1].width = measure(out[-1])
		else:
			out.append(run)
	return out


def format_value(value: Any, number_format: str) -> tuple[str, str]:
	"""A number as the text after | asks for: digits, % (times 100), + (sign), K or D (shortened), v (white)."""
	if isinstance(value, bool):
		return ("yes" if value else "no"), ""
	if not isinstance(value, (int, float)):
		return str(value), ""
	extra = "v" if "v" in number_format.lower() else ""
	digits = re.search(r"\d", number_format)
	amount = value * 100 if "%" in number_format else value
	suffix = "%" if "%" in number_format else ""
	if re.search(r"[KD]", number_format):
		for limit, letter in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
			if abs(amount) >= limit:
				amount, suffix = amount / limit, letter
				break
	if digits:
		shown = f"{amount:.{int(digits.group())}f}"
	elif suffix in ("K", "M", "B"):
		shown = f"{amount:.3g}"
	else:
		shown = f"{amount:.2f}".rstrip("0").rstrip(".") if isinstance(amount, float) else str(amount)
	if ("+" in number_format or "=" in number_format) and amount > 0:
		shown = "+" + shown
	if "+" in number_format and amount:
		extra = "positive_value" if amount > 0 else "negative_value"
	return shown + suffix, extra
