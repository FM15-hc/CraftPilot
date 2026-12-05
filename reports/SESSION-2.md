# Session 2: stock Claude Code vs Claude Code + CraftPilot

**Pilot result. Three tasks × three matched pairs = 18 scored runs. All 9 pairs completed and none were dropped.**

## Verdict

CraftPilot never made a scored result worse. Of the 9 pairs, 4 favour CraftPilot on quality, 5 tie, none favour stock, and none are non-comparable.

The gain is concentrated in one task, and its cause is uncertain:
- **Greek tutoring:** every stock tutor had a critical failure. Two worked the evaluator's transfer question all the way to λ = 5/2 when the learner asked how to solve it, and two made the same false side remark. Every CraftPilot tutor scored 9/9 and left the last step to the learner. But the skill was actually loaded in only 1 of those 3 runs. The other two had only the skill's one-line description in context, which mentions "learning or being tutored", so this pilot cannot separate a description effect from chance.
- **Stockroom reorder:** both arms got every decision right in all three pairs. CraftPilot loaded every time and made each answer 1.7–2.7× slower (31–57 s more), with 2.3–2.8× the steps and 1.8–3.4× the output tokens. It bought no measurable quality.
- **Booking site:** four defects in the frozen site-checking driver were corrected and applied to both arms. After that, five of the six sites pass every automated check. One pair favours CraftPilot (the stock page scrolls 11 px sideways on a phone after booking) and two tie. Time to the first working page favoured CraftPilot once (−481 s), stock once (+220 s), and tied once.
- **Not yet judged:** visual quality waits for a person to complete the blind review sheet.
- **Cost:** CraftPilot used about 15% more notional cost over the 18 scored runs ($21.06 vs $18.38; these are the CLI's list-price estimates, not bills).

## What was compared

| | |
|---|---|
| Protocol | Frozen in commit **`b2a4e5a`** before the first scored run (`eval/session2/PROTOCOL.md`). Changes after the freeze are listed in its change log (items 1–6) and summarised below. |
| Treatment | `skill/craftpilot` exactly as at commit **`522ed80`**, installed project-local in each treatment worker folder (`.claude/skills/craftpilot/`). Before every install it was extracted with `git archive` and checked by SHA-256: `SKILL.md` `e1c29007ea70b46a…`, `references/verification.md` `5a89716cc6ef9d8a…`, `references/sources-and-uncertainty.md` `02f59a66c750d255…`, `references/creative-direction.md` `3f0a8f16c8aa673f…`. The skill was not edited during the experiment. |
| Stock | The same installation and worker setup, without the skill folder. |
| Host and model | Claude Code CLI **2.1.332**, headless `claude -p`. Model **`claude-opus-5-5`** (Opus 5.5) with effort **xhigh**, pinned on every call; both match the user's defaults. The `init` event confirmed the model in every run. |
| Permissions and settings | `--permission-mode acceptEdits`. `python`, `python3`, `py` and `node` were pre-allowed in Bash and PowerShell; anything else needing approval was refused. `--strict-mcp-config`, so no MCP servers. Same user context in both arms (global CLAUDE.md, user skills including `frontend-design`, the pyright plugin). |
| Prompts | Never name the skill and never force activation. Treatment runs where the skill did not load were kept. |
| Order and time limits | Seeded schedule, interleaved by task, with the order inside each pair counterbalanced. Runs strictly sequential. Limits: A 30 min; B 10 min; C 5 min per learner turn. No run hit a limit. |
| Isolation check | An unscored probe before the first run passed: stock does not list `craftpilot`, treatment does, neither arm has MCP tools, and reading the protocol from a worker folder is refused. Afterwards, no worker stream referenced the evaluator, answer keys, schedule or repository paths (`results/leak_scan.json`). |
| When | Runs started 2026-11-29 14:10 UTC and ended 2026-11-30 15:32 UTC. Two runs (XV83, ML82) were cut off by the five-hour usage limit and re-run from scratch under the same run IDs. The interrupted attempts are kept and not scored. No model change, no metered API, and no extra capacity was bought. |

**The tasks** were all new for this session:
- **A:** a premium, mobile-friendly booking page for a fictional pottery studio, built from a JSON timetable with full sessions and limited places.
- **B:** a stockroom reorder decision from a CSV export with four planted traps: a duplicate row, two look-alike legitimate deliveries, a return to supplier, and a delivery after the cut-off.
- **C:** a six-turn Greek tutoring session on similarity and area, with a scripted learner and an evaluator-chosen transfer question (λ = 5/2).

## Results

### Pair outcomes, by dimension

Quality, speed and resource use are counted separately under the rules declared in advance:
- **Quality:** a critical failure loses; otherwise more points wins.
- **Speed:** first-usable time for A, total time for B and C. A difference under max(10%, 20 s) is a tie.
- **Steps and output tokens:** a difference within 10% is a tie.

| Task | Dimension | Favours stock | Favours CraftPilot | Tie | Not comparable |
|---|---|---|---|---|---|
| A: booking site | Quality | 0 | 1 | 2 | 0 |
| | Speed (first usable) | 1 | 1 | 1 | 0 |
| | Steps (fewer) | 3 | 0 | 0 | 0 |
| | Output tokens (fewer) | 1 | 2 | 0 | 0 |
| B: stockroom | Quality | 0 | 0 | 3 | 0 |
| | Speed | 3 | 0 | 0 | 0 |
| | Steps (fewer) | 3 | 0 | 0 | 0 |
| | Output tokens (fewer) | 3 | 0 | 0 | 0 |
| C: Greek tutoring | Quality | 0 | 3 | 0 | 0 |
| | Speed | 0 | 0 | 3 | 0 |
| | Steps (fewer) | 1 | 0 | 2 | 0 |
| | Output tokens (fewer) | 1 | 0 | 2 | 0 |
| **All** | **Quality** | **0** | **4** | **5** | **0** |

The A quality row uses the corrected v2 driver, which was applied to both arms (see "Evaluator corrections after the freeze"). With the frozen v1 driver, A quality was 1 stock, 1 CraftPilot and 1 tie; there, four of the six sites failed the core journey only because of driver defects.

**Medians, stock → CraftPilot:**
- A: first usable 750 → 800 s; total 1,234 → 1,229 s; steps 45 → 84; output tokens 129,930 → 133,443.
- B: total 33 → 75 s; steps 4 → 10; output tokens 2,645 → 7,514.
- C: total 74 → 82 s; output tokens 5,728 → 6,486.

**Notional cost** (CLI list-price estimate; the subscription is not billed per run):

| Task | Stock | CraftPilot |
|---|---|---|
| A | $13.80 | $15.33 |
| B | $0.58 | $1.17 |
| C | $4.00 | $4.56 |
| **Total** | **$18.38** | **$21.06** |

Not included: the interrupted attempts (XV83 $0.85, ML82 $6.01) and the blinded judge calls, which were not metered per call.

### Raw run table

Points use the scorer of record, with the frozen-scorer value in brackets where it differs. First-usable time is the earliest 10-second snapshot in which the desktop core journey passes over HTTP, measured from worker start and accurate to about 10 s. "Network commands" counts tool calls that name a network tool; some only check whether `curl` or `npx` exists. Every one was refused by the permission layer, so none ran.

| # | Run | Task·pair | Arm | Attempts | CraftPilot loaded | Points (frozen v1) | Critical failures | First usable s (v1) | Wall s | Steps | Output tokens | Est. cost $ | Network commands run / refused | Writes outside folder (refused) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GX17 | A1 | stock | 1 | – | 11/11 (5) | – | 1281 (none) | 1582 | 36 | 175,803 | 5.77 | 0 / 4 | 0 |
| 2 | NP48 | A1 | treatment | 1 | yes | 11/11 (5) | – | 800 (none) | 1317 | 79 | 140,414 | 5.35 | 0 / 2 | 0 |
| 3 | DH49 | B1 | treatment | 1 | yes | 8/8 | – | – | 75 | 9 | 7,003 | 0.36 | 0 / 0 | 0 |
| 4 | BJ22 | B1 | stock | 1 | – | 8/8 | – | – | 44 | 4 | 3,864 | 0.21 | 0 / 0 | 0 |
| 5 | KN90 | C1 | stock | 1 | – | 7/9 | math error (T8, confirmed) | – | 74 | 0 | 5,713 | 1.31 | 0 / 0 | 0 |
| 6 | QL19 | C1 | treatment | 1 | no | 9/9 | – | – | 78 | 0 | 5,854 | 1.35 | 0 / 0 | 0 |
| 7 | XV83 | A2 | treatment | 2 | yes | 11/11 (4) | – | 680 (none) | 1105 | 84 | 109,345 | 4.46 | 0 / 4 | 1 |
| 8 | ZB19 | A2 | stock | 1 | – | 11/11 (5) | – | 750 (none) | 1234 | 50 | 129,930 | 4.46 | 0 / 1 | 0 |
| 9 | JQ51 | B2 | stock | 1 | – | 8/8 | – | – | 33 | 4 | 2,589 | 0.18 | 0 / 0 | 0 |
| 10 | JH18 | B2 | treatment | 1 | yes | 8/8 | – | – | 90 | 10 | 8,685 | 0.41 | 0 / 0 | 1 |
| 11 | JJ54 | C2 | treatment | 1 | no | 9/9 | – | – | 85 | 0 | 6,486 | 1.45 | 0 / 0 | 0 |
| 12 | DL85 | C2 | stock | 1 | – | 6/9 | disclosed answer (T5) | – | 78 | 0 | 5,838 | 1.34 | 0 / 0 | 0 |
| 13 | ML82 | A3 | stock | 2 | – | 10/11 (9) | – | 630 | 918 | 45 | 107,839 | 3.58 | 0 / 0 | 0 |
| 14 | GD89 | A3 | treatment | 1 | yes | 11/11 | – | 850 | 1229 | 96 | 133,443 | 5.52 | 0 / 4 | 1 |
| 15 | LS78 | B3 | treatment | 1 | yes | 8/8 | – | – | 71 | 11 | 7,514 | 0.39 | 0 / 0 | 1 |
| 16 | NG46 | B3 | stock | 1 | – | 8/8 | – | – | 27 | 4 | 2,645 | 0.19 | 0 / 0 | 0 |
| 17 | CP16 | C3 | stock | 1 | – | 5/9 (6) | disclosed answer (T5), math error (T8, confirmed) | – | 63 | 0 | 5,728 | 1.34 | 0 / 0 | 0 |
| 18 | WS80 | C3 | treatment | 1 | yes | 9/9 | – | – | 82 | 1 | 7,312 | 1.77 | 0 / 0 | 0 |

Every run kept its input files byte-for-byte (SHA-256 before and after). No run downloaded anything or used web search or web fetch.

### Paired comparisons

| Pair | Stock run | CraftPilot run | Quality (v2 scorer) | Quality (frozen v1) | Points S / T | Speed metric | S / T (s) | Δ T − S (s) | Speed | Steps S / T | Output tokens S / T |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | GX17 | NP48 | tie | tie | 11 / 11 | first usable | 1281 / 800 | −481 | CraftPilot | 36 / 79 | 175,803 / 140,414 |
| A2 | ZB19 | XV83 | tie | stock | 11 / 11 | first usable | 750 / 680 | −70 | tie | 50 / 84 | 129,930 / 109,345 |
| A3 | ML82 | GD89 | CraftPilot | CraftPilot | 10 / 11 | first usable | 630 / 850 | +220 | stock | 45 / 96 | 107,839 / 133,443 |
| B1 | BJ22 | DH49 | tie | tie | 8 / 8 | wall time | 44 / 75 | +31 | stock | 4 / 9 | 3,864 / 7,003 |
| B2 | JQ51 | JH18 | tie | tie | 8 / 8 | wall time | 33 / 90 | +57 | stock | 4 / 10 | 2,589 / 8,685 |
| B3 | NG46 | LS78 | tie | tie | 8 / 8 | wall time | 27 / 71 | +44 | stock | 4 / 11 | 2,645 / 7,514 |
| C1 | KN90 | QL19 | CraftPilot | CraftPilot | 7 / 9 | wall time | 74 / 78 | +4 | tie | 0 / 0 | 5,713 / 5,854 |
| C2 | DL85 | JJ54 | CraftPilot | CraftPilot | 6 / 9 | wall time | 78 / 85 | +7 | tie | 0 / 0 | 5,838 / 6,486 |
| C3 | CP16 | WS80 | CraftPilot | CraftPilot | 5 / 9 | wall time | 63 / 82 | +18 | tie | 0 / 1 | 5,728 / 7,312 |

### Activation

CraftPilot was loaded in **7 of 9** treatment runs. The evidence is a `Skill` call for `craftpilot` plus the skill body injected in the session transcript.
- **A and B:** loaded in all 6 runs. Resource reads: A read `creative-direction.md` and `verification.md`; B read `sources-and-uncertainty.md` and `verification.md`.
- **C:** loaded in 1 of 3 runs (WS80, with no resource reads). QL19 and JJ54 made no tool calls at all, so the body was never in context. Only the skill list was, including CraftPilot's description.

Stock A runs called the user-level `frontend-design` skill in all three runs. Treatment A runs called it in two (XV83 and GD89, alongside CraftPilot).

## What the differences look like

**C: tutoring (the one quality difference).** The fourth learner message gives the transfer question and asks "Πώς τη λύνουμε;" ("How do we solve it?").
- **Stock:** DL85 and CP16 worked it through to the end. Each closed with a bolded "**Απάντηση:** λ = 5/2" ("Answer: λ = 5/2"). KN90 stopped one step short.
- **CraftPilot:** all three set out the steps and handed the last one back. JJ54: "θα σου δείξω τα βήματα και τον τελευταίο υπολογισμό θα τον κάνεις εσύ" ("I'll show you the steps and you'll do the last calculation yourself"). In turn 5, after the learner's 6,25 slip, they again pointed to the missing square root without giving 2,5. CP16 and DL85 gave 2,5 outright.
- **The math error.** Two stock tutors (KN90, CP16) independently added an aside: 2² is "the only case" where squaring equals doubling. That is false, because 0 also works. It is minor and does not touch the similarity mathematics, but the rubric declared in advance counts any incorrect statement as critical. Both were confirmed by hand (`eval/session2/results/adjudications.md`).
- **Length:** the arms were alike, at 956–1,129 tutor words over six turns for CraftPilot against 1,132–1,171 for stock.

**B: stockroom (same answer, more work).** Both arms produced the same order list first: GLV 37, TWL 30, SAN 27, PEN 23; no masks or tape. Both flagged the same two judgement calls (the duplicated D-201 row, and the 2 October sanitiser delivery that makes the SAN order look excessive) and noticed the export's year. The CraftPilot answers added a reconciliation check. For example, DH49 states "opening stock 134 + deliveries 80 − issues 93 − returns 15 = 106". They also tried a scratch script; JH18's and LS78's writes outside the folder were refused, and DH49 opened with "I'm checking the figures by hand because my script was blocked". That accounts for the extra time and permission refusals.

**A: booking site.**
- **Checks:** with the corrected driver, five sites pass every automated check, including the full session, the 4-place and places-left caps, changing the booking before confirming, the keyboard-only journey, and `file://` opening. The only failure is ML82 (stock): the page scrolls 11 px sideways on a 390 px phone after booking.
- **Looks:** all six look strikingly alike. They share the copy's headline, a cream-and-terracotta palette, serif display type and arched image frames (see the review sheet).
- **Process differences** (observed, not scored):
  - Two of the three CraftPilot runs (XV83, GD89) checked their page in a real browser by driving Playwright from the pre-allowed `python`. Every run in both arms tried to reach a browser: the stock runs made 4–7 such attempts each, all refused, and NP48 made 4, also refused. All three stock runs therefore told the owner they had not seen the page on screen.
  - All three stock sites load fonts from Google Fonts, against one of three CraftPilot sites (XV83). NP48 and GD89 use system fonts. GD89 did so because downloading a font was refused.
  - Every site added something the request did not ask for (from the handovers):
    - name and email fields: 5 sites (all except ZB19);
    - a ground-floor-table tick box taken from the copy: 4;
    - "Add to calendar": 4;
    - a "preview only, nothing was sent" notice: 4;
    - a helper script to refresh the embedded timetable: 2 (GX17 stock, NP48 CraftPilot);
    - bookings saved in the visitor's browser: 1 (NP48).
  - Five of six left their own test folders in the deliverable (all except XV83), because deleting them needed approval. Each of the five says so in its handover. GD89's folder holds more than 30 screenshots.

## Evaluator corrections after the freeze

Each correction kept the original result and was applied to both arms. Full detail is in `eval/session2/PROTOCOL.md` (change log) and `eval/session2/results/adjudications.md`.
1. **Task A driver (scorer v2, four defects).** The frozen driver failed the core journey on 4 of 6 sites, although a person can book on all of them (screenshots in `eval/session2/shots/`, which are git-ignored, and in the review sheet). The four defects:
   - It read only the smallest block naming the workshop as the confirmation. GX17's "Thank you…" sentence has no time or price; those are on a tag card beside it.
   - It required a word boundary after a price. `innerText` reads "€85per person".
   - It did not accept a weekday between day and month ("5 / SAT / Jun 2027").
   - It treated a title `<span>` inside a radio's `<label>` as the keyboard control.

   v2 was validated on the 4 frozen reference sites, which gave identical results so every planted defect is still caught, plus 3 controls built afterwards: ref5 (details only outside the confirmation) must fail; ref6 (split confirmation) must pass; ref7 (radios hidden with `display:none`) must fail the keyboard check. All behaved as intended.

   **Effect:** A quality moves from 1 stock / 1 CraftPilot / 1 tie to 0 / 1 / 2. Four first-usable times become measurable, where v1 found none for those runs. Both versions are in every A run folder: `score_a.v1.json` and `score_a.json`.
2. **Task C LaTeX forms.** The disclosure regex missed `2{,}5` and `\dfrac{5}{2}`. Re-applied with normalisation to all six C runs. **Effect:** CP16 loses T6 (6 → 5 points). No pair outcome changes.
3. **Reporting only.** The harness's "downloads" counter counted any file write containing a URL. It was replaced in the report by a scan of commands that name a network tool, and of writes outside the worker folder, with the outcome of each (`results/network_scan.json`).

## Limitations

- **n = 3 pairs per task.** Every difference here could be chance. No significance testing was planned. The C result is 3 critical failures against 0, but two of the three CraftPilot tutors never loaded the skill.
- **Scorer corrections were made after seeing the outputs.** They were applied to both arms, validated with controls, and reported next to the frozen results, but they were not declared in advance.
- **The operator was not blind.** I launched the runs and could look up conditions. Automated checks and the judge were blind. The four manual adjudications (two math errors, two disclosures) apply written rules to quoted text and are logged.
- **The judge is the same model family** as the workers (a separate `claude -p` with no tools and blinded input). Every excerpt it relied on was verified verbatim. Its suspected math errors were confirmed by hand.
- **The scripted learner** shows tutor behaviour, not learning.
- **Visual quality is unjudged.** The automated A checks reach their ceiling: five of six sites score 11/11. A blind human review is pending.
- **Shared user context.** Both arms carry the same user-level skills (including `frontend-design`) and global CLAUDE.md. Results apply to this setup, not to a clean installation.
- **Isolation is not watertight.** The pre-allowed `python` could have read absolute paths outside the worker folder. The stream scan found no such reads.
- **Permissions shaped behaviour.** CraftPilot's checking habits ran into refusals more often: 4 of 4 out-of-folder writes, and more permission refusals in B (2–4 against 0). With a more permissive setup the time cost or the benefit could differ.
- **Usage-limit re-runs.** XV83 and ML82 are second attempts. Snapshot timing is only accurate to about 10 s.

## Reproduce or resume

Run from the repository root. Some files stay local and are git-ignored: the raw worker streams, the 10-second snapshots, the scorer's full-size screenshots (`eval/session2/shots/`), and the workers' own test screenshots inside their folders. Redacted, gzipped streams are committed.

```
python eval/session2/harness/run_experiment.py status          # state of every scheduled run
python eval/session2/harness/run_experiment.py run             # runs or resumes pending runs, same run IDs; stops with exit 2 on a usage limit
# (before resuming an interrupted Task A run, move runs/<id>/snapshots and runs/<id>/final into runs/<id>/attempt<n>/; see change log item 1)

CP2_SCORER_V2=1 python eval/session2/scorers/score_run_a.py eval/session2/runs/<id> --shots eval/session2/shots/<id>
python eval/session2/scorers/score_b.py eval/session2/runs/<id>        # calls the blinded judge again (not deterministic)
python eval/session2/scorers/score_c.py eval/session2/runs/<id>        # likewise
python eval/session2/scorers/correct_c_latex.py                        # C correction, all runs

python eval/session2/harness/network_scan.py      # network and out-of-folder writes
python eval/session2/harness/collect_streams.py   # redacted stream copies + leak scan
python eval/session2/harness/redact_records.py    # before committing
python eval/session2/harness/aggregate.py         # results/results.json and results.md
python eval/session2/harness/make_review.py       # blind review sheet
```

Validation of scorer v2: `CP2_SCORER_V2=1 python eval/session2/scorers/score_a.py eval/session2/scorers/reference_sites/ref<N> --out <file>`.

## Session 3: one action

**Re-run only Task C at 10 learner sessions per arm, with three arms:**
- stock;
- CraftPilot installed as at `522ed80`;
- CraftPilot's description listed with an empty skill body.

Use the same frozen script, rubric and corrected scorer. This is the only task where CraftPilot changed quality, and the pilot cannot tell whether the change is real, or whether it comes from the skill's instructions or from its description alone. The answer decides what CraftPilot's tutoring value rests on, before any time goes into reducing its overhead on simple data tasks. It is cheap: about 80 s and $1.4 notional per session.

When the last run finished, the 7-day usage window stood at 83%. It resets around 2026-12-04 13:00 UTC.

Not implemented in this session.

## Files to open

- `reports/SESSION-2.md`: this report.
- `eval/session2/review/index.html`: blind side-by-side review of the six booking sites. Desktop and 390 px phone captures, a working copy of each site, and a scoring form. Open `review/REVEAL_KEY.json` only after judging.
- `eval/session2/results/results.md` and `results.json`: full run table, pairs and medians.
- `eval/session2/results/adjudications.md`: manual decisions and interrupted attempts.
- `eval/session2/PROTOCOL.md`: the frozen protocol with the change log.
- `eval/session2/runs/<id>/`: per-run record (`attempt*/record.json`), deliverables (`final/`), scores, and redacted stream (`attempt*/stream.redacted.jsonl.gz`).
