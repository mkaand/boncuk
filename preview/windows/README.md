# Boncuk Windows preview

Version 0.0.2 (OP-001: 6/6 PASS) was the accepted walking-only baseline. The development version 0.0.3 is an experimental C# / WPF prototype, compiled as a Windows GUI executable by GitHub Actions. It uses the Windows .NET Framework and does not require PowerShell at runtime or an execution-policy change.

1. Extract the CI artifact containing `Boncuk.exe`.
2. Place the six original or authorized 240x176 transparent PNGs named `00.png` through `05.png` in the `frames/` folder beside the EXE. Boncuk's private preview art is supplied separately; no inherited Yoko images or owner photographs are packaged.
3. Double-click `Boncuk.exe`. Right-click the cat to pause/resume or use the tray menu to pause/resume/quit.

The `--validate` argument loads and checks the six PNG files without opening the desktop window; its process exit code is 0 on success, 1 on failure. CI uses synthetic fixtures and checks valid, missing and invalid-size inputs, optional idle sets, and a seeded activity-cycle self-test (`--self-test`). Those fixtures are excluded from the artifact.

Optional seated idle: place three 240x176 transparent PNGs (open eyes, half-closed eyes, closed eyes) named 00.png through 02.png in frames/idle/. A complete set enables autonomous walking (6–12 seconds) and seated rest (12–30 seconds), with occasional blinks. Use the tray's Autonomous mode toggle to return to walking-only. Missing idle directory retains v0.0.2 behavior; an incomplete set is rejected. These defaults are provisional and do not represent the full upstream runtime contract.

Current limits: primary display only; walking in the opposite direction is mirrored; no complete shared DeskLoaf runtime yet. The executable is unsigned. Native interactive acceptance and performance measurements require a real Windows desktop. The old PowerShell prototype is retained for reference only and is not required by the EXE.
