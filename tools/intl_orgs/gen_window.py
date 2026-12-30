#!/usr/bin/env python3
"""Write gui/cwp_intl_orgs_window.gui, common/scripted_guis/cwp_io_window_sguis.txt and
common/scripted_effects/cwp_io_window_effects.txt.

The organizations tab is one page per organization, all built from the same few pieces, so it is described here as
data (PAGES) and written out. Edit this file, not the output. Run from the mod root:
    python3 tools/intl_orgs/gen_window.py
Design and checks: docs/agents/areas/intl-orgs.md, "The organizations tab".
"""

import glob
import re

ICONS = "gfx/interface/icons/cwp_icons/"
OWN = "gfx/interface/cwp_orgs/"

# org = member variable cwp_io_member_<org>; founded = global variable, or None when it exists from the start.
# rows: ("org", je)                          the organization's own entry: its buttons and members
#       ("vote", je, prop, needed, reason)   an open vote. needed = percent for the line on the bar, None = no bar
#       ("apps", app, needed)                every open application, one row each
#       ("entry", je)                        any other entry
#       ("raw", text)                        a piece of its own
PAGES = [
    dict(key="un", icon=ICONS + "united_nations.dds", org="un", founded=None, steps="cwp_io_un_outside",
         decisions=["cwp_un_apply_for_membership", "cwp_un24_observer", "cwp_un24_offer_seat"],
         due=["cwp_unsc_can_vote = yes"], due_props=[("un", x) for x in (
             "un_human_rights", "un_law_of_the_sea", "un_question", "un24_elections", "un_package")], due_apps=["un"],
         rows=[("apps", "un", 66.6),
               ("vote", "je_cwp_un_package", "un_package", 66.6, "cwp_pkg_vote_reason_tt"),
               ("vote", "je_cwp_unsc_case", "unsc_case", None, "cwp_unsc_vote_reason_tt"),
               ("vote", "je_cwp_un_question", "un_question", 66.6, "cwp_unq_vote_reason_tt"),
               ("vote", "je_cwp_un24_elections", "un24_elections", 66.6, None),
               ("vote", "je_cwp_un_res_human_rights", "un_human_rights", 66.6, None),
               ("vote", "je_cwp_un_res_law_of_the_sea", "un_law_of_the_sea", 66.6, None),
               ("entry", "je_cwp_unsg"),
               ("org", "je_cwp_un")]),
    dict(key="nato", icon=ICONS + "nato.dds", org="nato", founded="cwp_nato_founded", conference="cwp_io_nato_conf_open",
         decisions=["cwp_nato_call_conference", "cwp_nato_apply"], due_props=[("nato_conf", "nato_conf")],
         due_apps=["nato"],
         rows=[("vote", "je_cwp_nato_founding", "nato_conf", None, None), ("apps", "nato", 100),
               ("org", "je_cwp_nato")]),
    dict(key="wp", icon=ICONS + "warsaw_pact.dds", org="wp", founded="cwp_wp_founded", conference="cwp_io_wp_conf_open",
         decisions=["cwp_wp_call_conference", "cwp_wp_apply"], due_props=[("wp_conf", "wp_conf")], due_apps=["wp"],
         rows=[("vote", "je_cwp_wp_founding", "wp_conf", None, None), ("apps", "wp", 100), ("org", "je_cwp_wp")]),
    dict(key="oas", icon=OWN + "oas.dds", org="oas", founded="cwp_oas_founded",
         decisions=["cwp_oas_found", "cwp_oas_join"], due_props=[("oas", "oas_suspend")],
         rows=[("vote", "je_cwp_oas_suspension", "oas_suspend", 66.6, "cwp_oas_vote_reason_tt"),
               ("org", "je_cwp_oas")]),
    dict(key="oau", icon=OWN + "oau.dds", org="oau", founded="cwp_oau_founded", conference="cwp_oau_conference_open",
         decisions=["cwp_oau_call_conference", "cwp_oau_join"],
         rows=[("entry", "je_cwp_oau_founding"), ("org", "je_cwp_oau")]),
    dict(key="arl", icon=OWN + "arab_league.dds", org="arl", founded=None, decisions=["cwp_arl_join"],
         due_props=[("arl", "arl_res")],
         rows=[("vote", "je_cwp_arl_resolution", "arl_res", None, "cwp_arl_vote_reason_tt"), ("org", "je_cwp_arl")]),
    dict(key="imf", icon=ICONS + "imf.dds", org="imf", founded=None, steps="cwp_io_imf_outside",
         decisions=["cwp_imf_apply"], due_apps=["imf", "imf_loan"],
         rows=[("raw", "imf"), ("apps", "imf", 50.1), ("apps", "imf_loan", 50.1), ("entry", "je_cwp_imf_programme"),
               ("org", "je_cwp_imf")]),
    dict(key="wb", icon=OWN + "world_bank.dds", org="wb", founded=None, decisions=[],
         rows=[("entry", "je_cwp_wb_project"), ("org", "je_cwp_wb")]),
    dict(key="gatt", icon=OWN + "trade.dds", org="gatt", founded="cwp_trade_rounds_held", decisions=[],
         rows=[("raw", "gatt")]),
    dict(key="cmea", icon=OWN + "comecon.dds", org="cmea", founded="cwp_cmea_founded",
         decisions=["cwp_cmea_found", "cwp_cmea_join"], due_props=[("cmea", "cmea_plan")],
         rows=[("vote", "je_cwp_cmea_plan", "cmea_plan", None, "cwp_cmea_vote_reason_tt"), ("org", "je_cwp_cmea")]),
    dict(key="europe", icon=OWN + "europe.dds", org="ec", founded="cwp_eur_ec_founded",
         decisions=["cwp_eur_schuman", "cwp_eur_ec_apply", "cwp_eur_csce_call"],
         rows=[("vote_when", "je_cwp_eur_communities", "ec_admission", "cwp_io_ec_admission_open"),
               ("vote", "je_cwp_eur_csce", "csce_conf", None, None), ("org", "je_cwp_eur_communities")]),
    dict(key="asean", icon=OWN + "asean.dds", org="asean", founded="cwp_asean_founded",
         decisions=["cwp_asean_found", "cwp_asean_join"],
         rows=[("vote", "je_cwp_asean_question", "asean_question", None, None), ("org", "je_cwp_asean")]),
]

