# Boncuk v0.8.1

Synchronized unsigned development candidate for Windows, Linux X11, GNOME Shell 46 and macOS. Publication requires separate owner approval. Physical acceptance is pending.

- Screen Saver Mode now confines blur and captures to OS-reported desktop work areas. Reserved taskbars, panels, menu bars and docks remain outside the overlay. Auto-hide, non-reserving panels and multi-monitor/mixed-DPI behavior need physical coverage.
- GNOME 46: graphical Debian package (.deb) for supported Zorin OS or Ubuntu. Double-click, install, then launch Boncuk (GNOME 46) from the application menu. Quit Boncuk disables the extension. A previous per-user install is migrated only after graphical confirmation; custom cats and preferences remain intact. GNOME may require signing out/in after first installation, migration or upgrades.
- Per-user .run and ZIP installers are retained. Windows, X11 and macOS formats remain unchanged.
- No changed power or native lock policy; macOS native lock on exit remains unavailable. No signing or notarization was added.
- CI checks all four platform builds and ten release assets, including the verified DEB. Hashes identify exact build artifacts, not publisher identity.
