"""Install or remove the experimental /craftpilot-verify add-on in one Claude Code project.

    python tools\\verify_addon.py install "C:\\path\\to\\your project"
    python tools\\verify_addon.py remove  "C:\\path\\to\\your project"
    python tools\\verify_addon.py status  "C:\\path\\to\\your project"

The add-on is the folder skill/craftpilot-verify next to this tool. It is installed as
<project>\\.claude\\skills\\craftpilot-verify, and only the person's own "/craftpilot-verify ..." loads it.

install  copies the add-on when it is absent. When an identical copy is already there it changes nothing.
         When the installed copy differs (edited, files added or missing) it changes nothing and says which files
         differ, so local changes survive.
remove   deletes the installed add-on when it is identical to this version. An edited copy is left in place, with
         the command to delete it yourself. Nothing outside .claude\\skills\\craftpilot-verify is touched, so checks
         the add-on generated (for example in <project>\\checks) stay and keep working.
status   says whether the add-on is absent, installed and identical, or installed with local changes.

Exit status: 0 done, or nothing to do; 1 left unchanged because the installed copy has local changes (or the
target is not a plain folder); 2 usage problem (project folder or add-on source not found).
Needs only Python 3.8+.
"""
import argparse
import os
import shutil
import stat
import sys
from pathlib import Path

NAME = "craftpilot-verify"
SOURCE = Path(__file__).resolve().parent.parent / "skill" / NAME
GENERATED = {"__pycache__"}            # folders Python may create next to the add-on; never counted as local changes
DONE, KEPT, USAGE = 0, 1, 2


def say(text=""):
    print(text, flush=True)


def files(folder):
    """Relative path -> bytes for every file under folder, ignoring generated caches."""
    out = {}
    for p in sorted(folder.rglob("*")):
        rel = p.relative_to(folder)
        if p.is_file() and not (set(rel.parts) & GENERATED) and p.suffix != ".pyc":
            out[rel.as_posix()] = p.read_bytes()
    return out


def is_plain_folder(path):
    """A real folder, not a file, link or junction (a link could point at someone else's files)."""
    try:
        st = os.lstat(path)
    except FileNotFoundError:
        return False
    reparse = getattr(st, "st_file_attributes", 0) & getattr(stat, "FILE_ATTRIBUTE_REPARSE_POINT", 0)
    return stat.S_ISDIR(st.st_mode) and not reparse and not os.path.islink(path)


def differences(source, target):
    want, have = files(source), files(target)
    return ([f"{rel} (changed)" for rel in want if rel in have and have[rel] != want[rel]]
            + [f"{rel} (missing)" for rel in want if rel not in have]
            + [f"{rel} (added)" for rel in have if rel not in want])


def target_of(project):
    return project / ".claude" / "skills" / NAME


def check_inputs(project):
    if not (SOURCE / "SKILL.md").is_file():
        say(f"Cannot find the add-on next to this tool: {SOURCE}")
        say("Run this tool from a complete CraftPilot folder.")
        return USAGE
    if not project.is_dir():
        say(f"Project folder not found: {project}")
        say("Give the folder you open in Claude Code, in quotes if it contains spaces.")
        return USAGE
    return None


def install(project):
    target = target_of(project)
    if os.path.lexists(target):
        if not is_plain_folder(target):
            say(f"Left unchanged: {target} exists but is not a plain folder (a file, link or junction).")
            say("Move it out of .claude\\skills yourself, then run install again.")
            return KEPT
        diff = differences(SOURCE, target)
        if not diff:
            say(f"Already installed and identical: {target}")
            say("Nothing was changed.")
            return DONE
        say(f"Left unchanged: the installed add-on at {target} differs from this version:")
        for d in diff:
            say(f"  {d}")
        say("Your copy was not modified. To replace it with this version, first move your copy out of")
        say(".claude\\skills (keep it if you need your changes), for example:")
        say(f'  Move-Item -LiteralPath "{target}" -Destination "{target.parent.parent / (NAME + ".mine")}"')
        say("then run install again.")
        return KEPT
    target.parent.mkdir(parents=True, exist_ok=True)
    staging = target.parent / f".{NAME}.installing-{os.getpid()}"
    if staging.exists():
        shutil.rmtree(staging)
    for rel, data in files(SOURCE).items():
        (staging / rel).parent.mkdir(parents=True, exist_ok=True)
        (staging / rel).write_bytes(data)
    staging.rename(target)                       # appears complete or not at all
    say(f"Installed {NAME} ({len(files(target))} files) into {target}")
    say("Next: open Claude Code in this project and type /craftpilot-verify followed by the interaction to check,")
    say("in your own words.")
    return DONE


def remove(project):
    target = target_of(project)
    if not os.path.lexists(target):
        say(f"Not installed in {project}; nothing to remove.")
        return DONE
    if not is_plain_folder(target):
        say(f"Left unchanged: {target} is not a plain folder (a file, link or junction). Remove it yourself if needed.")
        return KEPT
    diff = differences(SOURCE, target)
    if diff:
        say(f"Not removed: the installed add-on at {target} has local changes:")
        for d in diff:
            say(f"  {d}")
        say("It was left exactly as it is. To delete it anyway, including those changes:")
        say(f'  Remove-Item -Recurse -Force -LiteralPath "{target}"')
        return KEPT
    shutil.rmtree(target)
    say(f"Removed {target}")
    say("Checks the add-on generated in this project (for example in the checks folder) were not touched;")
    say("they keep working without the add-on.")
    return DONE


def status(project):
    target = target_of(project)
    if not os.path.lexists(target):
        say(f"Not installed in {project}.")
    elif not is_plain_folder(target):
        say(f"Something that is not a plain folder is at {target}.")
    else:
        diff = differences(SOURCE, target)
        say(f"Installed with local changes at {target}:" if diff else f"Installed and identical to this version: {target}")
        for d in diff:
            say(f"  {d}")
    return DONE


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except AttributeError:
            pass
    ap = argparse.ArgumentParser(description="Install or remove the experimental /craftpilot-verify add-on.")
    ap.add_argument("action", choices=["install", "remove", "status"])
    ap.add_argument("project", help="the project folder you open in Claude Code")
    a = ap.parse_args(argv)
    given = a.project
    if os.name == "nt":
        # Windows PowerShell 5.1 passes "C:\My Game\" (a trailing backslash) as C:\My Game" because \" escapes the
        # closing quote. A Windows path cannot contain ", so a trailing one is that artefact.
        given = given.rstrip('"')
    project = Path(given).expanduser().resolve()
    bad = check_inputs(project)
    if bad is not None:
        return bad
    return {"install": install, "remove": remove, "status": status}[a.action](project)


if __name__ == "__main__":
    sys.exit(main())
