"""replaykit: replay one interaction in a real browser and say plainly whether it still works.

Part of CraftPilot verify. A check file next to this one calls run(). Run the check file, not this one:

    python checks\\<name>.py                    headless; prints each step and the result
    python checks\\<name>.py --show             the same in a visible, slowed-down browser window
    python checks\\<name>.py --json             also print the result as one JSON line at the end
    python checks\\<name>.py --project <dir>    check another copy of the project (for example an older one)
    python checks\\<name>.py --revision <rev>   check a git revision, unpacked into a temporary folder

Exit status
    0  passed: every step ran and every expectation held
    1  failed: the behaviour did not work; the step, what was expected and what was seen are printed
    2  setup problem: Python's playwright package, its Chromium browser, a program the app needs, or the app itself
       was not available; nothing about the behaviour was decided, and the message says what to install or start
    3  the check script crashed outside its steps: the check itself needs fixing

Needs Python 3.8+ with Playwright:  python -m pip install playwright   then   python -m playwright install chromium
Each run writes result.json and a screenshot to <checks folder>/results/<check name>/ (git ignores that folder),
uses a fresh browser profile, and deletes its temporary copies, so one run cannot affect the next.

Writing a check: run(title, steps) calls steps(c) with a Check c that offers
    c.file("index.html")                 URL of a page opened straight from the project folder (file://)
    c.serve(".")                         serve a project folder at http://127.0.0.1:<port>/ and return that URL
    c.start(command, url, env=None, port=None, isolated=True, timeout=30)
                                         start the app's own server and wait until url answers. "{port}" in command,
                                         url and env becomes a free port (or the given port). isolated=True runs the app
                                         from a temporary copy of the project, c.app_dir, so data it saves never
                                         reaches the real files and every run starts from the same data.
    c.new_page(width=1280, height=800, **options)   a fresh browser tab with no cookies or saved data
    with c.step("what the person does"): one step, named in the person's words
    c.note(what, value)                  record and print a value seen along the way
    c.expect(what, observed, expected, ok=None)
                                         decide one observation: it holds when observed == expected, or when ok is
                                         true if ok is given (then expected only describes the rule, for the report)
    c.read_text(path), c.read_json(path) a file the app wrote, relative to c.app_dir (None if it does not exist)
"""
import argparse
import contextlib
import functools
import http.server
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
import traceback
import urllib.error
import urllib.request
from pathlib import Path

PASSED, FAILED, SETUP, CHECK_ERROR = 0, 1, 2, 3
VERDICT = {PASSED: "PASS", FAILED: "FAIL", SETUP: "SETUP PROBLEM", CHECK_ERROR: "CHECK ERROR"}
NOT_COPIED = {".git", "node_modules", "__pycache__"}


class Failed(Exception):
    """The behaviour did not do what the person expects."""

    def __init__(self, what, expected, observed):
        super().__init__(f"{what}: expected {expected!r}, observed {observed!r}")
        self.what, self.expected, self.observed = what, expected, observed


class SetupProblem(Exception):
    """Something the check needs is missing. Nothing about the behaviour was decided."""

    def __init__(self, problem, fix):
        super().__init__(problem)
        self.problem, self.fix = problem, fix


class _QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


