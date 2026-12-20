# Microsoft Store and Mac App Store preparation

> Historical preparation notes: Boncuk is now published on Microsoft Store. Publication status, pricing, listing text and outstanding tasks below reflect the earlier preparation stage and may be outdated. Confirm current details in Partner Center. Trial expiry and purchase behavior still require end-to-end verification.


Status: test packaging in progress. A Microsoft developer account and draft Boncuk Store listing exist. No production Store package has been submitted or published. This document does not authorize a release or change existing distribution or application behavior.

Baseline: Boncuk v0.9.2, commit e8925311ab3fb0dd275be4f01c4461bd2a02f420.

## Windows

- The existing Windows WPF executable is built in `.github/workflows/boncuk-preview.yml`. `tools/build_boncuk_msix.ps1` creates an unsigned MSIX using caller-supplied identity; CI also builds a candidate with the reserved Store identity. Signed installation, startup, and Windows desktop tests are still needed.
- The standalone build uses the current user's Run registry key for optional startup. The experimental Store build declares a disabled-by-default Windows startup task and requests enabling only through the tray action. Test it on an installed package, including user and policy restrictions.
- The Boncuk name is reserved and package identity values are configured for the isolated CI candidate.
- Build an MSIX and verify installation, update, removal, startup, settings, system tray, animations, fullscreen behavior, and Screen Saver Mode on Windows. Also test migration and coexistence with the existing portable build.
- An English listing draft, screenshot requirements and acceptance notes are prepared in [MICROSOFT_STORE_LISTING.md](MICROSOFT_STORE_LISTING.md). Genuine final-build screenshots, app logo review, support contact and a stable public privacy URL still need completion. Do not claim certification until certification is complete.
- Microsoft re-signs Store MSIX packages after certification. This does not sign the existing standalone GitHub EXE.

Sources:
- https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/publish-first-app
- https://learn.microsoft.com/en-us/windows/apps/desktop/modernize/desktop-to-uwp-extensions
- https://learn.microsoft.com/en-us/windows/apps/package-and-deploy/code-signing-options

## macOS

- `preview/macos/build.sh` creates a universal app, generates bundle identifier `com.mkaand.boncuk`, and uses ad-hoc signing. It is not a Mac App Store build.
- `tools/build_boncuk_macos_sandbox.sh` creates an isolated, ad-hoc signed test copy using `preview/macos/store-sandbox.entitlements`. It is not an Apple Distribution signed package. Investigate a reproducible Apple Distribution signing and upload workflow; register the bundle ID only after the account holder has access and availability is confirmed.
- Verify the menu bar, overlay, optional login, screen saver, fullscreen detection, settings, legacy cleanup, About link, install, update and removal on an actual Mac with the Store sandbox enabled. Investigate any sandbox-induced limitations before proposing behavior changes.
- Assess migration of existing preferences and legacy cleanup: the sandbox changes the app's accessible filesystem. Do not assume automatic access to pre-sandbox user files.
- Prepare an accessible privacy policy link both in the app and App Store Connect, accurate privacy disclosures, support contact, English metadata, screenshots, age rating and review instructions.
- Separately assess Developer ID signing and notarization for direct GitHub distribution.
- Automated self-tests do not constitute real-desktop or App Review acceptance.

Sources:
- https://developer.apple.com/app-store/review/guidelines/
- https://developer.apple.com/documentation/xcode/configuring-the-macos-app-sandbox
- https://developer.apple.com/help/app-store-connect/manage-app-information/manage-app-privacy/
- https://developer.apple.com/help/account/certificates/create-developer-id-certificates/

## Microsoft Store purchase and trial decision

The owner selected a seven-day time-limited trial followed by a one-time purchase through the Microsoft Store app listing. The chosen base price is EUR 4.99 for the Lithuania market; actual prices may vary by market. This replaces the earlier annual subscription proposal. Do not create a subscription add-on or configure an automatically renewing payment.

When a trial expires while Boncuk is running, the owner wants animation stopped and a purchase option displayed. The experimental Store build polls the Microsoft Store app license every minute, stops the animation when the Store reports an inactive license, and offers the app purchase. An unavailable license service does not itself mark the license inactive. Real Store license, offline behavior, startup, and physical device testing remain outstanding. No paid Store listing has been published.

Store license APIs need a Store-issued license for realistic testing; distinguish a failure to obtain a license from an expired trial. The source should remain buildable. Once paid distribution is ready, the owner intends to remove prebuilt GitHub releases; do not remove them during preparation.

- Configure the parent app at the chosen EUR 4.99 base price and select a time-limited seven-day app trial. The exact market price may vary.
- Use `Windows.Services.Store` to assess the app license and updates when appropriate. Do not claim trial behavior is implemented until end-to-end tested on a Store-issued license.
- Microsoft account type and payment and tax profile requirements must be satisfied.
- English-language listing is the target. Turkey can be included; worldwide distribution is the current direction.
- Verify distribution and artwork rights for paid distribution. Keep third-party Yoko artwork separate.
- Apple store pricing and trial mechanisms must be verified independently. No Apple-specific pricing configuration has been finalized.

Sources:
- https://learn.microsoft.com/en-us/windows/uwp/monetize/implement-a-trial-version-of-your-app
- https://learn.microsoft.com/en-us/windows/apps/publish/publish-your-app/msix/price-and-availability
- https://learn.microsoft.com/en-us/uwp/api/windows.services.store.storecontext.getapplicenseasync
- https://learn.microsoft.com/en-us/windows/apps/publish/partner-center/open-a-developer-account
- https://developer.apple.com/app-store/review/guidelines/
