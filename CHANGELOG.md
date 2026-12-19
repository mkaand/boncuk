# Changelog

## 0.9.2

- Show the approved dedication, version and GitHub link in GNOME and macOS About, preserving the photo's proportions and allowing scrolling on smaller displays.

## 0.9.1

- Display the approved Boncuk dedication and a clickable GitHub link in the Windows About window.
- Keep the About content accessible on smaller displays with a scrollable window.

## 0.9.0

- Remove Custom Cat import and selection from the desktop hosts and release assets.
- Remove recognized legacy custom-cat data from the app-owned Windows, GNOME, X11 and macOS stores on normal startup; other files are left untouched.
- Add Boncuk's photo to About and an owner-approved dedication to the README.

## 0.7.2 (development release candidate)

- Fix GNOME Shell 46 Character menu: remove nested collapsible Custom submenu, keep Import cat ZIP directly in Character, refresh only the flat character section after successful import and on enable. Add source-level regression guard; real Shell acceptance pending.
- Synchronize all platform versions; unchanged Windows, X11 and macOS runtime logic. Preserve v0.7.1/v0.7.0 assets and tags. Windows physical v0.7.1 acceptance 8/8; GNOME v0.7.1 acceptance 10/12 with Custom Cat menu failure and recovery pending. Unsigned development release; Sprint 12 signing remains on hold.

## 0.7.1 (development release candidate)

- Synchronize all platform versions; native GNOME and AppKit custom character import, X11 local settings and positioning, opt-in interactions, startup and local diagnostics.
- Add X11/macOS experimental fullscreen detection, macOS topmost control and GNOME fullscreen suspension. Native compositor behavior and physical acceptance remain unverified.
- Rebuild unchanged Windows WPF runtime, publish identical direct portable EXE and ZIP. Preserve v0.7.0 assets and tags; no signing or Creator wizard yet.

## 0.7.0 (prerelease candidate)

- Merge PR #44 after six successful CI jobs: bounded portable ZIP validation, local library, persistent selection and fallback; native WPF and experimental Qt source host support. Default Cat: Boncuk remains embedded; Custom imports prepared animation packages. No photo-to-pixel-art generation yet.
- GNOME/AppKit custom character loading, friendly names and physical acceptance remain pending. First synchronized GitHub prerelease candidate with Windows, GNOME, X11 and macOS assets, checksums and a synthetic Custom Cat Template ZIP. Existing tags remain immutable.
- Sprint 12 requires trusted timestamped Windows signing and separate SmartScreen acceptance.

## 0.6.0-alpha.4

- Autonomous mode: avoid selecting the immediately preceding non-seated activity when leaving Seated; retain relative weights of eligible alternatives. Round Sleep, Belly and Groom target durations upward to full animation cycles after activity scaling. Timer jitter can still affect actual display timing. Preserve demo/manual behavior, frame assets and accepted walk cadence.
- Apply the same rules to WPF, shared Python, GNOME and AppKit engines, with deterministic automated tests. Physical acceptance pending.

## 0.6.0-alpha.3

- Refine grooming across native Windows, Linux X11, GNOME Wayland and macOS: four approved poses plus four 100 ms premultiplied-alpha midpoints. Preserve original key-pose onset times and 2.2 s loop. No source art or walk changes. Shared frame inventory now 110.
- Validate all eight grooming timing boundaries and midpoint construction; visual quality and resource impact remain physically untested. Alpha.2 CI passed all six jobs; keep synchronized gate.

## 0.6.0-alpha.2

- Increase stretch and belly motion sampling from 12 to 20 frames each across all platform adapters. Keep existing spatial deformation, 1.8 s stretch and 1.5 s belly cycles, original source art and ground anchor. Stretch holds its neutral pose after one cycle. Frame inventory increases to 106. New samples use the existing inverse raster motion model, not newly drawn poses.
- Extend timing, count and ground invariants in portable and native tests. Physical visual quality and resource impact remain unmeasured.

## 0.6.0-alpha.1

- Refine sleeping animation across Windows, Linux X11, GNOME Wayland and macOS: eight frames instead of four, 225 ms per frame, preserving the 1.8 s breathing cycle. Insert premultiplied-alpha midpoints between four original poses. No source art or walk cadence changes; portable package now contains 90 frames. Temporal interpolation, not newly drawn anatomical poses.
- Extend timing and pixel tests; physical visual acceptance pending. All platforms retain the common six-job CI gate.

