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
