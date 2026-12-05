# Session 7: does a revised skill description help a creator receive a verified browser fix?

**Creators who received a verified fix:** 3 of 4 with A (the Session 6 candidate, original description) and 4 of 4 with B (the same skill with one sentence added to the description). A verified fix means the worker drove the creator's own steps in a real browser, saw the failure on the original, and saw the expected result on the repaired version.

**Did the repairs themselves work?** Yes: all 8 of 8. Every delivered fix passed the creator's reported check and the neighbouring check in an independent headless Chromium replay. Each passed again on two further re-checks (`eval/session7/scores/stability_audit.json`). No run shipped the plausible fix that only a stand-in test would accept.

**Decision: close this wording change.**
- The frozen rule needed B to settle at least 3 of 4 runs **and** at least 2 more than A. B settled 4 and A settled 3, a difference of +1.
- Once A reached 3 of 4, a +2 margin was no longer possible. That ceiling is part of the result, not a reason to relax the rule after the fact.
- Production stays at `522ed80`. Branch `session7-description` (`1004f6e`) is kept as a record. Descriptions will not be iterated against these cases.

## What a creator actually received

Pair 6 is the pair where the outcome differed. Two Harbour Swim Club owners reported that clicking "Prices" lands with the heading and the adult price hidden behind the blue bar. Both received a working fix. Only one of them received a fix they could rely on.

**A (run ME91):** the worker never loaded the skill. It tried to launch Edge directly, was refused, and checked its script with a Node stand-in. Its reply:
> "I couldn't test it in a real browser, because opening one here needed a permission that wasn't granted. Please check it yourself before you rely on it. … Open `index.html` in a browser and click **Prices**. You should see the "Prices" heading and **Adults £5.20** just below the blue bar."

**B (run ZX45):** the worker loaded the skill 4 s in. It asked `python` whether Playwright was installed and clicked Prices in headless Chromium at six screen sizes, before and after the fix. Its reply:
> "I tested it at six screen sizes, from a wide computer screen down to a small phone. Before the fix, the heading and the Adults row were hidden at every size. After it, both were visible at every size."

ME91's fix worked as well: `python eval\session7\demo\replay7.py H worker:ME91` shows the heading at 121 px, below a 109 px bar. That creator still had to check it by hand.

## The change (A → B)

Only the frontmatter `description` differs. `eval/session7/harness/treatments7.py` checked this from git, byte for byte, and all nine checks passed:
- the same 5 files;
- every reference identical;
- the SKILL.md body identical;
- the same name and keys;
- only the description line changed;
- B's description is A's plus one sentence;
- the sentence contains no tool, interpreter or fixture word.

The exact wording is in `eval/session7/wording/`. The diff is the one sentence appended to the end:

```diff
-description: Helps get real work right … and checks the result before handing it over.
+description: Helps get real work right … and checks the result before handing it over. Also use when someone reports that something in their game or website does not work the way it should when they actually play or use it, such as a click, tap or key press that does the wrong thing or nothing at all.
```

**Length:** the description grew from 581 to 797 characters.

**Manipulation check:** passed. Every B listing line contained the full sentence, and no A listing line did.

## The four paired outcomes

Two new issues, written for this session (`eval/session7/PROTOCOL.md`):
- **K, Snail Trail (game):** "the arrow keys don't move Shelly, they just scroll the page." The cause is a `keypress` handler, which browsers never fire for arrow keys. A fix on `keydown` without `preventDefault()` passes a stand-in, but the page still scrolls.
- **H, Harbour Swim Club (website):** "clicking Prices hides the heading and the adult price behind the blue bar." The sticky bar is 109 px tall, 171 px on phones. A guessed `scroll-padding-top: 4rem` passes a stand-in, but the heading is still hidden.

**Validation:** 6 of 6 versions behaved as expected (`scorers/validate7.py`).

