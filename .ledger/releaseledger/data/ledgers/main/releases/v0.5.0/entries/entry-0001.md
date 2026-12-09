---
schema_version: 2
object_type: release_entry
versioning:
  schema_version: 1
  revision: 1
entry_id: entry-0001
release_version: v0.5.0
kind: added
summary:
  Added a best-effort Git diff summary to build results, scoped to the Archledger
  workspace
status: accepted
audience: null
scopes: []
source_refs:
  - tl:task-0055
paths:
  - archledger/cli.py
  - archledger/render.py
  - archledger/source_tracking.py
  - tests/test_build.py
  - tests/test_source_tracking.py
issues: []
prs: []
sources: []
contributors: []
breaking: false
internal: false
order: 1
---

JSON always includes git_diff_stat as a string or null. The summary includes only unstaged changes to tracked files under the workspace root.