# Months each vote lasts. Its page shows a clock instead of the entry's status line, whose counts are in the flag rows.
MONTHS = dict(un_question=4, un24_elections=4, un_human_rights=6, un_law_of_the_sea=6, un_package=3, oas_suspend=3,
              arl_res=2, cmea_plan=3, ec_admission=6)

VOTES = ("yes", "no", "abstain", "pending")
MARK = dict(yes="yes", no="no", abstain="abstain", pending="wait")
APP_ORG = dict(un="un", imf="imf", nato="nato", wp="wp", imf_loan="imf")


def tidy(text):
    """Re-indent by braces, so the templates below need not care."""
    out, depth = [], 0
    for line in text.split("\n"):
        line = line.strip()
        if not line:
            if out and out[-1]:
                out.append("")
            continue
        code = line.split("#")[0] if line.startswith("#") else line
        lead = 1 if code.startswith("}") else 0
        out.append("\t" * (depth - lead) + line)
        if not line.startswith("#"):
            depth += line.count("{") - line.count("}")
    assert depth == 0, depth
    return "\n".join(out).strip() + "\n"


def flag_row(mark, source, label, tooltip=None):
    """label = text on hovering the mark; tooltip = text on hovering a flag, instead of the country's own."""
    tip = f'blockoverride "row_tooltip" {{ tooltip = "{tooltip}" }}' if tooltip else ""
    return f'''cwp_io_flag_row = {{
        blockoverride "row_visible" {{ visible = "[DataModelHasItems({source})]" }}
        blockoverride "row_label" {{ tooltip = "{label}" }}
        blockoverride "row_mark" {{ texture = "{mark}" }}
        blockoverride "row_count" {{ raw_text = "#v [GetDataModelSize({source})]#!" }}
        blockoverride "row_countries" {{ datamodel = "[{source}]" }}
        {tip}
    }}'''


def vote_rows(prop, reason):
    return "\n".join(flag_row(f"{OWN}vote_{MARK[v]}.dds", f"GetGlobalList('cwp_io_{prop}_list_{v}')", f"cwp_io_list_{v}",
                              reason if v != "pending" else None) for v in VOTES)


NEEDED = {66.6: "cwp_io_needed_two_thirds", 50.1: "cwp_io_needed_majority", 100: "cwp_io_needed_all"}


def bar_tip(share, needed):
    """'In favor: 71% (needed: two thirds)'. needed = the key, or a function that gives it."""
    return (f"raw_tooltip = \"[Localize('cwp_io_list_yes')]: #v [{share}|0]%#! [Localize({needed})]\"")


def line_at(needed, width, visible=""):
    return f'''icon = {{
        {visible}
        position = {{ {round(width * needed / 100) - 2} -4 }}
        size = {{ 3 22 }}
        texture = "gfx/interface/backgrounds/white.dds"
        color = {{ 0.95 0.8 0.45 1 }}
        alwaystransparent = yes
    }}'''


