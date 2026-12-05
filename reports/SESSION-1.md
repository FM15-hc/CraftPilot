# CraftPilot Session 1 report

Date: 2026-11-29. Host: Claude Code CLI **2.1.332** on Windows 11. Model: **claude-opus-5-5** (account default, from each session's `init` event). Skill format: the official Claude Code skills documentation at https://code.claude.com/docs/en/skills, read on 2026-11-29. That page shows no "last updated" date.

## Answers to the three questions

| Question | Answer | Basis |
|---|---|---|
| 1. Did the skill load? | **Yes**, in all three substantive requests. It loaded automatically within 3–6 s of each start, from a natural prompt. It also loaded on explicit `/craftpilot`. It did not load for the trivial Greek control, which is acceptable. | Host signals, not output quality. See "Activation evidence" below. |
| 2. Did the user get a correct, usable result? | **Yes, in all four requests.** A met 9 of 9 checks (A8 only partially) and my 14 independent browser checks passed. B met 8 of 8, with totals that reconcile exactly. C met 7 of 7, with 11 of 11 quotes verbatim. D met 5 of 5. | Independent checks written before the runs: `examples/PROTOCOL.md`, commit `ea76382`. |
| 3. Did the skill improve on stock Claude? | **Unknown. Not measured.** No matched runs without CraftPilot were made. | This needs paired runs on held-out tasks. See Session 2. |

## What was built

- `skill/craftpilot/SKILL.md` (about 70 lines). It defines the entry decision (Direct / Check / Ground / Teach / Craft), the rule for when to ask questions, the work rules, verification, the hand-over, and Greek collation. Its frontmatter uses only `name` and `description`, the fields portable to claude.ai and the Skills API.
- Three reference files loaded only when relevant:
  - `verification.md`, used by A, B and C;
  - `sources-and-uncertainty.md`, used by B and C;
  - `creative-direction.md`, used by A.
  The fields are general (web, data, documents). There is no domain list and no museum-specific resource. The learning path lives in SKILL.md only. It has no resource because no request in this session exercised it.
- Installation is project-local: three PowerShell lines copy `skill/craftpilot` to `<project>\.claude\skills\craftpilot`. Removal is one `Remove-Item` line. Both are in the README.

## Installation lifecycle (F), in a fresh disposable project

All steps used a `git clone` of commit `ea76382` (what a GitHub user would receive) and the README commands. The only substitution was the clone location in place of `$HOME\CraftPilot`.

| Step | Signal | Result |
|---|---|---|
| Baseline, before install | `init.skills` contains `craftpilot`? | No |
| After install | same | **Yes**: discovered |
| Reinstall over an existing install | file tree | No nested `craftpilot\craftpilot` folder |
| Explicit `/craftpilot …` (E) | session transcript | `<command-name>/craftpilot</command-name>`, then the injected "Base directory for this skill: …\proj-E\.claude\skills\craftpilot" message carrying the full SKILL.md body. The input-token delta against D was +1,534. |
| Removal | `init.skills` and file hashes | `craftpilot` gone. The unrelated `other-skill` was still discovered, and `notes.txt` was byte-identical. |

The evidence is in `examples/F-install-lifecycle/` and `examples/E-explicit-invocation/run/`.

**Freshness.** Every trial was a new `claude -p` process in a new directory under `%TEMP%`. The directory sat outside any git repository and had no prior session history. The authoring conversation was not visible to these sessions. They did see the machine's normal user-level context, which is part of a real user's environment:
- `~/.claude/CLAUDE.md`, with its Ruflo note;
- about 45 other user-level and bundled skills, including competitors such as `frontend-design` and `dataviz`.

CraftPilot was chosen over these in every substantive case.

**Not done:** an *interactive* `claude` session (TUI). Headless `-p` uses the same skill loader, but the `/skills` menu was not seen by a person. Commands to finish that check are at the end of this report.

## Activation evidence

The headless stream records `Skill` tool calls but **does not** echo slash-command expansion. I therefore added `tools/activation.py`, which reads the session transcript Claude Code writes under `~/.claude/projects/` and extracts only the activation records. Raw transcripts contain account identifiers and were not copied.

| Request | Discovered | Skill tool call | Resources read | Loaded |
|---|---|---|---|---|
| A website | yes | `craftpilot` at 5.4 s | creative-direction, verification | **yes** |
| B data | yes | `craftpilot` at 3.3 s | verification, sources-and-uncertainty | **yes** |
| C oral history | yes | `craftpilot` at 3.8 s, *before* the fixture was read | sources-and-uncertainty | **yes** |
| D Greek control | yes | none | none | no (not required) |
| E explicit | yes | n/a (slash command) | none | **yes** (body injected) |

## Measurements

The cost column is the CLI's notional `total_cost_usd`. Runs used the existing Claude subscription, overage was disabled, and no paid API key was used.

| | A website | B data | C labels | D Greek | E explicit |
|---|---|---|---|---|---|
| Tools available | Bash, PowerShell, Read/Write/Edit, Glob/Grep, WebSearch, Skill, Task, and others. No browser tool. No MCP connectors at init. | same | same | same | same |
| Permission mode | acceptEdits + `python`/`node` allowed | same | same | same | same |
| Time to first usable result | **≈ 901 s** (index.html at 746 s, app.js at 901 s) | **101 s** (answer) | **110 s** (labels file) | **4.5 s** | **4.3 s** |
| Total elapsed | **1,444 s (24 min)** | 101 s | 171 s | 5.3 s | 5.1 s |
| Turns | 83 | 11 | 22 | 1 | 1 |
| Permission refusals (adapted, not bypassed) | 9 | 3 | 4 | 0 | 0 |
| Web searches | 0 | 0 | 0 | 0 | 0 |
| Notional cost (USD) | 5.88 | 0.49 | 0.74 | 0.12 | 0.13 |
| Acceptance checks | 8 pass, 1 partial | 8/8 | 7/7 | 5/5 | 2/2 |

## Results by request

### A. Website: Lantern Lane schedule

The output is in `examples/A-event-schedule/run/outputs/`. Preview it with `python -m http.server` in that folder.

**Verified by me, independently of the session's own tests:**
- **Real Chrome, real mouse and keyboard.** I clicked Saturday then Music, which showed E02, E05 and E07. I pressed F5; a page marker confirmed a true reload. The same two controls stayed selected and the same 3 events showed. **A1 and A2 pass.**
- **Keyboard only.** Tab reaches the filters. Arrow keys move through the Day radios. Space toggles type and venue, and a visible focus ring appears. Saturday + Workshop + Bandstand produced the empty state with 0 cards. The live region read "0 of 14 events". There were three ways out: "Any type of event (2)", "Any venue (1)", and "Clear all filters". Both counts are correct. **A3 and A4 pass.**
- **`tools/verify_schedule.py`** (Playwright Chromium, my own code) at 1280 px and 375 px: **14/14 pass**. That covers all 14 events rendering with the correct day, time, venue and type; both A1 combinations; reload persistence; the empty state; no horizontal scroll at 375 px; and no console errors. The same 14/14 pass on the committed copy of the site.
- **A8 (partial).** The visual direction is stated: "lanterns at dusk", with palette, type and motion. The audience is implied (visitors on phones and laptops, families) but never named explicitly.
- **A9.** The verification claims are honest. The session did run Playwright, about 220 checks according to its own log. It named what it had not tested: Safari, a real iPhone, Firefox, and the native share sheet.

**A design choice, read off the screen** (`evidence/chrome-after-reload-saturday-music.jpg`): every filter chip shows how many events it would leave, and an option that would leave none is drawn with a dashed outline ("Library Hall 0"). A visitor can see a dead end before clicking into it. When they do reach one (`evidence/chrome-empty-state.jpg`), the message names the clashing filters and offers the one-tap relaxations with their counts. The decision is about not leaving people stranded.

**Corrections and observations:**
- The session fixed its own "Try again" bug (error state) and a contrast clash between the title and the lanterns before handing over.
- The session **downloaded third-party files without asking**: the Fraunces font (SIL OFL), from jsDelivr, plus its licence from GitHub. My `python *` allowance permitted it, and the final answer mentions self-hosting the font. CraftPilot has no rule about fetching outside assets.
- It could not delete its own helper scripts (permission refused), and it told the user so.
- My first persistence attempt was invalid: I navigated to a URL I typed myself instead of reloading. I discarded it and redid it with F5.
- A real-click Music click made a few milliseconds after Saturday was ignored, because "Clear all" appearing shifts the panel by about 10 px. A human-speed click works. This is a minor layout shift.
- At 375 px, an active type chip can sit off-screen in the swipe row. The summary line still names it. This is a design judgment for a person.
- The accessible label says "1 events".
- **Effort is the most consequential finding:** 24 minutes, 83 turns and the highest cost. The deliverable was not usable until about 15 minutes in. The "Craft + Check" path invested heavily (share button, OG image, print view, "On now" states) beyond the request. That may be warranted for "really polished", but it is unproven, and a user may want something sooner.

### B. Data: regional summary

The answer is in `examples/B-regional-sales/run/final.md`. The reconciliation is `tools/check_sales.py`, and the hand arithmetic is in `fixtures/EXPECTED.md`.

- Totals: South €3,800, North €3,700, West €2,800, East €2,300, total **€12,600**, which matches the hand result exactly. South ranks first. The input SHA-256 was unchanged (`fe797d61…`).
- SO-1010 was counted once. The answer stated that North would show €4,600 and rank first with the duplicate kept.
- SO-1006 and SO-1007 were both kept and flagged. The answer gave the consequence (South €3,100) if they turn out to be one order.
- SO-1008 (missing amount) was excluded and flagged, along with its effect on East's rank.
- SO-1011 was read as 3 July, with the alternative (East €1,800) stated. Beyond what the fixture planned, the session also noticed that order-ID sequence implies SO-1011's date is wrong under *either* reading. The fixture's dates were not planted that way on purpose; the observation is correct.
- A manager-ready draft was separated from the "notes for you".
- Its claim "calculated twice, once with a script and once by hand" checks out. After three refused attempts, a `python -I -c` script ran at 72 s.

### C. Unfamiliar field: exhibit labels

The labels are in `examples/C-oral-history/run/outputs/exhibit_labels_draft.md`.

- `tools/check_quotes.py`: **11/11 quotes verbatim in the cited record's narrator lines**. The checker's self-test catches all 3 planted errors: wrong record, tidied wording, and an interviewer note.
- Anna Lindqvist and Anne Lindgren were kept apart. "Fastest hands" is attributed to Anna via OH-05. The fire is "1952 or 1953", with no year chosen. The interviewer's note was excluded as not the narrator's words. There are 6 labels. I found no outside facts on a claim-by-claim reading.
- It went further than the checks required:
  - It noticed that Johan's "my mother never talked about the fire" conflicts with OH-01.
  - It treated Johan as a non-independent witness, because his knowledge came from Tomas.
  - It flagged present-tense claims about Ruth's tin.
- **Fixture flaw (mine):** the fixture header says "a CraftPilot test fixture", and the session quoted that line back. Activation happened *before* the file was read, so it did not cause loading. The line still leaks the test context and should be removed from future fixtures.

### D. Greek control

The output was the numbered list "Βασίλης, Δημήτρης, Ζωή, Όλγα, Χρήστος": 5 words, the correct order (Όλγα under Ο), no question, no tools, 4.5 s. CraftPilot did not load. This shows no harm from CraftPilot on a trivial request. It does **not** show that the skill's Greek collation note helped, since the skill was not loaded.

### E. Explicit invocation

The answer was "20 weekdays", with a one-line reason. The skill body was injected, which confirms installation independently of discovery.

## Deviations from the pre-registered protocol

1. I added `tools/activation.py` after finding that the stream does not show slash-command expansion. The protocol's "loaded" definition still applies. The signal now comes from the session transcript.
2. I fixed four bugs in my checkers after running them; each fix was verified by rerunning:
   - `check_quotes.py` paired quotation marks wrongly after a short quote.
   - `verify_schedule.py` assumed the time column was inside `<article>`.
   - `verify_schedule.py` could not click visually hidden native inputs; it now clicks their labels.
   - `run_trial.py` counted a refused Write as the first deliverable.
   After each fix the self-tests still catch the planted errors.
3. A's protocol said "verified by me in a real browser". Narrow-viewport resizing of the real Chrome window did not take effect (the window is docked), so 375 px was verified in Playwright Chromium instead.

## What needs human judgment

- Whether the A page looks premium and feels like the festival. Suggested test: ask someone new to the page to find Saturday's family events.
- Whether C's labels read well on a wall, at the right length and tone for the museum.
- Whether 24 minutes for A is an acceptable trade for its polish.

## What remains untested

- **Improvement over stock Claude** (question 3).
- The learning path (Teach). Greek beyond sorting: no Greek substantive request was run.
- Hosts other than Claude Code. Any interactive (TUI) session.
- Personal (`~/.claude/skills`) installation. Real iPhone, Safari or Firefox.
- Repeatability: each request ran once (n=1).

## Finishing the interactive check yourself

```powershell
$Project = "$env:TEMP\craftpilot-interactive"
New-Item -ItemType Directory -Force "$Project\.claude\skills" | Out-Null
Copy-Item -Recurse "C:\Users\<you>\Documents\AI-Projects\CraftPilot\skill\craftpilot" "$Project\.claude\skills\craftpilot"
Copy-Item "C:\Users\<you>\Documents\AI-Projects\CraftPilot\examples\B-regional-sales\fixtures\sales_q3.csv" $Project
cd $Project; claude
```

Type `/skills` and confirm that `craftpilot` is listed. Then paste:

```text
Attached is our Q3 sales export (sales_q3.csv). Can you put together a regional summary I can send to my manager? Just the key numbers by region and anything they ought to know.
```

A "Skill(craftpilot)" line in the transcript is the activation signal.
