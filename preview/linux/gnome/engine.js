// Shared package timing adapter. Direct pose changes in this first shell preview.
export class Engine {
    constructor(data, rng = Math.random) {
        this.data = data; this.rng = rng; this.mode = 'Auto'; this.direction = 1;
        this.enter('Walk');
    }
    enter(state) {
        if (!this.data.states[state]) throw new Error('Invalid state');
        this.state = state; this.elapsed = 0; this.index = 0; this.carry = 0;
        const p = this.data.behavior;
        if (this.mode === 'Manual') this.duration = Infinity;
        else if (this.mode === 'Demo') this.duration = p.demo_duration_ms[state];
        else {
            const [lo, hi] = p.auto_duration_seconds[state];
            this.duration = (lo + Math.floor(this.rng() * (hi-lo+1))) * 1000;
        }
    }
    setMode(mode) {
        if (!['Auto','Demo'].includes(mode)) throw new Error('Invalid mode');
        this.mode = mode; this.enter('Walk');
    }
    select(state) { this.mode = 'Manual'; this.enter(state); }
    next() {
        const p = this.data.behavior;
        if (this.mode === 'Demo') return p.demo_order[(p.demo_order.indexOf(this.state)+1)%p.demo_order.length];
        const weights = Object.entries(p.auto_next_weights[this.state]);
        let choice = this.rng()*weights.reduce((n,e)=>n+e[1],0);
        for (const [state, weight] of weights) { if (choice < weight) return state; choice -= weight; }
        return weights[weights.length-1][0];
    }
    frame() {
        const names = this.data.states[this.state];
        const clip = names[this.direction === -1 && names.length === 2 ? 1 : 0];
        const animation = this.data.animations[clip];
        if (this.state === 'Walk') return {clip,index:this.index};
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
        let dt = Math.min(ms,100);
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