def clock(prop):
    if prop not in MONTHS:
        return ""
    opened = f"GetGlobalVariable('cwp_io_{prop}_open').IsSet"
    status = f'''blockoverride "entry_status" {{
        flowcontainer = {{
            visible = "[Not({opened})]"
            cwp_io_entry_status = {{}}
        }}
    }}'''
    return f'''{status}
    blockoverride "vote_clock" {{
        cwp_io_vote_clock = {{
            blockoverride "clock_visible" {{ visible = "[{opened}]" }}
            blockoverride "clock_text" {{ raw_text = "#v [GetGlobalVariable('cwp_io_{prop}_months').GetValue|0]#!/{MONTHS[prop]}" }}
        }}
    }}'''


def vote(je, prop, needed, reason):
    bar = ""
    if needed:
        bar = f'''blockoverride "vote_bar" {{
            cwp_io_share_bar = {{
                visible = "[GetGlobalVariable('cwp_io_{prop}_open').IsSet]"
                blockoverride "bar_tooltip" {{ {bar_tip(f"GetGlobalVariable('cwp_io_{prop}_share').GetValue", f"'{NEEDED[needed]}'")} }}
                blockoverride "bar_value" {{ value = "[FixedPointToFloat(GetGlobalVariable('cwp_io_{prop}_share').GetValue)]" }}
                {line_at(needed, 500)}
            }}
        }}'''
    return f'''cwp_io_vote_entry = {{
        blockoverride "entry_visible" {{ visible = "[EqualTo_string(JournalEntryType.GetKey, '{je}')]" }}
        {clock(prop)}
        {bar}
        blockoverride "vote_rows" {{
            {PKG_ROWS if prop == "un_package" else ""}
            {HALVES if prop == "un24_elections" else ""}
            {GA_ROWS if prop == "unsc_case" else ""}
            {vote_rows(prop, reason)}
        }}
    }}'''


HALVES = """flowcontainer = {
    visible = "[GetGlobalVariable('cwp_un24_first').IsSet]"
    direction = horizontal
    parentanchor = hcenter
    spacing = 20

    small_flag = {
        datacontext = "[GetGlobalVariable('cwp_un24_first').GetCountry]"
        visible = "[Country.IsValid]"
    }
    small_flag = {
        visible = "[GetGlobalVariable('cwp_un24_second').IsSet]"
        datacontext = "[GetGlobalVariable('cwp_un24_second').GetCountry]"
    }
}"""
PKG_ROWS = "\n".join(flag_row(i, f"GetGlobalList('cwp_pkg_list_{k}')", f"cwp_pkg_list_{k}", t) for k, i, t in (
    ("east", ICONS + "warsaw_pact.dds", None), ("west", ICONS + "nato.dds", None),
    ("struck", "gfx/interface/icons/generic_icons/red_cross.dds", "cwp_pkg_struck_reason_tt")))
GA_ROWS = "\n".join(flag_row(f"{OWN}vote_{MARK[v]}.dds", f"GetGlobalList('cwp_io_unsc_ga_list_{v}')", f"cwp_io_list_{v}",
                             "cwp_unsc_vote_reason_tt" if v != "pending" else None) for v in VOTES)

ORG_ROWS = {
    "je_cwp_un": flag_row(OWN + "seat_permanent.dds", "GetGlobalList('cwp_unsc_list_permanent')",
                          "cwp_unsc_permanent_members")
    + "\n" + flag_row(OWN + "seat_elected.dds", "GetGlobalList('cwp_unsc_list_elected')",
                      "cwp_unsc_elected_members")
    + "\n" + flag_row("gfx/interface/icons/generic_icons/observer_mode_icon.dds", "GetGlobalList('cwp_un24_observers_list')",
                      "cwp_io_observers_tt"),
}


def one_flag(mark, var, tip):
    """A country with a role: the chair, the seat."""
    return f'''flowcontainer = {{
        visible = "[GetGlobalVariable('{var}').IsSet]"
        direction = horizontal
        parentanchor = hcenter
        minimumsize = {{ @cwp_io_width_inner -1 }}
        spacing = 6

        widget = {{
            size = {{ 62 28 }}
            tooltip = "{tip}"

            icon = {{
                size = {{ 24 24 }}
                texture = "{mark}"
            }}
        }}
        widget = {{
            size = {{ 36 28 }}
            tiny_flag = {{
                datacontext = "[GetGlobalVariable('{var}').GetCountry]"
                visible = "[Country.IsValid]"
                parentanchor = center
            }}
        }}
    }}'''


