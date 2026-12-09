---
schema_version: 4
id: diagram-0035
type: diagram
title: System Context
status: accepted
section: context_and_scope
order: 10
diagram_type: unicode
caption: archledger system context showing external actors and adjacent systems
related_records:
  - context-0034
  - context-0036
  - context-0037
  - context-0038
tags:
  - context
body_format: markdown
kind: diagram
version: 2
---

Archledger operates as a local CLI tool. Project registration is in `.ledger/ledger.toml`, stable settings are in `.ledger/archledger/config.toml`, and authoritative records are in `.ledger/archledger/data`. Optional converter tools (pandoc, asciidoctor) are invoked as subprocesses for non-native export formats.

```textdiagram
┌───────────┐  ┌──────────────┐  ┌──────────────┐
│ Developer │  │ Coding Agent │  │ CI Pipeline  │
└─────┬─────┘  └──────┬───────┘  └──────┬───────┘
      │               │                 │
      └───────────────┼─────────────────┘
                      ▼
           ┌─────────────────────┐
           │   archledger CLI    │
           │  (Typer entrypoint) │
           └─────┬─────────┬─────┘
                 │         │
      ┌──────────▼───┐ ┌───▼──────────────┐
      │  Workspace   │ │  Build Output    │
      │ Ledgercore   │ │ ARCHITECTURE.md  │
      │ Archledger   │ │  + exports       │
      └──────────────┘ └───┬──────────┬────┘
                             │          │
                      ┌──────▼───┐ ┌───▼───────────┐
                      │  pandoc  │ │ asciidoctor   │
                      │ optional │ │   optional    │
                      └──────────┘ └──────────────┘
```
