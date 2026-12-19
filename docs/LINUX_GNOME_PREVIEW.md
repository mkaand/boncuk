# Boncuk native GNOME 46 preview (Wayland)

This is an experimental GNOME Shell extension for the GNOME 46 desktop, not a universal Wayland client. It uses the validated shared character assets, the package's timing/behavior metadata and a small JavaScript adapter. It draws a non-interactive Clutter actor on the primary monitor, with a paw menu for Auto, Demo, eight poses, size, pause and hide. First preview uses direct pose changes, no click/drag, no secondary display choice, no persistent settings or transition blending. Rest poses are not mirrored in this preview. It uses Shell's fullscreen tracking and hides in overview; actual behavior needs physical testing.

Shell extensions execute inside the compositor process. Installation/enabling requires explicit user action; do not enable on an unattended production desktop or bypass GNOME version validation. No sudo, remote input, login session changes, unsafe mode, or modification of other extensions. Version declared only for GNOME 46. On disable, remove the timer, disconnect external signals, destroy overlay and indicator, clear textures. Runtime uses no network and no Python/Qt.

CI verifies package extraction, frame inventory, JavaScript syntax and pure timing logic, not real GNOME Shell execution. Alpha.2 owner physical OP-009 passed five checks including transparency, walking, turning, panel, Demo and pause/hide/size. Disable/uninstall, long-session stability, fullscreen and resource performance remain NOT TESTED. See GNOME extension development guide https://gjs.guide/extensions/development/creating.html . The ZIP has metadata.json at its root and is intended for GNOME's extension installation tooling; use only after inspecting version and obtaining approval. Disable via Extensions application if problems appear.

Windows and X11 previews are separate. Minor residual contour defect remains in backlog.

## Alpha.3 update

