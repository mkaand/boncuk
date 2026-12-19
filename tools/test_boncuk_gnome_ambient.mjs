import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
const root=process.argv[2];
let idle=0, allowed=true, area={x:0,y:24,width:1920,height:1000}, nextTimer=0;
const timers=new Map(), handlers=new Map(), notices=[];
const parent={set_child_below_sibling(){}};
class Widget {constructor(props){Object.assign(this,props);} add_effect(){} get_parent(){return this.parent;} destroy(){this.destroyed=true;}}
const prefs={saverEnabled:true,saverDelayMinutes:1,saverKeepAwake:false,saverLockOnExit:false};
const Clutter={EventType:{KEY_PRESS:1,BUTTON_PRESS:2,MOTION:3,SCROLL:4,TOUCH_BEGIN:5},EVENT_STOP:1,EVENT_PROPAGATE:0};
const GLib={PRIORITY_DEFAULT:0,SOURCE_CONTINUE:true,SOURCE_REMOVE:false,Source:{remove(id){timers.delete(id);}},timeout_add(_p,_ms,fn){const id=++nextTimer;timers.set(id,fn);return id;}};
const Gio={Settings:class {get_boolean(){return false;}},DBus:{session:{call(){}}},DBusCallFlags:{NONE:0}};
const Shell={BlurEffect:class {},BlurMode:{BACKGROUND:1}};
const St={Widget};
const Main={layoutManager:{monitors:[{x:0,y:0,width:1920,height:1080}],getWorkAreaForMonitor(){return area;},addChrome(actor){actor.parent=parent;},removeChrome(actor){actor.parent=null;}},screenShield:{lock(){throw Error('unexpected lock');}},notify(_title,msg){notices.push(msg);}};
globalThis.__ambientTest={Clutter,GLib,Gio,Shell,St,Main};
globalThis.global={backend:{get_core_idle_monitor(){return {get_idletime(){return idle;}};}},stage:{connect(_name,fn){handlers.set(1,fn);return 1;},disconnect(id){handlers.delete(id);}}};
const geometry=fs.readFileSync(path.join(root,'ambientGeometry.js'),'utf8');
const geometryURL='data:text/javascript;base64,'+Buffer.from(geometry).toString('base64');
let source=fs.readFileSync(path.join(root,'ambient.js'),'utf8');
source=source.replace(/^import (\w+) from 'gi:\/\/\w+';$/gm,(_m,name)=>`const ${name}=globalThis.__ambientTest.${name};`)
    .replace("import * as Main from 'resource:///org/gnome/shell/ui/main.js';",'const Main=globalThis.__ambientTest.Main;')
    .replace("'./ambientGeometry.js'",JSON.stringify(geometryURL));
const {AmbientSaver}=await import('data:text/javascript;base64,'+Buffer.from(source).toString('base64'));
const saver=new AmbientSaver({get_parent(){return parent;}},()=>prefs,()=>allowed);
saver.configure();idle=60000;saver.poll();assert.equal(saver.active,true,'idle threshold starts overlay');
saver.workareasChanged();assert.equal(saver.active,true,'unchanged notification must not dismiss overlay');
assert.equal(handlers.get(1)(null,{type:()=>Clutter.EventType.MOTION}),Clutter.EVENT_PROPAGATE,'synthetic movement must not dismiss');
area={x:0,y:24,width:1920,height:990};saver.workareasChanged();assert.equal(saver.active,false,'actual geometry change dismisses');
prefs.saverEnabled=false;saver.configure();saver.preview();assert.equal(saver.active,false,'preview waits for menu close');
const pending=saver.previewTimer;timers.get(pending)();timers.delete(pending);assert.equal(saver.active,true,'preview works while mode disabled');
assert.equal(saver.backgrounds[0].height,990,'preview uses work area');
saver.poll();assert.equal(saver.active,true,'preview ignores regular idle threshold');
assert.equal(handlers.get(1)(null,{type:()=>Clutter.EventType.KEY_PRESS}),Clutter.EVENT_STOP);assert.equal(saver.active,false,'key dismisses preview');
saver.preview();const next=saver.previewTimer;allowed=false;timers.get(next)();timers.delete(next);assert.equal(saver.active,false);assert(notices.some(s=>s.includes('unavailable')));
saver.destroy();assert.equal(handlers.size,0);
console.log('PASS: ambient idle activation, no-op workarea events, preview, input and cleanup (mock Shell)');
