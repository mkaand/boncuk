import Gio from 'gi://Gio';
import GLib from 'gi://GLib';
import GdkPixbuf from 'gi://GdkPixbuf';

const LIMIT=32*1024*1024, IMAGE=4*1024*1024, JSONMAX=128*1024;
const ID=/^[0-9a-f]{64}$/;
const utf8=new TextDecoder('utf-8',{fatal:true});
const encode=s=>new TextEncoder().encode(s);
const hash=b=>GLib.compute_checksum_for_bytes(GLib.ChecksumType.SHA256,new GLib.Bytes(b));
const join=(...p)=>GLib.build_filenamev(p);
function check(ok,message){if(!ok)throw Error(message);}
function info(path,kind){
    const f=Gio.File.new_for_path(path);
    const i=f.query_info('standard::type,standard::size',Gio.FileQueryInfoFlags.NOFOLLOW_SYMLINKS,null);
    check(i.get_file_type()===kind,'Invalid local file type');
    return [f,i];
}
function read(path,max){
    const [f,i]=info(path,Gio.FileType.REGULAR);
    check(i.get_size()>0&&i.get_size()<=max,'Invalid file size');
    const stream=f.read(null);
    try {
        return exact(stream,i.get_size());
    } finally {stream.close(null);}
}
function exact(stream,n){
    const out=new Uint8Array(n);let p=0;
    while(p<n){const b=stream.read_bytes(Math.min(n-p,65536),null).get_data();
        check(b.length>0,'Truncated compressed member');out.set(b,p);p+=b.length;}
    check(stream.read_bytes(1,null).get_size()===0,'Expanded member exceeds declared length');
    return out;
}
const crcTable=Array.from({length:256},(_,v)=>{for(let j=0;j<8;j++)v=(v&1)?(0xedb88320^(v>>>1)):(v>>>1);return v>>>0;});
function crc32(b){let v=0xffffffff;for(const x of b)v=crcTable[(v^x)&255]^(v>>>8);return (v^0xffffffff)>>>0;}
function unpack(raw,allowed){
    check(raw.length>=22&&raw.length<=LIMIT,'Invalid ZIP size');
    const v=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
    const u16=p=>v.getUint16(p,true),u32=p=>v.getUint32(p,true);
    let end=-1;
    for(let p=raw.length-22;p>=Math.max(0,raw.length-65557);p--)
        if(u32(p)===0x06054b50&&p+22+u16(p+20)===raw.length){end=p;break;}
    check(end>=0&&u16(end+4)===0&&u16(end+6)===0&&u16(end+8)===u16(end+10),'Invalid ZIP directory');
    const count=u16(end+10),start=u32(end+16);
    check(count<=allowed.size+3&&start+u32(end+12)===end,'ZIP directory bounds');
    let p=start,total=0;const result=new Map(),seen=new Set(),ranges=[];
    for(let i=0;i<count;i++){
        check(p+46<=end&&u32(p)===0x02014b50,'Invalid central entry');
        const flags=u16(p+8),method=u16(p+10),crc=u32(p+16),packed=u32(p+20),size=u32(p+24),
            nl=u16(p+28),extra=u16(p+30),comment=u16(p+32),disk=u16(p+34),attrs=u32(p+38),off=u32(p+42);
        check(p+46+nl+extra+comment<=end&&disk===0&&(flags&~0x080e)===0&&(method===0||method===8),'Unsupported ZIP entry');
        const name=utf8.decode(raw.subarray(p+46,p+46+nl));p+=46+nl+extra+comment;
        const directory=name==='sheets/'||name==='extensions/';
        const optional=name==='boncuk-provenance.json';
        check(!seen.has(name)&&(allowed.has(name)||directory||optional),'Unexpected or duplicate ZIP path');seen.add(name);
        const kind=(attrs>>>16)&0xf000;
        check(kind===0||kind===(directory?0x4000:0x8000),'Nonregular ZIP member');
        check(size<=(name.endsWith('.png')?IMAGE:JSONMAX)&&total+size<=LIMIT&&
            (directory?size===0:size>0),'ZIP expansion limit');
        check(off+30<=start&&u32(off)===0x04034b50&&u16(off+6)===flags&&u16(off+8)===method,'Invalid local ZIP entry');
        const ln=u16(off+26),le=u16(off+28),data=off+30+ln+le;
        check(data<=start&&data+packed<=start&&utf8.decode(raw.subarray(off+30,off+30+ln))===name,'Local ZIP mismatch');
        check(ranges.every(([a,b])=>data+packed<=a||off>=b),'Overlapping ZIP entries');
        ranges.push([off,data+packed]);total+=size;
        if(directory){check(packed===0||method===8,'Invalid directory');continue;}
        let bytes;
        if(method===0){check(packed===size,'Stored size mismatch');bytes=raw.subarray(data,data+packed);}
        else{
            const mem=Gio.MemoryInputStream.new_from_bytes(new GLib.Bytes(raw.subarray(data,data+packed)));
            const dec=new Gio.ZlibDecompressor({format:Gio.ZlibCompressorFormat.RAW});
            const stream=new Gio.ConverterInputStream({base_stream:mem,converter:dec});
            try{bytes=exact(stream,size);}finally{stream.close(null);}
        }
        check(crc32(bytes)===crc,'ZIP CRC mismatch');
        if(!optional)result.set(name,bytes);
    }
    check(p===end&&result.size===allowed.size&&[...allowed].every(n=>result.has(n)),'Incomplete ZIP');
    return result;
}
function canonical(value){
    if(Array.isArray(value))return '['+value.map(canonical).join(',')+']';
    if(value!==null&&typeof value==='object')return '{'+Object.keys(value).sort().map(k=>JSON.stringify(k)+':'+canonical(value[k])).join(',')+'}';
    return JSON.stringify(value);
}
function png(raw,w,h){
    const v=new DataView(raw.buffer,raw.byteOffset,raw.byteLength);
    const u=p=>v.getUint32(p);
    check(raw.length>=33&&u(0)===0x89504e47&&u(4)===0x0d0a1a0a&&u(8)===13&&u(12)===0x49484452&&u(16)===w&&u(20)===h&&raw[24]===8&&raw[25]===6,'Invalid RGBA atlas geometry');
    let end=false;
    for(let p=8;p+12<=raw.length;){
        const n=u(p),kind=utf8.decode(raw.subarray(p+4,p+8));
        check(n<=raw.length-p-12&&['IHDR','IDAT','IEND','sRGB','gAMA','cHRM','pHYs'].includes(kind),'Unsupported PNG chunk');
        p+=12+n;if(kind==='IEND'){end=n===0&&p===raw.length;break;}
    }
    check(end,'Invalid PNG end');
    const loader=GdkPixbuf.PixbufLoader.new_with_type('png');
    loader.write(raw);loader.close();
    const pix=loader.get_pixbuf();
    check(pix.get_width()===w&&pix.get_height()===h&&pix.get_has_alpha()&&pix.get_n_channels()===4,'Invalid atlas decode');
    const b=pix.get_pixels();let transparent=false;
    for(let y=0;y<h&&!transparent;y++)for(let x=0;x<w;x++)if(b[y*pix.get_rowstride()+4*x+3]===0){transparent=true;break;}
    check(transparent,'Missing alpha transparency');
    return pix;
}
export class PetLibrary{
    constructor(bundle,root=join(GLib.get_user_data_dir(),'boncuk','characters-gnome')){
        this.root=root;this.bundle=bundle;
        this.contract=JSON.parse(utf8.decode(read(join(bundle,'contract','boncuk-portable.json'),JSONMAX)));
        this.core=JSON.parse(utf8.decode(read(join(bundle,'contract','runtime.json'),JSONMAX)));
        this.behavior=JSON.parse(utf8.decode(read(join(bundle,'contract','behavior.json'),JSONMAX)));
    }
    ensure(){check(GLib.mkdir_with_parents(this.root,0o700)===0,'Cannot create library');info(this.root,Gio.FileType.DIRECTORY);}
    load(raw){
        const clips=this.contract.animations,paths=Object.values(clips).map(c=>c.path);
        const files=unpack(raw,new Set([...paths,'runtime.json','behavior.json','boncuk-portable.json']));
        const parse=n=>JSON.parse(utf8.decode(files.get(n)));
        check(canonical(parse('runtime.json'))===canonical(this.core)&&canonical(parse('behavior.json'))===canonical(this.behavior),'Core contract mismatch');
        const supplied=parse('boncuk-portable.json'), hashes={};
        for(const path of paths)hashes[path]=hash(files.get(path));
        check(canonical(supplied)===canonical({...this.contract,sheet_sha256:hashes}),'Portable contract or SHA-256 mismatch');
        const frames=new Map();
        for(const [name,clip] of Object.entries(clips)){
            const count=clip.frames.length,cols=Math.min(6,count);
            const atlas=png(files.get(clip.path),cols*240,Math.ceil(count/cols)*176);
            frames.set(name,clip.frames.map(f=>atlas.new_subpixbuf(f.rect[0],f.rect[1],240,176).copy()));
        }
        return {id:hash(raw),frames};
    }
    stored(id){
        check(ID.test(id),'Invalid character ID');info(this.root,Gio.FileType.DIRECTORY);
        const pet=this.load(read(join(this.root,id+'.zip'),LIMIT));
        check(pet.id===id,'Stored ZIP integrity mismatch');return pet;
    }
    import(path){
        const raw=read(path,LIMIT),pet=this.load(raw);this.ensure();
        const file=Gio.File.new_for_path(join(this.root,pet.id+'.zip'));
        if(!file.query_exists(null))file.replace_contents(raw,null,false,Gio.FileCreateFlags.PRIVATE,null);
        this.stored(pet.id);return pet.id;
    }
    list(){
        if(!GLib.file_test(this.root,GLib.FileTest.EXISTS))return [];
        info(this.root,Gio.FileType.DIRECTORY);
        const dir=Gio.File.new_for_path(this.root).enumerate_children('standard::name,standard::type',Gio.FileQueryInfoFlags.NOFOLLOW_SYMLINKS,null);
        const ids=[];try{let i;while((i=dir.next_file(null))!==null){
            const n=i.get_name();if(i.get_file_type()===Gio.FileType.REGULAR&&n.endsWith('.zip')&&ID.test(n.slice(0,-4)))ids.push(n.slice(0,-4));
        }}finally{dir.close(null);}
        return ids.sort();
    }
    select(id){
        this.ensure();if(id!=='boncuk')this.stored(id);
        Gio.File.new_for_path(join(this.root,'selected.txt')).replace_contents(encode(id),null,false,Gio.FileCreateFlags.PRIVATE,null);
    }
    current(){try{return this.stored(utf8.decode(read(join(this.root,'selected.txt'),64)));}catch(_){return null;}}
}
