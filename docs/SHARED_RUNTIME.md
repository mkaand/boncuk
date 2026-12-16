# Shared character runtime — stage 1

Build the core-only package from the original Boncuk Windows asset inventory using Python 3.10+ and the repository's Pillow dependency:

    python -m pip install -r tools/requirements.txt
    python tools/export_boncuk_runtime.py /tmp/boncuk-runtime
    python tools/validate_runtime.py /tmp/boncuk-runtime
    python -m unittest discover -s tools -p test_boncuk_runtime.py -v

Choose a fresh output directory. The exporter validates all 40 tracked source hashes before creating the package. It preserves exact decoded RGBA pixels of the accepted right-walk and seated frames, and mirrors the right walk for the left direction, as Windows does.

The existing DeskLoaf runtime schema is used unchanged: 240×176 canvas, center-bottom anchor [120,176] (based on Windows window placement; native platform registration pending), 24 frames at 30 ms for each walk, two seated frames at 4800/200 ms. At 180 DIP canvas width the 2 DIP stride corresponds to 88.89 source pixels/s. The adjacent behavior profile is a core-only approximation; Windows random scheduling is not yet shared.

Output: runtime.json, behavior.json, boncuk-provenance.json, and three transparent sprite sheets. No Yoko assets or private references. The package's artwork is subject to the original Boncuk asset notice; source-code MIT does not grant a separate artwork reuse license.

Upstream requires complete sleep and loaf transition sets, so those clips are deliberately not exported as compatible core clips. Stretch, belly, grooming and box also remain pending portable support. No native loader or Linux/macOS app has been delivered in stage 1. Windows continues to use its unchanged embedded sprites and scheduler. CI validates the portable package and Windows regression checks separately.

## Stage 2: Boncuk portable v1 extension

    python tools/export_boncuk_runtime.py /tmp/boncuk-portable --extended
    python -m unittest discover -s tools -p 'test_boncuk*runtime.py' -v

The ordinary core export remains available and runtime.json still contains only the upstream-compatible three clips. The extended package adds boncuk-portable.json and six extension atlases (loaf, sleep, stretch, belly, grooming, box). Its eight state definitions reference nine clips, totaling 86 frame entries including both walk directions and 22 derived motion frames. All 40 original Windows PNGs remain unchanged. Stretch plays once for 1800 ms then holds its first frame, belly loops every 1500 ms; both reproduce the Windows inverse coordinate deformation in straight RGBA, not guaranteed byte-identical to WPF premultiplication. Other clips preserve the source pixels exactly. Policy data records alpha.10 timing, weighted autonomous transitions, activity, click reaction and transition durations; actual scheduler adapters are not implemented yet. The sidecar includes SHA-256 sheet hashes and strictly validated paths, clip rectangles and durations. No native Linux/macOS application or cross-platform visual acceptance is implied. CI publishes the core and portable extension separately.

## Stage 3: Renderer-neutral reference engine

`tools/boncuk_engine.py` loads and validates an extended package before use. `Engine(directory, seed=42)` exposes `snapshot()`, `advance(dt_ms, suspended=False)`, `set_mode`, `select`, `set_activity`, `set_direction` and `react`. A tick returns the state/clip/frame, transition identifier and elapsed/duration, number of walking steps and source-pixel stride. It caps elapsed time at 100 ms per tick, freezes while suspended and discards surplus time on state or blend exit, following the accepted Windows timing policy. Manual stretch holds its first frame after the one-shot. Activity affects future durations only. Tests exercise a seeded simulation, demo, click timing, exact walk boundaries, input rejection and pause semantics.

The platform adapter must apply each stride to its screen bounds, set facing direction, mirror non-walk art when appropriate, and blend from the currently visible raster on a new transition ID. The engine does not render pixels, create windows, or enforce screen geometry. Python RNG is reproducible within Python, not sequence-identical to C# Random. Existing Windows behavior is unchanged; no native integration or cross-platform acceptance is implied.

Run: `python -m unittest discover -s tools -p 'test_boncuk*.py' -v`.

## Stage 4: Portable raster renderer

