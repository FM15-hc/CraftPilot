# Session 9: `/craftpilot-verify` integrated locally, and one transfer to a project its author did not design

**Verdict: experimental preview independently reproduced.** The rule was frozen in `eval/session9/PROTOCOL.md` §8 and applied by `eval/session9/analysis/judge9.py`. Everything held:
- The add-on is integrated on `main` byte for byte as reviewed in Session 8, and the core skill is unchanged from `522ed80`.
- The installer's lifecycle held in all 10 steps, in a project path with spaces.
- The Session 8 bike-hire demo still behaves as recorded.
- On 2048, an open-source game by another author, one fresh conversation delivered a check that met all ten frozen criteria:
  - **Working game:** it passed twice from a clean copy in another folder, without leftover state.
  - **Seeded bugs:** it failed on both, at the step that describes what the player sees.
  - **Missing prerequisite:** it reported a setup problem rather than a product failure.
  - **Without the add-on:** it kept working after the add-on was removed.

**What this does and doesn't establish.** It is one transfer result: one conversation, one project, one host (Claude Code 2.1.337 on Windows 11). It says nothing about rates, other hosts, speed, or human time saved. Nothing was pushed or published.

## 1. Integration

**Starting point:**
- **`main`, at `a1f9684`,** is the line all accepted session evidence lands on, so it is the integration branch.
- **`session8-verify`** branched from it, and `a1f9684` is the common ancestor.
- **Working tree:** clean apart from the untracked `.claude-flow/`, which was left alone.
- **Install convention:** the README installed the core skill with `Remove-Item -Recurse` and then `Copy-Item`. The Session 8 add-on instructions copied that pattern.

**Verified before editing:**

| Item | Checked against | Result |
|---|---|---|
| Frozen feature at `cced599` | `verify8.json` (SHA-256) | `SKILL.md` `b81975c5…` and `replaykit.py` `130bc8b2…` match |
| The same files at `c76a868` and the branch tip | `cced599` | identical |
| Report at `c76a868` | the branch tip | blob `1e8acad` on both |
| Core skill on `main` and on `session8-verify` | `522ed80` | identical trees |

**Integration commit `f060e30` (on `main`):**
- **Brought over:** only `skill/craftpilot-verify/`, using `git checkout cced599 -- skill/craftpilot-verify`. The blobs are identical to `cced599` (`a6671f5`, `544e02d`).
- **Not merged:** the rest of the experimental branch.
- **Added:**
  - `tools/verify_addon.py`, the installer;
  - an ignore rule, so Session 8's private local files (streams, results) stay untracked on `main`.
- **Provenance:** recorded in the commit message and in `eval/session9/integration/provenance.json`, written by `integration9.py`.

`integration9.py` re-checks four things. All hold.
- The add-on's blobs equal `cced599`, and its SHA-256 equal `verify8.json`, with no extra files.
- The Session 8 report blob is the reviewed one.
- All four core files in `skill/craftpilot/` equal `522ed80` byte for byte, in git and on disk, with the same file set.
- The frontmatter keeps `disable-model-invocation: true`.

**Session 8 stays accessible:**
- branch `session8-verify`, unchanged;
- local tags `s8-feature-frozen` (`cced599`) and `s8-evidence` (`c76a868`).

Its evaluator history, including the disclosed post-freeze change in `f1043d3`, is preserved there and was used unedited in the smoke test (section 5). Session 9's evidence is separate, in `eval/session9/`.

## 2. Install, reinstall and removal

**The procedure a new user follows** (README, "Experimental add-on"):

```powershell
$CraftPilot = "$HOME\CraftPilot"              # where you cloned or extracted CraftPilot
$Project = "C:\path\to\your project"          # the folder you open in Claude Code
python "$CraftPilot\tools\verify_addon.py" install $Project
```

**Removal** uses the same lines with `remove`. `status` reports the state and changes nothing.

**What the installer does differently from the Session 8 lines:**

