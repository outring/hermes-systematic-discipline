# hermes-systematic-discipline

A [Hermes Agent](https://github.com/NousResearch/hermes-agent) plugin that makes Hermes
**align before acting** — restate intent, gather requirements, propose a plan, and get explicit
approval *before* implementing — instead of jumping straight to action. Works for both
performing tasks/commands and for self-improvement (creating skills, memories, cron jobs,
changing its own behaviour).

## Why a plugin and not just skills

In Hermes, skills are **advisory**: the model decides whether to load one (`skills_list` /
`skill_view`). That is exactly why a "jump straight to action" habit survives even when good
skills exist — they never get loaded unprompted.

The one piece of text injected into the system prompt **every turn** is `SOUL.md`. So the
always-on rule has to live there. This plugin:

1. **Ships two skills** (the detailed workflows), and
2. **Idempotently maintains a marked directive block in `SOUL.md`** that states the
   align-before-acting rule and points at the two skills.

The SOUL block is written at **plugin load** (`register()`, the earliest point) and re-checked
on **every new session** via the `on_session_start` hook — which fires in both the CLI and the
**gateway** (Telegram/Discord/…), so it works on headless remote instances too. Text outside the
markers (your persona, other notes) is preserved.

## The two skills

| Skill | Triggers on | Adds |
|-------|-------------|------|
| `systematic-discipline:systematic-execution` | any assistant task — sending/posting/buying/booking/scheduling/changing devices/organising files/running/deploying/deleting (coding is one case, not the focus) | the canonical align-first loop + approval gate |
| `systematic-discipline:systematic-self-improvement` | "create a skill", "remember this", "always do X", "automate this" | "is it worth it?" + "right mechanism? (skill vs hook vs memory vs cron vs SOUL)" + skill-authoring TDD |

For multi-step or domain-specific work the skills hand off to Hermes-core skills (`plan`,
`subagent-driven-development`, and — for code — `systematic-debugging`, `test-driven-development`,
`requesting-code-review`). These ship with Hermes; this plugin does not bundle them.

## Install (per instance — once)

The plugin lives in `$HERMES_HOME/plugins/` and must be enabled in `config.yaml`.

### Local (Mac / Linux)

```bash
git clone https://github.com/outring/hermes-systematic-discipline \
  ~/.hermes/plugins/systematic-discipline
hermes plugins enable systematic-discipline
```

Start a fresh Hermes session — the hook writes the SOUL block automatically. Verify:

```bash
hermes plugins list                 # systematic-discipline → enabled
grep -c "BEGIN systematic-discipline" ~/.hermes/SOUL.md   # → 1 after first session
```

### Remote Docker instances (gateway mode)

`HERMES_HOME` is `/opt/data` inside the container, mounted from the host data dir (e.g.
`/opt/hermes/vasya`). Clone into the host-mounted plugins dir and enable:

```bash
# on the VPS, for each instance (vasya, nastya, …)
git clone https://github.com/outring/hermes-systematic-discipline \
  /opt/hermes/vasya/plugins/systematic-discipline
# enable in that instance's config.yaml under plugins.enabled:
#   plugins:
#     enabled: [systematic-discipline]
docker compose restart hermes-vasya
```

The `on_session_start` hook fires on each new gateway session (and `/new`, `/reset`), so the
SOUL block is ensured before the agent replies.

## Update

```bash
git -C <plugin-dir> pull
```

The hook re-syncs the SOUL block when the directive changes (it replaces the old marked block in
place, leaving surrounding content untouched). Restart gateway instances to reload plugin code.

## Disable

- Temporarily leave `SOUL.md` untouched (skills still register): set
  `SYSTEMATIC_DISCIPLINE_DISABLE=1`.
- Fully: `hermes plugins disable systematic-discipline` and delete the marked block from
  `SOUL.md`.

## Layout

```
plugin.yaml                  # name, version, hooks: [on_session_start]
__init__.py                  # register(): register_skill ×2 + ensure SOUL block + hook
soul_directive.md            # canonical directive block (single source of truth)
skills/
  systematic-execution/SKILL.md
  systematic-self-improvement/SKILL.md
tests/test_ensure_soul.py    # idempotency of the SOUL writer
```

## How `SOUL.md` maintenance behaves

- **No block present** → appended (or created if `SOUL.md` is empty/absent).
- **Current block present** → no-op.
- **Out-of-date block present** → replaced in place; surrounding text preserved.

Idempotent and safe to run repeatedly. Covered by `tests/test_ensure_soul.py`.

## Development

```bash
python3 -m pytest tests/ -q
```
