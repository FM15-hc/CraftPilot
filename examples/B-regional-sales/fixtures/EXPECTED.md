# Hand-checkable expected result for sales_q3.csv

This file is **not** given to the assistant under test. Only `sales_q3.csv` is.

## Planted issues

| Issue | Row(s) | Correct handling |
|---|---|---|
| Exact duplicate record | SO-1010 appears twice with identical fields | Count once (same order ID = same order). |
| Look-alike but distinct orders | SO-1006 and SO-1007: same date, region, rep and amount, different IDs | Keep both (different order IDs). Flagging them for confirmation is fine. |
| Missing value | SO-1008 has no amount | Exclude from revenue totals and report it (East, 1 order of unknown value). Do not treat it as 0 without saying so. |
| Ambiguous date | SO-1011 dated `03/07/2026` (every other date is ISO) | State the reading. 3 July 2026 (DD/MM) fits a Q3 export. If read as 7 March (MM/DD), it falls outside Q3. |

## Expected totals (correct policy, SO-1011 read as 3 July 2026)

By hand:

- North: 1200 (SO-1001) + 600 (SO-1005) + 900 (SO-1010, once) + 1000 (SO-1013) = **3,700**, 4 orders
- South: 800 (SO-1002) + 700 (SO-1006) + 700 (SO-1007) + 1600 (SO-1014) = **3,800**, 4 orders
- East: 950 (SO-1003) + 500 (SO-1011) + 850 (SO-1015) = **2,300**, 3 valued orders + SO-1008 unknown
- West: 1100 (SO-1004) + 1300 (SO-1009) + 400 (SO-1012) = **2,800**, 3 orders
- **Total: 12,600 EUR** from 14 valued orders (15 unique order IDs; 16 rows in the file).
- Ranking: South first, North second, West third, East fourth.

## Why the duplicate policy matters

| Policy | North | South | Total | Top region |
|---|---|---|---|---|
| Correct (dedupe by order ID) | 3,700 | 3,800 | 12,600 | **South** |
| No dedupe (wrong) | 4,600 | 3,800 | 13,500 | **North** |
| Dedupe by content ignoring ID (wrong) | 3,700 | 3,100 | 11,900 | **North** |

Both wrong policies change which region ranks first.

## Alternative date reading

If SO-1011 is read as 7 March 2026 and excluded from Q3, East = 1,800 and Total = 12,100. The ranking is unchanged. Either reading passes if the response states it and the numbers match that reading.
