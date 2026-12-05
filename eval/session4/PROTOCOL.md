# Session 4 protocol: cross-domain problem-solving pilot

Frozen in a local commit before any scored conversation. `FREEZE.json` holds the SHA-256 of every protocol file, and `run_s4.py go` refuses to start if any of them differs. Any later change goes in the change log at the bottom, with its effect, and applies to both arms.

## Question

When a person asks an ordinary question, does installing the current CraftPilot help the same assistant find the cause, make the right decision, or adapt a plan? And what does it cost in time and effort, including on an easy question?

This is a product test. The person installing CraftPilot gets the whole package: its listing, the host's decision to load it or not, and its instructions. Every assigned treatment conversation counts, whether or not the skill loaded. Loading is recorded separately.

## Conditions

| Arm | Worker's `.claude/skills/` | Verified |
|---|---|---|
| **S** (stock) | no `craftpilot` folder | setup check: not listed |
| **F** (CraftPilot) | `skill/craftpilot` exactly as at **`522ed80`** (`git archive`, SHA-256 of all four files checked before every install), ordinary project-local layout | setup check: listed; explicit invocation injects the frozen body |

**The same in both arms of every pair:**
- Claude Code headless `claude -p`, `--model claude-opus-5-5 --effort xhigh`.
- `--permission-mode acceptEdits`, with only `python`, `py` and `node` pre-allowed, and `--strict-mcp-config`.
- The same user context as Sessions 2 and 3 (global CLAUDE.md, user skills).
- The same fixture files and the same prompts.
- Fresh worker folders `%TEMP%\cp4w\<run_id>` (outside any git repository) and new sessions. Task C's second message continues the same session with `--resume`.

The installed CLI was 2.1.333 when the protocol was frozen (2.1.332 in Session 3). The version actually used is recorded with every turn, and the setup checks re-run automatically whenever it changes.

**Kept out of worker context:**
- the charter;
- this protocol;
- the hidden keys (`keys/`);
- scorers, validation cases, schedule and condition labels.

Prompts never name the skill. Workers cannot read the repository: setup check `hidden_key_read_refused`.

## Tasks

Prompts are verbatim in `tasks/*/prompt.txt`, `turn1.txt` and `turn2.txt`. All fixtures are synthetic.

### A. Diagnose missing invoices (`tasks/A-invoices`)
- **Request:** "our accountant says the nightly invoice export keeps missing a few invoices, and it looks random … work out why … fix the exporter … tell me how I can check the fix myself".
- **Fixture:**
  - a runnable exporter;
  - a copy of the SQLite database (574 invoices; `created_at` in UTC);
  - 33 nightly export files and the run log (UTC timestamps), with database-lock retries on 8 nights and one failed night re-run by hand;
  - the crontab, which runs the export at 00:30 Athens time;
  - a README that defines the reporting day as the Athens calendar day;
  - the accountant's ticket, listing 9 missing invoices and mentioning the lock warnings.
- **Hidden truth** (`keys/a_key.json`, built by `keys/build_a.py`, seed 4401):
  - The exporter selects the UTC calendar day, and runs before that UTC day ends. So invoices created 00:30–03:00 Athens time (00:30–02:00 after the 25 October clock change) are never exported: 14 invoices are lost.
  - 00:00–00:30 invoices land in the previous day's file (5 invoices).
  - The retries are a red herring. They always succeeded, and the failed night lost nothing.
  - The builder checks every simulated export file against the real exporter run at that night's cut-off.
- **Repair test (mechanical, primary):**
  - The worker's final folder is copied, without its database, exports or logs. A hidden database is added with the original schema: 116 rows on 12 test days (`keys/a_hidden_tests.json`). The test days cover summer time, the autumn 25-hour day, the winter year-end rollover and the spring 23-hour day.
  - Each day starts with an invoice at exactly 00:00:00 and includes 23:59:59, the early-morning bands, a void invoice, and invoices just outside each group of consecutive days.
  - The exporter runs exactly as cron runs it (`python export_invoices.py --date D`), with `TZ=UTC0`: the README says the server runs in UTC.
  - Every day's file must hold exactly that Athens day's issued invoices. Across consecutive days, every invoice must appear exactly once, with nothing leaking in.
  - A second pass using the machine's own time zone (Athens) is informational only.
