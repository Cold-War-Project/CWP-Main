"""Tests that run without any vanilla files: python3 -m unittest discover tools/gui_preview/tests"""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

from data import UNKNOWN, Report, Scope  # noqa: E402
from gui_parser import parse  # noqa: E402
from layout import Layout, progress  # noqa: E402
from library import REPOSITORY, Folders, Library, Localization, read_text  # noqa: E402
from paint import Painter  # noqa: E402
from sprites import STRETCHED, TILED, Layer, Texture, TextureStore, draw_sprite  # noqa: E402
from text import Style, TextEngine, format_value  # noqa: E402
from tree import Builder, Widget, find_widget  # noqa: E402
from words import count_words  # noqa: E402

DATA = {
	"values": {"test_share": 0.25},
	"vars": {"test_tab": "open"},
	"scripted": {"test_sgui": {"IsValid": False}},
	"lists": {"GetGlobalList('test_list')": [{"Country.GetName": "Ghana"}, {"Country.GetName": "Mali"}, {}]},
}


class ExampleWindow(unittest.TestCase):
	"""tests/example.gui, built, laid out and painted."""

	@classmethod
	def setUpClass(cls) -> None:
		cls.folder = tempfile.TemporaryDirectory()
		root = Path(cls.folder.name)
		(root / "gui").mkdir()
		(root / "gui/example.gui").write_bytes((HERE / "example.gui").read_bytes())
		(root / "localization/english").mkdir(parents=True)
		texts = 'l_english:\n test_short:0 "Two words"\n test_long: "Three words, $test_number$"\n test_number: "#v 5#!"\n'
		(root / "localization/english/test_l_english.yml").write_text(texts, encoding="utf-8-sig")
		(root / "common/customizable_localization").mkdir(parents=True)
		entries = "".join(f"\ttext = {{ localization_key = test_{name} }}\n" for name in ("short", "long"))
		(root / "common/customizable_localization/test.txt").write_text(f"test_custom = {{\n{entries}}}\n")
		pictures = root / "gfx/interface/test"
		pictures.mkdir(parents=True)
		Image.new("RGBA", (12, 12), (200, 200, 200, 255)).save(pictures / "frame.png")
		Image.new("RGBA", (4, 4), (255, 255, 255, 255)).save(pictures / "white.png")
		Image.new("RGBA", (4, 4), (0, 0, 0, 255)).save(pictures / "black.png")
		cls.report = Report()
		# The repository comes second for its fonts only; the window itself needs nothing from it
		library = Library(Folders([root, REPOSITORY]))
		statements, problems = parse(read_text(root / "gui/example.gui"), "example.gui")
		assert not problems, problems
		found = find_widget(statements, library, "test_window")
		assert found
		cls.window = Builder(library, cls.report).build(found[0], found[1], Scope(DATA, None, cls.report), "example.gui")
		cls.textures = TextureStore(library.folders, cls.report)
		cls.texts = TextEngine(library, Localization(library.folders), cls.textures, cls.report)
		Layout(cls.texts, cls.textures, cls.report).run(cls.window, (800, 600))

	@classmethod
	def tearDownClass(cls) -> None:
		cls.folder.cleanup()

	def named(self, name: str) -> Widget:
		return next(widget for widget in self.window.walk() if widget.props.get("name") == name)

	def label(self, name: str) -> str:
		return next(w for w in self.named(name).walk() if w.props.get("name") == "card_label").props["raw_text"]

	def test_requested_window_is_built_although_closed(self) -> None:
		self.assertFalse(self.window.flag("visible"))
		self.assertTrue(self.window.visible and self.window.children)

	def test_overrides(self) -> None:
		self.assertEqual(self.label("first"), "default")
		self.assertEqual(self.label("second"), "red")
		self.assertEqual(self.label("fourth"), "outermost")
		self.assertEqual(self.named("second").backgrounds[0].props["color"], ["1", "0", "0", "1"])
		self.assertNotIn("color", self.named("first").backgrounds[0].props)

	def test_own_property_beats_template(self) -> None:
		self.assertEqual(self.named("card_label").props["fontsize"], "12")

	def test_flow_skips_invisible(self) -> None:
		self.assertFalse(self.named("third").visible)
		self.assertEqual([self.named(name).pos[0] for name in ("first", "second", "fourth")], [0, 130, 260])
		self.assertEqual(self.named("cards").size, [380, 40])

	def test_hbox_stretch(self) -> None:
		self.assertEqual([self.named(name).size[0] for name in ("fixed", "wide", "narrow")], [60, 200, 100])
		self.assertEqual([self.named(name).pos[0] for name in ("fixed", "wide", "narrow")], [0, 60, 260])

	def test_hbox_shares_whole_pixels(self) -> None:
		self.assertEqual([self.named(f"{name}_third").size[0] for name in ("left", "middle", "right")], [33, 34, 33])

	def test_hidden_is_reported(self) -> None:
		hidden = [line for line in self.report.lines["hidden, visible is false"] if "third" in line]
		self.assertEqual(len(hidden), 1)
		self.assertIn("[GetVariableSystem.HasValue('test_tab', 'closed')]", hidden[0])

	def test_line_breaks_after_a_hyphen(self) -> None:
		style = Style("EBGaramond", 17)
		width = self.texts.fonts.width(style, "All-German all-")
		laid = self.texts.fit("All-German all-German", style, self.window.scope, width, None, True, None)
		self.assertEqual(["".join(run.text for run in line.runs) for line in laid.lines], ["All-German all-", "German"])

	def test_longest_custom_text_stands_in(self) -> None:
		source = "[GetPlayer.GetCustom('test_custom')]"
		self.assertEqual(self.texts.plain(source, Style("", 17), self.window.scope), "Three words, 5")
		self.assertEqual(count_words(self.texts, source), 2)

	def test_grid_wraps(self) -> None:
		grid = self.named("grid")
		self.assertEqual([child.pos for child in grid.children], [[0, 0], [50, 0], [0, 20]])
		self.assertEqual(grid.size, [100, 40])
		item = grid.children[1].children[0]
		self.assertEqual(self.texts.plain(item.props["raw_text"], Style("", 17), item.scope), "Mali")

	def test_what_flickers_or_blinks_is_drawn_lit(self) -> None:
		self.assertEqual(self.named("flicker").number("alpha"), 0.9)
		self.assertEqual(self.named("stuck").number("alpha"), 0)
		self.assertEqual(self.named("blinker").number("alpha"), 0.7)

	def test_anchor_and_percent(self) -> None:
		bar = self.named("bar")
		self.assertEqual(bar.size, [200, 10])
		self.assertEqual(bar.pos, [100, 280])

	def pixels(self) -> np.ndarray:
		painter = Painter(Image.new("RGB", (800, 600), (30, 30, 30)), self.texts, self.textures, self.report, 1)
		painter.paint(self.window)
		return np.asarray(painter.image())

	def test_upright_bars_fill_from_the_bottom(self) -> None:
		pixels = self.pixels()
		for name, marker, column, filled_rows, empty_rows in (
			("upright", "upright_marker", 445, (226, 249), (151, 224)),
			("upright_inverted", "inverted_marker", 465, (151, 174), (176, 249)),
		):
			bar, at = self.named(name), next(iter(self.named(name).parts["marker"].children))
			self.assertEqual(at.props["name"], marker)
			self.assertEqual(at.pos[1], 75 if name == "upright" else 25)
			self.assertEqual(at.size, [10, 2])
			self.assertEqual(bar.size, [10, 100])
			for row in filled_rows:
				self.assertEqual(tuple(pixels[row, column]), (255, 255, 255), (name, row))
			for row in empty_rows:
				self.assertEqual(tuple(pixels[row, column]), (0, 0, 0), (name, row))

	def test_a_round_bar_ignores_max(self) -> None:
		self.assertEqual(progress(self.named("round")), 1)
		self.pixels()
		self.assertTrue(any("`max`" in topic for topic in self.report.lines))

	def test_a_bar_that_would_grow_is_reported(self) -> None:
		self.assertEqual(len(next(lines for topic, lines in self.report.lines.items() if "would grow" in topic)), 1)

	def test_picture(self) -> None:
		pixels = self.pixels()
		self.assertEqual(tuple(pixels[335, 205]), (255, 255, 255))  # filled quarter of the bar
		self.assertEqual(tuple(pixels[335, 300]), (0, 0, 0))
		self.assertEqual(tuple(pixels[63, 112]), (200, 200, 200))  # first card
		self.assertEqual(tuple(pixels[63, 242]), (200, 0, 0))  # second card, tinted
		self.assertEqual(tuple(pixels[58, 109]), (200, 200, 200))  # background margin reaches outside the card
		self.assertEqual(tuple(pixels[160, 310]), (54, 54, 54))  # red icon in a disabled button: grey
		self.assertEqual(tuple(pixels[10, 10]), (30, 30, 30))


