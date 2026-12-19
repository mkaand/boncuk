# Boncuk v0.8.3

Windows now offers **Screen Saver Mode → Preview now** from the tray menu. Preview starts after the menu closes and works even when automatic Screen Saver Mode is disabled. It leaves saved preferences unchanged, does not request the display-awake inhibitor, and does not request a system lock on exit.

All four platforms share version 0.8.3. The GNOME Preview now action remains available from its Screen Saver menu. After GNOME extension updates, signing out and in may be required to load the new code.

## Verification and limitations

Automated CI verifies Windows self-tests, menu wiring, all four builds and the release asset inventory. Windows preview and GNOME screen saver timed activation still require physical GUI acceptance. Owner confirmed the v0.8.1 Windows blur appearance and GNOME drag with interaction enabled. Monitor power timeout, keep-awake behavior, X11 and macOS physical acceptance remain pending.

The Windows EXE is unsigned. The macOS app is ad-hoc signed and not notarized. Screensaver mode is decorative and is not a security boundary. Checksums support integrity verification, not publisher identity.
