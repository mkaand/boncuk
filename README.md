# 🐾 Boncuk

[![Version](https://img.shields.io/badge/version-0.9.2-orange)](VERSION)
[![Multiplatform CI](https://github.com/mkaand/boncuk/actions/workflows/boncuk-preview.yml/badge.svg?branch=main)](https://github.com/mkaand/boncuk/actions/workflows/boncuk-preview.yml)
[![Code license](https://img.shields.io/badge/code%20license-MIT-blue)](LICENSE)
[![Windows](https://img.shields.io/badge/platform-Windows-0078D4)](preview/windows/README.md)
[![Linux](https://img.shields.io/badge/platform-Linux-FCC624)](docs/LINUX_GNOME_PREVIEW.md)
[![macOS](https://img.shields.io/badge/platform-macOS-555555)](docs/MACOS_PREVIEW.md)
[![Developed with ChatGPT](https://img.shields.io/badge/developed%20with-ChatGPT-10A37F)](https://chatgpt.com/)
[![Fork](https://img.shields.io/badge/fork-DeskLoaf-lightgrey)](https://github.com/freakme83/deskloaf)

**A little purr in every pixel.**

## For Boncuk 🐾

<p align="center"><img src="docs/images/boncuk-photo.jpg" alt="Boncuk" width="320"></p>

I created this application inspired by my British Shorthair boy, Boncuk, who was born on January 3, 2024.

Boncuk is a very special part of my family, bringing love and joy into my life. Every day I spend with him means so much to me.

With this little application, I wanted to bring Boncuk onto my screen and share some of the happiness he brings me. I hope he brings a smile to your face, too.

**I’m so glad you’re in my life, Boncuk. ❤️**

Boncuk is a free, offline desktop cat companion inspired by my real cat. It walks, rests and plays along your desktop. A native Windows app, a GNOME Wayland extension, a Linux X11 source preview and a universal native macOS app share the same character and behavior contract.

Boncuk is a public fork of [DeskLoaf](https://github.com/freakme83/deskloaf), developed with ChatGPT under the direction of [mkaand](https://github.com/mkaand).

![Boncuk walking above the Windows taskbar](docs/images/boncuk-desktop-preview.jpg)

*Boncuk on the owner's Windows desktop, captured during preview development.*

## Meet Boncuk

<p align="center">
  <img src="preview/windows/frames/00.png" alt="Walking" width="150">
  <img src="preview/windows/rest/seated-00.png" alt="Seated" width="150">
  <img src="preview/windows/rest/loaf-00.png" alt="Loaf" width="150">
  <img src="preview/windows/rest/sleep-00.png" alt="Sleeping" width="150">
</p>
<p align="center">
  <img src="preview/windows/rest/stretch-00.png" alt="Stretch pose" width="150">
  <img src="preview/windows/rest/belly-00.png" alt="Belly-up pose" width="150">
  <img src="preview/windows/rest/groom-01.png" alt="Paw grooming" width="150">
  <img src="preview/windows/rest/box-00.png" alt="Cardboard box" width="150">
</p>

## Features

- Eight behaviors: walk, seated blink, loaf, sleep, stretch, belly-up, grooming and cardboard box.
- Autonomous, demo and manual animation modes; Calm, Normal and Active activity levels.
- Smooth pose transitions, pixel-preserving scaling and ground-aligned walking.
- Local controls for size, pause, hide and display placement (platform capabilities differ).
- Windows: standalone WPF EXE with embedded Boncuk sprites, paw-shaped tray icon, local settings, optional startup and fullscreen auto-hide, diagnostics and horizontal drag.
- Optional Screen Saver Mode blurs the OS-reported desktop work area while keeping reserved taskbars/docks outside the overlay. Auto-hidden/non-reserving panels and mixed-DPI behavior require physical validation.
- No account, AI subscription, API key or internet connection is required for normal playback.

The original 40 PNGs remain intact. The shared portable runtime contains nine clips and 110 frame entries, including both walk directions. Walk timing is 24 frames at 30 ms per direction. Sleep and grooming use eight frames each; stretch and belly use 20 samples each. Stretch and belly are raster deformations, and sleep/grooming add interpolated frames, not new anatomical artwork.

## Download and run

**Downloads:** [GitHub Releases](https://github.com/mkaand/boncuk/releases). v0.9.2 brings Boncuk's full story and a clickable GitHub link to the GNOME and macOS About windows, with a proportionate photograph. Previous versions remain available. All four platforms use the same canonical version and commit; platform-specific physical acceptance remains necessary.

| Platform | Preview | Instructions |
| --- | --- | --- |
| Windows | Native single-file EXE | Download the portable EXE directly or extract the Windows ZIP; no companion asset directory or PowerShell required. [Windows guide](preview/windows/README.md) |
| Linux GNOME 46 (Wayland) | Native GNOME extension | Graphical .deb installer (Ubuntu/Zorin GNOME 46); offline .run or ZIP alternatives. Launch Boncuk from the application menu. [GNOME guide](docs/LINUX_GNOME_PREVIEW.md) |
| Linux X11 | Experimental Qt source preview | X11 session and documented dependencies required. [X11 guide](docs/LINUX_X11_PREVIEW.md) |
| macOS 13+ | Universal AppKit app (arm64/x86_64) | CI build and native self-test; ad-hoc signed, not notarized. [macOS guide](docs/MACOS_PREVIEW.md) |

Windows previews are unsigned; inspect SHA-256 and the actual Authenticode status in build-info. Do not disable SmartScreen, Defender or download-provenance protections.

## Platform support

| Feature | Windows WPF | Qt Windows / X11 | GNOME Wayland | macOS |
| --- | --- | --- | --- | --- |
| Built-in Boncuk and 8 behaviors | Supported | Supported | Supported | Supported |
| Local settings, positioning and diagnostics | Supported | Supported | Supported | Supported |
| Mouse interaction | Supported | Supported | Opt-in | Opt-in |
| Startup | Optional | Optional | Extension enablement | Optional Login Items |
| Fullscreen | Experimental | Experimental EWMH | Compositor policy | Experimental geometry |

## Acceptance and limitations

Windows walking and baseline interactions were accepted on a real Windows 11 desktop; OP-007/008 resource measurements are recorded. A minor contour issue was deferred; recent refinements need physical regression acceptance. GNOME Shell 46 / Wayland OP-009 alpha.2 passed 5/5 physical checks; newer controls/refinements await batched acceptance. X11 is virtually tested with XCB; macOS has no physical acceptance yet. Automated tests do not prove mixed-DPI, all compositor or physical desktop behavior.

The frozen experimental Qt build is not distributed as a product until dependency redistribution review is complete. See [shared runtime](docs/SHARED_RUNTIME.md) and [Windows acceptance history](docs/WINDOWS_ACCEPTANCE.md).

## Roadmap

| Milestone | Status |
| --- | --- |
| Windows foundation, performance, shared runtime | Implemented; outstanding acceptance/redistribution items documented |
| Linux and macOS previews | Implemented; physical acceptance varies |
| v0.6.x animation and autonomous refinements | Tagged alpha.4, 6/6 CI |
| v0.9.0 | Boncuk photo, About update and removal of Custom Cat |
| v0.8.0 development prerelease | OP-014 and OP-015; Screen Saver Mode remains experimental, physical acceptance pending |
| v0.8.1 development prerelease | OP-017: desktop work-area blur and graphical GNOME 46 Debian package |
| v0.8.2 release | GNOME Screen Saver activation fix and Preview now; physical acceptance pending |
| Sprint 12 / v1.0 Stable | Trusted Windows signing, SmartScreen acceptance, license audit and official release required |

See [development plan](docs/BONCUK_PLAN.md), [changelog](CHANGELOG.md) and [signing policy](docs/CODE_SIGNING.md).

## Versioning and signing

[VERSION](VERSION) is the shared canonical version. The six-job CI gate covers Windows native, Windows shared host, shared runtime, Linux X11, GNOME Wayland and macOS. Version numbers use MAJOR.MINOR.PATCH without suffixes; Release notes distinguish development releases from signed v1.0 Stable. Existing tags are immutable. A passing PR does not equal a stable release or physical acceptance.

The stable Windows EXE must have a trusted timestamped Authenticode signature; SmartScreen acceptance is separate. Signing provider selection and artwork/third-party license review remain open. No provider has been approved or configured.

## Credits and license

**Original project:** [DeskLoaf](https://github.com/freakme83/deskloaf), by [freakme83](https://github.com/freakme83). Thank you for the original idea, macOS runtime and character-production toolkit. The upstream [production skill](SKILL.md) remains available.

**Boncuk fork:** directed by [mkaand](https://github.com/mkaand); software development and character artwork produced with ChatGPT. Physical testing and character feedback by the owner.

The [MIT license](LICENSE) covers source code, with upstream copyright notices preserved. The inherited [Yoko artwork terms](LICENSE-ASSETS.md) are separate; Yoko artwork is not shipped in Boncuk Windows packages. Original Boncuk pixel art is publicly viewable by owner authorization; a separate standalone artwork reuse license has not yet been chosen. Real reference photographs and videos remain private.

Feedback and contributions are welcome through GitHub pull requests.

Windows v0.8.3 adds **Screen Saver Mode → Preview now** in the tray menu. The preview does not request the display-awake inhibitor or Windows lock and does not modify preferences. GNOME's Preview now is separately available; GNOME Shell can require logout/login after an extension upgrade. Physical GUI acceptance remains pending.

