# Changelog

## v1.0.0 (2026-12-31)

- Toolchain pinned to Blood `0.0.28` (root + desktop packages, CI workflows and SHA-256).
- Domain completion: added `total_commands`, `success_count`, `failure_rate_pct`, `match_count`, `unique_commands`, `first_match`; preserved existing `ok`, `error`, `failures`, `matches` semantics and error strings.
- Validation: item limit 4096, input text limit 1 MiB (`input too large`), command non-blank and at most 4096 bytes, `exit_code` at most 255; empty query matches all commands (documented).
- `workflow_tests.blood`: 20 tests covering matching, case sensitivity, ordering, boundaries, limits, rounding, uniqueness and determinism.
- Desktop app expanded into a history analysis UI: header, description, editable input, Analyze / Load sample / Clear buttons, summary panel (total, successful, failures, failure rate, matches, unique commands, first match) and status line; 8 UI tests; `desktop/kernel.blood` mirrors the domain.
- Evaluation harness in `evals/` (17 held-out cases, scorer helpers, native eval binary, Python runner, 5 scorer tests).
- Benchmarks: kept `bench_workflow`, added `bench_history_scan`.
- Integration fixtures expanded to 12 cases; docs (`README.md`, `CONTRIBUTING.md`, `docs/ARCHITECTURE.md`, `desktop/README.md`, `evals/README.md`), examples, `LICENSE`, `CHANGELOG.md`.

## v0.2.0

- Native desktop local command runner and explicit `run` subcommand (`runner.blood`), toolchain 0.0.26.

## v0.1.0

- Initial experimental BloodTerminal history analysis CLI: `Item`/`Request`/`Response`, `plan`, `process_json`, 3 workflow tests and integration fixtures.
