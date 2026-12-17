using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Reflection;
using System.Security.Cryptography;
using System.Text;
using System.Web.Script.Serialization;
using System.Windows;
using System.Windows.Media;
using System.Windows.Media.Imaging;

namespace Boncuk {
    // Native portable v1 reader. Use only embedded trusted timing/geometry.
    // Read ZIP members into bounded memory, never extract them to a path.
    internal sealed class CustomPet {
        internal readonly Dictionary<string, BitmapSource[]> Clips;
        internal readonly string Identity;
        private const int MaxZip = 32*1024*1024, MaxImage = 4*1024*1024, MaxJson = 128*1024;
        private CustomPet(Dictionary<string,BitmapSource[]> clips,string identity) { Clips=clips; Identity=identity; }
        private static string Root {
            get { return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData),"Boncuk","characters"); }
        }
        private static string Selection { get { return Path.Combine(Root,"selected.txt"); } }
        private static Dictionary<string,object> Obj(object value) {
            var result=value as Dictionary<string,object>;
            if(result==null) throw new InvalidDataException("Invalid JSON object");
            return result;
        }
        private static Dictionary<string,object> Parse(byte[] bytes) {
            var parser=new JavaScriptSerializer { MaxJsonLength=MaxJson, RecursionLimit=32 };
            return Obj(parser.DeserializeObject(new UTF8Encoding(false,true).GetString(bytes)));
        }
        private static bool Equal(object a,object b) {
            if(a==null||b==null) return a==b;
            var x=a as Dictionary<string,object>; var y=b as Dictionary<string,object>;
            if(x!=null||y!=null) return x!=null&&y!=null&&x.Count==y.Count&&x.All(p=>y.ContainsKey(p.Key)&&Equal(p.Value,y[p.Key]));
            var ax=a as IList; var bx=b as IList;
            if(ax!=null||bx!=null) {
                if(ax==null||bx==null||ax.Count!=bx.Count) return false;
                for(int i=0;i<ax.Count;i++) if(!Equal(ax[i],bx[i])) return false;
                return true;
            }
            return a.GetType()==b.GetType()&&a.Equals(b);
        }
        private static byte[] Bounded(Stream input,int limit) {
            using(var output=new MemoryStream()) {
                var buffer=new byte[8192]; int n;
                while((n=input.Read(buffer,0,buffer.Length))>0) {
                    if(output.Length+n>limit) throw new InvalidDataException("Size limit exceeded");
                    output.Write(buffer,0,n);
                }
                return output.ToArray();
            }
        }
        private static Dictionary<string,object> Template(string name) {
            using(var stream=Assembly.GetExecutingAssembly().GetManifestResourceStream("Boncuk.Contract."+name)) {
                if(stream==null) throw new InvalidDataException("Missing embedded contract");
                return Parse(Bounded(stream,MaxJson));
            }
        }
        private static string Hash(byte[] bytes) {
            using(var sha=SHA256.Create()) return BitConverter.ToString(sha.ComputeHash(bytes)).Replace("-","").ToLowerInvariant();
        }
        private static bool IsId(string value) {
            return value!=null&&value.Length==64&&value.All(ch=>(ch>='0'&&ch<='9')||(ch>='a'&&ch<='f'));
        }
        private static int U32(byte[] b,int p) {
            uint n=((uint)b[p]<<24)|((uint)b[p+1]<<16)|((uint)b[p+2]<<8)|b[p+3];
            if(n>Int32.MaxValue) throw new InvalidDataException("Invalid PNG length");
            return (int)n;
        }
        private static BitmapSource[] Decode(byte[] bytes,int count,bool flip) {
            int columns=Math.Min(6,count), width=columns*240, height=((count+columns-1)/columns)*176;
            byte[] signature={137,80,78,71,13,10,26,10};
            if(bytes.Length<33||!bytes.Take(8).SequenceEqual(signature)||U32(bytes,8)!=13||
                Encoding.ASCII.GetString(bytes,12,4)!="IHDR"||U32(bytes,16)!=width||U32(bytes,20)!=height||
                bytes[24]!=8||bytes[25]!=6) throw new InvalidDataException("Invalid RGBA PNG geometry");
            bool end=false;
            for(int p=8;p<=bytes.Length-12;) {
                int size=U32(bytes,p);
                if(size>bytes.Length-p-12) throw new InvalidDataException("Truncated PNG");
                string type=Encoding.ASCII.GetString(bytes,p+4,4);
                if(type!="IHDR"&&type!="IDAT"&&type!="IEND"&&type!="sRGB"&&type!="gAMA"&&type!="cHRM"&&type!="pHYs")
                    throw new InvalidDataException("Unsupported PNG chunk");
                p+=size+12;
                if(type=="IEND") { end=size==0&&p==bytes.Length; break; }
            }
            if(!end) throw new InvalidDataException("Invalid PNG end");
            using(var stream=new MemoryStream(bytes,false)) {
                var decoder=new PngBitmapDecoder(stream,BitmapCreateOptions.PreservePixelFormat,BitmapCacheOption.OnLoad);
                if(decoder.Frames.Count!=1) throw new InvalidDataException("Invalid PNG frame count");
                var atlas=decoder.Frames[0];
                if(atlas.PixelWidth!=width||atlas.PixelHeight!=height) throw new InvalidDataException("Invalid atlas dimensions");
                var rgba=new FormatConvertedBitmap(atlas,PixelFormats.Pbgra32,null,0);
                var pixels=new byte[width*height*4]; rgba.CopyPixels(pixels,width*4,0);
                bool transparent=false;
                for(int i=3;i<pixels.Length;i+=4) if(pixels[i]==0) {transparent=true;break;}
                if(!transparent) throw new InvalidDataException("Missing transparency");
                var frames=new BitmapSource[count];
                for(int i=0;i<count;i++) {
                    var data=new byte[240*176*4];
                    for(int y=0;y<176;y++) for(int x=0;x<240;x++) {
                        int from=(((i/columns)*176+y)*width+(i%columns)*240+x)*4;
                        Buffer.BlockCopy(pixels,from,data,(y*240+(flip?239-x:x))*4,4);
                    }
                    var frame=BitmapSource.Create(240,176,96,96,PixelFormats.Pbgra32,null,data,240*4);
                    frame.Freeze(); frames[i]=frame;
                }
                return frames;
            }
        }
        internal static CustomPet Load(byte[] archive) {
            if(archive.Length==0||archive.Length>MaxZip) throw new InvalidDataException("Invalid archive size");
            var template=Template("boncuk-portable.json");
            var animations=Obj(template["animations"]);
            var paths=animations.ToDictionary(p=>(string)Obj(p.Value)["path"],p=>p.Key,StringComparer.Ordinal);
            var files=new Dictionary<string,byte[]>(StringComparer.Ordinal);
            var seen=new HashSet<string>(StringComparer.Ordinal); int total=0;
            using(var input=new MemoryStream(archive,false))
            using(var zip=new ZipArchive(input,ZipArchiveMode.Read)) {
                if(zip.Entries.Count>paths.Count+6) throw new InvalidDataException("Too many ZIP entries");
                foreach(var entry in zip.Entries) {
                    string name=entry.FullName;
                    if(!seen.Add(name)) throw new InvalidDataException("Duplicate ZIP entry");
                    if(name=="sheets/"||name=="extensions/") {
                        if(entry.Length!=0) throw new InvalidDataException("Invalid directory entry");
                        continue;
                    }
                    bool image=paths.ContainsKey(name);
                    if(!image&&name!="runtime.json"&&name!="behavior.json"&&name!="boncuk-portable.json"&&name!="boncuk-provenance.json")
                        throw new InvalidDataException("Unexpected ZIP entry");
                    int limit=image?MaxImage:MaxJson;
                    if(entry.Length<=0||entry.Length>limit||total+entry.Length>MaxZip) throw new InvalidDataException("ZIP expansion limit");
                    using(var member=entry.Open()) {
                        var raw=Bounded(member,limit);
                        if(raw.Length!=entry.Length) throw new InvalidDataException("ZIP length mismatch");
                        total+=raw.Length;
                        if(name!="boncuk-provenance.json") files.Add(name,raw);
                    }
                }
            }
            if(files.Count!=paths.Count+3||!paths.Keys.All(files.ContainsKey)||!files.ContainsKey("runtime.json")||
                !files.ContainsKey("behavior.json")||!files.ContainsKey("boncuk-portable.json")) throw new InvalidDataException("Missing package content");
            if(!Equal(Parse(files["runtime.json"]),Template("runtime.json"))||!Equal(Parse(files["behavior.json"]),Template("behavior.json")))
                throw new InvalidDataException("Invalid core contract");
            var supplied=Parse(files["boncuk-portable.json"]); var hashes=Obj(supplied["sheet_sha256"]);
            if(hashes.Count!=paths.Count||!paths.Keys.All(hashes.ContainsKey)) throw new InvalidDataException("Invalid hash inventory");
            foreach(string path in paths.Keys) if(!String.Equals(hashes[path] as string,Hash(files[path]),StringComparison.Ordinal))
                throw new InvalidDataException("Atlas hash mismatch");
            template["sheet_sha256"]=hashes;
            if(!Equal(template,supplied)) throw new InvalidDataException("Invalid portable contract");
            var clips=new Dictionary<string,BitmapSource[]>();
            foreach(var pair in paths) {
                var frames=Obj(animations[pair.Value])["frames"] as IList;
                if(frames==null) throw new InvalidDataException("Invalid frame contract");
                // WPF mirrors the visual tree when facing left. Preflip the
                // supplied left clip so the final visual is exactly its art.
                clips.Add(pair.Value,Decode(files[pair.Key],frames.Count,pair.Value=="walk-left"));
            }
            return new CustomPet(clips,Hash(archive));
        }
        private static byte[] ReadArchive(string path) {
            using(var stream=File.Open(path,FileMode.Open,FileAccess.Read,FileShare.Read)) return Bounded(stream,MaxZip);
        }
        private static void EnsureRoot() {
            Directory.CreateDirectory(Root);
            if((File.GetAttributes(Root)&FileAttributes.ReparsePoint)!=0) throw new InvalidDataException("Invalid library root");
        }
        private static CustomPet Stored(string identity) {
            if(!IsId(identity)) throw new InvalidDataException("Invalid character identity");
            string path=Path.Combine(Root,identity+".zip");
            if((File.GetAttributes(path)&FileAttributes.ReparsePoint)!=0) throw new InvalidDataException("Invalid stored path");
            var pet=Load(ReadArchive(path));
            if(pet.Identity!=identity) throw new InvalidDataException("Stored package integrity mismatch");
            return pet;
        }
        internal static string Import(string path) {
            var bytes=ReadArchive(path); var pet=Load(bytes);
            EnsureRoot(); string target=Path.Combine(Root,pet.Identity+".zip");
            if(!File.Exists(target)) {
                string temp=Path.Combine(Root,Guid.NewGuid().ToString("N")+".tmp");
                try {
                    using(var f=new FileStream(temp,FileMode.CreateNew,FileAccess.Write,FileShare.None)) {
                        f.Write(bytes,0,bytes.Length); f.Flush(true);
                    }
                    File.Move(temp,target);
                } finally { if(File.Exists(temp)) File.Delete(temp); }
            }
            Stored(pet.Identity); return pet.Identity;
        }
        internal static string[] Installed() {
            if(!Directory.Exists(Root)) return new string[0];
            EnsureRoot();
            return Directory.GetFiles(Root,"*.zip").Select(Path.GetFileNameWithoutExtension).Where(IsId).OrderBy(x=>x).ToArray();
        }
        internal static void Select(string id) {
            EnsureRoot();
            if(id!="boncuk") Stored(id);
            string temp=Path.Combine(Root,Guid.NewGuid().ToString("N")+".tmp");
            try {
                File.WriteAllText(temp,id,Encoding.ASCII);
                if(File.Exists(Selection)) File.Replace(temp,Selection,null); else File.Move(temp,Selection);
            } finally { if(File.Exists(temp)) File.Delete(temp); }
        }
        internal static CustomPet Current() {
            try {
                if(!Directory.Exists(Root)) return null;
                EnsureRoot();
                if(!File.Exists(Selection)||new FileInfo(Selection).Length>64||
                    (File.GetAttributes(Selection)&FileAttributes.ReparsePoint)!=0) return null;
                string id=File.ReadAllText(Selection);
                return IsId(id)?Stored(id):null;
            } catch(Exception) { return null; }
        }
        internal static int ValidateFile(string path) {
            try {
                var pet=Load(ReadArchive(path));
                return pet.Clips.Count==9&&pet.Clips["walk-right"].Length==24&&
                    pet.Clips.Values.SelectMany(x=>x).Count()==110&&
                    pet.Clips.Values.SelectMany(x=>x).All(x=>x.IsFrozen&&x.Format==PixelFormats.Pbgra32)?0:1;
            } catch(Exception) { return 1; }
        }
    }
}
