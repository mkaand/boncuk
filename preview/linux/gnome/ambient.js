import Clutter from 'gi://Clutter';
import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import Shell from 'gi://Shell';
import St from 'gi://St';
import * as Main from 'resource:///org/gnome/shell/ui/main.js';
import {workArea} from './ambientGeometry.js';

// GNOME 46 ambient renderer. Never intercept input outside active ambient mode.
export class AmbientSaver {
    constructor(pet, getPrefs, allowed) {
        this.pet=pet;this.getPrefs=getPrefs;this.allowed=allowed;
        this.timer=0;this.eventId=0;this.backgrounds=[];this.cookie=0;this.generation=0;
        this.previousIdle=null;this.blocked=false;
        this.idleMonitor=global.backend.get_core_idle_monitor();
        this.lockSettings=new Gio.Settings({schema_id:'org.gnome.desktop.screensaver'});
        this.lockdown=new Gio.Settings({schema_id:'org.gnome.desktop.lockdown'});
    }
    get active(){return this.backgrounds.length>0;}
    get canLock(){return typeof Main.screenShield?.lock==='function'&&!this.lockdown.get_boolean('disable-lock-screen');}
    // GNOME's idle inhibitor also delays automatic locking. Never acquire it
    // when the existing session has automatic locking enabled.
    get canKeepAwake(){return !this.lockSettings.get_boolean('lock-enabled');}
    configure(){
        if(!this.getPrefs().saverEnabled){
            if(this.timer){GLib.Source.remove(this.timer);this.timer=0;}
            this.stop(false);return;
        }
        if(!this.allowed())this.stop(false);
        if(!this.timer)this.timer=GLib.timeout_add(GLib.PRIORITY_DEFAULT,250,()=>{
            try{this.poll();}catch(e){this.stop(false);this.blocked=true;Main.notify('Boncuk','Screen Saver Mode: '+e.message);}
            return GLib.SOURCE_CONTINUE;
        });
    }
    poll(){
        const idle=this.idleMonitor.get_idletime(), prefs=this.getPrefs();
        const activity=this.previousIdle!==null && idle+20<this.previousIdle;
        this.previousIdle=idle;
        if(activity)this.blocked=false;
        if(this.active){
            if(!prefs.saverEnabled||!this.allowed())this.stop(false);
            else if(activity||idle<prefs.saverDelayMinutes*60000)this.stop(true);
            else if(!this.canKeepAwake||!prefs.saverKeepAwake)this.releaseWake();
            return;
        }
        if(!this.blocked&&this.allowed()&&idle>=prefs.saverDelayMinutes*60000){
            this.blocked=true;this.start(prefs);
        }
    }
    start(prefs){
        const parent=this.pet.get_parent();
        if(!parent||!Main.layoutManager.monitors.length)throw Error('No display available');
        for(const [index,m] of Main.layoutManager.monitors.entries()){
            const a=workArea(m,Main.layoutManager.getWorkAreaForMonitor(index));
            const actor=new St.Widget({x:a.x,y:a.y,width:a.width,height:a.height,reactive:true,
                style:'background-color: rgba(0,0,0,0.13);'});
            // Shell 46 renamed sigma to radius. Compositor blur: no screenshot.
            actor.add_effect(new Shell.BlurEffect({mode:Shell.BlurMode.BACKGROUND,radius:40,brightness:0.85}));
            this.backgrounds.push(actor);
            Main.layoutManager.addChrome(actor,{affectsInputRegion:true,affectsStruts:false,trackFullscreen:false});
            if(actor.get_parent()!==parent)throw Error('Unexpected Shell chrome parent');
            parent.set_child_below_sibling(actor,this.pet);
        }
        // The first activity is consumed, not recorded or routed to another app.
        this.eventId=global.stage.connect('captured-event',(_,event)=>{
            const type=event.type();
            if([Clutter.EventType.KEY_PRESS,Clutter.EventType.BUTTON_PRESS,Clutter.EventType.MOTION,Clutter.EventType.SCROLL,Clutter.EventType.TOUCH_BEGIN].includes(type)){
                this.stop(true);return Clutter.EVENT_STOP;
            }
            return Clutter.EVENT_PROPAGATE;
        });
        if(prefs.saverKeepAwake){
            if(this.canKeepAwake)this.acquireWake();
            else Main.notify('Boncuk','Display wake unavailable while GNOME automatic locking is enabled; system timeout preserved.');
        }
    }
    acquireWake(){
        const generation=++this.generation;
        Gio.DBus.session.call('org.gnome.SessionManager','/org/gnome/SessionManager','org.gnome.SessionManager','Inhibit',
            new GLib.Variant('(susu)',['Boncuk',0,'Ambient display',8]),new GLib.VariantType('(u)'),Gio.DBusCallFlags.NONE,2000,null,
            (bus,result)=>{
                try{
                    const [cookie]=bus.call_finish(result).deepUnpack();
                    if(generation!==this.generation||!this.active||!this.canKeepAwake)this.releaseCookie(cookie);
                    else this.cookie=cookie;
                }catch(e){if(generation===this.generation&&this.active)Main.notify('Boncuk','Display wake unavailable: '+e.message);}
            });
    }
    releaseCookie(cookie){
        Gio.DBus.session.call('org.gnome.SessionManager','/org/gnome/SessionManager','org.gnome.SessionManager','Uninhibit',
            new GLib.Variant('(u)',[cookie]),null,Gio.DBusCallFlags.NONE,2000,null,null);
    }
    releaseWake(){
        this.generation++;
        if(this.cookie){this.releaseCookie(this.cookie);this.cookie=0;}
    }
    stop(userActivity){
        this.releaseWake();
        if(this.eventId){global.stage.disconnect(this.eventId);this.eventId=0;}
        if(!this.active)return;
        const lock=userActivity&&this.getPrefs().saverLockOnExit;
        const actors=this.backgrounds;this.backgrounds=[];
        try {
            if(lock){
                if(this.canLock)Main.screenShield.lock(false);
                else Main.notify('Boncuk','Session lock unavailable; use the system lock action.');
            }
        } catch(e) { Main.notify('Boncuk','Session lock request failed: '+e.message); }
        finally {
            for(const actor of actors){Main.layoutManager.removeChrome(actor);actor.destroy();}
        }
    }
    reset(){this.stop(false);this.blocked=true;}
    destroy(){
        if(this.timer){GLib.Source.remove(this.timer);this.timer=0;}
        this.stop(false);
    }
}
