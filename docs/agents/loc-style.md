# Localization voice

How CWP flavor text should read. Applies to every player-visible prose string: journal entry `_reason` and outcome text, event `.d` and `.f`, decision and law descriptions, tech descriptions, concept text, country flavor text. Mechanical strings (tooltips that explain effects, button labels, status lines) stay plain and functional; see [`.claude/rules/localization.md`](../../.claude/rules/localization.md) for the file format and key rules. Where the content design guide's chapter 08 (written for a Victorian add-on) disagrees, this file wins.

Jack's brief (2026-11-18): our period is recent and heavily documented, so write about it the way people actually wrote about it. Lift the voice and the vocabulary from accessible histories, Wikipedia and period sources, written as if the events are real and happening now. Not academic, no dissertations, vanilla length.

## The voice

- **A good general history or encyclopedia, told from inside the moment.** Think of a Wikipedia article or a narrative historian (Gaddis, Judt, Westad, Cumings) written in the present tense. Events read like a contemporary dispatch or briefing: who did what, where, and what it means for us.
- **Journal entry `_reason`: the country speaks** (Jack, 2026-11-23). A JE owned by one country at a time (even if many countries can each have one) is written from the country's side, its government speaking, in the first person plural, as 59% of vanilla's are: "Our monarchy has come out of the war discredited...", "Fuel is selling far above its normal price, and our factories... feel it". Keep the sourced vocabulary and facts. JEs shared by several involved countries (`should_be_involved`: international organizations, decolonization, Germany, Korea, China, the Cold War) stay in the encyclopedic third person, where "we" would be ambiguous. Event text, buttons and tooltips are unaffected. The bloc objective JEs keep their impersonal doctrinal voice.
- **Present tense for the situation, past tense for background.** "The Supreme People's Assembly has proclaimed..." / "In August 1945 the United States proposed the 38th parallel..."
- **Concrete over abstract.** Name the institution, the place, the law, the number. "Elections to the central legislature in December 1945 gave the Muslim League every Muslim seat" beats "the League's strength has grown".
- **Use the words contemporaries and historians used.** Iron Curtain, fellow travelers, transfer of power, trusteeship, loyalty program, emergency, police action, Third World (from 1952), non-alignment (from the 1950s). Check that a term was in use at the time the text can appear; when in doubt use the plain description. Never coin a phrase (see the literature-terms rule in AGENTS.md).
- **People and institutions act; objects do not** (Jack, 2026-11-23). Give verbs to people, parties, governments and institutions ("the monarchy survives", "the Socialist Unity Party stays in power", "the voters keep the monarchy"), never to objects or symbols ("the crown stays", "the vote stands", "the throne holds the country together"). Avoid formula openers such as "The X question is closed: ..."; say what happens.
- **Accessible.** Short sentences, ordinary words, no jargon a reader of a newspaper would not know. Explain an acronym once or don't use it.

## Length

Match vanilla. Rough ceilings:

| String | Ceiling |
|---|---|
| Tech, law, building `_desc` | 2 sentences, ~50 words |
| Event `.d` | 2 to 4 sentences, ~80 words |
| Journal entry `_reason` | ~90 words, one paragraph |
| JE outcome / `_desc` text | 1 to 2 sentences |
| Event `.f` flavor | one quotation or one sentence |

### Journal entry interface text (Jack, 2026-11-18)

**Each element has one purpose, the one it has in vanilla** (Jack, 2026-11-23): a bar's `second_desc` names the other side or what a full bar brings, a status line says where things stand, a factor completes "+1 from ___". The full map, the auditor rules and the deliberate deviations are in [je-gui-purposes.md](je-gui-purposes.md); the limits below are the length side of it.

These strings sit in fixed-width widgets, so they are limits, not ceilings. Check every change in an in-game screenshot ([forge-testing.md](forge-testing.md), "GUI screenshot checks").

