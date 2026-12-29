import argparse,urllib.request,struct,zlib,hashlib,pathlib
a=argparse.ArgumentParser();a.add_argument("output",type=pathlib.Path);a=a.parse_args()
URL='https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_export_templates.tpz'
EXPECTED='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
NAME='templates/web_nothreads_release.zip'
with urllib.request.urlopen(urllib.request.Request(URL,method='HEAD'),timeout=30) as h:
    size=int(h.headers['Content-Length']);assert size==1255918323
    asset=h.geturl()
def ranged(start,end,cap):
    assert 0<=start<=end<size and end-start+1<=cap
    req=urllib.request.Request(asset,headers={'Range':f'bytes={start}-{end}','Accept-Encoding':'identity'})
    with urllib.request.urlopen(req,timeout=40) as q:
        assert q.status==206,(q.status,'full archive refused')
        assert q.headers.get('Content-Range')==f'bytes {start}-{end}/{size}',q.headers.get('Content-Range')
        content=q.read(end-start+2)
        assert len(content)==end-start+1
        return content
tail_start=size-65557;tail=ranged(tail_start,size-1,65557);idx=tail.rfind(b'PK\x05\x06');assert idx>=0
sig,disk,cdisk,nlocal,total,csize,coff,comment=struct.unpack_from('<4s4H2IH',tail,idx)
assert disk==cdisk==0 and total==nlocal and 0<csize<2*1024*1024 and coff+csize<=size
cd=ranged(coff,coff+csize-1,2*1024*1024)
i=0;row=None
for _ in range(total):
    sig,ver,need,flags,method,mt,md,crc,comp,plain,fn,ex,cl,ds,attrs,ext,offset=struct.unpack_from('<4s6H3I5H2I',cd,i)
    assert sig==b'PK\x01\x02'
    name=cd[i+46:i+46+fn].decode()
    if name==NAME:row=(method,flags,crc,comp,plain,offset);break
    i+=46+fn+ex+cl
assert row,'Pinned member missing'
method,flags,crc,comp,plain,offset=row
assert method in (0,8) and not flags&1 and 0<comp<=80*1024*1024 and 0<plain<=80*1024*1024
hdr=ranged(offset,offset+29,30)
sig,ver,fl,m,mt,md,lc,lcomp,lplain,fn,ex=struct.unpack('<4s5H3I2H',hdr);assert sig==b'PK\x03\x04' and m==method
begin=offset+30+fn+ex
raw=ranged(begin,begin+comp-1,80*1024*1024)
data=zlib.decompress(raw,-15) if method==8 else raw
assert len(data)==plain and zlib.crc32(data)&0xffffffff==crc
actual=hashlib.sha256(data).hexdigest();assert actual==EXPECTED,actual
target=a.output;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(data)
print('exact pinned web_nothreads_release.zip',len(data),actual,'range bytes',len(tail)+len(cd)+30+comp)