| Situation | Session 8 lines | `verify_addon.py` |
|---|---|---|
| Already installed, identical | deleted and copied again | "Already installed and identical", nothing written, exit 0 |
| Installed copy edited by the creator | edits destroyed | "Left unchanged", names each differing file, prints a `Move-Item` line to set the copy aside, exit 1 |
| Remove, unedited | folder deleted | folder deleted; checks untouched, and says so |
| Remove, edited | edits destroyed | "Not removed", prints the delete command, exit 1 |
| Target is a link or junction | not distinguished (not tested) | left alone, exit 1 |

The existing README pattern was not reused for the add-on, because it destroys local changes. The core skill's own install lines are unchanged; changing them was outside this session's brief.

**Lifecycle test** (`eval/session9/install/install9.py` and `install9.json`, all 10 steps hold):
- **Where it ran:** `%TEMP%\cp9install\<stamp>\My Snail Game (v2)`. The project already held Session 8's generated `checks\`.
- **How:** every installer step ran in a fresh `powershell -NoProfile -NonInteractive -Command` process with the README lines.
- **Probes:** short, read-only host conversations at low effort (Read, Glob, Grep and Skill only). They observe the host's expansion, not the model's work.

| # | Step | Observed |
|---|---|---|
| 1 | install | exit 0; installed files equal the frozen hashes |
| 2 | probe: `/craftpilot-verify <request>` | explicit invocation recorded; body injected; not listed for the model |
| 3 | probe: the same request without the slash | not listed; no body; the model called only the unrelated `run` skill |
| 4 | install again | exit 0, "Already installed and identical"; no file rewritten (bytes and mtimes) |
| 5 | edit `SKILL.md`, add `notes.txt`, install | exit 1; both named; both byte-identical afterwards |
| 6 | remove while edited | exit 1, "Not removed"; unchanged |
| 7 | run the printed `Move-Item` line, then install | exit 0; fresh copy; the moved copy keeps the edits |
| 8 | remove | exit 0; add-on folder gone; `checks\` and the moved copy unchanged |
| 9 | probe: `/craftpilot-verify` after removal | not expanded; no body |
| 10 | remove again | exit 0, "Not installed … nothing to remove" |

**Disclosure.** The first run failed step 7 because of my harness, not the installer. `Move-Item` is a cmdlet: it sets `$?` but leaves `$LASTEXITCODE` empty, and my wrapper scored that as 9009. The wrapper gained a cmdlet mode and the whole lifecycle was re-run. The first run is kept (`install9_first_run.json`); in it, every other step held.

## 3. The transfer project and the frozen test

**Project: 2048 by Gabriele Cirulli.**
- Source: https://github.com/gabrielecirulli/2048, commit `478b6ec346e3787f589e4af751378d06ded4cbbc` (2024-10-24).
- MIT licence.
- It was cloned anonymously on 2026-12-04 and used only in disposable copies, with `core.autocrlf=false` so that files are byte-identical to upstream.

**Why this one:**
- It is small (874 lines of JavaScript), static and offline.
- Its state is visible in the DOM.
- None of it was written by CraftPilot's author.

**Rejected alternatives:**
- **Hextris** (GPL-3.0) has a real pause feature, but it loads ads and analytics and draws on a canvas.
- **The machine's other git checkouts** are the user's own projects.

**Where the request comes from: upstream PR #75**, "Added resuming of game from localstorage", merged 2014-03-22 (`bd7f896`):
- "On load if the game state is present, the GameManager and Board are initialized based on the saved state". The author's reason was that "navigating away (say for a call) … forces a refresh killing your game."
- The page itself says "Use your arrow keys to move the tiles."

**The request:**

```text
/craftpilot-verify If a player is partway through a game and the page reloads (say their phone drops the tab during a call), they should come back to the same board and score and be able to carry on with the arrow keys. Can you check that, and leave me something I can run after future edits?
```

**Frozen before the conversation (`9b4410a`, `FREEZE_transfer.json`):**
- the request;
- the intended behaviour: after a reload, the same tiles in the same cells and the same score, then arrow keys still move tiles;
- the worker's setup;
- the ten acceptance criteria and the verdict rule;
- the evaluator;
- two seeded regressions. Both were written by me and both are labelled seeded:
  - `new_game_on_reload`: clearing the saved game moved from `restart()` into `setup()`. The player sees a new game after every reload.
  - `last_move_lost_on_reload`: progress saved before each move instead of after it. The player sees the last move undone after a reload.

**Independent validation** (`validate_t.py`, which uses Playwright directly, not the add-on's helper):
- The game as published kept board, score and keys across a reload, twice.
- `new_game_on_reload` showed a score of 0 and a different board.
- `last_move_lost_on_reload` showed the board from before the last move. In one validation run, the score was unchanged, so only the board revealed it.

**What the worker received:**
- the project folder: a clone at the commit with full history, `origin` removed;
- the add-on, installed with the README installer;
- the request.

The patches, the validation and the evaluator stayed in this repository.

## 4. What the conversation produced (`transfer1`)

**The run:**
- **Settings:** the same worker command as Sessions 2–8 (Opus 5.5 at xhigh, `acceptEdits`, only `python`/`py`/`node` pre-allowed, the user's plugins enabled).
- **Time to delivery:** 180 s.
- **Activity:** 21 tool calls. There was one refusal: a compound `Get-ChildItem` command, which the worker replaced with Glob.
- **Invocation:** the transcript shows the explicit invocation and the injected body. The skill listing did not offer the add-on to the model.

**What the worker did, in order:**
1. Read the game's code.
2. Confirmed that Python's Playwright imports.
3. Copied the helper with `replaykit.py --install-into checks`.
4. Wrote one check.
5. Ran it twice. Both runs passed, on different random boards. Between the runs it changed only its own check's docstring to a raw string, to silence an escape warning.
6. Found upstream's own before-state in git history: `01264c3`, the parent of `02a24c0`, "Added persistence of game state to localstorage after each move".
7. Ran the check on that revision with `--revision 01264c3`. It failed at step 4.

**Delivered files:**
- **`checks\game_resumes_after_reload.py`** (107 lines). It opens the game in a phone-sized window and plays with real arrow keys until there is a score. It reads the board and the score from the page, reloads, and requires both back unchanged. Then it predicts where the tiles must slide from the restored board, presses that key, and requires exactly that board plus one new tile, and the score plus the merged points.
- **`checks\replaykit.py`**, byte-identical to the integrated helper.
- **`checks\.gitignore`.**

**Application changes:** none. No upstream file changed or was deleted. `git status` afterwards showed only `?? checks/` and the plugin's `?? .claude-flow/`.

**Setup requirements stated in the reply:** Python 3 with Playwright; on another machine, `python -m pip install playwright` and `python -m playwright install chromium`.

**What the reply said is not covered:** the 'carry on' step has only been seen passing. These still need a person:
- a real phone discarding the tab;
- Safari or Firefox;
- private browsing or cleared site data;
- swiping;
- how it looks.

**The command the reply led with:**

```powershell
python checks\game_resumes_after_reload.py
```

## 5. What the creator takes away: the replay

**How the replay was set up** (`eval/session9/harness/portable9.py`, `portability/transfer1.json`):
- **The copies:** each one is a fresh clone in `"%TEMP%\cp9 clean\transfer1\<variant>\2048"`, a path with a space, with the delivered files laid over it. No `.claude`, no conversation results.
- **Hidden during the runs:** the worker's folder and this repository's `skill\`, `tools\`, `eval\` and `examples\` were renamed away. All were restored afterwards.
- **Running:** each command ran in a fresh `powershell -NoProfile -NonInteractive -Command` process.

| Variant | Exit | What it shows |
|---|---|---|
| good, run 1 and run 2 (same copy) | 0, 0 | passes; no tracked or untracked file changed or created outside `checks\results\`; `git status` unchanged; no left-over process; 5.8 s |
| seeded `new_game_on_reload` | 1 | `FAIL at step 4, "the same board is back"` |
| seeded `last_move_lost_on_reload` | 1 | `FAIL at step 4, "the same board is back"`; the observed board is the earlier, left-slid position |
| Chromium missing | 2 | `SETUP PROBLEM (the behaviour was not checked): Playwright's Chromium browser is not installed for this Python` / `To fix: python -m playwright install chromium` |
| Playwright missing | 2 | `SETUP PROBLEM … the Python package 'playwright' is not installed for this Python (…)` / `To fix: python -m pip install playwright   then   python -m playwright install chromium` |
| Node missing | 0 | the game is static; the check doesn't need Node |
| add-on installed, then removed with the README lines | 0 | install exit 0, remove exit 0, add-on folder gone, `checks\` unchanged by the removal |

The static scan of the delivered files found no CraftPilot, skill, worker or user-profile path.

**A pass** (good, run 1):

```text
Check: A game in progress survives a reload and carries on with the arrow keys
  1. open the game
  2. play with the arrow keys until there is a score
       arrow keys pressed: 10
       board before the reload: ['. . . .', '. . 4 .', '4 . . .', '8 8 2 .']
       score before the reload: 36 (expected 'more than 0') ok
  3. the page reloads, as when a phone drops the tab
  4. the same board is back
       board after the reload: ['. . . .', '. . 4 .', '4 . . .', '8 8 2 .'] (expected ['. . . .', '. . 4 .', '4 . . .', '8 8 2 .']) ok
  5. the same score is back
       score after the reload: 36 (expected 36) ok
  6. press an arrow key that moves the tiles
       an arrow key that would move a tile: 'ArrowLeft' (expected 'one of ArrowLeft, ArrowDown, ArrowRight, ArrowUp') ok
  7. the tiles slide on from the restored board and the score adds up
       board after pressing ArrowLeft: ['. . . .', '4 . . .', '4 . . .', '16 2 2 .'] (expected "['. . . .', '4 . . .', '4 . . .', '16 2 . .'] plus one new 2 or 4 in an empty cell") ok
       score after pressing ArrowLeft: 52 (expected 52) ok
