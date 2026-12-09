---
id: block-0042
type: black_box
title: CLI Layer
schema_version: 4
body_format: markdown
status: accepted
section: building_block_view
level: 1
parent: block-0041
order: 10
interfaces:
  - archledger console script (stdin/stdout)
location:
  - archledger/cli.py
  - archledger/cli_formatting.py
  - archledger/cli_payloads.py
  - archledger/launcher.py
fulfilled_requirements: []
risks: []
tags: []
source_refs:
  - archledger/cli.py
  - archledger/cli_formatting.py
  - archledger/cli_payloads.py
  - archledger/launcher.py
  - docs/cli.md
  - tests/test_refactoring_regression.py
  - path: skills/archledger/SKILL.md
    reason: External skill documentation updated for renumber and ID format commands
  - path: tests/test_cli_canonical_aliases.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_cli_contract.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_command_inventory.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_migration_apply.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_migration_cleanup.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_migration_compatibility_aliases.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_migration_identity_policy.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_migration_plan.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_migration_plan_io_strict.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_migration_recovery.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_migration_status.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_root_cli_contract.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
  - path: tests/test_storage_topology_cli.py
    role: validates
    reason: Regression coverage for Archledger CLI command contracts.
kind: block
version: 16
---

The Typer-based CLI exposes project setup and inspection (`init`, `status`,
`paths`, `schema`, `list`, `show`, `read`), lifecycle and integrity operations
(`new`, `seed`, `check`, `archive`, `doctor`, `renumber`), document builds,
focused `context` and `trace`, and grouped commands for source tracking,
migration, profiles, record mutations, references, links, acceptance criteria,
and scopes.

Commands resolve project configuration, invoke domain services, and return
human-readable output or a stable JSON envelope selected by the root `--json`
option. `cli_payloads.py` shapes reusable payloads and `cli_formatting.py`
formats human output.

Record mutation commands accept typed metadata through positional compatibility,
`--json-value`, `--string-value`, or `--from-file`. `record export` and `record apply` support complete-document editing. Every target mutation snapshots the
original text, validates the result through the Repository, and restores the
original on failure. Source migration and ID renumbering retain explicit dry-run
or apply boundaries for destructive changes.
