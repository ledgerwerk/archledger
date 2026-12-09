---
id: constraint-0032
type: constraint
title: Python 3.11+ runtime
schema_version: 4
body_format: markdown
status: accepted
section: architecture_constraints
order: 40
category: technical
impact:
  All user-facing functionality is exposed through Typer CLI commands. No GUI,
  no web API.
source_refs:
  - pyproject.toml
  - archledger/storage/paths.py
  - tests/test_paths.py
kind: constraint
version: 2
---

Archledger requires Python >= 3.11, as declared in `pyproject.toml`. CI tests supported runtime versions from Python 3.11 through 3.15. Python 3.11 is the minimum for the standard-library `tomllib` parser and the current dependency set.
