"""Mission Control, the parts that repeat: places in the sky, mission cards, halls and the launch pad.

Called by gen_space.py, writes gui/cwp_sp_gen_parts.gui. The window that puts them together is gui/cwp_sp_window.gui.
"""

ART = "gfx/interface/cwp_space/"
RECIPES = ["satellite", "crew", "heavy", "arms", "nuclear", "industry"]
P = "GetPlayer.MakeScope"
SCOPE = "GuiScope.SetRoot(GetPlayer.MakeScope).End"
# Middle of each place in the sky, the mission whose first flight marks who was there first, pictures of what the
# world has built there: (picture, x, y, size, first mission, hidden once this mission is done)
PLACES = {
	"low": (235, "orbit", []),
	"medium": (335, "nav", []),
	"geo": (455, "telecom", [("century_panels", 56, 2, 50, "solar", None)]),
	"lagrange": (640, "telescope", [("century_wheel", 2, 2, 50, "habitat", None), ("century_yard", 57, 58, 50, "yard", None)]),
	"moon": (800, "moon", [("century_moonbase", 0, 0, 110, "base", "lunarcity"), ("century_mooncity", 0, 0, 110, "lunarcity", None)]),
	"mars": (1010, "mars", [("century_marsbase", 0, 0, 110, "marsbase", None)]),
	"belt": (1200, "beltmine", [("century_tugs", 2, 55, 50, "beltmine", None)]),
	"outer": (1380, "grandtour", []),
}
DARK_LIMIT = {"mars": 12}


# What the window reads is worked out by script once (cwp_sp_see, which gen_space.py writes from these two tables) and
# stored in variables cwp_sp_v_*: an open window asks eight times a second.
SEEN = ["cwp_sp_bar_up", "cwp_sp_bar_sold", "cwp_sp_bar_loading", "cwp_sp_free_now", "cwp_sp_pads_now", "cwp_sp_works_now"]
FLAGS = {
	"works": "has_technology_researched = rocketry",
	"works_ok": "cwp_sp_can_build_works = yes",
	"pads": "cwp_space_holds_site = yes",
	"pads_ok": "cwp_sp_can_build_pad = yes",
	"market": "has_variable = cwp_space_cap_orbit",
	"market_ok": "OR = {\nhas_variable = cwp_stance_orb_market\ncwp_orb_may_sell = yes\n}",
	"launch_ok": "cwp_sp_may_launch = yes",
	"found": "cwp_space_holds_site = no\nNOT = { has_variable = cwp_sp_s0_type }",
	"found_ok": "cwp_space_can_found = yes\ncwp_space_within_reach = yes",
}
for s in (1, 2, 3):
	FLAGS[f"swap_{s}"] = f"cwp_sp_hall_done = {{ S = {s} }}\nhas_variable = cwp_sp_s0_type"
	FLAGS[f"lend_{s}"] = f"OR = {{\nhas_variable = cwp_sp_s{s}_for\ncwp_sp_can_lend = {{ S = {s} }}\n}}"


def seen(name):
	return name.replace("cwp_sp_", "cwp_sp_v_", 1)


def value(name):
	if name not in SEEN:
		SEEN.append(name)
	return f"{P}.Var('{seen(name)}').GetValue"


def flag(name):
	return is_set(f"cwp_sp_v_{name}")


def var(name):
	return f"{P}.Var('{name}').GetValue"


def is_set(name):
	return f"{P}.Var('{name}').IsSet"


def eq(what, n):
	return f"EqualTo_CFixedPoint({what},'(CFixedPoint){n}')"


def at_least(what, n):
	return f"GreaterThanOrEqualTo_CFixedPoint({what},'(CFixedPoint){n}')"


def sgui(name, call):
	return f"GetScriptedGui('{name}').{call}({SCOPE})"


def icon(texture, x, y, w, h, visible=None, extra=""):
	v = f'visible = "[{visible}]"\n' if visible else ""
	return (f"icon = {{\n{v}position = {{ {x} {y} }}\nsize = {{ {w} {h} }}\nalwaystransparent = yes\n"
		f'texture = "{ART}{texture}.dds"\n{extra}}}')


def strips(o, texture, x, y, w, h, share, frame_w, frame_h, parts=10):
	"""A picture that grows from the ground: ten slices, each shown once its share is reached."""
	step = h // parts
	for n in range(parts):
		need = (parts - n - 1) / parts + 0.05
		o(icon(texture, x, y + n * step, w, step, at_least(share, f"{need:.2f}"),
			f"framesize = {{ {frame_w} {frame_h} }}\nframe = {n + 1}\n"))


