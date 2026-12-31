# BloodTerminal architecture

## Layers

1. **Domain (`workflow.blood`)** — pure, capability-free functions and records.
   - `Item { command: str, exit_code: u64 }`, `Request { query: str, items: Vec<Item> }`, `Response { ok, error, failures, matches, total_commands, success_count, failure_rate_pct, match_count, unique_commands, first_match }` with `@derive(std.Json)` so decode/encode are generated.
   - `plan(req: Request) -> Response`: checks `items.len() <= MAX_ITEMS` with `bloodworks.fits`, then validates each item in one pass. Commands must be non-blank after trimming, at most `MAX_COMMAND_BYTES` (4096) bytes, and `exit_code` must be at most 255. It counts failures, inserts every command into a `Set<str>` for `unique_commands`, appends matching commands (case-sensitive `contains`) in input order, and records `first_match`. After the pass it derives `success_count = n - failures`, `match_count`, `unique_commands = seen.len()` and `failure_rate_pct = (failures * 100 + n / 2) / n` when `n > 0` (half-up rounding, no overflow for `n <= 4096`).
   - `process_json(text) -> str fails { std.json.Bad }`: rejects text over 1 MiB with an encoded `bad("input too large")`, then decodes, plans, encodes.
   - Error responses are constructed by `bad(message)` with all counters and `first_match` zero/empty, keeping the original strings (`invalid history item`, `item limit`).
   - Constants `MAX_ITEMS = 4096`, `MAX_INPUT_BYTES = 1048576`, `MAX_COMMAND_BYTES = 4096`.
2. **CLI (`main.blood`)** — reads stdin up to 1 MiB, calls `process_json`, writes JSON to stdout. Exit codes: 0 success (including `ok:false` validation results), 1 `std.sys.IoError`, 2 `std.Malformed` / `std.Overflow` / `std.json.Bad`. When invoked with arguments, the optional `run <timeout_ms> <absolute-executable> <args...>` mode calls the explicit local runner (`runner.blood`) instead; no shell is involved.
3. **Desktop (`desktop/`)** — separate Blood package depending on `ui` (with FFI allowance) and `bloodworks`.
   - `kernel.blood` is an exact namespace-renamed snapshot of the domain prefix (everything before `pub fn bench_workflow`), verified by the desktop CI workflow.
   - `main.blood`: `Msg { Edit(str), Analyze, LoadSample, Clear }`, `State` with input + status + summary lines, `analyze_summary(input)` returning a `Summary`, and `draw`/`on` for the `ui.Scene`/`ui.View` API. Status line shows `Ready`, `Analysis complete: N commands`, `Invalid JSON`, `Input exceeds 1 MiB`, `Sample loaded`, or the domain error string.
   - `runner.blood` remains for the explicit runner and matches root `runner.blood` under the desktop namespace (CI parity check).
4. **Evaluation (`evals/`)** — `eval.blood` declares `namespace blood_terminal` with `EvalCase`, `EvalReport`, `score_bps`, `threshold_ok`, `responses_equal`, `eval_main`, plus `namespace blood_terminal.eval_app { pub fn main() }` as the binary entry wrapper (Blood requires entries with `needs` to be `main`). `run.py` builds and asserts `pass_rate_bps >= 9000`.
5. **Fixtures (`tests/`)** — `cases.json` golden inputs/expected outputs exercised through the compiled `app` binary by `integration.py` (exact JSON equality), plus malformed inputs must exit 2.

## Semantics

- `failures` = count(items with `exit_code != 0`); `success_count` = count with `exit_code == 0`; both zero on error responses.
- `total_commands` = number of validated items; zero on error.
- `matches` = input-order commands containing the raw query (empty query matches all non-blank commands); `match_count = matches.len()`.
- `unique_commands` = number of distinct exact command strings (`Set<str>`).
- `first_match` = first element of `matches`, or `""` when none.
- `failure_rate_pct` = half-up rounded `failures * 100 / total_commands`; 0 for empty input. Formula `(failures * 100 + n / 2) / n` is overflow-safe for `n <= 4096`.
- Validation order: item count limit first, then per-item checks in input order. Any invalid item discards accumulated counts and returns `bad("invalid history item")`.

## Query rules

No tokenization, regex or normalization: matching is `command.contains(query)` on the raw strings and is case-sensitive. The empty query is accepted and matches every command. Command validation trims only to detect blankness; matching and output use the original text.

## Benchmarks

`bench_workflow` exercises JSON decode/encode on a three-item payload; `bench_history_scan` builds 4096 items and runs `plan` (matching, set insertion, rate math) each step, mixing `match_count`, `unique_commands` and `failure_rate_pct` with `black_box`.

## Dependencies

`bloodworks` core (Git, pinned rev) supplies `bloodworks.fits`. The desktop package additionally uses the sibling `ui` package with `allow_ffi: true` and the `blood_ui_live_relayout_cb` callback allowance.
