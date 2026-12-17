# Experimental Windows shared host

This source-run preview is separate from the owner-accepted WPF Boncuk.exe. It uses Python 3.12, pinned Pillow and PySide6 Essentials. Qt's translucent frameless widget presents the shared RGBA frames; QScreen supplies logical work areas. Windows native desktop behavior has not yet been physically accepted.

From the extracted experimental CI artifact (not the ordinary Windows EXE ZIP), use a separate virtual environment if you choose to test:

    py -3.12 -m venv .venv
    .venv\Scripts\python.exe -m pip install -r requirements-qt-host.txt
    .venv\Scripts\python.exe boncuk_qt_host.py runtime

No dependency is installed automatically by the app. The source package does not bundle Qt or Python, and is not a standalone executable. Dependencies have their own licenses. Before running the experimental host, quit the normal Boncuk to avoid two pets. The tray offers modes, size, activity, monitor selection, pause, topmost, click reaction, manual hide and quit. The app refuses interactive launch if the tray is unavailable. No persistent preferences, single-instance guarantee, fullscreen detection, startup registration, resource report or trusted signing are implemented for this experimental host. Actual per-monitor DPI, focus, transparency, pointer capture, tray behavior and resource use remain physical acceptance items. The Windows CI smoke uses Qt's offscreen plugin, not a real interactive Windows desktop; it verifies the raster and lifecycle only. Keep the WPF EXE as the accepted baseline.

A separate [frozen build candidate](WINDOWS_SHARED_PORTABLE.md) is also exercised in CI, with binary redistribution gated on [dependency review](THIRD_PARTY_SHARED_HOST.md).

## Qt source preview integration (development)

Optional `--pet-library <private-app-directory>` enables a Character menu in the experimental Windows/Linux X11 source host. Import and explicit selection persist locally; a normal quit/relaunch with the same arguments activates the selected runtime. No automatic restart, default behavior change or network use. Missing or invalid selection falls back to bundled Boncuk. The WPF standalone EXE, GNOME Wayland and AppKit native hosts are not yet integrated. Frozen Qt redistribution remains gated.
