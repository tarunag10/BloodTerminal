# Contributing to BloodTerminal

Thanks for helping improve BloodTerminal.

## Setup

- Install Blood `0.0.28` (`anomalyco/blood` release `v0.0.28`) and a C compiler (`clang`).
- Run `blood pkg lock` in the repository root and in `desktop/` to fetch dependencies.

## Local checks

Run these before every commit (CI runs the same set):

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

Desktop changes additionally require, from `desktop/`:

```bash
blood pkg lock
blood check
blood lint
blood test
blood test --engine native
```

## Rules

- `blood lint` must report 0 findings; `blood check` must pass.
- Keep the JSON contract backward compatible: existing fields (`ok`, `error`, `failures`, `matches`) keep their meaning. New fields are additive.
- Preserve exact existing error strings (`invalid history item`, `item limit`); document any new ones.
- Keep integer math overflow-safe (use `bloodworks.fits` for counts) and avoid floating point.
- Keep `process_json(text: str) -> str fails { std.json.Bad }` signature unchanged.
- Empty-query semantics stay "matches every command"; matching stays case-sensitive substring.
- If you change `workflow.blood`, regenerate `desktop/kernel.blood` as the namespace-renamed prefix up to `pub fn bench_workflow` (CI verifies exact parity). If you change `runner.blood`, regenerate `desktop/runner.blood`.
- Add or update tests in `workflow_tests.blood`, `desktop/desktop_tests.blood` and `evals/eval_tests.blood`, plus golden cases in `tests/cases.json` / `evals/cases.json` when behavior changes.
