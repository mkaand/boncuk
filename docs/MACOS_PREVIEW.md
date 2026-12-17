# Boncuk macOS native preview

The owner has no macOS device; do not request physical acceptance from the owner. The automated macOS runner compiles a native AppKit accessory application for arm64 and x86_64, combines both architectures, checks its ad-hoc signature and executes the bundled frame/engine self-test on the runner's native architecture. This is not an interactive WindowServer acceptance test, nor execution on both CPU architectures.

The app is separate from the original DeskLoaf/Yoko app. It reuses the verified Boncuk portable manifest and extracted 110 frames only, with eight states, 30 ms walking phase, cycle-boundary exits, activity policy, menu bar controls, transparent nonactivating click-through panel, primary work area placement, sleep/wake suspension and deadline scheduling. No Python/Qt dependency at runtime. Alpha.2 adds local UserDefaults preferences, session-local display selection, positioning, smoothstep pose transitions and version label. Direct drag and click reaction remain absent. Alpha.1 native runner self-test passed in PR #38; alpha.2 self-test includes preference roundtrip and blend endpoints/dimensions. Midpoint visual quality and physical GUI remain unverified. Native macOS graphical behavior, CPU/RAM, Retina rendering, Spaces and physical stability are NOT TESTED. macOS 13+ is the deployment target, not a tested minimum. The app is ad-hoc signed only, not Developer ID signed or notarized; do not disable Gatekeeper or bypass macOS security. Public stable distribution remains gated.

## Synchronized development

Windows WPF, Linux X11, GNOME Wayland and macOS build from the same commit and canonical VERSION. The immutable alpha tag is created only after every required CI job passes. An unchanged platform is rebuilt/versioned, not falsely described as receiving feature parity. No automatic update installation on user devices is implied. Platform-specific limitations and physical acceptance remain separate.

## Native character parity candidate

Default Cat: Boncuk remains embedded. Custom imports a prepared portable v1 cat ZIP, validates exact built-in geometry/timing and atlas hashes, and persists selection without network access. Native GNOME accepts a local absolute ZIP path and applies selection after an explicit disable/enable; native macOS uses a file picker and applies after quit/relaunch. X11 launcher enables its local character library. No automatic restart, new runtime dependency, photo generation or OS security bypass. Invalid/missing selection falls back to Boncuk. Platform-specific drag, startup, diagnostics, fullscreen and physical GUI acceptance remain separate; do not claim complete parity yet.

### Interaction parity candidate

A session-only interaction switch enables the pet's rectangular input area for horizontal dragging and the shared 2.4-second seated click reaction in Auto mode. It defaults OFF on every launch/enable, retaining click-through behavior, and does not install global input hooks or request accessibility permissions. GNOME cancels a drag on leaving the actor; AppKit uses view-local mouse events. In interactive mode transparent pixels inside the window/actor bounds may intercept clicks. Engine timing is tested automatically; graphical mouse delivery and compositor behavior remain unverified. No changes to Windows WPF or user system settings.

### Startup and diagnostics candidate
Explicit Start at login uses SMAppService.mainApp, subject to system approval; install in Applications. No automatic registration or CI login changes. Start/Finish diagnostics reports process CPU normalized by active logical processors, peak process RSS and callback rate. Physical login/UI acceptance remains unavailable.

### Fullscreen/topmost candidate
Optional topmost toggle and foreground window geometry heuristic. Poll only when enabled; use window PID/layer/bounds, no titles, screenshots, Accessibility or Screen Recording prompt. Borderless maximized windows may count as fullscreen; Spaces and permission-dependent metadata availability are physically unverified.