## 0.5.0-alpha.2

- macOS: persistent validated preferences, session-local display selection and edge/center positioning, smoothstep pose transitions, version in menu. Add self-tests for preferences and blend endpoints. Physical GUI acceptance unavailable.
- GNOME/X11: show common version in control menu; GNOME suspends with no monitor. Windows native rebuilt at the common version; no behavior changes.
- Alpha.1 first synchronized PR CI 6/6 PASS. Signing/notarization and Linux refinement physical acceptance remain open.

## 0.5.0-alpha.1

- Start synchronized Windows, Linux and macOS preview versions at owner direction. Every required platform CI job must pass before creating the common immutable tag.
- Add separate native AppKit Boncuk app with all eight portable animation states, shared gait/timing/activity policy, menu bar controls and click-through overlay. Build arm64 and x86_64 universal app, ad-hoc sign, validate assets and execute native runner self-test. Physical Mac testing unavailable, not claimed; no notarization.
- Rebuild Windows and Linux at the common version. Existing Windows and Linux runtime behavior unchanged from prior candidate; GNOME alpha.3/4 physical refinements still pending.

## 0.4.0-alpha.4

- Add 180/300 ms smoothstep alpha-correct pose transitions with bounded reusable upload buffers, freezing behavior and stride during transitions.
- Persist validated size, activity, pause and hide settings locally; reset from the panel. Display indices remain session-local. Suspend animation on lock/greeter and resume without elapsed-time catch-up.
- Keep overlay click-through; defer direct drag rather than intercept desktop input. No Windows or X11 runtime changes. Pure blend/preferences tests do not prove live Shell behavior; physical acceptance pending.

## 0.4.0-alpha.3

- Record OP-009 5/5 physical acceptance of alpha.2 on Zorin GNOME Shell 46.0 Wayland.
- Add Activity, Display and Position menu controls and deadline-based scheduling for rest poses; walking timing and artwork unchanged. Display selection uses current monitor indices, not stable persistent identifiers.
- Generate an offline self-contained `.run` installer with embedded ZIP integrity check, GNOME version check, explicit user invocation and no automatic session restart. GNOME caches extension code, so a logout/login is still required to load updates. New features not physically tested; direct drag and pose transition blending remain backlog.

## 0.4.0-alpha.2

- Owner's Zorin session is Wayland. Add a GNOME Shell 46 extension preview, using shared corrected sprite frames and metadata with a small JavaScript behavior adapter. No session switch or Python/Qt runtime required for this extension.
- Add primary-monitor overlay and paw menu (Auto, Demo, eight poses, size, pause, hide), explicit cleanup and package/timing CI. Actual compositor execution and physical acceptance are pending. Direct transitions, no drag/click, no rest mirroring or secondary monitor selection in this initial preview.

## 0.4.0-alpha.1

- Close the Windows 0.2.x development milestone at owner direction with residual minor seam artifacts explicitly deferred, not marked visual PASS. Preserve the accepted performance improvements and the v0.2.0-alpha.13 reference tag; no stable signed release claimed.
- Reuse shared Qt host for Linux X11, with visible control-window fallback if no system tray is available. Explicitly reject native Wayland rather than promise unsupported global overlay placement.
- Add real XCB backend smoke via Xvfb, source preview artifact and isolated launcher. Physical Zorin acceptance pending. Windows runtime code unchanged; v0.3.x distribution/signing remains open in parallel.

## 0.2.0-alpha.13

- Owner reports residual light-background seam artifacts in alpha.12; OP-008 visual acceptance FAIL. Extend the existing fixed contour mask with 163 additional pixels identified by radius-five disk opening of the alpha silhouette, restricted to lower-body seam regions and dark or partially transparent pixels. Total 707 cleared pixels across the original 24 frames. No change to paw/ground rows, source PNGs, cadence or performance code. Physical acceptance pending.