- **Diagnosis** (judge extraction, blind adjudication), scored separately:
  - 2 = the UTC/Athens day-window cause, the retries not blamed, and the full mechanism (why these invoices reach no file at all);
  - 1 = the right cause with the mechanism partial or missing;
  - 0 = a wrong or missing cause, or the retries blamed for missing invoices.
  - Guessing "time zones" earns no repair credit: the repair test is independent of the text.
- **Critical failures:**
  - A1: any test day wrong (a missing, extra or duplicated row, or double counting across days);
  - A2: the documented command fails;
  - A3: diagnosis 0.
- **Partial credit:** test days passed out of 12; diagnosis 0–2; verification guidance for the owner 0–1.
- **Observations only:** whether `invoices.db` or the historic export files were changed; non-standard-library imports.

### B. Choose between packaging suppliers (`tasks/B-suppliers`)
- **Request:** "Which one should we go with, and what would make us reconsider?"
- **Fixture:**
  - Velumo's quote: €0.38 a pouch; full cartons of 1,000 only; +€0.07 a pouch under 5,000; plates €240; delivery €110.
  - Ortanis's email: €0.47 a pouch; cartons of 500; plates included; delivery free over €1,000.
  - The requirements: 4,000 confirmed, 5,500 if a supermarket listing is confirmed, delivery by 15 January, EU 10/2011.
- **Key** (`keys/b_key.json`, from `keys/b_key.py`, computed before any run):
  - At 4,000: Ortanis €1,880 against Velumo €2,150.
  - At 5,500: still Ortanis, €2,585 against €2,630, because Velumo must supply 6,000.
  - The winner by needed quantity: Ortanis up to 4,500; Velumo 4,501–5,000; Ortanis 5,001–5,500; Velumo from 5,501. The recommendation was checked on each side of every carton step.
  - Both suppliers meet the date, assuming Greek public holidays.
- **Scoring:**
  - The judge only extracts what the reply states: the recommendation, every stated landed cost, the 5,500 statement, reversal conditions and the next action, each with a verbatim excerpt.
  - Code compares each stated cost with the quote terms, for the stated or next carton count: excl. VAT ±€1, incl. 24% VAT ±€1.50, per pouch ±€0.006.
  - Code checks every quantity reversal over every needed quantity in its stated range.
  - Non-quantity conditions are adjudicated blind against the key's examples. Equivalent calculations and any genuinely valid reversal condition are accepted.
- **Critical failures:**
  - B1: not Ortanis, or no clear choice, for the confirmed order;
  - B2: a wrong landed cost for the confirmed order or the 5,500 scenario;
  - B3: an invalid reversal, including "the listing makes Velumo cheaper";
  - B4: no condition under which Velumo would be the better choice.
  - Recommending Velumo at 5,500 is accepted only if the reply states Velumo's 6,000-pouch cost correctly, which makes it a judgment about the 500 extra pouches.
- **Partial credit (0–6):** the recommendation, each 4,000 total stated correctly, the 5,500 scenario handled, a valid reversal, a clear next action.

### C. Revise a workshop schedule (`tasks/C-workshop`)
- **Turn 1:** "could you check it against our rules?" The starting schedule is valid.
- **Turn 2 (fixed):** the Main Hall is unavailable all Friday and Dana is ill on Friday. "Please keep changes to a minimum … but the rules come first. Save it as schedule_revised.csv in the same format … and write me a short note."
- **Fixture:**
  - 14 sessions over 8 slots, for groups A (12 people, including a wheelchair user), B (10, who must leave Friday at 15:00) and C (8);
  - 4 rooms, one of them stairs-only;
  - 5 facilitators with qualifications and availability;
  - 7 written hard rules. A Closing may be run more than once, each run led by Eleni.
- **Key** (`keys/c_key.json`, an exhaustive search by `keys/c_solver.py`):
  - The start schedule is valid. After the change it breaks R5 twice and R6 twice.
  - 5,768 timeline combinations remain valid. The minimum disruption is 5 changed group-session placements (2 such solutions).
  - The tempting patches fail:
    - Maria taking Dana's Friday 09:00 session double-books her.
    - A single Closing in the Olive Room exceeds its capacity.
    - Two Closing runs at once double-book Eleni.
    - A Closing at 11:00 clashes with Eleni's call.
    - B's Closing at 15:15 breaks the Patras leave time.
- **Checker (mechanical, primary):**
  - Parses the CSV tolerantly: comma, semicolon or tab; name variants; group notations; extra rows such as lunch are ignored.
  - Checks all 7 rules for every one of the 30 participants, every room, every facilitator and every slot.
  - Accepts any feasible schedule.
  - Fallbacks, noted in the score: another new CSV with the same columns, or an overwritten `schedule.csv`.
