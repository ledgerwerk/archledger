---
id: runtime-0060
type: runtime_scenario
title: Initialize a new project
schema_version: 4
body_format: markdown
status: accepted
section: runtime_view
order: 30
participants:
  - CLI Layer
  - Repository Layer
  - Storage Layer
trigger: User invokes `archledger init` in a project directory
result:
  Ledgercore project registration and Archledger configuration are present; the canonical data mount has 12 section files and 16 record directories.
source_refs:
  - archledger/cli.py
  - archledger/config/render.py
  - tests/test_init_cli.py
kind: runtime
version: 2
---

1. Ledgercore discovers the project manifest at `.ledger/ledger.toml` and resolves the Archledger project mount.
2. The CLI collects initialization options for build, diagrams, arc42 metadata, source tracking, and ledger ID format.
3. The CLI constructs a validated `ProjectConfig` and writes stable settings to `.ledger/archledger/config.toml`.
4. The repository initializes the canonical data mount at `.ledger/archledger/data`, including section files and record directories.
5. The repository writes `storage.yaml` metadata under the data root.
6. The project is ready for record creation with the configured ledger ID format.