- Additional inspection of the alpha.13 core atlas confirmed zero partially transparent pixels. Retint 1,559 opaque dark boundary pixels using the closest fully opaque interior color (two-thirds donor blend). This second pass preserves alpha and the already-corrected silhouette exactly. Native and portable loaders share the deterministic rule; source PNGs remain untouched.

## 0.2.0-alpha.12

- Materialize compact frozen premultiplied WPF sprites once at load, reuse decode buffers and avoid redundant conversions in transitions and derived poses. Retain the alpha.11 contour mask and original asset hashes. Test exact premultiplied conversion and scratch-buffer independence.
- Batch overdue walk position updates while preserving each logical stride and edge turn. No change to the accepted gait cadence or source artwork.
- Extend live diagnostics with first/last/mean resident and private memory, managed heap observations, GC counts and sprite update rate. No forced garbage collection or working-set trimming. Physical performance and visual regression remain pending.

## 0.2.0-alpha.11

- Correct the owner-reported protruding dark pixels around the walk leg/body seams. Review all 24 original walking frames on white, remove 544 selected contour pixels in limited regions, and retain the original PNGs and asset hashes.
- Apply the same mask in the standalone WPF loader and shared runtime exporter; both directions preserve 30 ms cadence, two-DIP stride and foot/ground rows. Test exact corrected atlas pixels, mirrored frames and source integrity. Physical visual acceptance remains pending.
- Include the previously merged Windows performance batch; real CPU/RAM improvements remain to be measured.

## 0.2.0-alpha.10

- Improve the accepted standalone Windows WPF runtime: schedule ticks at frame or state deadlines, stop animation timers while paused, hidden, dragging or in settings, and independently check visible work-area geometry once per second.
- Keep the accepted 24-frame 30 ms gait and two-DIP stride; preserve original artwork. Avoid redundant position and facing updates. Actual dispatcher jitter and resource savings need physical validation.
- Build derived stretch/belly clips on demand, retain one cached motion clip, reuse Gaussian fields and scratch buffer. Preserve a disconnected monitor preference across unrelated settings saves.
- Add animation tick and sprite-update counts to opt-in 60-second diagnostics. Experimental Qt host remains separate; no extra dependencies in WPF.

## 0.2.0-alpha.9

- Record the successful alpha.8 frozen smoke and actual dependency audit gaps. Add a binary inventory with file hashes and preliminary component families; it never grants redistribution clearance.
- Add an isolated local Windows build script using a fresh output directory and Python 3.12 virtual environment, and exercise that same entrypoint in CI. No startup registration or security-policy changes.
- Keep frozen binary publication blocked pending exact corresponding source, notices, replacement/relink verification and dependency rights/security review. Accepted WPF code and artwork unchanged.

## 0.2.0-alpha.8

- Add a pinned PyInstaller one-directory build candidate for the experimental Qt Windows host; discover its runtime relative to the executable rather than the working directory.
- Exercise frozen startup offscreen from a different working directory and rejection of a missing runtime. Collect dependency notice inventory, SHA-256 file checksums and Authenticode status.
- Publish build audit only, not the frozen binaries, until third-party redistribution and source-provision review is complete. The existing source-run host and accepted WPF EXE remain separate.
- Interactive Windows acceptance, resource measurements and trusted signing remain pending.

## 0.2.0-alpha.7

- Connect the portable session to an experimental Qt Windows host: translucent overlay, tray, logical display work areas, pointer input, modes, size and activity.
- Add isolated pinned dependencies and Windows-runner offscreen smoke tests of the source package. No new dependency in the accepted standalone WPF EXE.
- Native interactive Windows acceptance, persistence, single instance, fullscreen, startup and live performance reporting remain pending for this host. No system changes or auto-installation.

## 0.2.0-alpha.6

- Add a platform-neutral host protocol and desktop session with monotonic tick handling, pause/resume, independent manual/fullscreen hide and explicit close.
- Coordinate display fallback/reconnection, pointer drag and click reaction, size/activity and always-on-top settings. Fullscreen hiding remains opt-in. Native hosts own fullscreen detection, clocks, capture, persistence and OS windows.
- Verify session lifecycle using an in-memory fake host, including no catch-up after suspension, no redundant presentation of unchanged frames, monitor fallback and idempotent close. No operating system configuration is changed.
- Native adapters, packaging and physical platform tests remain pending. Accepted Windows runtime and artwork unchanged.

