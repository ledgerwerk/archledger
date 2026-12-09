---
schema_version: 4
id: runtime-0118
type: runtime_scenario
title: Renumber ledger IDs
status: proposed
section: runtime_view
order: 60
participants:
  - CLI Layer
  - Renumber Service
  - ID Segment Resolution
  - Config Layer
  - Storage Layer
trigger:
  User invokes `archledger renumber` with optional prefix/width/segment-mode
  options
result:
  All architecture files in the canonical data mount are renamed and rewritten; Archledger configuration and storage counters are updated.
body_format: markdown
source_refs:
  - archledger/cli.py
  - archledger/renumber.py
  - tests/test_renumber_cli.py
kind: runtime
version: 2
---

1. User invokes `archledger renumber --id-prefix <new>` and/or `--id-width <n>` and/or `--id-segment-mode <mode>`.
2. CLI validates options and delegates to `renumber_project()` in `renumber.py`.
3. The renumber service collects all numbered source files from sections, records, and archive directories, parsing each with the current `LedgerIdFormat`.
4. For each file, it computes the new ID using the new format and segment resolution from `id_segments.py`.
5. It builds a rename plan and a rewrite plan (finding all ID references across all source files).
6. It validates no duplicate source IDs and no target collisions.
7. Without `--apply`: returns the plan as JSON or formatted text and exits.
8. With `--apply`: rewrites file contents, renames files via a two-phase temp strategy, updates `.ledger/archledger/config.toml`, and recomputes the data-root `storage.yaml` counters.
9. CLI outputs the summary of renamed files and rewritten references.