| String | Limit |
|---|---|
| Bars per journal entry | At most 3 visible at once, native bar included, and 2 unless the JE is a three-way contest (vanilla ceiling; see je-gui-purposes.md 7h). Bars stack and make the entry taller in the panel, list and outliner |
| Scripted bar `desc` | Drawn **on the bar** (504 px, one line): `Name: value`, about 40 characters, e.g. `#tooltippable;tooltip:[GetPlayer.GetTooltipTag],<bar>_explain_tt Western integration#!: #v [JournalEntry.GetCurrentBarValue(ScriptedProgressBar.Self)\|0]#!`. The explanation goes in `<bar>_explain_tt`, shown on hover |
| Scripted bar `second_desc` | Right-aligned on the same line; only drawn on `default_green` and script-defined (texture) bars. The other side of a two-sided bar ("Western camp") or what a full bar brings ("Open revolt"), in three words or fewer; never a number, a threshold or a legend in brackets, which go in the outcome conditions and `_explain_tt` (je-gui-purposes.md 7c) |
| `status_desc` | One line, about 50 characters (60 at most; `check_loc.py` notes lines wider than the outliner's 275 px), stating where things stand now: a stage or a live value. It is the only authored line in the outliner. No rules, goals or background; a JE with no meaningful stage may have none |
| Bar factor `desc` | A noun phrase that completes "+1 from ___" ("American support for self-determination"), no full stop |
| Outcome `header` / `effect_header` | Standard keys for one success and one failure. Several distinct endings get custom headers naming each: `The #b monarchy survives#! if:\n` / `If the #b monarchy survives#!:\n$EFFECT$` (or vanilla's `To achieve a #b X#! victory:\n` / `On a #b X#! victory:\n$EFFECT$`). A custom `effect_header` must contain `$EFFECT$`, or the effects are not shown |
| `conclusion_desc` | One or two short sentences on how it ended (CWP deviation D13 in je-gui-purposes.md) |
| Scripted button `name` | About 30 characters; longer names are cut off with "..." on the button. Title Case, as on most of the mod's buttons |
| Outcome and button conditions | One short line per condition. Wrap every `has_variable`, `has_global_variable`, bar comparison, `any_*` list and CWP scripted trigger in a `custom_tooltip` that says what it means to the player ("The fighting has ended", not "has global variable cwp_ccw_settled"). Prefer several one-line conditions to one long tooltip, so the player sees which one fails. Shared scripted triggers carry their own `custom_tooltip` |
| Money and derived numbers | Never show a raw computed sum: round the script value, or state it as a share ("Costs #v 2%#! of our GDP") in a `custom_tooltip` |

## Dynamic localization (Jack, 2026-11-18)

Never hard-code anything the simulation can change.

- **Countries that are actors** in the text (the player, the new state, the rival, the occupier) come from scopes: `[ROOT.GetCountry.GetNameNoFlag]`, `[SCOPE.sCountry('x').GetName]`, `.GetAdjective`, `.GetCapital.GetName`. If the event doesn't have the scope, add a `save_scope_as` in its `immediate`. A tag can be released, renamed, change government or be annexed.
- **Tooltips are never vague** (Jack, 2026-12-24). An effect tooltip states what happens, how much, to whom and for how long ("legitimacy #v -5#! for #v 2#! years", not "weakens the government"); a requirement tooltip names every law, number and technology it tests. A native line (`add_modifier`, `has_law`, `add_radicals`) already does this: leave it visible and do not repeat it. `hidden_effect`, variables, `add_progress` and every scripted effect called in a hidden follow-up print nothing, so they need a `custom_tooltip` whenever the player would notice the result; a bar change reads "$the_bar$ #v +5#!" (key `<bar>_up_5_tt`) or "$the_bar$: #v +1#! a month", and `check_bar_tooltips.py` finds the ones left out.
- **No passive voice in tooltips; a player who reads only that line knows who, how much, and until when** (Jack, 2026-12-24). Say who does what to whom ("We have released our political prisoners"). An effect names who gets it, since a country modifier such as `unit_offense_mult` reaches the whole army and never "the army against the rebels". Look up what ends it in the script (the pulse, the journal entry's end, default), and write "until we call off the offensive or the civil war ends", never "while in force". Add what the native lines leave out and do not repeat them. If a native `add_modifier` line already gives the amounts, the `custom_tooltip` only says when they end (`cwp_stance_lasts_tt`). `check_tooltip_voice.py` flags likely passives, "while in force" and vague verbs without a number. Vanilla's own tooltips stay as they are.

  | Before | After |
  |---|---|
  | While in force: strengthens our army against the rebels | From now on, all our units attack with #v +10%#! offense on every front, not only against the rebels. This lasts until we call off the offensive or the civil war ends |
  | Political prisoners have been released | We have released our political prisoners |
  | No withdrawal has been announced | We have not announced our withdrawal |
  | No tranche is paid while Communist ministers sit in the cabinet | We receive no tranche while Communist ministers sit in the cabinet |
  | This was done recently and cannot be repeated yet | At least #v 1#! year has passed since we last did this |
  | Strengthens our defense of the territory while the garrison is in force | All our units get this defense on every front, not only in the disputed territory, until we withdraw the garrison or the dispute ends |
- **Name the country the script has in hand** (Jack, 2026-12-24). A tooltip, event, notification, status line or button text about "the target", "a government" or "our patron" names that country when the script knows it: `[SCOPE.sCountry('x').GetName]` for a saved scope, `[THIS.GetCountry.GetName]` in a `custom_tooltip` that runs in the country's scope, `[SCOPE.sCountry('target_country').GetName]` in diplomatic action requirements, a variable or global variable that is certainly set while the text shows (else a customizable localization with a fallback). An event in the third person names its own country once. If the game picks the country only on click, pick it beforehand so the text can name it (the proxy-war decisions, `cwp_proxy_draw_targets`). A decision's name and `_desc` have no ROOT: only `GetPlayer` and global variables work there. Text about many countries at once, and law, technology and modifier descriptions, stay general.
- **Leaders and office-holders** come from scopes (`GetRuler.GetFullName`, `GetHeir`, a saved character) or are named by role ("the prime minister", "the Congress leadership"). Never write "Attlee", "Rhee" or "Kim Il Sung" in present-tense text: someone else may hold the job.
- **Conditional history.** If a fact in the text depends on a variable or a branch (UN-observed elections, a party winning, a war's result), either use the scope/variable through custom localization or leave the fact out. Read the script that fires the text before writing it.
- **Hard-coding is fine** for past-tense facts from before 1946.1.1 (the 38th parallel, the Atlantic Charter, the 1945 elections), place names and geography, and attributions of real quotations.
- **Nothing after the start date is settled fact** (Jack, 2026-11-18). Do not mention anything that happened after 1946.1.1 in our history (the Truman Doctrine, NATO, the Partition of India, the Korean War) as if it has happened, unless the text can only appear because the content chain made it happen in the game (the event is gated on it, or fired by it). This covers quotations too: a quote from 1952 only belongs on content that fires after the thing it talks about happened in-game. Background before 1946.1.1 is safe.
- **Long-running JEs age.** A `_reason` shown in 1970 must not say "France has only just been liberated". Put start-date background in the past tense.

## Quotations

- `.f` flavor lines are the best place for real period voices: speeches, treaties, constitutions, resolutions, court opinions, party programs, newspaper headlines.
- **Never invent a quotation.** A line in quotation marks must be a real, checked quotation with an attribution: `"..."\n— Jawaharlal Nehru`. Mark it "(attributed)" when the attribution is uncertain. An unattributed sentence in quote marks reads as a fake quote; if it isn't real, drop the quote marks or replace it.
- Use sources from before 1946.1.1, or post-start sources only where the content chain guarantees the thing they describe happened (a proclaimed state's constitution on its proclamation event). For those, attribute without a year when the in-game date may differ ("Constitution of the Republic of Korea, Article 4").
- Public-domain primary sources (US government documents and court opinions, treaties, UN resolutions) can be quoted freely but briefly. Speeches and books still in copyright: a short quote (one sentence) with attribution. Never paste long passages from Wikipedia or a modern book; paraphrase in our own words.
- Verbatim quotes keep their original spelling ("centre", "programme"). Everything else is American spelling.

## Alternate history

When the simulation leaves the historical path, write the deviation in the vocabulary of the nearest real analogue. A Korea unified by Seoul borrows the language people used about real unifications and occupations; a neutral Korea borrows from the Austrian State Treaty. The text should read like what a historian would have written had it happened, not like a game announcing a branch.

## Event options

**Popup events should usually offer a real choice** (Jack, 2026-11-18; a guideline, loosened 2026-12-19: an event may be a choice between lesser evils or just a benefit). Aim for vanilla's spread: of 2,313 visible vanilla 1.15.1 events, 53% have two options, 23% three and 18% one (median 2, mean 2.2). Options need different consequences but need not be good; a choice between two bad options is fine, and so is a plain benefit. One option is acceptable when the event only formalizes something that has already happened (a state proclaimed, a treaty signed); it is not acceptable for "X happened, so now Y happens" when Y is a decision the player could plausibly make. See `.claude/rules/events.md`, and [`areas/event-choices.md`](areas/event-choices.md) for the vanilla statistics and per-event rationale.

Short, in character, and specific to the choice: "Send in the troops.", "Require the oath." Avoid filler reactions ("So it begins.", "Interesting.") and slogans nobody said.

## Habits to cut

These read as default AI prose. Rewrite on sight:

- **Closing aphorisms and twists:** "The occupation is over. The division is not." / "The peace will run on it too." / "Freedom is ours. What we make of it is the next question."
- **The "whether" sentence** that restates the mechanic: "Whether X happens depends on what A, B and C do next."
- **Balanced pairs** with no names: "Some demand...; others warn..." / "Supporters say... Critics call..." Name who argued what, or state the dispute plainly.
- **Personified abstractions:** "a new fear has taken hold", "history is watching", "the tide rises".
- **Stock phrases:** "a world divided between Washington and Moscow", "hangs in the balance", "against every expectation", "so it begins", "no longer ours to", "in all but name".
- **Invented quotations** (see above), em-dashes, rhetorical questions, and triplets added for rhythm.

## Sources worth using

- Wikipedia (for facts, dates and the terms in general use; never copy its sentences).
- Office of the Historian, *Foreign Relations of the United States* (public domain).
- Avalon Project (Yale) for treaties and declarations; UN Digital Library for resolutions.
- Wilson Center Digital Archive for Soviet, Chinese and Eastern bloc documents (quote briefly).
- Hansard and national parliamentary records; Truman, Eisenhower and Kennedy library speech texts.
- Accessible histories for vocabulary and framing: Gaddis *The Cold War*, Judt *Postwar*, Westad *The Global Cold War*, Cumings *The Korean War*, Darwin *The Empire Project*.

## Workflow

- Never write a bare `$` (it opens a `$key$` reference and logs "Unterminated '$'"): write "3.75 billion dollars" or use `@money!`.
- Change text only, never keys. Keep every `[...]` data function, `$key$` and `#format#!` intact.
- Check each fact you add. If you can't verify it, leave it out.
- Read the triggering script before editing an event or JE, so the text matches every way it can fire.
