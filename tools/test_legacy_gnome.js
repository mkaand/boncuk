import Gio from 'gi://Gio';
import GLib from 'gi://GLib';

const packageDir=ARGV[0];
const {removeLegacyCats}=await import(Gio.File.new_for_path(GLib.build_filenamev([packageDir,'legacyCleanup.js'])).get_uri());
const dir=GLib.dir_make_tmp('boncuk-cleanup-test-XXXXXX');
const parent=Gio.File.new_for_path(dir), root=parent.get_child('characters-gnome');
root.make_directory(null);
const zip=root.get_child('a'.repeat(64)+'.zip'),selection=root.get_child('selected.txt'),keep=root.get_child('keep.txt');
for(const f of [zip,selection,keep])f.replace_contents(new TextEncoder().encode('fixture'),null,false,Gio.FileCreateFlags.NONE,null);
try {
    removeLegacyCats(parent);removeLegacyCats(parent);
    if(zip.query_exists(null)||selection.query_exists(null)||!keep.query_exists(null))throw Error('Cleanup removed unexpected files');
    print('PASS: legacy GNOME cleanup and unrelated-file preservation');
} finally {
    if(keep.query_exists(null))keep.delete(null);
    if(root.query_exists(null))root.delete(null);
    parent.delete(null);
}
