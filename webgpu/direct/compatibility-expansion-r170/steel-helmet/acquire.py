import struct,subprocess,hashlib,binascii,io,json
from pathlib import Path
from PIL import Image
b=Path('tail.bin').read_bytes(); e=b.rfind(b'PK\x05\x06'); _,_,_,_,n,size,off,_=struct.unpack_from('<4s4H2LH',b,e); assert n==11; total=8138907; p=off-(total-len(b)); wanted=['Color','NormalGL','Roughness','Metalness']; rows=[]
for _ in range(n):
 x=struct.unpack_from('<4s6H3L5H2L',b,p); _,_,_,_,method,_,_,crc,cs,us,fn,ex,cm,_,_,_,loc=x; name=b[p+46:p+46+fn].decode(); p+=46+fn+ex+cm
 if not any(name.endswith('_'+k+'.jpg') for k in wanted):continue
 assert method==0 and cs==us
 end=loc+30+fn+256+cs-1
 dest=Path(name+'.range')
 subprocess.run(['curl','-L','-sS','--max-time','90','--max-filesize',str(cs+4096),'--range',f'{loc}-{end}','https://ambientcg.com/get?file=Metal053A_2K-JPG.zip','-D',name+'.headers','-o',str(dest)],check=True)
 h=Path(name+'.headers').read_text().lower(); assert f'content-range: bytes {loc}-{end}/{total}' in h
 raw=dest.read_bytes(); s=struct.unpack_from('<4s5H3L2H',raw); assert s[0]==b'PK\x03\x04'; f,x=s[-2:]; assert raw[30:30+f].decode()==name
 raw=raw[30+f+x:30+f+x+cs]; assert len(raw)==us and binascii.crc32(raw)==crc
 im=Image.open(io.BytesIO(raw)); im.load(); assert im.size==(2048,2048)
 Path(name).write_bytes(raw); dest.unlink()
 rows.append(dict(name=name,bytes=us,crc32=f'{crc:08x}',sha256=hashlib.sha256(raw).hexdigest(),dimensions=im.size,mode=im.mode,original_archive_offset=loc))
 print(rows[-1],flush=True)
Path('official-original-files.json').write_text(json.dumps(rows,indent=2)+'\n')