def confirm(o, key, x, y, gui, shown):
	"""Small cross; the second click does it."""
	o(f"""widget = {{
		visible = "[{is_set(shown)}]"
		position = {{ {x} {y} }}
		size = {{ 24 24 }}
		button = {{
			visible = "[Not(GetVariableSystem.HasValue('cwp_sp_sure', '{key}'))]"
			size = {{ 100% 100% }}
			texture = "{ART}bead_empty.dds"
			onclick = "[GetVariableSystem.Set('cwp_sp_sure', '{key}')]"
			icon = {{
				parentanchor = center
				size = {{ 14 14 }}
				alwaystransparent = yes
				texture = "gfx/interface/icons/generic_icons/red_cross.dds"
			}}
			tooltip = "[{sgui(gui, 'ExecuteTooltip')}]"
		}}
		button = {{
			visible = "[GetVariableSystem.HasValue('cwp_sp_sure', '{key}')]"
			using = default_button
			size = {{ 30 30 }}
			position = {{ -3 -3 }}
			onclick = "[{sgui(gui, 'Execute')}]"
			onclick = "[GetVariableSystem.Clear('cwp_sp_sure')]"
			onmousehierarchyleave = "[GetVariableSystem.Clear('cwp_sp_sure')]"
			tooltip = "[{sgui(gui, 'ExecuteTooltip')}]"
			icon = {{
				parentanchor = center
				size = {{ 24 24 }}
				alwaystransparent = yes
				texture = "gfx/interface/icons/generic_icons/red_cross.dds"
			}}
		}}
	}}""")


def rocket(o, slot, x, y, share):
	"""The rocket of place `slot`: its outline, and what stands of it."""
	for n, rec in enumerate(RECIPES, 1):
		o(f'widget = {{\nvisible = "[{eq(var(f"cwp_sp_s{slot}_rec"), n)}]"\nsize = {{ 100% 100% }}\nalwaystransparent = yes')
		if share is None:
			o(icon(f"rocket_{rec}_full", x, y, 80, 260))
		else:
			o(icon(f"rocket_{rec}_line", x, y, 80, 260))
			strips(o, f"rocket_{rec}_full", x, y, 80, 260, share, 160, 52)
		o("}")


def small_picture(o, space, slot, x, y):
	o(f"widget = {{\nposition = {{ {x} {y} }}\nsize = {{ 28 28 }}\nmax_update_rate = 4")
	for r in space.m:
		o(icon(f"i_{r['key']}", 0, 0, 28, 28, eq(var(f"cwp_sp_s{slot}_type"), r["id"])))
	o("}")


