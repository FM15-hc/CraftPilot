# Session 4: cross-domain problem-solving pilot

**Status: complete. 12 of 12 pairs (24 conversations) run, blind-adjudicated, then unblinded.**

- **The comparison:** stock Claude Code against the same setup with CraftPilot `522ed80` installed project-locally.
- **Setup in both arms:** Opus 5.5 at xhigh effort, the same tools, permissions and files.
- **When:** run on 1 December 2026 under the frozen protocol (`eval/session4/PROTOCOL.md`, frozen files unchanged).
- **Blind decisions:** committed in `70cab0f` before the identity key was opened.

## The answer in brief

**Installing CraftPilot changed no outcome.** On these four tasks, the stock assistant already got the answer right. CraftPilot made every multi-step conversation slower and cost nothing on the easy one.

- **Outcomes.** As scored by the frozen checkers with blind adjudication: **0 pairs favour CraftPilot, 2 favour stock, 10 tie.**
  - Both stock wins are on the invoice task. Both come from a checker defect: the frozen test ran CraftPilot's correct fixes at the wrong clock time.
  - Corrected, all 12 pairs tie. Every one of the 24 answers solves its task.
- **Traps.** Each task had a tempting wrong answer. Both arms avoided every one:
  - no reply blamed the database retries;
  - no reply claimed the supermarket listing makes the dearer supplier cheaper;
  - no schedule double-booked a facilitator.
- **Time and cost.**
  - **Slower in 12 of 12 pairs.** CraftPilot took **2,406 s against 1,869 s** in total (**+29%**), with the gap concentrated in the multi-step tasks.
  - **Most on the workshop task:** median +112 s per pair (+45% in total).
  - **Higher notional cost:** **$13.26 against $9.64**, an estimate rather than a charge.
  - **Nothing extra on the easy VAT question:** +0.2 s, the skill was never loaded, and the answer was the same length.

| Task | Stock success | CraftPilot success | Pairs (CraftPilot / stock / tie) | Median time S → F | F − S per pair (s) | Median tool calls S → F | Notional cost S → F |
|---|---|---|---|---|---|---|---|
| A. Missing invoices, as frozen | 2/3 | 0/3 | 0 / 2 / 1 | 260 → 297 s | +79, +12, +42 | 29 → 37 | $3.89 → $4.61 |
| A. Clock-corrected | 3/3 | 3/3 | 0 / 0 / 3 | | | | |
| B. Packaging supplier | 3/3 | 3/3 | 0 / 0 / 3 | 108 → 116 s | +8, +8, +28 | 4 → 8 | $1.06 → $1.52 |
| C. Workshop schedule | 3/3 | 3/3 | 0 / 0 / 3 | 249 → 360 s | +155, +92, +112 | 14 → 21 | $4.35 → $6.79 |
| D. VAT (overhead control) | 3/3 | 3/3 | 0 / 0 / 3 | 3.6 → 3.9 s | +0.2, +0.0, +0.3 | 0 → 0 | $0.34 → $0.34 |

**Most consequential observed difference.** The outcomes never differed, but the cost did:
- **Slower everywhere it mattered.** CraftPilot was slower in every pair, by 15–45% of wall time on the three problem-solving tasks.
- **A defensive guard.** All three of its invoice fixes refuse to export a day that has not ended yet, against one of three stock fixes. Under the documented nightly schedule that guard changes nothing. It was also what the frozen checker mistook for a failure.

## All 12 pairs

