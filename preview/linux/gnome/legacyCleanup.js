import Gio from 'gi://Gio';
import GLib from 'gi://GLib';

export function removeLegacyCats(overrideParent=null) {
    const parent=overrideParent ?? Gio.File.new_for_path(GLib.build_filenamev([GLib.get_user_data_dir(),'boncuk']));
    const root=parent.get_child('characters-gnome');
    if(!root.query_exists(null))return;
    const flags=Gio.FileQueryInfoFlags.NOFOLLOW_SYMLINKS;
    for(const folder of [parent,root]){
        const type=folder.query_info('standard::type',flags,null).get_file_type();
        if(type!==Gio.FileType.DIRECTORY)throw Error('Old character directory is not a directory');
    }
    const list=root.enumerate_children('standard::name,standard::type',flags,null);
    try{let item;while((item=list.next_file(null))!==null){
        const name=item.get_name();
        if(item.get_file_type()===Gio.FileType.REGULAR &&
           (name==='selected.txt'||/^[0-9a-f]{64}\.zip$/.test(name)))root.get_child(name).delete(null);
    }}finally{list.close(null);}
    try{root.delete(null);}catch(e){if(!e.matches(Gio.IOErrorEnum,Gio.IOErrorEnum.NOT_EMPTY))throw e;}
}

