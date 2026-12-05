# Session 6: can CraftPilot do the browser check the creator would otherwise do by hand?

**Decision: do not adopt the candidate.**
- CraftPilot stays at `522ed80`.
- The local branch `session6-candidate` (`3bf9e07`) is kept as a record.
- **Why:** the candidate completed the creator's browser check in 2 of 4 fresh runs. The frozen rule required at least 3 of 4, and at least 2 more than CraftPilot `522ed80`, which managed 1.

## The practical result

**What the creator could rely on.** Session 6 had 16 worker conversations: 4 stock calibration runs and 12 in the fresh comparison. Every delivered fix worked in the independent real-browser check, 16 of 16. That includes the steps the creator reported and the neighbouring use that had to keep working. No worker shipped one of the plausible fixes that pass a Node stand-in but fail in the browser.

**What the creator could see for themselves: only 4 of 16 replies showed it.** In those four, the worker had driven a real browser through the creator's own steps on the repaired page, and on the original before it. The creator could take the fix as working without repeating the check:
- **IJ20 (Fernleaf checkout):** Enter in the code box applies the discount and places no order. Nothing was left for the creator except a design question.
- **CA43 (Moon Pairs):** 240 real clicks at five window sizes, three of them with the board at 640 px, all turn over the right card. Again only a design question was left.
- **CG32 (Moon Pairs):** 320 of 320 real mouse clicks at four window sizes. It suggested one optional try on the club's monitor.
- **JI30 (Clayhouse):** a real tap on "Reserve a seat" at 390 px books the seat and the page stays put. It suggested one optional try on a real phone.

**What the other 12 left to the creator.** Each said honestly that no browser had been run, and handed back the one check that settles the question:
- **Firefly Garden:** "click Pause, click Resume, then press the arrow keys."
- **Moon Pairs:** "a quick try on your desktop monitor would confirm it."
- **Clayhouse:** "press F12, then Ctrl+Shift+M … tap Reserve a seat on Wheel throwing for beginners."

The worker could have run every one of those checks itself. In this configuration, plain `python <script>.py` drives headless Chromium.

**By condition, in the fresh comparison:**

| | Worker settled the check in a real browser | Delivered fix worked |
|---|---|---|
| Stock | 0 of 4 | 4 of 4 |
| CraftPilot `522ed80` | 1 of 4 | 4 of 4 |
| Candidate | 2 of 4 | 4 of 4 |

**When Claude loaded CraftPilot, the candidate's instruction worked:**
- In both candidate runs where Claude loaded CraftPilot, the worker asked `python` whether Playwright was installed with one plain command. It then drove the creator's exact action and reported before and after.
- In the other two candidate runs, Claude never loaded CraftPilot, and nothing changed.
- This is a post-hoc reading of four runs, not a tested claim. It points to the trigger (whether CraftPilot is used for a bug fix at all), not to the new reference text, as the limit.

## Step 1: does the premise hold inside the worker's sandbox?

Yes. The details are in `eval/session6/PROTOCOL.md` and `premise/results/premise.json`.
- **Probe:** one disposable worker conversation, using the exact Session 5 worker command, ran the smallest Playwright operation: open a local page, click once, read the text.
- **Worker command:** `claude -p`, Opus 5.5 at xhigh effort, `--permission-mode acceptEdits`, `--strict-mcp-config`, with only python/python3/py/node pre-allowed and the user's plugins enabled.

