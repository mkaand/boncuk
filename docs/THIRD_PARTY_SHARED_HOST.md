# Third-party components of the experimental shared host

This experimental bundle is not a stable release. Boncuk code retains its MIT license and upstream DeskLoaf credits; Boncuk artwork is subject to its separate asset notice. No Yoko demo artwork is intentionally included.

The host uses CPython 3.12, Pillow, PySide6 Essentials, Shiboken6, Qt and the PyInstaller bootloader. See THIRD_PARTY_LICENSES/ for collected installed-distribution license notices and distribution metadata. These notices supplement, not replace, the original terms. Qt/PySide licensing options and requirements depend on the included components. The one-directory layout keeps Qt shared libraries separate; no restriction on modification or reverse engineering of those libraries is imposed by Boncuk. The software is supplied without warranty as described in the applicable licenses.

Upstream source and license information:

- Python: https://www.python.org/downloads/source/
- Pillow: https://github.com/python-pillow/Pillow
- Qt and Qt for Python: https://code.qt.io/ and https://doc.qt.io/qtforpython-6/licenses.html
- PyInstaller: https://github.com/pyinstaller/pyinstaller

Exact installed versions are recorded in THIRD_PARTY_LICENSES/inventory.json. This inventory and upstream links alone do not certify compliance with all redistribution or corresponding-source obligations. The experimental frozen bundle is built and smoke-tested in CI; it is not uploaded for redistribution until the applicable dependency/Qt license, source-provision and notices review is complete. The source-run preview remains a separate artifact.

## Alpha.8 evidence and release gates (2026-12-16)

PR CI run 49857903623 completed successfully; audit artifact 17028035965, SHA-256 fe532cfd348e7682a8438eaa8719aab85c1468e3a17ff62d2adcad39c5926015. Manifest lists 231 files. PySide6 Essentials and Shiboken6 6.8.3 notice collector captured only commercial-license filenames; this does not prove the wheel lacks GPL/LGPL terms, nor does it grant a commercial license. Actual DLLs include Qt Core/Gui/Widgets/Network/Svg, plugins, software OpenGL, OpenSSL and Microsoft runtimes. Exact source provenance and all bundled third-party notices remain unresolved.

Review references: [Qt LGPL obligations](https://www.qt.io/development/open-source-lgpl-obligations), [Qt 6.8 licensing](https://doc.qt.io/qt-6.8/licensing.html), [Qt third-party code](https://doc.qt.io/qt-6.8/licenses-used-in-qt.html), [PyInstaller 6.12 license exception](https://pyinstaller.org/en/v6.12.0/license.html), [CPython 3.12 license](https://docs.python.org/3.12/license.html), [Pillow license](https://pillow.readthedocs.io/en/stable/about.html). PyInstaller's exception does not remove obligations of dependencies. The Qt 6.8 docs cover the current patch in that series, not an exact 6.8.3 component inventory. Before public binary redistribution, verify exact corresponding source and build materials, LGPL/GPL notices, replacement/relink instructions and test, actual bundled third-party notices and Microsoft redistribution rights, and dependency security. No commercial license purchase or Boncuk license change authorized. This is an engineering review, not legal clearance.

`tools/audit_shared_host.py` generates preliminary filename-based classification, SHA-256 and sizes of actual native binary files. Its status is always REDISTRIBUTION_BLOCKED until a separate review explicitly resolves these gates. Local personal evaluation builds are supported without publishing frozen binaries.
