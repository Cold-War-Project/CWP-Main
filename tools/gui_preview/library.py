"""Finds and indexes the .gui files, textures, fonts and text of the mod and of the vanilla game."""

from __future__ import annotations

import hashlib
import os
import pickle
import re
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from gui_parser import Statement, parse

CACHE_VERSION = 5
REPOSITORY = Path(__file__).resolve().parents[2]

# Widgets the engine knows by itself. Vanilla adds more names through `type x = y`; this list is what is left
# to go by when the vanilla files are missing.
ENGINE_WIDGETS = {
	"widget", "margin_widget", "window", "container", "flowcontainer", "hbox", "vbox", "icon", "button",
	"checkbutton", "textbox", "editbox", "progressbar", "progresspie", "scrollarea", "scrollbar",
	"dynamicgridbox", "fixedgridbox", "overlappingitembox", "piechart", "pieslice", "treemapchart",
	"treemapslice", "dropDown", "expand", "spacer", "button_group", "colorpicker", "minimap",
	"minimap_window", "cameracontrolwidget", "portrait_button", "plotline", "zoomarea", "highlight_icon",
	"background", "list", "dockable_container", "right_click_menu_widget", "table", "tree", "line",
}  # fmt: skip


@dataclass
class Definition:
	"""A `type` (with a base) or a `template` (without one). The body stays pickled until it is needed."""

	name: str
	base: str
	blob: bytes
	file: str
	_body: list[Statement] | None = None

	@property
	def body(self) -> list[Statement]:
		if self._body is None:
			self._body = pickle.loads(self.blob)
		return self._body


@dataclass
class Folders:
	"""Where to look. Earlier entries win over later ones."""

	mods: list[Path]
	skins: list[Path] = field(default_factory=list)
	vanilla_gui: Path | None = None
	vanilla_gfx: Path | None = None
	vanilla_fonts: Path | None = None
	vanilla_loc: Path | None = None

	def texture(self, name: str) -> Path | None:
		"""The file behind a texture path from a .gui file: skin, then mod, then vanilla."""
		name = name.replace("\\", "/").replace("//", "/").lstrip("/")
		inside = name.removeprefix("gfx/interface/")
		candidates = [skin / inside for skin in self.skins] if inside != name else []
		candidates += [mod / name for mod in self.mods]
		if self.vanilla_gfx:
			candidates += _below(self.vanilla_gfx, name)
		return _first_file(candidates)

	def font(self, name: str) -> Path | None:
		candidates = [mod / name for mod in self.mods]
		if self.vanilla_fonts:
			candidates += _below(self.vanilla_fonts, name)
		return _first_file(candidates)

	def fonts_font(self) -> Path | None:
		return self.font("fonts/fonts.font")

	def loc_folders(self) -> list[Path]:
		"""Folders with English .yml files, the most important one first."""
		folders = [mod / "localization/english" for mod in self.mods]
		if self.vanilla_loc:
			folders += _below(self.vanilla_loc, "localization/english") + [self.vanilla_loc]
		return [folder for folder in folders if folder.is_dir()]


def _below(folder: Path, name: str) -> list[Path]:
	"""`folder` may be the game folder itself or any folder on the way to `name`: try each way to join them."""
	parts = Path(name).parts
	tries = [folder / name]
	for count in range(1, len(parts)):
		if folder.name == parts[count - 1]:
			tries.append(folder.joinpath(*parts[count:]))
	return tries


def _first_file(candidates: list[Path]) -> Path | None:
	for path in candidates:
		if path.is_file():
			return path
		# Tests and quick sketches may hold a picture as .png where the .gui file says .dds
		for suffix in (".dds", ".png", ".jpg"):
			other = path.with_suffix(suffix)
			if other != path and other.is_file():
				return other
	return None


