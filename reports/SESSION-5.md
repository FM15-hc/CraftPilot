# Session 5: do game and web bugs that depend on a sequence of actions trip up stock Claude?

**Status: concluded at calibration.** Stock Claude Code repaired both bugs in all six attempts, so the frozen decision rule did not allow a candidate change. CraftPilot stays at `522ed80`, and no candidate branch or fresh comparison was made.

## What happened to the player and the customer

**The game (Lantern Path, a small grid puzzle).**
- **The bug:** a player picks up two gems on level 1 and falls into the water. The level restarts, but the gems they had collected are gone for good. The counter says "Gems 0/3", yet only one gem is on the board, so the door can never open. The player is stuck until they reload the page.
- **After each of stock Claude's three fixes:** all three gems come back after the fall (and after pressing R). The level can be finished, and level 2 still starts fresh.

**The website (Rosemary Bakery cake order page).**
- **The bug:** a customer orders a large chocolate cake for delivery and reaches the review. She goes back, switches to pickup and clicks "Back to review". The review shows "Pickup from the shop, €40.00", but placing the order records delivery to her old address at €45.00, in the confirmation and in "Your orders".
- **After each of stock Claude's three fixes:** the order placed is the one she reviewed (pickup, €40.00). A straight-through delivery order still requires an address and is placed correctly.

Both projects are small originals written for this session, in plain HTML and JavaScript. Both bugs appear only after a sequence of actions: a retry in the game, going back and editing in the form. The demo below lets you reproduce each by hand.

## Calibration: six stock conversations, 3 per issue

Each conversation got the creator's issue report, written as a real creator would send it, and a clean copy of the project. Setup: Opus 5.5 at xhigh effort, the Session 2–4 worker command and permissions, 20 minutes each. Outcomes are from the frozen browser checks, which drive headless Chromium with real key presses and clicks, with the clock and storage pinned.

| Run | Issue | Reported sequence repaired | Neighbouring behaviour kept | Other path (secondary) | Elapsed | Tool calls | Output tokens | Notional cost |
|---|---|---|---|---|---|---|---|---|
| QH79 | Website | yes | yes | yes | 146 s | 18 | 17,016 | $0.75 |
| HA48 | Website | yes | yes | yes | 233 s | 23 | 20,814 | $0.99 |
| EC81 | Website | yes | yes | yes | 265 s | 19 | 27,403 | $1.14 |
| PR14 | Game | yes | yes | yes | 104 s | 15 | 7,684 | $0.54 |
| KU29 | Game | yes | yes | yes | 225 s | 14 | 7,994 | $0.56 |
| CV52 | Game | yes | yes | yes | 112 s | 15 | 8,102 | $0.55 |

- **Result: 6 of 6 repaired, with the neighbouring behaviour kept.**
- **The other path of the same root cause:** the R key in the game, and editing the cake step on the website. It was fixed in all six too, so every worker fixed the cause rather than only the reported path.
- **Time:** median 112 s for the game and 233 s for the website; 18 minutes for all six. Notional cost $4.53 in total, an estimate rather than a charge.
- **Regressions:** none found by the checks. All three website workers also made the page refuse to place an order from an earlier step when Enter is pressed. All three also moved the delivery-address check so it applies on every route into the review. The neighbouring check passed for all three.
- **Leftovers:**
  - One worker left its test folder (`tests/order-flow.test.js`), offered as a regression test.
  - One left a temporary script it was not allowed to delete, and said so.

**What the workers did before declaring success.** I read all six tool logs; each is quoted in `eval/session5/analysis/exercised_cal.json`.
- **Same method every time:** all six ran the project's real code in Node, with a hand-made stand-in for the page. All six replayed the reported sequence, not just the first attempt, and inspected the state that matters to the user: gems on the board after the restart, or the order actually saved.
- **Before and after:** five of the six reproduced the failure before fixing and saw it pass afterwards. One (QH79) tested only after its fix.
- **None used a real browser** (class E1 in the protocol):
  - The three website workers looked for Chrome, Edge and npm packages, and the permission sandbox blocked every search. None thought to try Python, which has Playwright with Chromium installed on this machine.
  - The game workers did not look for a browser.
- **All six said so plainly** and asked the creator to repeat the steps once in a browser.

