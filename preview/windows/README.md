# Boncuk Windows preview

The Windows alpha adds anchored 180/300 ms pose blends to the autonomous and interaction preview. The canonical version is in [VERSION](../../VERSION). The native C# / WPF GUI uses Windows .NET Framework without PowerShell at runtime. It is unsigned.

1. Extract the complete CI preview package and double-click `Boncuk.exe`. The EXE contains all 40 sprite resources; no external asset directories are needed. Keep license and documentation when redistributing.
2. Boncuk automatically alternates walking and rest states. The tray menu has Autonomous, Demo Mode, Animation (manual poses), Pause and Quit. Right-click the pet to toggle pause. Left-click in Autonomous mode to trigger a short seated blink reaction. Drag horizontally along the taskbar to reposition the pet. Hide/Show in the tray suspends/resumes the window and timer without advancing behavior.
3. Demo Mode cycles all eight states; choose Autonomous to restore random behavior. Manual selections remain until a new mode is selected.

## Settings

Open Settings from the tray. Size changes preserve the relative stride; activity changes future walk/rest durations, not the gait speed at a given size. Save stores preferences in `%LOCALAPPDATA%/Boncuk/preferences.ini`; Cancel makes no changes. Defaults resets the dialog fields before saving. System/Light/Dark changes the settings window only; system appearance is sampled when it opens or selection changes. Always-on-top and click reaction are optional. Optional startup is controlled separately from the tray. No network access is added. The same paw icon is embedded in the EXE. The preview includes SHA256SUMS.txt and build-info.json; Authenticode status is NotSigned. See the repository code signing policy.

Published original Boncuk assets: each PNG is 240×176. The rest directory contains seated-00/01, loaf-00/01, sleep-00/01/02/03, stretch-00 and belly-00 (all .png). No owner photos or Yoko art included. The owner authorized public pixel-art publication on 2026-12-14. The 40 PNGs and Git blob manifest are tracked here; CI validates and packages them.

`--validate` checks all required PNG files; `--self-test` additionally tests tray icon, gait constants and seeded behavior logic. CI uses a separate non-distributed fixture executable for negative tests, verifies all 40 embedded resource hashes against the published PNGs, and runs the final executable's diagnostic modes without any asset directories. Normal launch allows one instance per user/session. Paused and settings polling is 4 Hz; hidden timers remain stopped. CI includes a local diagnostic workload report; physical desktop resource measurements remain pending.

The accepted 24-frame v0.0.6 walk remains at 30 ms and 2 DIP per pose at 100% size. Rest poses have blinking or subtle breathing; stretch and belly-up each use a 12-frame motion clip derived from the original embedded pose at load time. Stretch plays once over 1.8 seconds then holds its base pose; belly-up repeats every 1.5 seconds. Ground rows are unchanged. Full roll and anatomical transitions remain pending. State changes use a single premultiplied raster blend with anchored movement: 300 ms between walking and seated, 180 ms otherwise. Interrupted blends start from the displayed raster. Walking exits on the exact cycle boundary even when a dispatcher tick is delayed. Manual selections while paused or hidden snap to the chosen pose. Full anatomical transition artwork is still pending. Experimental display selection in Settings; unavailable displays fall back to primary. Mixed-DPI and hotplug behavior require desktop acceptance. Left-facing artwork mirrored. Native GUI interactions, performance and the new asset transitions remain NOT TESTED until physical acceptance. See [Windows acceptance](../../docs/WINDOWS_ACCEPTANCE.md).

## Optional startup

Tray > Start with Windows > Enable for this copy registers the current executable path in the current user's Run key after confirmation. It is never enabled automatically. Keep the executable in a permanent folder. If moved, explicitly select Update path to this copy. Disable removes only Boncuk's startup entry. Windows may independently block or disable startup; the menu reports registration, not guaranteed execution. No administrator rights required. About Boncuk displays version and credits.

## Grooming and cardboard box

Groom uses four distinct original sprite poses with a 2.2-second loop. Box uses two original compositions with the loaf sprite inside an open cardboard box and a 5-second blink cycle. Both work in Autonomous, Demo and manual selection. Full box entry/exit and anatomically interpolated grooming remain pending; physical visual acceptance is not tested.

## Fullscreen and diagnostics

