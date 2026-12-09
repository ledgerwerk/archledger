from __future__ import annotations

import json
import subprocess
from dataclasses import replace
from pathlib import Path

import pytest
from typer.testing import CliRunner

from archledger.cli import app
from archledger.errors import StorageError
from archledger.repository import ArchitectureRepository
from archledger.source_tracking import (
    diff_source_states,
    git_diff_stat,
    resolve_impacts,
    scan_workspace,
)
from archledger.storage.paths import resolve_project_paths
from archledger.storage.source_state import read_source_state, write_source_state

runner = CliRunner()


def test_git_diff_stat_reports_unstaged_changes(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@example.com"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"],
        check=True,
    )
    tracked_path = tmp_path / "tracked.py"
    tracked_path.write_text("print('v1')\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "tracked.py"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "initial"], check=True)
    tracked_path.write_text("print('v2')\n", encoding="utf-8")

    diff_stat = git_diff_stat(tmp_path)

    assert diff_stat is not None
    assert "tracked.py" in diff_stat


def test_git_diff_stat_ignores_sibling_changes_outside_workspace(
    tmp_path: Path,
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@example.com"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"],
        check=True,
    )
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    tracked_path = workspace / "tracked.py"
    tracked_path.write_text("print('v1')\n", encoding="utf-8")
    sibling_path = tmp_path / "sibling.py"
    sibling_path.write_text("print('v1')\n", encoding="utf-8")
    subprocess.run(
        ["git", "-C", str(tmp_path), "add", "workspace/tracked.py", "sibling.py"],
        check=True,
    )
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "initial"], check=True)
    sibling_path.write_text("print('v2')\n", encoding="utf-8")

    assert git_diff_stat(workspace) is None


def test_git_diff_stat_uses_workspace_relative_paths_in_nested_workspace(
    tmp_path: Path,
) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@example.com"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"],
        check=True,
    )
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    tracked_path = workspace / "tracked.py"
    tracked_path.write_text("print('v1')\n", encoding="utf-8")
    subprocess.run(
        ["git", "-C", str(tmp_path), "add", "workspace/tracked.py"],
        check=True,
    )
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "initial"], check=True)
    tracked_path.write_text("print('v2')\n", encoding="utf-8")

    diff_stat = git_diff_stat(workspace)

    assert diff_stat is not None
    assert "tracked.py" in diff_stat
    assert "workspace/tracked.py" not in diff_stat


