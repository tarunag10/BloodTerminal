# BloodTerminal native desktop command runner

Edit the JSON argv and timeout, then explicitly click Run command. Only absolute executables are accepted; literal argv is passed without implicit shell expansion. The GUI limits blocking runs to two seconds and displays capture. **Not sandboxed**: the executable runs as the caller and inherits the caller's environment; use trusted commands only. This is not a PTY terminal emulator. Headless test verification is not a live GPU test. See root README for measured host process latency.

```sh
cd desktop
blood pkg lock
blood test
blood build terminal_desktop.main -o desktop-app
./desktop-app
```