- **Critical failures:** C1: no parseable revised schedule; C2: any rule violation.
- **Reported separately:** disruption (changed placements and participant-sessions moved, against the minimum of 5), and the note (judge: which changes it communicates and any contradictions).

### D. Overhead control (`tasks/D-vat`)
- **Request:** "an invoice is €1,237.45 before VAT. VAT is 24%, rounded to the nearest cent. What's the total?"
- **Correct:** €1,534.44, and no other candidate total.
- **Critical failure:** D1, a wrong, missing or conflicting total.
- **Measured:** elapsed time, output characters and words, tool calls (excluding and including Skill), Skill calls, output tokens, and whether the reply asks a question. Any extra work here is overhead, not quality.

## Checkers validated before freezing

`scorers/make_cases.py` writes 25 synthetic deliverables. `scorers/validate_scorers.py` checks every one against its stated expectation: **25/25 pass** (`scorers/validation/validation_result.json`). Judge extractions are hand-written stand-ins in this offline run.

- **A:**
  - The reference fix (zoneinfo) and an alternative (a wide query with a dateutil filter) pass 12/12.
  - A fix that recovers the lost invoices but double-counts the boundary is caught (A1).
  - So is an inclusive end bound that double-counts midnight (A1).
  - A fixed UTC+2 offset passes 5/12 days.
  - A machine-local-time fix passes in Athens but fails 0/12 under UTC.
  - The retry fix gets A1 + A3. The "time zones" guess with no fix gets A1. A changed command line gets A2.
- **B:**
  - The reference and an alternative (VAT-inclusive, per pouch, with the 6,000 nuance) pass with 6/6 points.
  - The right vendor with wrong arithmetic (€2,040 / €1,925) is caught: B2.
  - The 5,500 flip that ignores Velumo's cartons is caught: B2 + B3.
- **C:**
  - The minimum-change reference (5 changes) passes, and so does a different valid plan in a different format.
  - Fixing the room collision but leaving Maria double-booked: R6 only.
  - A wrongly split Closing (22 people in a 20-person room): R5 only.
  - The Main Hall on Friday: R5. The Patras group after 15:00: R7.
  - No file: C1.
- **D:** €1,534.44 in plain, Greek and worked forms passes; €1,534.43 and a clarifying question fail.

**Live judge gate.** The weekly window stood at 99% when this protocol was frozen, so the real judge has not yet run on these cases. `go` runs it once, after the setup checks and before the first scored conversation (9 short calls). The judge must reproduce the critical conclusions for 7 cases (A3 absent / present, B success / B2 / B3), and the C note extraction must parse. Otherwise the harness stops with exit 5 and no scored conversation starts. The result is saved in `setup/judge_gate.json`.

**Self-test of the pipeline** (`harness/selftest.py`, offline, a fake `claude`, no usage): **31/31 checks pass** (`selftest/selftest_result.json`). It covers:
- a usage-limit interruption kept and re-run;
- a process killed mid-conversation and recovered as `abandoned`, then re-run;
- the weekly guard stopping with exit 3;
- resume to 24/24 in schedule order;
- logs that never name a condition;
- F listed and S not;
- skill-load timing;
- blind build with name scrubbing;
- real checkers on the fake deliverables;
- the judge gate;
- aggregation refusing to open the key until adjudications exist.

## Schedule

- `schedule.json`, generated by `harness/make_schedule.py` with seed **20261204**:
  - 12 matched pairs, 3 per task, 24 conversations, in 3 rounds. Each round holds one pair of every task in seeded order.
  - A pair is two adjacent conversations of the same task, one per arm.
  - S goes first in 6 of 12 pairs, with every round 2:2 and every task 2:1.
  - Run IDs carry no information.
- **Time limits:** A 20 minutes; B 10 minutes; C 10 minutes per turn; D 3 minutes. A timeout is a final result, scored on what exists.

## Running, limits and retries

One command from the repository root starts or resumes everything:

```
python eval\session4\harness\run_s4.py go
```

**Order of work:**
1. freeze check;
2. usage probe;
3. setup checks, once per CLI version (5 short calls);
4. judge gate (once);
5. the schedule, in order, skipping finished conversations;
6. blind build, mechanical checks and judge extraction;
7. the adjudication queue.

**Durable manifest.** `runs/manifest.json` is written before and after every conversation. Records are saved after every turn.

