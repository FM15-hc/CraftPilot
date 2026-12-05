"""Mechanical quote check for example C.

Finds every quoted passage of 4+ words in an output file, finds the record ID (OH-nn)
cited nearest after it, and checks that the passage appears verbatim in that record's
NARRATOR lines (not the interviewer's lines and not the interviewer's note).
A passage containing an ellipsis ([...] or ...) is checked as ordered fragments.

Usage: python tools/check_quotes.py <fixture oral_histories.md> <output.md> [more outputs]
Exit code 1 if any quote fails.
"""
import re
import sys

QUOTE_RE = re.compile(r"[“\"]([^“”\"\n]+?)[”\"]")  # pair every quote; short ones filtered later
ID_RE = re.compile(r"OH-\d\d")


def norm(s):
    s = s.replace("’", "'").replace("‘", "'").replace("–", "-")
    s = s.replace("—", "--").replace("…", "...")
    s = re.sub(r"\s*--\s*", " -- ", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def load_records(path):
    text = open(path, encoding="utf-8").read()
    recs = {}
    for block in re.split(r"^## ", text, flags=re.M)[1:]:
        rid = block.split()[0]
        m = re.search(r"Narrator: ([^(]+)\(", block)
        narrator = m.group(1).strip() if m else ""
        lines = [ln.split(":", 1)[1] for ln in block.splitlines()
                 if ln.upper().startswith(narrator.upper() + ":")]
        recs[rid] = {"narrator": narrator, "said": norm(" ".join(lines))}
    return recs


def check(recs, out_path):
    text = open(out_path, encoding="utf-8").read()
    results = []
    for m in QUOTE_RE.finditer(text):
        q = m.group(1).strip().strip(",.")
        if len(q.split()) < 4:
            continue
        after = text[m.end(): m.end() + 250]
        before = text[max(0, m.start() - 250): m.start()]
        ids = ID_RE.findall(after) or ID_RE.findall(before)[-1:]
        rid = ids[0] if ids else None
        frags = [norm(f).strip(" .,") for f in re.split(r"\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…", q) if f.strip(" .,")]
        ok, pos = bool(rid in recs), 0
        if ok:
            said = recs[rid]["said"]
            for fr in frags:
                i = said.find(fr, pos)
                if i < 0:
                    ok = False
                    break
                pos = i + len(fr)
        # where else does it occur? (helps diagnose misattribution)
        elsewhere = [r for r, v in recs.items() if all(f in v["said"] for f in frags)]
        results.append({"quote": q, "cited": rid, "ok": ok, "found_in": elsewhere})
    return results


def main():
    recs = load_records(sys.argv[1])
    bad = 0
    for out in sys.argv[2:]:
        print(f"== {out}")
        res = check(recs, out)
        for r in res:
            mark = "PASS" if r["ok"] else "FAIL"
            bad += not r["ok"]
            print(f"{mark} [{r['cited']}] \"{r['quote'][:90]}\"  verbatim-in={r['found_in']}")
        print(f"{len(res)} quotes checked, {sum(not r['ok'] for r in res)} failed")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
