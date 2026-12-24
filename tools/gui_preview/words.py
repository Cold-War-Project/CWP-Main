#!/usr/bin/env python3
"""Lists every piece of text a player sees at once on a screen, with its words counted.

House rule: every word on a screen must fight for its life. Numbers, icons and data the game fills in do not count
as words, the longest text of a GetCustom does; tooltips are not listed.
"""

from __future__ import annotations

import argparse
import re

from data import Report, Scope
from gui_parser import parse
from layout import Layout
from library import Library, Localization, read_text
from render import add_common_options, folders_from, load_widget, print_report
from sprites import TextureStore
from text import CUSTOM_FUNCTION, Style, TextEngine
from tree import Widget

_STYLE = Style("", 17)
_WORD = re.compile(r"[^\W\d_][\w'’.-]*")


def count_words(texts: TextEngine, source: str) -> int:
	"""Words that stand in the localization itself: without [data], numbers, icons and formats."""

	def custom_text(match: re.Match[str]) -> str:
		custom = CUSTOM_FUNCTION.search(match.group(1).strip())
		return (texts.loc.custom(custom.group(1)) if custom else None) or ""

	for _ in range(5):  # texts inside texts
		source = re.sub(r"\$([^$|]+)(?:\|[^$]*)?\$", lambda match: texts.loc.get(match.group(1)) or "", source)
		source = re.sub(r"\[([^\]|]*GetCustom\([^\]|]*)(?:\|[^\]]*)?\]", custom_text, source)
	source = re.sub(r"\[[^\]]*\]|@[^!\s]+!|#!|#[A-Za-z_][^\s#!]*|\\n", " ", source)
	return len(_WORD.findall(source))


def visible_texts(root: Widget, texts: TextEngine) -> list[tuple[str, str, int]]:
	"""(key, what the player reads, words) for every visible widget with text, top to bottom."""
	found: list[tuple[float, float, str, str, int]] = []

	def visit(widget: Widget, x: float, y: float) -> None:
		if not widget.visible or widget.number("alpha", 1.0) <= 0.003:
			return
		x, y = x + widget.pos[0], y + widget.pos[1]
		source, key = texts.widget_text(widget.props, widget.scope)
		if source.strip():
			shown = texts.plain(source, _STYLE, widget.scope).replace("\n", " / ").strip()
			spoken = widget.scope.evaluate(source) if source.startswith("[") else source
			spoken = (texts.loc.get(spoken) or spoken) if isinstance(spoken, str) else ""
			found.append((y, x, key, shown, count_words(texts, spoken)))
		scrolled = widget.parts.get("scrollwidget")
		for child in widget.children + (scrolled.children if scrolled else []):
			visit(child, x, y)

	visit(root, 0.0, 0.0)
	return [(key, shown, words) for _, _, key, shown, words in sorted(found, key=lambda entry: entry[:2])]


def main() -> None:
	parser = argparse.ArgumentParser(description=__doc__)
	add_common_options(parser)
	parser.add_argument("names", nargs="*", help="widgets or types; without a name every widget of the file")
	parser.add_argument("--size", default="1920x1080", help="screen size (default 1920x1080)")
	options = parser.parse_args()

	report = Report()
	library = Library(folders_from(options, []))
	textures = TextureStore(library.folders, report)
	texts = TextEngine(library, Localization(library.folders), textures, report)
	statements, _ = parse(read_text(options.file))
	names = options.names
	if not names:
		for key, value, _ in statements:
			if key and isinstance(value, list) and library.is_widget(key):
				names.append(next((inner for inner_key, inner, _ in value if inner_key == "name"), key))
	total = 0
	for name in names:
		root = load_widget(options.file, name, library, Scope.from_file(options.data, report), report)
		Layout(texts, textures, report).run(
			root, tuple(int(part) for part in options.size.lower().split("x"))
		)
		entries = visible_texts(root, texts)
		words = sum(entry[2] for entry in entries)
		total += words
		print(f"{name}: {words} words in {len(entries)} texts")
		for key, shown, count in entries:
			print(f"  {count:3}  {shown}" + (f"   ({key})" if key != shown else ""))
	if len(names) > 1:
		print(f"all together: {total} words")
	wanted = {"assumed true", "assumed false", "text keys without English text"}
	report.lines = {topic: lines for topic, lines in report.lines.items() if topic in wanted}
	print_report(report, library)


if __name__ == "__main__":
	main()
