"""Run one fresh, headless Claude Code session and record timestamped evidence.

Usage:
  python tools/run_trial.py --cwd <disposable project> --out <evidence dir> --prompt-file <file>
  python tools/run_trial.py --cwd <dir> --out <dir> --prompt "text" [--probe]

--probe sends a trivial prompt with --max-turns 1 and only records the init event
(used to check discovery before install / after removal).

Writes into --out:
  stream.jsonl   every event from `claude -p --output-format stream-json`, each wrapped as
                 {"t": seconds_since_start, "event": {...}}
  summary.json   model, version, discovery/activation signals, tool timeline, timings, denials
  final.md       the session's final answer text
"""
import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

SENTINEL = "Decide at entry"  # a heading that exists only in craftpilot/SKILL.md

ALLOWED = [
    "Bash(python *)", "Bash(python3 *)", "Bash(py *)", "Bash(node *)",
    "PowerShell(python *)", "PowerShell(py *)", "PowerShell(node *)",
]
DISALLOWED = ["mcp__claude_ai_Gmail", "mcp__claude_ai_Higgsfield"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cwd", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--prompt")
    ap.add_argument("--prompt-file")
    ap.add_argument("--probe", action="store_true")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--resummarize", action="store_true",
                    help="rebuild summary.json from an existing stream.jsonl in --out")
    a = ap.parse_args()
    if a.resummarize:
        out = Path(a.out)
        evs = [(r["t"], r["event"], json.dumps(r["event"], ensure_ascii=False))
               for r in map(json.loads, open(out / "stream.jsonl", encoding="utf-8"))]
        old = json.loads((out / "summary.json").read_text(encoding="utf-8"))
        new = summarize(evs)
        for k in ("prompt", "cwd", "started", "wall_seconds", "exit_code", "stderr_tail"):
            new[k] = old.get(k)
        (out / "summary.json").write_text(json.dumps(new, indent=2, ensure_ascii=False), encoding="utf-8")
        print("first_deliverable_write_t", new["first_deliverable_write_t"])
        return

    prompt = a.prompt if a.prompt is not None else Path(a.prompt_file).read_text(encoding="utf-8").strip()
    if a.probe:
        prompt = prompt or "Reply with exactly: OK"
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    exe = shutil.which("claude")
    if not exe:
        sys.exit("claude CLI not found on PATH")

    cmd = [exe, "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--permission-mode", "acceptEdits"]
    if a.probe:
        cmd += ["--max-turns", "1"]
    cmd += ["--disallowedTools", *DISALLOWED, "--allowedTools", *ALLOWED]

    t0 = time.monotonic()
    started = time.strftime("%Y-%m-%dT%H:%M:%S%z")
    events = []
    with open(out / "stream.jsonl", "w", encoding="utf-8") as f:
        p = subprocess.Popen(cmd, cwd=a.cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                             stdin=subprocess.DEVNULL, encoding="utf-8", errors="replace")
        try:
            for line in p.stdout:
                t = round(time.monotonic() - t0, 2)
                line = line.strip()
                if not line:
                    continue
                try:
                    ev = json.loads(line)
                except json.JSONDecodeError:
                    ev = {"type": "raw", "text": line}
                events.append((t, ev, line))
                f.write(json.dumps({"t": t, "event": ev}, ensure_ascii=False) + "\n")
                f.flush()
            p.wait(timeout=a.timeout)
        except subprocess.TimeoutExpired:
            p.kill()
        stderr = p.stderr.read()
    total = round(time.monotonic() - t0, 2)

    s = summarize(events)
    s.update({"prompt": prompt, "cwd": a.cwd, "started": started, "wall_seconds": total,
              "exit_code": p.returncode, "stderr_tail": stderr[-2000:]})
    (out / "summary.json").write_text(json.dumps(s, indent=2, ensure_ascii=False), encoding="utf-8")
    (out / "final.md").write_text(s.get("final_text") or "", encoding="utf-8")
    brief = {k: s.get(k) for k in ("model", "craftpilot_discovered", "craftpilot_skill_calls",
                                   "craftpilot_content_seen", "first_deliverable_write_t",
                                   "wall_seconds", "num_turns", "permission_denials")}
    print(json.dumps(brief, indent=2, ensure_ascii=False))


def summarize(events):
    s = {"timeline": [], "craftpilot_skill_calls": [], "skill_calls": [],
         "craftpilot_content_seen": [], "writes": [], "tool_counts": {}}
    for t, ev, raw in events:
        typ = ev.get("type")
        if typ == "system" and ev.get("subtype") == "init":
            s["model"] = ev.get("model")
            s["claude_code_version"] = ev.get("claude_code_version")
            s["permission_mode"] = ev.get("permissionMode")
            s["skills_listed"] = ev.get("skills")
            s["craftpilot_discovered"] = "craftpilot" in (ev.get("skills") or [])
            s["tools_available"] = [x for x in ev.get("tools", []) if not x.startswith("mcp__")]
            s["mcp_tool_count"] = sum(1 for x in ev.get("tools", []) if x.startswith("mcp__"))
            continue
        if typ != "system" and SENTINEL in raw:
            s["craftpilot_content_seen"].append({"t": t, "type": typ})
        if typ == "assistant":
            for c in ev.get("message", {}).get("content", []):
                if c.get("type") != "tool_use":
                    continue
                name, inp = c.get("name"), c.get("input", {})
                s["tool_counts"][name] = s["tool_counts"].get(name, 0) + 1
                short = {k: (str(v)[:160]) for k, v in inp.items() if k in
                         ("skill", "file_path", "command", "pattern", "url", "query", "args", "description")}
                s["timeline"].append({"t": t, "tool": name, "input": short})
                if name == "Skill":
                    s["skill_calls"].append({"t": t, "skill": inp.get("skill")})
                    if inp.get("skill") == "craftpilot":
                        s["craftpilot_skill_calls"].append(t)
                if name in ("Write", "Edit") and inp.get("file_path"):
                    s["writes"].append({"t": t, "file": inp["file_path"], "id": c.get("id")})
        if typ == "result":
            s["final_text"] = ev.get("result")
            s["duration_ms"] = ev.get("duration_ms")
            s["num_turns"] = ev.get("num_turns")
            s["is_error"] = ev.get("is_error")
            s["permission_denials"] = ev.get("permission_denials")
            s["notional_cost_usd"] = ev.get("total_cost_usd")
            s["result_t"] = t
    denied = {d.get("tool_use_id") for d in (s.get("permission_denials") or [])}
    deliverables = [w for w in s["writes"] if w["id"] not in denied
                    and "/.claude/" not in w["file"].replace("\\", "/")]
    s["first_deliverable_write_t"] = deliverables[0]["t"] if deliverables else None
    return s


if __name__ == "__main__":
    main()
