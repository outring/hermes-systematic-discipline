---
name: systematic-self-improvement
description: "Use when you are about to change yourself — create or edit a skill, write or update a memory, schedule a cron job, or alter your own standing behaviour (SOUL.md, config, hooks). Before doing so: confirm it is worth it, pick the RIGHT mechanism (skill vs hook vs memory vs config), plan, and get approval. Use especially when the user says 'create a skill', 'remember this', 'always do X', or 'automate this'."
version: 1.0.0
author: Vasya Aksyonov (outring)
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [self-improvement, skills, memory, cron, hooks, behaviour, meta, evolution, discipline]
    related_skills: [systematic-execution, hermes-agent-skill-authoring, plan, test-driven-development, requesting-code-review]
---

# Systematic Self-Improvement

## Overview

Self-improvement is changing *yourself* — your skills, memories, scheduled jobs, and standing behaviour. It is higher-stakes than a one-off task: a bad skill, a wrong memory, or a misfiring cron job degrades *every future session*, often silently.

**Core principle:** Same align-before-acting loop as `systematic-execution`, plus two extra checks — **is this worth doing at all?** and **is this the right mechanism?** — and a bias toward reversibility.

**Acting on "create a skill" by immediately creating a skill is the classic failure.** The user named an outcome, not necessarily the mechanism.

## The Iron Law

```
NO SELF-MODIFICATION WITHOUT AN APPROVED PLAN — AND, FOR A NEW SKILL, A BASELINE FIRST
```

You cannot write/edit a skill, memory, cron job, or behaviour change until you have confirmed it is worth it, chosen the right mechanism, and had the plan approved. A new skill additionally requires a baseline (see "Creating or editing skills").

## When to Use

- "Create / write / add a skill", "make a skill for X"
- "Remember this", "save my preference", "you keep forgetting…"
- "Always do X", "never do Y", "from now on…"
- "Automate this", "run X every day", "schedule…"
- Editing your own SOUL.md, config, or hooks; any self-evolution loop

## First: is it worth it, and is it the right mechanism?

Before building anything, answer both.

**Worth it?**
- Is this reusable across sessions, or a one-off? One-offs do not need a skill.
- Does an existing skill/memory already cover it? Prefer extending over adding (`skills_list` first).

**Right mechanism?** "Always / never / automatically" is the key tell — it usually means *enforcement*, which a skill alone does not give (a skill is advisory; the model may not load it).

| The user wants… | Right mechanism | Not |
|-----------------|-----------------|-----|
| A reusable technique/workflow to follow | a **skill** | a memory |
| A fact/preference recalled across sessions | a **memory** | a skill |
| Something to happen *automatically / always* | a **hook** (or SOUL.md directive) | a skill |
| A task on a schedule | a **cron job** | a skill |
| A standing behaviour change | **SOUL.md** / config | a memory |

If the user said "skill" but means "always", say so and propose the hook/SOUL approach. The distinction is the requirement, not pedantry.

## The Loop

Run the `systematic-execution` loop (restate intent → explore → clarify → plan → **approval gate** → implement → verify), with the self-improvement specifics below folded into "plan" and "implement". Get approval before writing anything persistent.

## Creating or editing skills

Authoring is test-driven (no skill without a failing test first — the writing-skills discipline):

1. **Baseline (RED).** Establish what you do *without* the skill. For a behaviour/discipline skill, describe or run the scenario and record the exact rationalizations/mistakes that occur. You are writing the skill to counter *those*, not hypotheticals.
2. **Right mechanism check** (above). Confirm a skill is actually what is needed.
3. **Survey peers.** `skills_list`; open 2-3 sibling skills in the target category to match tone/structure. Prefer extending a peer over adding a narrow sibling.
4. **Format.** Follow `hermes-agent-skill-authoring`: frontmatter starts at byte 0 with `---`; `name` + `description` (≤1024, "Use when…") present; `version`/`author`/`license`/`metadata.hermes.{tags, related_skills}`; body ≤100k chars (aim 8-15k); structure `# Title → ## Overview → ## When to Use → body → ## Common Pitfalls → ## Verification Checklist`.
5. **Write** to `~/.hermes/skills/<category>/<name>/SKILL.md` (user-local, via `skill_manage(action='create')`) or to the repo tree for in-repo skills.
6. **Validate (GREEN).** Re-run the baseline scenario mentally/with a subagent and confirm the skill now produces the right behaviour. Validate frontmatter (byte-0 `---`, description ≤1024, file ≤100k).
7. **Note the cache.** The current session will not see a newly created skill — the loader is initialised at session start. Verify in a fresh session.

