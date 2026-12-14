# Boncuk development plan

**Status:** Foundation in progress; owner approved the slimmer, longer, stripe-free character direction. Private Windows walking preview v0.0.2 accepted (OP-001, 6/6).

## Product intent

An offline desktop companion inspired by Boncuk, with a reusable character pipeline. The slogan is **A little purr in every pixel.**

## Initial milestones

| Milestone | Scope | State |
| --- | --- | --- |
| Foundation | Branding, attribution, asset policy, baseline verification | In progress |
| Character | Private intake, approved identity brief, master art and individual animation reviews | Pending |
| Windows | Native walking overlay accepted; idle, shared runtime loader, settings and display/DPI tests pending | In progress |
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
- Keep original pet photos, videos, private prompts, unapproved drafts and credentials outside Git and public CI. Use approved, original character derivatives only after explicit publication approval and a rights review.
- Use [the production skill](../SKILL.md) for validation, with the owner's approved Boncuk-specific workflow: batch animation review rather than individual owner approvals. Preserve identity, validate each clip internally, and review the working package with the owner. Do not overwrite approved artwork or installed apps.

## Verification

Maintain upstream tests and existing character contracts. Add platform-neutral validation where possible and native smoke tests on each target OS. Record PASS, PARTIAL, FAIL, PENDING or NOT TESTED with evidence. The owner delegates routine CI and merges after successful verification; do not merge failing or unverified runtime changes. No release containing inherited restricted demo assets.

## Accepted baseline: OP-001 (2026-12-14)

Owner reported PASS for EXE launch, taskbar walking, transparent background, edge reversal, tray pause and tray quit (6/6). Build CI [49359578991](https://github.com/mkaand/boncuk/actions/runs/49359578991) passed. Accepted source merge: `e82fd103f605670884ac68ac052128654d0bd905`. No CPU/RAM, multi-monitor or DPI acceptance yet. Preserve the v0.0.2 package as a regression reference.

## Next work

1. Verify the inherited build and test inventory; establish a baseline without installing anything on owner devices.
2. Collect private character references and confirm identity.
3. Evaluate Windows and Linux overlay options and packaging constraints.
4. Walking-only private Windows preview accepted. Add seated idle and autonomous behavior; complete the shared runtime contract before public release.