# Only what no picture on the page says: the entry's own status line also counts the members.
ORG_STATUS = dict(je_cwp_cmea="cwp_io_cmea_plans")
OWN_STATUS = ("je_cwp_wb", "je_cwp_eur_communities")
CHAIR = "gfx/interface/icons/generic_icons/prestige.dds"
ORG_ROWS["je_cwp_nato"] = one_flag(CHAIR, "cwp_io_nato_president", "cwp_io_chair_tt")
ORG_ROWS["je_cwp_arl"] = one_flag("gfx/interface/icons/state_status_icons/state_capital_icon.dds", "cwp_arl_seat", "cwp_io_seat_tt")


def entry_shown(p):
    """When a country that is not a member sees the organization's entry: "always", or a trigger read from the entry."""
    je = next((r[1] for r in p["rows"] if r[0] == "org"), None)
    if not je:
        return None
    for path in sorted(glob.glob("common/journal_entries/*.txt")):
        text = open(path, encoding="utf-8-sig").read()
        head = re.search(rf"^{je} = \{{", text, re.M)
        if not head:
            continue
        start = text.index("should_show_when_not_involved = {", head.end())
        start = end = text.index("{", start) + 1
        depth = 1
        while depth:
            depth += {"{": 1, "}": -1}.get(text[end], 0)
            end += 1
        rule = text[start:end - 1].strip()
        return "always" if rule == "always = yes" else rule
    raise KeyError(je)


def sees(p):
    """Function: a country outside sees the entry, which names the organization and lists its members."""
    return f"GetPlayer.MakeScope.Var('cwp_io_sees_{p['key']}').IsSet"


def outsider(p):
    """Who is in, for a country that is not, while the organization's own entry is not shown to it."""
    if entry_shown(p) == "always":
        return ""
    lst = f"GetGlobalList('cwp_io_{p['org']}_members_list')"
    member = f"GetPlayer.MakeScope.Var('cwp_io_member_{p['org']}').IsSet"
    return f'''cwp_io_card = {{
        visible = "[And(DataModelHasItems({lst}), Not(Or({member}, {sees(p)})))]"
        blockoverride "card_content" {{
            {flag_row(p["icon"], lst, "cwp_io_list_members")}
        }}
    }}'''


def org(je):
    status = ""
    if je in ORG_STATUS:
        status = f'cwp_io_line = {{ blockoverride "line_text" {{ text = "{ORG_STATUS[je]}" }} }}'
    elif je == "je_cwp_nato":     # an ally has invoked Article 5
        status = '''flowcontainer = {
            visible = "[GetGlobalVariable('cwp_nato_article5_attacker').IsSet]"
            cwp_io_entry_status = {}
        }'''
    elif je in OWN_STATUS:
        status = "cwp_io_entry_status = {}"
    return f'''cwp_io_org_entry = {{
        blockoverride "entry_visible" {{ visible = "[EqualTo_string(JournalEntryType.GetKey, '{je}')]" }}
        blockoverride "org_status" {{ {status} }}
        blockoverride "org_rows" {{
            {ORG_ROWS.get(je, "")}
        }}
    }}'''


def entry(je):
    return f'''cwp_io_vote_entry = {{
        blockoverride "entry_visible" {{ visible = "[EqualTo_string(JournalEntryType.GetKey, '{je}')]" }}
    }}'''


def vote_when(je, prop, flag):
    # These votes are cast in an event (cwp_eur_int.4), not with buttons.
    return f'''cwp_io_vote_entry = {{
        blockoverride "entry_visible" {{ visible = "[And(EqualTo_string(JournalEntryType.GetKey, '{je}'), GetGlobalVariable('{flag}').IsSet)]" }}
        blockoverride "entry_head" {{
            flowcontainer = {{
                parentanchor = hcenter
                margin_top = 8
                small_flag = {{ datacontext = "[GetGlobalVariable('cwp_eur_ec_applicant').GetCountry]" }}
            }}
        }}
        {clock(prop)}
        blockoverride "vote_bar" {{}}
        blockoverride "vote_rows" {{
            {vote_rows(prop, None)}
        }}
        blockoverride "vote_buttons" {{}}
    }}'''


def scope(fn, name):
    return (f"GetScriptedGui('{name}').{fn}(GuiScope.SetRoot(GetPlayer.MakeScope)"
            f".AddScope('cwp_app_applicant', Country.MakeScope).End)")