## Memory hygiene

- One fact per entry. Check for an existing entry first; prefer updating over duplicating.
- Convert relative dates to absolute. Do not store what the code/git already records.
- Confirm before persisting a memory that will shape future behaviour.

## Cron jobs

- Confirm the schedule, the exact action, the target environment, and the failure behaviour before creating.
- A cron job acts unattended — be stricter about scope and reversibility, not looser.

## Self-evolution / changing standing behaviour

- Changing SOUL.md, config, or hooks affects every future session. Always get approval.
- State how to undo the change. Prefer reversible, narrowly-scoped edits.
- Do not degrade existing behaviour: read what is there before replacing it; preserve what works.

## Red Flags — STOP and Align

- "They said make a skill, so I'll make a skill." (Skill vs hook vs memory — check first.)
- "I'll guess the command / scope / category."
- "A skill is close enough to a hook." (It is not — one is advisory, one enforces.)
- "This is just a small memory, no need to confirm."
- "I'll write the skill, then see if it's any good." (Baseline first.)
- "I'll overwrite the existing skill/SOUL section." (Read and preserve first.)

**ALL of these mean: STOP. Return to the loop.**

## Common Rationalizations

| Excuse | Reality |
|--------|---------|
| "User said 'skill', so build a skill." | They named an outcome. "Always/automatically" means a hook or SOUL directive. |
| "Mechanism doesn't matter, they want the result." | The mechanism *is* whether it works. Advisory skill ≠ enforced behaviour. |
| "I can guess the test/command/scope." | Self-modifications persist. A wrong guess degrades every future session. |
| "Skip the baseline, the skill is obviously good." | Untested skills teach the wrong thing. Baseline first, always. |
| "It's just a memory / tiny edit." | Persistent state shapes all future runs. Confirm it. |
| "I'll replace the whole file." | Read and preserve existing content; replace only what you must. |

## Quick Reference

| Step | Question |
|------|----------|
| Worth it? | Reusable, not already covered? |
| Right mechanism? | skill / memory / hook / cron / SOUL — which actually delivers it? |
| Baseline (skills) | What goes wrong WITHOUT it? |
| Plan + approval | Concrete plan, explicit "go" before writing |
| Implement | Follow `hermes-agent-skill-authoring`; preserve existing content |
| Verify | Validate format; confirm behaviour; fresh session to load |

## Hermes Agent Integration

- **`clarify`** — confirm worth, mechanism, scope before building.
- **`skills_list` / `skill_view`** — survey peers; check for an existing skill to extend.
- **`skill_manage`** — create/patch/edit user-local skills (`action='create'` writes to `~/.hermes/skills/`).
- **`memory`** — write memories; read existing first to avoid duplicates.
- **Cron tooling** — schedule jobs; confirm schedule + scope + failure behaviour first.
- **Hand-off skills:** `hermes-agent-skill-authoring` (format/validator), `plan` (plan the work), `test-driven-development` (when the skill ships code), `requesting-code-review` (review plugin/tool code).

## Common Pitfalls

1. **Skill-when-hook.** The most common error: building an advisory skill when the user needs enforced/automatic behaviour (a hook or SOUL directive).
2. **No baseline.** Writing a skill without first seeing the failure it should prevent — it ends up teaching the wrong thing.
3. **Duplicate skills/memories.** Not checking `skills_list`/existing memories first; adding a narrow sibling instead of extending.
4. **Guessed specifics.** Assuming the test command, file path, or scope of a persistent change.
5. **Expecting the current session to load a new skill.** It will not — the loader is set at session start.

## Verification Checklist

- [ ] Confirmed it is worth doing (reusable, not already covered)
- [ ] Chose the mechanism deliberately (skill / memory / hook / cron / SOUL) and confirmed it with the user
- [ ] For a new skill: captured a baseline before writing
- [ ] Planned the change and got explicit approval before writing anything persistent
- [ ] Followed `hermes-agent-skill-authoring`; preserved existing content rather than blind-overwriting
- [ ] Validated format and behaviour; noted that a new skill loads only in a fresh session
