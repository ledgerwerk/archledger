---
schema_version: 2
object_type: release_entry
versioning:
  schema_version: 1
  revision: 1
entry_id: entry-0002
release_version: v0.5.0
kind: added
summary:
  Added a backed-up reset for source-tracking baselines after project identity
  migration
status: accepted
audience: null
scopes: []
source_refs: []
paths:
  - archledger/cli.py
  - archledger/source_tracking.py
  - archledger/storage/source_state.py
  - tests/test_source_tracking.py
issues: []
prs: []
sources:
  - tl:task-0055
contributors: []
breaking: false
internal: false
order: 2
---

The reset reports the old and current project UUIDs and preserves the previous baseline before replacing it.
