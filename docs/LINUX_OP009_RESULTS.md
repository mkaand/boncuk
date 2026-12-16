# OP-009 - GNOME 46 Wayland physical acceptance

Version v0.4.0-alpha.2. Main 5d24b91abbfdea7689c8a435720cbb84c81dca96; CI 49904365006 success; immutable tag verified. Owner tested PR #35 CI 49903978266 package on Zorin OS, GNOME Shell 46.0, XDG_SESSION_TYPE=wayland. Initial install succeeded but extension was not discovered until session renewal; owner subsequently reported Boncuk walking on screen.

| Physical check | Owner result |
| --- | --- |
| Smooth walking and transparent background | PASS |
| Edge turning | PASS |
| Paw icon and panel menu | PASS |
| Eight-state Demo | PASS |
| Pause, Hide and size | PASS |

Overall OP-009 PASS 5/5. No owner notes. No independent proof of compositor stability across longer sessions, lock/fullscreen, CPU/RAM, additional displays, disable/uninstall or native X11 physical acceptance. Windows residual contour issue remains deferred. Preserve this tested milestone. Owner requests simpler installation and fewer repetitive tests; group meaningful changes into the next milestone.