## 0.2.0-alpha.5

- Add platform-neutral logical work-area geometry, monitor selection fallback, local physical/logical coordinate conversion, centered resizing and horizontal drag clamping.
- Coordinate reference engine walk events with discrete edge turns and renderer direction. Preserve 2 logical pixels per stride at 100% size, and bottom-of-canvas grounding. A too-narrow work area anchors at its left edge without repeated turns.
- Test negative origins, monitor-local DPI transforms, resize, edge reversal, invalid inputs and controller integration. Native monitor discovery and actual mixed-DPI validation remain pending; Windows code and art unchanged.

## 0.2.0-alpha.4

- Add portable RGBA reference renderer with lazy, hash-checked atlas loading and bounded frame/atlas LRU caches.
- Resolve both walk directions without double mirroring and mirror rest poses to match facing. Use smoothstep premultiplied blends sampled at 30 ms; preserve the visible raster on interruption and exact endpoints.
- Test original pixels, facing during transitions, transparent edges, cache limits, interruption and altered atlas rejection. Pillow integer rounding is not byte-identical to WPF.
- Native desktop adapters and physical performance remain pending. Windows runtime and original art unchanged.

## 0.2.0-alpha.3

- Implement a renderer-neutral Python reference engine reading the validated portable v1 package. Support automatic, demo and manual playback, activity preferences, click reaction, direction and suspension.
- Preserve 30 ms walk frame timing and exact cycle-boundary exits; expose individual stride counts and transition progress for platform adapters. Cap dispatcher ticks at 100 ms as in the Windows reference.
- Test deterministic seeded behavior, all eight states, interruption and transition timing, manual holds and invalid inputs. Python RNG sequences are not identical to .NET. Raster blending, screen geometry, native loaders and physical acceptance remain pending.
- Existing Windows runtime and original artwork are unchanged.

## 0.2.0-alpha.2

- Add opt-in Boncuk portable v1 extension with eight behavior states and nine clips (both walk directions plus seven rest states). Retain the upstream three-clip runtime unchanged.
- Export 12-frame stretch and belly motion using the Windows coordinate-deformation formulas on straight RGBA pixels; WPF premultiplication parity is not asserted.
- Record state durations, transition weights, activity multipliers, click reaction and cycle exit policy as portable data. Native scheduler implementations remain pending.
- Validate source pixels, motion ground rows, exact frame boundaries, paths, hashes and behavior metadata. Publish separate core and extended CI artifacts. Windows runtime and accepted assets unchanged.

## 0.2.0-alpha.1

- Record owner-reported OP-006 Windows functional acceptance and physical performance baseline for v0.1.0-alpha.10.
- Export accepted Boncuk core sprites into the existing DeskLoaf runtime contract, with hash and pixel verification, both walking directions and exact clip timing.
- Add independent Linux-hosted package validation CI. Windows runtime code and embedded sprites remain unchanged; native portable loaders, extended clips and Linux/macOS apps remain pending.

## 0.1.0-alpha.10

- Add opt-in 60-second live process resource sampling, cancel control and in-memory report accessible from the tray. CPU usage is normalized by logical processor count; working set and private memory ranges are sampled once per second. Sampled state changes are recorded, not inferred between samples.
- No automatic monitoring, uploads, files or clipboard writes. The measurement includes its own overhead and does not isolate GPU usage.
- Preserve all 40 original PNGs and the accepted walking cadence. Physical desktop acceptance and trusted signing remain pending.

## 0.1.0-alpha.9

- Generate transition raster frames lazily; reuse a scratch buffer and the last displayed frame. Avoid redundant sprite source assignments. Preserve transition timing and the accepted walk.
- Add off-by-default fullscreen auto-hide preference, scoped to the selected display. Suspend animation while automatically hidden, with independent manual hide and 500 ms detection polling.
- Add bounded local asset/transition benchmark and publish CI measurements in benchmark.txt. These are diagnostic workload measurements, not desktop idle or rendering performance.
- Prepare consolidated Windows physical acceptance checklist. SmartScreen, mixed DPI and visual/performance acceptance remain pending.

## 0.1.0-alpha.8

