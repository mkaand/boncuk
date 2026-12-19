import AppKit
import CoreGraphics
import IOKit.pwr_mgt

// Decorative ambient mode. No screen capture, no input hooks, no password
// storage. The OS remains responsible for secure locking and authentication.
final class AmbientPanel: NSPanel {
    override var canBecomeKey: Bool { true }
}
final class AmbientView: NSVisualEffectView {
    var dismiss: (() -> Void)?
    override var acceptsFirstResponder: Bool { true }
    override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
    override func mouseDown(with event: NSEvent) { dismiss?() }
    override func rightMouseDown(with event: NSEvent) { dismiss?() }
    override func scrollWheel(with event: NSEvent) { dismiss?() }
    override func keyDown(with event: NSEvent) { dismiss?() }
}
final class AmbientSaver {
    private weak var pet: NSPanel?
    private let allowed: () -> Bool
    private let settings: () -> (enabled:Bool,minutes:Int,awake:Bool)
    private let restoreLevel: () -> NSWindow.Level
    private var timer: Timer?
    private var backgrounds: [NSPanel] = []
    private var activeAreas: [CGRect] = []
    private var assertion: IOPMAssertionID = 0
    private var previousIdle: Double?
    private var blocked = false
    var active: Bool { !backgrounds.isEmpty }
    static let delays = [1,3,5,10,15,30]
    static func validatedDelay(_ n:Int?) -> Int { n.flatMap { delays.contains($0) ? $0:nil } ?? 5 }
    static func workArea(_ frame:CGRect,_ visible:CGRect) -> CGRect? {
        let area=frame.intersection(visible)
        return area.isNull || area.isEmpty || area.isInfinite ? nil : area
    }
    private func currentAreas() -> [CGRect]? {
        let screens=NSScreen.screens
        let areas=screens.compactMap { Self.workArea($0.frame,$0.visibleFrame) }
        return !areas.isEmpty && areas.count==screens.count ? areas:nil
    }
    init(pet:NSPanel, allowed:@escaping ()->Bool,
         settings:@escaping ()->(enabled:Bool,minutes:Int,awake:Bool),
         restoreLevel:@escaping ()->NSWindow.Level) {
        self.pet=pet;self.allowed=allowed;self.settings=settings;self.restoreLevel=restoreLevel
    }
    func configure() {
        guard settings().enabled else { timer?.invalidate();timer=nil;stop();return }
        if !allowed(){stop()}
        if timer == nil {
            let t=Timer(timeInterval:0.25,repeats:true){[weak self] _ in self?.poll()}
            timer=t;RunLoop.main.add(t,forMode:.common)
        }
    }
    private func idleSeconds() -> Double {
        let types:[CGEventType] = [.keyDown,.keyUp,.mouseMoved,.leftMouseDown,.leftMouseUp,.rightMouseDown,.rightMouseUp,.otherMouseDown,.otherMouseUp,.leftMouseDragged,.rightMouseDragged,.otherMouseDragged,.scrollWheel,.flagsChanged]
        return types.map { CGEventSource.secondsSinceLastEventType(.combinedSessionState,eventType:$0) }.min() ?? 0
    }
    private func poll() {
        let pref=settings(), idle=idleSeconds()
        guard idle.isFinite && idle>=0 else { stop();return }
        let activity=previousIdle.map { idle+0.02 < $0 } ?? false
        previousIdle=idle
        if activity { blocked=false }
        if active {
            if !pref.enabled || !allowed() || activity || idle<Double(pref.minutes*60) || currentAreas() != activeAreas {stop()}
            return
        }
        if !blocked && allowed() && idle>=Double(pref.minutes*60) {
            blocked=true;start(awake:pref.awake)
        }
    }
    private func start(awake:Bool) {
        guard let pet=pet,let areas=currentAreas() else{return}
        activeAreas=areas
        for area in areas {
            let p=AmbientPanel(contentRect:area,styleMask:[.borderless,.nonactivatingPanel],backing:.buffered,defer:false)
            p.isReleasedWhenClosed=false;p.hasShadow=false;p.isOpaque=false;p.backgroundColor = .clear
            p.hidesOnDeactivate=false;p.level = .floating
            // Standard user-space windows only; never use a screen-saver or
            // shielding window level which could overlap security UI.
            p.collectionBehavior=[.canJoinAllSpaces,.ignoresCycle]
            let view=AmbientView(frame:CGRect(origin:.zero,size:area.size))
            view.blendingMode = .behindWindow;view.material = .hudWindow;view.state = .active
            view.dismiss={[weak self] in self?.stop()}
            p.contentView=view;p.setFrame(area,display:true)
            backgrounds.append(p);p.orderFrontRegardless()
        }
        if let first=backgrounds.first {
            first.makeKeyAndOrderFront(nil);first.makeFirstResponder(first.contentView)
        }
        pet.level=NSWindow.Level(rawValue:NSWindow.Level.floating.rawValue+1)
        pet.orderFrontRegardless()
        if awake {
            let result=IOPMAssertionCreateWithName(kIOPMAssertionTypePreventUserIdleDisplaySleep as CFString,
                IOPMAssertionLevel(kIOPMAssertionLevelOn),"Boncuk Screen Saver Mode" as CFString,&assertion)
            if result != kIOReturnSuccess { assertion=0;NSLog("Boncuk: display assertion unavailable; system timeout preserved") }
        }
    }
    func stop() {
        if assertion != 0 { IOPMAssertionRelease(assertion);assertion=0 }
        if !active{return}
        let closing=backgrounds;backgrounds=[];activeAreas=[]
        for p in closing {p.orderOut(nil);p.contentView=nil;p.close()}
        pet?.level=restoreLevel()
    }
    func reset(){stop();blocked=true}
    func close(){timer?.invalidate();timer=nil;stop()}
}
