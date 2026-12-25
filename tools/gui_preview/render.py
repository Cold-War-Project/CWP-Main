#!/usr/bin/env python3
"""Draws a Victoria 3 .gui window to a PNG without the game. See README.md in this folder."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from data import Report, Scope
from gui_parser import parse
from layout import Layout
from library import REPOSITORY, Folders, Library, Localization, read_text
from paint import Painter
from sprites import TextureStore
from text import TextEngine
from tree import Builder, Widget, find_widget


def existing_file(name: str) -> Path:
	if not Path(name).is_file():
		raise argparse.ArgumentTypeError(f"no such file: {name}")
	return Path(name)


def add_common_options(parser: argparse.ArgumentParser) -> None:
	parser.add_argument("file", type=existing_file, help=".gui file with the window")
	parser.add_argument("--data", type=existing_file, help="JSON file with the values the game would supply")
	parser.add_argument(
		"--extra", action="append", default=[], metavar="FOLDER",
		help="another mod folder (gui/, gfx/, localization/) that wins over this repository; may be repeated",
	)  # fmt: skip
	for name, what in (
		("gui", "vanilla gui folder"), ("gfx", "vanilla game folder that holds gfx/"),
		("fonts", "vanilla fonts folder"), ("loc", "vanilla localization/english folder"),
	):  # fmt: skip
		variable = f"CWP_VANILLA_{name.upper()}"
		parser.add_argument(f"--vanilla-{name}", default=os.environ.get(variable), help=f"{what} (or set {variable})")


def folders_from(options: argparse.Namespace, skins: list[str]) -> Folders:
	def folder(value: str | None) -> Path | None:
		return Path(value) if value and Path(value).is_dir() else None

	vanilla = {name: folder(getattr(options, f"vanilla_{name}")) for name in ("gui", "gfx", "fonts", "loc")}
	missing = [f"--vanilla-{name}" for name, path in vanilla.items() if path is None]
	if missing:
		print(f"no folder for {', '.join(missing)}: stand-ins are drawn, see README.md", file=sys.stderr)
	mods = [Path(extra) for extra in options.extra] + [REPOSITORY]
	found = []
	for skin in skins:
		places = [Path(skin)] + [mod / skin for mod in mods]
		found += [place for place in places if place.is_dir()][:1]
		if not any(place.is_dir() for place in places):
			print(f"skin folder not found: {skin}", file=sys.stderr)
	return Folders(mods, found, vanilla["gui"], vanilla["gfx"], vanilla["fonts"], vanilla["loc"])


def load_widget(path: Path, name: str, library: Library, scope: Scope, report: Report) -> Widget:
	"""The widget or type `name` of a file, ready to be laid out."""
	file = library.name_of(path)
	statements, problems = parse(read_text(path), file)
	for problem in problems:
		report.add("problems in the file", problem)
	found = find_widget(statements, library, name)
	if not found:
		names = sorted(
			{value for key, body, _ in statements if isinstance(body, list) for k, value, _ in body if k == "name"}
			| {entry[1][0] for key, body, _ in statements if key == "types" for entry in body[1] if entry[0] == "type"}
		)
		raise SystemExit(f"{name} is neither a widget nor a type in {path.name}. There are: {', '.join(names)}")
	kind, body, line = found
	return Builder(library, report).build(kind, body, scope, file, line)


def make_backdrop(kind: str, width: int, height: int, zoom: int) -> Image.Image:
	size = (width * zoom, height * zoom)
	if kind not in ("hud", "none"):
		return Image.open(kind).convert("RGB").resize(size, Image.Resampling.LANCZOS)
	if kind == "none":
		return Image.new("RGB", size, (38, 40, 42))
	# A dark land-and-sea pattern: enough to judge edges and see-through parts, nothing to look at
	random = np.random.default_rng(1946)
	noise = Image.fromarray((random.random((7, 12)) * 255).astype(np.uint8)).resize(size, Image.Resampling.BICUBIC)
	land = np.clip((np.asarray(noise, dtype=np.float32) / 255 - 0.45) * 9, 0, 1)[..., None]
	sea, soil = np.array([22, 33, 42], dtype=np.float32), np.array([52, 56, 42], dtype=np.float32)
	picture = Image.fromarray((sea + (soil - sea) * land).astype(np.uint8))
	hud = Image.new("RGBA", size, (0, 0, 0, 0))
	for box in hud_boxes(width, height):
		left, top, right, bottom = (round(value * zoom) for value in box)
		hud.paste((74, 74, 78, 235), (left, top, right, bottom))
		hud.paste((52, 52, 56, 235), (left + zoom, top + zoom, right - zoom, bottom - zoom))
	return Image.alpha_composite(picture.convert("RGBA"), hud).convert("RGB")


def hud_boxes(width: int, height: int) -> list[tuple[float, float, float, float]]:
	"""Where the game's own interface stands, measured at 1920x1080 and kept at the screen edges."""
	middle = width / 2
	return [
		(0, 0, 712, 90),  # flag, resources
		(720, 0, 1420, 66),  # "Current Situation" button, alerts, proposals: up to ten of them
		(middle - 35, 175, middle + 35, 237),  # "Paused"
		(width - 440, 0, width, 145),  # date, speed, construction
		(0, 184, 50, 853),  # sidebar
		(width - 365, 150, width, height - 42),  # outliner
		(middle - 230, height - 80, middle + 230, height),  # map lenses
		(0, height - 135, 80, height),  # hourglass
	]


