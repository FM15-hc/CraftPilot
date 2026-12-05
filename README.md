# CraftPilot

**Preview: `/craftpilot-verify` for browser games and websites.** Describe one thing your game or website should do, in your own words. Claude Code leaves a small check inside your project, with one command to run it. After any later edit, run that command again. It replays the behaviour in a real browser and tells you whether it still works. If it doesn't, it names the step that failed, what it expected and what it saw.

The check is an ordinary Python file in your project's `checks\` folder. It runs without Claude Code and without the add-on.

- **Tested setup:** Windows 11, Windows PowerShell 5.1 (built into Windows), Claude Code 2.1.337, and Python 3.11 and 3.14 with Playwright for Python.
- **Not tested:** macOS, Linux, PowerShell 7, and AI applications other than Claude Code.
- **Status: experimental preview.** It was reproduced once on a project its author did not write, the open-source game 2048. That is one result, not a success rate. See [reports/SESSION-9.md](reports/SESSION-9.md).

This folder also holds CraftPilot itself, a general skill for Claude Code. It is described [further down](#the-craftpilot-skill) and is separate from the preview.

## What you need

| | See it work (2048 demo) | Try it on your project |
|---|---|---|
| Windows PowerShell | yes | yes |
| Python 3.10 or later, with Playwright and its Chromium | yes | yes, to run the check |
| Git for Windows | yes: the demo uses it to download 2048 and to add a seeded bug | no; only if you ask a check to test an older git version of your project |
| Internet | yes, the first time: the demo downloads 2048 from GitHub | yes, for Claude Code |
| Claude Code, signed in | no | yes |
| Node.js | no | only if your app needs it to run |

Set up Python once, in PowerShell:

```powershell
python --version                          # should print Python 3.10 or later
python -m pip install playwright
python -m playwright install chromium     # downloads Chromium for Playwright: several hundred MB on disk
```

If `python` opens the Microsoft Store or is not found, install Python from python.org. Tick "Add python.exe to PATH" in the installer, then open a new PowerShell window.

## See it work: the 2048 demo (no Claude Code needed)

Open PowerShell in the folder that holds this README. One way is to open that folder in File Explorer, type `powershell` in the address bar and press Enter. Another is to `cd` to it, keeping the quotes:

```powershell
cd "C:\Users\you\Downloads\CraftPilot"    # your own path to the folder with README.md
```

**1. The game as published.**

```powershell
python eval\session9\demo\demo9.py
```

What the demo does:
- It downloads 2048 (by Gabriele Cirulli, MIT licence) at commit `478b6ec` into a temporary folder.
- It adds the check that a `/craftpilot-verify` conversation wrote for 2048 in Session 9.
- It runs that check's own command, `python checks\game_resumes_after_reload.py`.

The check plays with the arrow keys until there is a score, then reloads the page, as when a phone drops the tab. It requires the same board and the same score back, then presses another arrow key and checks the result. The output ends with:

```text
PASS: A game in progress survives a reload and carries on with the arrow keys (7 steps)
Result: PASS (exit status 0)

$LASTEXITCODE = 0  (the behaviour works)
```

**2. The same check after a seeded bug.**

```powershell
python eval\session9\demo\demo9.py --regression new_game_on_reload
```

This version of 2048 starts a new game every time the page loads. A player whose tab reloads loses their game: they get a fresh board and a score of 0. The check now stops at step 4:

```text
  3. the page reloads, as when a phone drops the tab
FAIL at step 4, "the same board is back"
  checking: board after the reload
  expected: ['. . . .', '. . . .', '2 4 . .', '4 2 8 4']
  observed: ['. . . .', '. . . .', '. . . 2', '. . 2 .']
Result: FAIL (exit status 1)
```

A failure at step 4 means that after the reload, the page showed a game, but not the one the player had. Each row of the board is one line, and `.` is an empty cell. The boards differ from run to run, because 2048 places new tiles at random. The check compares the board after the reload with the board it saw before the reload, in the same run.

**Reading the result.** After each run, `$LASTEXITCODE` holds the exit status:

| Exit status | Meaning | What to do |
|---|---|---|
| 0 | The behaviour works. | Nothing. |
| 1 | The behaviour is broken (a product regression). The output names the step, what was expected and what was seen. | Fix the game or website, then run the check again. |
| 2 | A setup problem. Something the check needs was missing: Playwright, its Chromium, git, the internet, or something the app needs. Nothing about the behaviour was decided. | Follow the "To fix" line, then run the check again. |
| 3 | The check itself crashed. | Ask Claude Code to fix the check. |

## Try it on your project

**1. Install the add-on into one project.** Replace both paths with your own and keep the quotes. In File Explorer, right-click a folder and choose "Copy as path" to get its path with the quotes included.

```powershell
$CraftPilot = "C:\Users\you\Downloads\CraftPilot"   # the folder with this README
$Project = "C:\Users\you\Games\My Game"             # the folder you open in Claude Code
python "$CraftPilot\tools\verify_addon.py" install $Project
```

On success, it prints `Installed craftpilot-verify (2 files) into ...\.claude\skills\craftpilot-verify` and exits 0. It writes only that folder.

Running it again is safe:
- An identical copy is left as it is.
- A copy you have edited is never overwritten. The installer names the files that differ and exits 1.

To see what is installed, run the same line with `status` in place of `install`.

**2. Open Claude Code in the project.**

```powershell
cd $Project
claude
```

The first time, Claude Code asks whether you trust the files in this folder.

**3. Ask for a check.** Type `/craftpilot-verify`, then the behaviour in your own words: where it starts, what the person does, and what they should see. This was the request in the 2048 test:

```text
/craftpilot-verify If a player is partway through a game and the page reloads (say their phone drops the tab during a call), they should come back to the same board and score and be able to carry on with the arrow keys. Can you check that, and leave me something I can run after future edits?
```

What to expect:
- The add-on loads only when you type `/craftpilot-verify`. Claude Code does not load it on its own, even when it sees the add-on's folder.
- Claude Code asks your permission before it creates files or runs commands. The add-on needs both: it writes the check into `checks\` and runs it with `python`.
- It is told not to change your app. If the behaviour is broken today, the check fails and the reply says so.
- The reply starts with the command to run, for example `python checks\game_resumes_after_reload.py`. It also says what the check covers and what it saw when it ran it.

**4. Run the check yourself.** Do this after any later edit. Open a new PowerShell window in the project folder:

```powershell
cd "C:\Users\you\Games\My Game"                  # your project folder
python checks\game_resumes_after_reload.py       # the command from the reply
$LASTEXITCODE
```

Add `--show` to watch it in a visible browser window. Each run writes a result and a screenshot to `checks\results\`, which git ignores. The exit statuses are the ones in the table above.

**5. Remove the add-on** when you are done:

```powershell
$CraftPilot = "C:\Users\you\Downloads\CraftPilot"
$Project = "C:\Users\you\Games\My Game"
python "$CraftPilot\tools\verify_addon.py" remove $Project
```

Removal deletes only `.claude\skills\craftpilot-verify`. If you edited that copy, it is left in place, and the installer prints the command to delete it. The checks it generated stay in `checks\` and keep working: each needs only Python with Playwright, the `replaykit.py` helper that was copied next to it, and whatever your app needs to run.

**What a check does not cover,** and still needs a person: how the game or site looks and feels, other browsers, and a real phone.

## What this package contains

- `README.md`: this file.
- `skill\craftpilot-verify\`: the add-on. `tools\verify_addon.py` is its installer.
- `eval\session9\`: only the files the 2048 demo uses. These are the delivered check (`runs\transfer1\attempt1\final\files\checks\`), the request, and the two seeded bugs as patches to 2048 (`tasks\T-2048\`).
- `skill\craftpilot\`, `examples\`, `tools\` and `CHARTER.md`: CraftPilot itself and its first tests. `eval\session4\` holds the outline and protocol that `CHARTER.md` links to.
- `reports\`: what each test session found.

The reports also cite raw research records: per-run records, conversation transcripts and evaluation scripts. Those records are not in this package. The owner keeps them.

Third-party material:
- **2048** is by Gabriele Cirulli, under the MIT licence (Copyright (c) 2014 Gabriele Cirulli). The demo downloads it from https://github.com/gabrielecirulli/2048, licence file included. The two `.patch` files change a few of its lines.
- **The Fraunces font** in `examples\A-event-schedule\run\outputs\assets\fonts\` is under the SIL Open Font License. Its licence is in `OFL.txt` beside it.

---

## The CraftPilot skill

CraftPilot is a skill for the AI assistant you already use. You ask for help in your own words. You don't need commands, a persona, or the name of a method. CraftPilot helps the assistant decide how much effort the request deserves, fill knowledge gaps from suitable sources, do the work with the tools it actually has, and check the result before handing it over.

- **Easy request:** you get a short, direct answer. Example: sort five names and you get five sorted names back.
- **Familiar but risky request:** the assistant does the work, then runs one cheap, independent check that would catch the costly mistake. Example: totals a manager will rely on.
- **Unfamiliar or compound request:** the assistant finds what it is missing, picks a method, and verifies the claims that matter. Example: exhibit labels written only from interview transcripts.
- **Learning:** the assistant starts from what you can already do, responds to your attempt with a hint, and lets you solve a fresh problem on your own.
- **Creative work:** words like "polished" or "intuitive" become choices you can see and test. Judgments of taste are left to you.

It works in English and Greek.

Mission and direction: [CHARTER.md](CHARTER.md). In short, CraftPilot aims to make the assistant better at cross-domain problem solving.

> Status: tested on Claude Code only. Session 2 compared Claude Code with and without CraftPilot on three tasks: a small pilot of 3 pairs per task. CraftPilot was never worse on quality and was better on Greek tutoring, but it was slower on a simple data task. See [reports/SESSION-2.md](reports/SESSION-2.md). Session 3 repeated the tutoring test 10 times per arm. With CraftPilot listed, Claude never gave away the homework answer (0 of 20 sessions, against 4 of 10 without it), but the gain came from the skill's listing rather than its instructions, and small math slips remained; see [reports/SESSION-3.md](reports/SESSION-3.md). install and discovery checks are in [reports/SESSION-1.md](reports/SESSION-1.md). Support for other applications has **not** been tested.

### Install (Claude Code, one project)

The install is project-local. It affects only the project you choose, and removal deletes one folder.

Run in PowerShell. Replace both paths with your own and keep the quotes:

```powershell
$CraftPilot = "C:\Users\you\Downloads\CraftPilot"   # the folder with this README
$Project = "C:\Users\you\Projects\My Project"       # the folder you work in with Claude Code
New-Item -ItemType Directory -Force "$Project\.claude\skills" | Out-Null
Remove-Item -Recurse -Force "$Project\.claude\skills\craftpilot" -ErrorAction SilentlyContinue
Copy-Item -Recurse "$CraftPilot\skill\craftpilot" "$Project\.claude\skills\craftpilot"
```

The `Remove-Item` line replaces an earlier copy, including any edits you made to it.

Then start Claude Code in that folder:

```powershell
cd $Project
claude
```

To check the install, type `/skills` inside Claude Code. `craftpilot` should appear in the list. A session that was already open picks the skill up automatically. If it doesn't appear, run `/reload-skills`.

### A first request

Just ask, in your own words. For example:

```text
Attached is our Q3 sales export (sales_q3.csv). Can you put together a regional summary I can send to my manager? Just the key numbers by region and anything they ought to know.
```

The sample file is in `examples\B-regional-sales\fixtures\sales_q3.csv`. Copy it into your project to try this request.

To call CraftPilot explicitly, start your message with `/craftpilot`. For example: `/craftpilot How many weekdays are there in February 2027?`

### Remove

```powershell
$Project = "C:\Users\you\Projects\My Project"
Remove-Item -Recurse -Force "$Project\.claude\skills\craftpilot"
```

This deletes only CraftPilot's folder. Your other skills and files are untouched.

### What has actually been exercised (Session 1)

The four requests below were run in fresh Claude Code sessions in disposable projects. Each session was installed with the commands above, and each result was checked independently. Full results are in [reports/SESSION-1.md](reports/SESSION-1.md).

| Request | What it exercised | Skill loaded? | Result (independently checked) |
|---|---|---|---|
| A. Public event schedule with filters that survive a refresh | Creative direction, web build, browser checks | Yes, automatically | Works: filters, refresh, keyboard, 375 px and the empty state all pass. It took 24 min. |
| B. Regional sales summary from a messy CSV | Data hygiene: duplicates, a missing value, an ambiguous date, and reconciliation | Yes, automatically | Correct: €12,600 total, South first, each issue stated. It took 1.7 min. |
| C. Museum exhibit labels from oral-history transcripts | An unfamiliar field, verbatim quotes, preserving uncertainty | Yes, automatically | Correct: 11/11 quotes verbatim and attributed, the uncertain date kept. It took 3 min. |
| D. Alphabetize five Greek names | A simple control: no overhead on an easy request | No (not needed) | Correct, 5 words, 4.5 s |
| `/craftpilot` explicit call | Installation, separate from discovery | Yes | Correct |

Install, discovery and removal were also tested in a clean project. In the later [everyday-task comparison](reports/SESSION-4.md), both conditions solved all 12 assigned runs after a clock correction, and the general skill took 29% longer overall. In [one scripted Greek lesson](reports/SESSION-3.md), stock Claude disclosed the final answer in 4/10 conversations, versus 0/10 with the full skill and 0/10 with its description alone. These trials used Claude Code on this setup.

### Layout

```text
skill/craftpilot/          the portable skill (this is all that gets installed)
  SKILL.md                 entry decision and working rules
  references/              loaded only when relevant
skill/craftpilot-verify/   the experimental /craftpilot-verify add-on (SKILL.md and replaykit.py)
examples/PROTOCOL.md       the four requests and their acceptance checks, written before running
examples/*/fixtures/       small synthetic inputs
examples/*/run/            what the fresh session produced, plus a summary
tools/                     trial runner, independent checkers, and verify_addon.py (the add-on's installer)
eval/session9/             the 2048 demo's files (see "What this package contains")
reports/                   what each session found, measured
```

`skill/craftpilot/` uses only the portable frontmatter fields (`name`, `description`). The Claude Code specific parts, the install path and `/craftpilot`, live in this README.
