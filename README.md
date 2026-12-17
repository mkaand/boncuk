# 🐾 Boncuk

[![Version](https://img.shields.io/badge/version-0.6.0--alpha.1-orange)](VERSION)
[![Windows CI](https://github.com/mkaand/boncuk/actions/workflows/boncuk-preview.yml/badge.svg?branch=main)](https://github.com/mkaand/boncuk/actions/workflows/boncuk-preview.yml)
[![Code license](https://img.shields.io/badge/code%20license-MIT-blue)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows-0078D4)](preview/windows/README.md)
[![Developed with ChatGPT](https://img.shields.io/badge/developed%20with-ChatGPT-10A37F)](https://chatgpt.com/)
[![Fork](https://img.shields.io/badge/fork-DeskLoaf-lightgrey)](https://github.com/freakme83/deskloaf)

**A little purr in every pixel.**

Boncuk is a free, locally running desktop pet inspired by my real cat. This is a public fork of [DeskLoaf](https://github.com/freakme83/deskloaf), developed by **ChatGPT** under the direction of [mkaand](https://github.com/mkaand), with original Boncuk artwork and a Windows-native runtime.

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

The original golden, stripe-free Boncuk character includes a 24-frame walk, seated blinking, loaf, subtle sleep breathing, and animated stretch and belly-up poses. Two 12-frame clips are derived locally at startup from the original stretch and belly-up sprites, preserving the ground anchor. All 40 original PNGs are tracked with a verified [asset manifest](preview/windows/asset-manifest.json). A reviewed per-frame contour mask removes 707 protruding edge pixels across the 24 walk frames in Windows and shared exports, preserving the source art, paw registration and gait timing.

## Download and run

1. Open [Windows CI builds](https://github.com/mkaand/boncuk/actions/workflows/boncuk-preview.yml).
2. Select a successful main-branch run and download its Windows preview artifact (GitHub sign-in may be required).
3. Extract `Boncuk.exe` from the ZIP and double-click it. All 40 sprite files are embedded; no companion asset directories are needed. Keep the accompanying license and documentation for redistribution.

No PowerShell execution-policy changes, AI subscription, API keys or network connection are required at runtime. The EXE is unsigned. See the [code signing policy](docs/CODE_SIGNING.md). The CI package includes SHA-256 and actual Authenticode status. This is an **alpha**, not a stable release.

## What Boncuk does

- Walks along the primary display's taskbar, turning at the edges.
- Automatically alternates walking and rest, or shows all eight states in Demo Mode.
- Blinks in response to a left click in Autonomous mode; can be dragged horizontally.
- Supports pause/resume, hide/show and quit via a custom paw-shaped tray icon.
- Uses an anchored, single-raster premultiplied blend (300 ms walk/seated, 180 ms other poses), retaining opacity in overlapping areas and continuing from the visible image when interrupted. Walking exits at an exact completed gait cycle; anatomical transition artwork remains pending.
- Paw grooming includes four distinct poses; cardboard box includes a blinking rest pose. Both are available in autonomous, demo and manual modes.
- Stretch has a single 1.8-second motion cycle; belly-up has a repeating 1.5-second paw-motion cycle. These are local texture deformations, not a full roll or skeletal rig.
- Settings: four sizes, Calm/Normal/Active behavior, System/Light/Dark settings appearance, always-on-top and click reaction toggles. Preferences are stored locally.
- The original paw icon is embedded in Boncuk.exe and used in the system tray.
- Single-file Windows executable with embedded sprites, one running instance per user/session, and deadline-based animation scheduling; paused and hidden states stop animation polling.
- Experimental display selection with primary-display fallback; mixed-DPI configurations are not yet verified.
- Optional fullscreen auto-hide on the selected display (off by default); animation is suspended while hidden. Local diagnostic benchmark and CI resource report. Tray Diagnostics includes an explicit 60-second live CPU/RAM measurement and a local read-only report including animation wakeup and sprite-update counts.
- Optional Start with Windows tray controls (off until explicitly enabled), path update, disable and versioned About dialog.

| Platform | Status |
| --- | --- |
| Windows | Alpha; walking accepted on a real Windows 11 desktop |
| Linux | Planned; X11 and Wayland feasibility to be evaluated separately |
| macOS | Inherited DeskLoaf implementation; Boncuk adaptation pending |

Windows v0.1.0-alpha.10 passed the owner's OP-006 functional acceptance (12/12 groups); new versions require regression acceptance. SmartScreen and performance optimization remain open. See [Windows documentation](preview/windows/README.md) and the [acceptance history](docs/WINDOWS_ACCEPTANCE.md).

## Shared character runtime

The first portable exporter builds a DeskLoaf-compatible core package (seated idle and both walk directions) from accepted Boncuk art, preserving pixels and cadence. An optional Boncuk portable v1 sidecar adds the remaining six clips and all eight behavior definitions, keeping the upstream three-clip contract intact. The Python reference engine executes the portable state and timing contract, and a shared raster renderer resolves atlas frames, facing and alpha-safe pose blends. A logical desktop geometry/controller layer coordinates walking strides, screen edges, scaling and anchor placement. A shared host protocol and session now coordinate window lifecycle, pause, visibility, pointer interaction and monitor fallback. An experimental Qt Windows host connects the shared runtime to a translucent overlay and tray; it is distributed separately as a source-run preview. A separate PyInstaller one-directory build candidate is compiled and exercised in CI; frozen redistribution remains gated on third-party license review. An isolated local build script is available for personal evaluation. It is not a replacement for the accepted Windows EXE or a Linux/macOS application. See [shared runtime](docs/SHARED_RUNTIME.md).

## Roadmap

- 0.1.x: complete movement and transition animations, interaction polish, batch Windows acceptance.
- 0.2.x: settings, activity and size, DPI and multiple displays.
- 0.3.x: performance, portable packaging and distribution.
- 0.4.x / 0.5.x: Linux / macOS adaptation.
- 1.0.0: stable multiplatform milestone, subject to platform acceptance.

See the [development plan](docs/BONCUK_PLAN.md) and [changelog](CHANGELOG.md).

## Versioning

[VERSION](VERSION) is the canonical Semantic Versioning source for the Windows assembly, tray label and CI artifact name. Alpha builds use prerelease identifiers; stable releases require explicit acceptance. Successful main-branch CI creates immutable alpha version tags; existing tags are never moved. Downloadable GitHub Releases remain separate from CI artifacts.

## Code signing policy

[Trusted signing roadmap and current unsigned status](docs/CODE_SIGNING.md). No signing provider has been approved or configured. Checksums do not replace a trusted signature.

## Credits and license

**Original project:** [DeskLoaf](https://github.com/freakme83/deskloaf), by [freakme83](https://github.com/freakme83). Thank you for the original idea, macOS runtime and character-production toolkit. The upstream [production skill](SKILL.md) remains available.

**Boncuk fork:** directed by [mkaand](https://github.com/mkaand); software development and character artwork produced with ChatGPT. Physical testing and character feedback by the owner.

The [MIT license](LICENSE) covers source code, with upstream copyright notices preserved. The inherited [Yoko artwork terms](LICENSE-ASSETS.md) are separate; Yoko artwork is not shipped in Boncuk Windows packages. Original Boncuk pixel art is publicly viewable by owner authorization; a separate standalone artwork reuse license has not yet been chosen. Real reference photographs and videos remain private.

Feedback and contributions are welcome through GitHub pull requests.

## Linux X11 preview

The Windows WPF optimization milestone is closed with a known minor contour imperfection deferred at the owner's direction. The unsigned v0.2.0-alpha.13 remains the Windows milestone reference. Distribution/signing (v0.3.x) stays open; Linux development proceeds without waiting for it. See [Linux X11 source preview](docs/LINUX_X11_PREVIEW.md). Wayland and physical Linux acceptance remain pending.

For GNOME 46 Wayland, see the experimental [native GNOME extension](docs/LINUX_GNOME_PREVIEW.md). It is separate from X11 and requires explicit enablement; CI package tests do not prove compositor compatibility.

GNOME Shell 46 / Wayland physical acceptance OP-009: 5/5 PASS for alpha.2. Alpha.3 adds deadline scheduling, activity/display/position controls and a single-command offline installer. See [Linux GNOME preview](docs/LINUX_GNOME_PREVIEW.md).

Alpha.4 GNOME candidate adds bounded alpha-correct pose transitions, local persistent preferences and lock/greeter suspension. Direct drag remains deferred; overlay stays non-interactive.

## Unified platform previews

Windows, Linux X11, GNOME Wayland and [macOS](docs/MACOS_PREVIEW.md) now share the canonical version and a single CI tag gate. macOS universal native build/self-test is automated; the owner has no Mac, so physical acceptance is NOT TESTED. An unchanged platform is rebuilt with the shared version, not claimed feature-complete.
