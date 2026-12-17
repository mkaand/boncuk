# Custom Pet Platform (alpha preview)

The v0.7 alpha supports prepared portable v1 ZIP import in native Windows and the experimental Qt source host. GNOME and AppKit custom import are deferred.

A package contains runtime.json, behavior.json, boncuk-portable.json and the nine exact PNG atlas paths emitted by the extended exporter. Optional boncuk-provenance.json is informational and is discarded by validation. The root contains these files directly, not an enclosing folder. Existing 240x176 geometry, frame counts, timings and behavior policy remain unchanged. Only artwork may differ. A content hash identifies the validated manifest and atlas hashes; it is not a signature or proof of artwork ownership.

Run `python tools/boncuk_pet_package.py character.zip` after installing tools/requirements.txt. No user directories are modified. The validator uses a private temporary directory, a fixed path allowlist, bounded entry count, 32 MiB archive/expanded size, 4 MiB per PNG and 128 KiB per JSON; it rejects duplicate names, links, nonregular files, unsupported compression, encrypted entries, malformed metadata and incorrect image geometry/hash. These are initial implementation bounds for the fixed portable v1 geometry, not a claim of complete hostile-image isolation.

Next: native import/selection, platform-specific bounded decoding, atomic storage/rollback, persisted selection, and tests on Windows, GNOME, X11 and AppKit. The current built-in Boncuk and runtime assets are unchanged. Do not expose third-party artwork as a release asset without appropriate rights. No network or AI API is needed for the runtime.

## Development library CLI

`python tools/boncuk_pet_store.py --root <private-app-directory> import character.zip` returns a SHA-256 identity. `list`, `select <identity>`, `current` and `select boncuk` operate offline. Import does not activate the pet. Packages are staged and validated before a same-filesystem rename, existing identities are revalidated rather than overwritten, and selection is atomically replaced. Missing or invalid selected packages fall back to built-in Boncuk without rewriting preferences. This reference implementation assumes an app-owned directory with no concurrent untrusted local writers; it is not an OS sandbox. Native UI and host adapters are not integrated yet.

## Qt source preview integration (development)

Optional `--pet-library <private-app-directory>` enables a Character menu in the experimental Windows/Linux X11 source host. Import and explicit selection persist locally; a normal quit/relaunch with the same arguments activates the selected runtime. No automatic restart, default behavior change or network use. Missing or invalid selection falls back to bundled Boncuk. GNOME Wayland and AppKit native hosts are not yet integrated. Frozen Qt redistribution remains gated.

## Native Windows development

The WPF standalone EXE now has a Character menu with `Default Cat: Boncuk` and `Custom` (import a compatible cat ZIP, select for next launch). Built-in sprites remain embedded and cannot be replaced by imports. The native loader checks the fixed embedded portable contract and bounded ZIP/PNG content without extracting arbitrary paths. The Windows library stores validated archives under the current user's local app data and uses an archive SHA-256 identity, not the reference Python library's manifest identity. Invalid selection falls back to Boncuk; normal quit/relaunch is explicit. Native loader CI uses synthetic alternate artwork and rejects malformed archives; interactive physical acceptance remains pending. The current importer requires prepared nine-clip portable v1 artwork, not a raw photograph or automatic AI generation. GNOME and AppKit integration is pending.

## Custom Cat Template ZIP

Download Boncuk-Custom-Cat-Template.zip from the release assets. It contains nine editable PNG atlases and three exact manifests. The synthetic gray placeholder is intentionally static, not a photo-derived cat. Replace each occupied 240x176 RGBA frame cell, preserve transparent background, ground anchor, sheet dimensions and frame order, and leave timing unchanged. With Python and the pinned Pillow dependency installed from the matching source checkout, run `python tools/build_custom_cat_template.py MyCat.zip --art extracted-template-directory` to regenerate metadata and SHA-256 hashes. The output must be a new file. Import that ZIP using Custom on Windows or the Qt source host. The future Custom Cat Creator wizard is not part of this release.

## Native character parity candidate

Default Cat: Boncuk remains embedded. Custom imports a prepared portable v1 cat ZIP, validates exact built-in geometry/timing and atlas hashes, and persists selection without network access. Native GNOME accepts a local absolute ZIP path and applies selection after an explicit disable/enable; native macOS uses a file picker and applies after quit/relaunch. X11 launcher enables its local character library. No automatic restart, new runtime dependency, photo generation or OS security bypass. Invalid/missing selection falls back to Boncuk. Platform-specific drag, startup, diagnostics, fullscreen and physical GUI acceptance remain separate; do not claim complete parity yet.

The v0.7.1 candidate extends native custom import to GNOME and AppKit and enables the X11 library on normal launch. No photo generation. The four platform artifacts share one version and release gate.
