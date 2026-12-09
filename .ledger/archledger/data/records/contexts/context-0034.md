---
id: context-0034
type: context_interface
title: Source repository
schema_version: 4
body_format: markdown
status: accepted
section: context_and_scope
order: 10
context_kind: technical
partner: Source repository
inputs:
  - Ledgercore project manifest at .ledger/ledger.toml
  - Archledger settings at .ledger/archledger/config.toml
  - Architecture records under .ledger/archledger/data
outputs:
  - Generated architecture document at configured output path
  - Updated record files (new, edited)
channels:
  - Local filesystem
source_refs:
  - archledger/section_rendering.py
  - tests/test_build.py
kind: context
version: 2
---

The source repository uses Ledgercore project discovery and the canonical Archledger layout: project identity and registration in `.ledger/ledger.toml`, stable settings in `.ledger/archledger/config.toml`, and authoritative records under `.ledger/archledger/data`. Archledger reads these records and writes the generated architecture document to the configured build output path or an explicit output path.
