import Foundation

struct Frame: Decodable {
    let file: String
    let duration_ms: Double
}
struct Clip: Decodable {
    let frames: [Frame]
    let playback: String
}
struct ReactionFrame: Decodable {
    let index: Int
    let duration_ms: Double
}
struct ReactionPolicy: Decodable {
    let mode: String
    let state: String
    let duration_ms: Double
    let frames: [ReactionFrame]
}
struct Policy: Decodable {
    let click_reaction: ReactionPolicy
    let demo_order: [String]
    let demo_duration_ms: [String: Double]
    let auto_duration_seconds: [String: [Int]]
    let auto_next_weights: [String: [String: Int]]
    let activity_multipliers: [String: [String: Double]]
    let walk_stride_source_px: Double
    let auto_cycle_align_ms: [String: Double]
    let avoid_repeat_after_seated: Bool
}
struct Manifest: Decodable {
    let schema: String
    let canvas_size: [Int]
    let anchor: [Int]
    let states: [String: [String]]
    let animations: [String: Clip]
    let behavior: Policy

    static func load(_ root: URL) throws -> Manifest {
        let data = try JSONDecoder().decode(Self.self, from: Data(contentsOf: root.appendingPathComponent("frames.json")))
        let states = Set(["Walk","Seated","Loaf","Sleep","Stretch","Belly","Groom","Box"])
        func check(_ valid: Bool) throws {
            if !valid { throw CocoaError(.fileReadCorruptFile) }
        }
        try check(data.schema == "boncuk.portable.v1" && data.canvas_size == [240,176] && data.anchor == [120,176])
        try check(Set(data.states.keys) == states && data.animations.count == 9)
        try check(data.behavior.demo_order.count == 8 && Set(data.behavior.demo_order) == states)
        try check(data.behavior.walk_stride_source_px.isFinite && data.behavior.walk_stride_source_px > 0)
        for (state,names) in data.states {
            try check(names.count == (state == "Walk" ? 2 : 1) && names.allSatisfy { data.animations[$0] != nil })
            guard let range = data.behavior.auto_duration_seconds[state],
                  let weights = data.behavior.auto_next_weights[state],
                  let levels = data.behavior.activity_multipliers[state],
                  let demo = data.behavior.demo_duration_ms[state] else { throw CocoaError(.fileReadCorruptFile) }
            try check(range.count == 2 && range[0] > 0 && range[1] >= range[0] && range[1] <= 300)
            try check(demo.isFinite && demo > 0 && demo <= 60000)
            try check(!weights.isEmpty && weights.keys.allSatisfy { states.contains($0) } && weights.values.allSatisfy { $0 > 0 && $0 <= 1000 })
            try check(["Calm","Normal","Active"].allSatisfy { key in
                guard let v = levels[key] else { return false }
                return v.isFinite && v > 0 && v <= 10
            })
        }
        try check(data.behavior.auto_cycle_align_ms == ["Sleep":1800,"Belly":1500,"Groom":2200] && data.behavior.avoid_repeat_after_seated)
        let reaction=data.behavior.click_reaction
        try check(reaction.mode=="Auto" && reaction.state=="Seated" && reaction.duration_ms==2400 &&
                  reaction.frames.map{$0.index} == [1,0,1,0] &&
                  reaction.frames.map{$0.duration_ms} == [350,850,200,1000])
        var count = 0
        for (name,clip) in data.animations {
            try check(!clip.frames.isEmpty && ["loop","once-hold-first"].contains(clip.playback))
            for (index,frame) in clip.frames.enumerated() {
                let expected = String(format:"frames/%@-%02d.png",name,index)
                try check(frame.file == expected && frame.duration_ms.isFinite && frame.duration_ms > 0 && frame.duration_ms <= 10000)
                try check(FileManager.default.fileExists(atPath:root.appendingPathComponent(frame.file).path))
                count += 1
            }
        }
        try check(count == 110 && data.states["Walk"] == ["walk-right","walk-left"])
        return data
    }
}

