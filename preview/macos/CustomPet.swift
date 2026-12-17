import Foundation
import AppKit
import ImageIO
import CryptoKit

private let maxArchive=32*1024*1024, maxJSON=128*1024, maxImage=4*1024*1024
private func need(_ ok: Bool) throws { if !ok { throw CocoaError(.fileReadCorruptFile) } }
private func hash(_ data:Data)->String { SHA256.hash(data:data).map{String(format:"%02x",$0)}.joined() }
private func json(_ data:Data)throws->[String:Any]{
    guard let obj=try JSONSerialization.jsonObject(with:data) as? [String:Any] else{throw CocoaError(.fileReadCorruptFile)}
    return obj
}
private func canonical(_ obj:[String:Any])throws->Data { try JSONSerialization.data(withJSONObject:obj,options:[.sortedKeys]) }
private func bounded(_ url:URL,_ limit:Int)throws->Data{
    let v=try url.resourceValues(forKeys:[.isRegularFileKey,.isSymbolicLinkKey,.fileSizeKey])
    try need(v.isRegularFile==true && v.isSymbolicLink != true && (v.fileSize ?? 0)>0 && (v.fileSize ?? Int.max)<=limit)
    let f=try FileHandle(forReadingFrom:url);defer{try? f.close()}
    var data=Data()
    while let b=try f.read(upToCount:65536), !b.isEmpty {
        try need(data.count+b.count<=limit);data.append(b)
    }
    try need(data.count==v.fileSize);return data
}
private func unpack(_ data:Data,_ allowed:Set<String>)throws->[String:Data]{
    let b=[UInt8](data),n=b.count
    func u16(_ p:Int)->Int { Int(b[p])|Int(b[p+1])<<8 }
    func u32(_ p:Int)->Int { u16(p)|u16(p+2)<<16 }
    func name(_ p:Int,_ count:Int)throws->String{
        guard let s=String(bytes:b[p..<p+count],encoding:.utf8) else{throw CocoaError(.fileReadCorruptFile)}
        return s
    }
    try need(n>=22 && n<=maxArchive)
    var end = -1
    for p in stride(from:n-22,through:max(0,n-65557),by:-1) {
        if u32(p)==0x06054b50 && p+22+u16(p+20)==n {end=p;break}
    }
    try need(end>=0)
    try need(u16(end+4)==0 && u16(end+6)==0 && u16(end+8)==u16(end+10))
    let count=u16(end+10),start=u32(end+16)
    try need(count<=allowed.count+3 && start+u32(end+12)==end)
    var p=start,total=0,files=[String:Data](),seen=Set<String>(),ranges=[Range<Int>]()
    for _ in 0..<count{
        try need(p+46<=end && u32(p)==0x02014b50)
        let flags=u16(p+8),method=u16(p+10),crc=u32(p+16),packed=u32(p+20),size=u32(p+24)
        let nl=u16(p+28),extra=u16(p+30),comment=u16(p+32),disk=u16(p+34),attrs=u32(p+38),off=u32(p+42)
        try need(p+46+nl+extra+comment<=end && disk==0 && flags & ~0x080e == 0 && (method==0 || method==8))
        let key=try name(p+46,nl);p+=46+nl+extra+comment
        let dir=key=="sheets/" || key=="extensions/",optional=key=="boncuk-provenance.json"
        try need(seen.insert(key).inserted && (allowed.contains(key)||dir||optional))
        let kind=(attrs>>16)&0xf000
        try need(kind==0 || kind==(dir ? 0x4000:0x8000))
        try need(size<=(key.hasSuffix(".png") ? maxImage:maxJSON) && total+size<=maxArchive && (dir ? size==0:size>0))
        try need(off+30<=start && u32(off)==0x04034b50 && u16(off+6)==flags && u16(off+8)==method)
        let ln=u16(off+26),le=u16(off+28),pos=off+30+ln+le
        try need(pos<=start && pos+packed<=start)
        try need(try name(off+30,ln)==key)
        let range=off..<pos+packed
        try need(!ranges.contains(where:{$0.overlaps(range)}));ranges.append(range);total+=size
        if dir{continue}
        let raw=Data(b[pos..<pos+packed]);var output=Data(count:size)
        if method==0{try need(packed==size);output=raw}
        else{
            let status=output.withUnsafeMutableBytes { dst in
                raw.withUnsafeBytes { src in
                    boncuk_inflate(src.bindMemory(to:UInt8.self).baseAddress,packed,dst.bindMemory(to:UInt8.self).baseAddress,size)
                }
            }
            try need(status==0)
        }
        let actual=output.withUnsafeBytes{boncuk_crc($0.bindMemory(to:UInt8.self).baseAddress,size)}
        try need(Int(actual)==crc)
        if !optional{files[key]=output}
    }
    try need(p==end && Set(files.keys)==allowed)
    return files
}
private func atlas(_ raw:Data,_ width:Int,_ height:Int)throws->CGImage{
    let b=[UInt8](raw)
    func be(_ p:Int)->Int{Int(b[p])<<24|Int(b[p+1])<<16|Int(b[p+2])<<8|Int(b[p+3])}
    try need(b.count>=33 && be(0)==0x89504e47 && be(4)==0x0d0a1a0a && be(8)==13 &&
        be(12)==0x49484452 && be(16)==width && be(20)==height && b[24]==8 && b[25]==6)
    var p=8,end=false
    while p+12<=b.count{
        let size=be(p),type=String(bytes:b[p+4..<p+8],encoding:.ascii) ?? ""
        try need(size<=b.count-p-12 && ["IHDR","IDAT","IEND","sRGB","gAMA","cHRM","pHYs"].contains(type))
        p+=size+12
        if type=="IEND"{end=size==0 && p==b.count;break}
    }
    try need(end)
    guard let source=CGImageSourceCreateWithData(raw as CFData,nil),CGImageSourceGetCount(source)==1,
          let image=CGImageSourceCreateImageAtIndex(source,0,[kCGImageSourceShouldCacheImmediately:true] as CFDictionary),
          image.width==width,image.height==height,
          let ctx=CGContext(data:nil,width:width,height:height,bitsPerComponent:8,bytesPerRow:width*4,
                            space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)
    else{throw CocoaError(.fileReadCorruptFile)}
    ctx.draw(image,in:CGRect(x:0,y:0,width:width,height:height))
    guard let pixels=ctx.data?.assumingMemoryBound(to:UInt8.self) else{throw CocoaError(.fileReadCorruptFile)}
    try need((0..<width*height).contains(where:{pixels[$0*4+3]==0}))
    return image
}
struct CustomCharacter {
    let id:String
    let images:[String:CGImage]
}
final class PetLibrary{
    let root:URL,bundle:URL
    let fm=FileManager.default
    init(_ bundle:URL,root:URL?=nil){
        self.bundle=bundle
        self.root=root ?? fm.urls(for:.applicationSupportDirectory,in:.userDomainMask)[0].appendingPathComponent("Boncuk/characters")
    }
    func ensure()throws{
        try fm.createDirectory(at:root,withIntermediateDirectories:true,attributes:[.posixPermissions:0o700])
        let v=try root.resourceValues(forKeys:[.isDirectoryKey,.isSymbolicLinkKey])
        try need(v.isDirectory==true && v.isSymbolicLink != true)
    }
    func isID(_ id:String)->Bool{id.count==64 && id.utf8.allSatisfy{(48...57).contains($0)||(97...102).contains($0)}}
    func load(_ raw:Data)throws->CustomCharacter{
        func trusted(_ name:String)throws->[String:Any]{try json(bounded(bundle.appendingPathComponent("contract/"+name),maxJSON))}
        var contract=try trusted("boncuk-portable.json")
        guard let clips=contract["animations"] as? [String:[String:Any]] else{throw CocoaError(.fileReadCorruptFile)}
        let paths=try clips.values.map{c->String in guard let p=c["path"] as? String else{throw CocoaError(.fileReadCorruptFile)};return p}
        let files=try unpack(raw,Set(paths+["runtime.json","behavior.json","boncuk-portable.json"]))
        for name in ["runtime.json","behavior.json"]{
            try need(try canonical(json(files[name]!))==canonical(trusted(name)))
        }
        contract["sheet_sha256"]=Dictionary(uniqueKeysWithValues:paths.map{($0,hash(files[$0]!))})
        try need(try canonical(contract)==canonical(json(files["boncuk-portable.json"]!)))
        var images=[String:CGImage]()
        for (name,clip) in clips{
            guard let frames=clip["frames"] as? [[String:Any]],let path=clip["path"] as? String else{throw CocoaError(.fileReadCorruptFile)}
            let columns=min(6,frames.count)
            let image=try atlas(files[path]!,columns*240,((frames.count+columns-1)/columns)*176)
            for (i,frame) in frames.enumerated(){
                guard let r=frame["rect"] as? [Int],r.count==4,
                      let cropped=image.cropping(to:CGRect(x:r[0],y:r[1],width:240,height:176)) else{throw CocoaError(.fileReadCorruptFile)}
                images[String(format:"frames/%@-%02d.png",name,i)]=cropped
            }
        }
        try need(images.count==110);return CustomCharacter(id:hash(raw),images:images)
    }
    func stored(_ id:String)throws->CustomCharacter{
        try need(isID(id));try ensure()
        let pet=try load(bounded(root.appendingPathComponent(id+".zip"),maxArchive))
        try need(pet.id==id);return pet
    }
    func importFile(_ file:URL)throws->String{
        let raw=try bounded(file,maxArchive),pet=try load(raw);try ensure()
        let target=root.appendingPathComponent(pet.id+".zip")
        if !fm.fileExists(atPath:target.path){try raw.write(to:target,options:.atomic)}
        _=try stored(pet.id);return pet.id
    }
    func list()throws->[String]{
        try ensure()
        return try fm.contentsOfDirectory(at:root,includingPropertiesForKeys:[.isRegularFileKey,.isSymbolicLinkKey]).compactMap{url in
            let id=url.deletingPathExtension().lastPathComponent
            guard url.pathExtension=="zip",isID(id),
                  let v=try? url.resourceValues(forKeys:[.isRegularFileKey,.isSymbolicLinkKey]),
                  v.isRegularFile==true,v.isSymbolicLink != true else{return nil}
            return id
        }.sorted()
    }
    func select(_ id:String)throws{
        try ensure();if id != "boncuk"{_=try stored(id)}
        try Data(id.utf8).write(to:root.appendingPathComponent("selected.txt"),options:.atomic)
    }
    func current()->CustomCharacter?{
        guard let raw=try? bounded(root.appendingPathComponent("selected.txt"),64),
              let id=String(data:raw,encoding:.utf8),isID(id) else{return nil}
        return try? stored(id)
    }
}
