"""Reads Clausewitz/Jomini .gui text into nested Python lists.

A file becomes a list of statements. A statement is (key, value, line):

	key = value              ("text", "cwp_orbits", 4)
	key = { ... }            ("size", [(None, "100%", 3), (None, "40", 3)], 3)
	a bare value in a list   (None, "100%", 3)
	block "x" { ... }        ("block", (name, body), 7), the same for blockoverride and template
	types X { ... }          ("types", (name, body), 1)
	type a = b { ... }       ("type", (name, base, body), 9)
	color = hsv { ... }      ("color", ("hsv", body), 5)

File constants (@name = 5, @[name * 2]) are replaced while reading, because the engine keeps them local to
their file too.
"""

from __future__ import annotations

import ast
import operator
import re
from typing import Any

Statement = tuple[Any, Any, int]

_TOKEN = re.compile(r'"((?:[^"\\]|\\.)*)"|#[^\n]*|([{}=])|(@\[[^\]]*\])|([^\s{}="#]+)')
_QUOTED, _PUNCT, _EXPRESSION, _WORD = 1, 2, 3, 4
_NAMED_BLOCKS = {"block", "blockoverride", "template", "local_template", "types"}
_COLOR_SPACES = {"hsv", "hsv360", "rgb", "hex"}
_OPERATORS = {
	ast.Add: operator.add,
	ast.Sub: operator.sub,
	ast.Mult: operator.mul,
	ast.Div: operator.truediv,
	ast.Mod: operator.mod,
	ast.USub: operator.neg,
	ast.UAdd: operator.pos,
}


def format_number(value: float) -> str:
	return str(int(value)) if float(value).is_integer() else repr(round(value, 6))


def evaluate_arithmetic(text: str, names: dict[str, str]) -> float:
	"""The arithmetic inside @[...]: numbers, constants, + - * / % and brackets."""

	def walk(node: ast.AST) -> float:
		if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
			return node.value
		if isinstance(node, ast.Name):
			return float(names[node.id])
		if isinstance(node, ast.BinOp):
			return _OPERATORS[type(node.op)](walk(node.left), walk(node.right))
		if isinstance(node, ast.UnaryOp):
			return _OPERATORS[type(node.op)](walk(node.operand))
		raise ValueError(f"unsupported expression: {text}")

	return walk(ast.parse(text.replace("@", "").strip(), mode="eval").body)


def _tokenize(text: str) -> list[tuple[int, str, int]]:
	tokens = []
	line, last = 1, 0
	for match in _TOKEN.finditer(text):
		start = match.start()
		line += text.count("\n", last, start)
		last = start
		if match.lastindex is not None:
			tokens.append((match.lastindex, match.group(match.lastindex), line))
	return tokens


class _Reader:
	def __init__(self, tokens: list[tuple[int, str, int]], file: str):
		self.tokens = tokens
		self.file = file
		self.at = 0
		self.constants: dict[str, str] = {}
		self.problems: list[str] = []

	def _is_punct(self, offset: int, sign: str) -> bool:
		index = self.at + offset
		return index < len(self.tokens) and self.tokens[index][0] == _PUNCT and self.tokens[index][1] == sign

	def _resolve(self, kind: int, text: str, line: int) -> str:
		if kind == _EXPRESSION:
			try:
				return format_number(evaluate_arithmetic(text[2:-1], self.constants))
			except (KeyError, ValueError, SyntaxError, ZeroDivisionError) as error:
				self.problems.append(f"{self.file}:{line}: cannot work out {text} ({error})")
				return "0"
		if kind == _WORD and text.startswith("@") and len(text) > 1:
			if text[1:] in self.constants:
				return self.constants[text[1:]]
			self.problems.append(f"{self.file}:{line}: constant {text} is not set in this file")
			return "0"
		return text

	def _body(self) -> list[Statement]:
		self.at += 1  # the opening brace
		return self.statements()

	def _value(self, line: int) -> Any:
		if self.at >= len(self.tokens):
			return ""
		if self._is_punct(0, "{"):
			return self._body()
		if self._is_punct(0, "}"):
			return ""
		kind, text, _ = self.tokens[self.at]
		self.at += 1
		if kind == _WORD and text.lower() in _COLOR_SPACES and self._is_punct(0, "{"):
			return (text.lower(), self._body())
		return self._resolve(kind, text, line)

	def statements(self) -> list[Statement]:
		out: list[Statement] = []
		tokens, count = self.tokens, len(self.tokens)
		while self.at < count:
			kind, text, line = tokens[self.at]
			if kind == _PUNCT:
				if text == "}":
					self.at += 1
					return out
				if text == "{":
					out.append((None, self._body(), line))
				else:
					self.at += 1
				continue
			self.at += 1

			if text in _NAMED_BLOCKS and kind == _WORD:
				# vanilla also has the odd spelling `block = "name" { }`
				skip = 1 if self._is_punct(0, "=") else 0
				if self.at + skip < count and tokens[self.at + skip][0] in (_WORD, _QUOTED):
					name = tokens[self.at + skip][1]
					end = skip + 1
					if self._is_punct(end, "="):
						end += 1
					if self._is_punct(end, "{"):
						self.at += end
						out.append((text, (name, self._body()), line))
						continue
			if text == "type" and kind == _WORD and self._is_punct(1, "="):
				name = tokens[self.at][1]
				self.at += 2
				base = tokens[self.at][1] if self.at < count else ""
				self.at += 1
				body = self._body() if self._is_punct(0, "{") else []
				out.append(("type", (name, base, body), line))
				continue

			if self._is_punct(0, "="):
				self.at += 1
				value = self._value(line)
				if text.startswith("@") and kind == _WORD:
					self.constants[text[1:]] = value
				else:
					out.append((text, value, line))
			elif self._is_punct(0, "{") and kind == _WORD:
				out.append((text, self._body(), line))
			else:
				out.append((None, self._resolve(kind, text, line), line))
		return out


def _brace_problems(text: str, tokens: list[tuple[int, str, int]], file: str) -> list[str]:
	"""Braces that do not pair up. The indentation tells where the mistake probably is."""
	lines = text.split("\n")
	opened: list[int] = []
	spare, last_line, hint = 0, 0, ""

	def indent(line: int) -> int:
		return len(lines[line - 1]) - len(lines[line - 1].lstrip())

	for kind, sign, line in tokens:
		first_on_line, last_line = line != last_line, line
		if first_on_line and not opened and not hint and indent(line):
			hint = f"line {line} is indented, but every {{ before it is closed"
		if kind != _PUNCT:
			continue
		if sign == "{":
			opened.append(line)
		elif sign == "}" and not opened:
			spare += 1
		elif sign == "}":
			start = opened.pop()
			if first_on_line and not hint and indent(line) != indent(start):
				hint = f"the }} of line {line} closes the {{ of line {start}"
	if not opened and not spare:
		return []
	count = f"{len(opened)} {{ never closed" if opened else f"{spare} }} too many"
	return [f"{file}: {count}" + (f"; {hint}" if hint else "")]


def parse(text: str, file: str = "") -> tuple[list[Statement], list[str]]:
	"""All statements of a file, and the problems found while reading it."""
	text = text.lstrip("\ufeff")
	tokens = _tokenize(text)
	reader = _Reader(tokens, file)
	reader.problems += _brace_problems(text, tokens, file)
	statements: list[Statement] = []
	# A closing brace too many ends statements() early; go on with the rest of the file as the engine does.
	while reader.at < len(reader.tokens):
		statements.extend(reader.statements())
	return statements, reader.problems
