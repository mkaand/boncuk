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

export default class Boncuk extends Extension {
    enable() {
        try {
            this._timer=0; this._signals=[]; this._images=new Map();
            this._hidden=false; this._paused=false; this._size=100; this._monitor=null;
            const [ok,bytes]=GLib.file_get_contents(GLib.build_filenamev([this.path,'frames.json']));
            if (!ok) throw new Error('Missing frame manifest');
            const data=JSON.parse(new TextDecoder().decode(bytes));
            this._engine=new Engine(data);
            // Decode once before starting animation; no file IO on each tick.
            for (const [clip,animation] of Object.entries(data.animations)) {
                const frames=animation.frames.map(f=>{
                    const pix=GdkPixbuf.Pixbuf.new_from_file(GLib.build_filenamev([this.path,f.file]));
                    if (pix.get_width()!==240 || pix.get_height()!==176 || !pix.get_has_alpha())
                        throw new Error('Invalid frame');
                    const image=new Clutter.Image();
                    if (!image.set_data(pix.get_pixels(),Cogl.PixelFormat.RGBA_8888,240,176,pix.get_rowstride()))
                        throw new Error('Texture upload failed');
                    return image;
                });
                this._images.set(clip,frames);
            }
            this._actor=new Clutter.Actor({reactive:false, width:180,height:132});
            this._actor.set_content_scaling_filters(Clutter.ScalingFilter.NEAREST,Clutter.ScalingFilter.NEAREST);
            Main.layoutManager.addChrome(this._actor,{affectsInputRegion:false,affectsStruts:false,trackFullscreen:true});
            this._indicator=new PanelMenu.Button(0.0,'Boncuk',false);
            const icon=new St.Icon({gicon:new Gio.FileIcon({file:Gio.File.new_for_path(GLib.build_filenamev([this.path,'icon.svg']))}),style_class:'system-status-icon'});
            this._indicator.add_child(icon);
            Main.panel.addToStatusArea(this.uuid,this._indicator);
            const menu=this._indicator.menu;
            menu.addAction('Autonomous',()=>{this._engine.setMode('Auto');this._refresh();});
            menu.addAction('Demo',()=>{this._engine.setMode('Demo');this._refresh();});
            const poses=new PopupMenu.PopupSubMenuMenuItem('Animation');
            menu.addMenuItem(poses);
            for (const state of Object.keys(data.states))
                poses.menu.addAction(state,()=>{this._engine.select(state);this._refresh();});
            const sizes=new PopupMenu.PopupSubMenuMenuItem('Size');
            menu.addMenuItem(sizes);
            for (const size of [75,100,125,150])
                sizes.menu.addAction(size+'%',()=>{this._size=size;this._refresh();});
            const activity=new PopupMenu.PopupSubMenuMenuItem('Activity');
            menu.addMenuItem(activity);
            for(const level of ['Calm','Normal','Active'])
                activity.menu.addAction(level,()=>this._engine.setActivity(level));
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
            const pause=new PopupMenu.PopupSwitchMenuItem('Pause',false);
            pause.connect('toggled',(_,v)=>{this._paused=v;this._refresh();});
            menu.addMenuItem(pause);
            const hide=new PopupMenu.PopupSwitchMenuItem('Hide',false);
            hide.connect('toggled',(_,v)=>{this._hidden=v;this._refresh();});
            menu.addMenuItem(hide);
            this._signals.push([Main.layoutManager,Main.layoutManager.connect('monitors-changed',()=>this._refresh())]);
            this._signals.push([global.display,global.display.connect('workareas-changed',()=>this._refresh())]);
            this._signals.push([Main.overview,Main.overview.connect('showing',()=>this._refresh())]);
            this._signals.push([Main.overview,Main.overview.connect('hidden',()=>this._refresh())]);
            this._refresh();
        } catch(e) { this.disable(); throw e; }
    }
    _area() {
        const monitors=Main.layoutManager.monitors;
        const index=monitors.some(m=>m.index===this._monitor)?this._monitor:Main.layoutManager.primaryIndex;
        return Main.layoutManager.getWorkAreaForMonitor(index);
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
        const f=this._engine.frame(), key=f.clip+':'+f.index;
        if(key!==this._lastFrame) {
            this._actor.set_content(this._images.get(f.clip)[f.index]); this._lastFrame=key;
        }
        this._place();
    }
    _stop() {
        if(this._timer){GLib.Source.remove(this._timer);this._timer=0;}
    }
    _refresh() {
        this._stop();
        if(!this._actor)return;
        const visible=!this._hidden&&!Main.overview.visible;
        this._actor.visible=visible;
        if(!visible)return;
        this._draw();
        if(this._paused)return;
        this._last=GLib.get_monotonic_time();
        this._schedule();
    }
    _schedule() {
        this._timer=GLib.timeout_add(GLib.PRIORITY_DEFAULT,this._engine.nextDelay(),()=>{
            this._timer=0;
            try{
                const now=GLib.get_monotonic_time();
                this._engine.advance((now-this._last)/1000,()=>this._step());
                this._last=now;this._draw();
                this._schedule();
                return GLib.SOURCE_REMOVE;
            }catch(e){console.error('Boncuk animation stopped: '+e.message);this._timer=0;this._actor.hide();return GLib.SOURCE_REMOVE;}
        });
    }
    disable() {
        this._stop();
        for(const [obj,id] of this._signals??[])obj.disconnect(id);
        this._signals=[];
        if(this._actor){Main.layoutManager.removeChrome(this._actor);this._actor.destroy();this._actor=null;}
        if(this._indicator){this._indicator.destroy();this._indicator=null;}
        this._images?.clear();this._images=null;this._engine=null;this._lastFrame=null;this._x=null;
    }
}
