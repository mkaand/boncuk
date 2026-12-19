# Boncuk development plan

**Status:** Windows 0.2.x development milestone closed at owner direction, using v0.2.0-alpha.13 as unsigned reference. Residual minor contour defect deferred, not visual PASS. OP-008 CPU/memory improvements recorded. Active milestone: v0.7.x Custom Pet Platform; v0.6.0-alpha.4 main CI and immutable tag verified; OP-009 5/5 physical PASS on alpha.2. Trusted signing and redistribution review remain open.

## Product intent

An offline desktop companion inspired by Boncuk, with a reusable character pipeline. The slogan is **A little purr in every pixel.**

## Milestones

| Sprint | Scope | State |
| --- | --- | --- |
| 0 | Foundation | Completed |
| 1–5 | Windows runtime, current eight behaviors, interaction and personalization | Accepted on owner desktop |
| 6 | Performance and distribution | Optimization cycle closed with mixed memory results; distribution/signing pending |
| 7 | Shared character runtime | Core, behavior, raster, geometry and host/session CI passed; Qt source and frozen host CI passed; local evaluation build and dependency audit candidate; redistribution review open |
| 8 | Linux (X11 and Wayland separately) | X11 virtual CI PASS; GNOME 46 Wayland alpha.2 physical OP-009 PASS; alpha.4 refinement CI PASS; physical refinement acceptance pending |
| 9 | macOS AppKit adaptation | Universal native alpha.1 automated build/self-test PASS; alpha.2 controls merged; synchronized alpha.4 CI PASS; physical NOT TESTED (owner has no Mac) |
| 10 | Advanced anatomical animations | Completed automated scope; alpha.4 main 6/6 CI and tag PASS; physical refinements pending |
| 11 | Custom pet platform | PR #44 merged after 6/6 CI PASS; WPF native loader and Qt source host integrated; physical UI acceptance, GNOME/AppKit custom integration and friendly names pending |
| 12 | Stable multiplatform release | Pending; trusted Windows Authenticode signature and SmartScreen acceptance mandatory (owner decision 2026-12-17) |

Version roadmap: 0.2.x Windows/shared runtime, 0.4.x Linux, 0.5.x synchronized Windows/Linux/macOS previews, 0.6–0.9 advanced animation/custom pets. Distribution/signing work remains open (0.3.x deferred); 1.0 stable subject to acceptance. Owner requires common version and parallel platform CI from 0.5.0-alpha.1 onward. A common version does not imply exact platform feature parity or automatic device updates. macOS physical testing will not be assigned to the owner.

## Shared character contract

