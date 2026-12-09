---
id: content-0002
type: section
section: architecture_constraints
title: Architecture Constraints
schema_version: 4
body_format: markdown
order: 20
status: accepted
kind: content
version: 2
---

Archledger supports Python >= 3.11 and tests Python 3.11 through 3.15 in CI. Markdown and AsciiDoc are first-class source formats with YAML front matter, storage is filesystem-only (no database), Typer provides the CLI, and optional external converters (pandoc, asciidoctor) support multi-format exports. These constraints keep the tool lightweight, portable, and easy to automate.
