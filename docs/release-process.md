# Release process

This checklist is for maintainers preparing a beta or public release. Complete the end-to-end gate from a clean checkout after all intended source, documentation, changelog, and generated architecture changes have been committed. Do not tag or publish until every required gate passes.

## End-to-end release gate

Install the development and documentation dependencies, then run the full project, architecture, drift, and documentation checks:

```{code-block} bash
python -m pip install -e ".[dev,docs]"
python -m pytest -q
python -m ruff check .
python -m ruff format --check .
python -m mypy archledger tests
archledger --root . --json check --strict
archledger --root . --json source changed --fail-on-unlinked
python -m sphinx -W -b html docs docs/_build/html
archledger --root . build --format markdown
git diff --exit-code -- ARCHITECTURE.md
```

A successful source-tracking command may report changed files. Review each path and impacted record. A non-empty report is acceptable only when all changes are understood and no required architecture update remains. Do not create a snapshot merely to silence unresolved drift. The architecture build must leave the committed `ARCHITECTURE.md` unchanged.

## Build and metadata validation

Build the distribution artifacts and verify their metadata:

```{code-block} bash
rm -rf dist build *.egg-info
python -m build
python -m twine check dist/*
```

## Installed-wheel smoke test

Verify the built wheel outside the source checkout. Installing the wheel should resolve its declared runtime dependencies from the configured package index, as it would for users:

```{code-block} bash
python -m venv /tmp/archledger-wheel-test
/tmp/archledger-wheel-test/bin/python -m pip install dist/*.whl
/tmp/archledger-wheel-test/bin/python -I - <<'PY'
import importlib.metadata
import archledger

assert importlib.metadata.version("archledger") == archledger.__version__
print(archledger.__version__)
PY
workdir="$(mktemp -d)"
cd "$workdir"
/tmp/archledger-wheel-test/bin/archledger --version
/tmp/archledger-wheel-test/bin/archledger init --source-format markdown
/tmp/archledger-wheel-test/bin/archledger seed arc42-minimal
/tmp/archledger-wheel-test/bin/archledger record create requirement "Release smoke" --status accepted
/tmp/archledger-wheel-test/bin/archledger build --format markdown
/tmp/archledger-wheel-test/bin/archledger --json record read --body
```

## Converter-backed release confidence

If the release promises converter-backed exports, run the optional integration coverage in an environment with the required tools installed:

```{code-block} bash
python -m pytest -q -m integration tests/test_converter_integration.py
```

Do not treat skipped tests or missing converters as passing evidence for a converter-backed release.

## Release decision

Before tagging or publishing:

1. Confirm `docs/changelog.md` contains the approved release entry.
2. Confirm CI is green across the supported Python 3.11 through 3.15 matrix.
3. Confirm the built artifact version matches `archledger.__version__` when installed.
4. Confirm the installed console script works outside the repository checkout.
5. Confirm all required gates above passed and the release has maintainer approval.
