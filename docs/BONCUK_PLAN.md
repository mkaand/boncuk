# Boncuk development plan

**Status:** Windows v0.2.0-alpha.11 owner-accepted (OP-007, 7/7; OP-006 baseline 12/12). Shared runtime reference infrastructure is available. CPU improved across all measured states; memory results mixed and optimization PARTIAL. Trusted signing remains open.

## Product intent

An offline desktop companion inspired by Boncuk, with a reusable character pipeline. The slogan is **A little purr in every pixel.**

## Milestones

| Sprint | Scope | State |
| --- | --- | --- |
| 0 | Foundation | Completed |
| 1–5 | Windows runtime, current eight behaviors, interaction and personalization | Accepted on owner desktop |
| 6 | Performance and distribution | Partial; OP-007 CPU improvement, mixed working set; signing pending |
| 7 | Shared character runtime | Core, behavior, raster, geometry and host/session CI passed; Qt source and frozen host CI passed; local evaluation build and dependency audit candidate; redistribution review open |
| 8 | Linux (X11 and Wayland separately) | Pending |
| 9 | macOS AppKit adaptation | Pending |
| 10 | Advanced anatomical animations | Pending |
| 11 | Custom pet platform | Pending |
| 12 | Stable multiplatform release | Pending |

Version roadmap: 0.2.x shared runtime and Windows optimization; 0.3.x distribution; 0.4.x Linux; 0.5.x macOS; 0.6–0.9 advanced animation/custom pets; 1.0 stable subject to acceptance. Platform implementation choices remain proposals.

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

1. Core export verified against the existing DeskLoaf schema and accepted source pixels.
2. Validate the eight-state portable extension, then implement native loaders and scheduler adapters without inventing missing anatomical transition art.
3. OP-007 functional regression accepted; validate the final WPF rendering batch (premultiplied sprite materialization, batched position updates, richer memory diagnostics) against the OP-007 baseline, then move to v0.2.0 acceptance without further infrastructure-only alphas. Keep the experimental Qt host separate and reuse shared runtime for Linux feasibility; group work into testable product milestones.
4. Keep trusted signing and asset rights review as separate release gates.
