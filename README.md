# BA-Lab: a business analysis workflow with Claude, on a test product

> **English version** of all artifacts (translation): https://github.com/dimelnychuk91-lgtm/ba-lab-claude-en

My framework for doing business analysis with an AI assistant (inspired by [an article on DOU](docs/framework.md)), built and tested end to end on a **fictional product**: a bus ticket marketplace and one feature, *online ticket refund*.

The goal was not a polished spec. It was to see whether a BA workflow with an AI agent can stay **traceable** (every statement has a source), **honest** (AI guesses never pass as agreed facts) and **controllable** (when the agent makes a mistake, a rule fixes it and a test shows whether the fix worked).

**One chain, end to end.** The head of support said a refund counts as stuck if the money has not arrived within 3 working days and nothing is wrong on our side ([transcript, П11](elicitation/2026-12-09_support_stuck_refunds.md)). That became rule BR-19 in the [product context](context/product_context.md), then check RC-12 in the [reconciliation plan](data/recon_plan_refund.md), then the status `зависло` (stuck) in the reconciliation mart. Today a passenger has to complain before support notices a stuck refund; with this check the data catches it first.

> **Framing.** This is a test product, not client work. I played the client roles (product owner, head of support) from six years of experience in bus travel tech, so the domain edge cases are realistic. Nothing here comes from an employer or a client. All artifacts are in Ukrainian; this README is the English entry point. The lab ran from 4 to 17 December 2026.

## What is in the repo

| Folder | What | Start here |
|---|---|---|
| `docs/` | where the idea came from and what the lab added, with a link to the article (in Ukrainian) | [framework.md](docs/framework.md) |
| `CLAUDE.md` | system prompt of the lab: role, sources of truth, rules for statuses, assumptions and edits | [CLAUDE.md](CLAUDE.md) |
| `context/` | the product context the agent answers from | [product_context.md](context/product_context.md) |
| `elicitation/` | meeting transcripts (role-played) and meeting prep | [2026-12-09_po_meeting.md](elicitation/2026-12-09_po_meeting.md) |
| `decomposition/` | epics split into user stories with a rule coverage map | [EP-01.md](decomposition/EP-01.md) |
| `ac/` | acceptance criteria in EARS, with validation | [EP-01_A.md](ac/EP-01_A.md) |
| `data/` | data BA part: source-to-target mapping and reconciliation plan | [recon_plan_refund.md](data/recon_plan_refund.md) |
| `eval/` | how agent behaviour is controlled: changelog and a skill test | [results.md](eval/elicitation-analysis/results.md) |
| `.claude/skills/` | 8 skills, one per BA activity | see below |
| `lab_log.md` | what was done at each stage and how long it took | [lab_log.md](lab_log.md) |

## The workflow

1. **Skeleton.** A WBS with 4 epics and a product context of 11 sections. Every rule has an ID (BR, FR, ST, INT), a status (`погоджено` = agreed, `TBD`, `суперечність` = contradiction, `скасовано` = cancelled) and a source: a transcript and question number.
2. **Elicitation.** Three meetings (product owner, head of support, a follow-up with the PO). The first one I analysed by hand, then turned the manual analysis into a skill and ran it on the next transcripts.
3. **Meeting prep.** A skill that builds the next meeting's questions from open questions, contradictions and AI assumptions in the context, sorted by what they block.
4. **Decomposition and AC.** I decomposed one epic by hand. The differences between my first draft and the reviewed version became the rules of the decomposition skill. Then AC in EARS and a validator that returns a **list of edits, not a rewritten text**.
5. **Data BA.** The part I added on top of the original approach: data context (sources, keys, data quality rules, field classification), source-to-target mapping for a reconciliation mart, and a reconciliation plan with 13 checks on five levels (counts, sums, keys, values, business rules) plus SQL.

Result: 20 business rules, 28 functional rules, 3 states, 3 integrations, 34 tracked questions, 7 user stories for the first epic, AC for 2 stories, a 22-field S2T and a reconciliation plan.

**Where the open questions live.** The product context holds only what the client said, plus the questions raised in meetings (Q-01 to Q-35). Questions the agent raised later while decomposing, writing AC or mapping data (Q-36 to Q-52) stay next to the artifact that produced them, marked as proposals: [EP-02.md](decomposition/EP-02.md), [EP-01_A.md](ac/EP-01_A.md), [EP-01_D.md](ac/EP-01_D.md), [data_context.md](context/data_context.md), [s2t](data/s2t_refund_recon.md), [recon plan](data/recon_plan_refund.md). They reach the product context only after a person accepts them. Example: at the [AC review](elicitation/2026-12-17_ac_review.md) the client went through the validator's 13 edits (10 accepted, 3 answered directly instead of becoming new questions), which closed Q-41 to Q-44 and added FR-23 to FR-27.

