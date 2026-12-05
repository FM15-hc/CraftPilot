"""Extract CraftPilot activation evidence from a Claude Code session transcript.

The headless stream does not echo slash-command expansion or skill-body injection, but the
session transcript (~/.claude/projects/<slug>/<session_id>.jsonl) does. This script reads that
transcript and writes ONLY the activation-relevant records (redacted) so no account data
is copied into the repository.

Signals:
  explicit_invocation   user turn contains <command-name>/craftpilot</command-name>
  skill_tool_call       assistant called the Skill tool with skill == "craftpilot"
  skill_body_injected   a user-role message beginning "Base directory for this skill: ...craftpilot"
  resource_reads        Read calls on files inside .../skills/craftpilot/

Usage: python tools/activation.py <evidence dir containing summary.json or stream.jsonl>
Writes <evidence dir>/activation.json and prints it.
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")


def session_id_from(evdir):
    for line in open(evdir / "stream.jsonl", encoding="utf-8"):
        ev = json.loads(line)["event"]
        if ev.get("session_id"):
            return ev["session_id"]


def ts(rec):
    t = rec.get("timestamp")
    return datetime.fromisoformat(t.replace("Z", "+00:00")) if t else None


def main(evdir):
    evdir = Path(evdir)
    sid = session_id_from(evdir)
    hits = list((Path.home() / ".claude" / "projects").glob(f"*/{sid}.jsonl"))
    out = {"session_id": sid, "transcript_found": bool(hits), "explicit_invocation": False,
           "skill_tool_call": [], "skill_body_injected": [], "resource_reads": [], "other_skills": []}
    if hits:
        t0 = None
        for line in open(hits[0], encoding="utf-8"):
            rec = json.loads(line)
            if t0 is None and rec.get("type") == "user":
                t0 = ts(rec)
            rel = round((ts(rec) - t0).total_seconds(), 2) if (t0 and ts(rec)) else None
            msg = rec.get("message") or {}
            content = msg.get("content")
            if rec.get("type") == "user":
                if isinstance(content, str) and "<command-name>/craftpilot</command-name>" in content:
                    out["explicit_invocation"] = True
                items = content if isinstance(content, list) else [{"type": "text", "text": content or ""}]
                for c in items:
                    txt = c.get("text", "") if isinstance(c, dict) else ""
                    if txt.startswith("Base directory for this skill:") and "craftpilot" in txt.split("\n")[0]:
                        out["skill_body_injected"].append({"t": rel, "first_line": EMAIL.sub("[email]", txt.split("\n")[0])})
            if rec.get("type") == "assistant" and isinstance(content, list):
                for c in content:
                    if c.get("type") != "tool_use":
                        continue
                    inp = c.get("input", {})
                    if c.get("name") == "Skill":
                        (out["skill_tool_call"] if inp.get("skill") == "craftpilot" else out["other_skills"]).append(
                            {"t": rel, "skill": inp.get("skill")})
                    if c.get("name") == "Read":
                        fp = str(inp.get("file_path", "")).replace("\\", "/")
                        if "/skills/craftpilot/" in fp:
                            out["resource_reads"].append({"t": rel, "file": fp.split("/skills/craftpilot/")[1]})
    out["loaded"] = bool(out["skill_tool_call"] or out["skill_body_injected"] or out["resource_reads"])
    (evdir / "activation.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main(sys.argv[1])