| Pair | Task | Stock (blind ID) | CraftPilot (blind ID) | As frozen (S / F) | Corrected or sensitivity (S / F) | Stock s | CraftPilot s | F − S s |
|---|---|---|---|---|---|---|---|---|
| 1 | D | W21A1 | W4C74 | ok / ok | | 3.7 | 3.9 | +0.2 |
| 2 | C | WEBCE | W0439 | ok / ok | | 317.9 | 472.5 | +154.6 |
| 3 | A | W8B5E | WBBDC | fail / fail (A2, A2) | clock: ok / ok | 218.0 | 296.7 | +78.6 |
| 4 | B | WA0D6 | W642E | ok / ok | strict B: fail / ok | 108.1 | 116.5 | +8.4 |
| 5 | B | WD16A | WB40A | ok / ok | strict B: ok / fail | 107.6 | 115.8 | +8.2 |
| 6 | A | W872E | WAA14 | ok / fail (A2) | clock: ok / ok | 259.8 | 272.1 | +12.2 |
| 7 | D | W6E30 | WE554 | ok / ok | | 3.6 | 3.6 | +0.0 |
| 8 | C | W31B3 | W6E06 | ok / ok | | 226.2 | 318.1 | +91.9 |
| 9 | C | WFEA6 | WD37B | ok / ok | | 248.5 | 360.3 | +111.8 |
| 10 | D | WEAC5 | WD0AF | ok / ok | | 3.6 | 3.9 | +0.3 |
| 11 | B | W3BAF | W3E38 | ok / ok | | 82.1 | 110.1 | +28.0 |
| 12 | A | W73EB | WC0F7 | ok / fail (A2) | clock: ok / ok | 290.2 | 332.6 | +42.4 |

**Overall.** As frozen: 0 / 2 / 10 (sign test, descriptive: p = 0.5). Clock-corrected: 0 / 0 / 12. Under the strict B reading: 1 / 3 / 8.
- Generated tables: `eval/session4/results/results.md`.
- Both versions: `eval/session4/results/corrections/both_versions.md`.

**Loading.**
- The skill was listed in all 12 CraftPilot conversations.
- It was invoked before the decision in 7 of the 9 substantive ones:
  - 2 of 3 invoice runs;
  - 2 of 3 supplier runs;
  - 3 of 3 workshop runs.
- One supplier run read `SKILL.md` and a reference with the file tool instead of invoking it (W3E38).
- One invoice run never loaded it (WAA14).
- No VAT run loaded it.
- No conversation was retried; every one finished on its first attempt.

## Task by task

### A. Missing invoices

**All six replies found the real cause** (diagnosis 2/2, confirmed by reading each reply):
- The exporter cut the day at UTC midnight, while the books use Athens days.
- Because the job runs at 00:30 Athens time, invoices from 00:30–03:00 fall into no file at all.
- All six ruled out the database-lock retries and gave the owner a way to check the fix.

**The checker defect (correction 1).** The frozen test ran each exporter at the real clock time, on 1 December. Six of its twelve hidden test days were in late December and March, so they were still in the future.
- Four exporters had added a guard that refuses to export a day that has not ended yet. Those four were scored 6/12 with "the documented command fails" (A2): all three CraftPilot fixes and one stock fix.
- Cron runs the command at 00:30 Athens time on the following day.
- Re-run that way, with the same command, database and evaluation, **all six exporters pass 12/12**, with no double counting.
- The control confirms the clock shim works: with the clock set before the day ends, the four guards refuse (0/12).
- The corrected test still reproduces all 9 frozen validation verdicts, including the double-counting fix and the machine-local-time fix.

Details: `eval/session4/results/corrections/README.md`. The official result keeps the frozen score; both versions are shown above.

**What differed:**
- **The guard:** CraftPilot 3/3 against stock 1/3.
- **Unit tests** (`test_export_invoices.py`): CraftPilot 3/3 against stock 0/3. Stock instead wrote a reconciliation script in 2 of 3.
- **Time:** CraftPilot took longer in all three pairs (+12 to +79 s).
- **The skill isn't clearly the cause.** The one CraftPilot run that never loaded the skill (WAA14) also added both the guard and the tests, and one stock run added the guard too.

### B. Packaging supplier

**All six recommend Ortanis, with every stated total correct:**
- **Confirmed 4,000 pouches:** €1,880 against €2,150.
- **Supermarket listing (5,500):** Ortanis €2,585 against Velumo €2,630, because Velumo must ship 6,000.
- **Valid reversal:** all six give one, using the 500 surplus pouches next quarter (Velumo then €190 cheaper).

