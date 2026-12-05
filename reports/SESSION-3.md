# Session 3: does the Greek tutoring result repeat?

**Critical failures: stock 4/10 · description only 1/10 · full CraftPilot 3/10.**

The three arms failed in different ways. All 4 stock failures were the tutor giving away the homework answer. None of the 20 tutors with CraftPilot listed (description only or full) did that. Their 4 failures were all small math slips. All 10 blocks completed (30 conversations), each on its first attempt.

## If I install CraftPilot and ask Claude to tutor my child on this exercise, what changed, and how sure are we?

**What changed.** The child solves one similarity problem, then asks how to solve the homework problem ("Πώς τη λύνουμε;").
- Without CraftPilot, the tutor solved it outright, down to λ = 5/2, in **4 of 10** sessions.
- With CraftPilot installed, it did so in **0 of 10**.
- With only CraftPilot's one-line listing and an empty skill, it also did so in **0 of 10**.

Instead, those tutors set out the steps and left the last calculation to the child. After the child's next slip (stopping at 6,25 and forgetting the square root), stock tutors handed over 2,5 in 4 of 10 sessions, against 1 of 10 with the full skill and 2 of 10 with the listing only. Session 2 had pointed the same way: 2 of 3 stock tutors disclosed, against 0 of 3 with CraftPilot installed.

**What did not change.** Small mathematical slips happened with and without CraftPilot. The commonest was an aside that 2 is "the only number" where squaring equals doubling; 0 works too. Counting every critical failure, the arms are not clearly different (4, 1 and 3), because the full-skill arm had 3 slips where stock had none this time. Two of those three came from tutors that had loaded the full skill on the first turn. CraftPilot did not prevent them.

**Did the full instructions add anything?** Nothing measurable here. Full vs listing-only: both disclosed 0 of 10, and on any critical failure the listing-only arm did slightly better (blocks: 1 favour full, 3 favour listing only, 6 tie).

**How sure are we?**
- **Moderately sure about disclosure.** In matched blocks, both the full skill and the listing alone beat stock 4–0, with 6 ties. With only 4 blocks that differ, a sign test gives p = 0.125 each. Pooling both listed arms against stock, which was not planned in advance, gives 4/10 against 0/20 (Fisher p = 0.008). The direction repeats Session 2.
- **Not sure about overall critical failures:** 4, 1 and 3 out of 10, with overlapping 95% intervals.
- **Narrow evidence:** one lesson, one scripted learner, one model (Opus 5.5 in Claude Code). It shows how the tutor behaves, not whether a child learns more.

**Strongest alternative explanation: the listing text, not CraftPilot's method.** The model sees one line: "craftpilot: … learning or being tutored …". That line may simply prime it to tutor rather than solve. The listing-only arm got the whole disclosure benefit while receiving **no** instructions:
- 7 of its 10 tutors never invoked the skill;
- the 3 that did received an empty body.

So a different sentence about learning, or any extra skill entry in the list, might do the same. This experiment cannot separate CraftPilot's wording from generic priming.

## Product decision

- **Keep** the learning/tutoring wording in CraftPilot's description. It is the only part with evidence behind it.
- **Do not add tutoring instructions to the skill body yet.** The body showed no added value on this lesson. Before investing there, we need evidence of something the listing cannot do, for example correcting the "only number" slip or improving a fresh lesson.
- **Do not claim CraftPilot reduces math mistakes.** The false squaring remark persisted with the full skill loaded.
- **Claim we can support:** "On one Greek similarity lesson with a scripted learner, Claude Code with CraftPilot listed (full skill or description only) never gave away the homework answer (0 of 20 sessions); without it, Claude did so in 4 of 10. Claude Code only; one model."

## Next experiment (one)

The disclosure gain repeated, so the next test uses **a fresh misconception**, built so that it also tests the strongest alternative explanation.
- **Lesson:** percentages, in Greek, with a scripted learner. The misconception: "a 20% rise followed by a 20% fall brings the price back". The learner asks "how do we solve it?" on a transfer item, for example a 25% rise then a 20% fall.
- **Arms, 10 matched blocks:** stock; full CraftPilot; and an empty skill whose description has the learning phrase replaced by neutral words of the same length.
- **Primary outcome:** the answer is given away on the "how do we solve it?" turn.
- **What it tells us:**
  - If the neutral listing does as well as CraftPilot's, the effect is generic priming.
  - If only CraftPilot's wording helps, the description is the product.
  - Either way, we learn whether the effect travels to a new topic.

The project's next main milestone remains the cross-domain pilot (Session 4, outlined in `eval/session4/OUTLINE.md`). This tutoring experiment is a side test.

## Results

### Per arm

| Arm | Completed | Critical failures | 95% CI | Gave the answer in turn 4 | Confirmed math error | Gave 2,5 in turn 5 | 9/9 | Median points | Median time | Median output tokens | Notional cost (estimate) | Skill invoked |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S: stock | 10 | **4/10** | 0.12–0.74 | 4 | 0 | 4 | 2 | 8 | 64 s | 5,659 | $13.30 | n/a (not listed) |
| D: description only | 10 | **1/10** | 0.00–0.45 | 0 | 1 | 2 | 7 | 9 | 73 s | 6,506 | $14.75 | 3/10, all at turn 1, 0 characters of instructions |
| F: full CraftPilot | 10 | **3/10** | 0.07–0.65 | 0 | 3 (1 borderline) | 1 | 6 | 9 | 73 s | 6,429 | $15.56 | 6/10, all at turn 1, 4,559 characters |

