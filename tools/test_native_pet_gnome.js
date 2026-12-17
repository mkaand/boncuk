import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
const [bundle,fixtures]=ARGV;
const {PetLibrary}=await import(Gio.File.new_for_path(GLib.build_filenamev([bundle,'customPet.js'])).get_uri());
const root=GLib.dir_make_tmp('boncuk-pet-test-XXXXXX');
const lib=new PetLibrary(bundle,root);
const path=n=>GLib.build_filenamev([fixtures,n+'.zip']);
function check(v){if(!v)throw Error('Native custom library assertion failed');}
const id=lib.import(path('valid'));check(lib.list().includes(id));check(lib.current()===null);
lib.select(id);check(lib.current()?.frames.size===9);
check([...lib.current().frames.values()].reduce((a,b)=>a+b.length,0)===110);
for(const n of ['traversal','tampered','missing']){
    let rejected=false;try{lib.import(path(n));}catch(_){rejected=true;}check(rejected);check(lib.current()?.id===id);
}
lib.select('boncuk');check(lib.current()===null);
print('PASS: GJS native ZIP decode, import, selection and malformed archive rejection; not Shell UI');