def card(o, r):
	k = r["key"]
	state = value(f"cwp_sp_state_{k}")
	start = f"cwp_sp_start_{k}_sgui"
	FLAGS[f"can_{k}"] = f"cwp_sp_can_{k} = yes"
	o(f"""
	widget = {{
		size = {{ 236 132 }}
		# The pictures lie beside the button, not in it: what a dead button holds turns grey.
		button = {{
			using = default_button
			size = {{ 100% 100% }}
			enabled = "[{flag(f'can_{k}')}]"
			onclick = "[{sgui(start, 'Execute')}]"
			tooltip = "[{sgui(start, 'ExecuteTooltip')}]"
		}}
	""")
	o(icon(f"m_{k}", 4, 4, 228, 84, at_least(state, 1)))
	o(icon(f"m_{k}", 4, 14, 228, 84, eq(state, 0), "color = { 0.32 0.32 0.32 1 }\n"))
	# Of a mine we can start one more while one is in service.
	free = eq(state, 1)
	if r["kind"] == "count":
		FLAGS[f"open_{k}"] = f"cwp_sp_open_{k} = yes"
		free = flag(f"open_{k}")
	room = 192 if r["runs"] else 220	# the cross of a running mission stands at the end of its name
	# Without works no number of months would be true (the count stops at 999)
	free = f"And({free}, {at_least(value('cwp_sp_works_now'), 1)})"
	o(f"""
		textbox = {{
			visible = "[{at_least(state, 1)}]"
			position = {{ 8 89 }}
			size = {{ {room} 20 }}
			align = left|nobaseline
			elide = right
			fontsize_min = 13
			alwaystransparent = yes
			text = "cwp_sp_name_{k}"
		}}
		flowcontainer = {{
			visible = "[{free}]"
			position = {{ 8 109 }}
			alwaystransparent = yes
			direction = horizontal
			spacing = 4
			cwp_sp_months = {{
				blockoverride "months_icon" {{ texture = "{ART}hammer.dds" }}
				blockoverride "months_text" {{ raw_text = "[{value(f'cwp_sp_build_{k}')}|0]" }}
			}}
			cwp_sp_months = {{
				blockoverride "months_icon" {{ texture = "{ART}load.dds" }}
				blockoverride "months_text" {{ raw_text = "[{value(f'cwp_sp_loading_{k}')}|0]" }}
			}}
		}}
		cwp_ui_lamp = {{
			visible = "[{at_least(state, 2)}]"
			alwaystransparent = yes
			parentanchor = top|right
			position = {{ -8 8 }}
			blockoverride "lamp_amber" {{ visible = "[{eq(state, 2)}]" }}
			blockoverride "lamp_green" {{ visible = "[{eq(state, 3)}]" }}
			blockoverride "lamp_red" {{ visible = "[{eq(state, 4)}]" }}
		}}
	""")
	if r["kind"] == "count":
		o(f"""textbox = {{
			visible = "[{at_least(value(f'cwp_sp_n_{k}_now'), 1)}]"
			parentanchor = bottom|right
			position = {{ -40 -6 }}
			size = {{ 40 22 }}
			align = right|nobaseline
			alwaystransparent = yes
			using = fontsize_large
			raw_text = "[{value(f'cwp_sp_n_{k}_now')}|0]"
		}}""")
	if r["runs"]:
		limit = 24 if r["crewed"] != "1" else DARK_LIMIT.get(r["destination"], 6)
		o(f"""widget = {{
			visible = "[{eq(state, 4)}]"
			position = {{ 6 6 }}
			size = {{ 40 40 }}
			alwaystransparent = yes
			round_progress_bad = {{
				size = {{ 100% 100% }}
				alwaystransparent = yes
				min = 0
				max = 1
				# The engine takes the value as 0 to 1, whatever the maximum says
				value = "[Multiply_float(FixedPointToFloat({var(f'cwp_sp_dark_{k}')}), '(float){1 / limit:.4f}')]"
			}}
		}}""")
		confirm(o, k, 204, 102, f"cwp_sp_end_{k}_sgui", f"cwp_sp_on_{k}")
	if k == "asat":
		FLAGS["strike_ok"] = "cwp_sp_can_strike = yes"
		o(f"""button = {{
			visible = "[{is_set('cwp_sp_on_asat')}]"
			enabled = "[{flag('strike_ok')}]"
			position = {{ 96 24 }}
			size = {{ 44 44 }}
			texture = "{ART}crosshair.dds"
			using = cwp_ui_blink
			onclick = "[{sgui('cwp_sp_strike_sgui', 'Execute')}]"
			tooltip = "[{sgui('cwp_sp_strike_sgui', 'ExecuteTooltip')}]"
		}}""")
	o("}")


def chosen(d):
	has = f"GetVariableSystem.HasValue('cwp_sp_place', '{d}')"
	return has if d != "low" else f"Or({has}, Not(GetVariableSystem.Exists('cwp_sp_place')))"