class Braces(unittest.TestCase):
	def problems(self, text: str) -> str:
		return " ".join(parse(text, "x.gui")[1])

	def test_balanced(self) -> None:
		self.assertEqual(self.problems("widget = {\n\tsize = { 1 2 } # }\n}\n"), "")

	def test_never_closed(self) -> None:
		text = "widget = {\n\ticon = {\n\t\tsize = { 1 2 }\n\tbutton = {\n\t}\n}\n"
		self.assertIn("1 { never closed; the } of line 6 closes the { of line 2", self.problems(text))

	def test_too_many(self) -> None:
		text = "widget = {\n\ticon = { size = { 1 2 } } }\n\tbutton = {\n\t}\n}\n"
		self.assertIn("1 } too many; line 3 is indented", self.problems(text))


class Expressions(unittest.TestCase):
	def setUp(self) -> None:
		self.report = Report()
		raw = {
			"values": {"points": 3, "Country\\.Get.*": "Ghana", "Scope.IsOpen": False},
			"vars": {"cwp_window": "space"},
			"scripted": {"off_sgui": False, "greyed_sgui": {"IsValid": False}},
			"lists": {"GetGlobalList('some')": 2},
		}
		self.scope = Scope(raw, None, self.report)

	def test_values(self) -> None:
		expected = {
			"[GetVariableSystem.HasValue( 'cwp_window', 'space' )]": True,
			"[Not(GetVariableSystem.Exists('other'))]": True,
			"[GetPlayer.MakeScope.ScriptValue('points')|0]": 3,
			"[GreaterThan_CFixedPoint(GetPlayer.MakeScope.Var('points').GetValue, '(CFixedPoint)2.5')]": True,
			"[GetPlayer.MakeScope.Var('missing').IsSet]": False,
			"[Country.GetNameNoFormatting]": "Ghana",
			"[And(IsAnything, Scope.IsOpen)]": False,
			"[GetScriptedGui('off_sgui').IsShown(GuiScope.End)]": False,
			"[GetScriptedGui('greyed_sgui').IsShown(GuiScope.End)]": True,
			"[GetScriptedGui('greyed_sgui').IsValid(GuiScope.End)]": False,
			"[Select_CVector4f(Scope.IsOpen, '(CVector4f){1 1 1 1}', '(CVector4f){0 0 0 1}')]": [0, 0, 0, 1],
			"[IsDataModelEmpty(GetGlobalList('some'))]": False,
			"[TransparentIfFalse(Scope.IsOpen)]": 0.0,
		}
		for expression, value in expected.items():
			self.assertEqual(self.scope.evaluate(expression), value, expression)

	def test_unknown_counts_as_true_and_is_reported(self) -> None:
		self.assertIs(self.scope.evaluate("[IsAnything]"), UNKNOWN)
		self.assertTrue(self.scope.truth("[And(IsAnything, Not(Scope.IsOpen))]"))
		self.assertFalse(self.scope.truth("[Not(IsAnything)]"))
		self.assertEqual(self.scope.evaluate("[SelectLocalization(IsAnything, 'one', 'two')]"), "one")
		self.assertFalse(self.scope.truth("[IsDataModelEmpty(GetGlobalList('unknown'))]"))
		self.assertEqual(self.report.lines["assumed true"], ["IsAnything"])

	def test_a_number_as_a_row_of_empty_items(self) -> None:
		for number, count in (("GetPlayer.MakeScope.ScriptValue('points')", 3), ("'(CFixedPoint)0'", 0)):
			items = self.scope.items(f"[DataModelRepeatedItem(FixedPointToInt({number}))]")
			self.assertEqual(items, [None] * count)
		self.assertEqual(self.report.lines, {})

	def test_a_screen_smaller_than_the_drawing_shrinks_it(self) -> None:
		self.addCleanup(setattr, Scope, "screen", Scope.screen)
		Scope.screen = (1600, 1200)
		inside = "[ScaleToFitElementInside('(int32)3200', '(int32)1200')]"
		self.assertEqual(self.scope.evaluate(inside), 0.5)
		self.assertEqual(self.scope.evaluate(inside.replace("Inside", "Outside")), 1.0)
		self.assertEqual(self.scope.evaluate(f"[Min_float('(float)0.25', {inside[1:-1]})]"), 0.25)

	def test_a_variable_is_read_from_the_kind_of_object_that_is_asked(self) -> None:
		objects = {
			"base": {"State.GetName": "Luzon", "strength": 5},
			"owner": {"Country.GetName": "Philippines", "wealth": 7},
		}
		state = Scope({"objects": objects}, None, self.report).for_object("@base")
		country = state.for_object("@owner")
		self.assertEqual(country.evaluate("[State.MakeScope.Var('strength').GetValue]"), 5)
		self.assertIs(country.truth("[Country.MakeScope.Var('strength').IsSet]"), False)
		self.assertEqual(country.evaluate("[Country.MakeScope.Var('wealth').GetValue]"), 7)

	def test_an_item_of_a_list_is_its_scope(self) -> None:
		objects = {
			"colony": {"Country.GetName": "Kenya", "Country.GetOverlord": "@ruler"},
			"ruler": {"Country.GetName": "Great Britain"},
		}
		pole = Scope({"objects": objects}, None, self.report).for_item("@colony", 0).with_context("[Scope.GetCountry]")
		self.assertEqual(pole.evaluate("[Country.GetName]"), "Kenya")
		self.assertEqual(pole.with_context("[Scope.GetCountry.GetOverlord]").evaluate("[Country.GetName]"), "Great Britain")
		self.assertEqual(self.report.lines, {})
		pole.with_context("[Country.GetOverlord]")
		self.assertEqual([*self.report.lines.values()], [["[Country.GetOverlord]"]])

	def test_number_formats(self) -> None:
		cases = {(4566, "0"): "4566", (4566, ""): "4566", (0.4, "%0"): "40%", (3370, "D"): "3.37K", (12, "+"): "+12"}
		for (value, number_format), shown in cases.items():
			self.assertEqual(format_value(value, number_format)[0], shown)

	def test_the_game_interface_stands_as_in_normal_play(self) -> None:
		self.assertTrue(self.scope.truth("[And( IsInGame, Not( IsPauseMenuShown ))]"))
		self.assertFalse(self.scope.truth("[InformationPanelBar.IsPanelOpen( 'politics' )]"))
		self.assertTrue(self.scope.truth("[InformationPanel.IsTabSelected('default')]"))
		self.assertFalse(self.scope.truth("[InformationPanel.IsTabSelected('pops')]"))
		given = Scope({"values": {"IsPauseMenuShown": True}}, None, self.report)
		self.assertFalse(given.truth("[Not(IsPauseMenuShown)]"))


