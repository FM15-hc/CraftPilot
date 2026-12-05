---
name: craftpilot-verify
description: Experimental CraftPilot feature, used only when someone types /craftpilot-verify. Turns one interaction a creator cares about in their local browser game or website into a small check inside their project, plus one PowerShell command they can run again after later edits. The check drives a real browser through the person's steps and reports pass, fail or a setup problem.
disable-model-invocation: true
argument-hint: <the interaction to check, in your own words>
---

# CraftPilot verify (experimental)

The person has described one interaction in their local browser game or website (their words follow this text). Leave them three things:

1. **A small, readable check inside their project.** It performs that interaction in a real browser and decides pass or fail from what a person would see or what gets saved.
2. **One exact PowerShell command** that runs it from the project folder, in a fresh terminal, long after this conversation.
3. **What you saw when you ran it,** in plain words.

Do not change the application to make the check pass or fail. If the behaviour is broken today, the check should fail: report that, and fix the app only if they asked for a fix.

## 1. Pin down what counts as success

Work out from the request and the project files:
- **The starting state:** which page or screen, which window size (phone or desktop), and any data that must already exist (a booking, a saved game, an item in a basket). Create that state through the app itself, inside the check, so every run starts the same way.
- **The person's actions,** in order, as real input: clicks, taps, key presses, typing.
- **The observable result:** what appears on screen and where, or what is saved (a file the app writes, local storage, what the app shows after a reload). If success means "the same as what was shown earlier", read that earlier value during the run and compare with it. Do not hard-code today's number.

Decide on an observation that would change if the reported problem came back. A page that loads, a button that exists or a screenshot decides nothing.

Ask one short question only when two reasonable readings would make the same run pass under one and fail under the other. Otherwise take the likely reading and state it in your reply.

## 2. Use what the project already has

- **Browser tests already in the project** (a Playwright, Cypress or Selenium setup whose command runs on this machine): add the check there, in their style, and give their command for that one test. Skip steps 3 and 4.
- **How the app runs:** a page opened from the folder, or its own server (`npm start`, `node server.js`, `python app.py`). Note the port, whether the interaction saves anything, and where.

## 3. Find a browser you are allowed to drive

Ask each interpreter you may run whether Playwright is installed, with one plain command per call:
- `python -c "import playwright.sync_api"`
- `node -e "require.resolve('playwright')"`

Do not chain commands (no `;`, `&&`, pipes or `$()`), do not look outside the project folder, and do not route around a refused command. If no driver turns up after a few tries, still write the check. Say it has not been run, and give the install commands from step 6.

## 4. Write the check

Copy the helper into the project with one command, then write one check file beside it:

```
python "<this skill's base directory>\replaykit.py" --install-into checks
```

`replaykit.py` gives every check the same exit status, failure report and setup messages. It starts and stops the app, and runs an app that saves data from a temporary copy, so the person's files never change. Its top docstring lists the API. Template:

```python
"""Checks that a note added on the home page is still listed after a reload.

Run from the project folder:  python checks\note_survives_reload.py
--show watches it in a browser window; --json adds a machine-readable line.
Needs Python with Playwright. Exit status: 0 works, 1 broken, 2 setup problem, 3 the check itself crashed.
"""
from replaykit import run


def steps(c):
    url = c.file("index.html")            # a page opened from the folder; c.serve() serves the folder over http;
    # an app with its own server:  url = c.start(["node", "server.js"], "http://localhost:{port}/", env={"PORT": "{port}"})
    page = c.new_page(width=1280, height=800)
    with c.step("open the home page"):
        page.goto(url)
    with c.step("type 'Buy flour' and press Add"):
        page.get_by_label("New note").fill("Buy flour")
        page.get_by_role("button", name="Add").click()
    with c.step("reload the page"):
        page.reload()
    with c.step("'Buy flour' is still in the list"):
        notes = page.locator("#notes li").all_inner_texts()
        c.expect("notes listed after the reload", observed=notes, expected="a list containing 'Buy flour'",
                 ok="Buy flour" in notes)


run("A new note survives a reload", steps)
```

Rules for the check:
- **Real input only:** Playwright's `click`, `press`, `fill`, `check`, `tap` and mouse calls. Never `dispatchEvent`, or `element.click()` from page script: synthetic events skip the browser's own behaviour, which is often the thing in question.
- **Wait for what the person would wait for,** then read it.
- **Name every step in the person's words.** Make every decision with `c.expect`, so a failure prints the step, the expectation and the observed value.
- **Make it portable.** Use no absolute paths and nothing from this conversation, this skill's folder or CraftPilot. It must run in a fresh terminal from a copy of the project in another folder.
- **Keep the person's files unchanged.** When the app saves data, start it with `c.start(...)`, which runs it from a temporary copy by default. Read what it saved with `c.read_json` or `c.read_text`, or through the app itself.
- **Keep it short:** one behaviour per file.

## 5. Run it as the person will

1. Run the exact command you will give them, from the project folder: `python checks\<name>.py`. Run it twice. The second run must give the same result, or the check is carrying state from one run to the next.
2. **When a broken version is known,** run the same check on it as well. The person may say it is broken now, point to an older copy, or the fix may be in git history. Use `--project <folder>` for a copy and `--revision <commit>` for git. It should fail at the step that matters.
3. **Report the current version.** Never edit the app to produce a failure or a pass. If the check passes and you have not seen it fail, say so.
4. **If it fails on the current version,** read the failure before reporting. A broken behaviour is the finding. A mistake in your check (a wrong selector, too short a wait) is yours to fix.
5. Confirm that the app's own files are unchanged. The check writes only under `checks/results/`.

Keep any scratch script or throwaway copy under `checks/results/`, which git ignores. Write scratch scripts to files there rather than passing them inline. Delete them before you finish.

## 6. Reply

Lead with the command, in a code block. Then, briefly:
- **What it does,** in the person's words: the starting state, the actions and what it checks.
- **What you saw when you ran it:** pass or fail, with the deciding values. Say whether it also ran on a broken version, and with what result.
- **What they need installed:** Python 3 with Playwright (`python -m pip install playwright`, then `python -m playwright install chromium`), plus anything the app itself needs, such as Node.
- **How to read the result.** Exit status (in PowerShell, `$LASTEXITCODE`): 0 means it works. 1 means it is broken, and the output names the step, the expectation and what was seen. 2 means a setup problem, so nothing was decided. 3 means the check itself crashed. `--show` lets them watch it.
- **What it does not cover,** which still needs a person: how it looks and feels, other browsers, a real phone.
