from __future__ import annotations

import json
import subprocess
from pathlib import Path
from typing import Any

import pytest
from typer.testing import CliRunner

from archledger.cli import app
from archledger.cli_formatting import format_build_message
from archledger.converters import BuildResult
from archledger.render import convert_assembled_document

runner = CliRunner()


def test_build_generates_all_arc42_major_sections(tmp_path: Path) -> None:
    init_project(tmp_path)

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert result.exit_code == 0
    output = (tmp_path / "build" / "architecture.adoc").read_text(encoding="utf-8")
    assert "== Introduction and Goals" in output
    assert "== Architecture Constraints" in output
    assert "== Context and Scope" in output
    assert "== Building Block View" in output
    assert "=== Requirements Overview" in output
    assert "=== Quality Goals" in output
    assert "=== Stakeholders" in output
    assert "=== Business Context" in output
    assert "=== Technical Context" in output
    assert "=== Strategy Items" in output
    assert "=== Quality Requirements Overview" in output
    assert "=== Quality Scenarios" in output
    assert "== Glossary" in output


def test_build_includes_structured_arc42_sections(tmp_path: Path) -> None:
    init_project(tmp_path)
    # Create parent building block and capture its ID
    parent_result = runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "--json",
            "new",
            "white-box",
            "Overall System",
            "--status",
            "accepted",
        ],
    )
    parent_id = json.loads(parent_result.stdout)["result"]["id"]
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "requirement",
            "Render architecture document from AsciiDoc records",
            "--status",
            "accepted",
        ],
    )
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "strategy-item",
            "Keep records as canonical source",
            "--status",
            "accepted",
        ],
    )
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "quality-requirement",
            "Deterministic builds",
            "--status",
            "accepted",
        ],
    )
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "quality-scenario",
            "Stable architecture build",
            "--status",
            "accepted",
            "--quality",
            "reproducibility",
        ],
    )
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "context-interface",
            "Business partner",
            "--status",
            "accepted",
            "--context-kind",
            "business",
            "--partner",
            "Business partner",
        ],
    )
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "context-interface",
            "Technical integration",
            "--status",
            "accepted",
            "--context-kind",
            "technical",
            "--partner",
            "Technical integration",
        ],
    )
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "black-box",
            "CLI",
            "--status",
            "accepted",
            "--parent",
            parent_id,
        ],
    )

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert result.exit_code == 0
    output = (tmp_path / "build" / "architecture.adoc").read_text(encoding="utf-8")
    assert "=== Whitebox Overall System" in output
    assert "==== Level 1" in output
    assert "===== CLI" in output
    assert "=== Strategy Items" in output
    assert "=== Quality Requirements Overview" in output
    assert "=== Business Context" in output
    assert "=== Technical Context" in output


def test_build_includes_adr_under_architecture_decisions(tmp_path: Path) -> None:
    init_project(tmp_path)
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "adr",
            "Use AsciiDoc records",
            "--status",
            "accepted",
        ],
    )

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert result.exit_code == 0
    output = (tmp_path / "build" / "architecture.adoc").read_text(encoding="utf-8")
    assert "== Architecture Decisions" in output
    assert "Use AsciiDoc records" in output
    assert "*Document version:* 1" in output
    assert "*Status:*" not in output
    assert "*Date:*" not in output
    assert "*Deciders:*" not in output
    assert "*Supersedes:*" not in output
    assert "*Related:*" not in output


def test_build_includes_adr_document_version_in_markdown(tmp_path: Path) -> None:
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "init",
            "--source-format",
            "markdown",
        ],
    )
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "adr",
            "Use Markdown records",
            "--status",
            "accepted",
        ],
    )

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert result.exit_code == 0
    output = (tmp_path / "build" / "architecture.md").read_text(encoding="utf-8")
    assert "# Architecture Decisions" in output
    assert "## Use Markdown records" in output
    assert "**Document version:** 1" in output
    assert "**Status:**" not in output
    assert "**Date:**" not in output
    assert "**Deciders:**" not in output
    assert "**Supersedes:**" not in output
    assert "**Related:**" not in output


def test_build_includes_diagram_records_in_runtime_view(tmp_path: Path) -> None:
    init_project(tmp_path)
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "diagram",
            "Runtime login flow",
            "--status",
            "accepted",
            "--section",
            "runtime_view",
            "--caption",
            "Runtime login flow",
        ],
    )

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert result.exit_code == 0
    output = (tmp_path / "build" / "architecture.adoc").read_text(encoding="utf-8")
    assert "== Runtime View" in output
    assert "=== Runtime login flow" in output
    assert "[source,text]" in output
    assert "*Caption:* Runtime login flow" in output


