import AppKit
import Foundation
import ImageIO
import ServiceManagement

final class SpriteView: NSView {
    var image: CGImage? { didSet { needsDisplay = true } }
    var pressed: ((CGFloat)->Void)?
    var dragged: ((CGFloat)->Void)?
    var released: ((CGFloat)->Void)?
    override func acceptsFirstMouse(for event:NSEvent?)->Bool { true }
    override func mouseDown(with event:NSEvent){pressed?(NSEvent.mouseLocation.x)}
    override func mouseDragged(with event:NSEvent){dragged?(NSEvent.mouseLocation.x)}
    override func mouseUp(with event:NSEvent){released?(NSEvent.mouseLocation.x)}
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

struct Preferences: Codable {
    var size = 100
    var activity = "Normal"
    var paused = false
    var hidden = false
    var topmost: Bool? = nil
    var hideFullscreen: Bool? = nil
    var saverEnabled: Bool? = nil
    var saverDelayMinutes: Int? = nil
    var saverKeepAwake: Bool? = nil
    func validated() -> Self {
        var p = self
        if ![75,100,125,150].contains(p.size) { p.size = 100 }
        if !["Calm","Normal","Active"].contains(p.activity) { p.activity = "Normal" }
        p.saverDelayMinutes = AmbientSaver.validatedDelay(p.saverDelayMinutes)
        return p
    }
}
func blend(_ a: CGImage, _ b: CGImage, _ t: Double) -> CGImage {
    if t <= 0 { return a }; if t >= 1 { return b }
    guard a.width == b.width, a.height == b.height,
          let ctx = CGContext(data:nil,width:a.width,height:a.height,bitsPerComponent:8,
                              bytesPerRow:a.width*4,space:CGColorSpaceCreateDeviceRGB(),
                              bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue) else { return b }
    let rect = CGRect(x:0,y:0,width:CGFloat(a.width),height:CGFloat(a.height))
    let k = CGFloat(t*t*(3-2*t))
    ctx.clear(rect)
    ctx.interpolationQuality = .none
    ctx.setBlendMode(.copy); ctx.setAlpha(1-k); ctx.draw(a,in:rect)
    ctx.setBlendMode(.plusLighter); ctx.setAlpha(k); ctx.draw(b,in:rect)
    return ctx.makeImage() ?? b
}
struct Transition {
    let source: CGImage
    let target: CGImage
    let duration: Double
    var elapsed = 0.0
}
let aboutURL="https://github.com/mkaand/boncuk"
let aboutStory="I created this application inspired by my British Shorthair boy, Boncuk, who was born on January 3, 2024.\n\n" +
    "Boncuk is a very special part of my family, bringing love and joy into my life. Every day I spend with him means so much to me.\n\n" +
    "With this little application, I wanted to bring Boncuk onto my screen and share some of the happiness he brings me. I hope he brings a smile to your face, too.\n\n" +
    "I’m so glad you’re in my life, Boncuk. ❤️"
func makeAboutText()->NSMutableAttributedString {
    let credits="Developed with ChatGPT, directed by mkaand.\nFork of DeskLoaf by freakme83.\nMIT source code."
    let content=NSMutableAttributedString(string:aboutStory+"\n\n"+credits+"\n\n")
    let start=content.length
    content.append(NSAttributedString(string:aboutURL))
    content.addAttribute(.link,value:URL(string:aboutURL)!,range:NSRange(location:start,length:(aboutURL as NSString).length))
    return content
}
final class Host: NSObject, NSApplicationDelegate {
    let engine: Engine
    let images: [String:CGImage]
    let view = SpriteView()
    var panel: NSPanel?
    var status: NSStatusItem?
    var timer: Timer?
    var fullscreenTimer: Timer?
    var ambient: AmbientSaver?
    var saverEnabled=false
    var saverDelayMinutes=5
    var saverKeepAwake=false
    var screensSleeping=false
    var sessionInactive=false
    var fullscreenActive=false
    var hideFullscreen=false
    var topmost=true
    var diagnosticTicks=0
    var diagnosticStart: (time:Double,cpu:Double,ticks:Int)?
    var observers: [NSObjectProtocol] = []
    var x: CGFloat?
    var size: CGFloat = 100
    var hidden = false
    var paused = false
    var sleeping = false
    var interactive = false
    var pointer: (origin:CGFloat,start:CGFloat,dragged:Bool)?
    var last = 0.0
    var lastFrame: String?
    var actions: [() -> Void] = []
    var displayMenu: NSMenu?
    var displayID: UInt32?
    var lastState: String?
    var transition: Transition?
    init(_ engine: Engine, images: [String:CGImage]) {
        self.engine = engine; self.images = images
        if let data = UserDefaults.standard.data(forKey:"BoncukPreferences"), data.count <= 4096,
           let saved = try? JSONDecoder().decode(Preferences.self,from:data) {
            let p = saved.validated()
            size = CGFloat(p.size); engine.activity = p.activity; paused = p.paused; hidden = p.hidden
            topmost=p.topmost ?? true;hideFullscreen=p.hideFullscreen ?? false
            saverEnabled=p.saverEnabled ?? false;saverDelayMinutes=p.saverDelayMinutes ?? 5;saverKeepAwake=p.saverKeepAwake ?? false
            engine.setMode("Auto")
        }
    }
    func save() {
        let p = Preferences(size:Int(size),activity:engine.activity,paused:paused,hidden:hidden,topmost:topmost,hideFullscreen:hideFullscreen,saverEnabled:saverEnabled,saverDelayMinutes:saverDelayMinutes,saverKeepAwake:saverKeepAwake).validated()
        if let data = try? JSONEncoder().encode(p) { UserDefaults.standard.set(data,forKey:"BoncukPreferences") }
    }
    func applicationDidFinishLaunching(_ notification: Notification) {
        let p = NSPanel(contentRect:.zero,styleMask:[.borderless,.nonactivatingPanel],backing:.buffered,defer:true)
        p.backgroundColor = .clear; p.isOpaque = false; p.hasShadow = false
        p.ignoresMouseEvents = true; p.hidesOnDeactivate = false; p.level = topmost ? .floating : .normal
        p.collectionBehavior = [.canJoinAllSpaces,.ignoresCycle]
        p.contentView = view; panel = p
        ambient=AmbientSaver(pet:p,allowed:{[weak self] in
            guard let self=self else{return false}
            return !self.hidden && !self.paused && !self.sleeping && !self.screensSleeping && !self.sessionInactive && !(self.hideFullscreen && self.fullscreenActive) && self.pointer == nil
        },settings:{[weak self] in (self?.saverEnabled ?? false,self?.saverDelayMinutes ?? 5,self?.saverKeepAwake ?? false)},
        restoreLevel:{[weak self] in self?.topmost == false ? .normal:.floating})
        view.pressed={[weak self] x in self?.pointerDown(x)}
        view.dragged={[weak self] x in self?.pointerMove(x)}
        view.released={[weak self] x in self?.pointerUp(x)}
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
        displayMenu = submenu("Display",menu)
        rebuildDisplays()
        let positions = submenu("Position",menu)
        for (label,fraction) in [("Left",0.0),("Center",0.5),("Right",1.0)] {
            add(label,to:positions) { [weak self] in
                guard let self = self, let a = self.area() else { return }
                self.x = a.minX+max(0,a.width-self.width)*CGFloat(fraction)
            }
        }
        let top=NSMenuItem(title:"Always on top",action:#selector(toggleTop(_:)),keyEquivalent:"")
        top.target=self;top.state=topmost ? .on:.off;menu.addItem(top)
        let full=NSMenuItem(title:"Hide during fullscreen (experimental)",action:#selector(toggleFullscreen(_:)),keyEquivalent:"")
        full.target=self;full.state=hideFullscreen ? .on:.off;menu.addItem(full)
        let ambientMenu=submenu("Screen Saver Mode (experimental)",menu)
        let saverSwitch=NSMenuItem(title:"Enabled",action:#selector(toggleSaver(_:)),keyEquivalent:"")
        saverSwitch.target=self;saverSwitch.state=saverEnabled ? .on:.off;ambientMenu.addItem(saverSwitch)
        let delayMenu=submenu("Start after inactivity",ambientMenu)
        for delay in AmbientSaver.delays {
            let item=NSMenuItem(title:"\(delay) min",action:#selector(selectSaverDelay(_:)),keyEquivalent:"")
            item.target=self;item.tag=delay;item.state=delay==saverDelayMinutes ? .on:.off;delayMenu.addItem(item)
        }
        let awakeItem=NSMenuItem(title:"Keep display awake",action:#selector(toggleSaverAwake(_:)),keyEquivalent:"")
        awakeItem.target=self;awakeItem.state=saverKeepAwake ? .on:.off;ambientMenu.addItem(awakeItem)
        let lockItem=NSMenuItem(title:"Lock on exit (use macOS lock screen)",action:nil,keyEquivalent:"")
        lockItem.isEnabled=false;ambientMenu.addItem(lockItem)
        add("Reset preferences",to:menu) { [weak self] in
            guard let self = self else { return }
            self.size = 100; self.engine.activity = "Normal"; self.hidden = false; self.paused = false
            self.topmost=true;self.panel?.level = .floating;top.state = .on
            self.hideFullscreen=false;full.state = .off;self.configureFullscreen()
            self.saverEnabled=false;self.saverDelayMinutes=5;self.saverKeepAwake=false
            saverSwitch.state = .off;awakeItem.state = .off
            for item in delayMenu.items {item.state=item.tag==5 ? .on:.off}
            self.ambient?.configure()
        }
        add("Toggle interaction (session only)",to:menu){[weak self] in
            guard let self=self else{return};self.interactive.toggle();self.pointer=nil
            self.panel?.ignoresMouseEvents = !self.interactive
        }
        add("Pause / Resume",to:menu) { [weak self] in self?.paused.toggle() }
        add("Hide / Show",to:menu) { [weak self] in self?.hidden.toggle() }
        menu.addItem(.separator())
        let version = Bundle.main.object(forInfoDictionaryKey:"BoncukVersion") as? String ?? "Preview"
        let versionItem = NSMenuItem(title:"Boncuk "+version,action:nil,keyEquivalent:"")
        versionItem.isEnabled = false; menu.addItem(versionItem)
        add("About Boncuk",to:menu) { [weak self] in self?.showAbout() }
        let startup=NSMenuItem(title:"Start at login",action:#selector(toggleLogin(_:)),keyEquivalent:"")
        startup.target=self;startup.state=SMAppService.mainApp.status == .enabled ? .on:.off;menu.addItem(startup)
        let diagnostic=NSMenuItem(title:"Start diagnostics",action:#selector(measure(_:)),keyEquivalent:"")
        diagnostic.target=self;menu.addItem(diagnostic)
        add("Quit Boncuk",to:menu) { NSApp.terminate(nil) }
        item.menu = menu; status = item
        let center = NSWorkspace.shared.notificationCenter
        observers = [
            center.addObserver(forName:NSWorkspace.willSleepNotification,object:nil,queue:.main) { [weak self] _ in self?.sleeping = true; self?.refresh() },
            center.addObserver(forName:NSWorkspace.didWakeNotification,object:nil,queue:.main) { [weak self] _ in self?.sleeping = false; self?.refresh() },
            center.addObserver(forName:NSWorkspace.screensDidSleepNotification,object:nil,queue:.main) { [weak self] _ in self?.screensSleeping=true;self?.ambient?.reset() },
            center.addObserver(forName:NSWorkspace.screensDidWakeNotification,object:nil,queue:.main) { [weak self] _ in self?.screensSleeping=false;self?.refresh() },
            center.addObserver(forName:NSWorkspace.sessionDidResignActiveNotification,object:nil,queue:.main) { [weak self] _ in self?.sessionInactive=true;self?.ambient?.reset() },
            center.addObserver(forName:NSWorkspace.sessionDidBecomeActiveNotification,object:nil,queue:.main) { [weak self] _ in self?.sessionInactive=false;self?.refresh() }
        ]
        configureFullscreen()
        refresh()
    }
    @objc func toggleSaver(_ sender:NSMenuItem){
        saverEnabled.toggle();sender.state=saverEnabled ? .on:.off;save();ambient?.configure()
    }
    @objc func selectSaverDelay(_ sender:NSMenuItem){
        saverDelayMinutes=AmbientSaver.validatedDelay(sender.tag)
        for item in sender.menu?.items ?? [] {item.state=item.tag==saverDelayMinutes ? .on:.off}
        save();ambient?.configure()
    }
    @objc func toggleSaverAwake(_ sender:NSMenuItem){
        saverKeepAwake.toggle();sender.state=saverKeepAwake ? .on:.off;save();ambient?.configure()
    }
    @objc func toggleTop(_ sender:NSMenuItem){
        topmost.toggle();panel?.level = topmost ? .floating:.normal
        sender.state=topmost ? .on:.off;save();refresh()
    }
    @objc func toggleFullscreen(_ sender:NSMenuItem){
        hideFullscreen.toggle();sender.state=hideFullscreen ? .on:.off
        save();configureFullscreen();refresh()
    }
    func configureFullscreen(){
        fullscreenTimer?.invalidate();fullscreenTimer=nil;fullscreenActive=false
        guard hideFullscreen else{return}
        updateFullscreen()
        let t=Timer(timeInterval:1,repeats:true){[weak self] _ in self?.updateFullscreen()}
        t.tolerance=0.1;fullscreenTimer=t;RunLoop.main.add(t,forMode:.common)
    }
    static func covers(_ window:CGRect,_ screen:CGRect)->Bool{
        !window.isEmpty && !screen.isEmpty && window.minX<=screen.minX+2 && window.minY<=screen.minY+2 &&
        window.maxX>=screen.maxX-2 && window.maxY>=screen.maxY-2
    }
    func updateFullscreen(){
        if ambient?.active == true {return}
        var active=false
        if hideFullscreen && !sleeping,
           let screen=(NSScreen.screens.first(where:{screenID($0)==displayID}) ?? NSScreen.screens.first),
           let id=screenID(screen),
           let pid=NSWorkspace.shared.frontmostApplication?.processIdentifier,
           pid != ProcessInfo.processInfo.processIdentifier,
           let windows=CGWindowListCopyWindowInfo([.optionOnScreenOnly,.excludeDesktopElements],kCGNullWindowID) as? [[String:Any]]{
            let bounds=CGDisplayBounds(id)
            for window in windows{
                guard (window[kCGWindowOwnerPID as String] as? NSNumber)?.int32Value==pid,
                      (window[kCGWindowLayer as String] as? NSNumber)?.intValue==0,
                      let raw=window[kCGWindowBounds as String] as? [String:Any],
                      let rect=CGRect(dictionaryRepresentation:raw as CFDictionary) else{continue}
                if Self.covers(rect,bounds){active=true;break}
            }
        }
        if active != fullscreenActive{fullscreenActive=active;refresh()}
    }
    @objc func toggleLogin(_ sender:NSMenuItem){
        let service=SMAppService.mainApp
        do{
            switch service.status{
            case .enabled,.requiresApproval: try service.unregister()
            case .notRegistered: try service.register()
            default: catMessage("Install Boncuk.app in Applications before enabling Login Items.")
            }
            if service.status == .requiresApproval{catMessage("Approve Boncuk in System Settings > General > Login Items.")}
        }catch{catMessage("Login Items: "+error.localizedDescription)}
        sender.state=service.status == .enabled ? .on:.off
    }
    @objc func measure(_ sender:NSMenuItem){
        let now=ProcessInfo.processInfo.systemUptime,cpu=boncuk_cpu_seconds()
        guard cpu>=0 else{catMessage("Process metrics unavailable");return}
        if let start=diagnosticStart{
            diagnosticStart=nil;sender.title="Start diagnostics"
            let elapsed=now-start.time
            guard elapsed>0,cpu>=start.cpu else{return}
            let normalized=100*(cpu-start.cpu)/elapsed/Double(max(1,ProcessInfo.processInfo.activeProcessorCount))
            let peak=Double(boncuk_peak_rss())/1048576
            let rate=Double(diagnosticTicks-start.ticks)/elapsed
            catMessage(String(format:"Elapsed: %.1f s\nProcess CPU (normalized): %.2f%%\nPeak process RSS: %.1f MiB\nAnimation callbacks/s: %.1f",elapsed,normalized,peak,rate))
        }else{
            diagnosticStart=(now,cpu,diagnosticTicks);sender.title="Finish diagnostics"
        }
    }
    func catMessage(_ text:String){
        let alert=NSAlert();alert.messageText="Boncuk";alert.informativeText=text;alert.runModal()
    }
    func showAbout(){
        let alert=NSAlert()
        let version=Bundle.main.object(forInfoDictionaryKey:"BoncukVersion") as? String ?? "Preview"
        alert.messageText="Boncuk v"+version
        alert.informativeText="A little purr in every pixel."
        let stack=NSStackView();stack.orientation = .vertical;stack.alignment = .centerX;stack.spacing=12
        if let url=Bundle.main.url(forResource:"boncuk-photo",withExtension:"jpg"),let image=NSImage(contentsOf:url){
            let view=NSImageView(frame:NSRect(x:0,y:0,width:180,height:190))
            view.image=image;view.imageScaling = .scaleProportionallyUpOrDown
            view.widthAnchor.constraint(equalToConstant:180).isActive=true
            view.heightAnchor.constraint(equalToConstant:190).isActive=true
            stack.addArrangedSubview(view)
        }
        let scroll=NSScrollView(frame:NSRect(x:0,y:0,width:410,height:250));scroll.hasVerticalScroller=true;scroll.drawsBackground=false
        let text=NSTextView(frame:NSRect(x:0,y:0,width:390,height:250));text.isEditable=false;text.isSelectable=true;text.drawsBackground=false
        text.isVerticallyResizable=true;text.textContainer?.widthTracksTextView=true
        text.textContainer?.containerSize=NSSize(width:390,height:CGFloat.greatestFiniteMagnitude)
        let content=makeAboutText(), style=NSMutableParagraphStyle();style.alignment = .center
        content.addAttributes([.font:NSFont.systemFont(ofSize:13),.foregroundColor:NSColor.labelColor,.paragraphStyle:style],range:NSRange(location:0,length:content.length))
        text.textStorage?.setAttributedString(content);text.sizeToFit();scroll.documentView=text
        scroll.widthAnchor.constraint(equalToConstant:410).isActive=true
        scroll.heightAnchor.constraint(equalToConstant:250).isActive=true
        stack.addArrangedSubview(scroll);alert.accessoryView=stack
        alert.runModal()
    }
    func add(_ title: String,to menu: NSMenu,action: @escaping () -> Void) {
        let item = NSMenuItem(title:title,action:#selector(invoke(_:)),keyEquivalent:"")
        item.target = self; item.tag = actions.count; actions.append(action); menu.addItem(item)
    }
    func submenu(_ title: String,_ menu: NSMenu) -> NSMenu {
        let item = NSMenuItem(title:title,action:nil,keyEquivalent:"")
        let sub = NSMenu(); item.submenu = sub; menu.addItem(item); return sub
    }
    @objc func invoke(_ sender: NSMenuItem) { actions[sender.tag](); save(); refresh() }
    func screenID(_ screen: NSScreen) -> UInt32? {
        (screen.deviceDescription[NSDeviceDescriptionKey("NSScreenNumber")] as? NSNumber)?.uint32Value
    }
    func rebuildDisplays() {
        guard let menu = displayMenu else { return }
        menu.removeAllItems()
        let primary = NSMenuItem(title:"Primary",action:#selector(selectDisplay(_:)),keyEquivalent:"")
        primary.target = self; menu.addItem(primary)
        for (i,screen) in NSScreen.screens.enumerated() {
            guard let id = screenID(screen) else { continue }
            let item = NSMenuItem(title:"Display \(i+1) (\(screen.localizedName))",action:#selector(selectDisplay(_:)),keyEquivalent:"")
            item.representedObject = NSNumber(value:id); item.target = self; menu.addItem(item)
        }
    }
    @objc func selectDisplay(_ sender: NSMenuItem) {
        displayID = (sender.representedObject as? NSNumber)?.uint32Value
        x = nil; refresh()
    }
    func applicationDidChangeScreenParameters(_ notification: Notification) { ambient?.reset(); rebuildDisplays(); refresh() }
    func area() -> CGRect? {
        if let id = displayID, let screen = NSScreen.screens.first(where:{screenID($0)==id}) { return screen.visibleFrame }
        return NSScreen.screens.first?.visibleFrame
    }
    var width: CGFloat { 180*size/100 }
    var height: CGFloat { 132*size/100 }
    func place() {
        guard let a = area(), let panel = panel else { return }
        let right = max(a.minX,a.maxX-width)
        x = max(a.minX,min(right,x ?? a.minX))
        let frame = CGRect(x:(x ?? a.minX).rounded(),y:a.minY,width:width,height:height)
        if panel.frame != frame { panel.setFrame(frame,display:false) }
        guard let target = images[engine.frame.file] else { return }
        if lastState != engine.state {
            if let previous = lastState, let source = view.image, !paused {
                let duration = Set([previous,engine.state]) == Set(["Walk","Seated"]) ? 300.0 : 180.0
                transition = Transition(source:source,target:target,duration:duration)
            }
            lastState = engine.state
        }
        if let t = transition {
            if paused || t.elapsed >= t.duration { transition = nil }
            else {
                view.image = blend(t.source,t.target,t.elapsed/t.duration)
                lastFrame = nil; return
            }
        }
        if lastFrame != engine.frame.file {
            lastFrame = engine.frame.file; view.image = target
        }
    }
    func pointerDown(_ location:CGFloat){
        guard interactive,!hidden,!sleeping else{return}
        pointer=(location,x ?? area()?.minX ?? 0,false)
        timer?.invalidate();timer=nil
    }
    func pointerMove(_ location:CGFloat){
        guard var p=pointer else{return}
        let delta=location-p.origin
        if p.dragged || abs(delta)>=4{p.dragged=true;pointer=p;x=p.start+delta;place()}
    }
    func pointerUp(_ location:CGFloat){
        guard pointer != nil else{return};pointerMove(location)
        let react=pointer?.dragged==false && !paused
        pointer=nil
        if react && engine.react(){transition=nil}
        refresh()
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
        ambient?.configure()
        timer?.invalidate(); timer = nil
        guard !hidden, !sleeping, !(hideFullscreen && fullscreenActive), area() != nil else { pointer=nil;panel?.orderOut(nil); transition = nil; lastState = nil; lastFrame = nil; return }
        place(); if panel?.isVisible == false { panel?.orderFrontRegardless() }
        if paused || pointer != nil { return }
        last = ProcessInfo.processInfo.systemUptime
        schedule()
    }
    func schedule() {
        let delay = (transition.map { max(1,min(30,$0.duration-$0.elapsed)) } ?? engine.nextDelay)/1000
        let t = Timer(timeInterval:delay,repeats:false) { [weak self] _ in
            guard let self = self else { return }
            self.diagnosticTicks += 1
            let now = ProcessInfo.processInfo.systemUptime
            let elapsed = now-self.last
            self.last = now
            if elapsed <= delay+0.5 {
                if self.transition != nil { self.transition?.elapsed += min(elapsed*1000,100) }
                else { self.engine.advance(elapsed*1000) { self.step() } }
            }
            self.place(); self.schedule()
        }
        t.tolerance = min(0.002,delay*0.05)
        timer = t; RunLoop.main.add(t,forMode:.common)
    }
    func applicationWillTerminate(_ notification: Notification) {
        ambient?.close();ambient=nil;timer?.invalidate();fullscreenTimer?.invalidate()
        observers.forEach { NSWorkspace.shared.notificationCenter.removeObserver($0) }
        panel?.orderOut(nil)
    }
}

func removeLegacyCats(_ overrideParent:URL? = nil) throws {
    let fm=FileManager.default
    let parent=overrideParent ?? fm.urls(for:.applicationSupportDirectory,in:.userDomainMask)[0].appendingPathComponent("Boncuk")
    let root=parent.appendingPathComponent("characters")
    if !fm.fileExists(atPath:root.path){return}
    for folder in [parent,root] {
        let v=try folder.resourceValues(forKeys:[.isDirectoryKey,.isSymbolicLinkKey])
        guard v.isDirectory==true && v.isSymbolicLink != true else {throw CocoaError(.fileReadInvalidFileName)}
    }
    for file in try fm.contentsOfDirectory(at:root,includingPropertiesForKeys:[.isRegularFileKey,.isSymbolicLinkKey]) {
        let name=file.lastPathComponent
        let id=String(name.prefix(64))
        let validZip=name.count==68 && name.hasSuffix(".zip") && id.utf8.allSatisfy{(48...57).contains($0)||(97...102).contains($0)}
        let v=try file.resourceValues(forKeys:[.isRegularFileKey,.isSymbolicLinkKey])
        if (validZip || name=="selected.txt") && v.isRegularFile==true && v.isSymbolicLink != true {try fm.removeItem(at:file)}
    }
    if try fm.contentsOfDirectory(atPath:root.path).isEmpty {try fm.removeItem(at:root)}
}

func testLegacyCleanup() throws {
    let fm=FileManager.default
    let parent=fm.temporaryDirectory.appendingPathComponent("Boncuk-cleanup-test-"+UUID().uuidString)
    let root=parent.appendingPathComponent("characters")
    defer{try? fm.removeItem(at:parent)}
    try fm.createDirectory(at:root,withIntermediateDirectories:true)
    let zip=root.appendingPathComponent(String(repeating:"a",count:64)+".zip")
    let selection=root.appendingPathComponent("selected.txt"), keep=root.appendingPathComponent("keep.txt")
    try Data("fixture".utf8).write(to:zip);try Data("fixture".utf8).write(to:selection);try Data("keep".utf8).write(to:keep)
    try removeLegacyCats(parent);try removeLegacyCats(parent)
    let contents=try Data(contentsOf:keep)
    try verify(!fm.fileExists(atPath:zip.path) && !fm.fileExists(atPath:selection.path) && contents==Data("keep".utf8))
}

func verify(_ condition: @autoclosure () -> Bool) throws {
    if !condition() { throw CocoaError(.fileReadCorruptFile) }
}
do {
    guard let root = Bundle.main.resourceURL?.appendingPathComponent("runtime") else { throw CocoaError(.fileReadNoSuchFile) }
    let manifest = try Manifest.load(root)
    let images = try loadImages(manifest,root:root)
    if CommandLine.arguments.contains("--self-test") {
        let about=makeAboutText(),linkRange=(about.string as NSString).range(of:aboutURL)
        try verify(about.string.contains(aboutStory) && linkRange.location != NSNotFound && (about.attribute(.link,at:linkRange.location,effectiveRange:nil) as? URL)?.absoluteString == aboutURL)
        try testLegacyCleanup()
        try verify(images.count == 110)
        try verify(Engine.autonomousSelfTest(manifest))
        let e = Engine(manifest,rng:{0.5})
        e.select("Walk"); var steps = 0
        for _ in 0..<24 { e.advance(30) { steps += 1 } }
        try verify(steps == 24 && e.index == 0)
        e.direction = -1; try verify(e.frame.file.hasPrefix("frames/walk-left-"))
        e.select("Sleep"); e.advance(450) {}
        try verify(e.frame.file == "frames/sleeping-idle-02.png")
        e.select("Stretch")
        try verify(e.nextDelay == 90)
        for _ in 0..<10 { e.advance(90) {} }
        try verify(e.frame.file == "frames/stretch-10.png")
        for _ in 0..<10 { e.advance(90) {} }
        try verify(e.frame.file == "frames/stretch-00.png")
        e.select("Belly")
        try verify(e.nextDelay == 75)
        for _ in 0..<20 { e.advance(75) {} }
        try verify(e.frame.file == "frames/belly-00.png")
        e.select("Groom")
        for (i, ms) in [400.0,100,550,100,500,100,350,100].enumerated() {
            try verify(e.frame.file == String(format:"frames/groom-%02d.png",i))
            try verify(e.nextDelay == ms)
            e.advance(ms-1) {}
            try verify(e.frame.file == String(format:"frames/groom-%02d.png",i))
            e.advance(1) {}
            try verify(e.frame.file == String(format:"frames/groom-%02d.png",(i+1)%8))
        }
        e.setMode("Demo"); var seen = Set<String>()
        for _ in 0..<3000 { seen.insert(e.state); e.advance(30) {} }
        try verify(seen.count == 8)
        let reaction=Engine(manifest,rng:{0.5})
        try verify(reaction.react() && reaction.state=="Seated")
        for f in manifest.behavior.click_reaction.frames{
            try verify(reaction.frame.file==String(format:"frames/seated-idle-%02d.png",f.index))
            try verify(reaction.nextDelay==f.duration_ms)
            reaction.advance(f.duration_ms){}
        }
        try verify(!reaction.interaction)
        reaction.setMode("Demo");try verify(!reaction.react())
        reaction.select("Walk");try verify(!reaction.react())
        try verify(boncuk_cpu_seconds()>=0 && boncuk_peak_rss()>0)
        try verify(Host.covers(CGRect(x:-1920,y:0,width:1920,height:1080),CGRect(x:-1920,y:0,width:1920,height:1080)))
        try verify(!Host.covers(CGRect(x:0,y:0,width:1920,height:1040),CGRect(x:0,y:0,width:1920,height:1080)))
        try verify(AmbientSaver.validatedDelay(0)==5 && AmbientSaver.validatedDelay(10)==10)
        let frame=CGRect(x: -1920,y:0,width:1920,height:1080)
        let visible=CGRect(x: -1920,y:48,width:1920,height:1008)
        try verify(AmbientSaver.workArea(frame,visible)==visible)
        try verify(AmbientSaver.workArea(frame,CGRect(x:1,y:0,width:100,height:100))==nil)
        let oldPrefs=try JSONDecoder().decode(Preferences.self,from:Data("{\"size\":125,\"activity\":\"Calm\",\"paused\":false,\"hidden\":false}".utf8))
        try verify(oldPrefs.size==125 && oldPrefs.topmost==nil && oldPrefs.hideFullscreen==nil)
        let prefs = Preferences(size:999,activity:"invalid",paused:true,hidden:false).validated()
        try verify(prefs.size == 100 && prefs.activity == "Normal" && prefs.paused)
        let decoded = try JSONDecoder().decode(Preferences.self,from:JSONEncoder().encode(prefs))
        try verify(decoded.size == prefs.size && decoded.paused)
        let a = images[manifest.animations["walk-right"]!.frames[0].file]!
        let b = images[manifest.animations["walk-left"]!.frames[0].file]!
        try verify(blend(a,b,0) === a && blend(a,b,1) === b)
        let mid = blend(a,b,0.5)
        try verify(mid.width == 240 && mid.height == 176)
        print("PASS: native macOS image decode, frame timing, walk stride, eight-state demo, preferences and transition endpoints; no interactive desktop")
    } else {
        do {try removeLegacyCats()} catch {fputs("Old custom cat cleanup failed: \(error)\n",stderr)}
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

