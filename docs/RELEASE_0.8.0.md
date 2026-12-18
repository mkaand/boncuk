# Boncuk v0.8.0

Synchronized unsigned development test release for Windows, Linux X11, GNOME Shell 46 Wayland and macOS universal. Not v1.0 Stable. Owner approved publication of this version only.

## Changes

- Screen Saver Mode (off by default). Select 1, 3, 5, 10, 15 or 30 minutes of idle time (5 minutes by default), then show the animated cat over a blurred desktop. Keyboard or mouse activity exits the decorative ambient view.
- Keep display awake is off by default; ordinary operating-system display power settings remain in control. The opt-in override is platform-specific: on GNOME and the supported GNOME X11 path it is conditional on existing automatic screen locking being disabled. No system power-policy settings are rewritten.
- Optional native lock on exit where supported (Windows, GNOME and supported X11 sessions). The operating system handles authentication; the ambient overlay is not a security boundary. macOS has no lock-on-exit option in this version.
- GNOME 46: Quit Boncuk disables the extension; the per-user application-menu launcher installed by the .run installer re-enables it. Other native hosts retain their tray/menu-bar lifecycle controls.
- Shared version and existing custom cat import/recovery retained; v0.7.2 remains available unchanged.

## Verification and limitations

All four platform packages, shared runtime and release assembly are checked by CI. Windows EXE is unsigned, macOS is ad-hoc signed and not notarized; Linux packages include integrity hashes, not a trusted publisher signature. Physical v0.8.0 acceptance is pending, including actual display power-off, blur, input exit, lock requests, multi-display and tray/menu lifecycle. X11 uses virtual display tests, and macOS currently has CI-only validation. Do not treat the ambient overlay as a lock screen or bypass operating-system security controls.

The nine release assets include the portable Windows EXE and ZIP, X11 source ZIP, GNOME ZIP and .run installer, macOS ZIP, custom cat template, SHA256SUMS.txt and release-build-info.json. Hashes verify integrity, not publisher identity. Sprint 12 code signing is deferred, not cancelled.
