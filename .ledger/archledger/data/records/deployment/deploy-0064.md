---
id: deploy-0064
type: infrastructure
title: Local development
schema_version: 4
body_format: markdown
status: accepted
section: deployment_view
level: 1
parent: null
order: 10
environment: development
maps_building_blocks:
  - CLI Layer
  - Repository Layer
  - Storage Layer
  - Render Layer
source_refs:
  - pyproject.toml
  - docs/index.md
kind: deploy
version: 3
---

Developer machine with Python >= 3.11. Archledger is installed via `pip install -e .` in a virtual environment. The project root has a Ledgercore manifest at `.ledger/ledger.toml`, stable settings at `.ledger/archledger/config.toml`, and authoritative Archledger data in `.ledger/archledger/data`. No network access, database, or server process is required.