def test_git_diff_stat_ignores_staged_only_changes(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@example.com"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"],
        check=True,
    )
    tracked_path = tmp_path / "tracked.py"
    tracked_path.write_text("print('v1')\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "tracked.py"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "initial"], check=True)
    tracked_path.write_text("print('v2')\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "tracked.py"], check=True)

    assert git_diff_stat(tmp_path) is None


def test_git_diff_stat_ignores_untracked_only_changes(tmp_path: Path) -> None:
    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.email", "test@example.com"],
        check=True,
    )
    subprocess.run(
        ["git", "-C", str(tmp_path), "config", "user.name", "Test"],
        check=True,
    )
    tracked_path = tmp_path / "tracked.py"
    tracked_path.write_text("print('v1')\n", encoding="utf-8")
    subprocess.run(["git", "-C", str(tmp_path), "add", "tracked.py"], check=True)
    subprocess.run(["git", "-C", str(tmp_path), "commit", "-qm", "initial"], check=True)
    (tmp_path / "untracked.py").write_text("print('hello')\n", encoding="utf-8")

    assert git_diff_stat(tmp_path) is None


def test_git_diff_stat_returns_none_when_git_is_missing(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr("archledger.source_tracking.shutil.which", lambda _: None)

    assert git_diff_stat(tmp_path) is None


def test_git_diff_stat_returns_none_outside_worktree(tmp_path: Path) -> None:
    assert git_diff_stat(tmp_path) is None


@pytest.mark.parametrize(
    "error",
    [
        OSError("git invocation failed"),
        subprocess.TimeoutExpired("git", timeout=5),
    ],
)
def test_git_diff_stat_returns_none_when_invocation_fails(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    error: Exception,
) -> None:
    def fail_git(*args: object, **kwargs: object) -> None:
        raise error

    monkeypatch.setattr("archledger.source_tracking.subprocess.run", fail_git)

    assert git_diff_stat(tmp_path) is None


def test_source_state_round_trip_uses_relative_paths(tmp_path: Path) -> None:
    init_project(tmp_path)
    source_path = tmp_path / "src" / "module.py"
    source_path.parent.mkdir()
    source_path.write_text("print('hello')\n", encoding="utf-8")

    paths, config, _ = resolve_project_paths(tmp_path)
    state = scan_workspace(paths, config, reason="snapshot-test")

    write_source_state(paths.source_state_path, state)
    loaded = read_source_state(paths.source_state_path)

    assert loaded is not None
    assert "src/module.py" in loaded.files
    assert "." in loaded.directories
    assert "src" in loaded.directories
    assert all(not file_path.startswith("/") for file_path in loaded.files)


def test_source_state_json_uses_sha256_only_and_directory_hashes(
    tmp_path: Path,
) -> None:
    init_project(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "module.py").write_text("print('hello')\n", encoding="utf-8")

    paths, config, _ = resolve_project_paths(tmp_path)
    state = scan_workspace(paths, config, reason="snapshot-test")
    write_source_state(paths.source_state_path, state)

    data = json.loads(paths.source_state_path.read_text(encoding="utf-8"))

    assert data["schema"] == "archledger.source-state.v3"
    assert data["version"] == 1
    assert "created_at" not in data
    assert "updated_at" not in data
    assert set(data["files"]["src/module.py"]) == {"sha256"}
    assert "directories" in data
    assert "." in data["directories"]
    assert "src" in data["directories"]
    assert set(data["directories"]["src"]) == {"sha256", "file_count"}


def test_source_snapshot_reset_preserves_mismatched_baseline(
    tmp_path: Path,
) -> None:
    init_project(tmp_path)
    source_path = tmp_path / "src" / "module.py"
    source_path.parent.mkdir()
    source_path.write_text("print('baseline')\n", encoding="utf-8")
    paths, config, _ = resolve_project_paths(tmp_path)

    snapshot = runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "--json",
            "source",
            "snapshot",
            "--reason",
            "before-project-identity-change",
        ],
    )
    assert snapshot.exit_code == 0, snapshot.stdout
    prior_state = paths.source_state_path.read_bytes()

    new_project_uuid = "aaaaaaaa-bbbb-cccc-dddd-eeeeeeeeeeee"
    manifest_path = tmp_path / ".ledger" / "ledger.toml"
    manifest = manifest_path.read_text(encoding="utf-8")
    assert config.project_uuid in manifest
    manifest_path.write_text(
        manifest.replace(config.project_uuid, new_project_uuid, 1),
        encoding="utf-8",
    )

    for binding_path in (
        tmp_path / ".ledger" / "archledger" / ".ledger-project.toml",
        tmp_path / ".ledger" / "archledger" / "data" / ".ledger-project.toml",
        tmp_path / ".ledger" / "archledger" / "data" / "storage.yaml",
    ):
        binding = binding_path.read_text(encoding="utf-8")
        assert config.project_uuid in binding
        binding_path.write_text(
            binding.replace(config.project_uuid, new_project_uuid, 1),
            encoding="utf-8",
        )

    without_reset = runner.invoke(
        app,
        ["--root", str(tmp_path), "--json", "source", "snapshot"],
    )
    assert without_reset.exit_code == 1, without_reset.output
    assert paths.source_state_path.read_bytes() == prior_state

    reset = runner.invoke(
        app,
        [
            "--root",
            str(tmp_path),
            "--json",
            "source",
            "snapshot",
            "--reset",
            "--reason",
            "after-project-identity-change",
        ],
    )
    assert reset.exit_code == 0, reset.stdout
    payload = json.loads(reset.stdout)["result"]
    assert payload["previous_project_uuid"] == config.project_uuid
    assert payload["current_project_uuid"] == new_project_uuid
    backup_path = Path(payload["backup_path"])
    assert backup_path.read_bytes() == prior_state

    current_state = read_source_state(paths.source_state_path)
    assert current_state is not None
    assert current_state.project_uuid == new_project_uuid
    changed = runner.invoke(
        app,
        ["--root", str(tmp_path), "--json", "source", "changed"],
    )
    assert changed.exit_code == 0, changed.stdout


