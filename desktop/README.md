# BloodTerminal native desktop app

A small native Blood UI over the BloodTerminal domain kernel. It searches supplied command history, counts failures and summarizes matches; it does not execute commands or open a terminal.

## Features

- Header and short description.
- Editable JSON input field (pre-filled with a built-in history example).
- **Analyze** — validates the input and fills the summary panel; shows the domain error string (`invalid history item`, `item limit`, `input too large`) on domain errors, `Invalid JSON` on malformed input, `Input exceeds 1 MiB` on oversized text.
- **Load sample** — restores the built-in sample JSON.
- **Clear** — empties the input and resets the summary.
- Summary panel lines: total commands, successful, failures, failure rate, matches, unique commands, first match and a status line.

## Layout

- `main.blood`: `Msg`, `State`, `analyze_summary`, `analyze`, `draw`, `on`, `main`, plus the built-in sample.
- `kernel.blood`: namespace-renamed snapshot of the root `workflow.blood` domain prefix (parity-checked in CI).
- `desktop_tests.blood`: headless UI tests for initial state, edit, analyze, malformed/invalid/cap errors, error reset, clear and load sample.
- `runner.blood`: optional explicit local command runner (kept in parity with root `runner.blood`; not used by the summary UI).

## Commands

```sh
cd desktop
blood pkg lock
blood check
blood lint
blood test
blood test --engine native
blood build terminal_desktop.main -o desktop-app
./desktop-app
```

Headless test verification is not a live GPU test; `desktop/package.blood` permits the `ui` FFI callback used by the layout harness.
