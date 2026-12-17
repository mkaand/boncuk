# Boncuk Linux X11 source preview

First Linux adaptation of the shared eight-state character runtime. Intended for native X11 on Zorin OS / Ubuntu. The accepted WPF Windows executable is unchanged. Wayland is deliberately rejected: a generic Qt top-level window cannot promise global positioning or always-on-top placement on all Wayland compositors. No compositor settings or login session are modified.

## Personal evaluation

Extract the CI source artifact into a fresh user-owned folder. Requires an existing compatible Python 3.12 environment, venv support, and the system libraries required by Qt XCB. From the extracted directory:

    python3.12 -m venv .venv
    .venv/bin/python -m pip install -r requirements-qt-host.txt
    bash launch_boncuk_linux.sh

The dependency installation is explicit and local to the virtual environment; normal operation is offline. The launcher does not install system packages, change startup entries or request sudo. Missing system dependencies must be resolved separately. Do not redistribute bundled dependency binaries without licensing review. Quit via tray or the separate visible Controls window if no tray is available. The menu supports Auto, Demo, eight animations, sizes, activity, display, pause, topmost, click reaction, hide and quit.

## Evidence and limitations

Linux CI exercises the actual Qt XCB backend in an isolated Xvfb server, including overlay geometry/raster, hide/show, resize, control-window fallback and quit. It separately rejects a Wayland session. Xvfb is not a real Zorin desktop or compositing window manager. Real transparency, edge walking, taskbar/work-area placement, input, tray, focus, display changes and resource use require physical acceptance. No persistence, single-instance protection, fullscreen detection, autostart, installer or signed binary yet. Residual visual seam imperfections are known backlog, not claimed fixed. This preview is source-run, not a distributable standalone executable.

## Qt source preview integration (development)

Optional `--pet-library <private-app-directory>` enables a Character menu in the experimental Windows/Linux X11 source host. Import and explicit selection persist locally; a normal quit/relaunch with the same arguments activates the selected runtime. No automatic restart, default behavior change or network use. Missing or invalid selection falls back to bundled Boncuk. The WPF standalone EXE, GNOME Wayland and AppKit native hosts are not yet integrated. Frozen Qt redistribution remains gated.

## Native character parity candidate

Default Cat: Boncuk remains embedded. Custom imports a prepared portable v1 cat ZIP, validates exact built-in geometry/timing and atlas hashes, and persists selection without network access. Native GNOME accepts a local absolute ZIP path and applies selection after an explicit disable/enable; native macOS uses a file picker and applies after quit/relaunch. X11 launcher enables its local character library. No automatic restart, new runtime dependency, photo generation or OS security bypass. Invalid/missing selection falls back to Boncuk. Platform-specific drag, startup, diagnostics, fullscreen and physical GUI acceptance remain separate; do not claim complete parity yet.

### X11 local settings parity

The normal Linux launcher now uses local character and preferences paths (XDG_DATA_HOME and XDG_CONFIG_HOME). Persist size, activity, pause, hide, topmost and click reaction only; the display and position remain session-local. The menu includes Left/Center/Right position and reset preferences. Settings are bounded and atomically saved, invalid files fall back without rewriting. No startup entry or system configuration change. A hidden pet remains recoverable through the tray or controls window. Native XCB CI exercises persistence and positioning; physical desktop behavior remains untested.

### Startup and diagnostics candidate
Explicit Start at login creates only the matching user-owned XDG desktop entry for this extracted path; refuses collisions. Disable before moving the package. Start/Finish diagnostics measures normalized process CPU, peak RSS and callback rate, no telemetry. CI covers isolated entry creation/removal and arithmetic, not a real login.

### Fullscreen candidate
Optional Hide during fullscreen uses EWMH active-window state and xwininfo geometry, via installed x11-utils. Missing tools or unknown window status leave the pet visible; no auto-install. Poll only when enabled. Virtual parser tests do not prove desktop behavior.