Settings > Hide during fullscreen applications (experimental) is off by default. When enabled, Boncuk checks the foreground window geometry on the selected monitor every 500 ms. A covering foreground window suspends the animation and hides Boncuk; normal foreground windows restore it unless manually hidden. This is a geometry heuristic, not an exclusive-fullscreen API; borderless windows, auto-hidden taskbars and mixed DPI need physical validation. No window title or process name is stored or transmitted.

Run `Boncuk.exe --benchmark report.txt` to measure asset load and 20 transition clips locally without opening the desktop pet. The supplied path is overwritten. The report includes elapsed milliseconds, process CPU time, working set and private bytes at the end of the workload. CI packages benchmark.txt; this is not a measurement of idle desktop or GPU performance. See the [batch acceptance checklist](../../docs/WINDOWS_BATCH_ACCEPTANCE.md).

## Live desktop resource measurement

Tray > Diagnostics > Measure resources (60 seconds) starts an explicit process measurement. Select the desired manual animation, pause or hide before starting; the report remains available in View last report after completion. Cancel discards the active measurement. The report shows elapsed time, sample count, starting state, whether a sampled state changed, CPU percentage normalized across logical processors, and sampled working-set/private-memory ranges in MiB. It includes sampling overhead. No GPU measurement or machine identifiers; no files, automatic clipboard access or network. The report is in memory until replaced or exit. Use the report for A11, not the CI benchmark.

## Windows performance batch (v0.2.0-alpha.10)

Deadline-based animation scheduling preserves the accepted gait timing. Animation timers stop while paused, hidden, dragging and in settings. Visible work-area geometry is checked independently once per second. Derived stretch/belly motion is generated on demand with a one-clip cache. An unavailable selected monitor is retained when saving unrelated settings. Diagnostics reports animation tick and sprite update counts alongside CPU/RAM. Physical resource improvements, actual smoothness and mixed-DPI behavior remain acceptance items.

## Walk contour correction (v0.2.0-alpha.11)

The original walk PNGs are unchanged. `walk-contour-mask.txt` contains 24 Base64 rows of sorted little-endian unsigned 16-bit pixel indices (y*240+x). The selected 544 originally nontransparent pixels are cleared only in the reviewed hind-leg/belly, foreleg edge and rear-body edge regions. WPF applies the mask on real embedded sprite load; the portable exporter uses the identical mask before mirroring. Paw/ground rows, gait duration and stride remain unchanged. Synthetic fixture PNGs are not modified. Visual acceptance on light and dark backgrounds is pending.

## Final rendering optimization candidate (v0.2.0-alpha.12)

Sprites are materialized once into frozen Pbgra32 buffers; the original PNGs and alpha.11 contour correction remain unchanged. Overdue logical walk steps are calculated individually but only the final position/facing is presented per dispatcher tick. Diagnostics now includes first/last/mean working set and private memory, managed memory and GC collection counts without forcing collection. These metrics help distinguish residency fluctuations from managed allocation growth. Physical resource and visual acceptance remain pending; no guaranteed memory reduction is claimed.

## Alpha.13 residual seam correction

The owner reported remaining dark artifacts in alpha.12. The fixed mask now removes 707 original nontransparent pixels: the prior 544 plus 163 lower-body edge pixels selected by a disk-radius-five morphological opening, dark/partially transparent pixel restriction, and limited regions. Both WPF and portable export use the same mask. Original PNGs, ground rows, frame cadence and stride are unchanged. Physical visual verification is still required.

The alpha.13 candidate additionally retints 1,559 opaque dark boundary pixels with nearby interior fur colors. The exported walking atlas had zero fractional alpha pixels before retinting. The color pass changes no alpha, no ground rows, no pixels outside reviewed regions and no cadence. Physical visual acceptance remains open.

## Native Windows development

The WPF standalone EXE now has a Character menu with `Default Cat: Boncuk` and `Custom` (import a compatible cat ZIP, select for next launch). Built-in sprites remain embedded and cannot be replaced by imports. The native loader checks the fixed embedded portable contract and bounded ZIP/PNG content without extracting arbitrary paths. The Windows library stores validated archives under the current user's local app data and uses an archive SHA-256 identity, not the reference Python library's manifest identity. Invalid selection falls back to Boncuk; normal quit/relaunch is explicit. Native loader CI uses synthetic alternate artwork and rejects malformed archives; interactive physical acceptance remains pending. The current importer requires prepared nine-clip portable v1 artwork, not a raw photograph or automatic AI generation. GNOME and AppKit integration is pending.
