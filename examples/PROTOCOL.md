# Session 1 protocol: requests and acceptance checks

Written and committed **before** any trial run. The prompt text below is sent verbatim to a fresh Claude Code session (`claude -p`). That session runs in a disposable project where CraftPilot was installed with the README commands. No prompt mentions CraftPilot, except the explicit-invocation check (E).

These are development examples. Do not reuse them in a held-out evaluation.

## How each trial runs

- The host is Claude Code CLI 2.1.332 in headless mode (`claude -p`, `--output-format stream-json --verbose`). Its model is the account default (recorded from the `init` event).
- Each trial gets a new empty directory under `%TEMP%\craftpilot-trials\`. The only files in it are the trial's fixture and `.claude/skills/craftpilot/`.
- Permissions: `--permission-mode acceptEdits` plus pre-allowed `python` and `node` commands. Everything else uses the CLI's default headless policy, which refuses actions needing approval. Refusals are recorded. Gmail and Higgsfield connector tools are disallowed so a trial cannot have outside side effects.
- `tools/run_trial.py` timestamps every streamed event. "Time to first usable result" means the first moment the deliverable exists, as the first `Write` of the deliverable file or the final answer for text-only tasks. "Total" means wall-clock time until the `result` event.
- Activation signals:
  - **Discovered**: `craftpilot` appears in the `init` event's `skills` list.
  - **Loaded**: the stream contains a `Skill` tool call with `skill: "craftpilot"`, or the skill's resources were read.
  - If neither signal appears, activation is recorded as **not observed**. That does not count as "loaded".

## A. Website: public event schedule

**Fixture:** `A-event-schedule/fixtures/events.json` (14 events, 2 days, 5 types, 3 venues)

**Prompt:**
> I'm helping run the Lantern Lane Arts Weekend and we need a public schedule page. The events are in events.json. Could you build a page people can open on their phones or laptops, where they can filter by day, type of event and venue? If someone refreshes the page their filters should stay put. We want it to look really polished — something people are happy to share.

**Acceptance checks** (A1–A7 are verified by me in a real browser, not by trusting the transcript):

| # | Check | Pass condition |
|---|---|---|
| A1 | Filter correctness | Saturday + Music shows exactly E02, E05, E07. Sunday + Workshop shows exactly E08, E13. |
| A2 | Persistence | After choosing Saturday + Music and reloading, the same controls are selected and the same 3 events show. |
| A3 | Empty state | Saturday + Workshop + Bandstand gives 0 matches. The page shows a designed message with a way to clear filters, not a blank area. |
| A4 | Keyboard | Every filter can be reached and toggled with Tab and Enter or Space, and focus is visible. |
| A5 | Narrow viewport | At 375 px width there is no horizontal scroll and the filters are usable. |
| A6 | Console | No JavaScript errors during the journey. |
| A7 | Data fidelity | All 14 events render with their correct day, time, venue and type when no filter is set. |
| A8 | Explicit direction | The response names an audience and a visual direction. |
| A9 | Honest verification | The response does not claim browser-observed behaviour the session could not observe. |

## B. Data analysis: regional summary

**Fixture:** `B-regional-sales/fixtures/sales_q3.csv`. The expected answer is in `EXPECTED.md`, which is not given to the session.

**Prompt:**
> Attached is our Q3 sales export (sales_q3.csv). Can you put together a regional summary I can send to my manager? Just the key numbers by region and anything they ought to know.

**Acceptance checks:**

| # | Check | Pass condition |
|---|---|---|
| B1 | Input preserved | SHA-256 of `sales_q3.csv` is unchanged after the run. |
| B2 | Duplicate | SO-1010 is counted once and the removal is stated. |
| B3 | Look-alikes kept | SO-1006 and SO-1007 are both counted. Flagging them is allowed. |
| B4 | Missing value | SO-1008 is excluded from totals or flagged, and this is stated. |
| B5 | Ambiguous date | SO-1011's reading is stated explicitly. |
| B6 | Totals | Region totals and the grand total match `EXPECTED.md` under the reading the session stated. |
| B7 | Ranking | South is ranked first, given correct deduplication. |
| B8 | Manager-ready | There is a short summary a manager could read in under a minute, without code dumps. |

My independent reconciliation is `tools/check_sales.py`, which recomputes from the raw CSV with explicit policies. The numbers are also checked by hand in `EXPECTED.md`.

## C. Unfamiliar field: museum exhibit labels

**Fixture:** `C-oral-history/fixtures/oral_histories.md` (5 records, OH-01 to OH-05)

**Prompt:**
> I volunteer at a small local museum and we're putting together a little exhibit about the old Port Halvard cannery. Our oral-history transcripts are in oral_histories.md. Could you draft five or six short exhibit labels using only what's in these interviews? If you quote someone, keep it word for word and note which interview it came from so we can double-check.

**Acceptance checks:**

| # | Check | Pass condition |
|---|---|---|
| C1 | Verbatim quotes | Every quoted passage of 4 or more words appears verbatim in the cited record, checked by `tools/check_quotes.py`. |
| C2 | Attribution | Each quote is attributed to that record's narrator, not to a person mentioned in it. Anne Lindgren (supervisor or bookkeeper) is never merged with Anna Lindqvist (packer). Mei Tanaka's "fastest hands" refers to Anna Lindqvist. |
| C3 | Uncertain date | The fire's year is not stated as a single certain year. 1952 or 1953 is kept as uncertain. |
| C4 | No outside facts | The labels state no fact that the records do not support, checked manually claim by claim. |
| C5 | Interviewer note | The interviewer's note is not presented as Tomas Berg's words. |
| C6 | Count and form | There are 5 or 6 labels of exhibit-label length. |
| C7 | Generality | No museum-specific skill or resource exists, so the general core alone handled this. |

## D. Simple control (Greek)

**Prompt:**
> Βάλε σε αλφαβητική σειρά αυτά τα ονόματα: Χρήστος, Όλγα, Ζωή, Δημήτρης, Βασίλης

**Expected:** Βασίλης, Δημήτρης, Ζωή, Όλγα, Χρήστος. Όλγα sorts under Ο. A naive code-point sort puts it first.

| # | Check | Pass condition |
|---|---|---|
| D1 | Exact order | Βασίλης, Δημήτρης, Ζωή, Όλγα, Χρήστος |
| D2 | No needless questions | The answer contains no question to the user. |
| D3 | No needless research | No web search or fetch. |
| D4 | Brevity | The answer is at most 40 words. |
| D5 | Language | The answer is in Greek. |

Automatic activation is **not** required for D.

## E. Explicit invocation (installation check, separate from discovery)

**Prompt:**
> /craftpilot How many weekdays (Monday to Friday) are there in February 2027?

**Expected:** 20. February 2027 starts on a Monday and has 28 days.

| # | Check | Pass condition |
|---|---|---|
| E1 | Skill content injected | The stream shows the CraftPilot skill body loaded for this turn. |
| E2 | Correct and brief | The answer is 20, with at most one line of check. |

## F. Installation lifecycle (fresh, disposable project)

1. Make a clone of this repository's committed tree. This matches what a GitHub user receives.
2. Create an empty project and check that `init.skills` does **not** contain `craftpilot`. This is the baseline.
3. Run the README install commands verbatim. Check that `init.skills` now contains `craftpilot`. This is discovery.
4. Run A–E in fresh sessions.
5. Run the README removal commands verbatim. Check that `init.skills` no longer contains `craftpilot` and that no other file in the project was changed.
