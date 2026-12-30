# BloodTerminal

Experimental native Blood CLI. Search supplied command history, count failed commands, and return matching command strings. This is a history analysis CLI, not a terminal emulator or command executor.

Part of [BloodWorks](https://github.com/tarunag10/BloodWorks); consumes immutable core 0.1.1. Requires Blood 0.0.26 and Clang. This is not a completed desktop application.

```sh
blood pkg lock
blood pkg fetch
blood check
blood lint
blood test --engine native
blood build blood_terminal.main -o app
python3 tests/integration.py
blood bench
```

Send one JSON object on stdin; see tests/cases.json for examples. Input is capped at 1 MiB and at 4096 items. Malformed input exits 2; domain rejection returns ok=false. Benchmark measures the small supplied JSON fixture, not a full application.

## Explicit local command runner (experimental)

`./app run 2000 /usr/bin/printf '%s' 'hello'` launches the explicitly supplied absolute executable with literal argv, not a shell. Timeout 1–60000 ms, max 128 words and 4096 bytes each. JSON reports exit status, timing, stdout/stderr (returned capture truncated to 1 MiB per stream), and timeout. Nonzero child status is reported as data; launch failures exit 2. The underlying Blood process service has its own capture limits. **This is not sandboxed**: uses the caller's account, working directory and environment; only use locally trusted commands. No interactive PTY or terminal emulator yet.
