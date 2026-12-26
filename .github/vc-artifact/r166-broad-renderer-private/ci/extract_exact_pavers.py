"""Extract only the four known licensed bytes from exact official PCK; verify entire index+audit."""
import hashlib,json,struct,sys
from pathlib import Path
H=lambda b:hashlib.sha256(b).hexdigest()
p,a,out=map(Path,sys.argv[1:])
assert not out.exists()
assert p.stat().st_size==57857676
raw=p.read_bytes();assert H(raw)=='9cd1436d4b63163b54af58c458f0c0aec1f1c00857f0d85a0166d01f2987a9c5'
audit=a.read_bytes();assert H(audit)=='799675cea0eea9106087cc325b69608110c8b468ae6eff66d8af476fd50c453e'
expected=json.loads(audit)['entries'];assert raw[:4]==b'GDPC' and list(struct.unpack_from('<5I',raw,4))==[3,4,6,3,2]
base,index=struct.unpack_from('<QQ',raw,24);assert base==112 and base<=index<len(raw)
n,=struct.unpack_from('<I',raw,index);o=index+4;assert n==len(expected);seen=set();spans=[];selected={}
pins={'SOURCE-CREDITS.md':(978,'56bb14717cbf34299fe66b53b758b05f2621da3d9241e52342287bb3cf8c1f24'),'court_diff_512.res':(991636,'0f425834e3cd3daf6193e49ddf3ac2de3a400030e2ba6a08f5f644ac5d38bdc5'),'court_nor_gl_512.res':(1046047,'f60edfc0bc3b8126cca060b3daf64677427569b75019b203308f26614597c73f'),'court_arm_512.res':(745602,'aa92652a2b09f3714b42d195a51340bb9d69c104a88b77d5ab6c53d97b62df60')}
paths={'art/strongholds/forecourt/'+k:k for k in pins}
for _ in range(n):
 k,=struct.unpack_from('<I',raw,o);o+=4;assert k>0 and k%4==0
 tag=raw[o:o+k];o+=k;name=tag.rstrip(b'\0').decode();assert name and not Path(name).is_absolute() and '..' not in Path(name).parts and '\\' not in name and name not in seen and tag==name.encode()+bytes(k-len(name.encode()))
 off,z=struct.unpack_from('<QQ',raw,o);o+=16;md=raw[o:o+16];o+=16;flags,=struct.unpack_from('<I',raw,o);o+=4
 start=base+off;end=start+z;assert flags==0 and base<=start<=end<=index
 data=memoryview(raw)[start:end];digest=H(data);assert hashlib.md5(data).digest()==md and expected[name]=={'bytes':z,'sha256':digest}
 seen.add(name);spans.append((start,end,name))
 if name in paths:
  filename=paths[name];assert (z,digest)==pins[filename];selected[filename]=bytes(data)
assert o==len(raw) and seen==set(expected) and set(selected)==set(pins)
spans.sort();assert all(a[1]<=b[0] for a,b in zip(spans,spans[1:]))
out.mkdir(parents=True)
for name,data in selected.items():(out/name).write_bytes(data)
print(json.dumps({'scope':'actual official unchanged PCK exact source and four authorized resource bytes only','pck_sha256':H(raw),'pack_audit_sha256':H(audit),'exact_index_entries':len(seen),'paver_rows':{k:{'bytes':v[0],'sha256':v[1]} for k,v in pins.items()}},indent=2))
