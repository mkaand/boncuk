# Third-party components of the experimental shared host

This experimental bundle is not a stable release. Boncuk code retains its MIT license and upstream DeskLoaf credits; Boncuk artwork is subject to its separate asset notice. No Yoko demo artwork is intentionally included.

The host uses CPython 3.12, Pillow, PySide6 Essentials, Shiboken6, Qt and the PyInstaller bootloader. See THIRD_PARTY_LICENSES/ for collected installed-distribution license notices and distribution metadata. These notices supplement, not replace, the original terms. Qt/PySide licensing options and requirements depend on the included components. The one-directory layout keeps Qt shared libraries separate; no restriction on modification or reverse engineering of those libraries is imposed by Boncuk. The software is supplied without warranty as described in the applicable licenses.

Upstream source and license information:

- Python: https://www.python.org/downloads/source/
- Pillow: https://github.com/python-pillow/Pillow
- Qt and Qt for Python: https://code.qt.io/ and https://doc.qt.io/qtforpython-6/licenses.html
- PyInstaller: https://github.com/pyinstaller/pyinstaller

Exact installed versions are recorded in THIRD_PARTY_LICENSES/inventory.json. This inventory and upstream links alone do not certify compliance with all redistribution or corresponding-source obligations. The experimental frozen bundle is built and smoke-tested in CI; it is not uploaded for redistribution until the applicable dependency/Qt license, source-provision and notices review is complete. The source-run preview remains a separate artifact.