def apps(app, needed):
    var = f"Country.MakeScope.Var('cwp_app_{app}"
    buttons = "\n".join(f'''cwp_io_ballot_button = {{
            blockoverride "ballot_chosen" {{ visible = "[{scope('IsShown', f'cwp_app_{app}_{v}_cast_sgui')}]" }}
            blockoverride "ballot_do" {{
                enabled = "[{scope('IsValid', f'cwp_app_{app}_{v}_sgui')}]"
                tooltip = "[{scope('ExecuteTooltip', f'cwp_app_{app}_{v}_sgui')}]"
                onclick = "[{scope('Execute', f'cwp_app_{app}_{v}_sgui')}]"
            }}
            blockoverride "ballot_icon" {{ texture = "{OWN}vote_{v}.dds" }}
        }}''' for v in ("yes", "no", "abstain"))
    lists = "\n".join(flag_row(f"{OWN}vote_{MARK[v]}.dds", f"Country.MakeScope.GetList('cwp_app_{app}_list_{v}')", f"cwp_io_list_{v}")
                      for v in VOTES)
    veto = ""
    if app == "un":
        veto = "\n".join(f'''cwp_io_vetoer = {{
            visible = "[And(Country.MakeScope.Var('cwp_un_vetoer_{n}').IsSet, EqualTo_CFixedPoint({var}_vetoed').GetValue, '(CFixedPoint)1'))]"
            tooltip = "cwp_io_vetoer_{n}_tt"
            blockoverride "vetoer" {{ datacontext = "[Scope.GetCountry.MakeScope.Var('cwp_un_vetoer_{n}').GetCountry]" }}
        }}''' for n in range(1, 6))
    line, need = line_at(needed, 300), f"'{NEEDED[needed]}'"
    if app == "un":     # a government that claims a seat needs only a majority
        line = (line_at(needed, 300, f'visible = "[Not({var}_majority\').IsSet)]"') + "\n"
                + line_at(50.1, 300, f'visible = "[{var}_majority\').IsSet]"'))
        need = f"Select_CString({var}_majority').IsSet, '{NEEDED[50.1]}', '{NEEDED[needed]}')"
    loan = ""
    if app == "imf_loan":
        loan = '''textbox = {
            autoresize = yes
            align = left|nobaseline
            raw_text = "@money!#v [Country.MakeScope.Var('cwp_imf_request').GetValue|D]#!"
        }'''
    return f'''flowcontainer = {{
        visible = "[DataModelHasItems(GetGlobalList('cwp_app_{app}_applicants'))]"
        direction = vertical
        parentanchor = hcenter
        ignoreinvisible = yes
        spacing = 4
        datamodel = "[GetGlobalList('cwp_app_{app}_applicants')]"

        item = {{
            cwp_io_application = {{
                blockoverride "app_bar" {{
                    cwp_io_share_bar_small = {{
                        blockoverride "bar_tooltip" {{ {bar_tip(f"{var}_share').GetValue", need)} }}
                        blockoverride "bar_value" {{ value = "[FixedPointToFloat({var}_share').GetValue)]" }}
                        {line}
                    }}
                }}
                blockoverride "app_weeks" {{ raw_text = "#v [{var}_weeks_left').GetValue|0]#!" }}
                blockoverride "app_marks" {{
                    {veto}
                    {loan}
                }}
                blockoverride "app_may_vote" {{ visible = "[And(GetPlayer.MakeScope.Var('cwp_io_member_{APP_ORG[app]}').IsSet, Not(Country.IsLocalPlayer))]" }}
                blockoverride "app_buttons" {{
                    {buttons}
                }}
                blockoverride "app_lists" {{
                    {lists}
                }}
            }}
        }}
    }}'''


def number(icon, text, tip, visible=""):
    return f'''cwp_io_number = {{
        {visible}
        tooltip = "{tip}"
        blockoverride "number_icon" {{ texture = "{icon}" }}
        blockoverride "number_text" {{ raw_text = "{text}" }}
    }}'''


