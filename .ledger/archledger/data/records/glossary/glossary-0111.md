---
id: glossary-0111
type: glossary_term
title: Source State
schema_version: 4
body_format: markdown
status: accepted
section: glossary
order: 70
term: Source State
definition:
  A SHA-256 baseline snapshot used by `archledger source changed` to detect
  modified, added, deleted, and possibly renamed files. It is stored at the
  configured `tracking.state_file` under `.ledger/archledger/data` (default path
  `.ledger/archledger/data/source-state.json`).
source_refs:
  - README.md
  - docs/agent-workflow.md
kind: glossary
version: 3
---

A source state is the JSON baseline written by `archledger source snapshot`. It is stored at the configured `tracking.state_file` under the canonical data root `.ledger/archledger/data` (default `.ledger/archledger/data/source-state.json`). File entries persist normalized SHA-256 content hashes only; mtimes and file sizes are deliberately not stored. Directory hashes are derived from child file hashes.
