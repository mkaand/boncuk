import Clutter from 'gi://Clutter';
import Cogl from 'gi://Cogl';
import GdkPixbuf from 'gi://GdkPixbuf';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import St from 'gi://St';
import {Extension} from 'resource:///org/gnome/shell/extensions/extension.js';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import * as PanelMenu from 'resource:///org/gnome/shell/ui/panelMenu.js';
import * as PopupMenu from 'resource:///org/gnome/shell/ui/popupMenu.js';
import {Engine} from './engine.js';
import {AmbientSaver} from './ambient.js';
import {blend} from './pixels.js';
import {preferences} from './preferences.js';
import {diagnosticSummary} from './diagnostics.js';
import {PetLibrary} from './customPet.js';
import * as ModalDialog from 'resource:///org/gnome/shell/ui/modalDialog.js';

export default class Boncuk extends Extension {
    enable() {
        try {
            this._timer=0; this._signals=[]; this._images=new Map();
            this._diagTicks=0;this._diagDraws=0;this._diagStart=null;
            this._interactive=false;this._pointer=null;
            this._monitor=null; this._transition=null; this._visibleFrame=null; this._lastState=null;
            this._config=Gio.File.new_for_path(GLib.build_filenamev([GLib.get_user_config_dir(),'boncuk-gnome.json']));
            let saved={};
            try{
                if(this._config.query_exists(null)){
                    const info=this._config.query_info('standard::size',Gio.FileQueryInfoFlags.NONE,null);
                    if(info.get_size()<=4096){
                        const [ok,contents]=this._config.load_contents(null);
                        if(ok && contents.length<=4096)saved=JSON.parse(new TextDecoder().decode(contents));
                    }
                }
            }catch(e){console.warn('Boncuk settings ignored: '+e.message);}
            this._prefs=preferences(saved);
            this._hidden=this._prefs.hidden; this._paused=this._prefs.paused; this._size=this._prefs.size;
            this._blendBuffer=new Uint8Array(240*176*4);
            this._blendImage=new Clutter.Image();
            const [ok,bytes]=GLib.file_get_contents(GLib.build_filenamev([this.path,'frames.json']));
            if (!ok) throw new Error('Missing frame manifest');
            const data=JSON.parse(new TextDecoder().decode(bytes));
            this._engine=new Engine(data);
            this._engine.setActivity(this._prefs.activity);
            this._engine.setMode('Auto');
            this._policy=data.behavior;
            this._pets=new PetLibrary(this.path);
            const custom=this._pets.current();this._activeCat=custom?.id??'boncuk';
            // Decode once before starting animation; no file IO on each tick.
            for (const [clip,animation] of Object.entries(data.animations)) {
                const frames=animation.frames.map((f,i)=>{
                    const pix=custom?custom.frames.get(clip)[i]:GdkPixbuf.Pixbuf.new_from_file(GLib.build_filenamev([this.path,f.file]));
                    if (pix.get_width()!==240 || pix.get_height()!==176 || !pix.get_has_alpha())
                        throw new Error('Invalid frame');
                    const image=new Clutter.Image();
                    if (!image.set_data(pix.get_pixels(),Cogl.PixelFormat.RGBA_8888,240,176,pix.get_rowstride()))
                        throw new Error('Texture upload failed');
                    const rgba=new Uint8Array(240*176*4), raw=pix.get_pixels();
                    for(let y=0;y<176;y++)rgba.set(raw.subarray(y*pix.get_rowstride(),y*pix.get_rowstride()+960),y*960);
                    return {image,rgba};
                });
                this._images.set(clip,frames);
            }
            this._actor=new Clutter.Actor({reactive:false, width:180,height:132});
            this._actor.set_content_scaling_filters(Clutter.ScalingFilter.NEAREST,Clutter.ScalingFilter.NEAREST);
            Main.layoutManager.addChrome(this._actor,{affectsInputRegion:false,affectsStruts:false,trackFullscreen:true});
            this._actor.connect('button-press-event',(_,event)=>{
                if(!this._interactive||event.get_button()!==1)return Clutter.EVENT_PROPAGATE;
                const [x]=event.get_coords();this._pointer={origin:x,start:this._x,dragged:false};
                this._stop();return Clutter.EVENT_STOP;
            });
            this._actor.connect('motion-event',(_,event)=>{
                if(!this._pointer)return Clutter.EVENT_PROPAGATE;
                const [x]=event.get_coords();this._movePointer(x);return Clutter.EVENT_STOP;
            });
            this._actor.connect('button-release-event',(_,event)=>{
                if(!this._pointer||event.get_button()!==1)return Clutter.EVENT_PROPAGATE;
                const [x]=event.get_coords();this._movePointer(x);
                const react=!this._pointer.dragged&&!this._paused;this._pointer=null;
                if(react&&this._engine.react())this._transition=null;
                this._refresh();return Clutter.EVENT_STOP;
            });
            // No compositor-wide grab: leaving the actor cancels a drag.
            this._actor.connect('leave-event',()=>{
                if(this._pointer){this._pointer=null;this._refresh();}
                return Clutter.EVENT_PROPAGATE;
            });
            this._indicator=new PanelMenu.Button(0.0,'Boncuk',false);
            const icon=new St.Icon({gicon:new Gio.FileIcon({file:Gio.File.new_for_path(GLib.build_filenamev([this.path,'icon.svg']))}),style_class:'system-status-icon'});
            this._indicator.add_child(icon);
            Main.panel.addToStatusArea(this.uuid,this._indicator);
            const menu=this._indicator.menu;
            const [versionOK,versionBytes]=GLib.file_get_contents(GLib.build_filenamev([this.path,'VERSION']));
            if(versionOK){
                const version=new TextDecoder().decode(versionBytes).trim();
                menu.addMenuItem(new PopupMenu.PopupMenuItem('Boncuk '+version,{reactive:false,can_focus:false}));
                menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
            }
            menu.addAction('Autonomous',()=>{this._engine.setMode('Auto');this._refresh();});
            menu.addAction('Demo',()=>{this._engine.setMode('Demo');this._refresh();});
            const poses=new PopupMenu.PopupSubMenuMenuItem('Animation');
            menu.addMenuItem(poses);
            const characters=new PopupMenu.PopupSubMenuMenuItem('Character (next enable)');
            menu.addMenuItem(characters);
            characters.menu.addAction('Default Cat: Boncuk',()=>this._chooseCat('boncuk'));
            // GNOME Shell 46: use one collapsible level; a section is not a submenu.
            characters.menu.addAction('Import cat ZIP...',()=>this._importCat());
            const customList=new PopupMenu.PopupMenuSection();
            characters.menu.addMenuItem(customList);
            this._rebuildCats=()=>{
                customList.removeAll();
                try{for(const id of this._pets.list())customList.addAction((id===this._activeCat?'✓ ':'')+id.slice(0,16),()=>this._chooseCat(id));}
                catch(e){Main.notify('Boncuk',e.message);}
            };
            this._rebuildCats();
            for (const state of Object.keys(data.states))
                poses.menu.addAction(state,()=>{this._engine.select(state);this._refresh();});
            const sizes=new PopupMenu.PopupSubMenuMenuItem('Size');
            menu.addMenuItem(sizes);
            for (const size of [75,100,125,150])
                sizes.menu.addAction(size+'%',()=>{this._size=size;this._save();this._refresh();});
            const activity=new PopupMenu.PopupSubMenuMenuItem('Activity');
            menu.addMenuItem(activity);
            for(const level of ['Calm','Normal','Active'])
                activity.menu.addAction(level,()=>{this._engine.setActivity(level);this._save();});
            const display=new PopupMenu.PopupSubMenuMenuItem('Display');
            menu.addMenuItem(display);
            const rebuildDisplays=()=>{
                display.menu.removeAll();
                display.menu.addAction('Primary',()=>{this._monitor=null;this._x=null;this._refresh();});
                for(const m of Main.layoutManager.monitors)
                    display.menu.addAction('Display '+(m.index+1),()=>{this._monitor=m.index;this._x=null;this._refresh();});
            };
            display.menu.connect('open-state-changed',(_,open)=>{if(open)rebuildDisplays();});
            const position=new PopupMenu.PopupSubMenuMenuItem('Position');
            menu.addMenuItem(position);
            for(const [label,fraction] of [['Left',0],['Center',0.5],['Right',1]])
                position.menu.addAction(label,()=>{
                    const a=this._area();
                    this._x=a.x+Math.max(0,a.width-180*this._size/100)*fraction;
                    this._refresh();
                });
            const interaction=new PopupMenu.PopupSwitchMenuItem('Interact with cat (session only)',false);
            interaction.connect('toggled',(_,v)=>this._setInteraction(v));
            menu.addMenuItem(interaction);
            const pause=new PopupMenu.PopupSwitchMenuItem('Pause',this._paused);
            pause.connect('toggled',(_,v)=>{this._paused=v;this._save();this._refresh();});
            menu.addMenuItem(pause);
            const hide=new PopupMenu.PopupSwitchMenuItem('Hide',this._hidden);
            hide.connect('toggled',(_,v)=>{this._hidden=v;this._save();this._refresh();});
            menu.addMenuItem(hide);
            try{this._ambient=new AmbientSaver(this._actor,()=>this._prefs,()=>this._actor?.visible&&!this._paused&&!this._pointer&&!this._catDialog&&
                !Main.overview.visible&&!Main.sessionMode.isLocked&&!Main.sessionMode.isGreeter&&
                !Main.layoutManager.monitors.some(m=>global.display.get_monitor_in_fullscreen(m.index)));}
            catch(e){this._ambient=null;console.warn("Boncuk ambient unavailable: "+e.message);}
            const saverMenu=new PopupMenu.PopupSubMenuMenuItem('Screen Saver Mode (experimental)');
            menu.addMenuItem(saverMenu);
            const saverEnabled=new PopupMenu.PopupSwitchMenuItem('Enabled',this._prefs.saverEnabled);
            const saverAwake=new PopupMenu.PopupSwitchMenuItem('Keep display awake',this._prefs.saverKeepAwake);
            const saverLock=new PopupMenu.PopupSwitchMenuItem('Lock session on exit',this._prefs.saverLockOnExit);
            const updateSaver=()=>{this._save();this._ambient?.configure();};
            saverEnabled.setSensitive(!!this._ambient);
            saverEnabled.connect('toggled',(_,v)=>{this._prefs.saverEnabled=v;updateSaver();});
            saverAwake.connect('toggled',(_,v)=>{this._prefs.saverKeepAwake=v;updateSaver();});
            saverLock.connect('toggled',(_,v)=>{this._prefs.saverLockOnExit=v;updateSaver();});
            saverMenu.menu.addMenuItem(saverEnabled);
            const preview=saverMenu.menu.addAction('Preview now',()=>this._ambient?.preview());
            preview.setSensitive(!!this._ambient);
            const delayItems=[];
            const syncDelay=()=>{for(const [delay,item] of delayItems)item.setOrnament(delay===this._prefs.saverDelayMinutes?PopupMenu.Ornament.DOT:PopupMenu.Ornament.NONE);};
            saverMenu.menu.addMenuItem(new PopupMenu.PopupMenuItem('Start after inactivity',{reactive:false,can_focus:false}));
            for(const delay of [1,3,5,10,15,30]){
                const item=saverMenu.menu.addAction(delay+' min',()=>{this._prefs.saverDelayMinutes=delay;syncDelay();updateSaver();});
                delayItems.push([delay,item]);
            }
            syncDelay();
            saverMenu.menu.addMenuItem(saverAwake);saverMenu.menu.addMenuItem(saverLock);
            saverMenu.menu.connect('open-state-changed',(_,open)=>{
                if(!open||!this._ambient)return;
                saverAwake.setSensitive(this._ambient.canKeepAwake);
                saverAwake.label.text=this._ambient.canKeepAwake?'Keep display awake':'Keep display awake (automatic lock enabled)';
                saverLock.setSensitive(this._ambient.canLock);
            });
            this._signals.push([Main.layoutManager,Main.layoutManager.connect('monitors-changed',()=>{this._ambient?.reset();this._refresh();})]);
            this._signals.push([global.display,global.display.connect('workareas-changed',()=>{this._ambient?.workareasChanged();this._refresh();})]);
            this._signals.push([global.display,global.display.connect('in-fullscreen-changed',()=>this._refresh())]);
            this._signals.push([Main.overview,Main.overview.connect('showing',()=>this._refresh())]);
            this._signals.push([Main.overview,Main.overview.connect('hidden',()=>this._refresh())]);
            this._signals.push([Main.sessionMode,Main.sessionMode.connect('updated',()=>this._refresh())]);
            const diagnostic=menu.addAction('Start diagnostics',()=>{
                const point={time:GLib.get_monotonic_time(),ticks:this._diagTicks,draws:this._diagDraws};
                if(!this._diagStart){this._diagStart=point;diagnostic.label.text='Finish diagnostics';return;}
                try{const r=diagnosticSummary(this._diagStart,point);Main.notify('Boncuk diagnostics',
                    'Elapsed: '+r.seconds.toFixed(1)+' s; animation callbacks/s: '+r.ticks.toFixed(1)+'; texture updates/s: '+r.draws.toFixed(1)+'. CPU/RAM are shared with GNOME Shell.');}
                catch(e){Main.notify('Boncuk diagnostics',e.message);}
                finally{this._diagStart=null;diagnostic.label.text='Start diagnostics';}
            });
            menu.addAction('Reset preferences',()=>{
                this._size=100;this._engine.setActivity('Normal');this._paused=false;this._hidden=false;
                pause.setToggleState(false);hide.setToggleState(false);
                this._prefs.saverEnabled=false;this._prefs.saverDelayMinutes=5;this._prefs.saverKeepAwake=false;this._prefs.saverLockOnExit=false;
                saverEnabled.setToggleState(false);saverAwake.setToggleState(false);saverLock.setToggleState(false);syncDelay();
                this._ambient?.configure();
                this._save();this._refresh();
            });
            menu.addMenuItem(new PopupMenu.PopupSeparatorMenuItem());
            menu.addAction('Quit Boncuk',()=>this._quit());
            this._refresh();
        } catch(e) { this.disable(); throw e; }
    }
    _quit() {
        // Request disable through GNOME's own extension-management interface.
        // Do not modify the enabled-extensions list ourselves; Shell owns cleanup.
        // Run asynchronously: this action is inside Shell's menu callback.
        try {
            const command=GLib.find_program_in_path('gnome-extensions');
            if(!command)throw Error('GNOME extension manager unavailable');
            const child=Gio.Subprocess.new([command,'disable',this.uuid],Gio.SubprocessFlags.NONE);
            child.wait_check_async(null,(proc,result)=>{
                try{proc.wait_check_finish(result);}
                catch(e){Main.notify('Boncuk','Could not quit: '+e.message);}
            });
        } catch(e) { Main.notify('Boncuk','Could not quit: '+e.message); }
    }
    _setInteraction(enabled){
        if(!this._actor||this._interactive===enabled)return;
        this._pointer=null;this._interactive=enabled;
        Main.layoutManager.removeChrome(this._actor);
        this._actor.reactive=enabled;
        Main.layoutManager.addChrome(this._actor,{affectsInputRegion:enabled,affectsStruts:false,trackFullscreen:true});
        this._refresh();
    }
    _movePointer(x){
        const p=this._pointer;if(!p)return;
        const delta=x-p.origin;
        if(p.dragged||Math.abs(delta)>=4){p.dragged=true;this._x=p.start+delta;this._place();}
    }
    _chooseCat(id){
        try{this._pets.select(id);Main.notify('Boncuk','Selection saved. Disable and enable Boncuk to apply it.');}
        catch(e){Main.notify('Boncuk',e.message);}
    }
    _importCat(){
        if(this._catDialog)return;
        const dialog=new ModalDialog.ModalDialog();
        this._catDialog=dialog;
        dialog.contentLayout.add_child(new St.Label({text:'Enter the absolute path to a prepared cat ZIP.'}));
        const entry=new St.Entry({hint_text:'/home/user/MyCat.zip',can_focus:true});
        dialog.contentLayout.add_child(entry);
        dialog.setButtons([{label:'Cancel',action:()=>dialog.close(),key:Clutter.KEY_Escape},
            {label:'Import',default:true,action:()=>{
                const path=entry.get_text().trim();dialog.close();
                try{if(!GLib.path_is_absolute(path))throw Error('Use an absolute path');
                    this._pets.import(path);this._rebuildCats?.();Main.notify('Boncuk','Cat imported. Select it in Character for next enable.');
                }catch(e){Main.notify('Boncuk',e.message);}
            }}]);
        dialog.connect('closed',()=>{if(this._catDialog===dialog)this._catDialog=null;dialog.destroy();});
        dialog.open();entry.grab_key_focus();
    }
    _save() {
        try{
            const value=preferences({...this._prefs,size:this._size,activity:this._engine.activity,paused:this._paused,hidden:this._hidden});
            this._config.replace_contents(new TextEncoder().encode(JSON.stringify(value)+'\n'),null,false,Gio.FileCreateFlags.PRIVATE,null);
        }catch(e){console.warn('Boncuk settings not saved: '+e.message);}
    }
    _monitorIndex() {
        return Main.layoutManager.monitors.some(m=>m.index===this._monitor)?this._monitor:Main.layoutManager.primaryIndex;
    }
    _area() {
        return Main.layoutManager.getWorkAreaForMonitor(this._monitorIndex());
    }
    _place() {
        const a=this._area(), w=180*this._size/100, h=132*this._size/100;
        this._x=Math.max(a.x,Math.min(Math.max(a.x,a.x+a.width-w),this._x??a.x));
        this._actor.set_size(w,h);
        this._actor.set_position(Math.round(this._x),Math.round(a.y+a.height-h));
    }
    _step() {
        const a=this._area(), right=Math.max(a.x,a.x+a.width-this._actor.width);
        this._x+=2*this._size/100*this._engine.direction;
        if(this._x>=right){this._x=right;this._engine.direction=-1;}
        else if(this._x<=a.x){this._x=a.x;this._engine.direction=1;}
    }
    _draw() {
        const f=this._engine.frame(), key=f.clip+':'+f.index, state=this._engine.state;
        const target=this._images.get(f.clip)[f.index];
        if(this._lastState!==state){
            if(this._visibleFrame && !this._paused && !this._hidden){
                const p=this._policy.transition;
                const duration=(this._lastState==='Walk'&&state==='Seated'||this._lastState==='Seated'&&state==='Walk')?p.walk_seated_ms:p.default_ms;
                this._transition={source:new Uint8Array(this._visibleFrame),target,duration,elapsed:0};
            }
            this._lastState=state;
        }
        if(this._transition){
            const t=this._transition;
            if(t.elapsed>=t.duration || this._paused){
                this._transition=null;
            }else{
                blend(t.source,t.target.rgba,t.elapsed/t.duration,this._blendBuffer);
                if(!this._blendImage.set_data(this._blendBuffer,Cogl.PixelFormat.RGBA_8888,240,176,960))
                    throw new Error('Transition upload failed');
                this._actor.set_content(this._blendImage);this._diagDraws++;
                this._visibleFrame=this._blendBuffer;this._lastFrame=null;
                this._place();return;
            }
        }
        if(key!==this._lastFrame){
            this._actor.set_content(target.image);this._diagDraws++;this._visibleFrame=target.rgba;this._lastFrame=key;
        }
        this._place();
    }
    _stop() {
        if(this._timer){GLib.Source.remove(this._timer);this._timer=0;}
    }
    _refresh() {
        this._stop();
        if(!this._actor)return;
        const visible=Main.layoutManager.monitors.length>0&&!global.display.get_monitor_in_fullscreen(this._monitorIndex())&&!this._hidden&&!Main.overview.visible&&!Main.sessionMode.isLocked&&!Main.sessionMode.isGreeter;
        this._actor.visible=visible;
        this._ambient?.configure();
        if(!visible){this._pointer=null;this._transition=null;this._visibleFrame=null;this._lastState=null;this._lastFrame=null;return;}
        this._draw();
        if(this._paused||this._pointer)return;
        this._last=GLib.get_monotonic_time();
        this._schedule();
    }
    _schedule() {
        const wait=this._transition?Math.max(1,Math.ceil(Math.min(30,this._transition.duration-this._transition.elapsed))):this._engine.nextDelay();
        this._timer=GLib.timeout_add(GLib.PRIORITY_DEFAULT,wait,()=>{
            this._timer=0;this._diagTicks++;
            try{
                const now=GLib.get_monotonic_time();
                const dt=(now-this._last)/1000;
                if(this._transition)this._transition.elapsed+=Math.min(dt,100);
                else this._engine.advance(dt,()=>this._step());
                this._last=now;this._draw();
                this._schedule();
                return GLib.SOURCE_REMOVE;
            }catch(e){console.error('Boncuk animation stopped: '+e.message);this._timer=0;this._actor.hide();return GLib.SOURCE_REMOVE;}
        });
    }
    disable() {
        this._ambient?.destroy();this._ambient=null;
        this._stop();this._pointer=null;this._interactive=false;this._diagStart=null;
        if(this._catDialog){this._catDialog.destroy();this._catDialog=null;}
        this._rebuildCats=null;this._pets=null;
        for(const [obj,id] of this._signals??[])obj.disconnect(id);
        this._signals=[];
        if(this._actor){Main.layoutManager.removeChrome(this._actor);this._actor.destroy();this._actor=null;}
        if(this._indicator){this._indicator.destroy();this._indicator=null;}
        this._images?.clear();this._images=null;this._engine=null;this._lastFrame=null;this._x=null;
        this._blendImage=null;this._blendBuffer=null;this._transition=null;this._visibleFrame=null;this._config=null;this._lastState=null;
    }
}
