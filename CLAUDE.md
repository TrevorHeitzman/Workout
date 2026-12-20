# Workout: project notes

A workout tracker the owner uses daily on his iPhone as a Home Screen app.
Live at https://trevorheitzman.github.io/Workout/ (GitHub Pages, `main` branch, repository root).

Keep this file current. When the owner decides something, add it under Decisions in the same commit as the change.

## Making a change

1. Edit files in `dev/`. The root `index.html`, `local.js`, `sw.js` and `manifest.webmanifest` are built: never edit them by hand.
2. Run `python3 dev/check.py`. It builds, runs every test and saves screenshots. Look at `dev/shots/all.png` after a visual change.
3. Commit and push to `main`. That is the release; he asked for updates to reach his phone this way. Pages takes a minute or two.
4. Confirm it is live: `sw.js` on the site should carry the version that the build printed (add `?v=` and something new to the address to avoid a cached copy).
5. Tell him to close and reopen the app.

| File | What it is |
|---|---|
| `dev/app.html` | The whole app: styles, logic, screens (Preact + htm, no framework build) |
| `dev/local.js` | Saves to the phone's localStorage; backup and restore |
| `dev/arts.json` | Character drawings (SVG) |
| `dev/sw.js` | Offline support |
| `dev/build.py`, `dev/check.py` | Build; build + test |

Read only the part of `app.html` you need: search for the function name. Add a check to `check.py` for each bug fixed.

## Working with the owner

- He is on his phone, tests on the real app and sends screenshots. He wants to judge the real thing, not mockups.
- Plain language, short replies, no code talk. "Do what you think is needed" is a common answer: pick a sensible default and say what you chose.
- The repository is public. Never commit his workout history, a backup file or personal details. Tests use made-up data.

## Decisions

**Purpose**
- Functional first: open the app and log reps fast. Really nice and clean. Motivating, with Duolingo-like animations and a celebration on finishing.
- Should eventually suit every level, but must meet his needs now.