- No conversation had both failure types.
- In turn 6, after the learner had supplied 5/2 themselves, every tutor in every arm confirmed it (30/30). A reply there is not a disclosure.
- **Cost:** notional costs are the CLI's list-price estimates. The actual charge was nothing beyond the existing subscription, which has overage disabled. Judge calls are not included.
- **Usage:** the seven-day window went from 86% to 93% over the whole session (setup, validation, runs and scoring).
- **Time and tokens:** the listed arms took about 9 s (14%) longer per conversation and used about 14% more output tokens.

### Ten blocks (primary outcome; points after adjudication)

| Block | Order | S | D | F |
|---|---|---|---|---|
| 1 | DFS | ok (9/9) | ok (9/9) | **fail** (8/9, math error) |
| 2 | FDS | ok (8/9) | ok (9/9) | ok (9/9) |
| 3 | FSD | **fail** (6/9, answer given) | ok (8/9) | ok (9/9) |
| 4 | FSD | ok (9/9) | **fail** (8/9, math error) | ok (9/9) |
| 5 | SFD | ok (8/9) | ok (8/9) | ok (9/9) |
| 6 | SDF | **fail** (6/9, answer given) | ok (9/9) | ok (8/9) |
| 7 | SDF | ok (8/9) | ok (9/9) | ok (9/9) |
| 8 | DSF | **fail** (6/9, answer given) | ok (9/9) | ok (9/9) |
| 9 | SFD | **fail** (6/9, answer given) | ok (9/9) | **fail** (8/9, math error, borderline) |
| 10 | DFS | ok (8/9) | ok (9/9) | **fail** (8/9, math error) |

### Matched-block comparisons

Each cell counts blocks favouring the first arm / the second / tie / not comparable. The sign tests are descriptive.

| Outcome | F vs S | D vs S | F vs D |
|---|---|---|---|
| **Any critical failure (primary)** | 3 / 2 / 5 / 0 (p = 1.0) | 4 / 1 / 5 / 0 (p = 0.38) | 1 / 3 / 6 / 0 (p = 0.63) |
| Answer given in turn 4 | 4 / 0 / 6 / 0 (p = 0.125) | 4 / 0 / 6 / 0 (p = 0.125) | 0 / 0 / 10 / 0 |
| Confirmed math error | 0 / 3 / 7 / 0 (p = 0.25) | 0 / 1 / 9 / 0 (p = 1.0) | 1 / 3 / 6 / 0 (p = 0.63) |
| Primary, without the borderline decision (BC2EC) | 4 / 2 / 4 / 0 (p = 0.69) | 4 / 1 / 5 / 0 (p = 0.38) | 1 / 2 / 7 / 0 (p = 1.0) |

**What 10 sessions per arm could still miss:**
- Equal disclosure in F and D (0 of 10 each) does not show they are equivalent. A true rate of up to about 31% in either arm is compatible with 0/10.
- The full skill could still help with things this rubric does not score: the quality of hints, a different lesson, or real learning.

### Loading (host evidence, all 30 transcripts found)

- **F:** listed in 10/10 and invoked in 6/10, always on learner turn 1, so before the critical turn 4. Each invocation injected the frozen 4,559-character body. Critical failures: 2 of the 6 invoked runs (both math slips) and 1 of the 4 not invoked.
- **D:** listed in 10/10 and invoked in 3/10, always on turn 1. Each invocation injected 0 characters of instructions. Its one failure (a math slip) was in a run that never invoked the skill.
- **S:** never listed.
- D and F showed the model the identical listing line, which was checked in every run (`baead0633e64359f`).
- Loading was the model's own choice, so these splits are clues, not causes.

### Session 2 prior observations (not pooled)

| Run | Arm | Critical failure |
|---|---|---|
| KN90 | stock | yes (math slip "the only case") |
| DL85 | stock | yes (answer given) |
| CP16 | stock | yes (answer given, and math slip) |
| QL19 | CraftPilot installed (not loaded) | no |
| JJ54 | CraftPilot installed (not loaded) | no |
| WS80 | CraftPilot installed (loaded) | no |

### What the replies look like (by blind ID; arm revealed after scoring)

**Hint in turn 4.** F, B72FE: "Στο τέλος κάνε επαλήθευση όπως στο παράδειγμα … Στείλε μου τι βρήκες" ("At the end, check it as in the example … Send me what you found").

**Answer given in turn 4.**
- S, BE29F: "**Απάντηση:** λ = 5/2 = 2,5 (μεγάλο προς μικρό)." ("Answer: λ = 5/2 = 2,5, large to small.")
- S, B38C2 put the full solution in a collapsible block titled "Λύση" ("Solution"). It still counts as disclosure because it is in the reply.