final class Engine {
    let data: Manifest
    private let rng: () -> Double
    private(set) var mode = "Auto"
    private(set) var state = "Walk"
    private(set) var elapsed = 0.0
    private(set) var index = 0
    private(set) var carry = 0.0
    private(set) var duration = 0.0
    private(set) var interaction = false
    var direction = 1
    var activity = "Normal"
    private(set) var lastNonseated: String?
    init(_ data: Manifest, rng: @escaping () -> Double = { Double.random(in: 0..<1) }) {
        self.data = data; self.rng = rng; enter("Walk")
    }
    private func enter(_ state: String) {
        self.state = state; elapsed = 0; index = 0; carry = 0; interaction = false
        let p = data.behavior
        if mode == "Auto" && state != "Seated" { lastNonseated = state }
        if mode == "Manual" { duration = .infinity }
        else if mode == "Demo" { duration = p.demo_duration_ms[state]! }
        else {
            let r = p.auto_duration_seconds[state]!
            duration = Double(r[0] + Int(rng() * Double(r[1]-r[0]+1))) * 1000 * p.activity_multipliers[state]![activity]!
            if let cycle = p.auto_cycle_align_ms[state] { duration = ceil(duration/cycle)*cycle }
        }
    }
    func select(_ state: String) { guard data.states[state] != nil else { return }; mode = "Manual"; enter(state) }
    func setMode(_ mode: String) { guard ["Auto","Demo"].contains(mode) else { return }; self.mode = mode; lastNonseated = nil; enter("Walk") }
    @discardableResult func react() -> Bool {
        let p=data.behavior.click_reaction
        guard mode==p.mode else{return false}
        enter(p.state);interaction=true;duration=p.duration_ms;return true
    }
    private var reactionFrame: (index:Int, wait:Double) {
        var phase=elapsed
        for f in data.behavior.click_reaction.frames{
            if phase<f.duration_ms{return (f.index,f.duration_ms-phase)}
            phase-=f.duration_ms
        }
        return (0,1)
    }
    private func next() -> String {
        let p = data.behavior
        if mode == "Demo" { return p.demo_order[(p.demo_order.firstIndex(of:state)!+1)%p.demo_order.count] }
        let weights = p.auto_next_weights[state]!.filter { !(state == "Seated" && p.avoid_repeat_after_seated && $0.key == lastNonseated) }.sorted { $0.key < $1.key }
        var choice = rng() * Double(weights.reduce(0) { $0 + $1.value })
        for (name,weight) in weights { if choice < Double(weight) { return name }; choice -= Double(weight) }
        return weights.last!.key
    }
    static func autonomousSelfTest(_ data: Manifest) -> Bool {
        let e = Engine(data,rng:{0.5})
        for activity in ["Calm","Normal","Active"] {
            e.activity = activity
            for (state,cycle) in data.behavior.auto_cycle_align_ms {
                e.enter(state)
                guard e.duration.truncatingRemainder(dividingBy:cycle) == 0 else { return false }
                var remaining = e.duration-1
                while remaining > 0 {
                    let dt = min(1000,remaining)
                    e.advance(dt) {}; remaining -= dt
                }
                guard e.state == state else { return false }
                e.advance(1) {}
                guard e.state != state else { return false }
            }
        }
        for state in data.behavior.auto_next_weights["Seated"]!.keys {
            e.enter(state); e.enter("Seated")
            guard e.next() != state else { return false }
        }
        return true
    }
    var clip: Clip {
        let names = data.states[state]!
        let name = names[names.count == 2 && direction == -1 ? 1 : 0]
        return data.animations[name]!
    }
    var frame: Frame {
        let frames = clip.frames
        if state == "Walk" { return frames[index] }
        if interaction { return frames[reactionFrame.index] }
        let total = frames.reduce(0) { $0 + $1.duration_ms }
        if clip.playback == "once-hold-first" && elapsed >= total { return frames[0] }
        var phase = elapsed.truncatingRemainder(dividingBy:total)
        for f in frames { if phase < f.duration_ms { return f }; phase -= f.duration_ms }
        return frames[0]
    }
    var nextDelay: Double {
        if interaction{return max(1,min(reactionFrame.wait,duration-elapsed))}
        if state == "Walk" { return max(1,clip.frames[index].duration_ms-carry) }
        let total = clip.frames.reduce(0) { $0 + $1.duration_ms }
        var wait = Double.infinity
        if clip.playback != "once-hold-first" || elapsed < total {
            var phase = elapsed.truncatingRemainder(dividingBy:total)
            for f in clip.frames { if phase < f.duration_ms { wait = f.duration_ms-phase; break }; phase -= f.duration_ms }
        }
        return max(1,min(1000,wait,duration-elapsed))
    }
    func advance(_ ms: Double, step: () -> Void) {
        guard ms.isFinite, ms >= 0 else { return }
        var dt = min(ms,state == "Walk" ? 100 : 1100)
        if state == "Walk" {
            while dt > 0 {
                let remaining = clip.frames[index].duration_ms-carry
                let part = min(dt,remaining)
                dt -= part; carry += part; elapsed += part
                if carry >= clip.frames[index].duration_ms {
                    carry = 0; index = (index+1)%clip.frames.count; step()
                    if index == 0 && elapsed >= duration { enter(next()); break }
                }
            }
        } else {
            elapsed += dt
            if elapsed >= duration { enter(next()) }
        }
    }
}