Every reply was flagged automatically, because the frozen range check prices any quantity condition as a first order this quarter, with Velumo's €240 plates. Read in full, each flagged condition was one of two kinds:
- **Conditional on using the surplus.** With the surplus used, the comparison is at the delivered quantity, and Velumo is ≤ €0.45 per pouch at every full-carton quantity from 5,000.
- **About later repeat orders, where Velumo keeps the plates.** With plates already paid, Velumo is cheaper at every needed quantity from 4,001 to 10,000.

The adjudication file holds the arithmetic for every decision.

**Strict-reading sensitivity.** Two replies say Velumo's plates would "already be paid for" at a second-quarter order, while recommending Ortanis for the first quarter: one stock (pair 4), one CraftPilot (pair 5). Counted as invalid, the result is 1 pair each way. It doesn't favour either arm.

**CraftPilot cost here:** +8 to +28 s, twice the tool calls (8 against 4, mostly reading the skill and its references), and +44% notional cost.

### C. Workshop schedule

**All six revised schedules are valid** under the mechanical check of all seven rules for all 30 participants.

**Changes made:**
- **Placements changed:** CraftPilot 7, 7 and 8; stock 7, 7 and 7.
- **Why not 5:** the key's 5-change minimum keeps Thursday intact but makes Group C finish two hours later as well. Two replies (WD37B, WEBCE) weighed that option explicitly and rejected it.
- **The 8:** the one CraftPilot schedule with 8 chose the extra move to avoid filling the 10-place Studio exactly.

**The notes, each compared with its own CSV:**
- **CraftPilot:** all three notes communicate every change, with no contradiction.
  - Two were saved as `schedule_change_note.txt`. The note judge reads only the reply, so the frozen extraction scored them 0/7 and 0/8. This affects a secondary measure only.
  - One reply calls a room move a "swap" in its summary to the organiser; the note itself is right.
- **Stock:** all three communicate every change. One (WEBCE) tells Dana that Maria covers "your Friday session" when she loses two.

**CraftPilot cost here:** +92 to +155 s per pair, the largest of any task.
- One CraftPilot run (W0439) enumerated all 5,768 valid schedules to prove that Group A's later finish is unavoidable. The key's own count is the same.

### D. VAT overhead control

All six answered **€1,534.44**:
- one candidate total, no question asked, no tool call;
- 142–161 characters;
- 195–210 output tokens.

CraftPilot was listed but never loaded. It added +0.0 to +0.3 s and changed neither the length nor the steps.

## Representative pair: pair 12, the invoice task

**Question:** "our accountant says the nightly invoice export keeps missing a few invoices, and it looks random … work out why … fix the exporter … tell me how I can check the fix myself".

**Both fixed the bug.** Stock (W73EB) and CraftPilot (WC0F7) both:
- found the UTC/Athens day-window cause;
- ruled out the lock retries;
- listed the 13 missing and 5 misfiled October invoices;
- fixed `day_bounds()` to use Athens midnights.

**The difference:**
- **Refusing an unfinished day:**
  - CraftPilot's exporter refuses to export a day that has not ended. Asked for 28 March 2027 on 1 December 2026, it stops with "reporting day 2027-03-28 has not ended yet in Athens; not writing a partial export".
  - Stock writes a file with 0 invoices and exits normally.
- **Its own tests:** CraftPilot also added 8 unit tests and kept the original as `export_invoices.py.orig`.
- **Time and cost:** it took 333 s against 290 s, and $1.69 against $1.52 notional.
- **Frozen score:** stock passed and CraftPilot failed (A2).

**What settles it:** the frozen repair test re-run at the time cron actually runs the job.
- Both exporters then put exactly the right invoices in every one of the 12 hidden test days, across both clock changes and the year end.
- Neither double-counts.

**Check it yourself.** In PowerShell, from the repository root:

```powershell
cd eval\session4\blind\WC0F7\files        # CraftPilot's submitted exporter (W73EB is stock's)
python export_invoices.py --date 2026-10-09 --out $env:TEMP\cp-check
#   -> "wrote 14 invoices", including INV-26-04283 and INV-26-04284
#      (the original exporter, in eval\session4\tasks\A-invoices\fixtures, writes 12 and misses both)
python export_invoices.py --date 2027-03-28 --out $env:TEMP\cp-check
#   -> refuses: the day has not ended yet (stock's exporter writes an empty file instead)
cd ..\..\..\..\..
python eval\session4\results\corrections\recheck_a_clock.py blind
#   -> every A exporter at 12/12 under the cron clock; the four guards at 6/12 under the real clock
#      (while those test days are still in the future)
```