def test_diff_source_states_detects_modified_added_deleted_and_possible_renames(
    tmp_path: Path,
) -> None:
    init_project(tmp_path)
    tracked_path = tmp_path / "src" / "tracked.py"
    tracked_path.parent.mkdir()
    tracked_path.write_text("print('v1')\n", encoding="utf-8")
    renamed_from = tmp_path / "src" / "old_name.py"
    renamed_from.write_text("print('same')\n", encoding="utf-8")

    paths, config, _ = resolve_project_paths(tmp_path)
    baseline = scan_workspace(paths, config, reason="baseline")

    tracked_path.write_text("print('v2')\n", encoding="utf-8")
    renamed_from.unlink()
    (tmp_path / "src" / "new_name.py").write_text("print('same')\n", encoding="utf-8")
    (tmp_path / "src" / "added.py").write_text("print('new')\n", encoding="utf-8")

    current = scan_workspace(paths, config, reason="current")
    changes = diff_source_states(baseline, current)

    changed = {(item.change, item.path) for item in changes.changed_files}
    assert ("modified", "src/tracked.py") in changed
    assert ("deleted", "src/old_name.py") in changed
    assert ("added", "src/new_name.py") in changed
    assert ("added", "src/added.py") in changed
    assert len(changes.possible_renames) == 1
    rename = changes.possible_renames[0]
    assert rename.old_path == "src/old_name.py"
    assert rename.new_path == "src/new_name.py"
    assert rename.sha256 == current.files["src/new_name.py"].sha256


def test_diff_source_states_without_baseline_reports_unbaselined_files(
    tmp_path: Path,
) -> None:
    init_project(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "module.py").write_text("print('hello')\n", encoding="utf-8")

    paths, config, _ = resolve_project_paths(tmp_path)
    current = scan_workspace(paths, config, reason="current")
    changes = diff_source_states(None, current)

    assert changes.baseline_exists is False
    assert "src/module.py" in changes.unbaselined_files


def test_scan_workspace_excludes_archledger_state_build_and_large_files(
    tmp_path: Path,
) -> None:
    init_project(tmp_path)
    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "module.py").write_text("print('hello')\n", encoding="utf-8")
    (tmp_path / ".pytest_cache").mkdir()
    (tmp_path / ".pytest_cache" / "state.json").write_text("{}", encoding="utf-8")
    (tmp_path / "build").mkdir(exist_ok=True)
    (tmp_path / "build" / "architecture.md").write_text(
        "# generated\n",
        encoding="utf-8",
    )
    (tmp_path / "notes.md").write_text("# tracked\n", encoding="utf-8")
    (tmp_path / "large.json").write_text("x" * 2048, encoding="utf-8")

    paths, config, _ = resolve_project_paths(tmp_path)
    limited_config = replace(config, tracking_max_file_bytes=1024)
    state = scan_workspace(paths, limited_config, reason="snapshot-test")

    assert "src/module.py" in state.files
    assert "notes.md" in state.files
    assert ".pytest_cache/state.json" not in state.files
    assert "build/architecture.md" not in state.files
    assert "large.json" not in state.files


def test_snapshot_with_root_build_dir_does_not_skip_workspace(tmp_path: Path) -> None:
    init_project(tmp_path)
    config_path = tmp_path / ".ledger" / "archledger" / "config.toml"
    config_path.write_text(
        config_path.read_text(encoding="utf-8")
        .replace(
            'default_output = "architecture.md"',
            'default_output = "ARCHITECTURE.md"',
        )
        .replace(
            'default_output_dir = "build"',
            'default_output_dir = "."',
        ),
        encoding="utf-8",
    )

    (tmp_path / "src").mkdir()
    (tmp_path / "src" / "module.py").write_text("print('hello')\n", encoding="utf-8")
    (tmp_path / "ARCHITECTURE.md").write_text("# generated\n", encoding="utf-8")

    paths, config, _ = resolve_project_paths(tmp_path)
    state = scan_workspace(paths, config, reason="snapshot-test")

    assert "src/module.py" in state.files
    assert "ARCHITECTURE.md" not in state.files


