# Boncuk development plan

**Status:** Windows 0.2.x development milestone closed at owner direction, using v0.2.0-alpha.13 as unsigned reference. Residual minor contour defect deferred, not visual PASS. OP-008 CPU/memory improvements recorded. Active milestone: synchronized multiplatform v0.6.x animation refinement; OP-009 5/5 physical PASS on alpha.2. Trusted signing and redistribution review remain open.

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
| 9 | macOS AppKit adaptation | Universal native alpha.1 automated build/self-test PASS; alpha.2 controls candidate; physical NOT TESTED (owner has no Mac) |
| 10 | Advanced anatomical animations | In progress; alpha.1 sleep CI PASS; alpha.2 stretch/belly CI PASS; alpha.3 grooming CI PASS; alpha.4 autonomous behavior candidate |
| 11 | Custom pet platform | Next milestone after autonomous behavior CI; validated local character import and selection prioritized |
| 12 | Stable multiplatform release | Pending |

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

1. First synchronized platform CI PASS (PR #38). Finish macOS controls, then advanced animations/custom pets; GNOME core OP-009 complete, refinements await batched physical acceptance.
2. Use milestone-based physical acceptance; avoid repeating passed tests unnecessarily. Direct drag and transition blending remain open. No automatic session or security changes.
3. Keep distribution/signing and third-party redistribution review open in parallel (0.3.x milestone deferred, not complete).
4. Defer residual Windows seam refinement to the advanced animation milestone; no repeated Windows CPU/RAM tests unless a material regression is observed.
