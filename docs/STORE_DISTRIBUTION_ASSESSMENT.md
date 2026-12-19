# Microsoft Store and Mac App Store preparation

Status: test packaging in progress. No developer account, production Store package, subscription, payment system, or Store listing has been created. This document does not authorize a release or change existing distribution or application behavior.

Baseline: Boncuk v0.9.2, commit e8925311ab3fb0dd275be4f01c4461bd2a02f420.

## Windows

- The existing Windows WPF executable is built in `.github/workflows/boncuk-preview.yml`. `tools/build_boncuk_msix.ps1` creates an unsigned MSIX using caller-supplied identity; CI uses test-only identity values. An actual Store identity, signed installation, startup, and Windows desktop tests are still needed.
- The current optional startup implementation in `preview/windows/Startup.cs` writes to the current user's Run registry key. Test a packaged build and preserve the user's startup choice; assess the supported packaged startup task mechanism before selecting an implementation.
- Reserve the name and obtain package identity and publisher values from Partner Center. Do not invent a publisher identity.
- Build an MSIX and verify installation, update, removal, startup, settings, system tray, animations, fullscreen behavior, and Screen Saver Mode on Windows. Also test migration and coexistence with the existing portable build.
- Prepare English product description, real screenshots, app logo, age rating, support contact and privacy disclosures. Do not claim certification until certification is complete.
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

## Store subscription decision

The owner selected a seven-day free trial followed by a EUR 5 annual auto-renewing subscription, subject to Store availability and price tiers. When the trial or subscription expires, the animation should stop and a renewal screen should be shown. Store integration, license verification, and offline handling are not implemented or tested yet. The free downloadable source should remain buildable. When paid distribution is ready, the owner intends to remove prebuilt GitHub releases; do not remove them during preparation.

- Microsoft supports a one-year subscription and a one-week trial, subject to the available combinations in Partner Center. Microsoft says some trial periods are unavailable for some subscription periods. Confirm the exact combination and price tier in the account before claiming it is available. The trial needs a payment instrument and converts to a paid subscription unless canceled. Microsoft documentation says the trial cannot be changed after publishing the add-on.
- Apple allows subscription introductory free trials, but an auto-renewing subscription must provide ongoing value. Review eligibility for Boncuk's actual offering without inventing new services or promising updates.
- Apple requires the Paid Apps Agreement, banking and tax information for in-app purchases. Microsoft account type must match the owner's circumstances; an individual account is for distribution unrelated to a business, trade or profession. A paid offer alone does not settle the classification.
- Both stores require their respective purchase and entitlement integration. Microsoft documents cached licenses when offline; test first acquisition, expiry, renewal, cancellation and offline behavior before promising offline operation. Apple StoreKit offline behavior remains to be verified.
- Do not alter the existing free GitHub releases or existing user access without a separate product decision. Decide whether store-only paid distribution is appropriate, and verify that its distribution and artwork rights are sufficient.
- English-language listing is the target. Turkey may be included in distribution; worldwide distribution is the current direction.
- Existing Boncuk art and photos require an explicit rights inventory and clearance for paid distribution. Keep third-party Yoko artwork separate.

Sources:
- https://learn.microsoft.com/en-us/windows/uwp/monetize/enable-subscription-add-ons-for-your-app
- https://learn.microsoft.com/en-us/uwp/api/windows.services.store.storecontext.getapplicenseasync
- https://learn.microsoft.com/en-us/windows/apps/publish/partner-center/open-a-developer-account
- https://developer.apple.com/app-store/review/guidelines/
- https://developer.apple.com/help/app-store-connect/configure-in-app-purchase-settings/overview-for-configuring-in-app-purchases/
- https://developer.apple.com/help/app-store-connect/manage-your-apps-availability/manage-availability-for-your-app-on-the-app-store/
