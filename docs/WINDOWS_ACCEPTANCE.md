# Windows acceptance record

## OP-001: v0.0.2 (2026-12-14)

Owner-reported acceptance: PASS (6/6). EXE startup, walking above taskbar, transparent background, edge turn, tray pause/resume, tray quit all passed. Owner reported unnatural paw motion and requested a paw-shaped tray icon. Performance, multi-monitor, DPI and other platforms remain NOT TESTED.

## v0.0.3 candidate

Paw icon generated locally using GDI+, amber fill with dark outline; no external image dependencies. Walking cadence changed from 160 ms per frame at 65 DIP/s to frame-specific timings (100, 260, 175, 260, 80, 80 ms) at 60 DIP/s. The existing six-frame private walking artwork is retained for comparison. Approximate contact overlap on that artwork informed the calibration; this is not proof of natural gait. Revised anatomy/footfall artwork and seated idle remain pending. Native desktop acceptance is required.

## OP-002: v0.0.3

Owner accepted paw icon; natural gait remains FAIL. Private video was not published. v0.0.4 candidate uses twelve new private frames with fixed scale and ground registration, 80 ms cadence, 50 DIP/s displacement and 20 ms movement updates. These are experimental settings, not a verified biomechanical gait. Desktop acceptance pending. Original artwork and prior package remain available for A/B comparison.

## OP-003: v0.0.4

Owner reports gait still unnatural. Private video reviewed; no footage committed. The twelve independently generated poses do not provide continuous footfall trajectories. v0.0.5 candidate instead reuses a single character texture and deterministic four-limb trajectories, 24 frames at 40 ms. The desktop translation advances 2 DIP with each pose, 50 DIP/s at nominal cadence. Local isolated paw raster check: worst adjacent stance residual 0.667 source pixels (0.5 DIP at 0.75 scale); does not measure composited, occluded paws or real display motion. Limb articulation is an experimental texture warp, not a biomechanical model. Edge reversal and physical visual acceptance remain pending. Paw icon retained; no private assets published.

## OP-004: v0.0.5

Owner reports improved gait, but slower and robotic. Private video reviewed; motion and silhouette suggest stiff torso and limb movement. v0.0.6 candidate retains 2 DIP displacement per pose, reduces dwell to 30 ms (66.67 DIP/s nominal, 720 ms cycle), and uses a refined private texture-warp sequence with continuous swing endpoint velocities, eased foot lift, subtle torso bob and tail sway. Isolated raster stance residual remains at most 0.667 source px. This is not a full skeletal model; visual acceptance and actual timing remain pending. Private video and artwork not committed.

## OP-005: v0.0.6

Owner explicitly accepted the improved walk. Preserve its 24 private frames, 30 ms cadence and 2 DIP stride. Batch future visual acceptance at larger milestones rather than requiring individual approval for every movement. Paw tray icon previously accepted.

## v0.0.8 candidate (combined Sprint 2/3 increment)

Adds independent rest assets (seated and loaf blinks, four-frame subtle sleep breathing, static stretch and belly-up poses), autonomous state selection, demo and manual pose selection. Direct pose changes are intentional preview limitations; smooth transitions, full stretch/roll animation and real-screen regression remain pending. Automated behavior tests are seeded; synthetic image fixtures are not distributed. Actual private assets are packaged separately, preserving v0.0.6 walk bytes. Owner desktop acceptance NOT TESTED.

## v0.0.9 candidate

Owner authorized original pixel animation publication. Imported 34 exact v0.0.8 PNGs, including all 24 unchanged accepted v0.0.6 walking frames; Git blob identities verified. No real photos, videos, prompts or Yoko assets imported. Adds seated blink reaction on click in auto mode, taskbar-constrained drag and tray hide/show. Behavioral interaction self-test and real asset loader validation added; desktop input and visual acceptance pending. Smooth transition art and full stretch/roll remain pending.

## 0.1.0-alpha.1 candidate

Adds an anchored 180 ms opacity blend between states. The blend is not a physical pose interpolation; transition time does not consume stride or state duration. Pause and hidden states suspend transition progression. Accepted 24 walking frames and 30 ms / 2 DIP cadence unchanged. Physical interaction, appearance and transition tests remain NOT TESTED.

## 0.1.0-alpha.2 candidate

Adds local preference parsing, atomic replacement, size-scaled stride, activity-dependent future state durations, settings appearance and opt-in click/topmost controls; embeds the accepted tray paw icon in the executable. No sprite changes. Physical settings interaction, DPI, performance and new alpha visual behavior remain NOT TESTED. No auto-start or system policy changes.

## 0.1.0-alpha.3 candidate

Single executable embeds all 34 original sprites plus manifest and MIT code license. Tests compare embedded resource bytes against the published files, exercise standalone loader and named mutex lifecycle, and retain negative fixture tests on the non-distributed bootstrap. Normal app is single instance per user/session; paused/settings polling reduced to 4 Hz. Physical launch, duplicate-launch UX and CPU/RAM measurements remain NOT TESTED. No autostart, multi-monitor or new animation changes in this increment.

