# Boncuk v0.7.1

Synchronized Windows, Linux X11, GNOME 46 Wayland and macOS universal development release. Not the signed v1.0 Stable.

- All platforms use the same numeric VERSION. Windows native runtime is unchanged; rebuilt and regression-tested from the same commit. Direct portable EXE is identical to the executable in the Windows ZIP.
- Linux X11: character library enabled by the launcher, local preferences and positioning, optional XDG startup, on-demand process diagnostics and experimental EWMH fullscreen detection (requires x11-utils).
- GNOME: native Custom Cat ZIP import and persistent selection, session-only interaction, extension-local diagnostics and compositor fullscreen suspension. No Python/Qt runtime dependency; GNOME Shell controls stacking and startup through its extension mechanism.
- macOS: native Custom Cat ZIP import, session-only interaction, optional Login Items, process diagnostics, topmost control and experimental fullscreen geometry detection. Intel and Apple Silicon binary; ad-hoc signed only, not notarized.
- Default Cat: Boncuk remains embedded. Custom accepts prepared nine-clip ZIP packages, not photographs. Template included. Creator wizard deferred.

All new platform UI, mouse interaction, fullscreen and login behavior needs physical acceptance. macOS has no owner physical test environment. CI does not prove identical compositor behavior, and GNOME CPU/RSS cannot be isolated from its shared Shell process. No screen recording or accessibility permission is requested. No automatic startup registration. Windows is unsigned; SignPath application pending. Do not bypass OS security controls. Existing v0.7.0 assets and tags are preserved. SHA256SUMS and release-build-info identify this exact build.