def cache_file(kind: str, key: str) -> Path:
	# Pickles are only read from a folder of our own: anybody can write into the shared one
	folder = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "cwp_gui_preview"
	folder.mkdir(parents=True, exist_ok=True)
	digest = hashlib.sha1(f"{CACHE_VERSION}|{kind}|{key}".encode()).hexdigest()[:16]
	return folder / f"{kind}_{digest}.pickle"


def load_cache(path: Path) -> Any:
	try:
		return pickle.loads(path.read_bytes())
	except (OSError, pickle.PickleError, EOFError, AttributeError, ImportError):
		return None


def save_cache(path: Path, content: Any) -> None:
	"""Several people run the tool at once, so write aside and move into place."""
	handle, temporary = tempfile.mkstemp(dir=path.parent)
	with os.fdopen(handle, "wb") as out:
		pickle.dump(content, out, protocol=pickle.HIGHEST_PROTOCOL)
	os.replace(temporary, path)


def read_text(path: Path) -> str:
	return path.read_text(encoding="utf-8-sig", errors="replace")


def _index_file(path: Path, relative: str) -> dict[str, Any]:
	statements, problems = parse(read_text(path), relative)
	record: dict[str, Any] = {"types": [], "templates": [], "texticons": [], "formats": [], "problems": problems}

	def walk(body: list[Statement]) -> None:
		for key, value, _ in body:
			if key == "types":
				walk(value[1])
			elif key == "type":
				record["types"].append((value[0], value[1], pickle.dumps(value[2], pickle.HIGHEST_PROTOCOL)))
			elif key in ("template", "local_template"):
				record["templates"].append((value[0], pickle.dumps(value[1], pickle.HIGHEST_PROTOCOL)))
			elif key == "texticon" and isinstance(value, list):
				record["texticons"].append(_texticon(value))
			elif key == "textformatting" and isinstance(value, list):
				for inner_key, inner, _ in value:
					if inner_key == "format" and isinstance(inner, list):
						fields = {k: v for k, v, _ in inner if isinstance(v, str)}
						if "name" in fields and "format" in fields:
							record["formats"].append((fields["name"], fields["format"]))

	walk(statements)
	return record


def _texticon(body: list[Statement]) -> tuple[str, list[dict[str, Any]]]:
	name, sizes = "", []
	for key, value, _ in body:
		if key == "icon":
			name = value
		elif key == "iconsize" and isinstance(value, list):
			entry: dict[str, Any] = {}
			for k, v, _ in value:
				entry[k] = v if isinstance(v, str) else [item for _, item, _ in v]
			sizes.append(entry)
	return name, sizes