def place(o, space, number, d):
	x, first, world = PLACES[d]
	mine = [r for r in space.m if r["destination"] == d]
	o(f"""
	### {space.dest[d]['name']}
	type cwp_sp_place_{d} = widget {{
		position = {{ {x - 55} 0 }}
		size = {{ 110 412 }}
		max_update_rate = 8""")
	# A place without missions (they come with a later piece) is only a picture.
	if mine:
		o(f"""button = {{
			position = {{ -5 20 }}
			size = {{ 120 300 }}
			onclick = "[GetVariableSystem.Set('cwp_sp_place', '{d}')]"
			onclick = "[GetVariableSystem.Clear('cwp_sp_sure')]"
			tooltip = "cwp_sp_place_{d}_tt"
			icon = {{
				visible = "[{chosen(d)}]"
				size = {{ 100% 100% }}
				alwaystransparent = yes
				texture = "{ART}pick_ring.dds"
			}}
		}}""")
	o(icon(f"place_{d}", 0, 95, 110, 110))
	if d == "low":
		for n, (low, high) in enumerate(((20, 40), (40, 80), (80, None)), 1):
			cond = at_least(value("cwp_sp_debris_now"), low)
			if high:
				cond = f"And({cond}, Not({at_least(value('cwp_sp_debris_now'), high)}))"
			o(icon(f"haze_{n}", 0, 95, 110, 110, cond))
		o(f"""widget = {{
			visible = "[{at_least(value('cwp_sp_debris_now'), 20)}]"
			position = {{ 0 95 }}
			size = {{ 110 110 }}
			tooltip = "cwp_sp_debris_tt"
			button = {{
				size = {{ 100% 100% }}
				onclick = "[GetVariableSystem.Set('cwp_sp_place', 'low')]"
			}}
		}}""")
	for pic, px, py, size, mark, gone in world:
		cond = f"GetGlobalVariable('cwp_sp_first_{mark}').IsSet"
		if gone:
			cond = f"And({cond}, Not(GetGlobalVariable('cwp_sp_first_{gone}').IsSet))"
		if mark in space.keys:
			o(icon(pic, px, 95 + py, size, size, cond))
	if d == "mars":
		o(f"""widget = {{
			position = {{ 3 98 }}
			size = {{ 104 104 }}
			alwaystransparent = yes
			round_progress_default = {{
				size = {{ 100% 100% }}
				alwaystransparent = yes
				min = 0
				max = 1
				value = "[FixedPointToFloat({value('cwp_sp_mars_ring')})]"
			}}
		}}
		button = {{
			position = {{ 3 98 }}
			size = {{ 104 104 }}
			onclick = "[GetVariableSystem.Set('cwp_sp_place', 'mars')]"
			tooltip = "cwp_sp_mars_ring_tt"
		}}""")
	# Who was first, and where our rival is heading
	if first in space.keys:
		o(f"""widget = {{
			visible = "[GetGlobalVariable('cwp_sp_first_{first}').IsSet]"
			position = {{ 14 28 }}
			size = {{ 40 30 }}
			icon = {{
				size = {{ 100% 100% }}
				alwaystransparent = yes
				texture = "{ART}ring_gold.dds"
			}}
			cwp_ui_flags = {{
				position = {{ 4 4 }}
				blockoverride "flags_list" {{ datamodel = "[GetGlobalList('cwp_sp_one_{first}')]" }}
				blockoverride "flags_wrap" {{ datamodel_wrap = 1 }}
			}}
		}}""")
	o(f"""widget = {{
		visible = "[{is_set('cwp_sp_rival_place')}]"
		position = {{ 62 32 }}
		size = {{ 32 22 }}
		widget = {{
			visible = "[{eq(var('cwp_sp_rival_place'), number)}]"
			size = {{ 100% 100% }}
			using = cwp_ui_blink
			tooltip = "cwp_sp_rival_tt"
			datacontext = "[{P}.Var('cwp_space_rival').GetCountry]"
			tiny_flag_no_interact = {{
				parentanchor = center
				alwaystransparent = yes
			}}
		}}
	}}""")
	top = 208
	if d == "geo":
		top = 238
		o('widget = {\nposition = { 6 210 }\nsize = { 98 26 }\ntooltip = "cwp_sp_geo_tt"')
		for n in range(12):
			bx, by = (n % 6) * 14 + (7 if n >= 6 else 0), 0 if n < 6 else 13
			o(icon("bead_empty", bx, by, 12, 12))
			o(icon("bead", bx, by, 12, 12, at_least(value("cwp_sp_geo_taken"), n + 1)))
		o("}")
	# Rows of four under the middle of the place. The low and the medium orbit lie so close together that wider rows
	# would meet
	size = 24 if d in ("low", "medium") else 26
	for n in range(0, len(mine), 4):
		o(f"flowcontainer = {{\nparentanchor = top|hcenter\nposition = {{ 0 {top + (n // 4) * 27} }}\n"
			"direction = horizontal\nspacing = 1\nignoreinvisible = yes\nalwaystransparent = yes")
		for r in mine[n:n + 4]:
			st = value(f"cwp_sp_state_{r['key']}")
			for state, extra in ((3, ""), (4, "color = { 0.25 0.25 0.25 1 }\n")):
				o(icon(f"i_{r['key']}", 0, 0, size, size, eq(st, state), extra).replace("position = { 0 0 }\n", ""))
		o("}")
	o("flowcontainer = {\nparentanchor = top|hcenter\nposition = { 0 298 }\ndirection = horizontal\nignoreinvisible = yes\nalwaystransparent = yes")
	for n in range(10):
		o(icon("drum", 0, 0, 11, 14, at_least(value(f"cwp_sp_factor_{d}"), n + 1)).replace("position = { 0 0 }\n", ""))
	o("}")
	wide = 3
	o(f"""widget = {{
			position = {{ {55 - 16 * wide} 322 }}
			size = {{ {32 * wide} 88 }}
			scissor = yes
			cwp_ui_flags = {{
				parentanchor = top|hcenter
				blockoverride "flags_list" {{ datamodel = "[GetGlobalList('cwp_sp_at_{d}')]" }}
				blockoverride "flags_wrap" {{ datamodel_wrap = {wide} }}
			}}
		}}
	}}""")