Activity (Calm/Normal/Active), display selection by current index, Left/Center/Right positioning and deadline-driven rest scheduling are new. Direct drag and transition blending remain deferred rather than intercepting desktop input or adding untested compositor pixel uploads. The generated Boncuk-GNOME46.run contains the extension ZIP and checks its SHA-256 and GNOME 46 compatibility. Run once with `bash Boncuk-GNOME46.run` from its directory. It explicitly installs/updates only Boncuk; no root, network, automatic enabling, or session restart. If already enabled, the installer does not explicitly alter enabled state. Save work and log out/in when convenient; GNOME Shell caches JavaScript (https://gjs.guide/extensions/development/debugging.html#reloading-extensions). The checksum is a corruption check, not a digital signature. New controls and update path require physical acceptance; CI check-only does not install into a live shell.

## Alpha.4 product refinement

Add local preferences in `$XDG_CONFIG_HOME/boncuk-gnome.json` (or the standard user config directory): size, activity, pause and hide, validated on read, bounded to 4096 bytes. Reset in the paw menu. Monitor selection is not persisted. Add alpha-correct 180/300 ms smoothstep transitions; the JS adapter freezes gait and state timing during the blend. Hidden, overview and locked/greeter sessions suspend timers. Transitions use a reusable upload buffer and retain straight RGBA frames in memory; memory/compositor impact has not been measured. Direct drag remains deferred to preserve click-through desktop behavior. OP-009 applies to alpha.2 only. Alpha.3/4 combined physical acceptance is pending; no new install is requested until CI passes.

## Native character parity candidate

Default Cat: Boncuk remains embedded. Custom imports a prepared portable v1 cat ZIP, validates exact built-in geometry/timing and atlas hashes, and persists selection without network access. Native GNOME accepts a local absolute ZIP path and applies selection after an explicit disable/enable; native macOS uses a file picker and applies after quit/relaunch. X11 launcher enables its local character library. No automatic restart, new runtime dependency, photo generation or OS security bypass. Invalid/missing selection falls back to Boncuk. Platform-specific drag, startup, diagnostics, fullscreen and physical GUI acceptance remain separate; do not claim complete parity yet.

### Interaction parity candidate

A session-only interaction switch enables the pet's rectangular input area for horizontal dragging and the shared 2.4-second seated click reaction in Auto mode. It defaults OFF on every launch/enable, retaining click-through behavior, and does not install global input hooks or request accessibility permissions. GNOME cancels a drag on leaving the actor; AppKit uses view-local mouse events. In interactive mode transparent pixels inside the window/actor bounds may intercept clicks. Engine timing is tested automatically; graphical mouse delivery and compositor behavior remain unverified. No changes to Windows WPF or user system settings.

### Diagnostics candidate
Start/Finish diagnostics reports extension-local callback and texture update rates. GNOME Shell is a shared process; per-extension CPU/RSS is not reported. Startup is the existing extension enablement mechanism.

### Fullscreen candidate
Mutter's selected-monitor fullscreen signal suspends animation and hides the actor, resuming on exit. Shell chrome stacking is intentionally native, not a Windows-style topmost switch. No compositor configuration change.

### v0.7.2 Character menu fix

OP-012 on GNOME 46 reproduced the nested Custom submenu closing before Import appeared. Character (next enable) now contains Default Cat: Boncuk, Import cat ZIP... and a flat list of imported IDs. The character section is built on enable and refreshed after a successful import, not on menu opening. Select the imported ID directly in Character, then disable/enable the extension. Source-level regression guard is not a live Shell test. Physical retest of import and default recovery is required.

### OP-014 application lifecycle candidate

The .run installer registers a Boncuk application-menu entry and its icon in the user XDG data directory after installing the extension. It does not enable the extension or modify other applications' startup preferences. The panel menu's **Quit Boncuk** asks GNOME to disable this extension; Shell then runs its existing cleanup. The Boncuk indicator disappears. Open **Boncuk** from the desktop's application menu to enable the extension again. Because Quit disables the extension, it also remains disabled across login until explicitly re-enabled. Manual ZIP installations do not register the launcher; use Extensions or the generated .run installer. No independent background service or GNOME restart is required.

To remove the launcher and icon when uninstalling, remove these two Boncuk-specific files from the user XDG data directory: `applications/boncuk-gnome46.desktop` and `icons/hicolor/scalable/apps/boncuk-gnome46.svg`. Test menu visibility, Quit, relaunch, preference retention and session persistence on physical GNOME 46 before acceptance.


## v0.8.1 graphical Debian package (OP-017)

For Zorin OS or Ubuntu with supported GNOME Shell 46, download the versioned `.deb` from the matching release once published. Double-click the file in Files, review the source and choose Install in the graphical package installer. Authenticate with the system if requested. The package installs the extension into `/usr/share/gnome-shell/extensions/boncuk@mkaand.github.io`, a **Boncuk (GNOME 46)** application entry and its icon. Start using that entry; **Quit Boncuk** disables only this extension. The package does not auto-enable, restart Shell, edit user-home files as root, or create a service. Standard package dependencies include GNOME Shell 46, Python 3 and Zenity. The launcher executes as the ordinary desktop user.

If an older per-user .run/ZIP installation shadows the system extension, the **Boncuk (GNOME 46)** launcher explicitly offers to move only the old extension directory and exact old generated launcher to a recoverable user-data backup. Declining leaves the installation untouched. Preferences (`boncuk-gnome.json`) and the Custom Cat library (`boncuk/characters-gnome`) remain in their existing locations. Save work, sign out/in when prompted, then start Boncuk from the application menu. GNOME extension discovery and cached JavaScript can require a session renewal on clean installs or updates; no forced logout. No terminal commands are required for the graphical path. A user-modified launcher is left alone.

The .run and ZIP formats remain available for manual per-user installation. Do not mix them with the Debian package after migrating. Debian package removal uses the graphical package manager; it removes the system extension and launcher, not the user's settings, characters or optional legacy backup.

Screen Saver Mode uses each GNOME monitor's compositor-reported work area, excluding reserved panels. Work-area changes dismiss ambient mode. Auto-hide/non-reserving panel behavior and the Zorin panel layout require physical acceptance. CI builds, extracts and verifies the DEB against the exact ZIP payload, and tests migration with mocked GNOME commands; live GUI install, clean enablement, upgrade and uninstall remain pending.