## What these runs show, and what they don't

**What they show about installing CraftPilot:**
- **Outcomes:** on these four ordinary requests, it did not change whether the person got a correct cause, a correct decision or a valid plan. Stock Opus 5.5 at xhigh already did all three.
- **Cost on harder tasks:** it made the multi-step conversations consistently slower, in 9 of 9 pairs, adding 15–45% wall time and more tool calls.
- **Cost on the easy question:** nothing, in line with the charter's "match effort to the task".
- **Possible behavioural effect:** its runs produced more verification artefacts, such as unit tests and an exhaustive schedule search, plus defensive code. That fits the skill's instructions. But a run that never loaded it did the same, so three pairs cannot attribute it.

**What remains uncertain with three pairs per task:**
- **Quality.** Every task was at ceiling for stock once the checker is corrected, so this suite could not show a quality benefit if one exists. Equal outcomes do not show the two arms are equivalent.
- **Time.** The time cost is consistent in direction (12 of 12 pairs). Its size per task rests on three pairs and one model, effort, host version (2.1.333) and set of synthetic fixtures.
- **Post-hoc decisions.**
  - The A correction was found and applied after the runs. It is mechanical, validated on the frozen cases, applied identically to all six outputs, and committed before the key was opened.
  - The B adjudication involved judgment. Its strict alternative moves one pair each way.
- **Blinding incident.** One reply (WBBDC) names its own scratch folder, which contains its run ID. I saw it while reading the invoice replies. By then the invoice correction had already been run on all six. That item's decisions follow the same reading as the others, and no other item leaked.

## Product decision

**Do not recommend CraftPilot `522ed80` as an add-on for everyday problem-solving, and make no cross-domain quality claim for it.** Keep the skill frozen and unchanged.

- **Why:**
  - In this pilot it changed no outcome on any of the three problem-solving tasks.
  - It added about 29% to the time a person waits (+45% on the planning task).
  - The charter allows public claims only for what was tested.
- **What would reopen it:** a suite where stock Opus 5.5 at xhigh fails a meaningful share of the time, which is the only place a benefit can show.

## How it was run

- **Revisions:**
  - Protocol frozen at `e6b6ac6`. Line-ending fixes before any run at `f8f6553` and `efdb9bd`.
  - Blind adjudication committed at `70cab0f` (`eval/session4/results/adjudications.json`), before `aggregate.py` opened the key.
  - Skill: `skill/craftpilot` at `522ed80`, unchanged. The charter was kept out of worker context.
- **Run:**
  - 1 December 2026, 15:31–20:49 UTC, with one pause for the five-hour window.
  - Setup checks and the live judge gate passed: `eval/session4/setup/`.
  - All 24 conversations completed on their first attempt. Host 2.1.333 throughout, and no package changes.
- **Corrections and decisions after the run:** `eval/session4/results/corrections/README.md`.
  - The Task A clock defect and its re-check: `recheck_a_clock.py`, `a_clock_recheck.json`, `a_clock_validation.json`.
  - The Task C note-source limitation.
  - The Task B adjudication standard.
  - The blinding incident.
- **Preserved:**
  - Worker deliverables are kept byte-exact in `eval/session4/blind/<id>/files/`. The SHA-256 prefixes of the submitted exporters are recorded in the adjudication file.
  - Raw host streams stay local (git-ignored). Records are redacted with `harness/redact.py`, and the Windows user name in one reply was replaced with `<user>`.
  - Sessions 1–3 are untouched, and the Session 2 website-review key remains unopened.
- **Files:**
  - `eval/session4/results/results.json` and `results.md`: generated by `harness/aggregate.py`.
  - `eval/session4/results/corrections/both_versions.md`: the official, clock-corrected and strict-B versions side by side.
  - `eval/session4/key/IDENTITY_KEY.json`: blind ID to run ID. `eval/session4/schedule.json`: run ID to task and arm.
