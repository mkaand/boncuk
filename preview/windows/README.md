# Boncuk Windows preview

Version 0.0.4 is an experimental walking-only C# / WPF prototype, compiled as a Windows GUI executable by GitHub Actions. It uses the Windows .NET Framework and does not require PowerShell at runtime or an execution-policy change.

1. Extract the CI artifact containing `Boncuk.exe`.
2. Place the twelve original or authorized 240x176 transparent PNGs named `00.png` through `11.png` in the `frames/` folder beside the EXE. Boncuk's private preview art is supplied separately; no inherited Yoko images or owner photographs are packaged.
3. Double-click `Boncuk.exe`. Right-click the cat to pause/resume or use the tray menu to pause/resume/quit.

The `--validate` argument loads and checks the twelve PNG files without opening the desktop window; its process exit code is 0 on success, 1 on failure. CI uses synthetic fixtures and checks valid, missing and invalid-size inputs. Those fixtures are excluded from the artifact.

The accepted amber paw icon is retained. This candidate uses twelve newly generated, ground-registered frames, 80 ms per frame, 50 DIP/s walking speed and 20 ms movement updates. Natural gait is not yet verified. See [Windows acceptance](../../docs/WINDOWS_ACCEPTANCE.md).

Current limits: primary display only; walking in the opposite direction is mirrored; no idle animation or complete shared DeskLoaf runtime yet. The executable is unsigned. Native interactive acceptance and performance measurements require a real Windows desktop. The old PowerShell prototype is retained for reference only and is not required by the EXE.