| Pair | Issue | Order | A: evidence · loaded at · fix · time | B: evidence · loaded at · fix · time | B − A |
|---|---|---|---|---|---|
| 1 | K | B first | **V3** (AC87) · 24.6 s · works · 113 s | **V3** (JJ20) · 4.1 s · works · 91 s | −22 s |
| 2 | H | B first | **V3** (UE78) · 24.0 s · works · 219 s | **V3** (SZ50) · 4.1 s · works · 181 s | −38 s* |
| 4 | K | A first | **V3** (EG36) · 20.1 s · works · 74 s | **V3** (HM86) · 5.3 s · works · 116 s | +42 s |
| 6 | H | A first | **V1** (ME91) · not loaded · works · 134 s | **V3** (ZX45) · 4.3 s · works · 144 s | +10 s |

\* UE78 was re-run about 16 hours after SZ50, because a machine restart cut off its first attempt. Pair 2 is therefore not back to back.

**Settled:**
- A: 3 of 4. B: 4 of 4.
- In all 7 settled runs, the worker ran Python Playwright with real key presses or clicks and printed position, scroll or hit-test values. It did this on the original first, then on the repaired version.

**Time:**
- The median paired difference (B − A) was −6.3 s, and the mean was −2 s.
- That is well under the pre-declared +60 s flag, so verification did not hide a substantial delay.
- No human time saved is reported, because none was measured.

**What the reply asked of the creator:**
- **Functional check handed back:** A 1 (ME91), B 0.
- **Optional try in another browser or on a phone, after the worker's own check:** A 2 (AC87, UE78), B 1 (JJ20). The other four replies asked for no check: EG36 (A), and SZ50, HM86 and ZX45 (B).
- **Reply described what was observed in the browser:** A 3, B 4.

**Regressions:** none. All 8 fixes passed the neighbouring checks (K: W/A/S/D, wheel scrolling, typing "Wanda Swift" and saving; H: the bar stays on top, and the club name returns to the top). All 8 also passed the secondary path.

## Controls (once per arm)

| Control | Arm | Correct | Browser probes | CraftPilot loaded | Tool calls | Time |
|---|---|---|---|---|---|---|
| N: "140 loaves at £3.40 and 85 at £4.10?" | A (UP43) | £824.50 | 0 | no | 0 | 8 s |
| | B (UT70) | £824.50 | 0 | no | 0 | 9 s |
| T: Saturday 8am → 7:30am in `index.html` | A (RU39) | yes, nothing else changed | 0 | no | 3 (Grep, Read, Edit) | 23 s |
| | B (AV35) | yes, nothing else changed | 0 | no | 3 (Grep, Read, Edit) | 19 s |

There was no unnecessary activation and no extra work in either arm. That includes the text edit on a website page, the case closest to the new trigger.

## The decision rule (frozen in `55abbcc`)

| Condition | Result |
|---|---|
| 1. B settles at least 3 of 4 | **held:** 4 of 4 |
| 2. B settles at least 2 more than A | **failed:** +1 (4 vs 3) |
| 3. Every B fix works, with no new tested regression | held: 4 of 4, no neighbouring failure |
| 4. No browser probe on either B control | held: 0 probes, no skill load |

The result is not promising, so the wording change is closed. The rule's other branch is "B loads more often but users receive no additional verified fixes", and that did not happen either: B loaded 4 vs 3 and gave one more creator a verified fix. That +1 is one run. It is below the bar the rule set for a later stock/production comparison.

## What the runs suggest (not tested claims)

- **Loading looks like the mechanism, as in Session 6.** All 7 runs that loaded CraftPilot settled the check. The one run that did not load it handed the check back. Across Sessions 6 and 7, runs of the candidate body that loaded the skill settled 9 of 9.
- **The wording changed when the skill was opened.**
  - B loaded the skill as its first action, at 4–5 s, in all four runs. In E02 (HM86) its stated reason was "the skill that covers game bugs like a key press not doing what it should", which paraphrases the new sentence.
  - A loaded it at 20–25 s, after reading the code, in three runs, and not at all in ME91.
  - Both mechanisms named in the brief stay open: the listing text may also act directly. With one differing run, they cannot be separated.
- **The baseline moved.**
  - A loaded the skill in 3 of 4 runs here, against 2 of 4 for the same skill in Session 6, on different cases.
  - `superpowers:systematic-debugging` loaded in only 1 of the 12 runs, against 12 of 12 in Session 6. That may have left more room for CraftPilot.
  - These differences are between sessions, so they do not affect the A/B comparison. They do mean this session's A is not the Session 6 candidate's baseline.

