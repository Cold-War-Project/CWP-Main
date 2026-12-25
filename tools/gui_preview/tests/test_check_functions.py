"""Tests for check_functions.py with a small list of functions of our own: no file of the game is needed."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))

import check_functions as cf  # noqa: E402

LIST = "\n\n-----------------------\n\n".join([
	"Nation\nDefinition type: Type",
	"Nation.GetName\nDefinition type: Function\nReturn type: CString",
	"Nation.GetSize\nDefinition type: Function\nReturn type: CFixedPoint",
	"Nation.GetRank\nDefinition type: Function\nReturn type: int32",
	"Nation.GetRuler\nDefinition type: Promote\nReturn type: Nation",
	"Nation.AccessSelf\nDefinition type: Promote\nReturn type: Nation",
	"Nation.GetAlly( Arg0 )\nDefinition type: Promote\nReturn type: Nation",
	"City\nDefinition type: Type",
	"City.GetNation\nDefinition type: Promote\nReturn type: Nation",
	"Nation.GetCities\nDefinition type: Function\nReturn type: [unregistered]",
	"Nation.IsAtWarWith( Arg0 )\nDefinition type: Function\nReturn type: bool",
	"GetNation\nDefinition type: Global promote\nReturn type: Nation",
	"GetNation\nDefinition type: Global function\nReturn type: [unregistered]",
	"Not( Arg0 )\nDefinition type: Global function\nReturn type: bool",
	"EqualTo_int32( Arg0, Arg1 )\nDefinition type: Global function\nReturn type: bool",
	"SelectLocalization( Arg0, Arg1, Arg2 )\nDefinition type: Global function\nReturn type: CString",
])


class Functions(unittest.TestCase):
	@classmethod
	def setUpClass(cls):
		cls.folder = tempfile.TemporaryDirectory()
		Path(cls.folder.name, "data_types_test.txt").write_text(LIST, encoding="utf-8")
		cls.lists = cf.load(cls.folder.name)

	@classmethod
	def tearDownClass(cls):
		cls.folder.cleanup()

	def faults(self, chain, is_text=False):
		return cf.check_one(chain, *self.lists, is_text)

	def test_right_chains(self):
		for chain in ("GetNation.GetName", "Nation.GetSize|0", "Not(GetNation.IsAtWarWith(GetNation))",
				"EqualTo_int32(Nation.GetRank, '(int32)3')", "SelectLocalization(GetNation.IsAtWarWith(GetNation), 'a', 'b')"):
			self.assertEqual(self.faults(chain), [], chain)

	def test_unknown_function(self):
		self.assertEqual(self.faults("GetNation.GetNmae"), ["Nation has no GetNmae"])
		self.assertEqual(self.faults("GetNtaion.GetName"), ["there is no GetNtaion"])

	def test_wrong_types_and_counts(self):
		self.assertEqual(self.faults("EqualTo_int32(GetNation.GetSize, '(int32)3')"), ["EqualTo_int32 compares int32, but gets CFixedPoint"])
		self.assertEqual(self.faults("Not(GetNation.GetName)"), ["Not needs yes or no, but gets CString"])
		self.assertEqual(self.faults("GetNation.IsAtWarWith"), ["Nation.IsAtWarWith takes 1 argument(s), here 0"])

	def test_faults_seen_in_a_launch(self):
		self.assertEqual(self.faults("Not('(CVector4f){1 0 0 1}')")[0], "the game cannot read a written CVector4f")
		self.assertTrue(any("cannot follow" in f for f in self.faults("GetStateRegion('STATE_X').GetLargestStateInRegion.HasOccupation")))

	def test_written_values(self):
		self.assertEqual(self.faults("EqualTo_int32(Nation.GetRank, '(int32)1.5')"), ["'1.5' is no int32"])
		self.assertEqual(self.faults("Not('(bool)yes')"), [])

	def test_nothing_is_skipped_silently(self):
		def found(name, content):
			with tempfile.TemporaryDirectory() as d:
				path = Path(d, name)
				path.write_text(content, encoding="utf-8")
				return [(n, f) for n, f, _ in cf.check_file(str(path), *self.lists, {})]

		fault, open_end = "Nation has no GetNmae", cf.OPEN
		self.assertEqual(found("a.gui", "visible = [GetNation.GetNmae]\n"), [(1, fault)])
		self.assertEqual(found("a.gui", 'text = "two\nlines [GetNation.GetNmae]"\n'), [(1, fault)])
		self.assertEqual(found("a.gui", 'size = { @[width / 2] 3 } text = "[GetNation.GetName"\n'), [(1, open_end)])
		self.assertEqual(found("a_l_english.yml", " a: \"[ and [GetNation.GetNmae]\"\n"), [(1, open_end), (1, fault)])
		self.assertEqual(found("a_l_english.yml", " a'b: \"[SelectLocalization(GetNation.IsAtWarWith(GetNation), '[GetNation.GetNmae]', '')]\"\n"), [(1, fault)])

	def test_datacontext_of_its_own_kind(self):
		def lines(content):
			with tempfile.TemporaryDirectory() as d:
				path = Path(d, "a.gui")
				path.write_text(content, encoding="utf-8")
				return [n for n, f, _ in cf.check_file(str(path), *self.lists, {}) if "must not begin with Nation" in f]

		self.assertEqual(lines('w = {\n\tdatacontext = "[Nation.GetRuler]"\n}\n'), [2])
		self.assertEqual(lines('datacontext = "[GetNation.GetAlly(Nation.GetRuler)]"\n'), [1])
		self.assertEqual(lines('w = { text = "#v 1#!" datacontext = "[Nation.GetRuler]" }\n'), [1])
		self.assertEqual(lines('datacontext = "[City.GetNation]"\ntext = "a"\ndatacontext = "[Nation.GetRuler]"\n'), [3])
		for right in ('datacontext = "[City.GetNation.GetRuler]"', 'datacontext = "[GetNation.GetRuler]"', 'datacontext = "[Nation]"',
				'datacontext = "[Nation.AccessSelf]"', 'text = "[Nation.GetRuler.GetName]"', '# datacontext = "[Nation.GetRuler]"'):
			self.assertEqual(lines(right + "\n"), [], right)

	def test_stops_where_the_list_ends(self):
		self.assertEqual(self.faults("GetNation.GetCities.Anything.Goes"), [])
		self.assertEqual(self.faults("$WHO$.GetName", is_text=True), [])
		self.assertEqual(self.faults("concept_legitimacy", is_text=True), [])

	def test_files(self):
		with tempfile.TemporaryDirectory() as d:
			gui = Path(d, "a.gui")
			gui.write_text('\ufeffw = {\n\t# text = "[GetNation.GetNmae]"\n\ttext = "[GetNation.GetNmae]"\n}\n', encoding="utf-8")
			text = Path(d, "a_l_english.yml")
			text.write_text('\ufeffl_english:\n a: "In [GetNation.GetName], [GetNation.GetSzie|0] people"\n', encoding="utf-8")
			self.assertEqual([(n, f) for n, f, _ in cf.check_file(str(gui), *self.lists, {})], [(3, "Nation has no GetNmae")])
			self.assertEqual([(n, f) for n, f, _ in cf.check_file(str(text), *self.lists, {})], [(2, "Nation has no GetSzie")])


if __name__ == "__main__":
	unittest.main()
