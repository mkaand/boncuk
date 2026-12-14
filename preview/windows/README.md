# Boncuk Windows preview

Version 0.0.8 combines initial rest-pose support and autonomous behavior. The native C# / WPF GUI uses Windows .NET Framework without PowerShell at runtime. It is unsigned.

1. Extract the complete private preview package and double-click `Boncuk.exe`. Keep the `frames/` (24 PNGs, 00–23) and `rest/` directories beside the EXE.
2. Boncuk automatically alternates walking and rest states. The tray menu has Autonomous, Demo Mode, Animation (manual poses), Pause and Quit. Right-click the pet to toggle pause.
3. Demo Mode cycles all six states; choose Autonomous to restore random behavior. Manual selections remain until a new mode is selected.

Private assets: each PNG is 240×176. The rest directory contains seated-00/01, loaf-00/01, sleep-00/01/02/03, stretch-00 and belly-00 (all .png). No owner photos or Yoko art included. Assets are not part of public CI artifacts.

`--validate` checks all required PNG files; `--self-test` additionally tests tray icon, gait constants and seeded behavior logic. CI uses synthetic fixtures only.

The accepted 24-frame v0.0.6 walk remains at 30 ms and 2 DIP per pose. Rest poses have blinking or subtle breathing; stretch and belly-up are static poses for now. State changes are direct cuts, not finished transition animations. Primary display only; left-facing artwork mirrored. Native GUI, performance and the new asset transitions remain NOT TESTED until physical acceptance. See [Windows acceptance](../../docs/WINDOWS_ACCEPTANCE.md).
