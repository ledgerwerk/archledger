---
schema_version: 2
object_type: release_entry
versioning:
  schema_version: 1
  revision: 2
entry_id: entry-0003
release_version: v0.5.0
kind: changed
summary: Changed the minimum supported Python version to 3.11
status: accepted
audience: null
scopes: []
source_refs: []
paths:
  - pyproject.toml
  - .github/workflows/tests.yml
issues: []
prs: []
sources:
  - tl:task-0055
contributors: []
breaking: true
internal: false
order: 3
---

The test matrix covers Python 3.11 through 3.15.
