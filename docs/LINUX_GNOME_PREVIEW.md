# Boncuk native GNOME 46 preview (Wayland)

This is an experimental GNOME Shell extension for the GNOME 46 desktop, not a universal Wayland client. It uses the validated shared character assets, the package's timing/behavior metadata and a small JavaScript adapter. It draws a non-interactive Clutter actor on the primary monitor, with a paw menu for Auto, Demo, eight poses, size, pause and hide. First preview uses direct pose changes, no click/drag, no secondary display choice, no persistent settings or transition blending. Rest poses are not mirrored in this preview. It uses Shell's fullscreen tracking and hides in overview; actual behavior needs physical testing.

Shell extensions execute inside the compositor process. Installation/enabling requires explicit user action; do not enable on an unattended production desktop or bypass GNOME version validation. No sudo, remote input, login session changes, unsafe mode, or modification of other extensions. Version declared only for GNOME 46. On disable, remove the timer, disconnect external signals, destroy overlay and indicator, clear textures. Runtime uses no network and no Python/Qt.

CI verifies package extraction, frame inventory, JavaScript syntax and pure timing logic, not real GNOME Shell execution. Physical enable/disable, transparency, stability, panel menu, fullscreen and performance are NOT TESTED. See GNOME extension development guide https://gjs.guide/extensions/development/creating.html . The ZIP has metadata.json at its root and is intended for GNOME's extension installation tooling; use only after inspecting version and obtaining approval. Disable via Extensions application if problems appear.

Windows and X11 previews are separate. Minor residual contour defect remains in backlog.