def hall(o, space, s):
	st = value(f"cwp_sp_hall_state_{s}")
	o(f"""
	### Assembly hall {s}
	type cwp_sp_hall_{s} = widget {{
		size = {{ 112 408 }}
		max_update_rate = 8
		tooltip = "cwp_sp_hall_{s}_tt" """)
	for tex, states in (("cold", (0, 1, 2)), ("lit", (3, 6)), ("amber", (4,)), ("red", (5,))):
		cond = eq(st, states[0])
		for n in states[1:]:
			cond = f"Or({cond}, {eq(st, n)})"
		o(icon(f"hall_{tex}", 0, 0, 112, 408, cond))
	o(f'widget = {{\nvisible = "[{is_set(f"cwp_sp_s{s}_type")}]"\nsize = {{ 100% 100% }}\nalwaystransparent = yes')
	rocket(o, s, 16, 114, value(f"cwp_sp_bar_{s}"))
	small_picture(o, space, s, 6, 6)
	o(f"""flowcontainer = {{
			visible = "[Not({eq(st, 6)})]"
			parentanchor = top|hcenter
			position = {{ 0 378 }}
			direction = horizontal
			spacing = 4
			alwaystransparent = yes
			icon = {{
				parentanchor = vcenter
				size = {{ 20 20 }}
				alwaystransparent = yes
				texture = "{ART}hammer.dds"
			}}
			textbox = {{
				parentanchor = vcenter
				autoresize = yes
				align = left|nobaseline
				alwaystransparent = yes
				using = fontsize_large
				raw_text = "#v [{value(f'cwp_sp_left_{s}')}|0]#!"
			}}
		}}
	}}""")
	# The arrow in the picture points left: to the launch pad, and to a hall with a smaller number
	right = at_least(var(f"cwp_sp_s{s}_for"), s + 1)
	for gui, pic, cond in ((f"cwp_sp_lend_{s}_sgui", "plus", eq(st, 1)), (f"cwp_sp_lend_{s}_sgui", "arrow", eq(st, 2)),
			(f"cwp_sp_swap_{s}_sgui", None, eq(st, 6))):
		o(f"""button = {{
			visible = "[And({cond}, {flag(gui[7:-5])})]"
			size = {{ 100% 100% }}
			onclick = "[{sgui(gui, 'Execute')}]"
			tooltip = "[{sgui(gui, 'ExecuteTooltip')}]" """)
		if pic == "arrow":
			for cond, turn in ((f"Not({right})", ""), (right, "\nmirror = horizontal")):
				o(f'icon = {{\nvisible = "[{cond}]"\nparentanchor = center\nsize = {{ 40 40 }}\nalwaystransparent = yes\ntexture = "{ART}arrow.dds"{turn}\n}}')
		elif pic:
			o(f'icon = {{\nparentanchor = center\nsize = {{ 40 40 }}\nalwaystransparent = yes\ntexture = "{ART}{pic}.dds"\n}}')
		else:
			o(f'icon = {{\nparentanchor = bottom|hcenter\nposition = {{ 0 -4 }}\nsize = {{ 28 28 }}\nalwaystransparent = yes\ntexture = "{ART}arrow.dds"\n}}')
		o("}")
	confirm(o, f"hall{s}", 82, 8, f"cwp_sp_cancel_{s}_sgui", f"cwp_sp_s{s}_type")
	o("}")


