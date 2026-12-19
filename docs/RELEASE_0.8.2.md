# Boncuk v0.8.2

Synchronized release for Windows, Linux GNOME Shell 46, Linux X11 and macOS. Windows EXE is unsigned; the macOS app uses ad-hoc signing and is not notarized. Signing remains deferred.

## Changes

- GNOME 46 Screen Saver Mode: ignores work-area notifications that do not actually change geometry and uses system idle tracking for pointer motion. The exact cause of the reported Zorin activation failure has not yet been confirmed; physical retesting is required.
- GNOME 46: Screen Saver Mode includes Preview now for visual testing. Preview does not enable display-awake inhibition, invoke session lock, or alter saved preferences.
- Linux GNOME: interaction is opt-in per session; owner confirmed dragging works when enabled. Install the .deb via the graphical software installer, then launch Boncuk from the application menu.
- Four platforms keep work-area-limited ambient blur to avoid reserved taskbars and docks. Owner confirmed the Windows v0.8.1 visual blur; v0.8.2 and auto-hidden panels, multiple displays and mixed DPI still need physical verification.
- Existing settings, custom cat library and supported package formats remain.

## Acceptance and limitations

CI validates synchronized builds and verifies ten release assets. Windows display power-off and keep-awake behavior and GNOME v0.8.2 screen saver activation remain physically untested. X11 and macOS physical acceptance remains pending. On GNOME and supported X11, Keep display awake depends on the current session lock policy; macOS lock-on-exit is unavailable. Screen Saver Mode is decorative and is not a security boundary. Checksums verify file integrity, not publisher identity. Existing releases are preserved.
