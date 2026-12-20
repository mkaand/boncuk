# Boncuk Microsoft Store listing draft

> Historical preparation notes: Boncuk is now published on Microsoft Store. Publication status, pricing, listing text and outstanding tasks below reflect the earlier preparation stage and may be outdated. Confirm current details in Partner Center. Trial expiry and purchase behavior still require end-to-end verification.


Status: draft for the English (United States) Store listing. The product has not been submitted or published. Review wording against the actual Store build and Partner Center settings before copying it.

## Product name

Boncuk

## Short description

A little pixel-art cat companion for your Windows desktop. Watch Boncuk walk, rest and play while you work.

## Description

Meet Boncuk, a little pixel-art cat who keeps you company on your Windows desktop.

Inspired by a real British Shorthair, Boncuk walks across your screen, takes breaks and changes between a collection of charming poses. Let him explore on his own, try Demo Mode or choose an animation from the tray menu.

Make Boncuk feel at home with adjustable size, activity level, display placement and other settings. You can pause or hide him whenever you need a quieter desktop, and optionally start him with Windows.

Boncuk includes an optional Screen Saver Mode that blurs the desktop work area. Its preview and automatic behavior can be controlled from the application.

Try Boncuk free for seven days. After the trial, purchase Boncuk once through the Microsoft Store to continue using it. The price shown in the Store depends on your market.

## Product features

Enter each line as a separate feature in Partner Center:

- Pixel-art cat companion for your Windows desktop
- Walking, resting, stretching, grooming and more
- Autonomous, demo and manual animation modes
- Adjustable size, activity level and display placement
- Pause, hide and control Boncuk from the system tray
- Optional launch when you sign in to Windows
- Optional Screen Saver Mode with a blurred desktop

## Other listing fields

- What's new: leave empty for the first Store submission.
- Language: English (United States). Verify the uploaded package language and Partner Center listing agree.
- Privacy policy: use a publicly accessible, up-to-date URL for `docs/PRIVACY_WINDOWS.md`. The draft exists on the preparation branch; verify a stable public URL after the final policy is integrated. Do not use a nonexistent main-branch URL.
- Support: use the existing public project issue page, https://github.com/mkaand/boncuk/issues, subject to owner confirmation before publication.
- Pricing: seven-day time-limited app trial and a one-time purchase. The selected base price is EUR 4.99 for the Lithuania market; review other market prices in Partner Center. This is not a subscription.
- Do not list Custom Cat import: it is not a feature of the current Windows build.

## Desktop screenshots

Microsoft requires at least one screenshot for a submission and recommends at least four for supported device families. Desktop screenshots must be actual PNG files, at least 1366 × 768, and no larger than 50 MB each. Use genuine captures from the final Windows Store build, with private information and unrelated application content removed before capture. Do not add marketing text, logos or decorative frames.

The existing `docs/images/boncuk-desktop-preview.jpg` is a real preview image but measures 1213 × 700 and is JPEG; it is not ready for the Store screenshot field.

Suggested captures and optional captions:

1. Boncuk walking on a clean desktop. Caption: `Meet your pixel-art desktop companion.`
2. Boncuk resting in a different pose. Caption: `Watch Boncuk walk, rest and play.`
3. The tray menu showing animation and startup controls. Caption: `Choose animations and control Boncuk from the system tray.`
4. Settings showing the actual available options. Caption: `Adjust Boncuk's size, activity and placement.`
5. Screen Saver Mode preview on a non-sensitive desktop. Caption: `Try the optional blurred desktop screen saver.`

Capture requirements and listings: https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/screenshots-and-images
Listing field limits and first-submission guidance: https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/add-and-edit-store-listing-info

## Submission and acceptance notes

- The current CI artifact is an unsigned candidate, not proof of installation, certification or production readiness.
- Validate install, uninstall, update, animation, tray, settings, fullscreen behavior and Screen Saver Mode on a real Windows desktop.
- Validate opt-in packaged startup, sign-out/sign-in and disabled-by-user behavior.
- Test the Store-provided trial and one-time purchase using a valid Store-issued license, including expiration while running, purchase cancellation, purchase success and temporary offline conditions. Follow Microsoft's current instructions for private testing: https://learn.microsoft.com/en-us/windows/uwp/monetize/in-app-purchases-and-trials
- Run the Windows App Certification Kit and resolve findings before final submission.
- Payment/tax verification, Store language listing and genuine screenshots remain separate Partner Center tasks.