`tools/boncuk_renderer.py` adds `Renderer(engine, directory)` and `render(snapshot)` returning a 240×176 RGBA image. Present returned frames as read-only; the adapter owns window position, pixel scaling and display integration. The engine now includes facing direction in each snapshot. The renderer uses lazy atlas decode with SHA-256 verification against the engine's validated package metadata, at most two decoded atlases and 16 cached frames by default. Walk-left already uses mirrored artwork; non-walk clips mirror on left facing. A new transition ID captures the currently visible image, samples smoothstep premultiplied blends at 30 ms and reuses the last rendered phase. Endpoints are exact; intermediate Pillow rounding is not guaranteed identical to WPF. Direction changes mirror the visible transition source and destination consistently. Tests cover all eight states and cache bounds. No desktop window or native platform integration is implied.

## Stage 5: Logical desktop geometry and controller

`tools/boncuk_geometry.py` defines `Rect`, `logical_rect`, `choose_area`, `Geometry` and `DesktopController`. Adapters supply work areas in one consistent logical coordinate space. Physical-to-logical conversion uses both origins of the same monitor and its separate positive X/Y scale factors; it does not divide global coordinates by a guessed DPI. The controller advances the engine, applies each discrete walking stride to the logical bounds, updates facing, and exposes the current snapshot and window rectangle. Call `render()` after applying a tick or explicit state change to resolve the current raster. At 100%, the 240×176 source canvas displays at 180×132 logical units and a 2-unit stride. Resize preserves horizontal center when it fits. Drag clamps horizontally; the bottom remains anchored to the work area. If a selected monitor disappears, the adapter can select the primary fallback using `choose_area`. A work area narrower than the pet anchors it left; clipping is possible if the canvas exceeds the work area. The native adapter still owns OS monitor discovery, real DPI origins, window positioning, clock, input, and presentation. Synthetic geometry tests are not physical mixed-DPI acceptance. Existing Windows implementation remains untouched.

## Stage 6: Platform host protocol and desktop session

`tools/boncuk_session.py` defines the `Host` protocol (`displays`, `present`, `set_visible`, `set_topmost`, `close`) and `Session`. A host supplies logical work areas and the primary display ID. Its monotonic dispatcher calls `tick(ms)`; suspension resets the time baseline, preventing a jump on resume. The session coordinates manual and fullscreen visibility independently, presents updated pixels/bounds only when needed, and keeps a selected monitor preference across temporary fallback. A host forwards horizontal pointer input, capture loss, display changes and explicit commands to the session. A 4-logical-unit horizontal drag threshold separates drag from click. Host-side fullscreen detection must report coverage of the selected display; the preference is off by default. Pointer capture, native windows, clock scheduling, persistent preferences, autostart and taskbar integration are host responsibilities. Fake-host tests verify event ordering and state behavior, not native desktop behavior. Windows remains unchanged.

## Stage 7: Experimental Windows host

`tools/boncuk_qt_host.py` connects the shared session to a Qt widget and tray. A separate Windows CI job installs pinned PySide6 Essentials and Pillow, builds the portable runtime, exercises the host with Qt's offscreen plugin, and publishes a source-run artifact. The existing WPF EXE remains unchanged and independent. See [experimental host](WINDOWS_SHARED_HOST.md) for scope and outstanding native tests. Qt provides logical coordinates; physical mixed-DPI, transparency and tray behavior are not established by the offscreen smoke.

## Stage 8: Frozen Windows host build candidate

The isolated Windows host job also builds a PyInstaller one-directory executable with pinned build dependencies. It exercises the frozen host offscreen, including executable-relative runtime discovery and missing-runtime rejection. The job records dependency notice inventory and executable/file integrity evidence. Only the audit is uploaded for the frozen build; dependency redistribution review remains open. See [portable host](WINDOWS_SHARED_PORTABLE.md) and [third-party notices](THIRD_PARTY_SHARED_HOST.md). The source-run preview remains available; the accepted WPF application is unaffected.

## Walk contour correction

Starting with alpha.11, both Windows and shared export apply the same reviewed mask to the original 24-frame walk. The core pixel tests expect the original RGBA data except for the 544 explicitly cleared pixels; seated pixels and source Git hashes remain unchanged. Provenance records the mask SHA-256 and count. Physical visual acceptance is pending.