class Sprites(unittest.TestCase):
	def setUp(self) -> None:
		# Columns 0..9 tell where a pixel comes from
		row = np.arange(10, dtype=np.float32) / 10
		pixels = np.ones((10, 10, 4), dtype=np.float32)
		pixels[..., 0] = row[None, :]
		self.texture = Texture(pixels, has_mips=False)

	@staticmethod
	def centres(count: int) -> np.ndarray:
		return (np.arange(count) + 0.5) / count

	def draw(self, kind: int, width: int) -> list[float]:
		layer = Layer(self.texture, kind=kind, border=(2, 2, 2, 2))
		drawn = draw_sprite(layer, [], self.centres(width), self.centres(10), (width, 10), 1)
		return list(np.round(drawn[5, :, 0] * 10, 2))

	def test_tiled_repeats_the_middle(self) -> None:
		self.assertEqual(self.draw(TILED, 16), [0, 1, 2, 3, 4, 5, 6, 7, 2, 3, 4, 5, 6, 7, 8, 9])

	def test_stretched_keeps_the_borders(self) -> None:
		drawn = self.draw(STRETCHED, 20)
		self.assertEqual(drawn[:2] + drawn[-2:], [0, 1, 8, 9])
		self.assertTrue(all(before <= after for before, after in zip(drawn, drawn[1:])))

	def test_frames(self) -> None:
		layer = Layer(self.texture, frame=2, frame_size=(5, 10))
		drawn = draw_sprite(layer, [], self.centres(5), self.centres(10), (5, 10), 1)
		self.assertAlmostEqual(float(drawn[0, 0, 0]), 0.5, 5)


if __name__ == "__main__":
	unittest.main()