## Skills

| Skill | Version | What it does |
|---|---|---|
| [elicitation-analysis](.claude/skills/elicitation-analysis/SKILL.md) | 0.4 | transcript → proposed context edits with ID, status and source; closes and opens questions; flags contradictions |
| [elicitation-prep](.claude/skills/elicitation-prep/SKILL.md) | 0.1 | context → questions for the next meeting, each anchored to a rule or story |
| [decomposition](.claude/skills/decomposition/SKILL.md) | 0.1 | epic → stories with a split pattern and a rule coverage map; or review of a manual decomposition |
| [ac-ears](.claude/skills/ac-ears/SKILL.md) | 0.2 | story → AC in EARS, a rule ID on every AC, open questions separately |
| [ac-validation](.claude/skills/ac-validation/SKILL.md) | 0.1 | AC → list of edits: completeness and quality |
| [s2t](.claude/skills/s2t/SKILL.md) | 0.1 | data context → source-to-target mapping with transformation, nullability reason and rule source |
| [recon-plan](.claude/skills/recon-plan/SKILL.md) | 0.1 | S2T → reconciliation plan on five levels, with thresholds, owners and SQL |
| [change-impact](.claude/skills/change-impact/SKILL.md) | 0.2 | new client answer → what to change, what to ask, what is missing |

## How I control agent behaviour

**1. Rules in the system prompt** ([CLAUDE.md](CLAUDE.md)). The agent answers only from the files; if the answer is not there, it says so and opens a question. It never edits the product context itself, it proposes edits (section, ID, before, after, source). Its own guesses are marked `[ПРИПУЩЕННЯ AI]` (AI assumption) and kept apart from agreed facts. It shows a plan before writing.

**2. A changelog "mistake → rule"** ([eval/skills_changelog.md](eval/skills_changelog.md)). 13 entries. Each rule in the skills has a reason: what went wrong, whose mistake it was (the agent's or mine), what rule was added and what changed after. Two findings from it:
- most agent rules appeared after the **first run on new material**, not while writing the skill;
- a rule in the prompt does not guarantee behaviour: one mistake repeated after the rule was already there.

**3. A small test of one skill, on two models** ([results](eval/elicitation-analysis/results.md)). 12 transcript fragments with a reference answer, three variants (no skill, skill 0.2, skill 0.4), two models, 2 runs each. Every run starts in an empty folder with no memory, instructions or tools. Two separate graders score the answers blind, one case at a time.

Times a guess was stated as an agreed rule, sum of 2 runs (grader on Opus 5.5 / grader on Opus 5.6):

| Variant | Claude Opus 5.5 | Claude Opus 5.6 |
|---|---|---|
| No skill | **17 / 14** | **4 / 4** |
| Skill 0.2 | 1 / 0 | 0 / 0 |
| Skill 0.4 | **1 / 1** | **0 / 0** |

What it shows:
- the skill's main value is that the agent **stops turning a client's ambiguous phrase into an agreed rule**;
- the newer model makes this mistake less often, but still makes it without the skill;
- in the case the 0.4 fix was written for, no invented role name appeared on either model.

**Correction, 22 December.** The first version of this test (17 December) was described as running in a clean context. It did not: the agents could see part of my working conversation, including what was being measured. It came up in the agents' logs while the comparison with a new model was being prepared, and everything was re-run in isolation. The main conclusion held. One did not: I had written that skill 0.2 itself caused the invented role names, but Opus 5.5 makes that mistake without any skill too. The old test is [kept and marked](eval/elicitation-analysis/results_2026-12-17.md).

**Limits.** 12 cases and 2 runs demonstrate the method, they are not a study. Differences of 1–2 points are noise. The graders are models with explicit criteria, and the reference comes from the same transcripts the skill was built on.

## When the client changes their mind

The [change-impact](.claude/skills/change-impact/SKILL.md) skill takes a new client answer and lists what it breaks: what to change, what depends on an open answer, what is missing. It edits nothing.

Tried on one invented change, "if less than 24 hours are left before departure, we withhold 20%, not 15%" ([results](eval/change-impact/results.md)):
- **completeness came from the documents, not from the skill.** Even without the skill, the agent found every place to change, including multipliers inside formulas and glossary entries, and noticed a field missing from the data. IDs, sources and cross-references did the work;
- **the first version was complete but slow to check.** Version 0.2 is 2.4 times shorter and quotes the documents word for word, so a script verifies the quotes and the person only judges the questions and conclusions;
- **being short has a price:** 0.2 dropped a useful warning about reconciliation checks.

## What I would do next

- Test the skills on a client I do not role-play myself: the agent plays a client with hidden constraints.
- Re-run the source-reference test on the full context, where that error actually happened.
- Try change-impact on a different change, not the one it was tuned on.
- Split the product context into linked notes once a single file gets in the way.