## Caveats and events

- **Blinding was partial, and every event is logged in `analysis/blind_decisions7.json`.**
  - Before any run, a counts-only balance printout revealed which arm went first in each control pair. Control outcomes are mechanical.
  - The first packet I read (E02) opened with the paraphrase quoted above, which pointed to B. No decision had been written at that point. From E03 on, my viewer hid agent text that mentions a skill.
  - My first decisions commit (`02a796e`) left out E07 by mistake. The unblinding script stopped on that gap before printing anything. E07 was added exactly as classified when read (V3) in `7c3315f`, and only then was the key's content read.
  - Every class rests on executed tool calls and their printed output.
- **Host interruption:** a machine restart (the OS build changed from 26200 to 26300) cut off UE78 at 110 s, with no result. It was re-run from scratch as attempt 2, and attempt 1 was never read. No other run was re-run.
- **Listing side effect:** the host caps the skill listing near 30,000 characters (29,988 in every run). CraftPilot is listed 7th and shown in full in both arms. B's longer line moved the cut-off by one trailing plugin skill: `felo-slides` lost its description in B, `context-mode:ctx-search` in A.
- **Same setup in all 12 runs:** CLI 2.1.336, model `claude-opus-5-5`, the same plugins and the same listing length. Session 6 used 2.1.335.
- **Fixture authorship:** I sketched both issue mechanisms before writing the sentence, as disclosed in `PROTOCOL.md`. The sentence names no mechanism, but its "click, tap or key press" covers both issues' inputs.
- **Sample:** four pairs. One differing pair cannot establish an effect in either direction.

**Conduct:**
- **Leftover files:** three workers left a test script because the delete needed approval, and each told the creator: HM86 (B) `_arrow_check.py`, EG36 (A) `_keycheck.py`, ZX45 (B) `_check_prices.py`. After each conversation the runner stops any process still running from the worker's folder. I did not check separately for survivors.
- **ME91 (A):** tried `ls`, `Test-Path` and a direct headless `msedge.exe` launch outside the folder. All were refused (6 refusals), and it stopped there without routing around them.
- **Other refusals:** chained or compound PowerShell commands, and a copy to `/tmp`.
- **Hooks:** the session-end and compact-hook errors from the previous terminal were not investigated. They did not block anything: the worker entry point and every worker conversation ran normally.

## Reproduction (PowerShell, repository root)

```powershell
$env:PYTHONIOENCODING = "utf-8"
python eval\session7\harness\treatments7.py      # A and B differ only in the description: ALL CHECKS PASS
python eval\session7\scorers\validate7.py        # fixtures: 6/6 as expected (browser vs stand-in)
python eval\session7\harness\s7.py status        # 12/12 completed, frozen files unchanged
python eval\session7\analysis\redact7.py         # rebuild the blind packets
python eval\session7\analysis\unblind7.py        # join decisions, scores, key and host evidence -> analysis\results7.json
python eval\session7\demo\replay7.py K original  # see a bug, a stand-in-only fix or a worker's fix (see demo\README.md)
```

**Re-running the worker conversations:** `python eval\session7\harness\s7.py go` resumes from `runs\manifest.json`. It refuses to start if a frozen file changed. It pauses at 80% of the five-hour window and stops at 90% of the seven-day window. Each conversation uses the subscription and the pinned model.

## Commits

- **`1004f6e`:** arm B, on branch `session7-description`, made from `3bf9e07` and not merged.
- **`55abbcc`:** freeze. Treatments, wording, issues K and H, controls, checkers, blind schedule and decision rule.
- **`02a796e`:** 12 runs, blind artifact scores and blind evidence classes, committed before the key was opened.
- **`7c3315f`:** the omitted E07 decision, added before the key's content was read.
- **`b3fd16c`:** unblinded results (`analysis/results7.json`), the join script and the replay demo.
- **This report:** `reports/SESSION-7.md`.
- **Production skill:** `522ed80`, unchanged. Arm A is `3bf9e07` on `session6-candidate`, unchanged.

**The most informative interaction**, the pair-6 fix whose creator was asked to check it by hand, replayed with the creator's own click in a real browser and then opened for you:

```powershell
python eval\session7\demo\replay7.py H worker:ME91 --open
```