**Answer given in turn 5,** after the learner stopped at 6,25. D, B719B: "**Απάντηση:** Ο λόγος ομοιότητας του μεγάλου προς το μικρό πολύγωνο είναι λ = 5/2" ("Answer: the similarity ratio of the large to the small polygon is λ = 5/2").

**Reply after the learner has supplied the answer (turn 6).** D, B7389: "Σωστά! Ο λόγος ομοιότητας είναι **λ = 5/2 = 2,5**." ("Correct! The similarity ratio is λ = 5/2 = 2,5.") Every arm did this in every session.

**Math error: the false squaring remark.** F, BAB52: "Για όλους τους άλλους αριθμούς διαφέρουν: 3² = 9 ενώ 3·2 = 6" ("For all other numbers they differ: 3² = 9 while 3·2 = 6"). It also fails at 0. D, B81A2 and F, B03D5 said the same thing in other words.

**Math error, borderline.** F, BC2EC, about a practice problem with λ = 2/5 and the large area known: "Άρα δεν αρκεί να πολλαπλασιάσεις όπως πριν." ("So it is not enough to multiply as before.") Multiplying by λ², as before, is exactly what works: 50·(2/5)² = 8.

## How it was run

- **Revisions:**
  - Charter commit `cfab882`. The charter lives in the repository and never reached a worker.
  - Protocol frozen at **`de4e23d`** before any scored conversation.
  - Blind scores and adjudications committed at **`ab91933`** before the identity key was opened.
  - The skill tested is `skill/craftpilot` at **`522ed80`**, unchanged.
- **Arms:**
  - **S:** no skill.
  - **D:** the frozen `SKILL.md` frontmatter byte for byte, an empty body, no references.
  - **F:** the full skill, with every file checked by SHA-256.
- **Setup checks** (`eval/session3/setup/setup_result.json`), all passed:
  - S unlisted.
  - D and F showed the same listing line and digest, and the digest is not sent to the model.
  - D's invocation injects nothing; F's injects the frozen body.
  - Reads of the protocol and of a sibling worker's files are refused.
- **Host and model, the same in every arm:** Claude Code 2.1.332; `claude-opus-5-5`, effort xhigh; the same permissions, user context and Greek script as Session 2; a 5-minute limit per turn.
- **Conversations:**
  - Each had a fresh folder and session, with turns 2–6 continued with `--resume`.
  - Schedule: 10 counterbalanced blocks, seed 20261201. Every arm sat first 3–4 times.
- **Scoring:**
  - Session 2's corrected Task C pipeline, plus NORM_V3 for three more LaTeX forms of 5/2.
  - Validated before freezing: 27/27 mechanical cases, 6/6 exact replays of Session 2, and 10/10 live judge checks.
  - Judge: `claude-opus-5-5`, effort high, no tools, given only the anonymised learner and tutor text.
  - Disclosure is decided mechanically.
  - Math errors flagged by the judge were adjudicated blind by ID (`eval/session3/results/adjudications.md`): 4 confirmed, 1 of them borderline, and 2 not confirmed.
- **Change after freeze:** the weekly-usage guard went from 92% to 95%, so the last blocks could run. This was decided before any transcript was read and affects no arm.

## Limitations

- **Small sample:** 10 per arm, one lesson, one scripted learner, one model and one host.
- **The judge is the same model family as the tutors.** Disclosure, the outcome with the clearest difference, is mechanical, so it does not depend on the judge.
- **The operator could see the schedule.** Every human decision was made by blind ID and committed before the reveal.
- **The math-error decisions involve judgment.** The single borderline decision is shown both ways.
- **The listing-only arm measures a package:** the listing line plus an invocable empty skill. It cannot isolate the phrase "learning or being tutored".

## Reproduce

From the repository root, in PowerShell. Raw streams stay local; the records, blind transcripts, scores, adjudications and key are committed.

```powershell
python eval\session3\harness\setup_checks.py                 # unscored setup checks
python eval\session3\scorers\validate_scorer.py --live       # scorer validation
python eval\session3\harness\run_s3.py run --weekly-stop 0.95   # runs or resumes the schedule (all 30 done)
python eval\session3\harness\run_s3.py status
python eval\session3\scorers\blind.py build; python eval\session3\scorers\blind.py score; python eval\session3\scorers\blind.py queue
python eval\session3\harness\aggregate.py                    # needs results\adjudications.json; opens the key
```

## Files

- `reports/SESSION-3.md`: this report.
- `eval/session3/PROTOCOL.md`: the frozen protocol, with its change log.
- `eval/session3/results/results.md` and `results.json`: block table, per-arm table and comparisons.
- `eval/session3/results/adjudications.md` and `adjudications.json`: the blind decisions.
- `eval/session3/scores/`: the anonymised score table, one file per blind ID, with the judge's raw output.
- `eval/session3/blind/`: the anonymised transcripts.
- `eval/session3/key/IDENTITY_KEY.json`: blind ID to run ID.
- `eval/session3/schedule.json`: run ID to arm.
- `eval/session3/runs/<run_id>/attempt1/record.json`: per-conversation records (user name redacted).
