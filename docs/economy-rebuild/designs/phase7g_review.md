# Phase 7g: independent review (build 9df46e168) and what was done

Reviewer: a read-only sub-agent briefed with the goal, the design, the diff and the rules. It found the stage machine, odds, scopes, references, text keys and the variable set/read balance correct (details in its report); check_mod gave 0 findings.

| # | Finding | Done |
|---|---|---|
| 1 (high) | `cwp_agri_climate_values.txt:85` had doubled braces (a plain string inside an f-string expression in `gen_agri_climate.py`), a load error once 7g turned the Green Wall adaptation on | Fixed. A search of every generated file for `{{`/`}}` found the same bug in 7c's soil-band trait removal (`cwp_agri_soil_update_band`, live since 7c): fixed too |
| 2 | "Cut the stage's scope" only cut land, so it was free on most stages | The cut also scales Irrigation Works, hydro and fishing caps. The option shows only where the stage has something to scale (`cwp_agri_mega_<key>_cut_scalable`); a third option, "Stretch the work over more years" (+12 months, `mega_stretch_months`), is always there |
| 3 | Qattara could be committed twice (button before the method event) | `cwp_agri_mega_qattara_choosing` hides the button until `.400` is answered |
| 4 | Great Polder stage-3 parameter collision | Potential-share and soil parameters have their own keys (`..._pot_share`, `..._pot_soil`); the generator asserts against duplicates |
| 5 | Great Polder qualification ignored coast potential | Qualification and the launch list need `cwp_agri_potential_coast >= cwp_agri_param_mega_polder_min` |
| 6 | Great Plan lapse removed belts it never planted | Belts it plants carry `cwp_agri_mega_gp_planted`; only those die. It plants only in our own states |
| 7 | Atlantropa dam failure left the lowered-sea penalties | `.402` removes `cwp_agri_mega_med_ports` and the dam trait |
| 8 | Qattara nuclear odds not shown | The risks text and `.400.d` list the nuclear stages, cost, odds, infamy and relations |
| 9 | Green Wall / Lake Chad restoration ran double | The climate restore takes only what the soil restore left |
| 10 | Two-country projects could stay halted for ever for the AI | Halted months are counted; the AI abandons after `mega_ai_abandon_months` (36) halted or in default |
| 11 | The food-crisis AI bonus swamped very rare weights | It applies to rare projects only |
| low | Qattara gate | `bucket_wheel_excavators` (amendment 25) |
| low | Events answered after the project ended | Every overrun, delay and setback effect runs only while the stage is active |
| low | Money checks | Higher dikes and the contamination clean-up cost one repair, with a margin check |
| low | `.400` with one option | Shown only where nuclear excavation is possible; otherwise the stage is committed directly |
| low | Notifications | "Very rare megaproject abroad" only for very rare projects |
| low | Status "halted" while suspended | Suspension is checked first and clears the halt |
| low | Jonglei | Not possible at war; the unrest modifier is removed from every state of the Sudd |
| low | Text | No article before Transaqua and Atlantropa; setback name capitalised; flavors; Virgin Lands description; `.403` "Opposition to NAWAPA"; "Great Polder" renamed "Polder Reclamation Scheme" |
| low | Inline numbers | Parameters for the roll point, restoration carry cap, AI debt and abandon months, Jonglei turmoil, every modifier duration, new-land soil; `tech_sched` dropped. Left inline: the pact's influence cost 25 (an engine field) and the Mediterranean port multipliers 1 and 2 (table data) |
| low | Not done, recorded | GMMR qualification does not pair an aquifer with its own coast; NAWAPA's builder gets no notice when the partner honors the agreement; launching while halted is still possible (the halt then shows at once) |
