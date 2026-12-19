import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const root=process.argv[2];
const data=JSON.parse(fs.readFileSync(path.join(root,'frames.json'),'utf8'));
const {Engine}=await import(pathToFileURL(path.join(root,'engine.js')));
const e=new Engine(data,()=>0.5);
assert.equal(Object.keys(data.states).length,8);
assert.equal(Object.keys(data.animations).length,9);
let count=0;
for(const animation of Object.values(data.animations)) for(const f of animation.frames){
    assert(fs.existsSync(path.join(root,f.file)));count++;
}
assert.equal(count,110);
e.select('Walk');
let steps=0;
for(let i=0;i<24;i++)e.advance(30,()=>steps++);
assert.equal(steps,24);assert.equal(e.frame().index,0);
e.direction=-1;assert.equal(e.frame().clip,'walk-left');
e.select('Sleep');for(let i=0;i<15;i++)e.advance(30,()=>{throw Error('unexpected stride');});
assert.equal(e.frame().index,2);
e.setMode('Demo');const seen=new Set();
for(let i=0;i<3000;i++){seen.add(e.state);e.advance(30,()=>{});}
assert.equal(seen.size,8);
assert.throws(()=>e.advance(-1,()=>{}));
e.select('Walk');
assert.equal(e.nextDelay(),30);
e.advance(12,()=>{});
assert.equal(e.nextDelay(),18);
e.select('Sleep');
assert.equal(e.nextDelay(),225);
e.advance(225,()=>{throw Error('unexpected stride');});
assert.equal(e.frame().index,1);
e.advance(225,()=>{throw Error('unexpected stride');});
assert.equal(e.frame().index,2);
e.select('Seated');
assert.equal(e.nextDelay(),1000);
for(let i=0;i<4;i++)e.advance(1000,()=>{});
assert.equal(e.nextDelay(),800);
e.advance(800,()=>{});
assert.equal(e.frame().index,1);
assert.equal(e.nextDelay(),200);
e.select('Stretch');
assert.equal(e.nextDelay(),90);
for(let i=0;i<10;i++)e.advance(90,()=>{throw Error('unexpected stride');});
assert.equal(e.frame().index,10);
for(let i=0;i<10;i++)e.advance(90,()=>{});
assert.equal(e.frame().index,0);
e.select('Belly');
assert.equal(e.nextDelay(),75);
for(let i=0;i<20;i++)e.advance(75,()=>{});
assert.equal(e.frame().index,0);
e.select('Groom');
for(const [i,ms] of [400,100,550,100,500,100,350,100].entries()){
    assert.equal(e.frame().index,i);
    assert.equal(e.nextDelay(),ms);
    e.advance(ms-1,()=>{throw Error('unexpected stride');});
    assert.equal(e.frame().index,i);
    e.advance(1,()=>{});
    assert.equal(e.frame().index,(i+1)%8);
}
e.setActivity('Calm'); e.setMode('Auto'); assert.equal(e.duration,5850);
e.setActivity('Active'); assert.equal(e.duration,5850);
e.setMode('Auto'); assert.equal(e.duration,13500);
assert.throws(()=>e.setActivity('invalid'));
console.log('PASS: GNOME package inventory, gait, sleep and eight-state demo; not shell execution');

const {blend}=await import(pathToFileURL(path.join(root,'pixels.js')));
const {preferences}=await import(pathToFileURL(path.join(root,'preferences.js')));
const a=Uint8Array.of(255,0,0,255), b=Uint8Array.of(0,0,255,0), out=new Uint8Array(4);
assert.deepEqual([...blend(a,b,0,out)],[...a]);
assert.deepEqual([...blend(a,b,1,out)],[...b]);
assert.deepEqual([...blend(a,b,0.5,out)],[255,0,0,128]);
assert.deepEqual([...blend(a,Uint8Array.of(0,0,255,255),0.5,out)],[128,0,128,255]);
assert.deepEqual([...blend(Uint8Array.of(1,2,3,0),b,0.5,out)],[0,0,0,0]);
assert.throws(()=>blend(a,b,NaN,out));
assert.deepEqual(preferences({size:125,activity:'Calm',hidden:true,paused:true}),{size:125,activity:'Calm',hidden:true,paused:true,saverEnabled:false,saverDelayMinutes:5,saverKeepAwake:false,saverLockOnExit:false});
assert.deepEqual(preferences({size:999,activity:'unknown',hidden:'true',paused:1,monitor:7}),{size:100,activity:'Normal',hidden:false,paused:false,saverEnabled:false,saverDelayMinutes:5,saverKeepAwake:false,saverLockOnExit:false});
assert.deepEqual(preferences(null),preferences());
console.log('PASS: blend endpoints, alpha correctness, invalid input and preference defaults');