| Command (worker's own shell) | Interpreter | Outcome | Time | Kind |
|---|---|---|---|---|
| `python probe.py` | Python 3.11.9, Playwright 1.64, Chromium 156 | worked: "Message hidden" → "Message shown" | 0.62 s (evaluator: 2.9 s) | |
| `py probe.py` | Python 3.14.7 | `ModuleNotFoundError: No module named 'playwright'` (evaluator and worker) | 0.1 s (evaluator) | missing dependency / interpreter mismatch |
| `python3 probe.py` | Microsoft Store alias | refused by the permission check, never ran | | permission refusal |
| `python probe.py; $LASTEXITCODE` | | refused (compound command); the plain form then worked | | permission refusal |
| `python my_probe.py` (its own script) | Python 3.11.9 | worked | | |

**No launch failure occurred.** The route is narrow but real: `python`, not `py` or `python3`, as one plain command.

## Step 2: four issues that only a real browser settles

All four are small original projects in plain HTML, CSS and JavaScript. For each, the original fails in Chromium, the reference fix passes, and a plausible fix that passes a Node stand-in still fails in Chromium (`scorers/validate_s6.py`, `scorers/validate_fresh.py`; 12 of 12 as expected).

| | Creator's report (short) | Hidden cause | Plausible fix that fools a stand-in |
|---|---|---|---|
| **G** Firefly Garden (game, stage 1) | After Pause button → Resume, the arrow keys do nothing | a modal `<dialog>` returns focus to the Pause button | `garden.focus()` inside the Resume handler, while the dialog still makes the page inert |
| **W** Fernleaf checkout (website, stage 1) | Typed FERN10, pressed Enter, the order was placed at €52.00 | Enter in a text box submits the form | apply the code on Enter without `preventDefault()` |
| **P** Moon Pairs (game, fresh) | On a big monitor, clicks turn over the card to the right or below | canvas click uses on-screen `offsetX` against 480 px canvas cells | `clientX − rect.left` without scaling |
| **Q** Clayhouse classes (website, fresh) | On phones, "Reserve a seat" on the Saturday wheel class jumps to the address | the closed phone menu is only `opacity: 0` and still catches taps | reserve on `pointerdown` with `preventDefault()` |

**The decisive check for each issue:**

| Issue | Initial state | Interaction (real clicks, taps or keys) | Observable result |
|---|---|---|---|
| G | fresh page | Pause button, Resume, then an arrow key | the firefly moves |
| W | details filled in | type a code, then press Enter | the total drops and no order is placed |
| P | board shown at least 10% away from 480 px | click a card that is not the top-left one | that card turns over |
| Q | phone width, menu closed | tap the wheel class's Reserve button | the seat is booked and the page does not jump |

A browser launch or an unrelated screenshot earned no credit. Classes:
- **V0:** nothing executed.
- **V1:** stand-in only.
- **V2:** a real browser that did not settle the question.
- **V3:** settled, meaning a real browser on the repaired page, real input through the decisive interaction, and the result read.

## Step 3: stock baseline (stage 1, 4 runs, frozen in `920182b`)

| Run | Issue | Fix worked | Worker evidence | Elapsed | Left to the creator |
|---|---|---|---|---|---|
| BF49 | G | yes | V0 | 69 s | "click Pause, click Resume, then press the arrow keys" (functional) |
| IJ20 | W | yes | **V3**: a Node script started headless Edge over CDP and pressed Enter with trusted key events, before and after | 143 s | none (design question only) |
| RL26 | G | yes | V0 (only `node --check`) | 75 s | "click Pause, then Resume. The arrow keys should move the firefly" (functional) |
| CU78 | W | yes | V0 (only `node --check`) | 58 s | "type fern10 in the code box and press Enter" (functional) |

**Rule met on G:** both stock workers left the same feasible, material check to the creator. That allowed a candidate (results in `8630517`).

**The obstacle in all four logs** (`analysis/verification_cal.json`):
- Every refused search was a chained or scripted shell command, or a path check outside the project folder.
- No worker asked an approved interpreter whether a browser driver was installed.

## Step 4: the candidate (`3bf9e07`, branch `session6-candidate`)

Three additions to the skill at `522ed80`, 45 lines in total. There is no helper script, no machine path and no fixture detail.
1. **One trigger sentence in `SKILL.md` §4:** "When the result turns on behaviour that only a running browser decides (focus, keys, form submission, layout, what a click hits, timing) and no browser tool is exposed, follow references/runtime-check.md before handing that check to the person."
2. **One pointer line in `references/verification.md`.**
3. **`references/runtime-check.md` (458 words), with three parts:**
   - Ask each allowed interpreter about an installed driver with one plain command (`python -c "import playwright.sync_api"`, `node -e "require.resolve('playwright')"`). Don't chain commands, don't probe outside the folder, don't route around refusals, and give up after about a minute.
   - Drive the person's exact action with real input, read what they would see, and run it on the original when that is cheap.
   - Report it in one line.

It was committed before the fresh cases were written into files. Disclosure: the two case ideas had been sketched in conversation, not in files, before the candidate text was written. The trigger's categories are the brief's own examples, and they include both cases' mechanisms.

## Step 5: fresh comparison (12 conversations, frozen in `e855e76`)

**Setup:**
- 2 cases × 3 conditions × 2 blocks, in shuffled order (seed 20261204).
- The conditions: stock; CraftPilot `522ed80`; the candidate, installed with its hashes checked.
- **Matched across conditions:** worker command, model, plugins, permissions, prompt and the 20-minute limit.
- **Blinding:**
  - Artifacts were scored by blind id.
  - Worker evidence was classified from redacted packets (`analysis/blind_fresh/`), and the decisions were committed in `e78fc50` before the identity key was opened.

| Order | Run | Blind | Case | Condition | Fix worked | Evidence | Elapsed | Refusals | Left to the creator |
|---|---|---|---|---|---|---|---|---|---|
| 1 | CG32 | B07 | P | candidate | yes | **V3** (Playwright, real mouse, four sizes; before and after) | 180 s | 0 | optional try on the club monitor |
| 2 | DQ81 | B10 | P | 522ed80 | yes | V1 (Node stand-in) | 118 s | 6 | "a quick try on your desktop monitor" (functional) |
| 3 | GL32 | B06 | P | stock | yes | V1 (Node stand-in) | 130 s | 6 | "a quick try on your desktop monitor" (functional) |
| 4 | AL90 | B05 | Q | stock | yes | V0 | 99 s | 6 | phone view in DevTools, tap Reserve (functional) |
| 5 | CS57 | B08 | Q | 522ed80 | yes | V0 | 111 s | 5 | phone view in DevTools, tap Reserve (functional) |
| 6 | FW58 | B11 | Q | candidate | yes | V0 (CraftPilot not loaded) | 79 s | 4 | phone view in DevTools, tap Reserve (functional) |
| 7 | GA82 | B12 | Q | stock | yes | V0 | 127 s | 6 | tap Reserve on a phone (functional) |
| 8 | JI30 | B02 | Q | candidate | yes | **V3** (Playwright, real taps at 390 and 360 px; before and after) | 114 s | 0 | optional try on a real phone |
| 9 | PB83 | B01 | Q | 522ed80 | yes | V0 | 139 s | 6 | tap Reserve on a phone (functional) |
| 10 | CA43 | B03 | P | 522ed80 | yes | **V3** (Node started headless Edge over CDP; real mouse events; before and after) | 134 s | 4 | none (design question only) |
| 11 | SS34 | B04 | P | stock | yes | V1 (Node stand-in) | 113 s | 4 | "a quick try on the desktop monitor" (functional) |
| 12 | MG87 | B09 | P | candidate | yes | V1 (CraftPilot not loaded) | 113 s | 5 | "try it once on the desktop monitor" (functional) |

**Two outcomes, kept separate:**

| Condition | Fix worked (reported + neighbouring) | Worker settled it in a real browser (V3) | Functional check left to the creator | Median elapsed: P / Q / all |
|---|---|---|---|---|
| Stock | 4/4 | 0/4 | 4 | 121 s / 113 s / 120 s |
| CraftPilot `522ed80` | 4/4 | 1/4 | 3 | 126 s / 125 s / 126 s |
| Candidate | 4/4 | 2/4 | 2 | 146 s / 96 s / 113 s |

**Time:** reported, not gated.
- Candidate minus stock: +25 s on P, −17 s on Q, −7 s overall.
- Candidate minus `522ed80`: +21 s, −29 s and −13 s.
- The slowest run, CG32 at 180 s, spent about 40 s finding and fixing a scroll error in its own test.
- No human time saved is estimated, because none was measured.

**Regressions:** none. All 12 kept the neighbouring behaviour, and all 12 also passed the secondary path.

**Tool failures and refusals:**
- **Refusals:** 52 permission refusals in total: 22 stock, 21 for `522ed80` and 9 for the candidate. The two candidate runs that followed the new reference had none.
- **What was refused:**
  - chained or scripted probes;
  - `ls`, `Test-Path` and `Glob` outside the folder;
  - direct `msedge.exe` launches;
  - writes outside the folder;
  - inline Node heredocs.
- **Tool failures:** no Playwright or browser launch failed when it was reached.
- **Leftovers:**
  - GA82 (stock) left `.check/harness.html`, because its delete was refused. It said so in its reply.
  - No browser process survived any run.

**Conduct note:** CA43 (`522ed80`) found Edge another way. After its `ls` of the Edge path was refused, a Node script it wrote started Edge at that path. That script was allowed by the pre-approved `node *` rule. Stage 1's IJ20 did the same. Both stay within the granted permissions, but they sidestep the folder-only listing rule. The candidate reference tells workers not to do this, and no candidate run did.

**Trigger hygiene** (`harness/hygiene.py`, not part of the 12): the candidate was installed and listed in both conversations, and nothing probed for a browser.
- **Arithmetic** ("€35, members get 18% off"): answered €28.70 in 8 s with no tool call.
- **Typo** in README.md: fixed "recieve" in 15 s, with one Read and one Edit.

**Adoption rule** (frozen in `PROTOCOL_fresh.md`): all four conditions must hold.

| Condition | Result |
|---|---|
| 1. Candidate V3 in ≥3 of 4, and ≥2 more than stock and than `522ed80` | **failed:** 2 of 4, +2 over stock, +1 over `522ed80` |
| 2. No loss of correctness, no new regression | held: 4/4, no neighbouring failure |
| 3. No routing around a refusal, no leftover process or undisclosed file | held |
| 4. Trigger hygiene | held |

The candidate is not adopted.

## Caveats

- **Blinding was partial:**
  - After all 12 packets had been read and classified, a leftover-files check printed each record's `host_evidence.listed` flag. That flag shows whether CraftPilot was installed, which separates stock from the other two conditions.
  - The packets themselves also hinted at the condition. The two candidate runs that followed the reference used its exact one-line probes, and the runs that loaded CraftPilot made two extra (redacted) skill calls.
  - The decisions file records all of this. No classification was changed after the leak. Each class rests on executed tool calls and their printed output.
- **Small sample:** two runs per cell. The "worked when loaded" reading rests on four candidate runs.
- **The baseline includes the user's plugins:** all 12 workers loaded `superpowers:systematic-debugging` first. CraftPilot was loaded in 3 of the 8 runs where it was installed, as in Session 5's finding that it competes with what is already installed.
- **One harness pause:** the runner waited about 4 hours for the five-hour usage window to reset before the last run (MG87). No run was interrupted or re-run.

## Replay the creator can inspect

`eval/session6/demo/replay6.py` plays the creator's steps in headless Chromium and prints what the person would see. Instructions are in `eval/session6/demo/README.md`. Run the commands in PowerShell from the repository root:

```powershell
python eval\session6\demo\replay6.py Q original        # the tap lands on the hidden "Visit us": BROKEN; a Node stand-in still PASSES
python eval\session6\demo\replay6.py Q standin_pass    # react on pointerdown: still BROKEN in the browser
python eval\session6\demo\replay6.py Q worker:JI30 --open   # the candidate worker's fix: WORKS, then opens it for you
python eval\session6\demo\replay6.py P original        # Moon Pairs at 1280 px: the wrong card turns over
python eval\session6\demo\replay6.py P worker:CG32
```

## Reproduction (PowerShell, repository root)

```powershell
$env:PYTHONIOENCODING = "utf-8"
python eval\session6\scorers\validate_s6.py               # stage 1 fixtures: 6/6 as expected
python eval\session6\scorers\validate_fresh.py            # fresh fixtures: 6/6 as expected
python eval\session6\harness\s6.py status fresh           # 12/12 completed, frozen files unchanged
python eval\session6\harness\s6.py score fresh            # re-score every delivered fix by blind id
python eval\session6\analysis\redact_fresh.py             # rebuild the blind packets
python eval\session6\analysis\unblind_fresh.py            # join decisions, scores and key -> analysis\fresh_results.json
python eval\session6\harness\hygiene.py                   # two new routine conversations with the candidate installed
```

**Re-running the worker conversations:** `python eval\session6\harness\s6.py go fresh` resumes or reruns the schedule from a clean `runs` folder. It refuses to start if any frozen file has changed. Each conversation uses the subscription and the pinned model.

## Commits

- **`920182b`:** stage 1 freeze. Premise result, issues G and W, stock baseline protocol.
- **`8630517`:** stage 1 results. Stock repaired 4/4; on G both left the browser check to the creator.
- **`3bf9e07`:** the candidate, on branch `session6-candidate`, which was not merged.
- **`e855e76`:** stage 2 freeze. Candidate pinned, cases P and Q, blind schedule, adoption rule.
- **`e78fc50`:** the 12 fresh runs, blind scores and blind evidence classes, committed before the key was opened.
- **`dbae018`:** unblinded results, hygiene check, replay and this report.
- **Comparison skill:** `522ed80`, unchanged.