def pad(o, space):
	launch = "cwp_sp_launch_sgui"
	o("""
	### Launch pad
	type cwp_sp_pad = widget {
		size = { 126 408 }
		max_update_rate = 8
		tooltip = "cwp_sp_pad_tt" """)
	o(icon("pad", 0, 0, 126, 408))
	o(icon("tower_empty", 4, 60, 20, 240))
	strips(o, "tower_full", 4, 60, 20, 240, value("cwp_sp_pad_fuel"), 40, 48)
	o(f'widget = {{\nvisible = "[{is_set("cwp_sp_s0_type")}]"\nsize = {{ 100% 100% }}\nalwaystransparent = yes')
	rocket(o, 0, 44, 58, None)
	small_picture(o, space, 0, 30, 6)
	o(icon("helmet", 94, 292, 28, 28, eq(var("cwp_sp_s0_crew"), 1)))
	o("}")
	o(icon("button_dark", 27, 328, 72, 72, f"Not({flag('launch_ok')})"))
	o(f"""widget = {{
		visible = "[{is_set('cwp_sp_s0_type')}]"
		position = {{ 27 328 }}
		size = {{ 72 72 }}
		button = {{
			size = {{ 100% 100% }}
			enabled = "[{flag('launch_ok')}]"
			onclick = "[{sgui(launch, 'Execute')}]"
			tooltip = "[{sgui(launch, 'ExecuteTooltip')}]"
			icon = {{
				visible = "[{flag('launch_ok')}]"
				size = {{ 100% 100% }}
				alwaystransparent = yes
				texture = "{ART}button_lit.dds"
			}}
		}}
	}}
	widget = {{
		visible = "[{at_least(value('cwp_sp_odds_shown'), 1)}]"
		position = {{ 27 328 }}
		size = {{ 72 72 }}
		alwaystransparent = yes
		textbox = {{
			size = {{ 100% 100% }}
			align = center|nobaseline
			alwaystransparent = yes
			using = fontsize_large
			raw_text = "#v [{value('cwp_sp_odds')}|0]%#!"
		}}
	}}""")
	confirm(o, "pad", 98, 8, "cwp_sp_scrap_pad_sgui", "cwp_sp_s0_type")
	# No launch site yet: choose one
	o(f"""button = {{
			visible = "[{flag('found')}]"
			enabled = "[{flag('found_ok')}]"
			size = {{ 100% 100% }}
			onclick = "[{sgui('cwp_sp_found_sgui', 'Execute')}]"
			tooltip = "[{sgui('cwp_sp_found_sgui', 'ExecuteTooltip')}]"
			icon = {{
				parentanchor = center
				size = {{ 40 40 }}
				alwaystransparent = yes
				texture = "{ART}plus.dds"
			}}
		}}
	}}""")


def parts(space, out, dests):
	o = out
	o("\ntypes cwp_sp_gen_types {")
	for n, d in enumerate(dests, 1):
		place(o, space, n, d)
	o("\n### Ships under way: from the Earth to their place\ntype cwp_sp_ships = widget {\nsize = { 100% 100% }\nalwaystransparent = yes\nmax_update_rate = 4")
	for n, d in enumerate(dests[3:]):
		x = PLACES[d][0]
		track = value(f"cwp_sp_track_{d}")
		o(f"""progressbar = {{
			visible = "[GreaterThan_CFixedPoint({track},'(CFixedPoint)0')]"
			position = {{ 150 {62 + n * 7} }}
			size = {{ {x - 150} 14 }}
			alwaystransparent = yes
			direction = horizontal
			progresstexture = "gfx/interface/icons/generic_icons/transparent.dds"
			noprogresstexture = "gfx/interface/icons/generic_icons/transparent.dds"
			min = 0
			max = 1
			value = "[FixedPointToFloat({track})]"
			marker = {{
				icon = {{
					texture = "{ART}ship.dds"
					size = {{ 24 14 }}
				}}
			}}
		}}""")
	o("}")
	for d in dests:
		mine = [r for r in space.m if r["destination"] == d]
		o(f"\n### Missions: {space.dest[d]['name']}\ntype cwp_sp_cards_{d} = flowcontainer {{\ndirection = vertical\nspacing = 6\nmax_update_rate = 8")
		for i in range(0, len(mine), 4):
			o("flowcontainer = {\ndirection = horizontal\nspacing = 6")
			for r in mine[i:i + 4]:
				card(o, r)
			o("}")
		o("}")
	for s in (1, 2, 3):
		hall(o, space, s)
	pad(o, space)
	o("}")
	return o.text()
