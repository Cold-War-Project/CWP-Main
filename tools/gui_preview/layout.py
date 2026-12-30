"""Gives every widget its size and its place inside its parent.

The rules come from vanilla .gui files, from screenshots of four windows in the game, and for hbox and vbox from
Qt's box layout, whose words (expanding, preferred, stretch factor) the engine shares.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

from data import Report
from sprites import TextureStore
from text import Style, TextEngine
from tree import Widget

_BOXES = {"hbox", "vbox"}
_CONTENT_SIZED = {"container", "flowcontainer", "dynamicgridbox", "fixedgridbox", "overlappingitembox", "item"}
_GROWS = {"expanding", "growing", "preferred"}
_SHRINKS = {"expanding", "preferred", "shrinking"}
SCROLLBAR_WIDTH = 8.0

Pair = list[float]


@dataclass
class _Cell:
	"""One child of an hbox or vbox along the direction of the box."""

	widget: Widget
	policy: str
	stretch: float
	smallest: float
	hint: float
	largest: float
	size: float = 0.0


def anchor(widget: Widget, key: str) -> tuple[float, float] | None:
	"""An anchor as shares of width and height. A side that is not named is left or top."""
	words = widget.word(key).replace(" ", "").split("|") if widget.word(key) else []
	if not words:
		return None
	across, down = 0.0, 0.0
	if "center" in words:
		across = down = 0.5
	for word in words:
		if word in ("left", "hcenter", "right"):
			across = {"left": 0.0, "hcenter": 0.5, "right": 1.0}[word]
		elif word in ("top", "vcenter", "bottom"):
			down = {"top": 0.0, "vcenter": 0.5, "bottom": 1.0}[word]
	return across, down


def text_align(widget: Widget) -> tuple[float, float]:
	"""Where text sits in its box. What `align` does not name is centred: `left` alone is left, half way down."""
	words = widget.word("align").replace(" ", "").split("|")
	across = 0.0 if "left" in words else 1.0 if "right" in words else 0.5 if words != [""] else 0.0
	if not {"left", "right", "center", "hcenter"} & set(words):
		across = 0.0
	down = 0.0 if "top" in words else 1.0 if "bottom" in words else 0.5
	return across, down


def is_relative(value: Any) -> bool:
	return isinstance(value, str) and value.endswith("%")


class Layout:
	def __init__(self, texts: TextEngine, textures: TextureStore, report: Report):
		self.texts = texts
		self.textures = textures
		self.report = report

	def run(self, root: Widget, screen: tuple[float, float], at: tuple[float, float] | None = None) -> None:
		"""Lay out a window on the screen, at its own place or with its top left corner at `at`.

		A panel with a layout policy stands in a box of the game's own interface, which stretches it to the edge.
		"""
		parent = [float(screen[0]), float(screen[1])]
		start = at or (0.0, 0.0)
		stretched = [parent[axis] - start[axis] if self._policy(root, axis) in _GROWS else None for axis in (0, 1)]
		self.arrange(root, parent, stretched, fill=True)
		self.place(root, parent)
		if at:
			root.pos = [at[0], at[1]]

	# --- sizes as written

	def _length(self, widget: Widget, value: Any, parent: float) -> float | None:
		"""Pixels for `40` or `50%`; None for a missing or negative value, which means "free"."""
		if value is None:
			return None
		if is_relative(value):
			return widget.scope.number(value[:-1], 0.0, "size") / 100 * parent
		number = widget.scope.number(value, 0.0, "size")
		return None if number < 0 else number

	def _written_size(self, widget: Widget, parent: Pair) -> list[float | None]:
		size = [self._length(widget, value, parent[axis]) for axis, value in enumerate(widget.pair("size"))]
		for axis, key in enumerate(("width", "height")):
			if key in widget.props:
				size[axis] = self._length(widget, widget.props[key], parent[axis])
		return size

	def _limits(self, widget: Widget, parent: Pair) -> tuple[list[float | None], list[float | None]]:
		lowest = [self._length(widget, v, parent[axis]) for axis, v in enumerate(widget.pair("minimumsize"))]
		highest = [self._length(widget, v, parent[axis]) for axis, v in enumerate(widget.pair("maximumsize"))]
		for axis, name in enumerate(("width", "height")):
			if f"min_{name}" in widget.props:
				lowest[axis] = self._length(widget, widget.props[f"min_{name}"], parent[axis])
			if f"max_{name}" in widget.props:
				highest[axis] = self._length(widget, widget.props[f"max_{name}"], parent[axis])
		return lowest, highest

	def _clamp(self, widget: Widget, size: Pair, parent: Pair) -> Pair:
		lowest, highest = self._limits(widget, parent)
		for axis in (0, 1):
			if highest[axis] is not None:
				size[axis] = min(size[axis], highest[axis])
			if lowest[axis] is not None:
				size[axis] = max(size[axis], lowest[axis])
		return size

	# --- one widget

	def arrange(
		self, widget: Widget, parent: Pair, forced: list[float | None] | None = None, fill: bool = False,
		only_size: bool = False,
	) -> None:  # fmt: skip
		"""Work out the size of a widget inside a parent and arrange what is in it.

		`forced` is the size an hbox or vbox decided on. `fill` is set below plain widgets, whose hbox and vbox
		children take all the room there is. With `only_size` what is inside need not be in its place yet; boxes in
		boxes ask for the same sizes again and again, so those are remembered.
		"""
		forced = forced or [None, None]
		question = (parent[0], parent[1], forced[0], forced[1], fill)
		if widget.arranged_for == question:
			return
		if only_size and question in widget.known_sizes:
			widget.size = list(widget.known_sizes[question])
			widget.arranged_for = None
			return
		self._arrange_kind(widget, parent, forced, fill)
		widget.arranged_for = question
		widget.known_sizes[question] = (widget.size[0], widget.size[1])

	def _arrange_kind(self, widget: Widget, parent: Pair, forced: list[float | None], fill: bool) -> None:
		widget.scale = widget.number("scale", 1.0)
		if widget.base == "textbox":
			self._arrange_text(widget, parent, forced)
		elif widget.base in _BOXES:
			self._arrange_box(widget, parent, forced, fill)
		elif widget.base == "scrollarea":
			self._arrange_scroll(widget, parent, forced)
		elif widget.base in _CONTENT_SIZED:
			self._arrange_content_sized(widget, parent, forced)
		else:
			self._arrange_plain(widget, parent, forced)

	def place(self, widget: Widget, parent: Pair, offset: tuple[float, float] = (0.0, 0.0)) -> None:
		"""Set the position by parentanchor, widgetanchor and position. It is in whole pixels."""
		spot = self._spot(widget, parent, offset)
		widget.pos = [float(math.floor(spot[0] + 0.001)), float(math.floor(spot[1] + 0.001))]

	def _spot(self, widget: Widget, parent: Pair, offset: tuple[float, float]) -> Pair:
		at_parent = anchor(widget, "parentanchor") or (0.0, 0.0)
		at_widget = anchor(widget, "widgetanchor") or at_parent
		shift = self._shift(widget, parent)
		return [
			offset[axis] + at_parent[axis] * parent[axis] - at_widget[axis] * self.outer(widget)[axis] + shift[axis]
			for axis in (0, 1)
		]

	def _shift(self, widget: Widget, parent: Pair) -> Pair:
		shift = [0.0, 0.0]
		for axis, value in enumerate(widget.pair("position")):
			if is_relative(value):
				shift[axis] = widget.scope.number(value[:-1], 0.0, "position") / 100 * parent[axis]
			elif value is not None:
				shift[axis] = widget.scope.number(value, 0.0, "position")
		for axis, key in enumerate(("position_x", "position_y")):
			if key in widget.props:
				shift[axis] = widget.number(key)
		return shift

	def outer(self, widget: Widget) -> Pair:
		return [widget.size[0] * widget.scale, widget.size[1] * widget.scale]

	# --- plain widgets: icon, button, widget, window, progressbar, ...

	def _natural_size(self, widget: Widget) -> Pair:
		"""An icon or button without a size takes the size of its texture (or of one frame)."""
		frame = widget.pair("framesize")
		if frame[0] is not None:
			return [widget.scope.number(part, 0.0, "framesize") for part in frame]
		name = widget.props.get("texture")
		if isinstance(name, str) and not name.startswith("[") and name:
			texture = self.textures.get(name)
			if texture:
				density = widget.number("texture_density", 1.0) or 1.0
				return [texture.width / density, texture.height / density]
		return [0.0, 0.0]

	def _arrange_plain(self, widget: Widget, parent: Pair, forced: list[float | None]) -> None:
		written = self._written_size(widget, parent)
		if written == [None, None] and widget.base in ("icon", "button", "checkbutton"):
			written = list(self._natural_size(widget))
		size = self._clamp(widget, [value or 0.0 for value in written], parent)
		size = [size[axis] if forced[axis] is None else forced[axis] for axis in (0, 1)]
		inside = self._inside(widget, size)
		children = [child for child in widget.children if child.visible]
		# A child with resizeparent decides the size, so it goes first and its siblings see the result
		for child in children:
			follows = child.flag("resizeparent") or (
				child.base in _BOXES and child.flag("set_parent_size_to_minimum")
			)
			if follows:
				self.arrange(child, inside)
				left, top, right, bottom = widget.margins() if widget.base == "margin_widget" else (0, 0, 0, 0)
				grown = [self.outer(child)[0] + left + right, self.outer(child)[1] + top + bottom]
				size = self._clamp(widget, grown, parent)
				inside = self._inside(widget, size)
		widget.size = size
		margins = widget.margins() if widget.base == "margin_widget" else [0.0, 0.0]
		for child in children:
			self.arrange(child, inside, fill=True)
			self.place(child, inside, (margins[0], margins[1]))
		self._arrange_marker(widget)
		if widget.props.get("text") or widget.props.get("raw_text"):
			self._lay_text(widget, size[0], size[1])

	@staticmethod
	def _inside(widget: Widget, size: Pair) -> Pair:
		if widget.base != "margin_widget":
			return size
		left, top, right, bottom = widget.margins()
		return [max(0.0, size[0] - left - right), max(0.0, size[1] - top - bottom)]

	def _arrange_marker(self, widget: Widget) -> None:
		"""The marker of a progress bar travels with the end of the filled part."""
		marker = widget.parts.get("marker")
		if not marker:
			return
		marker.size = list(widget.size)
		end = 1 - progress(widget) if fills_from_the_far_end(widget) else progress(widget)
		vertical = widget.word("direction") == "vertical"
		for child in marker.children:
			if child.visible:
				self.arrange(child, widget.size, fill=True)
				at_widget = anchor(child, "widgetanchor") or anchor(child, "parentanchor") or (0.0, 0.0)
				self.place(child, widget.size)
				axis = 1 if vertical else 0
				child.pos[axis] = (
					end * widget.size[axis] - at_widget[axis] * self.outer(child)[axis] + self._shift(child, widget.size)[axis]
				)

	# --- text

	def base_style(self, widget: Widget) -> Style:
		family = widget.props.get("font", "EBGaramond")
		style = Style(str(family), widget.number("fontsize", 17.0) or 17.0)
		return self.texts.apply_format(style, str(widget.props.get("default_format", "#default_text")))

	def _lay_text(self, widget: Widget, width: float | None, height: float | None) -> None:
		text, key = self.texts.widget_text(widget.props, widget.scope)
		if not text:
			widget.text_layout = None
			return
		smallest = widget.number("fontsize_min") if "fontsize_min" in widget.props else None
		multiline = widget.flag("multiline")
		laid = self.texts.fit(text, self.base_style(widget), widget.scope, width, height, multiline, smallest)
		if not any(line.runs for line in laid.lines):
			widget.text_layout = None
			return
		if laid.cut and width is not None and width > 0:
			if widget.flag("autoresize") or not widget.flag("multiline") or laid.width > width + 0.5:
				self._report_cut(widget, key, laid, width, height)
			if widget.word("elide") in ("right", "left", "middle"):
				self._elide(laid, width, height if multiline else None)
			elif multiline and height is not None:
				self._report_cut(widget, key, laid, width, height)
		widget.text_layout = laid

	def _report_cut(self, widget: Widget, key: str, laid: Any, width: float, height: float | None) -> None:
		tall = f", {laid.height:.0f} high in a box of {height:.0f}" if height is not None and widget.flag("multiline") else ""
		self.report.add(
			"text that does not fit",
			f"{key}: {laid.width:.0f} px wide in a box of {width:.0f}{tall} "
			f"(size {laid.size:.0f}, {widget.file}:{widget.line})",
		)

	def _elide(self, laid: Any, width: float, height: float | None) -> None:
		if height is not None:
			fitting = max(1, int((height + 0.5) // laid.line_height))
			if len(laid.lines) > fitting:
				laid.lines = laid.lines[:fitting]
				laid.lines[-1] = self.texts.elide(laid.lines[-1], width)
		laid.lines = [line if line.width <= width + 0.5 else self.texts.elide(line, width) for line in laid.lines]

	def _arrange_text(self, widget: Widget, parent: Pair, forced: list[float | None]) -> None:
		written = self._written_size(widget, parent)
		lowest, highest = self._limits(widget, parent)
		left, top, right, bottom = widget.margins()
		around = [left + right, top + bottom]
		if widget.flag("autoresize"):
			# The text decides the size up to max_width / maximumsize; a written width limits lines that may break
			limits = [forced[axis] if forced[axis] is not None else highest[axis] for axis in (0, 1)]
			if limits[0] is None and widget.flag("multiline") and written[0]:
				limits[0] = written[0]
			self._lay_text(
				widget, *(None if limits[axis] is None else max(1.0, limits[axis] - around[axis]) for axis in (0, 1))
			)
			laid = widget.text_layout
			size = [laid.width + around[0], round(laid.height) + around[1]] if laid else [around[0], around[1]]
			if not laid and written[1]:
				size[1] = written[1]
			for axis in (0, 1):
				if highest[axis] is not None:
					size[axis] = min(size[axis], highest[axis])
				if lowest[axis] is not None:
					size[axis] = max(size[axis], lowest[axis])
				if forced[axis] is not None:
					size[axis] = forced[axis]
		else:
			size = self._clamp(widget, [value or 0.0 for value in written], parent)
			size = [size[axis] if forced[axis] is None else forced[axis] for axis in (0, 1)]
			# Without a size the box is a point, and its text hangs around that point uncut
			room = [size[axis] - around[axis] if size[axis] else None for axis in (0, 1)]
			self._lay_text(widget, room[0], room[1])
			if widget.text_layout and not all(size):
				self.report.add(
					"text boxes without a size: set size or autoresize = yes",
					f"{widget.file}:{widget.line}: {self.texts.widget_text(widget.props, widget.scope)[1]}",
				)
		widget.size = size
		for child in widget.children:
			if child.visible:
				self.arrange(child, size, fill=True)
				self.place(child, size)

	# --- container, flowcontainer, grids: as large as what is in them

	def _arrange_content_sized(self, widget: Widget, parent: Pair, forced: list[float | None]) -> None:
		written = self._written_size(widget, parent)
		lowest, _ = self._limits(widget, parent)
		known = [forced[a] if forced[a] is not None else written[a] or lowest[a] or 0.0 for a in (0, 1)]
		arrange = {
			"container": self._fill_container, "item": self._fill_container, "flowcontainer": self._fill_flow,
			"dynamicgridbox": self._fill_grid, "fixedgridbox": self._fill_grid,
			"overlappingitembox": self._fill_overlapping,
		}[widget.base]  # fmt: skip
		children = [child for child in widget.children if child.visible or not widget.flag("ignoreinvisible", True)]
		relative = any(
			is_relative(value) or child.base in _BOXES
			for child in children
			for value in child.pair("size") + child.pair("minimumsize") + child.pair("maximumsize")
		)
		size = known
		# Children sized in percent need the size that the other children give, hence the second round
		for _ in range(2 if relative else 1):
			content = arrange(widget, children, size)
			size = [
				forced[a] if forced[a] is not None else written[a] if written[a] else content[a] for a in (0, 1)
			]
			if widget.base == "overlappingitembox" and written[0]:
				size[0] = written[0]
			size = self._clamp(widget, size, parent)
		widget.size = size
		if widget.base in ("container", "item"):
			margins = widget.margins()
			for child in children:
				self.place(child, self._without_margins(widget, size), (margins[0], margins[1]))
		elif widget.base == "flowcontainer":
			self._align_flow(widget, children, size)

	@staticmethod
	def _without_margins(widget: Widget, size: Pair) -> Pair:
		left, top, right, bottom = widget.margins()
		return [max(0.0, size[0] - left - right), max(0.0, size[1] - top - bottom)]

	def _fill_container(self, widget: Widget, children: list[Widget], size: Pair) -> Pair:
		inside = self._without_margins(widget, size)
		needed = [0.0, 0.0]
		for child in children:
			self.arrange(child, size)  # 100% is the whole container, margins included
			at = anchor(child, "parentanchor") or (0.0, 0.0)
			shift = self._shift(child, inside)
			for axis in (0, 1):
				if is_relative(child.pair("size")[axis]):
					continue
				extent = self.outer(child)[axis] + (shift[axis] if at[axis] == 0 else abs(shift[axis]))
				needed[axis] = max(needed[axis], extent)
		left, top, right, bottom = widget.margins()
		return [needed[0] + left + right, needed[1] + top + bottom]

	def _fill_flow(self, widget: Widget, children: list[Widget], size: Pair) -> Pair:
		along = 1 if widget.word("direction") == "vertical" else 0
		across = 1 - along
		spacing = widget.number("spacing")
		wrap = int(widget.number("wrap_count")) or len(children) or 1
		left, top, right, bottom = widget.margins()
		start = [left, top]
		cursor, cross_start, thickness, longest = start[along], 0.0, 0.0, 0.0
		for index, child in enumerate(children):
			if index and index % wrap == 0:
				cross_start += thickness + spacing
				cursor, thickness = start[along], 0.0
			self.arrange(child, size)  # 100% is the whole container, margins included
			outer = self.outer(child)
			child.pos[along] = cursor
			child.pos[across] = cross_start
			cursor += outer[along] + spacing
			longest = max(longest, cursor - spacing - start[along])
			if not is_relative(child.pair("size")[across]):
				thickness = max(thickness, outer[across])
		needed = [0.0, 0.0]
		needed[along] = longest
		needed[across] = cross_start + thickness
		return [needed[0] + left + right, needed[1] + top + bottom]

	def _align_flow(self, widget: Widget, children: list[Widget], size: Pair) -> None:
		"""Across the direction of flow, children follow their own parentanchor and position, to the half pixel."""
		along = 1 if widget.word("direction") == "vertical" else 0
		across = 1 - along
		margins = widget.margins()
		inside = self._without_margins(widget, size)
		single_row = not widget.number("wrap_count") or len(children) <= widget.number("wrap_count")
		for child in children:
			if single_row:
				child.pos[across] = self._spot(child, inside, (margins[0], margins[1]))[across]
			else:
				child.pos[across] += margins[across]

	def _fill_grid(self, widget: Widget, children: list[Widget], size: Pair) -> Pair:
		"""Items one below the other, or side by side with flipdirection, in lines of datamodel_wrap."""
		fixed = [widget.number("addcolumn"), widget.number("addrow")]
		along = 0 if widget.flag("flipdirection") else 1
		across = 1 - along
		slots = widget.number("maxhorizontalslots" if along == 0 else "maxverticalslots")
		wrap = int(widget.number("datamodel_wrap") or slots) or len(children) or 1
		spacing = widget.number("spacing")
		inside = [fixed[a] or size[a] for a in (0, 1)]
		needed, line_start = [0.0, 0.0], 0.0
		for first in range(0, len(children), wrap):
			line = children[first : first + wrap]
			cursor, thickness = 0.0, fixed[across]
			for child in line:
				self.arrange(child, inside)
				self.place(child, [fixed[a] or self.outer(child)[a] for a in (0, 1)])
				child.pos[along] += cursor
				child.pos[across] += line_start
				cursor += (fixed[along] or self.outer(child)[along]) + spacing
				thickness = max(thickness, fixed[across] or self.outer(child)[across])
			needed[along] = max(needed[along], cursor - spacing)
			line_start += thickness + spacing
		needed[across] = max(0.0, line_start - spacing)
		return needed

	def _fill_overlapping(self, widget: Widget, children: list[Widget], size: Pair) -> Pair:
		"""A row that pushes its items over each other when they need more than the width."""
		spacing = widget.number("spacing")
		for child in children:
			self.arrange(child, size)
		widths = [self.outer(child)[0] for child in children]
		total = sum(widths) + spacing * max(0, len(children) - 1)
		room = size[0] or total
		step_share = 1.0
		if total > room and len(children) > 1:
			step_share = (room - widths[-1]) / max(1.0, total - widths[-1])
		cursor = 0.0
		from_right = widget.flag("righttoleft")
		for child, width in zip(children, widths):
			self.place(child, [width, size[1] or self.outer(child)[1]])
			child.pos[0] = room - cursor - width if from_right else cursor
			cursor += (width + spacing) * step_share
		return [min(total, room), max([size[1]] + [self.outer(child)[1] for child in children])]

	# --- scrollarea

	def _arrange_scroll(self, widget: Widget, parent: Pair, forced: list[float | None]) -> None:
		written = self._written_size(widget, parent)
		size = [forced[a] if forced[a] is not None else written[a] or 0.0 for a in (0, 1)]
		content = widget.parts.get("scrollwidget")
		if content:
			lowest, _ = self._limits(widget, parent)
			room = [max(size[a], lowest[a] or 0.0) for a in (0, 1)]
			content.size = [0.0, 0.0]
			for child in content.children:
				if child.visible:
					forced_width = room[0] if child.base in _BOXES and room[0] else None
					self.arrange(child, room, [forced_width, None])
					self.place(child, [room[0], self.outer(child)[1]])
					content.size = [
						max(content.size[axis], child.pos[axis] + self.outer(child)[axis]) for axis in (0, 1)
					]
			for axis in (0, 1):
				# autoresize lets a scrollarea grow with its content up to maximumsize
				if widget.flag("autoresize") or not size[axis]:
					size[axis] = content.size[axis]
		widget.size = self._clamp(widget, size, parent)
		for child in widget.children:
			if child.visible:
				self.arrange(child, widget.size, fill=True)
				self.place(child, widget.size)

	# --- hbox and vbox

	def _arrange_box(self, widget: Widget, parent: Pair, forced: list[float | None], fill: bool) -> None:
		along = 0 if widget.base == "hbox" else 1
		across = 1 - along
		left, top, right, bottom = widget.margins()
		before, around = [left, top], [left + right, top + bottom]
		written = self._written_size(widget, parent)
		if widget.flag("set_parent_size_to_minimum") or widget.flag("resizeparent"):
			fill = False
		size = [
			forced[a] if forced[a] is not None else written[a] if written[a] is not None else parent[a] if fill else None
			for a in (0, 1)
		]
		spacing = widget.number("spacing")
		children = [c for c in widget.children if c.visible or not widget.flag("ignoreinvisible", True)]
		room = [max(0.0, (size[a] if size[a] is not None else 0.0) - around[a]) for a in (0, 1)]
		cells = [self._cell(child, along, room) for child in children]
		needed = [0.0, 0.0]
		needed[along] = sum(cell.hint for cell in cells) + spacing * max(0, len(cells) - 1) + around[along]
		needed[across] = max((self.outer(child)[across] for child in children), default=0.0) + around[across]
		final = self._clamp(widget, [needed[a] if size[a] is None else size[a] for a in (0, 1)], parent)
		widget.size = final
		room = [max(0.0, final[a] - around[a]) for a in (0, 1)]
		gap = self._share_out(cells, room[along] - spacing * max(0, len(cells) - 1))
		cursor = before[along] + gap
		for cell in cells:
			child = cell.widget
			forced_child: list[float | None] = [None, None]
			forced_child[along] = cell.size / (child.scale or 1.0)
			if self._policy(child, across) in _GROWS:
				forced_child[across] = self._limited(child, across, room)
			self.arrange(child, room, forced_child)
			at = anchor(child, "layoutanchor") or (0.5, 0.5)
			outer = self.outer(child)
			child.pos[along] = cursor + (cell.size - outer[along]) * at[along]
			child.pos[across] = before[across] + (room[across] - outer[across]) * at[across]
			cursor += cell.size + spacing + gap

	@staticmethod
	def _policy(widget: Widget, axis: int) -> str:
		written = widget.word("layoutpolicy_horizontal" if axis == 0 else "layoutpolicy_vertical")
		if written:
			return written
		return "growing" if widget.base in ("expand", "spacer") else "fixed"

	def _limited(self, widget: Widget, axis: int, room: Pair) -> float:
		lowest, highest = self._limits(widget, room)
		value = room[axis]
		if highest[axis] is not None:
			value = min(value, highest[axis])
		return max(value, lowest[axis] or 0.0)

	def _cell(self, widget: Widget, along: int, room: Pair) -> _Cell:
		if widget.base == "progressbar" and widget.pair("size") == [None, None] and self._policy(widget, along) in _GROWS:
			self.report.add(
				"progress bars that would grow: the game draws them about 116 x 16, give them a size",
				f"{widget.file}:{widget.line}",
			)
		self.arrange(widget, room, only_size=True)
		policy = self._policy(widget, along)
		lowest, highest = self._limits(widget, room)
		hint = self.outer(widget)[along]
		if policy == "expanding" and is_relative(widget.pair("size")[along]):
			hint = 0.0
		smallest = lowest[along] if lowest[along] is not None else 0.0 if policy in _SHRINKS else hint
		largest = highest[along] if highest[along] is not None else float("inf") if policy in _GROWS else hint
		name = "layoutstretchfactor_horizontal" if along == 0 else "layoutstretchfactor_vertical"
		return _Cell(widget, policy, widget.number(name), smallest, max(hint, smallest), max(largest, smallest))

	@staticmethod
	def _share_out(cells: list[_Cell], space: float) -> float:
		"""Set the sizes of all cells (Qt's qGeomCalc) and return the free room around each of them."""
		for cell in cells:
			cell.size = cell.hint
		wanted = sum(cell.hint for cell in cells)
		if space < wanted:
			missing = wanted - space
			give = [cell for cell in cells if cell.hint > cell.smallest]
			while missing > 0.01 and give:
				share = missing / len(give)
				for cell in list(give):
					taken = min(share, cell.size - cell.smallest)
					cell.size -= taken
					missing -= taken
					if cell.size <= cell.smallest + 0.01:
						give.remove(cell)
			return 0.0
		# Room goes to stretch factors first, then to expanding cells, then to any that may grow
		growing = [cell for cell in cells if cell.stretch > 0]
		if not growing:
			growing = [cell for cell in cells if cell.policy == "expanding"]
		if not growing:
			growing = [cell for cell in cells if cell.policy == "growing"]
		if not growing:
			growing = [cell for cell in cells if cell.largest > cell.hint]
		left = space - sum(cell.hint for cell in cells if cell not in growing)
		while growing:
			total = sum(cell.stretch or 1.0 for cell in growing)
			sizes, due = {}, 0.0
			for cell in growing:  # whole pixels; what is cut off or added goes on to the next cell
				due += left * (cell.stretch or 1.0) / total
				sizes[id(cell)] = float(math.floor(due + 0.5))
				due -= sizes[id(cell)]
			short = [cell for cell in growing if sizes[id(cell)] < cell.hint]
			over = [cell for cell in growing if sizes[id(cell)] > cell.largest]
			lacking = sum(cell.hint - sizes[id(cell)] for cell in short)
			excess = sum(sizes[id(cell)] - cell.largest for cell in over)
			if not short and not over:
				for cell in growing:
					cell.size = sizes[id(cell)]
				return 0.0
			for cell in short if lacking >= excess else over:
				cell.size = cell.hint if lacking >= excess else cell.largest
				left -= cell.size
				growing.remove(cell)
		free = space - sum(cell.size for cell in cells)
		return max(0.0, free) / (len(cells) + 1)


def fills_from_the_far_end(widget: Widget) -> bool:
	"""A bar fills from the left, an upright one from the bottom; `invertprogress` turns both round."""
	return (widget.word("direction") == "vertical") != widget.flag("invertprogress")


def is_round(widget: Widget) -> bool:
	"""`animated_progresspie` is a progress bar with one `texture` for both ends."""
	return widget.base == "progressbar" and "progresstexture" not in widget.props


def progress(widget: Widget) -> float:
	"""How full a progress bar is, 0 to 1. The game draws a round one from 0 to 1, whatever `min` and `max` say."""
	if is_round(widget):
		return min(1.0, max(0.0, widget.scope.number(widget.props.get("value"), 0.5, "value")))
	low, high = widget.number("min", 0.0), widget.number("max", 1.0)
	value = widget.scope.number(widget.props.get("value"), low + (high - low) * 0.5, "value")
	return min(1.0, max(0.0, (value - low) / (high - low))) if high != low else 0.0
