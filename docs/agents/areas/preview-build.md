# The preview of the next major update

Branch `major-update-preview`, 27 December 2026. It is for playing and giving opinions, not for landing: features go to `dev` one by one from their own branches.

**Base:** the combined test build at 814f19a1f, which has been launched. An earlier state of it (a6087c5cb) ran as observer from 1946 to 1963 without a crash.

**Added on top, from 0.3.3:** Land Reform and farmland, state decrees that exclude each other, East Germany's color, the trade centers of Egypt and Cambodia, the later start of the crises in Kenya and the Gold Coast, the text on what ends a neglect cost, and India's odds of staying whole. The rest of 0.3.3 was already in, except the fifteen "strange stories" events.

**Switched off:** the second half of the campaign ([second-half.md](second-half.md)). Its entries, events and yearly readings have never been seen, because no run has passed 1963. The switch is `cwp_second_half_is_on` in `common/scripted_triggers/cwp_preview_triggers.txt`; every yearly and monthly pulse in `common/on_actions/cwp_sh_*.txt` reads it, and so does the offer of a peace dividend when the Cold War ends. Three of its entries could also have opened earlier and are off with it: Reform and Opening for China after the reformers win, After the Plan where a communist state falls, and debt relief. Still in: the late technologies, the later stages of the European Communities (they belong to that entry), and the changes to how the Cold War ends.

**Console events** (debug mode, throwaway game): `cwp_trial.*`, `cwp_show.*`, `cwp_showc.*`, `cwp_nw_trial.*`, `cwp_sp_trial.*`, `cwp_rad_trial.*`, `cwp_rem_trial.*`. The first lines of each file in `events/` say what they do. They never land. `cwp_trial.2` to `.9` open entries of the second half by hand, past the switch, and some later ones fire its events; what these entries count each year (such as aging and warming) stands still until the switch is on.
