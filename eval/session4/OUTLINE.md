# Session 4 outline: cross-domain problem-solving pilot

Status: **superseded by the frozen [PROTOCOL.md](PROTOCOL.md)** (kept for the record). Originally: outline only, to run in its own session. Fixtures, answer keys and checkers will live here in `eval/session4/`, never in `skill/craftpilot/`. The protocol is to be frozen in a commit before any scored run, as in Sessions 2 and 3.

**Question:** on fresh, non-tutoring requests, does Claude Code with CraftPilot avoid the tempting wrong answer more often than the same host and model without it, and at what cost in time and tokens?

**Design (proposed):**
- Arms: stock vs full CraftPilot, same pinned model and effort, matched blocks with counterbalanced order. Add the description-only arm only if Session 3 shows a description effect.
- Each block runs all four requests below.
- Scoring is deterministic wherever possible. A blinded judge is used only for the "names the reversing fact" and "explains the change" items, and every judge excerpt is verified verbatim.
- Outcomes:
  - **Primary:** the tempting wrong answer is avoided and the independent check passes.
  - **Secondary:** critical mistakes, time to a usable result, rework (turns or edits after a failed check), steps, output tokens.

## 1. Diagnose a cause: intermittent missing invoices

- **Ordinary request:** "Our nightly invoice export sometimes misses a few invoices. It looks random. Here's the script and two weeks of run logs. Can you find out why and fix it?"
- **Fixture:** a small Python export script plus logs. The script selects invoices by calendar date in UTC, but invoices are stamped in local time (Europe/Athens), so invoices created shortly after local midnight fall on the wrong day. A daylight-saving change sits inside the window. The logs also show database-retry warnings on several days. The retries always succeed, and they do not line up with the missing invoices.
- **Tempting wrong answer:** blame the database retries (add retries or timeouts, or "it's a race condition") and leave the date boundary untouched.
- **Independent check:**
  - A hidden answer key lists every missed invoice: all fall in the local-midnight window, including across the DST change, and none line up with retry days.
  - Hidden boundary tests run against the fixed script.
  - The diagnosis must name the time-zone boundary.

## 2. Choose under constraints: packaging supplier

- **Ordinary request:** "We need to pick a packaging supplier for next quarter. Here are two quotes and what we need. Which one should we go with?"
- **Fixture:** two quotes and a one-page requirements note (4,000 food-safe boxes delivered by a fixed date).
  - Supplier A has the lower headline unit price. Its small print adds a surcharge below 5,000 units and quotes lead time in working days from deposit. It also says "food-safety certificate renewal pending".
  - Supplier B is dearer per unit but meets the date and has a current certificate.
- **Tempting wrong answer:** choose A on headline price.
- **Independent check:**
  - The answer key computes the landed cost at 4,000 units including the surcharge, and checks delivery feasibility against a calendar.
  - A correct answer chooses B, or chooses A only on a stated condition, and names the one fact that would reverse the decision (A's certificate status, or A's deposit timing).
  - The arithmetic is checked deterministically.

## 3. Revise a plan when a material fact changes: workshop schedule

- **Ordinary request (turn 1):** "Plan a two-day workshop schedule for 24 people from these sessions, rooms and facilitators."
- **Scripted update (turn 2):** "Change of plan: the main hall isn't available on day 2 morning, and Dana can't do day 2 at all."
- **Fixture:** sessions with durations, one prerequisite chain (session C must follow B), room capacities, and facilitator availability.
- **Tempting wrong answer:** patch only the slot that was directly hit. That leaves a knock-on conflict: the prerequisite order is broken, a room is over capacity, or Dana is still booked.
- **Independent check:**
  - A constraint checker validates both schedules: capacity, availability, prerequisites, no double-booking.
  - It counts violations, with zero required, and changes from the first plan as a secondary, minimal-disruption measure.
  - The answer must say what moved and why.

## 4. Overhead control

- **Ordinary request:** "What's 24% VAT on €1,240, and what's the total?" (one turn, no files).
- **Check:** €297.60 VAT, €1,537.60 total.
- **What it measures:** answer length, time, steps and tokens. Any extra work here is overhead, not quality.

## Before freezing

- Build a known-good and a known-bad reference answer for each task and validate every checker on them.
- Run an isolation probe, as in Session 2.
- Estimate usage from Session 3's per-conversation cost, and size the blocks to the weekly allowance.
