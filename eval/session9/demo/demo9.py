"""Session 9 demo: what a creator takes away from /craftpilot-verify on 2048, replayed after the session has ended.

    python eval\\session9\\demo\\demo9.py                                        # the game as published: PASS, exit 0
    python eval\\session9\\demo\\demo9.py --regression new_game_on_reload         # seeded: a reload starts a new game
    python eval\\session9\\demo\\demo9.py --regression last_move_lost_on_reload   # seeded: a reload undoes the last move

1. Clone https://github.com/gabrielecirulli/2048 at 478b6ec (MIT) into %TEMP%\\cp9demo\\<version>\\2048, with
   core.autocrlf=false. The upstream clone is cached in %TEMP%\\cp9up\\2048 and fetched only if it is missing.
2. Copy in the check the Session 9 conversation delivered (eval/session9/runs/transfer1/attempt1/final/files/checks,
   without its results folder). Nothing from .claude or the add-on is copied.
3. Optionally apply one seeded regression (git apply eval/session9/tasks/T-2048/regressions/<name>.patch).
4. Run the documented command, python checks\\game_resumes_after_reload.py, in a fresh PowerShell process, and print
   its output and $LASTEXITCODE.
Needs git (and the internet the first time, to download 2048), and Python with Playwright and Chromium
(python -m pip install playwright; python -m playwright install chromium).

Exit status: the check's own (0 works, 1 broken, 2 setup problem, 3 the check crashed). When the demo cannot prepare
the game (no git, no internet on the first run) it prints a SETUP PROBLEM message and exits 2.
(Session 10: the exit status became the check's, setup failures became exit 2, and the download became atomic. Before,
the demo always exited 0 after printing the check's status.)
"""
import argparse
import json
import os
import shutil
import stat
import subprocess
import sys
from pathlib import Path

S9 = Path(__file__).resolve().parent.parent
TASK = json.loads((S9 / "tasks" / "T-2048" / "task.json").read_text(encoding="utf-8"))
CHECKS = S9 / "runs" / "transfer1" / "attempt1" / "final" / "files" / "checks"
COMMAND = "python checks\\game_resumes_after_reload.py"
TEMP = Path(os.environ.get("TEMP") or os.environ.get("TMP") or ".")
SETUP = 2
MEANING = {0: "the behaviour works", 1: "the behaviour is broken; the step, the expectation and what was seen are above",
           2: "a setup problem; nothing about the behaviour was decided", 3: "the check itself crashed"}


class SetupProblem(Exception):
    def __init__(self, problem, fix):
        super().__init__(problem)
        self.problem, self.fix = problem, fix


def remove_tree(path):
    def retry(func, p, _):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    if path.exists():
        if sys.version_info >= (3, 12):
            shutil.rmtree(path, onexc=retry)
        else:
            shutil.rmtree(path, onerror=retry)


def git(*args, doing, fix):
    try:
        r = subprocess.run(["git", "-c", "core.autocrlf=false", *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace")
    except FileNotFoundError:
        raise SetupProblem("git is not installed or not on PATH", "install Git for Windows (https://git-scm.com), "
                           "then open a new PowerShell window and run the demo again")
    if r.returncode != 0:
        said = (r.stderr or r.stdout or "").strip().splitlines()
        raise SetupProblem(f"{doing} failed ({said[-1] if said else 'git exit status ' + str(r.returncode)})", fix)


def prepare(regression):
    up = TASK["upstream"]
    cache = TEMP / "cp9up" / "2048"
    if not (cache / ".git").exists():
        partial = cache.with_name(f"2048.downloading-{os.getpid()}")
        remove_tree(partial)
        partial.parent.mkdir(parents=True, exist_ok=True)
        print(f"Downloading 2048 from {up['clone_url']} (first run only) ...", flush=True)
        git("clone", "-q", "-c", "core.autocrlf=false", up["clone_url"], str(partial),
            doing="downloading 2048 from GitHub", fix="check the internet connection, then run the demo again")
        remove_tree(cache)
        partial.rename(cache)                        # the cache appears complete or not at all
    dst = TEMP / "cp9demo" / (regression or "as-published") / "2048"
    remove_tree(dst.parent)
    dst.parent.mkdir(parents=True)
    git("clone", "-q", "-c", "core.autocrlf=false", str(cache), str(dst), doing="copying 2048",
        fix=f"delete the folder {cache} and run the demo again")
    git("-C", str(dst), "-c", "advice.detachedHead=false", "checkout", "-q", up["commit"],
        doing=f"checking out 2048 at {up['commit'][:7]}", fix=f"delete the folder {cache} and run the demo again")
    shutil.copytree(CHECKS, dst / "checks", ignore=shutil.ignore_patterns("results", "__pycache__"))
    if regression:
        git("-C", str(dst), "apply", str(S9 / "tasks" / "T-2048" / TASK["regressions"][regression]["patch"]),
            doing=f"adding the seeded bug {regression}", fix=f"delete the folder {cache} and run the demo again")
    return dst


def main():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--regression", choices=sorted(TASK["regressions"]))
    a = ap.parse_args()
    try:
        dst = prepare(a.regression)
    except SetupProblem as e:
        print(f"SETUP PROBLEM (the behaviour was not checked): {e.problem}")
        print(f"To fix: {e.fix}")
        print(f"\n$LASTEXITCODE = {SETUP}  ({MEANING[SETUP]})")
        return SETUP
    print(f"Project: {dst}  (upstream {TASK['upstream']['commit'][:7]})")
    print(f"Version: {'seeded regression ' + a.regression if a.regression else 'as published upstream'}")
    print(f"PS> {COMMAND}\n", flush=True)
    r = subprocess.run(["powershell", "-NoProfile", "-Command",
                        COMMAND + "\nif ($null -eq $LASTEXITCODE) { exit 2 }\nexit $LASTEXITCODE"], cwd=dst)
    print(f"\n$LASTEXITCODE = {r.returncode}  ({MEANING.get(r.returncode, 'unexpected')})")
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