## 0.1.0-alpha.4 candidate

Persisted display selection with cached system-DPI work area and primary fallback. Geometry self-test covers negative display coordinates at 125% scale. Mixed-DPI, hotplug, and physical monitor selection NOT TESTED. CI reports NotSigned and executable SHA-256; trusted signing remains BLOCKED on provider approval/identity and rights review. No autostart changes or new artwork.

## 0.1.0-alpha.5 candidate

Explicit opt-in per-user startup and About dialog. Isolated registry tests verify quoted paths, rejection of relative/invalid paths and preservation of unrelated values. Real sign-in and startup management behavior NOT TESTED; no actual Run key is changed by CI. All prior animation and physical acceptance limitations remain.

## 0.1.0-alpha.6 candidate

Two generated 12-frame clips: stretch (150 ms per frame, one cycle then original pose) and belly-up paw motion (125 ms per frame, loop). 34 original embedded PNGs unchanged, 22 additional derived frames generated and frozen at load. CI tests clip indexing, real-art pixel changes, exact ground-row preservation, and prior runtime invariants. These are local deformations rather than full anatomical stretch entry/exit or rolling. Physical visual acceptance, performance and SmartScreen remain NOT TESTED/PENDING.

## 0.1.0-alpha.7 candidate

Adds four generated grooming pose PNGs and two cardboard box composites (240×176, ground-aligned), preserving all prior PNGs. CI checks 40 embedded source sprites, both new state loops, deterministic eight-state simulation and prior regressions. Box entry/exit and physical visual acceptance remain pending; unsigned.

## 0.1.0-alpha.8 candidate

Single-raster premultiplied blending replaces stacked translucent sprites; tests cover exact endpoints, opaque overlap midpoint and interruption source continuity. Walk/seated 300 ms; other states 180 ms. Walk clock slices elapsed time at each frame boundary and discards surplus time on state exit; test verifies exactly 120 steps over five demo gait cycles despite delayed tick. 40 original embedded PNGs unchanged. No new anatomical transition artwork. Physical visual quality, settings, startup, mixed DPI, performance and SmartScreen remain pending.

## 0.1.0-alpha.9 candidate

Lazy raster transitions retain only the current generated frame, endpoint references and three pixel buffers, avoiding precomputation of skipped frames. Tests verify repeated-frame identity and prior-frame immutability. Fullscreen hide is an explicit persisted opt-in; geometry tests cover negative coordinates and ordinary work-area windows. CI runs a bounded asset/transition diagnostic benchmark. Real foreground detection, desktop performance, mixed DPI and other physical acceptance remain NOT TESTED. See WINDOWS_BATCH_ACCEPTANCE.md.

## 0.1.0-alpha.10 candidate

Explicit 60-second process resource sampling with cancel and in-memory read-only report. CPU normalization arithmetic tested; actual desktop resource measurement, GUI and state isolation are NOT TESTED. No automatic reporting or network. Prior CI benchmark is a diagnostic workload only. All physical acceptance and signing blockers remain.

## OP-006 final owner acceptance — 2026-12-16

v0.1.0-alpha.10: 12/12 functional groups PASS by owner report, including subsequent startup confirmation and four 60-second diagnostic samples. SmartScreen warning persists. See [OP-006 baseline](WINDOWS_OP006_BASELINE.md). Performance improvement and trusted signing remain open; new versions require regression acceptance.

## OP-007 owner acceptance

v0.2.0-alpha.11: all seven owner checklist items PASS, including contour fix, walk/edge turning, eight-state demo and four resource measurements. CPU improved in all four sampled states; private memory maxima decreased, while Walk/Sleep working-set maxima increased. Functional PASS, performance PARTIAL. See [OP-007 results](WINDOWS_OP007_RESULTS.md).

## OP-008 final optimization candidate

v0.2.0-alpha.12: six of seven checklist items evidenced (walk smoothness, eight-state demo, four resource reports). Light-background graphics check unconfirmed. Resource measurement PASS, optimization PARTIAL against aspirational targets, overall functional acceptance pending. See [OP-008 results](WINDOWS_OP008_RESULTS.md).

### OP-008 visual follow-up

Owner reports residual contour artifacts remain on white. Visual integrity FAIL; all other six OP-008 items remain PASS. Alpha.13 expands the reviewed contour mask to 707 pixels. Physical visual acceptance pending; no new performance claims.

### Windows 0.2.x milestone closure

Owner reported alpha.13 still not exactly as desired, but explicitly requested no further time on minor graphics refinements and continuation. Record residual seam quality PARTIAL / DEFERRED, not PASS. Windows optimization development closed; alpha.13 is the reference preview, main CI 49900429017 success and tag verified. No stable release or signing approval implied. Linux development proceeds; revisit the minor issue in advanced animation work.