const auto = new Engine(data,()=>0.5);
for(const level of ['Calm','Normal','Active']){
    auto.setActivity(level);
    for(const [state,cycle] of Object.entries(data.behavior.auto_cycle_align_ms)){
        auto.enter(state);
        assert.equal(auto.duration%cycle,0);
        const duration=auto.duration;
        for(let remaining=duration-1;remaining>0;){
            const dt=Math.min(1000,remaining);auto.advance(dt,()=>{});remaining-=dt;
        }
        assert.equal(auto.state,state);
        auto.advance(1,()=>{});
        assert.notEqual(auto.state,state);
    }
}
for(const state of Object.keys(data.behavior.auto_next_weights.Seated)){
    auto.enter(state);auto.enter('Seated');assert.notEqual(auto.next(),state);
}
console.log('PASS: autonomous cycle alignment and variety');

const reaction=new Engine(data,()=>0.5);
assert.equal(reaction.react(),true);
assert.equal(reaction.state,'Seated');
for(const f of data.behavior.click_reaction.frames){
    assert.equal(reaction.frame().index,f.index);
    assert.equal(reaction.nextDelay(),f.duration_ms);
    reaction.advance(f.duration_ms,()=>{throw Error('reaction stride');});
}
assert.equal(reaction.interaction,false);
reaction.setMode('Demo');assert.equal(reaction.react(),false);
reaction.select('Walk');assert.equal(reaction.react(),false);
console.log('PASS: shared click reaction timing and mode guard');

const {diagnosticSummary}=await import(pathToFileURL(path.join(root,'diagnostics.js')));
assert.deepEqual(diagnosticSummary({time:0,ticks:0,draws:0},{time:2000000,ticks:60,draws:40}),{seconds:2,ticks:30,draws:20});
assert.throws(()=>diagnosticSummary({time:0,ticks:0,draws:0},{time:0,ticks:0,draws:0}));

// Source-level regression guard: GNOME 46's Character submenu must have only one
// collapsible level. This does not substitute for real Shell UI acceptance.
const extensionSource=fs.readFileSync(path.join(root,'extension.js'),'utf8');
const characterMenu=extensionSource.slice(extensionSource.indexOf("const characters="),extensionSource.indexOf("for (const state of Object.keys(data.states))"));
assert(characterMenu.includes("characters.menu.addAction('Import cat ZIP...'"));
assert(characterMenu.includes('new PopupMenu.PopupMenuSection()'));
assert.equal((characterMenu.match(/new PopupMenu\.PopupSubMenuMenuItem/g)||[]).length,1);
assert(!characterMenu.includes('open-state-changed'));
assert(extensionSource.includes('this._pets.import(path);this._rebuildCats?.()'));
assert(extensionSource.includes('this._rebuildCats=null;this._pets=null;'));
console.log('PASS: flat Character menu source contract and import refresh; physical Shell interaction pending');

// Quit invokes GNOME's extension lifecycle, not a process kill or hidden actor.
assert(extensionSource.includes("menu.addAction('Quit Boncuk',()=>this._quit())"));
assert(extensionSource.includes("[command,'disable',this.uuid]"));
assert(extensionSource.includes('child.wait_check_async'));
console.log('PASS: GNOME Quit dispatch source contract; physical Shell disable/relaunch pending');

const saverPrefs=preferences({saverEnabled:true,saverDelayMinutes:10,saverKeepAwake:true,saverLockOnExit:true});
assert.deepEqual([saverPrefs.saverEnabled,saverPrefs.saverDelayMinutes,saverPrefs.saverKeepAwake,saverPrefs.saverLockOnExit],[true,10,true,true]);
assert.equal(preferences({saverDelayMinutes:0}).saverDelayMinutes,5);


// Work-area clipping must respect panel edges, negative coordinates and monitors.
const {workArea}=await import(pathToFileURL(path.join(root,'ambientGeometry.js')));
const monitor={x:-1920,y:0,width:1920,height:1080};
assert.deepEqual(workArea(monitor,{x:-1920,y:24,width:1920,height:1016}),{x:-1920,y:24,width:1920,height:1016});
assert.deepEqual(workArea(monitor,{x:-1872,y:0,width:1872,height:1080}),{x:-1872,y:0,width:1872,height:1080});
assert.deepEqual(workArea(monitor,{x:-2000,y:-10,width:2000,height:1080}),{x:-1920,y:0,width:1920,height:1070});
assert.throws(()=>workArea(monitor,{x:1,y:0,width:1920,height:1080}));
assert.throws(()=>workArea(monitor,{x:0,y:0,width:0,height:0}));
console.log('PASS: ambient work-area geometry; actual panel and auto-hide need physical acceptance');
