"""systematic-discipline — align-before-acting discipline for Hermes Agent.

This plugin has two jobs.

1. **Ship two skills** (read-only, plugin-namespaced):
   - ``systematic-discipline:systematic-execution`` — performing tasks / running commands.
   - ``systematic-discipline:systematic-self-improvement`` — creating/editing skills,
     writing memories, cron jobs, self-evolution.

2. **Keep an always-on directive in ``$HERMES_HOME/SOUL.md``.** Skill and plugin content is
   model-discretion — the model only loads a skill if it decides to. SOUL.md is the one piece
   of text injected into the system prompt *every turn*, so that is where the "align before
   acting" rule has to live to actually change behaviour. We write a marked block into SOUL.md
   idempotently, preserving any persona text outside the markers.

   The block is ensured at two points so it is present from the first turn and self-heals:
   - in ``register()`` — the earliest point, at plugin load, before any session;
   - on every new session via the ``on_session_start`` hook — covers ``/new``, ``/reset``,
     manual edits, and the gateway (Telegram/Discord/…), where plugin hooks also fire.
   The hook's return value is ignored; we only need the side effect.

Set ``SYSTEMATIC_DISCIPLINE_DISABLE=1`` to register the skills but leave SOUL.md untouched.
"""

from __future__ import annotations

import logging
import os
import re
import sys
from pathlib import Path

logger = logging.getLogger(__name__)

# Single source of truth for the home dir; fall back if the import path differs
# (mirrors the pattern used by the bundled disk-cleanup / hermes-achievements plugins).
try:  # pragma: no cover - exercised implicitly inside a real Hermes process
    from hermes_constants import get_hermes_home  # type: ignore
except Exception:  # pragma: no cover

    def get_hermes_home() -> Path:
        env = os.environ.get("HERMES_HOME", "").strip()
        if env:
            return Path(env).expanduser()
        if sys.platform == "win32":
            base = os.environ.get("LOCALAPPDATA", "").strip()
            return (Path(base) if base else Path.home() / "AppData" / "Local") / "hermes"
        return Path.home() / ".hermes"


_PLUGIN_DIR = Path(__file__).resolve().parent
_DIRECTIVE_FILE = _PLUGIN_DIR / "soul_directive.md"

_SKILLS = (
    (
        "systematic-execution",
        _PLUGIN_DIR / "skills" / "systematic-execution" / "SKILL.md",
        "Align before performing a task or running a command: restate intent, clarify, "
        "propose a plan, get approval, implement, verify.",
    ),
    (
        "systematic-self-improvement",
        _PLUGIN_DIR / "skills" / "systematic-self-improvement" / "SKILL.md",
        "Align before changing yourself: creating/editing skills, writing memories, cron "
        "jobs, self-evolution. Pick the right mechanism, plan, get approval.",
    ),
)

# Matches a managed block regardless of its version/contents, so an out-of-date
# block gets replaced rather than duplicated.
_BLOCK_RE = re.compile(
    r"<!-- BEGIN systematic-discipline.*?-->.*?<!-- END systematic-discipline -->",
    re.DOTALL,
)


def _disabled() -> bool:
    return os.environ.get("SYSTEMATIC_DISCIPLINE_DISABLE", "").lower() in {
        "1",
        "true",
        "yes",
        "on",
    }


def _apply(existing: str, desired: str) -> str | None:
    """Return the new SOUL.md text, or None when no change is needed."""
    if desired in existing:
        return None
    if _BLOCK_RE.search(existing):
        # Function replacement avoids treating backslashes in *desired* as group refs.
        return _BLOCK_RE.sub(lambda _m: desired, existing, count=1)
    if existing.strip():
        return existing.rstrip() + "\n\n" + desired + "\n"
    return desired + "\n"


def ensure_soul_directive(**_kwargs) -> None:
    """Idempotently ensure the directive block is present in SOUL.md.

    Appends when absent, replaces an out-of-date managed block, no-ops when current. Text
    outside the markers (persona, other notes) is preserved. Safe to call repeatedly.
    """
    if _disabled():
        return
    try:
        desired = _DIRECTIVE_FILE.read_text(encoding="utf-8").strip()
    except OSError as exc:
        logger.warning("systematic-discipline: cannot read directive file: %s", exc)
        return

    soul_path = get_hermes_home() / "SOUL.md"
    try:
        existing = soul_path.read_text(encoding="utf-8") if soul_path.exists() else ""
    except OSError as exc:
        logger.warning("systematic-discipline: cannot read %s: %s", soul_path, exc)
        return

    updated = _apply(existing, desired)
    if updated is None:
        return  # already current

    action = "created" if not existing.strip() else (
        "updated" if _BLOCK_RE.search(existing) else "appended"
    )
    try:
        soul_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = soul_path.with_suffix(soul_path.suffix + ".tmp")
        tmp.write_text(updated, encoding="utf-8")
        os.replace(tmp, soul_path)
        logger.info(
            "systematic-discipline: %s SOUL.md directive block at %s", action, soul_path
        )
    except OSError as exc:
        logger.warning("systematic-discipline: cannot write %s: %s", soul_path, exc)


def register(ctx) -> None:
    """Plugin entry point. Register the skills and wire SOUL.md maintenance."""
    for name, path, description in _SKILLS:
        try:
            ctx.register_skill(name, path, description=description)
        except Exception as exc:  # a skill problem must not break plugin load
            logger.warning(
                "systematic-discipline: could not register skill %s: %s", name, exc
            )

    # Earliest possible injection (plugin load, before any session) ...
    ensure_soul_directive()
    # ... plus a self-healing backstop on every new session (CLI + gateway).
    try:
        ctx.register_hook("on_session_start", ensure_soul_directive)
    except Exception as exc:  # pragma: no cover
        logger.warning("systematic-discipline: could not register hook: %s", exc)