class Check:
    def __init__(self, project, browser, tmp, timeout_ms, leave_out):
        self.project = self.app_dir = project
        self.steps, self.observations, self.page_errors = [], [], []
        self.page = None
        self._browser, self._tmp, self._timeout_ms, self._leave_out = browser, tmp, timeout_ms, leave_out
        self._step = None
        self._closers = []
        self.links = []

    # ------------------------------------------------------------------ where the app runs
    def file(self, path="index.html"):
        target = self.app_dir / path
        if not target.exists():
            raise SetupProblem(f"{path} was not found in {self.app_dir}",
                               "run the check from inside the project, or pass --project <project folder>")
        return target.resolve().as_uri()

    def serve(self, folder="."):
        root = self.app_dir / folder
        if not root.is_dir():
            raise SetupProblem(f"folder {folder} was not found in {self.app_dir}",
                               "run the check from inside the project, or pass --project <project folder>")
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(_QuietHandler, directory=str(root)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self._closers.append(lambda: (server.shutdown(), server.server_close()))
        return f"http://127.0.0.1:{server.server_address[1]}/"

    def start(self, command, url, env=None, port=None, isolated=True, timeout=30):
        if isolated and self.app_dir == self.project:
            self.app_dir = _copy_project(self.project, self._tmp / "app", self._leave_out, self.links)
        if port is None:
            port = _free_port()
        elif _port_in_use(port):
            raise SetupProblem(f"port {port} is already in use, perhaps by a copy of the app that is still running",
                               "close that program (or the terminal running the app) and run the check again")
        fill = lambda s: str(s).replace("{port}", str(port))  # noqa: E731
        command, url = [fill(x) for x in command], fill(url)
        exe = shutil.which(command[0])
        if not exe:
            raise SetupProblem(f"the app needs '{command[0]}', which was not found on this computer",
                               f"install {command[0]} (or open a new terminal after installing it) and run the check again")
        log_path = self._tmp / "app-output.txt"
        log = open(log_path, "w", encoding="utf-8", errors="replace")
        self._closers.append(log.close)
        proc = subprocess.Popen([exe, *command[1:]], cwd=self.app_dir, stdin=subprocess.DEVNULL, stdout=log,
                                stderr=subprocess.STDOUT, env={**os.environ, **{k: fill(v) for k, v in (env or {}).items()}},
                                creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0),
                                start_new_session=os.name != "nt")
        self._closers.append(lambda: _stop(proc))
        deadline = time.time() + timeout
        while True:
            if proc.poll() is not None:
                raise SetupProblem(f"the app stopped while starting ('{' '.join(command)}' exited with code "
                                   f"{proc.returncode}). Its last output:\n{_tail(log_path)}",
                                   f"run '{' '.join(command)}' in the project folder to see why it does not start")
            try:
                urllib.request.urlopen(url, timeout=2).close()
                return url
            except urllib.error.HTTPError:
                return url                      # it answered, even if not with 200
            except (urllib.error.URLError, OSError):
                pass
            if time.time() > deadline:
                raise SetupProblem(f"the app did not answer at {url} within {timeout} s. Its last output:\n{_tail(log_path)}",
                                   f"check that '{' '.join(command)}' starts the app and that it listens on that address")
            time.sleep(0.3)

    # ------------------------------------------------------------------ browsing and deciding
    def new_page(self, width=1280, height=800, **options):
        context = self._browser.new_context(viewport={"width": width, "height": height}, **options)
        context.set_default_timeout(self._timeout_ms)
        self._closers.append(context.close)
        self.page = context.new_page()
        self.page.on("pageerror", lambda err: self.page_errors.append(str(err)))
        return self.page

    @contextlib.contextmanager
    def step(self, name):
        self._step = {"n": len(self.steps) + 1, "step": name, "status": "running"}
        self.steps.append(self._step)
        print(f"  {self._step['n']}. {name}", flush=True)
        try:
            yield
        except (Failed, SetupProblem):
            self._step["status"] = "failed"
            raise
        except Exception as err:                # the action could not be done or the result could not be read
            self._step["status"] = "failed"
            raise Failed("this step could not be done", "the step to complete", _first_line(err)) from err
        self._step["status"] = "ok"

    def note(self, what, value):
        self.observations.append({"step": self._step and self._step["n"], "what": what, "observed": value})
        print(f"       {what}: {value!r}", flush=True)

    def expect(self, what, observed, expected=None, ok=None):
        held = (observed == expected) if ok is None else bool(ok)
        self.observations.append({"step": self._step and self._step["n"], "what": what, "observed": observed,
                                  "expected": expected, "ok": held})
        print(f"       {what}: {observed!r} (expected {expected!r}) {'ok' if held else 'NOT MET'}", flush=True)
        if not held:
            raise Failed(what, expected, observed)

    def read_text(self, path):
        target = self.app_dir / path
        return target.read_text(encoding="utf-8") if target.exists() else None

    def read_json(self, path):
        text = self.read_text(path)
        return None if text is None else json.loads(text)

    # ------------------------------------------------------------------ internal
    def _screenshot(self, path):
        try:
            if self.page and not self.page.is_closed():
                self.page.screenshot(path=str(path))
                return path
        except Exception:
            pass
        return None

    def _close(self):
        for close in reversed(self._closers):
            try:
                close()
            except Exception:
                pass


