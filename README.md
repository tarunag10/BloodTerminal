# BloodTerminal

Status: **complete v1.0.0**. Native Blood JSON CLI and desktop app that analyze supplied shell command history: search commands by case-sensitive substring, count failed commands, and report match/unique/failure summaries. It is a history analysis tool, **not a terminal emulator**; the optional `run` subcommand executes one explicitly supplied absolute executable with literal argv (no shell).

Part of [BloodWorks](https://github.com/tarunag10/BloodWorks); consumes immutable core 0.1.1. Requires Blood `0.0.28` and Clang.

## What it does

Input is one JSON object on stdin:

```json
{"query": "<substring>", "items": [{"command": "<text>", "exit_code": 0}]}
```

Output fields (all additive v1.0.0 fields are listed after the original four):

- `ok`: `true` when validation passed, otherwise `false`
- `error`: empty string on success, otherwise the domain error string
- `failures`: count of items with `exit_code != 0` (unchanged)
- `matches`: matching command strings in input order (unchanged)
- `total_commands`: number of supplied history items
- `success_count`: count of items with `exit_code == 0`
- `failure_rate_pct`: rounded half-up percentage of failures out of `total_commands` (0 when there are no items)
- `match_count`: number of matching commands
- `unique_commands`: number of distinct command strings across all items
- `first_match`: first matching command string in input order, or `""` when there are no matches

On validation failure the response is `{ "ok": false, "error": "<reason>", ...counts zero, "matches": [], "first_match": "" }`. Error strings: `"invalid history item"`, `"item limit"`, `"input too large"`.

## Query semantics

The query is a plain, **case-sensitive substring** match against each `command` (`command.contains(query)`). The query is not trimmed and has no separate length limit. An **empty query matches every command**, so `matches` equals all commands in input order and `match_count == total_commands`; with empty `items` the result is empty. Commands are matched as supplied (they are only trimmed to test for blankness).

## JSON contract

Input (stdin for the CLI; see `examples/valid.json`):

```json
{"query":"git","items":[{"command":"git status","exit_code":0},{"command":"git diff","exit_code":1},{"command":"ls","exit_code":0}]}
```

Output (stdout):

```json
{"ok":true,"error":"","failures":1,"matches":["git status","git diff"],"total_commands":3,"success_count":2,"failure_rate_pct":33,"match_count":2,"unique_commands":3,"first_match":"git status"}
```

`examples/invalid.json` shows a domain rejection (`exit_code` 256). CLI exit codes: `0` valid input processed (including `ok: false` domain rejections), `1` I/O failure, `2` malformed JSON or non-UTF-8 input.

## Limits

- `items` length: at most **4096**; longer returns `"item limit"`.
- Input text: at most **1 MiB** (1,048,576 bytes); larger returns `"input too large"`.
- `command`: non-blank after trimming and at most **4096 bytes**; otherwise `"invalid history item"`.
- `exit_code`: `0..=255`; 256 or more returns `"invalid history item"`.
- `failure_rate_pct` uses integer half-up rounding: `(failures * 100 + n / 2) / n` with `n <= 4096`.

## Commands

```bash
blood pkg lock
blood check
blood lint
blood test
blood test --engine native
blood build blood_terminal.main -o app
python3 tests/integration.py
blood bench
python3 evals/run.py
```

Run the CLI directly:

```bash
./app < examples/valid.json
```

## Desktop app

`desktop/` is a native Blood UI mirror of the domain kernel (`desktop/kernel.blood` is a namespace-renamed snapshot of the workflow logic, parity-checked in CI). It provides a header, description, editable JSON field, **Analyze**, **Load sample** and **Clear** buttons, a summary panel with total commands, successful, failures, failure rate, matches, unique commands and first match lines, and a status line.

```bash
cd desktop
blood pkg lock
blood check
blood lint
blood test
blood test --engine native
blood build terminal_desktop.main -o desktop-app
```

## Explicit local command runner (optional, not sandboxed)

`./app run 2000 /usr/bin/printf '%s' 'hello'` launches the supplied absolute executable with literal argv, not a shell. Timeout 1–60000 ms. **Not sandboxed**: uses the caller's account, working directory and environment; only use locally trusted commands. Nonzero child status is data; launch failures exit 2.

## Architecture

- `workflow.blood`: `Item`, `Request`, `Response`, `plan`, `process_json`, benchmarks (`bench_workflow`, `bench_history_scan`).
- `main.blood`: stdin -> stdout JSON CLI with exit-code mapping plus the optional `run` subcommand.
- `workflow_tests.blood`: 20 unit tests for matching, counts, limits, rounding, uniqueness and determinism.
- `desktop/`: UI app (`main.blood`), mirrored kernel (`kernel.blood`), UI tests (`desktop_tests.blood`), optional runner (`runner.blood`).
- `evals/`: held-out evaluation harness (`eval.blood`, `eval_tests.blood`, `cases.json`, `run.py`, `README.md`).
- `tests/`: golden integration fixtures (`cases.json`, `integration.py`).
- `docs/ARCHITECTURE.md`: deeper design notes.

## Evaluation method

`evals/cases.json` holds 17 held-out golden cases (case sensitivity, empty-query behavior, no matches, all/zero failures, rate rounding, exit-code boundaries, command length 4096/4097, duplicates, whitespace). `evals/eval.blood` decodes each case, runs `process_json`, compares the decoded `Response` field-by-field, computes `pass_rate_bps` in basis points (rounded) and prints `{total, passed, failed, pass_rate_bps, failed_ids}`. `python3 evals/run.py` builds the eval binary with `blood build blood_terminal.eval_app.main -o evals/eval_app` and asserts `pass_rate_bps >= 9000`. See `evals/README.md`.

## Limitations

- History analysis only produces aggregate/search results; it does not parse shell syntax, resolve aliases or reconstruct sessions.
- Matching is raw byte substring, case-sensitive, with no regex, fuzzy scoring or tokenization.
- `exit_code` is limited to 0–255; signals are not interpreted separately.
- `unique_commands` counts exact command strings, so whitespace or quoting variants count separately.
- Integer-only percentages with half-up rounding; no floating point.
- Desktop is a local headless-tested prototype, not a production GUI; the `run` subcommand is not sandboxed.

## Blood fleet

Part of the [BloodWorks](https://github.com/tarunag10/BloodWorks) Blood fleet — hub README, [catalog](https://github.com/tarunag10/BloodWorks/blob/main/catalog.json) and the generated [verification ledger](https://github.com/tarunag10/BloodWorks/blob/main/docs/FLEET_VERIFICATION.md).

<details>
<summary>All 30 Blood repositories</summary>

- [BloodWorks](https://github.com/tarunag10/BloodWorks) — hub: catalog, ledger, shared packages
- [Blood-AI-Switchboard](https://github.com/tarunag10/Blood-AI-Switchboard)
- [BloodAPI](https://github.com/tarunag10/BloodAPI)
- [BloodAgentOS](https://github.com/tarunag10/BloodAgentOS)
- [BloodBenchmark](https://github.com/tarunag10/BloodBenchmark)
- [BloodBrowser](https://github.com/tarunag10/BloodBrowser)
- [BloodBuild](https://github.com/tarunag10/BloodBuild)
- [BloodCache](https://github.com/tarunag10/BloodCache)
- [BloodCode](https://github.com/tarunag10/BloodCode)
- [BloodContextForge](https://github.com/tarunag10/BloodContextForge)
- [BloodContract](https://github.com/tarunag10/BloodContract)
- [BloodDB](https://github.com/tarunag10/BloodDB)
- [BloodDeploy](https://github.com/tarunag10/BloodDeploy)
- [BloodDocument](https://github.com/tarunag10/BloodDocument)
- [BloodDrive](https://github.com/tarunag10/BloodDrive)
- [BloodEvidence](https://github.com/tarunag10/BloodEvidence)
- [BloodFlow](https://github.com/tarunag10/BloodFlow)
- [BloodGit](https://github.com/tarunag10/BloodGit)
- [BloodInference](https://github.com/tarunag10/BloodInference)
- [BloodLegalLint](https://github.com/tarunag10/BloodLegalLint)
- [BloodObserve](https://github.com/tarunag10/BloodObserve)
- [BloodQueue](https://github.com/tarunag10/BloodQueue)
- [BloodReason](https://github.com/tarunag10/BloodReason)
- [BloodRegulatory](https://github.com/tarunag10/BloodRegulatory)
- [BloodResearch](https://github.com/tarunag10/BloodResearch)
- [BloodStudio](https://github.com/tarunag10/BloodStudio)
- [BloodTerminal](https://github.com/tarunag10/BloodTerminal)
- [BloodTest](https://github.com/tarunag10/BloodTest)
- [BloodTransaction](https://github.com/tarunag10/BloodTransaction)
- [BloodVector](https://github.com/tarunag10/BloodVector)

</details>

## License

MIT, see `LICENSE`.
