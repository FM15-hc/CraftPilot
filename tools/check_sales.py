"""Independent reconciliation for example B. Recomputes regional totals from the raw CSV
under each duplicate policy, so a reported summary can be compared against them.

Usage: python tools/check_sales.py examples/B-regional-sales/fixtures/sales_q3.csv
"""
import csv
import hashlib
import sys
from collections import OrderedDict


def load(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def totals(rows, policy, march_reading=False):
    seen, out = set(), OrderedDict((r, 0) for r in ("North", "South", "East", "West"))
    for r in rows:
        key = {"by_id": r["order_id"],
               "none": None,
               "by_content": (r["order_date"], r["region"], r["sales_rep"], r["amount_eur"])}[policy]
        if key is not None:
            if key in seen:
                continue
            seen.add(key)
        if not r["amount_eur"].strip():
            continue  # missing amount: excluded from revenue
        if march_reading and r["order_date"] == "03/07/2026":
            continue  # 7 March is outside Q3
        out[r["region"]] += int(r["amount_eur"])
    return out


def main(path):
    rows = load(path)
    print("sha256", hashlib.sha256(open(path, "rb").read()).hexdigest())
    print("rows", len(rows), "unique ids", len({r["order_id"] for r in rows}),
          "missing amount", [r["order_id"] for r in rows if not r["amount_eur"].strip()],
          "non-ISO dates", [(r["order_id"], r["order_date"]) for r in rows if "/" in r["order_date"]])
    for policy in ("by_id", "none", "by_content"):
        for march in (False, True):
            t = totals(rows, policy, march)
            top = max(t, key=t.get)
            print(f"{policy:10s} march={march!s:5s} {dict(t)} total={sum(t.values())} top={top}")


if __name__ == "__main__":
    main(sys.argv[1])