class Library:
	"""Types, templates, text icons and text formats of all loaded .gui files."""

	def __init__(self, folders: Folders):
		self.folders = folders
		self.types: dict[str, Definition] = {}
		self.templates: dict[str, Definition] = {}
		self.texticons: dict[str, list[dict[str, Any]]] = {}
		self.formats: dict[str, str] = {}
		self.problems: list[str] = []
		files: dict[str, tuple[Path, dict[str, Any]]] = {}
		roots = [mod / "gui" for mod in folders.mods]
		if folders.vanilla_gui:
			roots.append(folders.vanilla_gui)
		# A file of the mod replaces the vanilla file with the same relative path, so fill from the back.
		for root in reversed(roots):
			if root.is_dir():
				for relative, record in self._indexed(root).items():
					files[relative] = (root, record)
		self.files = {relative: root / relative for relative, (root, _) in files.items()}
		# The engine reads files in the order of their paths, and the first definition of a name stays.
		for relative in sorted(files):
			self._merge(relative, files[relative][1])
		self.engine_widgets = set(ENGINE_WIDGETS)
		for definition in list(self.types.values()):
			if definition.base not in self.types or definition.base == definition.name:
				self.engine_widgets.add(definition.base)

	def name_of(self, path: Path) -> str:
		"""The name a file goes by in messages. A file outside the known folders is read now, and its types win."""
		path = path.resolve()
		for relative, known in self.files.items():
			if known.name == path.name and known.resolve() == path:
				return relative
		record = _index_file(path, path.name)
		for name, base, blob in record["types"]:
			self.types[name] = Definition(name, base, blob, path.name)
		for name, blob in record["templates"]:
			self.templates[name] = Definition(name, "", blob, path.name)
		return path.name

	def _merge(self, relative: str, record: dict[str, Any]) -> None:
		for name, base, blob in record["types"]:
			self.types.setdefault(name, Definition(name, base, blob, relative))
		for name, blob in record["templates"]:
			self.templates.setdefault(name, Definition(name, "", blob, relative))
		for name, sizes in record["texticons"]:
			self.texticons.setdefault(name, sizes)
		for name, text in record["formats"]:
			# textformatting.gui is the game's own; the main menu brings a second set for other names
			if name.lower() not in self.formats or relative == "textformatting.gui":
				self.formats[name.lower()] = text
		self.problems += record["problems"]

	@staticmethod
	def _indexed(root: Path) -> dict[str, dict[str, Any]]:
		cache_path = cache_file("gui", str(root.resolve()))
		known = load_cache(cache_path) or {}
		fresh, changed = {}, False
		for path in root.rglob("*.gui"):
			relative = path.relative_to(root).as_posix()
			stat = path.stat()
			stamp = (stat.st_mtime_ns, stat.st_size)
			if relative in known and known[relative][0] == stamp:
				fresh[relative] = known[relative]
			else:
				fresh[relative] = (stamp, _index_file(path, relative))
				changed = True
		if changed or len(fresh) != len(known):
			save_cache(cache_path, fresh)
		return {relative: record for relative, (_, record) in fresh.items()}

	def is_widget(self, name: str) -> bool:
		return name in self.types or name in self.engine_widgets


_LOC_LINE = re.compile(r'^\s*([^\s:#"]+):\d*\s*"(.*)"')
_CUSTOM_LINE = re.compile(r"^(\w+)\s*=\s*\{|\blocalization_key\s*=\s*\"?([^\s\"}]+)")


class Localization:
	"""English text by key. The mod's files are read first and win; vanilla comes from a cache."""

	def __init__(self, folders: Folders):
		self._tables = [self._table(folder) for folder in folders.loc_folders()]
		self._mods = folders.mods
		self._custom: dict[str, list[str]] | None = None

	@staticmethod
	def _table(folder: Path) -> dict[str, str]:
		files = sorted(folder.rglob("*.yml"))
		stamp = tuple((str(path), path.stat().st_mtime_ns, path.stat().st_size) for path in files)
		cache_path = cache_file("loc", str(folder.resolve()))
		known = load_cache(cache_path)
		if known and known[0] == stamp:
			return known[1]
		table: dict[str, str] = {}
		for path in files:
			# Files in a "replace" folder override the rest, wherever they sort
			override = "replace" in path.parts
			for line in read_text(path).splitlines():
				match = _LOC_LINE.match(line)
				if match and (override or match.group(1) not in table):
					table[match.group(1)] = match.group(2)
		save_cache(cache_path, (stamp, table))
		return table

	def get(self, key: str) -> str | None:
		for table in self._tables:
			if key in table:
				return table[key]
		return None

	def custom(self, name: str) -> str | None:
		"""The longest text that GetCustom('name') may give: whichever the game picks has to fit."""
		if self._custom is None:
			self._custom = {}
			for path in (path for mod in self._mods for path in (mod / "common/customizable_localization").glob("*.txt")):
				keys: list[str] = []
				for line in read_text(path).splitlines():
					for entry, key in _CUSTOM_LINE.findall(line.split("#")[0]):
						if entry:
							keys = self._custom.setdefault(entry, [])
						else:
							keys.append(key)
		texts = [self.get(key) for key in self._custom.get(name, [])]
		return max((text for text in texts if text), key=len, default=None)