def outside_window(root: Widget, report: Report) -> None:
	"""Report widgets that stick out of the window they belong to."""

	def check(widget: Widget, x: float, y: float, zoom: float, limits: tuple[float, float, float, float]) -> None:
		if not widget.visible:
			return
		x, y = x + widget.pos[0] * zoom, y + widget.pos[1] * zoom
		zoom *= widget.scale
		width, height = widget.size[0] * zoom, widget.size[1] * zoom
		seen = widget.text_layout or widget.props.get("texture") or widget.backgrounds
		over = max(limits[0] - x, limits[1] - y, x + width - limits[2], y + height - limits[3])
		if over > 1 and seen and width and height and not widget.flag("allow_outside"):
			report.add(
				"sticks out of the window",
				f"{widget.name} by {over:.0f} px ({widget.file}:{widget.line}): "
				f"{width:.0f}x{height:.0f} at {x - limits[0]:.0f},{y - limits[1]:.0f}",
			)
			return
		if widget.flag("scissor") or widget.flag("allow_outside") or widget.base == "scrollarea":
			return
		for child in widget.children:
			check(child, x, y, zoom, limits)

	window, x, y = window_of(root)
	for child in window.children:
		check(child, x, y, window.scale, (x, y, x + window.size[0], y + window.size[1]))


def window_of(root: Widget) -> tuple[Widget, float, float]:
	"""The first widget from the outside with a background of its own: that is what the player sees as the window."""
	widget, x, y = root, root.pos[0], root.pos[1]
	while not widget.backgrounds and not widget.props.get("texture"):
		seen = [child for child in widget.children if child.visible and child.size[0] and child.size[1]]
		if len(seen) != 1:
			break
		widget = seen[0]
		x, y = x + widget.pos[0], y + widget.pos[1]
	return widget, x, y


def print_report(report: Report, library: Library, limit: int = 40) -> None:
	own = report.lines.get("problems in the file", ())
	for problem in library.problems:
		if problem not in own:
			report.add("problems in loaded files", problem)
	for topic, lines in report.lines.items():
		print(f"\n{topic} ({len(lines)}):", file=sys.stderr)
		for line in lines[:limit]:
			print(f"  {line}", file=sys.stderr)
		if len(lines) > limit:
			print(f"  ... and {len(lines) - limit} more", file=sys.stderr)


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	add_common_options(parser)
	parser.add_argument("widget", help="name of a widget in the file, or of a type")
	parser.add_argument("-o", "--output", default="preview.png")
	parser.add_argument("--skin", action="append", default=[], help="skin folder, for example gfx/skins/cwp_war_room")
	parser.add_argument("--size", default="1920x1080", help="screen size (default 1920x1080)")
	parser.add_argument("--backdrop", default="hud", help="hud, none or a picture (default hud)")
	parser.add_argument("--at", help="x,y of the top left corner, instead of the widget's own place")
	parser.add_argument("--scale", type=int, choices=(1, 2), default=1, help="output pixels per screen pixel")
	parser.add_argument("--boxes", action="store_true", help="outline every widget with its name")
	parser.add_argument("--crop", action="store_true", help="save only the window with a small margin")
	options = parser.parse_args()

	width, height = Scope.screen = tuple(int(part) for part in options.size.lower().split("x"))
	report = Report()
	library = Library(folders_from(options, options.skin))
	scope = Scope.from_file(options.data, report)
	root = load_widget(options.file, options.widget, library, scope, report)

	textures = TextureStore(library.folders, report)
	texts = TextEngine(library, Localization(library.folders), textures, report)
	at = tuple(float(part) for part in options.at.split(",")) if options.at else None
	Layout(texts, textures, report).run(root, (width, height), at)
	outside_window(root, report)

	painter = Painter(make_backdrop(options.backdrop, width, height, options.scale), texts, textures, report, options.scale)
	painter.paint(root)
	if options.boxes:
		painter.draw_outlines()
	picture = painter.image()
	if options.crop:
		window, x, y = window_of(root)
		box = (x - 12, y - 12, x + window.size[0] + 12, y + window.size[1] + 12)
		limits = (0, 0, width, height)
		cut = [max(0, box[0]), max(0, box[1]), min(limits[2], box[2]), min(limits[3], box[3])]
		picture = picture.crop(tuple(round(value * options.scale) for value in cut))
	picture.save(options.output)
	print_report(report, library)
	print(options.output)


if __name__ == "__main__":
	main()
