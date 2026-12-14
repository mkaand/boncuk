# Boncuk development plan

**Status:** Foundation in progress; owner approved the slimmer, longer, stripe-free character direction. Windows walking v0.0.6 is owner-accepted; v0.0.9 interaction and public assets are CI-verified; alpha candidate uses canonical versioning and a visual transition bridge.

## Product intent

An offline desktop companion inspired by Boncuk, with a reusable character pipeline. The slogan is **A little purr in every pixel.**

## Initial milestones

| Milestone | Scope | State |
| --- | --- | --- |
| Foundation | Branding, attribution, asset policy, baseline verification | In progress |
| Character | Private intake, approved identity brief, master art and batch animation reviews | Pending |
| Windows | Native desktop overlay, shared runtime loader, playback, tray, settings and display/DPI tests | Proposed |
| Linux | Evaluate X11 and Wayland separately; desktop overlay, playback, tray and packaging | Proposed |
| macOS | Preserve upstream compatibility; test a separately branded Boncuk bundle | Proposed |
| Release | CI, platform acceptance, asset rights review, packaging | Pending |

Platform order and implementation choices are proposals, not commitments. Select the runtime technology after a focused feasibility review. Do not claim working Windows, Linux or Boncuk macOS builds until tested.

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

1. Complete anatomical transition clips, stretch and roll motion; preserve accepted walk.
2. Batch Windows alpha acceptance, then settings, DPI and multi-monitor work.
3. Measure performance and improve portable distribution; evaluate Linux and macOS ports.
4. Keep code MIT, preserve upstream credits, and decide separate Boncuk artwork reuse terms before stable release.