def run(title, steps, project="..", timeout_ms=10_000):
    """Run steps(c) in Chromium, print the outcome and exit with the status described at the top of this file.
    project is the project folder relative to the check file (default: the folder above checks/)."""
    for stream in (sys.stdout, sys.stderr):
        with contextlib.suppress(Exception):
            stream.reconfigure(errors="replace")
    here = Path(sys.argv[0]).resolve().parent
    name = Path(sys.argv[0]).stem
    ap = argparse.ArgumentParser(description=f"Check: {title}")
    ap.add_argument("--project", help="the project folder to check (default: the project this check is in)")
    ap.add_argument("--revision", help="check this git revision of the project, unpacked into a temporary folder")
    ap.add_argument("--show", action="store_true", help="watch the check in a visible, slowed-down browser window")
    ap.add_argument("--json", action="store_true", help="also print the result as one JSON line")
    args = ap.parse_args()
    project_dir = Path(args.project).resolve() if args.project else (here / project).resolve()
    results = here / "results" / name
    _fresh_results(here / "results", results)
    tmp = Path(tempfile.mkdtemp(prefix="replaykit-"))
    out = {"check": title, "file": f"{here.name}/{name}.py", "project": str(project_dir), "revision": args.revision}
    print(f"Check: {title}" + (f"  [revision {args.revision}]" if args.revision else ""), flush=True)
    c, links, pw = None, [], None
    try:
        if args.revision:
            project_dir = _unpack_revision(project_dir, args.revision, tmp / "revision", links)
        if not project_dir.is_dir():
            raise SetupProblem(f"project folder {project_dir} does not exist", "pass --project <project folder>")
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            raise SetupProblem(f"the Python package 'playwright' is not installed for this Python ({sys.executable})",
                               "python -m pip install playwright   then   python -m playwright install chromium") from None
        try:
            pw = sync_playwright().start()
        except Exception as err:
            raise SetupProblem(f"Playwright could not start: {_first_line(err)}",
                               "python -m pip install --upgrade playwright   then   python -m playwright install chromium") from None
        browser = _launch(pw, args.show)
        c = Check(project_dir, browser, tmp, timeout_ms, leave_out=[here])
        c.links = links
        try:
            steps(c)
            out["screenshot"] = c._screenshot(results / "passed.png")
        except BaseException:
            out["screenshot"] = c._screenshot(results / "failed.png")
            raise
        finally:
            c._close()
            browser.close()
        code = PASSED
        print(f"PASS: {title} ({len(c.steps)} steps)")
    except Failed as f:
        code = FAILED
        step = next((s for s in reversed(c.steps) if s["status"] == "failed"), None) if c else None
        out.update(what=f.what, expected=f.expected, observed=f.observed, failed_step=step)
        where = f'step {step["n"]}, "{step["step"]}"' if step else "an expectation outside the steps"
        print(f"FAIL at {where}\n  checking: {f.what}\n  expected: {f.expected!r}\n  observed: {f.observed!r}")
        if c and c.page_errors:
            print("  errors in the page: " + " | ".join(e.splitlines()[0] for e in c.page_errors[:3]))
    except SetupProblem as s:
        code = SETUP
        out.update(problem=s.problem, fix=s.fix)
        print(f"SETUP PROBLEM (the behaviour was not checked): {s.problem}\n  To fix: {s.fix}")
    except Exception as err:
        code = CHECK_ERROR
        out.update(error=_first_line(err), traceback=traceback.format_exc()[-1500:])
        print(f"CHECK ERROR: the check script itself crashed outside its steps: {_first_line(err)}\n"
              f"{traceback.format_exc()[-800:]}")
    finally:
        if pw:
            with contextlib.suppress(Exception):
                pw.stop()
        _remove_tree(tmp, links)
    if c:
        out.update(steps=c.steps, observations=c.observations, page_errors=c.page_errors[:5])
    if out.get("screenshot"):
        out["screenshot"] = _shown(out["screenshot"])
        print(f"  screenshot: {out['screenshot']}")
    out.update(status=VERDICT[code], exit=code)
    (results / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    print(f"Result: {VERDICT[code]} (exit status {code})")
    if args.json:
        print(json.dumps(out, ensure_ascii=False, default=str))
    sys.exit(code)


# ---------------------------------------------------------------------- helpers
def _launch(pw, show):
    try:
        return pw.chromium.launch(headless=not show, slow_mo=300 if show else 0)
    except Exception as err:
        if "Executable doesn't exist" in str(err) or "playwright install" in str(err):
            raise SetupProblem("Playwright's Chromium browser is not installed for this Python",
                               "python -m playwright install chromium") from None
        raise SetupProblem(f"Chromium could not start: {_first_line(err)}",
                           "python -m playwright install chromium, then run the check again") from None


def _unpack_revision(project, rev, dest, links):
    git = shutil.which("git")
    if not git:
        raise SetupProblem("--revision needs Git, which was not found on this computer",
                           "install Git, or unpack that version yourself and pass --project <folder>")
    top = subprocess.run([git, "-C", str(project), "rev-parse", "--show-toplevel"], capture_output=True, text=True)
    if top.returncode:
        raise SetupProblem(f"{project} is not inside a git repository", "pass --project <folder with that version>")
    rel = Path(os.path.relpath(os.path.realpath(project), os.path.realpath(top.stdout.strip()))).as_posix()
    spec = rev if rel == "." else f"{rev}:{rel}"
    tar = subprocess.run([git, "-C", str(project), "archive", "--format=tar", spec], capture_output=True)
    if tar.returncode:
        raise SetupProblem(f"git has no revision {rev!r} of this project: "
                           f"{tar.stderr.decode(errors='replace').strip()[:200]}", "list revisions with: git log --oneline")
    dest.mkdir(parents=True)
    with tarfile.open(fileobj=io.BytesIO(tar.stdout)) as archive:
        archive.extractall(dest, **({"filter": "data"} if hasattr(tarfile, "data_filter") else {}))
    _link_modules(project, dest, links)
    return dest


def _copy_project(src, dst, leave_out, links):
    skip = {Path(p).resolve() for p in leave_out}
    shutil.copytree(src, dst, ignore=lambda folder, names: [
        n for n in names if n in NOT_COPIED or (Path(folder) / n).resolve() in skip])
    _link_modules(src, dst, links)
    return dst


def _link_modules(src, dst, links):
    """A copy of a Node project still needs its installed packages: link node_modules instead of copying it."""
    modules, target = Path(src) / "node_modules", Path(dst) / "node_modules"
    if not modules.is_dir() or target.exists():
        return
    try:
        if os.name == "nt":
            import _winapi
            _winapi.CreateJunction(str(modules.resolve()), str(target))
        else:
            os.symlink(modules.resolve(), target, target_is_directory=True)
        links.append(target)
    except OSError:
        shutil.copytree(modules, target, symlinks=True)


def _remove_tree(tmp, links):
    for link in links:                          # unlink first, so removing the copy never touches the real packages
        with contextlib.suppress(OSError):
            os.rmdir(link) if os.name == "nt" else os.unlink(link)
    for _ in range(5):                          # a stopped app may hold files for a moment on Windows
        shutil.rmtree(tmp, ignore_errors=True)
        if not tmp.exists():
            return
        time.sleep(0.5)


def _stop(proc):
    if proc.poll() is None:
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(proc.pid)], capture_output=True)
        else:
            with contextlib.suppress(OSError):
                os.killpg(proc.pid, 15)
    with contextlib.suppress(Exception):
        proc.wait(10)


