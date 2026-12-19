# Boncuk macOS native preview

The owner has no macOS device; do not request physical acceptance from the owner. The automated macOS runner compiles a native AppKit accessory application for arm64 and x86_64, combines both architectures, checks its ad-hoc signature and executes the bundled frame/engine self-test on the runner's native architecture. This is not an interactive WindowServer acceptance test, nor execution on both CPU architectures.

The app is separate from the original DeskLoaf/Yoko app. It reuses the verified Boncuk portable manifest and extracted 110 frames only, with eight states, 30 ms walking phase, cycle-boundary exits, activity policy, menu bar controls, transparent nonactivating click-through panel, primary work area placement, sleep/wake suspension and deadline scheduling. No Python/Qt dependency at runtime. Alpha.2 adds local UserDefaults preferences, session-local display selection, positioning, smoothstep pose transitions and version label. Direct drag and click reaction remain absent. Alpha.1 native runner self-test passed in PR #38; alpha.2 self-test includes preference roundtrip and blend endpoints/dimensions. Midpoint visual quality and physical GUI remain unverified. Native macOS graphical behavior, CPU/RAM, Retina rendering, Spaces and physical stability are NOT TESTED. macOS 13+ is the deployment target, not a tested minimum. The app is ad-hoc signed only, not Developer ID signed or notarized; do not disable Gatekeeper or bypass macOS security. Public stable distribution remains gated.

## Synchronized development

Windows WPF, Linux X11, GNOME Wayland and macOS build from the same commit and canonical VERSION. The immutable alpha tag is created only after every required CI job passes. An unchanged platform is rebuilt/versioned, not falsely described as receiving feature parity. No automatic update installation on user devices is implied. Platform-specific limitations and physical acceptance remain separate.

