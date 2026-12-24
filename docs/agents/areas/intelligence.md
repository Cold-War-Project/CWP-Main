# The intelligence service

Built 2026-12-23 for the next patch; in the first combined run (1946 to 1960) the entry never opened, because it had `possible` without `is_shown_when_inactive`. Opened by script since 2026-12-24, so **nothing in this file has run in game yet**. Nothing here lands until Jack has seen it. Design: project files, `sprint-designs/military-arms-intelligence/design.md`, part C.

- **Entry:** `je_cwp_intelligence` opens for a major power or higher, or any country with a capacity of 4. `cwp_intel_open_service` adds it from the monthly pulse. Do not give it `possible` and `is_shown_when_inactive` instead: in the 1958 save no entry that opens by itself came back after it had closed. It has no bar and no ending. All monthly work runs from its pulse (`cwp_intel_monthly`), so a country without the entry can be a target but never collects.
- **Capacity** (`cwp_intel_capacity`): superpower 3, great power 2, major power 1; intelligence agency or secret police 2; 1 a level of home affairs; 1 each for `satellite_navigation`, `space_based_sensor_networks`, `cyber_warfare`; 1 for a great-power donor of military assistance; -2 during an inquiry. Secret police adds 2 to defense and costs `country_tech_spread_mult` -0.02 a level of home affairs.
- **Targets are the declared rivals.** There is no target picker and no hidden pact. One rival is drawn each month; the chance of a result is 6% plus the margin (our attack minus its defense), between 2% and 10%, with seven months between results.
- **Results:** a weapon design (45), a strategic warning (30, only if an AI rival holds the secret goal conquer, dominate or antagonize against us), a walk-in (15), a pilot with an aircraft (10). A design gives 15% of the technology's cost, or 7% if the source is protected, six months later. The weapon lines are listed in `cwp_intel_triggers.txt`, `cwp_intel_effects.txt` and `cwp_intel_names.txt` and must stay the same in all three; nuclear technology is left out.
- **Noticed:** 10% plus 3 for each point the rival's defense exceeds our attack, between 2% and 35%. The rival then expels, holds a trial, or turns the source (defense 4 or more).
- **A turned source is a deliberate deception.** Designs from that rival never arrive and warnings stay away. The report says "moderate confidence" at most, the tooltip says that sources can be turned, and the missing delivery is the clue. A design that we finished ourselves in the meantime is reported as set aside, true or false. It ends at war, after 36 months, or through Mole Hunt (10% a month), and `cwp_intel.9` then names what was false.
- **Policies:** Active Measures and Mole Hunt are standing stances (`je-design-patterns.md`), one at a time.
- **Red Scare:** a public trial during `je_cwp_red_scare` raises fear by 8 if the spy worked for the Eastern camp.
- **Rivalry fix:** `countries_are_valid_rivals` now lets a great power rival a superpower (the same lines as the hotfix, so they merge cleanly). Without it the Soviet rivalry toward the United States fails its own requirement.

## Test in game

| # | Question | If it fails |
|---|---|---|
| T11 | How many results does a major power get in ten years? Target 3 to 6 against an equal service. Does the AI ever hold a hostile secret goal? | Tune the roll |
| T12 | Is anything about a turned source visible to the victim before it ends? Check the option tooltips of `cwp_intel.1` | Move it into a hidden effect |
| T13 | Screens: the entry with and without a rival, both buttons, events `cwp_intel.1` to `.9`, the notifications, the secret police law | Shorten the text |
| T15 | Does the Soviet rivalry toward the United States survive the first weeks of 1946, before and after the fix? | Look at the other maintenance conditions of the pact |
| T16 | Does the design's progress land after six months, and does the technology panel show it? | Use a timed research modifier |
