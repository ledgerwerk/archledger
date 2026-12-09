---
id: concept-0072
type: concept
title: Config discovery and path resolution
schema_version: 4
body_format: markdown
status: accepted
section: cross_cutting_concepts
order: 20
applies_to:
  - Storage Layer
  - CLI Layer
  - Config Layer
source_refs:
  - README.md
  - archledger/storage/paths.py
  - archledger/ledgercore_backend.py
kind: concept
version: 2
---

Archledger delegates project discovery and storage identity to Ledgercore. Ledgercore owns the project manifest at `.ledger/ledger.toml`; Archledger stores stable settings in `.ledger/archledger/config.toml` and authoritative records in `.ledger/archledger/data`. Project layout changes use the explicit `archledger migrate plan/apply project-layout` workflow rather than arbitrary `archledger_dir` paths.

Config parsing is handled by the Config Layer (`config/` subpackage): `config/parse.py` loads and validates the TOML file, `config/model.py` defines typed dataclasses for each configuration domain (source, build, arc42, skill, tracking, ids) and exports shared validation constants, and `config/render.py` generates configuration files via `build_default_project_config()` + `render_project_config()`. Path resolution happens in `storage/paths.py`. The `[ids]` section (config v7+) configures ledger ID prefix, width, segment mode, default segment, and segment map.