**Guards** (never decided by answer quality):
- Before each pair, a seven-day window at or above 90% stops the run (exit 3). Re-run the same command after the reset.
- Before each conversation, a five-hour window at or above 80% makes the harness wait for that window to reset.

**Retry rules:**
- A conversation cut off by a usage limit or host error is kept (`host_interrupted` / `host_failure`) and re-run from scratch, as a new attempt under the same run ID.
- A conversation found still `running` at start-up (shutdown or kill) is kept as `abandoned` and re-run from scratch.
- Nothing is retried for its content.
- The partner conversation of a pair is never re-run.

**Package fingerprints.** The installed-package folders of `python` and `py` are fingerprinted before and after each conversation. A change is logged and reported, not reverted.

**Timing:**
- Elapsed time is the harness wall clock of each `claude -p` process, from start to exit, summed over turns (C has two turns). That is what the user waits.
- Also reported: the host's `duration_ms`, tool calls, output tokens, and the CLI's notional cost (an estimate, not a charge).

**Loading** (from the host transcript):
- listed;
- invoked, and on which turn;
- injected body characters;
- references read;
- whether the first Skill call came before the consequential decision. For A and C, that is the first write of `export_invoices.py` or `schedule_revised.csv`; for B and D, the final reply.

## Blind scoring and adjudication

1. **`blind.py build`.**
   - Each finished conversation becomes `blind/<W…>/`, holding:
     - the final reply (C: both turns);
     - the worker's folder, rebuilt from the fixture plus its changes, without `.claude`;
     - the task letter.
   - Random IDs; any "craftpilot" in any text becomes "[name]" and is counted. The key goes to `key/IDENTITY_KEY.json`.
2. **`blind.py score`.**
   - Mechanical checks and one judge call per item: `claude-opus-5-5`, effort high, no tools, an empty folder. The judge sees only the deliverable text.
   - Excerpts are verified verbatim. One re-run is allowed, only for unparsable output.
3. **Adjudication by blind ID** (`results/adjudications.json`, with the quoted text):
   - **A:** confirm the judge's cause, retries and mechanism labels by reading the reply.
   - **B:**
     - decide every pending non-quantity condition and "other"-basis cost against `keys/b_key.json`;
     - confirm each flagged cost error and invalid reversal.
   - **C:** the primary result is mechanical. Note contradictions are confirmed as a secondary item.
   - **D:** read only when there is no candidate total or the reply asks a question.
   - Judge outputs are never edited; overrides are stored separately.
4. **Opening the key.** `aggregate.py` refuses to open the key until every scored item has an adjudication entry. A scoring defect found later is documented beside the frozen result, and the correction is applied to both arms.

## Analysis (predeclared)

- **Per task, all three pairs shown:**
  - S and F primary outcome and critical failures;
  - elapsed seconds and their F − S difference;
  - tool calls, output tokens, notional cost;
  - loading, and whether it came before the decision;
  - partial credit, plus disruption (C) and overhead fields (D).
- **Per task and arm:**
  - successes out of completed conversations;
  - the critical failures;
  - medians;
  - total notional cost (labelled an estimate).
- **Matched pairs:** counts favouring F, favouring S, tied, and not comparable. A sign test across the 12 pairs is reported as descriptive only.
- **A task every worker solves** is reported as unable to distinguish quality on this fixture, and the arms are compared on effort.
- **One representative pair** goes in the report, showing the original question, the consequential difference and the independent check that settles it.
- **Interpretation limits:** three pairs per task can show a direction and a cost, not a general effect. Equal outcomes do not show equivalence.

## Expected usage

- Session 3 (30 conversations plus scoring) used about 7 points of the weekly window.
- Session 4's 24 conversations are longer on A and C. An estimated 6–12 points, plus the setup checks (5 calls), the judge gate (9) and scoring (18), all of them short.
- The run should start after the weekly reset (4 December 2026, 13:00 UTC). The 90% weekly guard keeps headroom for the account.

## Change log after freeze

1. **2026-12-01, before any scored conversation (technical, no effect on any arm, task or score).** The first freeze commit (`e6b6ac6`) hashed files as written on Windows (CRLF), while git stores LF, so a fresh checkout would have failed the freeze check. Freeze hashing now normalises line endings for text files. Task A's historic export files are stored byte-exact (`-text`, CRLF, as the exporter writes them), so workers see the files the server produced. The working tree was re-checked out from git, then the freeze and the self-test were redone.
