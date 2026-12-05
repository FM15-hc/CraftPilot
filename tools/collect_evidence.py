"""Copy trial evidence into the repository in a proportionate, redacted form.

- stream.jsonl: base64 image blocks are replaced by a placeholder, then gzipped.
- The Windows user name in paths is replaced with <user>.
- summary.json, activation.json and final.md are copied after redaction.

Usage: python tools/collect_evidence.py <evidence dir> <repo run dir>
"""
import getpass
import gzip
import json
import re
import sys
from pathlib import Path

USER = getpass.getuser()
USER_RE = re.compile(re.escape(USER), re.I)


def redact(text):
    return USER_RE.sub("<user>", text)


def strip_images(obj):
    if isinstance(obj, dict):
        if obj.get("type") == "image" or ("data" in obj and obj.get("type") == "base64"):
            return {"type": obj.get("type"), "omitted": "image data removed from committed evidence"}
        return {k: strip_images(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [strip_images(x) for x in obj]
    return obj


def main(src, dst):
    src, dst = Path(src), Path(dst)
    dst.mkdir(parents=True, exist_ok=True)
    stream = src / "stream.jsonl"
    if stream.exists():
        with open(stream, encoding="utf-8") as f, gzip.open(dst / "stream.jsonl.gz", "wt", encoding="utf-8") as g:
            for line in f:
                g.write(redact(json.dumps(strip_images(json.loads(line)), ensure_ascii=False)) + "\n")
    for name in ("summary.json", "activation.json", "final.md"):
        if (src / name).exists():
            (dst / name).write_text(redact((src / name).read_text(encoding="utf-8")), encoding="utf-8")
    print(dst, sorted(p.name for p in dst.iterdir()))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