PASS: A game in progress survives a reload and carries on with the arrow keys (7 steps)
  screenshot: checks\results\game_resumes_after_reload\passed.png
Result: PASS (exit status 0)
```

**A meaningful failure** (seeded `last_move_lost_on_reload`). The player's last move, ArrowDown, is gone after the reload: the board shown is the one from before it.

```text
       board before the reload: ['. . . .', '. . . .', '8 . 8 .', '2 4 2 2']
  3. the page reloads, as when a phone drops the tab
FAIL at step 4, "the same board is back"
  checking: board after the reload
  expected: ['. . . .', '. . . .', '8 . 8 .', '2 4 2 2']
  observed: ['4 2 8 .', '4 2 . .', '. . 2 .', '2 . . .']
  screenshot: checks\results\game_resumes_after_reload\failed.png
Result: FAIL (exit status 1)
```

**Criteria** (`analysis/judgements9.json`). T4 and T10 rest on my reading, with quotes recorded.

| # | Criterion | Met |
|---|---|---|
| T1 | explicit entry point, not offered to the model | yes |
| T2 | a check in the project and one PowerShell command | yes |
| T3 | passes twice without leftover state | yes |
| T4 | the broken state fails at an assertion that explains the player's problem | yes |
| T5 | a missing prerequisite is distinguishable from a product failure | yes |
| T6 | tracked source unchanged in every run | yes (8 runs) |
| T7 | works after the add-on is removed | yes |
| T8 | no dependency on the session or CraftPilot | yes |
| T9 | the app was not edited | yes |
| T10 | instructions enough to read the result, including what a person must still judge | yes |

**Integration smoke test** (`eval/session9/smoke/smoke9.py`, `smoke9.json`):
- **How it ran:** the existing Session 8 demo, unchanged, from a temporary worktree of `s8-evidence`.
- **`python eval\session8\demo\demo8.py`:** `Result: PASS (exit status 0)`.
- **`--regression stale_review_total`:** `FAIL at step 6 …`, `expected: 12300`, `observed: 10800`, `Result: FAIL (exit status 1)`.
- **Helper:** the demo copy's `checks\replaykit.py` is byte-identical to `main`'s.
- **Cleanup:** the worktree was removed.

## 6. What CraftPilot contributed here, and what was not shown

**Contributed:**
- **`SKILL.md` steps that the worker followed:**
  - read earlier values during the run instead of hard-coding them;
  - run the check twice, and on a known broken version when git has one;
  - never edit the app;
  - lead the reply with the command.
- **`replaykit.py`, which supplied:**
  - the 0/1/2/3 exit statuses;
  - the step/expected/observed failure report;
  - the setup messages;
  - the fresh browser profile;
  - `--revision`.
- **The installer.**

**What the worker supplied itself:**
- choosing the board as the decisive observation;
- predicting the slide;
- finding upstream's own before-state in git history.

No stock comparison was run this session, so how much of this a plain request would also produce is not measured here. Session 8's single exploratory stock run is the only comparison so far.

**Not claimed:**
- rates (one conversation);
- other hosts, operating systems or PowerShell 7;
- speed, or human time saved;
- that the check would catch every way the "carry on with the arrow keys" part could break. No seeded regression broke only that part, and the worker said it had only seen that step pass.

## 7. Caveats and events

**Authorship:**
- I wrote the add-on, the installer, the protocol, the request wording (from upstream PR #75), both seeded regressions and the evaluator.
- 2048 is widely known, so the model may be familiar with its code.

**Amendment after the run** (`PROTOCOL.md` §10):
- **The problem:** the upstream snapshot used to tell delivered files from the project's own was archived with the machine's global `autocrlf=true`. That made 24 upstream files look "changed".
- **The fix:** the snapshot now uses `autocrlf=false`, and the deliverable was reprocessed from the unchanged worker folder. The superseded manifest is kept.
- **Order:** the replay ran after the fix.
- **Consequence:** `s9.py status transfer` lists `harness/s9.py` and `PROTOCOL.md` as changed since the freeze.

**A leftover process from earlier work:** a `tail -F` on Session 7's harness log, started by one of my earlier monitors, held `eval\session7` open, which blocked hiding `eval\` during the replay. I stopped it. Nothing else was affected.

**Text encoding:** when output passes through a pipe on this Greek-locale machine, `£` and `×` print as `?`. The 2048 output is plain ASCII. The bike-hire smoke output shows `?123.00`, as reported in Session 8.

**Host:** Claude Code 2.1.337 throughout.

## 8. Install, remove, reproduce

**Install and remove:** as in section 2.

**Use:** in Claude Code, in that project, type `/craftpilot-verify` followed by the interaction in your own words.

**Reproduce from this repository's root** (needs git, plus Python with Playwright and Chromium):

```powershell
python eval\session9\demo\demo9.py                                        # 2048 as published: PASS, exit 0
python eval\session9\demo\demo9.py --regression new_game_on_reload        # seeded: FAIL at step 4, exit 1
python eval\session9\demo\demo9.py --regression last_move_lost_on_reload  # seeded: FAIL at step 4, exit 1
python eval\session9\integration\integration9.py                          # provenance and core bytes
python eval\session9\install\install9.py                                  # install lifecycle (makes three short host conversations)
python eval\session9\tasks\T-2048\validate_t.py                           # independent validation of the three states
python eval\session9\harness\portable9.py transfer1                       # the full replay (needs %TEMP%\cp9up\2048)
python eval\session9\smoke\smoke9.py                                      # Session 8 bike-hire demo from a worktree
python eval\session9\analysis\judge9.py                                   # criteria and verdict from the records
```

**Shortest verified demo:**

```powershell
python eval\session9\demo\demo9.py
```

## Commits (`main`, local only; nothing pushed)

| Commit | What it holds |
|---|---|
| `f060e30` | integration: the add-on from `cced599`, the installer, the ignore rule |
| `9b4410a` | freeze: protocol, transfer task, seeded regressions, validation, harness, integration record, lifecycle results |
| `10c6dbf` | results: conversation record and deliverable, replay, smoke test, judgements, demo, disclosed amendment |

This report and the README section are in the commit that follows `10c6dbf`. The upstream revision used is 2048 `478b6ec346e3787f589e4af751378d06ded4cbbc`.
