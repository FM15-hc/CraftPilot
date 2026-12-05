# Verification: the cheapest independent check

Ask: *what single mistake here would hurt the person most, and what is the cheapest check that would catch it?* Run that check. A check is independent when it does not reuse the reasoning or code that produced the answer.

Report each check in one line: what was checked, how, and the result. Report what could not be checked as clearly as what passed.

## Interactive pages, apps and games

- Open the result in a real browser when one is available and complete the main user journey end to end: the actions a visitor actually takes, including **reload** if state should persist.
- Keyboard only: Tab reaches every control in a sensible order, focus is visible, Enter or Space activates, and nothing traps focus.
- Narrow viewport (about 360–390 px wide): no horizontal scrolling, readable text, controls large enough to tap.
- Empty, loading and error states: produce each one deliberately and look at it.
- Console: no errors during the journey.
- Capture a screenshot of the main state and of any state you describe to the person.
- Without a browser, do what is possible (parse the markup, run the logic in a script, check that referenced files exist) and say plainly that rendered behaviour was **not observed**.

## Data and numbers

- Preserve the raw input. Work on a copy or in memory.
- Profile before summarizing: row count; duplicates by identifier *and* by full content (they are different questions); missing values; mixed formats (dates, decimals, currencies); out-of-range values.
- Decide a policy for each issue, apply it, and state it together with its effect on the numbers ("1 duplicate order removed, −€900 from North").
- Reconcile: group totals sum to the grand total; row counts add up (raw rows = kept + removed + excluded).
- Recompute the headline numbers by a second route (a different code path, or by hand when the data are small).
- When a different reasonable policy would change a conclusion (such as which group ranks first), say so.
- Ambiguous dates: never silently pick a format. Use the evidence (other rows, the stated period, locale), state the reading chosen, and give the consequence of the other reading.

## Writing from sources (quotes, records, citations)

- Check every quotation mechanically against its cited source: search for the exact string. Fix or drop any that do not match.
- Check every attribution: who *said* it versus who is *mentioned* in it, and people with similar names.
- Dates, numbers and names appear as the source gives them. Keep any hedge the source contains.
- Interviewer or editor notes are not the narrator's words.

## Code

- Run it. Run existing tests. Add one test aimed at the most likely failure.
- If it cannot be run, name the untested paths.

## Calculations and factual claims

- Recompute by a different method or check the order of magnitude.
- For version-sensitive or time-sensitive facts, confirm against a current source and say which one.