Reuse the existing [runtime schema](SPRITE_PROCESSING.md#runtime-package-and-build) rather than defining incompatible sprite formats. Core clips are seated-idle, walk-right and walk-left. Review optional complete rest and transition sets after core approval. Preserve the seated scale, ground anchor, frame timing and nearest-neighbor rendering across platforms.

Keep identity and behavior data separate from the platform shell. No AI, cloud service or account should be required for normal runtime operation (proposed design target).

## Asset rights and privacy

- Preserve the original [MIT code license](../LICENSE) and upstream attribution.
- [Yoko demo artwork](../LICENSE-ASSETS.md) is NOT MIT-licensed. Do not ship, repackage or republish it in Boncuk releases without separate permission. Audit inherited artwork, previews, fixtures and build dependencies before publishing any Boncuk release; if needed, seek permission or replace restricted assets and review the public fork's inherited contents and history.
- Keep original pet photos, videos, private prompts, unapproved drafts and credentials outside Git and public CI. On 2026-12-14 the owner expressly authorized publishing original Boncuk pixel-art animations and frames in the public repository. Publish only those derivatives and preview builds, never the source photographs/videos, private prompts or Yoko assets. A broader standalone artwork license has not yet been selected; retain the upstream separate asset notice.
- Use [the production skill](../SKILL.md) for validation, with the owner's approved Boncuk-specific workflow: batch animation review rather than individual owner approvals. Preserve identity, validate each clip internally, and review the working package with the owner. Do not overwrite approved artwork or installed apps.

## Verification

Maintain upstream tests and existing character contracts. Add platform-neutral validation where possible and native smoke tests on each target OS. Record PASS, PARTIAL, FAIL, PENDING or NOT TESTED with evidence. The owner delegates routine CI and merges after successful verification; do not merge failing or unverified runtime changes. No release containing inherited restricted demo assets.

## Next work

1. Owner priority 2026-12-17: publish the synchronized v0.7.0 prerelease for all existing platforms; no additional runtime features. Include a Custom Cat Template ZIP only. Defer GNOME/AppKit custom integration, friendlier names and the Custom Cat Creator wizard to subsequent development. Batch physical acceptance later; macOS physical testing remains unavailable.
2. Use milestone-based physical acceptance; avoid repeating passed tests unnecessarily. Direct drag and transition blending remain open. No automatic session or security changes.
3. Prepare trusted code signing and third-party redistribution review in parallel. Sprint 12 requires a trusted, timestamped standalone EXE and a real SmartScreen acceptance test without disabling security controls. Evaluate Microsoft Store as an additional channel; see CODE_SIGNING.md.
4. Defer residual Windows seam refinement to the advanced animation milestone; no repeated Windows CPU/RAM tests unless a material regression is observed.

Owner versioning decision (2026-12-17): use numeric MAJOR.MINOR.PATCH versions from v0.7.0 onward. Preview status is recorded in GitHub Releases metadata; no suffixes in new version names. Never move historical tags. Future publication requires explicit owner approval and the complete CI/release gate; v1.0 stable signing requirements remain unchanged.

Owner priority: before Sprint 12, close Linux/macOS feature gaps against Windows. Preserve all published v0.7.0 assets and tags. Owner clarification: all platforms must use the same numeric release version; rebuild Windows unchanged and publish the synchronized v0.7.1 packages only after the complete gate passes. No Mac physical test requested; Creator wizard deferred.

Parity batch 2: X11 local preferences and positioning added; GNOME/AppKit interaction and startup differences still open. No release until verification.

Parity batch 3: opt-in, session-local GNOME/AppKit mouse interaction and deterministic click-reaction timing. Physical input acceptance remains pending.

Parity batch 4: opt-in X11 autostart and macOS Login Items, on-demand process diagnostics on X11/macOS and extension-local callback/texture counters on GNOME. OS startup and graphical acceptance are not proven by CI. No system changes without user interaction. Fullscreen/topmost platform differences and final release audit remain open.

Parity batch 5: opt-in X11 EWMH and macOS geometric fullscreen detection, macOS topmost control, GNOME compositor fullscreen timer suspension. GNOME Shell retains its native stacking policy; do not claim identical window semantics. Synchronized v0.7.1 candidate, including direct portable Windows EXE plus existing ZIP. All four platform packages and template must pass CI and release integrity checks before publication. Physical acceptance and signing remain open.


Owner-approved BUG-012 hotfix (2026-12-17): v0.7.1 Windows OP-010 8/8 PASS, clean Sandbox starts but Edge trust warning observed; GNOME clean install PASS and OP-012 10/12 PASS (Custom Cat nested menu FAIL, default recovery PENDING). Fix only GNOME character menu, synchronize all packages at v0.7.2 with seven PR checks and full main release gate. Preserve older releases. Sprint 12 remains on hold pending trusted signing approval. GNOME physical retest required; macOS physical test unavailable.

2026-12-18 owner direction: OP-013 physical GNOME v0.7.2 acceptance PASS (menu/startup, import dialog, custom cat, default recovery); combined GNOME acceptance PASS. Windows OP-010 v0.7.1 8/8 PASS; Sandbox started with Edge download warning and no observed SmartScreen execution warning. SignPath Foundation rejected the application on public-visibility grounds. Continue unsigned development; signing must not block feature development. No macOS signing expectation. Revisit the final stable release signature gate separately before publishing v1.0. Keep existing release tags/assets unchanged.

Pre-Sprint-12 expansion, synchronized v0.8.0 target (publication needs separate authorization):
- OP-014: Quit/relaunch lifecycle, including native GNOME application menu launcher. Audit existing Windows, X11, macOS tray/menu Quit and normal relaunch.
- OP-015: optional cross-platform Screen Saver Mode; see [Screen Saver Mode contract](SCREEN_SAVER_MODE.md). Ports to Windows WPF, Linux X11, GNOME 46 and macOS AppKit; do not claim physical parity from virtual CI.

OP-017 (v0.8.1 development prerelease): graphical GNOME 46 Debian installer, explicit per-user migration, desktop menu/quit lifecycle, and taskbar-excluding work-area blur on four native hosts. Physical Windows display timeout and Linux v0.8.0/0.8.1 tests remain pending. Owner approved v0.8.1 publication after complete CI; future releases require separate approval.

OP-019 v0.8.2 candidate: investigate Zorin timed Screen Saver failure, handle unchanged work-area notifications and synthetic pointer motion, add session-safe Preview now. GNOME drag works when session-only interaction is enabled. Physical acceptance and explicit publication approval remain pending.

Owner approved v0.8.2 as a normal GitHub release, not marked prerelease. Windows v0.8.1 visual blur PASS; GNOME v0.8.2 and physical monitor timeout tests pending. This release authorization does not extend to later versions.