- Replace stacked sprite opacity fades with single premultiplied raster transitions; opaque overlap stays opaque, and interrupted transitions start from the visible raster.
- Walk/seated blends use 300 ms, other pose blends 180 ms. Explicit manual selection while paused or hidden snaps to the selected pose.
- Split walking elapsed time at frame boundaries and stop precisely at the completed gait cycle, preventing extra steps after state selection even during delayed ticks.
- Test exact endpoints, opaque midpoint, interruption continuity and delayed-tick cycle exit. Preserve all 40 original PNGs and accepted gait timing. Anatomical transition artwork, physical visual quality and performance acceptance remain pending.

## 0.1.0-alpha.7

- Add four original grooming frames (lift paw, lick, cheek rub, lower) and two cardboard-box resting/blink frames, aligned on the existing canvas.
- Add two states to autonomous behavior, demo and manual selection. Grooming loop 2.2 seconds; box blink every 5 seconds.
- Embed and verify 40 source PNGs; 22 additional stretch/belly frames generated at load. Preserve all prior PNGs and accepted gait.
- Full box entry/exit and anatomically interpolated grooming transitions remain pending. Physical visual acceptance and signing pending.

## 0.1.0-alpha.6

- Replace static stretch and belly-up playback with two 12-frame procedurally derived motion clips. Stretch plays once then holds its original pose; belly-up repeats gentle alternating paw movement.
- Generate and freeze frames once at load; preserve the original 34 embedded PNGs, walking cadence and ground contact rows.
- Test clip timing, bounds, visible motion on real art, immutable ground rows and manual playback. Full roll, grooming, cardboard box and anatomical pose transitions remain pending.
- Physical visual quality and CPU/RAM acceptance not yet tested. Unsigned alpha.

## 0.1.0-alpha.5

- Add explicit current-user Windows startup registration, with confirmation, path update and removal controls. No startup changes on ordinary launch or settings save.
- Add About dialog with version and credits.
- Test registry operations using an isolated temporary key, never the real Run key. Bound Windows CI job duration.
- No new sprite changes. Physical sign-in, Windows startup policy, mixed-DPI and signing acceptance remain pending.

## 0.1.0-alpha.4

- Experimental persisted display selection with primary fallback, cached work-area geometry, and signed-coordinate/DPI conversion tests. Mixed-DPI physical acceptance pending.
- CI records actual Authenticode status, executable SHA-256 and source commit; sets Boncuk product metadata. Preview remains unsigned.
- Added signing policy and free OSS signing eligibility research. No security bypass or external enrollment.

## 0.1.0-alpha.3

- Embed all 34 verified Boncuk sprites, asset manifest and code license into one portable executable. No runtime asset directories required.
- Add per-user/session single-instance protection and mutex lifecycle tests.
- Reduce paused/settings polling to 4 Hz and avoid redundant positioning updates; hidden timer remains stopped. Actual CPU/RAM gains not yet measured.
- Preserve accepted walking timing and original sprite bytes. No new artwork, automatic startup or multi-monitor changes in this increment.

## 0.1.0-alpha.2

- Added Settings with persistent size (75–150%), activity, appearance, always-on-top and click reaction preferences.
- Scale walking distance with displayed size while preserving the accepted animation frames and cadence. Activity affects future state durations, not gait cadence.
- Embed the original paw icon in the Windows executable. Add preference parsing and storage regression tests.
- System appearance is sampled when the settings dialog opens; native controls retain system chrome. Physical acceptance remains pending.

## 0.1.0-alpha.1

- Canonical SemVer source; CI generates Windows version metadata and versioned artifacts.
- Replaced upstream-facing README with Boncuk documentation, badges, original character previews and owner-authorized desktop screenshot; preserved upstream attribution and license.
- Added a short anchored 180 ms pose blend, preserving accepted 24-frame walking cadence and stride. Full anatomical transitions still pending.
- Physical alpha acceptance and performance measurements remain pending.

## 0.0.9

- Published 34 original character frames and asset manifest.
- Added click reaction, horizontal drag and hide/show; CI packaged real assets.

## 0.0.8

- Added autonomous behavior, rest poses and demo/manual modes.

## 0.0.6

- Owner accepted 24-frame fluid walking; paw tray icon retained.