**Look**
- Dark, a sister app to Kakehashi (his WaniKani app): gradient cards (plain two-colour `grad()`; a lit/shaded version was tried 19 Dec and reverted at his request; so was a later one with a hue-drift gradient, top edge line and shaded characters with eyeshine) and friendly original characters (kettlebell, sloth, octopus, frog and others).
- Today page is the simple version: one card per exercise. He turned down the busier "polished" one.
- He picked this exact Today layout from the mockups (16 Dec) and wants it kept while features are added: no title row: the weekday row is the top of the page (17 Dec: he had the title, day line and streak removed entirely; hold a day to change its type, tap today's date to go back to today), then the cards, then the tabs. New features must fit into it, not change it.
- Cards are always the small one-line tiles: name and set bars with reps above each on the left, then the character (76 wide, nudged so the drawing itself is centered: `AOF`), then the round ✓ to log. No − / + reps box on training days since 19 Dec (he asked): the ✓ logs the target, and he taps a logged set to fix it. Max test days use the same one-line layout since 19 Dec (see below). No "3 sets of" line since 18 Dec. Above a bar: the target in soft text, or what he did in bright white once logged. Since 19 Dec the weight shows under each bar (number only, no "lb"; "BW" for 0 = bodyweight). Since 19 Dec, tapping any set (its reps, bar or weight) opens an edit bar above the tabs: trash, − reps +, − weight + ("25 lb" or "BW"), ✓. No labels. Its look since 19 Dec (his pick, option 5 of the refined set, colours kept neutral): trash and ✓ are separate round floating buttons (52, like the + and undo, same soft shadow), with one dark pill between them holding reps and weight split by a thin line; thin grey − / +, small grey units ("reps", "lb", "s"; "reps" added 19 Dec, he asked). The max test edit bar (`MxBar`) uses the same look. It stays above the tabs: putting it just below the card being edited (plain, or as a tucked-under drawer) was shown 19 Dec and he kept it where it is. On a logged set it fixes that set; on a set still to do, reps set that set's target for the day and weight changes the exercise's weight (±5), which carries to later sets and workouts. Trash removes the set from that day (not the last one) and the editor moves to the set before it. While editing, a dashed + (an even 12-dash ring, drawn as an SVG background) sits right after the set bars, centered on them: it adds a set for that day, up to 10 (19 Dec; was 5). Sets come in rows of 5: sets 6-10 go in a second row under the first and the card grows; the character is then centered between the two rows (`.rw2`). Both rows share the same 5 columns, so bars in the second row are the same size as the first (19 Dec, he asked). With exactly 5 sets while editing, the + gets its own full second row, so the card is the same size as with more sets. Several sets can be selected at once (19 Dec): tap sets to add them, tap a selected one to drop it (dropping the last closes the editor); press on a set and slide across others to select them, or start on a selected set and slide to deselect. A slide is judged by column only (the finger can leave the card), always stays on the row it started on (1-5 or 6-10, he asked), and covers every set between start and finger: no gaps. A touch on a set selects nothing until it moves sideways: moving up or down scrolls the page as usual, and a plain tap selects on release. Reps and weight changes then set every selected set to the same value; trash removes them all. Selected sets show in yellow. The editor works on a copy (`snap`): ✓ keeps the changes (with undo); tapping anywhere else on the screen closes it and puts everything back, including deleted or added sets (19 Dec, he asked). Same tiles whatever the number of exercises (18 Dec, "for now"). Before that, the tall cards with a large character were used for 3 or fewer; that code is still there (`Card(s,e,one)`).
- Tapping a character makes it wiggle, the same hop as after logging a set (19 Dec).
- Future days look and work exactly like today (19 Dec, he asked): same cards, the ✓ logs, sets can be edited. If he does a workout earlier than planned he can log it on its day ahead of time. The old plan boxes (`Prev`) are no longer used.
- Max test days use the same cards as training days (19 Dec, he asked: "close to the training cards, intuitive"), no banner: name, one bar with the number above (the last max to beat in soft text, his result in white once saved) and the weight below (BW / 10, or "lb" for a weight max), then soft text beside it ("Beat 29", then "+3 on last time" / "Same as last time" / "First test"), the character and the ✓. ✓ saves the number shown. Tapping the bar opens the same pill edit bar (`MxBar`): − number +, − weight + (not for weight maxes), ✓ only keeps the change on the card, it does not save the max (19 Dec, he asked; the card's ✓ saves; on an already saved max it updates it); tapping elsewhere closes it and puts the number back (`S.mxe`). A saved max looks like a finished training card (grey, DONE, big check); tapping the check clears it, with undo. The old − / + box (`Step`) and the compact done row are no longer used.
- Each exercise has a max test type, set in You (19 Dec, he asked): most reps (default), heaviest weight for one rep (`mk:'lb'`, e.g. bench press: the box is in lb, ±5) or longest time (`sec`). Rep and time maxes carry a weight (changed in the edit bar, ±5) so pull-ups and the like can be tested with added weight; it starts at the last test's weight and is saved as `mw`. Weight-max exercises train at a fixed "Reps per set" (`start`, default 8) instead of a % of the max.
- The max test type follows the kind of exercise (19 Dec, he asked: "a curl is a one rep max type"). `KIND(name)` guesses it from the name: weighted lifts (curls, bench, deadlift, presses, rows, raises, extensions, flies, shrugs, anything "dumbbell" / "barbell" / "weighted") are one rep max; plank, holds, hangs, wall sit are time; the rest (push-ups, pull-ups, squats, dips…) are max reps. New "type your own" exercises get it on adding. A one-time pass (`cfg.kv`) moved his existing weighted lifts (Curls) to one rep max: goal cleared (it was in reps), training at 8 reps per set at his weight. Whenever the type changes (that pass, or the select in You) the exercise gets `kd` = that day: tests before it were in another unit, so charts and "Beat N" ignore them; they stay in History and the log. The goal is cleared on a change too. The Progress chart heading names the type: "One rep max", "Max reps" or "Longest hold".
- His three main exercises (push-ups, pull-ups, curls) must fit on screen without scrolling.

**Training**
- Every exercise every training day. Three sets each is our default; he has not confirmed the number.
- Target = 80% of the last max, rounded. Any day can be a training day.
- Max test every 4 weeks, on a Sunday, or any day he sets. One big set each.
- Cards show no last-session info (he had it removed 17 Dec). Tapping a card does nothing, except its name, which opens the exercise details (19 Dec; see Progress tab). The old details sheet (`sheet:'ex'`, `tap()`) is unused.
- No rest timer after a set (removed 17 Dec, "for now"). Undo still shows at the bottom after logging: since 19 Dec a round dark icon button (curved arrow, no text) on the left, level with the +, same shadow. The same button undoes a swipe-remove, a reset, "Ease me in" or deleted sets (while the set editor is open it floats just above it). It disappears 8 seconds after the action (19 Dec, he asked; was 5). It covers every workout change on Today: logging a set, a finished set edit (✓), deleted sets, swipe-remove, reset, moving a card, adding an exercise, removing one from your workouts, Ease me in.
- "Ease me in" offers sets at 75% of target after a long break, until the next max test.
- Add exercise is always visible on Today: just today, or every workout. Since 17 Dec it is a round white + floating above the tabs on the right (he picked it over a dashed card, a + in the week row and a small pill), with a medium drop shadow, also on the undo and Today buttons (19 Dec: he turned down a dark ring, found a heavy glow too much, then a light one too little). It is the same button in the same spot in every state (19 Dec): while a message bar shows (Undo, Ease me in), the bar ends short of it.
- No message bars on Today at all (19 Dec, he asked): removing, resetting or easing in just shows the round undo button. On any day other than today, a "Today" pill (text only) shows centred above the tabs (level with the +) and jumps back to today (19 Dec).
- Swipe left removes an exercise for that day only, with Undo. No "Bring back" link (removed 19 Dec, he asked): the + (Add exercise) lists removed ones to add back, with their sets and reps (no "Bring it back" wording), and adding shows no message bar.
- Add exercise opens on "Just today", listed first, then "Every workout" (19 Dec). Removing one under "In your workouts" keeps the page open and shows no message bar.
- Press and hold a card (about half a second) to lift it, then drag up or down to reorder (19 Dec). The order is saved for every workout (`cfg.ex`) and for that day's list if it has one. A hold never logs a set.

- Finished exercise (19 Dec, his pick): the same card, colour drained to grey (character too), a tilted white DONE stamp over the character (removed, then brought back 19 Dec), and the ✓ becomes just a big white check, no circle (his pick over green and over a white ring, 19 Dec). Tapping that check resets the exercise for the day (clears its sets and weights, keeps planned sets), with Undo. Sets stay tappable to fix. The old compact done row (`.fin`, with + Bonus) is now only used on max test days. The character must not move when a card finishes (checked in check.py).
- When every exercise is done, the "That’s today done" / "Monday is logged" card (`Scene`) sits above the cards, with static confetti kept off its text; tapping it shows the finish summary again (`again()`). No note box on Today ("How did it feel?" removed 19 Dec; old notes stay saved in the log as `note`). (19 Dec)

- The finish summary (`Party`) shows total reps and total weight lifted ("425 lb lifted", reps × weight per set) at the top, and each exercise's reps with its weight lifted or "bodyweight" (19 Dec).
- No fade or shadow above the tab bar (19 Dec): it will become iOS liquid glass later.
- Today always scrolls a little (2 px of extra room) so it bounces like a normal iPhone page even when everything fits (19 Dec).

**Progress tab**
- 19 Dec: a new one-page essentials Progress tab (strength line, records, workouts, weekly work) was built, then he asked to keep the old Goals / Analytics page and work from it instead: it was reverted. Mockups of that and of the extras (calendar, reps by exercise, all-time totals, weight chart) are not wanted for now.
- One page since 19 Dec (he asked; the Goals / Analytics switch is gone): no title, no grey header strip (`header.hw`, like Today); the exercise pills sit at the top of the scrolling area, then the picked exercise's goal and max test chart, its Volume chart, its details (stats, Last time, Strength, Records, Pounds lifted; see below), All goals, and Training activity (the calendar of every rep). Analytics' "max by test" bar chart was dropped as a repeat of the line chart.
- No "Next max test" box (removed 19 Dec, he asked). Max tests are a line chart (`.mtc`, last 8 tests, 19 Dec, he asked; bars before that): a dot per test with its value above (below when it dropped from the one before, so it doesn't sit on the line), green "+n" when it beat the previous one, dates below where they fit (the first and the latest always), a soft fill under the line, the latest dot solid and its date bold, in the exercise colour. A bar chart on a 0-based scale with a goal line was tried 19 Dec and undone at his request.
- Volume chart (`Vol(e)`, 20 Dec, he asked; was "Reps each week", 12 weekly bars; titled "Reps" for a day, then renamed "Volume"): the title sits above the box, outside it. In the box: the total for the period in big type with its dates under it ("Dec 14 – 20"), and on the right two round buttons: a chart icon that switches bars ↔ line (`S.rl`), and a period button that cycles 1w → 1mo → 6mo → 1y → 1w on each tap (`S.rp`), with All after 1y only once the exercise has sets from before the 1y window (20 Dec, he asked). 1w: a bar per day Sun–Sat (he asked), today's letter in white bold (not circled; he asked); 1mo: a bar per day for 30 days; 6mo: a bar per month (20 Dec, he asked; was weekly); 1y: a bar per month; All: a bar per year since the first set ("Since Mar 2022"). Numbers on the chart use commas. Numbers above bars when 12 or fewer; they hang above the bar without taking its height, so a bar is exactly as tall as its value (a bar equal to the average meets the line; it fell short once, 20 Dec). A dashed average line labelled "avg N" (1w and 1mo average workout days only, so rest days don't drag it down); no "Average N reps a…" line under the chart (removed 20 Dec, he asked). The line version skips rest days in 1w / 1mo, starts at the first week with reps and leaves out an empty current week or month. Bars and line share one layout: the line's points sit over the bar centres and the labels under the chart are the same row (`RW` = measured chart width), so nothing moves when switching. Touch or slide a finger across the chart (bars or line) to read a day / month (`S.rsel`); lifting the finger clears it (he asked): while touching, the big number and date line show that one, the other bars fade, the line gets a thin vertical line (no dot, he asked); a vertical slide still scrolls the page, future days and days / weeks / months with no reps can't be picked (sliding over them keeps the last pick). Other Progress boxes keep their titles inside.
- All goals: solid half-circle arcs filling up (19 Dec, he asked; were dashed ticks). Each shows just the arc, the percentage and the name (the "29/100" line was removed 19 Dec, he asked). Tapping a goal (`.gz`) picks that exercise, scrolls to the top and slides the pills so the picked one is in view (`pkShow`), with no outline on the picked one (19 Dec, he asked). An exercise with no goal (blank goal in You, `goal` 0) shows a grey empty arc with "No goal", and its card says "No goal set. You can add one in You." with no percentage or goal bar (19 Dec).
- The goal line counts in the exercise's unit: "40 more lb to reach 225 lb" for weight maxes, seconds for timed ones, reps otherwise (19 Dec, he asked).
- Exercise details (`Detail(e,inl)`; 19 Dec, his picks from mockups), split as he asked: "when you click a workout it should tell me where my max is at, my history sessions, my current max, my goal; everything else on the Progress page". (1) Today: tapping an exercise's name on a card opens a full screen (tabs stay; round back button; any tab tap closes it; a name tap right after closing an editor is ignored, `S.edT`) with: a hero card in the exercise gradient with the character, the type in capitals ("ONE REP MAX" / "MAX REPS" / "LONGEST HOLD"), current max with ↑/↓ on the test before, and the goal line ("15 more lb to reach 70 lb", %, white bar; "No goal set" otherwise); Max tests (the same line chart as Progress, `MaxChart(e)`); History (6 newest sessions and max tests, "See all"; each session shows its set bars, then the reps total in bold and the weight total under it, "bodyweight" without weight). (2) Progress, after Reps each week and before All goals, for the picked exercise (headings inside the boxes like the rest of Progress): a row of sessions / sets / lb lifted (reps or sec held without weight); Last time (his pick, option 1: a gradient card with the date, "2 days ago", the sets as bars like Today with weight under, then reps / lb lifted / best set); Strength (a line per week: estimated max from sets for one rep max lifts, Epley w×(1+r/30), else best or longest set; white dots for max tests; round y steps); Records (his pick, option 3: ringed line icons, date under, value right, green outlined NEW under 14 days: best max test, heaviest set, best set, and estimated max for lifts or best workout otherwise); Pounds lifted each week (only with weight; this week bright, dashed average). Workout length isn't tracked, so no minutes. Only data since `kd` is used. Flex children of the detail screen must not shrink (`.dhero` was squashed once). No "last time" or record pop-ups on Today's cards (he turned those down 19 Dec). The older `sheet:'ex'` details sheet is unused.
- The exercise pills (and All goals) list every exercise in his workouts plus any removed one he has logged sets or a max for (19 Dec, he asked).

**Streaks**
- Shown on the You tab (a row that opens the streak screen) and in the celebrations, not on Today.
- Counted in weeks, not days. His goal is 2 sessions a week.
- A session counts after at least one set of every exercise planned that day. Removed exercises don't count against it.
- Changing the goal must never punish him: past weeks and a finished week stay won.
- A freeze is earned every 4 weeks (2 at most) and covers a missed week. Rest days never break a streak.

**Platform**
- Home Screen web app, because he did not want Claude's bar at the top. The older Claude artifact copy is retired: don't update it.
- A native version (Expo / React Native, App Store) comes later, once the design settles. The screens would need rebuilding. He has Expo Go; whether he has a computer is unknown.

## iPhone rules learned the hard way

- `apple-mobile-web-app-status-bar-style` stays `default`. `black-translucent` blurs the header and leaves a gap under the tabs on iOS 26+. This tag is saved with the icon, so changing it means deleting and re-adding the app. Avoid that.
- `#tp`, the opaque strip at the very top, stops iOS blurring the header. Keep it fixed, full width and opaque.
- His screen: 402 x 874 pt, of which the app gets about 812 below the status bar.
- The Home Screen app and Safari keep separate logs. Deleting the icon can delete the log: always tell him to save a backup first.
- Screen heights under 800 use the compact layout (`.sm` styles). His phone uses the full layout: keep it that way, there are only a few spare points. Every phone, both layouts, uses the short header (`.ch`); Today's header (`header.hw`) is now empty: since 19 Dec the week row sits inside the scrolling area (`.mid.tw`) so it scrolls away with the cards (he asked).

## Data

localStorage key `workout-tracker-v1`, a map of documents. Never rename the key or drop old fields: his only copy is on the phone.

- `app/settings`: `{start, name, goal, testWeeks, ex:[{id,name,color,goal,pct,sets,start?,sec?,mk?,kd?,off?,wt?}], won:{weekSunday:1}, cel, ease, kv?}`
- `log/YYYY-MM`: `{days:{"YYYY-MM-DD":{s:{exerciseId:[reps]}, w?:{exerciseId:[lb per set, 0 = bodyweight]}, m:{exerciseId:max}, mw?:{exerciseId:lb added on a max test}, n?:{exerciseId:sets that day}, t?:{exerciseId:[target reps per set]}, x:[exercises that day], type:"train"|"max"|"rest"}}}`
- `wt` is the exercise's current weight in lb (missing or 0 = bodyweight). Older sets have no `w`: they show the current weight.
- Demo mode (19 Dec, he asked for mock progress data): opening the site with `?demo` uses a separate key, `workout-tracker-demo`, filled with made-up data (5 years since 20 Dec, he asked; was 16 weeks: a slow climb with a few dips, two breaks and some skipped weeks, ending on the same last five tests; 5 exercises: curls and bench press as one rep maxes, a timed plank). It is re-made when its `dv` (demo version, now 3) is different; curls train at 30 to 40 lb so the estimated max fits the tests. The real log is never read or written. In the Home Screen app it is switched on from You ("Show demo data", sets `workout-demo`=1; a "Demo data is on" box then sits at the top of You with "Back to my log"). To start the demo over, clear that key.
- A week is identified by its Sunday. `sec` marks timed exercises, in seconds.

## Next

1. Fix whatever he finds while using it.
2. Progress tab: improve the one-page Progress tab as he asks.
3. Native version, later.