def _free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def _port_in_use(port):
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", int(port))) == 0


def _fresh_results(root, results):
    results.mkdir(parents=True, exist_ok=True)
    ignore = root / ".gitignore"
    if not ignore.exists():
        ignore.write_text("# written by replaykit: check results are not part of the project\n*\n", encoding="utf-8")
    for old in ("passed.png", "failed.png", "result.json"):
        with contextlib.suppress(OSError):
            (results / old).unlink()


def _tail(path, lines=12):
    with contextlib.suppress(OSError):
        return "\n".join(Path(path).read_text(encoding="utf-8", errors="replace").splitlines()[-lines:]) or "(no output)"
    return "(no output)"


def _first_line(err):
    text = str(err).strip() or type(err).__name__
    return f"{type(err).__name__}: {text.splitlines()[0][:300]}"


def _shown(path):
    with contextlib.suppress(ValueError):
        return os.path.relpath(path)
    return str(path)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="replaykit: helper for browser checks. Run a check file, not this one.")
    parser.add_argument("--install-into", metavar="FOLDER", help="copy replaykit.py into FOLDER (created if needed)")
    a = parser.parse_args()
    if a.install_into:
        folder = Path(a.install_into)
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(__file__, folder / "replaykit.py")
        ignore = folder / ".gitignore"
        if not ignore.exists():
            ignore.write_text("# check results and Python's cache are not part of the project\nresults/\n__pycache__/\n",
                              encoding="utf-8")
        print(f"replaykit.py copied into {folder.resolve()}")
    else:
        print(__doc__)
