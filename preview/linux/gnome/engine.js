// Shared package timing adapter. Direct pose changes in this first shell preview.
export class Engine {
    constructor(data, rng = Math.random) {
        this.data = data; this.rng = rng; this.mode = 'Auto'; this.direction = 1; this.activity = 'Normal'; this.lastNonseated = null;
        this.enter('Walk');
    }
    enter(state) {
        if (!this.data.states[state]) throw new Error('Invalid state');
        this.state = state; this.elapsed = 0; this.index = 0; this.carry = 0; this.interaction=false;
        const p = this.data.behavior;
        if (this.mode === 'Auto' && state !== 'Seated') this.lastNonseated = state;
        if (this.mode === 'Manual') this.duration = Infinity;
        else if (this.mode === 'Demo') this.duration = p.demo_duration_ms[state];
        else {
            const [lo, hi] = p.auto_duration_seconds[state];
            this.duration = (lo + Math.floor(this.rng() * (hi-lo+1))) * 1000 * p.activity_multipliers[state][this.activity];
            const cycle=p.auto_cycle_align_ms[state];
            if(cycle)this.duration=Math.ceil(this.duration/cycle)*cycle;
        }
    }
    setMode(mode) {
        if (!['Auto','Demo'].includes(mode)) throw new Error('Invalid mode');
        this.mode = mode; this.lastNonseated=null; this.enter('Walk');
    }
    select(state) { this.mode = 'Manual'; this.enter(state); }
    setActivity(activity) {
        if (!['Calm','Normal','Active'].includes(activity)) throw new Error('Invalid activity');
        this.activity = activity;
    }
    react() {
        const p=this.data.behavior.click_reaction;
        if(this.mode!==p.mode)return false;
        this.enter(p.state);this.interaction=true;this.duration=p.duration_ms;
        return true;
    }
    reactionFrame() {
        let phase=this.elapsed;
        for(const f of this.data.behavior.click_reaction.frames){
            if(phase<f.duration_ms)return {index:f.index,wait:f.duration_ms-phase};
            phase-=f.duration_ms;
        }
        return {index:0,wait:1};
    }
    nextDelay() {
        if(this.interaction)return Math.max(1,Math.ceil(Math.min(this.reactionFrame().wait,this.duration-this.elapsed)));
        if (this.state === 'Walk') {
            const frames = this.data.animations[this.data.states.Walk[0]].frames;
            return Math.max(1,Math.ceil(frames[this.index].duration_ms-this.carry));
        }
        const clip=this.data.animations[this.frame().clip];
        const total=clip.frames.reduce((n,f)=>n+f.duration_ms,0);
        let wait=Infinity;
        if (clip.playback!=='once-hold-first' || this.elapsed<total) {
            let phase=this.elapsed%total;
            for (const f of clip.frames) {
                if (phase<f.duration_ms) {wait=f.duration_ms-phase;break;}
                phase-=f.duration_ms;
            }
        }
        return Math.max(1,Math.ceil(Math.min(1000,wait,this.duration-this.elapsed)));
    }
    next() {
        const p = this.data.behavior;
        if (this.mode === 'Demo') return p.demo_order[(p.demo_order.indexOf(this.state)+1)%p.demo_order.length];
        const weights = Object.entries(p.auto_next_weights[this.state]).filter(([state])=>!(this.state==='Seated' && p.avoid_repeat_after_seated && state===this.lastNonseated));
        let choice = this.rng()*weights.reduce((n,e)=>n+e[1],0);
        for (const [state, weight] of weights) { if (choice < weight) return state; choice -= weight; }
        return weights[weights.length-1][0];
    }
    frame() {
        const names = this.data.states[this.state];
        const clip = names[this.direction === -1 && names.length === 2 ? 1 : 0];
        const animation = this.data.animations[clip];
        if (this.state === 'Walk') return {clip,index:this.index};
        if(this.interaction)return {clip,index:this.reactionFrame().index};
        const total = animation.frames.reduce((n,f)=>n+f.duration_ms,0);
        if (animation.playback === 'once-hold-first' && this.elapsed >= total) return {clip,index:0};
        let phase = this.elapsed % total;
        for (let i=0;i<animation.frames.length;i++) {
            if (phase < animation.frames[i].duration_ms) return {clip,index:i};
            phase -= animation.frames[i].duration_ms;
        }
        return {clip,index:0};
    }
    advance(ms, step) {
        if (!Number.isFinite(ms) || ms<0) throw new Error('Invalid tick');
        let dt = Math.min(ms,this.state==='Walk'?100:1100);
        if (this.state === 'Walk') {
            const frames = this.data.animations[this.data.states.Walk[0]].frames;
            while (dt > 0) {
                const part = Math.min(dt,frames[this.index].duration_ms-this.carry);
                this.carry += part; this.elapsed += part; dt -= part;
                if (this.carry >= frames[this.index].duration_ms) {
                    this.carry=0; this.index=(this.index+1)%frames.length; step();
                    if (this.index===0 && this.elapsed>=this.duration) {this.enter(this.next());break;}
                }
            }
        } else {
            this.elapsed += dt;
            if (this.elapsed>=this.duration) this.enter(this.next());
        }
    }
}
