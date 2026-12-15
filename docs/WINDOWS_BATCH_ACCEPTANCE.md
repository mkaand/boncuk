# Windows batch acceptance (alpha.10)

Status: OWNER ACCEPTED, OP-006, 2026-12-16. All 12 groups passed by owner report. A01 SmartScreen warning persists (unsigned preview). A10 startup confirmed separately. A11 all four measurements completed. See [accepted baseline](WINDOWS_OP006_BASELINE.md). Group acceptance does not independently establish each monitor/DPI combination or verify the owner's exact hash-check procedure.

| ID | Check | Expected |
| --- | --- | --- |
| A01 | Extract only Boncuk.exe; verify SHA256 against SHA256SUMS.txt | Hash matches; no companion sprite folders needed |
| A02 | Launch, observe SmartScreen, version and tray icon | Paw icon and correct About version; record exact security prompt, no security policy changes |
| A03 | Demo Mode | Observe all eight states, no disappearance, severe sprite jump or floor drift |
| A04 | Autonomous for 5 minutes | Natural variety; walk matches accepted v0.0.6 at 100% size |
| A05 | Click, drag, pause/resume, hide/show | Responses correct; no spontaneous resume while manually hidden |
| A06 | Settings: size, activity, appearance, topmost, click | Save persists through restart, Cancel does not change settings |
| A07 | Second launch | One Boncuk instance remains |
| A08 | Select second screen, disconnect/reconnect | Primary fallback; note each display DPI and any clipping |
| A09 | Enable fullscreen hide; fullscreen video/game then exit | Pet hides and restores, manual hide is preserved; disable option restores baseline |
| A10 | Optional startup | With explicit opt-in and a permanent EXE path, sign-in launches pet; disable removes only Boncuk entry |
| A11 | Resource measurements | Use Tray > Diagnostics > Measure resources (60 seconds), then View last report for manual Walk, Sleep, Paused and Hidden; record CPU and memory ranges, ensure sampled state did not change |
| A12 | Quit | Tray disappears; process exits |

Report PASS / PARTIAL / FAIL / NOT TESTED per ID. Do not modify antivirus or SmartScreen policy. No paid signing or public stable release is part of this test. CI benchmark.txt measures loading and raster transitions, not desktop CPU usage. Physical thresholds are to be agreed after collecting a baseline.
