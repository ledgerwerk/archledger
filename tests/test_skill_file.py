from __future__ import annotations

from pathlib import Path


def test_archledger_skill_exists() -> None:
    skill = Path("skills/archledger/SKILL.md")
    assert skill.is_file()
    text = skill.read_text(encoding="utf-8")
    assert "archledger --json context" in text
    assert "archledger --json trace" in text
    assert "archledger --json record read" in text
    assert "archledger --json record create concept" in text
    assert "archledger --json check" in text
    assert "archledger --json source changed" in text
    assert "archledger --json storage where" in text
    assert "archledger --json migrate plan identity-ledgercore" in text
    assert "archledger --json migrate plan metadata-versioned" in text
    assert "--json-value" in text
    assert "archledger --json check --strict" in text
    assert "archledger --json source changed --fail-on-unlinked" in text
    assert "archledger --json source snapshot" in text
    assert "capture" in text.lower() and "result.id" in text
    assert "isolated architecture ledger" in text.lower()
    assert "never predict record ids" in text.lower()

    sections = text.split("## Compatibility aliases (legacy only)", maxsplit=1)
    assert len(sections) == 2
    primary_guidance, compatibility_guidance = sections
    assert "archledger --json read" not in primary_guidance
    assert "archledger --json paths" not in primary_guidance
    assert "archledger --json migrate ids --to ledgercore" not in primary_guidance
    assert "archledger --json migrate metadata --to versioned" not in primary_guidance
    assert "archledger --json migrate ids --to ledgercore" in compatibility_guidance
    assert "archledger --json migrate metadata --to versioned" in compatibility_guidance


def test_skill_file_removes_sdd_bdd_command_guidance() -> None:
    text = Path("skills/archledger/SKILL.md").read_text(encoding="utf-8").lower()
    assert "archledger sdd" not in text
    assert "archledger bdd" not in text
    assert "gherkin" not in text
    assert "specweave" not in text