def raw(key):
    if key == "imf":
        me = "GetPlayer.MakeScope.Var('%s')"
        top = "\n".join(f'''cwp_io_share_flag = {{
            visible = "[GetGlobalVariable('cwp_imf_top_{n}').IsSet]"
            datacontext = "[GetGlobalVariable('cwp_imf_top_{n}').GetCountry]"
        }}''' for n in range(1, 6))
        member = "visible = \"[GetPlayer.MakeScope.Var('cwp_io_member_imf').IsSet]\""
        debt = "visible = \"[GetPlayer.MakeScope.Var('cwp_imf_owed').IsSet]\""
        g = "gfx/interface/icons/generic_icons/"
        return f'''cwp_io_card = {{
            blockoverride "card_content" {{
                flowcontainer = {{
                    direction = horizontal
                    parentanchor = hcenter
                    ignoreinvisible = yes
                    spacing = 18
                    {number(OWN + "vote_yes.dds", "#v [" + me % "cwp_imf_my_votes" + ".GetValue|0]%#!", "cwp_io_imf_votes_tt", member)}
                    {number(g + "money.dds", "#v [" + me % "cwp_imf_quota" + ".GetValue|D]#!", "cwp_io_imf_quota_tt", member)}
                    {number(ICONS + "central_bank.dds", "#v [GetGlobalVariable('cwp_imf_reserves').GetValue|D]#!", "cwp_io_imf_reserves_tt")}
                    {number(g + "red_cross.dds", "#n [" + me % "cwp_imf_owed" + ".GetValue|D]#!", "cwp_io_imf_owed_tt", debt)}
                }}
                flowcontainer = {{
                    direction = horizontal
                    parentanchor = hcenter
                    ignoreinvisible = yes
                    spacing = 14
                    margin_top = 4
                    {top}
                }}
                flowcontainer = {{
                    visible = "[DataModelHasItems(GetGlobalList('cwp_imf_borrowers'))]"
                    direction = horizontal
                    parentanchor = hcenter
                    ignoreinvisible = yes
                    spacing = 6
                    tooltip = "cwp_io_imf_borrowers_tt"

                    icon = {{
                        size = {{ 26 26 }}
                        texture = "{g}red_cross.dds"
                    }}

                    dynamicgridbox = {{
                        datamodel = "[GetGlobalList('cwp_imf_borrowers')]"
                        datamodel_wrap = 6
                        flipdirection = yes

                        item = {{
                            flowcontainer = {{
                                datacontext = "[Scope.GetCountry]"
                                direction = horizontal
                                minimumsize = {{ 78 26 }}
                                spacing = 3

                                tiny_flag = {{ parentanchor = vcenter }}
                                textbox = {{
                                    parentanchor = vcenter
                                    autoresize = yes
                                    align = left|nobaseline
                                    using = fontsize_small
                                    raw_text = "[Country.MakeScope.Var('cwp_imf_owed').GetValue|D]"
                                }}
                            }}
                        }}
                    }}
                }}
            }}
        }}'''
    if key == "gatt":
        # Trade rounds come with the economy branch (common/scripted_effects/cwp_trade_effects.txt). Without it the tab
        # stays hidden, because nothing sets cwp_trade_rounds_held.
        pips = "\n".join(f'''icon = {{
            size = {{ 34 34 }}
            texture = "{OWN}vote_{{}}.dds"
            visible = "[{{}}]"
        }}'''.replace("{}", "%s", 2) % (("yes", f"GreaterThanOrEqualTo_CFixedPoint(GetPlayer.MakeScope.Var('cwp_trade_rounds_signed').GetValue, '(CFixedPoint){n}')")
                                        if s else ("abstain", f"LessThan_CFixedPoint(GetPlayer.MakeScope.Var('cwp_trade_rounds_signed').GetValue, '(CFixedPoint){n}')"))
                         for n in range(1, 9) for s in (1, 0))
        return f'''cwp_io_card = {{
            blockoverride "card_content" {{
                flowcontainer = {{
                    visible = "[GetPlayer.MakeScope.Var('cwp_io_member_gatt').IsSet]"
                    direction = horizontal
                    parentanchor = hcenter
                    ignoreinvisible = yes
                    spacing = 8
                    tooltip = "cwp_io_gatt_rounds_tt"
                    {pips}
                }}
                {flag_row(OWN + "trade.dds", "GetGlobalList('cwp_io_gatt_members_list')", "cwp_io_list_members")}
                flowcontainer = {{
                    visible = "[GetGlobalVariable('cwp_io_gatt_round_open').IsSet]"
                    direction = horizontal
                    parentanchor = hcenter
                    ignoreinvisible = yes
                    spacing = 10
                    margin_top = 6
                    tooltip = "cwp_io_gatt_open_tt"

                    icon = {{
                        size = {{ 30 30 }}
                        texture = "{OWN}vote_wait.dds"
                    }}
                    tiny_flag = {{
                        visible = "[GetGlobalVariable('cwp_trade_round_sponsor').IsSet]"
                        datacontext = "[GetGlobalVariable('cwp_trade_round_sponsor').GetCountry]"
                        parentanchor = vcenter
                    }}
                }}
            }}
        }}'''
    raise KeyError(key)


def decisions(keys):
    return "\n".join(f'''cwp_io_decision_button = {{
        blockoverride "decision_visible" {{ visible = "[EqualTo_string(Decision.GetName, Localize('{k}_decision'))]" }}
    }}''' for k in keys)


def on_page(tab):
    on = f"GetVariableSystem.HasValue('cwp_io_tab', '{tab}')"
    return f"Or({on}, Not(GetVariableSystem.Exists('cwp_io_tab')))" if tab == "un" else on