def test_build_renders_structured_risk_overview(tmp_path: Path) -> None:
    init_project(tmp_path)
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "risk",
            "Missing template coverage",
            "--status",
            "accepted",
        ],
    )

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert result.exit_code == 0
    output = (tmp_path / "build" / "architecture.adoc").read_text(encoding="utf-8")
    assert "== Risks and Technical Debt" in output
    assert "=== Risk Overview" in output
    assert "|Title |Severity |Probability |Mitigation |Notes" in output


def test_build_is_deterministic(tmp_path: Path) -> None:
    init_project(tmp_path)
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "white-box",
            "Overall System",
            "--status",
            "accepted",
        ],
    )

    first = runner.invoke(app, ["--root", str(tmp_path), "build"])
    output_path = tmp_path / "build" / "architecture.adoc"
    first_output = output_path.read_text(encoding="utf-8")
    second = runner.invoke(app, ["--root", str(tmp_path), "build"])
    second_output = output_path.read_text(encoding="utf-8")

    assert first.exit_code == 0
    assert second.exit_code == 0
    assert first_output == second_output


def test_build_reuses_document_version_when_inputs_are_unchanged(
    tmp_path: Path,
) -> None:
    init_project(tmp_path)

    first = runner.invoke(app, ["--root", str(tmp_path), "build"])
    first_output = (tmp_path / "build" / "architecture.adoc").read_text(
        encoding="utf-8"
    )
    second = runner.invoke(app, ["--root", str(tmp_path), "build"])
    second_output = (tmp_path / "build" / "architecture.adoc").read_text(
        encoding="utf-8"
    )

    assert first.exit_code == 0
    assert second.exit_code == 0
    assert ":revnumber: 1" in first_output
    assert ":revdate:" not in first_output
    assert second_output == first_output


def test_build_increments_document_version_when_record_version_changes(
    tmp_path: Path,
) -> None:
    init_project(tmp_path)
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "requirement",
            "Version anchor requirement",
            "--status",
            "accepted",
        ],
    )
    runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "adr",
            "Version anchor ADR",
            "--status",
            "accepted",
        ],
    )
    first = runner.invoke(app, ["--root", str(tmp_path), "build"])
    record_path = (
        tmp_path
        / ".ledger"
        / "archledger"
        / "data"
        / "records"
        / "requirements"
        / "content-0013.adoc"
    )
    record_path.write_text(
        record_path.read_text(encoding="utf-8").replace("version: 1", "version: 2"),
        encoding="utf-8",
    )

    second = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert first.exit_code == 0
    assert second.exit_code == 0
    output = (tmp_path / "build" / "architecture.adoc").read_text(encoding="utf-8")
    assert ":revnumber: 2" in output
    assert (
        tmp_path / ".ledger" / "archledger" / "data" / "document-state.json"
    ).is_file()
    # The ADR section reflects the incremented global document version.
    assert "*Document version:* 2" in output


def test_build_output_path_can_be_overridden(tmp_path: Path) -> None:
    init_project(tmp_path)

    result = runner.invoke(
        app,
        ["--root", str(tmp_path), "build", "--output", "docs/architecture.adoc"],
    )

    assert result.exit_code == 0
    assert (tmp_path / "docs" / "architecture.adoc").is_file()


def test_build_respects_default_output_dir(tmp_path: Path) -> None:
    init_project(tmp_path)
    config_path = tmp_path / ".ledger" / "archledger" / "config.toml"
    config_path.write_text(
        config_path.read_text(encoding="utf-8").replace(
            'default_output_dir = "build"',
            'default_output_dir = "site-build"',
        ),
        encoding="utf-8",
    )

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert result.exit_code == 0
    assert (tmp_path / "site-build" / "architecture.adoc").is_file()
    assert not (
        tmp_path / ".ledger" / "archledger" / "site-build" / "architecture.adoc"
    ).exists()


def test_hidden_config_default_output_dir_dot_writes_to_config_dir(
    tmp_path: Path,
) -> None:
    result = runner.invoke(
        app,
        ["--root", str(tmp_path), "init", "--source-format", "markdown"],
    )
    assert result.exit_code == 0, result.stdout

    config_path = tmp_path / ".ledger" / "archledger" / "config.toml"
    config_text = config_path.read_text(encoding="utf-8")
    config_text = config_text.replace(
        'default_output = "architecture.md"',
        'default_output = "ARCHITECTURE.md"',
    )
    config_text = config_text.replace(
        'default_output_dir = "build"',
        'default_output_dir = "."',
    )
    config_path.write_text(config_text, encoding="utf-8")

    result = runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "requirement",
            "Export root architecture document",
            "--status",
            "accepted",
        ],
    )
    assert result.exit_code == 0, result.stdout

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])
    assert result.exit_code == 0, result.stdout

    assert (tmp_path / "ARCHITECTURE.md").is_file()
    assert not (
        tmp_path / ".ledger" / "archledger" / "data" / "ARCHITECTURE.md"
    ).exists()


