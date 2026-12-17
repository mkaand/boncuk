import AppKit
import Foundation
import ImageIO

final class SpriteView: NSView {
    var image: CGImage? { didSet { needsDisplay = true } }
    override func draw(_ dirtyRect: NSRect) {
        guard let context = NSGraphicsContext.current?.cgContext else { return }
        context.clear(dirtyRect)
        context.interpolationQuality = .none
        if let image = image { context.draw(image, in: bounds) }
    }
}

func loadImages(_ data: Manifest, root: URL) throws -> [String:CGImage] {
    var images: [String:CGImage] = [:]
    for clip in data.animations.values {
        for frame in clip.frames {
            guard let source = CGImageSourceCreateWithURL(root.appendingPathComponent(frame.file) as CFURL,nil),
                  let image = CGImageSourceCreateImageAtIndex(source,0,nil),
                  image.width == 240, image.height == 176 else { throw CocoaError(.fileReadCorruptFile) }
            images[frame.file] = image
        }
    }
    return images
}

final class Host: NSObject, NSApplicationDelegate {
    let engine: Engine
    let images: [String:CGImage]
    let view = SpriteView()
    var panel: NSPanel?
    var status: NSStatusItem?
    var timer: Timer?
    var observers: [NSObjectProtocol] = []
    var x: CGFloat?
    var size: CGFloat = 100
    var hidden = false
    var paused = false
    var sleeping = false
    var last = 0.0
    var lastFrame: String?
    var actions: [() -> Void] = []
    init(_ engine: Engine, images: [String:CGImage]) { self.engine = engine; self.images = images }
    func applicationDidFinishLaunching(_ notification: Notification) {
        let p = NSPanel(contentRect:.zero,styleMask:[.borderless,.nonactivatingPanel],backing:.buffered,defer:true)
        p.backgroundColor = .clear; p.isOpaque = false; p.hasShadow = false
        p.ignoresMouseEvents = true; p.hidesOnDeactivate = false; p.level = .floating
        p.collectionBehavior = [.canJoinAllSpaces,.ignoresCycle]
        p.contentView = view; panel = p
        let item = NSStatusBar.system.statusItem(withLength:NSStatusItem.variableLength)
        item.button?.title = "🐾"
        let menu = NSMenu()
        add("Autonomous", to:menu) { [weak self] in self?.engine.setMode("Auto") }
        add("Demo", to:menu) { [weak self] in self?.engine.setMode("Demo") }
        let animation = submenu("Animation",menu)
        for state in engine.data.behavior.demo_order { add(state,to:animation) { [weak self] in self?.engine.select(state) } }
        let sizes = submenu("Size",menu)
        for n in [75,100,125,150] { add("\(n)%",to:sizes) { [weak self] in self?.size = CGFloat(n) } }
        let levels = submenu("Activity",menu)
        for level in ["Calm","Normal","Active"] { add(level,to:levels) { [weak self] in self?.engine.activity = level } }
        add("Pause / Resume",to:menu) { [weak self] in self?.paused.toggle() }
        add("Hide / Show",to:menu) { [weak self] in self?.hidden.toggle() }
        menu.addItem(.separator())
        add("Quit Boncuk",to:menu) { NSApp.terminate(nil) }
        item.menu = menu; status = item
        let center = NSWorkspace.shared.notificationCenter
        observers = [
            center.addObserver(forName:NSWorkspace.willSleepNotification,object:nil,queue:.main) { [weak self] _ in self?.sleeping = true; self?.refresh() },
            center.addObserver(forName:NSWorkspace.didWakeNotification,object:nil,queue:.main) { [weak self] _ in self?.sleeping = false; self?.refresh() }
        ]
        refresh()
    }
    func add(_ title: String,to menu: NSMenu,action: @escaping () -> Void) {
        let item = NSMenuItem(title:title,action:#selector(invoke(_:)),keyEquivalent:"")
        item.target = self; item.tag = actions.count; actions.append(action); menu.addItem(item)
    }
    func submenu(_ title: String,_ menu: NSMenu) -> NSMenu {
        let item = NSMenuItem(title:title,action:nil,keyEquivalent:"")
        let sub = NSMenu(); item.submenu = sub; menu.addItem(item); return sub
    }
    @objc func invoke(_ sender: NSMenuItem) { actions[sender.tag](); refresh() }
    func applicationDidChangeScreenParameters(_ notification: Notification) { refresh() }
    func area() -> CGRect? { NSScreen.screens.first?.visibleFrame }
    var width: CGFloat { 180*size/100 }
    var height: CGFloat { 132*size/100 }
    func place() {
        guard let a = area(), let panel = panel else { return }
        let right = max(a.minX,a.maxX-width)
        x = max(a.minX,min(right,x ?? a.minX))
        let frame = CGRect(x:(x ?? a.minX).rounded(),y:a.minY,width:width,height:height)
        if panel.frame != frame { panel.setFrame(frame,display:false) }
        if lastFrame != engine.frame.file {
            lastFrame = engine.frame.file; view.image = images[engine.frame.file]
        }
    }
    func step() {
        guard let a = area() else { return }
        let right = max(a.minX,a.maxX-width)
        var next = (x ?? a.minX) + CGFloat(engine.data.behavior.walk_stride_source_px)*0.75*size/100*CGFloat(engine.direction)
        if next >= right { next = right; engine.direction = -1 }
        else if next <= a.minX { next = a.minX; engine.direction = 1 }
        x = next
    }
    func refresh() {
        timer?.invalidate(); timer = nil
        guard !hidden, !sleeping, area() != nil else { panel?.orderOut(nil); return }
        place(); if panel?.isVisible == false { panel?.orderFrontRegardless() }
        if paused { return }
        last = ProcessInfo.processInfo.systemUptime
        schedule()
    }
    func schedule() {
        let delay = engine.nextDelay/1000
        let t = Timer(timeInterval:delay,repeats:false) { [weak self] _ in
            guard let self = self else { return }
            let now = ProcessInfo.processInfo.systemUptime
            let elapsed = now-self.last
            self.last = now
            if elapsed <= delay+0.5 { self.engine.advance(elapsed*1000) { self.step() } }
            self.place(); self.schedule()
        }
        t.tolerance = min(0.002,delay*0.05)
        timer = t; RunLoop.main.add(t,forMode:.common)
    }
    func applicationWillTerminate(_ notification: Notification) {
        timer?.invalidate()
        observers.forEach { NSWorkspace.shared.notificationCenter.removeObserver($0) }
        panel?.orderOut(nil)
    }
}

func verify(_ condition: @autoclosure () -> Bool) throws {
    if !condition() { throw CocoaError(.fileReadCorruptFile) }
}
do {
    guard let root = Bundle.main.resourceURL?.appendingPathComponent("runtime") else { throw CocoaError(.fileReadNoSuchFile) }
    let manifest = try Manifest.load(root)
    let images = try loadImages(manifest,root:root)
    if CommandLine.arguments.contains("--self-test") {
        try verify(images.count == 86)
        let e = Engine(manifest,rng:{0.5})
        e.select("Walk"); var steps = 0
        for _ in 0..<24 { e.advance(30) { steps += 1 } }
        try verify(steps == 24 && e.index == 0)
        e.direction = -1; try verify(e.frame.file.hasPrefix("frames/walk-left-"))
        e.select("Sleep"); e.advance(450) {}
        try verify(e.frame.file == "frames/sleeping-idle-01.png" || e.frame.file.hasSuffix("-01.png"))
        e.setMode("Demo"); var seen = Set<String>()
        for _ in 0..<3000 { seen.insert(e.state); e.advance(30) {} }
        try verify(seen.count == 8)
        print("PASS: native macOS image decode, frame timing, walk stride and eight-state demo; no interactive desktop")
    } else {
        let app = NSApplication.shared
        app.setActivationPolicy(.accessory)
        let host = Host(Engine(manifest),images:images)
        app.delegate = host
        app.run()
    }
} catch {
    fputs("Boncuk failed: \(error)\n",stderr)
    exit(1)
}