def test_resolve_impacts_reports_linked_records_and_unlinked_files(
    tmp_path: Path,
) -> None:
    init_project(tmp_path)
    source_dir = tmp_path / "src"
    source_dir.mkdir()
    source_file = source_dir / "module.py"
    source_file.write_text("print('v1')\n", encoding="utf-8")
    runner.invoke(
        app,
        ["--root", str(tmp_path), "new", "white-box", "Tracking layer"],
    )
    record_path = (
        tmp_path
        / ".ledger"
        / "archledger"
        / "data"
        / "records"
        / "building_blocks"
        / "block-0013.md"
    )
    record_path.write_text(
        record_path.read_text(encoding="utf-8").replace(
            "\n---\n\n",
            "\nsource_refs:\n  - src/module.py#module\n---\n\n",
            1,
        ),
        encoding="utf-8",
    )

    paths, config, _ = resolve_project_paths(tmp_path)
    repo = ArchitectureRepository(paths, config)
    baseline = scan_workspace(paths, config, reason="baseline")
    source_file.write_text("print('v2')\n", encoding="utf-8")
    (source_dir / "unlinked.py").write_text("print('unlinked')\n", encoding="utf-8")
    current = scan_workspace(paths, config, reason="current")

    changes = diff_source_states(baseline, current)
    resolved = resolve_impacts(
        repo.load_all_records(include_sections=True),
        changes,
        include_draft=True,
        include_superseded=False,
    )

    assert len(resolved.impacted_records) == 1
    impacted = resolved.impacted_records[0]
    assert impacted.id == "block-0013"
    assert impacted.section == "building_block_view"
    assert impacted.matched_refs == ("src/module.py",)
    assert "building_block_view" in resolved.impacted_sections
    assert resolved.unlinked_changed_files == ("src/unlinked.py",)


def test_source_hash_normalizes_line_endings(tmp_path: Path) -> None:
    init_project(tmp_path)
    (tmp_path / "lf.py").write_bytes(b"print('hello')\n")
    (tmp_path / "crlf.py").write_bytes(b"print('hello')\r\n")

    paths, config, _ = resolve_project_paths(tmp_path)
    state = scan_workspace(paths, config, reason="snapshot-test")

    assert state.files["lf.py"].sha256 == state.files["crlf.py"].sha256


def test_source_state_v1_is_rejected(tmp_path: Path) -> None:
    source_state_path = tmp_path / "source-state.json"
    source_state_path.write_text(
        json.dumps(
            {
                "schema": "archledger.source-state.v1",
                "project_uuid": "12345678-1234-1234-1234-123456789abc",
                "project_name": "demo",
                "created_at": "2026-05-20T00:00:00Z",
                "updated_at": "2026-05-20T00:00:00Z",
                "reason": "test",
                "scanner": {"used": "filesystem"},
                "files": {
                    "src/module.py": {
                        "sha256": "abc",
                        "size": 1,
                        "mtime_ns": 1,
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(StorageError, match="Unsupported source-state schema"):
        read_source_state(source_state_path)


def test_source_state_normalizes_backslash_paths(tmp_path: Path) -> None:
    source_state_path = tmp_path / "source-state.json"
    source_state_path.write_text(
        json.dumps(
            {
                "schema": "archledger.source-state.v2",
                "project_uuid": "12345678-1234-1234-1234-123456789abc",
                "project_name": "demo",
                "created_at": "2026-05-20T00:00:00Z",
                "updated_at": "2026-05-20T00:00:00Z",
                "reason": "test",
                "scanner": {"used": "filesystem"},
                "files": {
                    "src\\module.py": {
                        "sha256": "abc",
                    }
                },
                "directories": {
                    ".": {
                        "sha256": "def",
                        "file_count": 1,
                    }
                },
            }
        ),
        encoding="utf-8",
    )

    state = read_source_state(source_state_path)
    assert state is not None
    assert state.schema == "archledger.source-state.v3"
    assert state.version == 1
    assert "src/module.py" in state.files


def init_project(tmp_path: Path) -> None:
    result = runner.invoke(
        app,
        ["--root", str(tmp_path), "init", "--source-format", "markdown"],
    )
    assert result.exit_code == 0