def page(p):
    tab = p["key"]
    member = f"GetPlayer.MakeScope.Var('cwp_io_member_{p['org']}').IsSet"
    # Whoever sees the entry has the name in its header, except where steps stand before it
    shown = entry_shown(p)
    if tab == "gatt":
        named = ""
    elif p.get("steps"):
        named = f'visible = "[Not({member})]"'
    else:
        named = f'visible = "[Not(Or({member}, {sees(p)}))]"'
    top = "" if shown == "always" and not p.get("steps") else f'''cwp_io_page_head = {{
        {named}
        blockoverride "head_icon" {{ texture = "{p["icon"]}" }}
        blockoverride "head_name" {{ text = "cwp_io_head_{tab}" }}
    }}
    '''
    below = empty = ""
    if p.get("steps"):
        top += f'''cwp_io_join_steps = {{
            blockoverride "steps_visible" {{ visible = "[Not({member})]" }}
            blockoverride "steps_text" {{ text = "{p['steps']}" }}
        }}'''
    elif p["founded"] and tab != "gatt":
        out = f"Not(GetGlobalVariable('{p['founded']}').IsSet)"
        if p.get("conference"):
            out = f"Not(Or(GetGlobalVariable('{p['founded']}').IsSet, GetGlobalVariable('{p['conference']}').IsSet))"
        top += f'''cwp_io_note = {{
            blockoverride "note_visible" {{ visible = "[{out}]" }}
            blockoverride "note_text" {{ text = "cwp_io_tab_{tab}_not_founded" }}
        }}'''
        empty = out
    if tab == "gatt":       # a save from before the list was kept, until January
        empty = "Not(DataModelHasItems(GetGlobalList('cwp_io_gatt_members_list')))"
    if empty:
        below = f'''widget = {{
            visible = "[{empty}]"
            parentanchor = hcenter
            size = {{ 260 300 }}
            alwaystransparent = yes

            icon = {{
                parentanchor = bottom
                size = {{ 260 260 }}
                alpha = 0.1
                alwaystransparent = yes
                texture = "{p["icon"]}"
            }}
        }}'''
    if p["decisions"]:
        top += f'''
        flowcontainer = {{
            direction = vertical
            parentanchor = hcenter
            ignoreinvisible = yes
            datamodel = "[GetPlayer.GetDecisions]"

            item = {{
                flowcontainer = {{
                    ignoreinvisible = yes
                    {decisions(p["decisions"])}
                }}
            }}
        }}'''
    free, bound = [], []
    for r in p["rows"]:
        kind = r[0]
        if kind == "apps":
            free.append(apps(*r[1:]))
        elif kind == "raw":
            free.append(raw(r[1]))
        else:
            bound.append(dict(org=org, entry=entry, vote=vote, vote_when=vote_when)[kind](*r[1:]))
    entries = ""
    if bound:
        entries = f'''flowcontainer = {{
            direction = vertical
            ignoreinvisible = yes
            datamodel = "[AccessPlayer.GetGroupsForActiveJournalEntries]"

            item = {{
                flowcontainer = {{
                    visible = "[ObjectsEqual(JournalEntryGroup.Self, GetJournalEntryGroup('je_group_cwp_international_organizations').Self)]"
                    direction = vertical
                    ignoreinvisible = yes
                    datamodel = "[JournalEntryGroup.GetActiveJournalEntryTypes(GetPlayer.Self)]"

                    item = {{
                        flowcontainer = {{
                            datacontext = "[AccessPlayer.GetJournalEntry(JournalEntryType.Self)]"
                            direction = vertical
                            ignoreinvisible = yes
                            {chr(10).join(bound)}
                        }}
                    }}
                }}
            }}
        }}'''
    return f'''### {tab}
    flowcontainer = {{
        visible = "[{on_page(tab)}]"
        direction = vertical
        parentanchor = hcenter
        ignoreinvisible = yes
        spacing = 6

        {top}
        {chr(10).join(free)}
        {outsider(p) if tab != "gatt" else ""}
        {entries}
        {below}
    }}'''