def test_build_respects_default_output_filename(tmp_path: Path) -> None:
    init_project(tmp_path)
    config_path = tmp_path / ".ledger" / "archledger" / "config.toml"
    config_path.write_text(
        config_path.read_text(encoding="utf-8").replace(
            'default_output = "architecture.adoc"',
            'default_output = "custom-architecture.adoc"',
        ),
        encoding="utf-8",
    )

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert result.exit_code == 0
    assert (tmp_path / "build" / "custom-architecture.adoc").is_file()
    assert not (tmp_path / "build" / "architecture.adoc").exists()


def test_explicit_output_overrides_configured_default_output(tmp_path: Path) -> None:
    init_project(tmp_path)
    config_path = tmp_path / ".ledger" / "archledger" / "config.toml"
    config_path.write_text(
        config_path.read_text(encoding="utf-8").replace(
            'default_output = "architecture.adoc"',
            'default_output = "custom-architecture.adoc"',
        ),
        encoding="utf-8",
    )

    result = runner.invoke(
        app,
        ["--root", str(tmp_path), "build", "--output", "docs/architecture.adoc"],
    )

    assert result.exit_code == 0
    assert (tmp_path / "docs" / "architecture.adoc").is_file()
    assert not (tmp_path / "build" / "architecture.adoc").exists()


def test_build_strict_fails_on_check_warning(tmp_path: Path) -> None:
    init_project(tmp_path)

    result = runner.invoke(
        app,
        ["--root", str(tmp_path), "--json", "build", "--strict"],
    )

    assert result.exit_code == 1
    payload = json.loads(result.stdout)
    assert payload["ok"] is False
    assert payload["command"] == "build"


def test_build_json_output(tmp_path: Path) -> None:
    init_project(tmp_path)

    result = runner.invoke(app, ["--root", str(tmp_path), "--json", "build"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert payload["ok"] is True
    assert payload["command"] == "build"
    assert "git_diff_stat" in payload["result"]
    assert payload["result"]["git_diff_stat"] is None


def test_build_samples_git_diff_after_converter_output_generation(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    init_project(tmp_path)
    tracked_path = tmp_path / "tracked.txt"
    tracked_path.write_text("before\n", encoding="utf-8")
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@example.com"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"],
        check=True,
    )
    subprocess.run(["git", "-C", str(tmp_path), "add", "tracked.txt"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "initial"], check=True)
    original_converter = convert_assembled_document

    def converter(*args: Any, **kwargs: Any) -> BuildResult:
        result = original_converter(*args, **kwargs)
        tracked_path.write_text("after\n", encoding="utf-8")
        return result

    monkeypatch.setattr("archledger.render.convert_assembled_document", converter)

    result = runner.invoke(app, ["--root", str(tmp_path), "--json", "build"])

    assert result.exit_code == 0
    payload = json.loads(result.stdout)
    assert "tracked.txt" in payload["result"]["git_diff_stat"]


def test_build_human_message_omits_empty_git_diff_stat() -> None:
    payload: dict[str, object] = {
        "outputs": [{"format": "asciidoc", "output_path": "architecture.adoc"}],
        "git_diff_stat": None,
    }

    message = format_build_message(payload)

    assert "Git diff stat:" not in message


def test_build_human_message_includes_git_diff_stat_when_available() -> None:
    diff_stat = "tracked.txt | 2 +-"
    payload: dict[str, object] = {
        "outputs": [{"format": "asciidoc", "output_path": "architecture.adoc"}],
        "git_diff_stat": diff_stat,
    }

    message = format_build_message(payload)

    assert f"Git diff stat:\n{diff_stat}" in message


def test_legacy_markdown_project_still_builds_markdown(tmp_path: Path) -> None:
    init_project(tmp_path)

    result = runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "new",
            "requirement",
            "Render markdown output",
            "--status",
            "accepted",
        ],
    )

    result = runner.invoke(app, ["--root", str(tmp_path), "build"])

    assert result.exit_code == 0
    output = (tmp_path / "build" / "architecture.adoc").read_text(encoding="utf-8")
    assert "== Introduction and Goals" in output
    assert "Render markdown output" in output


def init_project(tmp_path: Path) -> None:
    result = runner.invoke(
        app, ["--root", str(tmp_path), "init", "--source-format", "asciidoc"]
    )
    assert result.exit_code == 0
