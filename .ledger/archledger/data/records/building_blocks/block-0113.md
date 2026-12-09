---
schema_version: 4
id: block-0113
type: black_box
title: Renumber Service
status: proposed
section: building_block_view
level: 1
parent: block-0041
order: 155
interfaces:
  - renumber_project()
location:
  - archledger/renumber.py
fulfilled_requirements: []
risks: []
tags: []
body_format: markdown
source_refs:
  - archledger/renumber.py
  - tests/test_renumber_cli.py
kind: block
version: 2
---

The `renumber` module provides the `renumber_project()` service that replans and optionally applies changes to the ledger ID format across all source files. It supports changing the ID prefix, width, and segment mode.

The renumber workflow plans file renames and reference rewrites across canonical source files in `.ledger/archledger/data`. With `apply=True`, it rewrites contents, uses a two-phase rename to avoid collisions, updates ID-format settings in `.ledger/archledger/config.toml`, and recomputes `storage.yaml` counters under the data root.

When `apply=False` (dry-run, the default), it validates the plan and returns the computed changes without modifying any files. The CLI `renumber` command delegates to this service and formats the result for human or JSON output.

Key data structures: `RenumberResult` (top-level result with old/new format, renamed paths, rewritten files), `RenumberedPath` (old/new ID and path pair), and `RewrittenFile` (path with replacement count).