def tab_button(p):
    k = p["key"]
    hide = "visible = \"[GetGlobalVariable('cwp_trade_rounds_held').IsSet]\"" if k == "gatt" else ""
    member = f"GetPlayer.MakeScope.Var('cwp_io_member_{p['org']}').IsSet"
    due = ""
    if p.get("due") or p.get("due_props") or p.get("due_apps"):
        due = f'''blockoverride "tab_due" {{ visible = "[GetPlayer.MakeScope.Var('cwp_io_due_{k}').IsSet]" }}'''
    return f'''cwp_io_tab_button = {{
        {hide}
        tooltip = "cwp_io_tab_{k}_tt"
        blockoverride "tab_not_selected" {{ visible = "[Not({on_page(k)})]" }}
        blockoverride "tab_selected" {{ visible = "[{on_page(k)}]" }}
        blockoverride "tab_click" {{ onclick = "[GetVariableSystem.Set('cwp_io_tab', '{k}')]" }}
        blockoverride "tab_icon_member" {{ visible = "[{member}]" texture = "{p['icon']}" }}
        blockoverride "tab_icon_outside" {{ visible = "[Not({member})]" texture = "{p['icon']}" }}
        {due}
    }}'''


TYPES = open("tools/intl_orgs/window_types.gui", encoding="utf-8").read()
FRAME = open("tools/intl_orgs/window_frame.gui", encoding="utf-8").read()


def sguis():
    out = ["# Cold War Project: what the organizations tab shows. Root = the player.",
           "# Written by tools/intl_orgs/gen_window.py: edit that file.", ""]
    for app in APP_ORG:
        for v in ("yes", "no", "abstain"):
            out.append(f'''cwp_app_{app}_{v}_cast_sgui = {{
                scope = country
                saved_scopes = {{ cwp_app_applicant }}

                is_shown = {{
                    trigger_if = {{ # no country while observing
                        limit = {{ exists = root }}
                        exists = scope:cwp_app_applicant
                        cwp_app_voted = {{ APP = {app} VOTE = {v} }}
                    }}
                    trigger_else = {{ always = no }}
                }}
            }}
            ''')
    return "\n".join(out)


def due_effect():
    """The amber marks and the number on the button are stored, so that the screen asks no script while it is drawn."""
    blocks = []
    for p in PAGES:
        lines = list(p.get("due", []))
        lines += [f"cwp_io_can_vote = {{ ORG = {o} PROP = {q} }}" for o, q in p.get("due_props", [])]
        lines += [f"cwp_app_owes_vote = {{ APP = {a} ORG = {APP_ORG[a]} }}" for a in p.get("due_apps", [])]
        if not lines:
            continue
        body, var = "\n".join(lines), f"cwp_io_due_{p['key']}"
        blocks.append(f'''if = {{
            limit = {{
                OR = {{
                    {body}
                }}
            }}
            set_variable = {var}
        }}
        else_if = {{
            limit = {{ has_variable = {var} }}
            remove_variable = {var}
        }}''')
    # A save without the list of the January refresh would show the trade page empty until next year
    blocks.append('''if = {
            limit = {
                has_global_variable = cwp_trade_rounds_held
                NOT = { has_global_variable_list = cwp_io_gatt_members_list }
            }
            cwp_io_list_gatt_members = yes
        }''')
    for p in PAGES:     # the page then leaves name and members to the entry
        rule, var = entry_shown(p), f"cwp_io_sees_{p['key']}"
        if not rule or rule == "always":
            continue
        if p["founded"]:
            rule = f"has_global_variable = {p['founded']}\n{rule}"
        blocks.append(f'''if = {{
            limit = {{
                {rule}
            }}
            set_variable = {var}
        }}
        else_if = {{
            limit = {{ has_variable = {var} }}
            remove_variable = {var}
        }}''')
    return f'''# Cold War Project: what the organizations tab reads instead of asking the script while it is drawn.
        # Written by tools/intl_orgs/gen_window.py: edit that file.

        # Country scope (a player): cwp_io_due_<page> = a vote of ours is due there, cwp_io_due_count = how many in all,
        # cwp_io_sees_<page> = outside the organization we still see its journal entry (the rule is read from the entry).
        # Runs weekly from je_cwp_un and when a player votes (cwp_io_cast_vote, cwp_app_cast).
        cwp_io_refresh_due = {{
            {chr(10).join(blocks)}
            set_variable = {{ name = cwp_io_due_count value = cwp_io_unanswered_votes }}
        }}
        '''


def write(path, text):
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        f.write(tidy(text))


if __name__ == "__main__":
    mid = len(PAGES) // 2
    frame = (FRAME.replace("%TABS_1%", "\n".join(map(tab_button, PAGES[:mid])))
             .replace("%TABS_2%", "\n".join(map(tab_button, PAGES[mid:])))
             .replace("%PAGES%", "\n".join(map(page, PAGES))))
    write("gui/cwp_intl_orgs_window.gui", TYPES + "\n" + frame)
    write("common/scripted_guis/cwp_io_window_sguis.txt", sguis())
    write("common/scripted_effects/cwp_io_window_effects.txt", due_effect())
