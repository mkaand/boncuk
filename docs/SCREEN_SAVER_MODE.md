# OP-015 Screen Saver Mode

Owner direction, 2026-12-18. Required in Windows WPF, Linux X11, GNOME 46 and native macOS. This is a decorative ambient mode, not a replacement for operating-system authentication or a security/privacy boundary. Existing Boncuk sprites, character selection and normal animation behavior remain intact.

## Required behavior

- Optional feature, default OFF. Configurable activation after system-wide keyboard/mouse inactivity; proposed choices 1, 3, 5, 10, 15, 30 minutes (default 5 when enabled).
- When activated, blur the desktop and open windows across displays, with the selected pet sharp and animated above its display's taskbar/dock work-area boundary. Reuse the current character engine and preferences; do not introduce a second renderer or modify artwork.
- First keyboard/mouse activity exits the mode and releases any display wake assertion. If possible, offer an independently optional **Lock on exit** (default OFF) that invokes the OS's native lock/authentication, with no Boncuk password collection/storage. The feature itself must never claim to prevent access to the session; configured OS locking remains authoritative. If OS lock invocation is unavailable, disable the option visibly on that host rather than simulating authentication.
- **Keep display awake**, default OFF. OFF means no inhibitor, synthetic input, power setting change or display timer reset. Example: Boncuk starts at 5 minutes idle; OS-owned monitor timeout remains 10 minutes; at 10 minutes the monitor powers off normally. ON means temporary native display power assertion only during active ambient mode, where supported. Release on input, hide/pause/quit, lock, suspend, error or monitor topology change. Never change global power settings or override mandatory session-lock policy. Don't promise activation if the display blanks or locks before the configured idle threshold.
- Manually locked, greeter and suspended sessions, and fullscreen applications protected by existing hide policy, take precedence. Never show Boncuk over secure desktop or lock UI. Input, permission errors and display disconnect must restore normal desktop safely. No persistent screenshot, telemetry, network, global input recording or new privileged background service.

## Native adapter investigation and acceptance

| Host | Idle sensing | Blur strategy to validate | Display awake and lock |
| --- | --- | --- | --- |
| Windows WPF | GetLastInputInfo (session-local) | In-memory desktop snapshot + blur separate from sprite; verify mixed DPI and all displays | SetThreadExecutionState, LockWorkStation; verify release and session lock |
| Linux X11 Qt | XScreenSaver idle query | In-memory QScreen grab with bounded downsample/blur, below sprite | Native desktop inhibitor and locker only if supported; no permanent xset changes |
| GNOME 46 | Mutter core idle monitor | Shell compositing blur effect below pet, avoid screenshot capture permissions | Session inhibitor if it can preserve security policy; native Shell lock, cleanup on disable |
| macOS AppKit | CGEventSource idle time | Behind-window native visual effect or permission-respecting capture; no unapproved Screen Recording request | IOPM display-idle assertion, supported native lock mechanism (availability to validate) |

Do not mark a host complete until settings persistence/defaults, threshold crossing, normal OS monitor timeout with awake OFF, awake ON and release, immediate input exit, lock behavior, lock/quit cleanup, multi-monitor handling and regression of normal cat animation are tested. Physical GNOME 46 and Windows acceptance can be performed by owner; X11/macOS physical acceptance is unavailable until a suitable device is provided. An unavailable host API or untested lock path is PARTIAL, not a silently substituted approximation.

Microsoft reference: https://learn.microsoft.com/windows/win32/api/winbase/nf-winbase-setthreadexecutionstate
GNOME reference: https://gnome.pages.gitlab.gnome.org/gnome-session/re02.html

## v0.8.0 development prerelease

Windows uses session idle time, in-memory strongly downsampled captures across displays, ordinary WPF background windows, a temporary display-only execution-state assertion, and an optional native LockWorkStation request. Mixed DPI, monitor power timing, and the first input/focus transition need real Windows acceptance. GNOME uses native Shell 46 compositing blur and a first-activity dismissal. GNOME's session idle inhibitor also delays automatic lock; Keep display awake is therefore unavailable when current GNOME automatic locking is enabled, not a reason to change the system configuration. Lockdown-disabled native lock is unavailable.

X11 uses XScreenSaver idle queries and memory-only downsampled screen captures. Requires a verifiable unlocked logind session (no screen saver over an unknown lock state), and uses logind's native lock request if available; display-awake uses XScreenSaverSuspend (client-scoped saver/DPMS suspension, released on disconnect) only for a recognized GNOME X11 session with automatic locking already disabled; unknown desktops or lock policy visibly disable the option. macOS uses AppKit behind-window material and an IOPM display assertion; no screenshot permission needed. macOS lock-on-exit is visibly unavailable pending a supported native lock mechanism. OS authentication is not implemented in Boncuk; the optional native lock request is a convenience, not an authenticated barrier or guarantee that input cannot reach another application.

All defaults remain OFF with a 5-minute selected delay. Real monitor timeout, compositing, wake assertions, lock behavior, and multi-monitor acceptance are pending physical tests. v0.8.0 is published as an unsigned development prerelease; v0.8.1 publication is owner-approved subject to the complete CI gate.

X11 API reference: https://xorg.freedesktop.org/archive/X11R7.5/doc/man/man3/XScreenSaverUnregister.3.html


## OP-017 v0.8.1 work-area refinement

Apply blur only to the intersection of each display and its OS-reported usable work area: Windows `Screen.WorkingArea`, GNOME compositor work area, X11 Qt `availableGeometry()`, and macOS `NSScreen.visibleFrame`. Windows and X11 capture only that region in memory; GNOME and AppKit constrain native blur surfaces. Existing animation, input dismissal, wake assertions, lock requests and default values are unchanged. Changes in the reported work area dismiss the ambient overlay rather than retaining a stale rectangle. An invalid or empty reported work area never falls back to a full-screen capture.

Reserved taskbars, panels, docks and the macOS menu bar should remain clear. Windows auto-hide returns full screen, and some X11 multi-monitor/non-reserving panels do not expose their geometry through Qt; hidden/floating panels are not guaranteed excluded by work-area APIs. Their reveal/input and Zorin taskbar behavior need real-device acceptance. Mixed-DPI and negative-coordinate multi-display cases also require acceptance. Tests cover geometry clipping and existing host invariants, not live compositor rendering.


## v0.8.2 GNOME activation and preview candidate

OP-018 on Zorin OS reported no Screen Saver activation with Boncuk enabled at one minute; a separate idle query reached 69 seconds. The underlying cause is not proven. The extension no longer cancels ambient mode for unchanged work-area notifications, and ignores synthetic motion events while continuing to detect real mouse movement through the core idle monitor. A new Preview now menu action starts the ambient view after the menu closes; it requires a visible, unpaused cat and an unlocked session. Preview does not acquire a display-awake inhibitor or request a session lock, and does not change saved preferences. Exit by keyboard or mouse.

GNOME interaction is session-only and defaults off for click-through. The user confirmed that enabling Interact with cat permits dragging. This behavior is retained. The manual preview and real timed activation require physical testing; mock tests do not prove compositor behavior. System display off, monitor awake ON and screen locking remain separate pending tests.

Owner reports Windows v0.8.1 taskbar-excluding blur visually acceptable. This does not establish monitor power or v0.8.2 GNOME acceptance. v0.8.2 normal release is owner-authorized; signing is deferred.
