# BoncukShared portable Windows build candidate

Experimental alternative to Boncuk.exe. The existing WPF EXE and its owner-accepted alpha.10 behavior remain the reference.

CI builds a PyInstaller one-directory package including Python, Qt, Pillow and the validated Boncuk runtime. The executable resolves its runtime directory relative to its own path, not the current working directory. All directories must remain together. No Python installation, administrator access, network connection or installer should be needed to start the resulting candidate on a compatible Windows machine. The console is deliberately retained for alpha diagnostics.

CI checks frozen startup with Qt offscreen, from another working directory, and rejection of a missing runtime directory. It records executable Authenticode status (unsigned) and file SHA-256 checksums. The offscreen plugin does not establish interactive desktop behavior, tray, DPI, focus, performance or compatibility with a clean physical PC.

Dependency notice inventory and redistribution review are separate gates: the frozen build is smoke-tested but not uploaded for redistribution until license/source-provision review is complete. The existing source-run artifact remains available. No SmartScreen or antivirus settings are changed. See THIRD_PARTY_SHARED_HOST.md.

Pending for the experimental host: interactive acceptance, single instance, persistence, fullscreen detection, startup registration, resource measurements and trusted signing. Do not replace the accepted WPF application.
