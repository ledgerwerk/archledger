---
schema_version: 4
id: diagram-0063
type: diagram
title: Deployment Topology
status: accepted
section: deployment_view
order: 40
diagram_type: unicode
caption: archledger deployment nodes and their relationships
related_records:
  - deploy-0064
  - deploy-0065
  - deploy-0066
  - deploy-0067
  - deploy-0068
tags:
  - deployment
body_format: markdown
kind: diagram
version: 2
---

Archledger has no server component. It runs as a local CLI on developer machines
and CI runners. Ledgercore owns the project manifest at `.ledger/ledger.toml`;
Archledger settings and data are under `.ledger/archledger`.

```textdiagram
┌─ Developer Machine ───────────────────────────────────────────┐
│                                                               │
│  Python 3.11+ (venv / system)                                 │
│       │                                                       │
│  ┌────▼───────────┐   ┌──────────────┐  ┌──────────────────┐ │
│  │ archledger CLI │──>│  Workspace   │  │  Build Output    │ │
│  │ (console       │   │ Ledgercore   │  │ ARCHITECTURE.md  │ │
│  │  script)       │   │ Archledger   │  │  + exports       │ │
│  └────────────────┘   └──────────────┘  └──────────────────┘ │
│       │ optional                                              │
│  ┌────▼────────────────┐                                     │
│  │ pandoc / asciidoctor│                                     │
│  └─────────────────────┘                                     │
└───────────────────────────────────────────────────────────────┘

┌─ CI Runner ──────────────────────────────────────────────────┐
│ Python 3.11+ ──> archledger CLI ──> Build Artifacts        │
└────────────────────────────────┬─────────────────────────────┘
                                 │ publish
                                 ▼
                          ┌──────────────┐
                          │ Docs Hosting │
                          └──────────────┘

┌─ PyPI ──────────────┐
│ archledger wheel    │── pip install ──> Developer Machine
│                     │── pip install ──> CI Runner
└─────────────────────┘
```
