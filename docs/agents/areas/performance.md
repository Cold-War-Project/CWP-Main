# Running cost

Jack, 24 Dec 2026: "performance should take precedence over nearly anything else besides fun." Players call the game unplayable after 2000. A year of an observer run takes about twice as long in the late 1980s as in 1946.

The number of pops is the first cause, and the game's own code works on them. So the first question for any feature is whether it adds pops, buildings, countries, military formations, treaties or characters that stay. Script comes second.

## Rule for every feature

1. **Nothing over pops every week or month.** Yearly at most, for the countries that need it, and keep the result in a variable.
2. **Monthly work only for countries that take part.** The on_action's `trigger` starts with a variable, a law or an open entry that few countries have. World-wide questions are asked once a month (`on_monthly_pulse`), not by each of 180 countries.
3. **Yearly before monthly.** If a player would not notice the difference, use `on_yearly_pulse_country`. Two features that count the same thing share the count.
4. **Cheap questions first.** Conditions are read in order. `has_variable`, `is_at_war`, `is_subject`, a law or a technology come before a country list, a state list or relations. `has_building` comes before `any_scope_building`.
5. **Windows read stored values.** A window asks its questions again and again while it is open. Work the answer out once a month for the player's country and let the window read the variable. The same goes for `is_shown_when_inactive` and `possible`, which every country keeps checking.
6. **What is added goes away.** Variables, list members, saved modifiers and treaties have an end: a time limit, or a line in the entry's clean-up. A list over dead countries is cleared.
7. **Modifiers change only when the state changes.** Don't take one off and put it back every month.
8. **Test cards say what it costs** where it matters: a line `Running cost:` with how often it runs, over what, and what was done to keep it small.

## Tools

- `python3 .claude/tools/running_cost.py [name]` ranks all pulses and all opening conditions by an estimate from the text. It compares features; it does not measure time.
- `check_mod.py` rule 16 warns about a pulse over a million statements a year, a pulse that can go through pops weekly or monthly, and entries with expensive opening conditions. A warning means "look at it", not "forbidden". The estimate can't see that a gate lets only two superpowers through.
- Only a timed run on the test machine says what a feature really costs.
