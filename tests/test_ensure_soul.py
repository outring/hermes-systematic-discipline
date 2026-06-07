"""Tests for the SOUL.md directive maintenance logic.

Loads the plugin's root ``__init__.py`` directly (no Hermes install needed — the
``hermes_constants`` import falls back, and we monkeypatch ``get_hermes_home``).
"""

import importlib.util
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent


def _load_plugin():
    spec = importlib.util.spec_from_file_location("systematic_discipline_plugin", _ROOT / "__init__.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


plugin = _load_plugin()
DESIRED = (_ROOT / "soul_directive.md").read_text(encoding="utf-8").strip()


# --- pure _apply logic ---------------------------------------------------

def test_apply_creates_in_empty():
    assert plugin._apply("", DESIRED) == DESIRED + "\n"


def test_apply_noop_when_current():
    assert plugin._apply(DESIRED + "\n", DESIRED) is None


def test_apply_appends_preserving_persona():
    persona = "# My Persona\n\nYou are a concise, dry expert.\n"
    out = plugin._apply(persona, DESIRED)
    assert out is not None
    assert out.startswith(persona.rstrip())
    assert DESIRED in out


def test_apply_replaces_stale_block_preserving_surroundings():
    stale = (
        "<!-- BEGIN systematic-discipline -->\n"
        "<!-- systematic-discipline-version: 0 -->\nold content\n"
        "<!-- END systematic-discipline -->"
    )
    persona = "# Persona\n\nWitty.\n"
    existing = persona + "\n" + stale + "\n\n## Notes\nkeep me\n"
    out = plugin._apply(existing, DESIRED)
    assert out is not None
    assert "old content" not in out
    assert DESIRED in out
    assert "# Persona" in out and "keep me" in out
    # exactly one managed block remains
    assert out.count("<!-- BEGIN systematic-discipline") == 1


# --- ensure_soul_directive side effects ----------------------------------

@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setattr(plugin, "get_hermes_home", lambda: tmp_path)
    monkeypatch.delenv("SYSTEMATIC_DISCIPLINE_DISABLE", raising=False)
    return tmp_path


def test_ensure_creates_soul(home):
    plugin.ensure_soul_directive()
    soul = home / "SOUL.md"
    assert soul.exists()
    assert DESIRED in soul.read_text(encoding="utf-8")


def test_ensure_is_idempotent(home):
    plugin.ensure_soul_directive()
    first = (home / "SOUL.md").read_text(encoding="utf-8")
    plugin.ensure_soul_directive()
    assert (home / "SOUL.md").read_text(encoding="utf-8") == first


def test_ensure_preserves_persona(home):
    soul = home / "SOUL.md"
    soul.write_text("# Persona\n\nKawaii ◕‿◕\n", encoding="utf-8")
    plugin.ensure_soul_directive()
    text = soul.read_text(encoding="utf-8")
    assert "Kawaii" in text and DESIRED in text


def test_disable_env_leaves_soul_untouched(home, monkeypatch):
    monkeypatch.setenv("SYSTEMATIC_DISCIPLINE_DISABLE", "1")
    plugin.ensure_soul_directive()
    assert not (home / "SOUL.md").exists()
