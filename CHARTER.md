# CraftPilot charter

## Mission

CraftPilot is a portable skill that makes the AI assistant you already use better at solving real problems. You describe a goal in your own language and get a useful result, without needing the specialist vocabulary, the best method, or the right tools to ask for.

The ambition covers Claude, ChatGPT, Gemini, DeepSeek and other capable hosts. The core stays usable as plain instructions. Host-specific integrations are added only where they give real capabilities, and compatibility is reported for each application actually tested. **Today all measured evidence comes from Claude Code** ([Session 1](reports/SESSION-1.md), [Session 2](reports/SESSION-2.md)).

## What "better at problem solving" means

CraftPilot helps the assistant make the decisions that change the outcome:

1. **Understand the goal.** Work out what the user is trying to accomplish, who will use the result, and which constraints matter. Ask one focused question only when different answers would change the work.
2. **Find the uncertainty that matters.** When several explanations fit the facts, pick an observation or a small test that tells them apart. When a decision involves a tradeoff, make the tradeoff that matters understandable.
3. **Bring in missing knowledge.** Prefer primary sources, project evidence or the records supplied. Keep track of which conclusions rest on assumptions.
4. **Match effort to the task.** Answer straightforward requests directly. For hard ones, break down only the parts that genuinely interact, use the tools available, and deliver an artifact, decision, explanation or working fix.
5. **Check against the real goal.** Use evidence independent of the method that produced the result where possible. If a check fails, revise and check again. Stop when more work is unlikely to improve the user's outcome.
6. **Communicate at the user's level.** Lead with the deliverable or decision. State the material uncertainty, what was verified, and any judgment the user still has to make.

## Across fields

- **Games:** turn an ambition like "better combat" into a playable design choice, observe it at runtime, and improve it from playtest evidence. Whether it is fun is for players to judge.
- **Websites:** aim for award-calibre work through audience understanding, a distinctive visual direction and excellent interaction. Use relevant public design references when useful. Verify the real customer journey on desktop and mobile. Leave visual taste to human review.
- **School:** when the user wants to learn, diagnose the misconception, give a useful hint, and let the learner attempt a fresh problem. Independent understanding is the goal.
- **Everything else** (debugging, research, data analysis, writing, planning, operations, unfamiliar domains) uses the same general capability. A manager choosing between two suppliers needs to know which missing fact could reverse the decision. A developer chasing an intermittent bug needs a test that separates the competing explanations. Neither should have to tell the assistant how to investigate.

## How we will know it helps

- Compare the same host and model with and without CraftPilot on fresh requests.
- Measure correctness, critical mistakes, time to a usable result, rework and resource use separately.
- Use blind human judgment for subjective quality.
- Keep scored fixtures and answer keys outside the production skill (`skill/craftpilot/`).
- Make public claims only for the tasks and hosts actually tested.

## Roadmap

- **Session 3:** a bounded check of one result, the Session 2 Greek tutoring gain, run under its own frozen protocol in `eval/session3/`.
- **Next main milestone, Session 4:** a cross-domain problem-solving pilot with three fresh non-tutoring tasks (diagnosing a cause, choosing under constraints, revising a plan after a material fact changes) plus an overhead control. Outline: [eval/session4/OUTLINE.md](eval/session4/OUTLINE.md).