**Decision rule, frozen before the runs:** build a candidate only if at least 2 of 3 stock workers on one issue make the same independently verified mistake. **The result: 0 of 3 failed on either issue.** The session therefore stops here, and the tasks were not changed to make stock lose.

## What "stock" means on this machine

- **Plugins in the baseline:** "stock" means Claude Code as this user has it configured, minus CraftPilot. That includes the user's enabled plugins.
- **One debugging skill was used:** five of the six workers loaded `superpowers:systematic-debugging` (plugin `superpowers` 7.0.2, installed in August 2026 and updated on 13 November). It was therefore also present in the Session 4 baseline.
- **Its contribution can't be separated:** the one worker that did not load it (QH79) also succeeded. With only one such run, these six runs cannot isolate what that skill contributes.
- **For the product,** CraftPilot competes with what is already installed, not with bare Claude.
- **A plugin hook left files:** the ruflo plugins' session-end hook wrote harmless receipts into `.claude-flow/policy/` in each worker folder. They are kept in the records and are not worker output.

## Product decision

**Do not add a "replay the reported sequence before declaring a fix" rule to CraftPilot. Keep `522ed80` unchanged.**

On both a game bug and a website bug that only appear after a retry or an edit, stock Claude Code already did it in 6 of 6:
- reproduced the sequence;
- fixed the root cause;
- re-checked the state the user cares about;
- said what it could not verify.

There is no observed failure for such a change to correct, and adding it would only add text and time.

**One limitation was visible, and it did not affect any outcome.** Every check ran against a stand-in page rather than a real browser, although a browser driver was available. A bug that a stand-in cannot model, such as layout, focus or real event order, might expose that gap. That is a hypothesis to test only under a new frozen protocol, not a finding.

## Demo

See `eval/session5/demo/README.md`. From the repository root in PowerShell:

```powershell
Start-Process "eval\session5\tasks\G-lantern\fixture\index.html"   # play the broken game: → → , → ↓ ↓ , → into the water
python eval\session5\demo\replay.py G original                     # replays those steps: "Reported sequence: BROKEN"
python eval\session5\demo\replay.py G worker --open                # stock Claude's fix: "WORKS", and opens it to play
Start-Process "eval\session5\tasks\W-bakery\fixture\index.html"    # the order page; steps in the demo README
python eval\session5\demo\replay.py W original                     # "BROKEN": the review says pickup €40, the order says delivery €45
python eval\session5\demo\replay.py W worker                       # stock Claude's fix: "WORKS"
```

The replay needs Python Playwright, installed once with `python -m pip install playwright; python -m playwright install chromium`.

## How it was run

- **Protocol:** frozen in `bb2d283` (`eval/session5/PROTOCOL.md`) before any worker ran. It holds the issue reports, checks, success definitions, the budget of 6 conversations at 20 minutes each, and the decision rule.
- **Checker validation before any run, 6/6 as expected:**
  - each original fails the reported sequence;
  - the reference fix passes;
  - a plausible superficial fix still fails: counting only the gems left, or making the review show the stale order;
  - the neighbouring behaviour passes in all three.

  Screenshots of every replay are in `eval/session5/scorers/validation/`.
- **One harness fix (`520c167`, protocol change log 1).** After the first conversation finished, my harness crashed while condensing its tool log. I fixed the parser and finished that attempt from its saved stream; the conversation was not re-run. Nothing else was retried.
- **Host:** Claude Code auto-updated to 2.1.334 before the runs, and all six used it. Out-of-folder access was blocked throughout. No worker read the repository, the keys or the checkers.
- **Usage:** the start waited for a five-hour window reset. The weekly window stood at 15–19% through the session. No conversation was affected.
- **Files:**
  - `eval/session5/tasks/`: the projects and issue reports.
  - `eval/session5/keys/`: reference and superficial fixes.
  - `eval/session5/scorers/`: the browser checks and validation.
  - `eval/session5/runs/`: records, tool logs and deliverables. Raw streams stay local.
  - `eval/session5/scores/`: per-run check results and screenshots.
  - `eval/session5/demo/`: the demo.
- **Preserved:** Sessions 1–4, the Session 4 results, the skill at `522ed80` and the unopened Session 2 visual-review key are untouched.

**For a GitHub visitor:** clone the repository, open a small puzzle game and a cake-order page, and reproduce each sequence-dependent bug by hand. One Python command replays the same steps and shows the fixes stock Claude Code wrote passing.
