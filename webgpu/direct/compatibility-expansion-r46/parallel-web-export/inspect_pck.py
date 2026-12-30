#!/usr/bin/env python3
"""Read exact Godot4.6.3 unencrypted standalone PCK v3 directory and selected bytes.
No execution/extraction. Unsupported flags/version/path/shape fail closed.
"""
import hashlib,json,re,struct
from pathlib import Path,PurePosixPath
class PackError(ValueError):pass

def exact(f,n):
 b=f.read(n)
 if len(b)!=n:raise PackError('truncated PCK')
 return b

def uint(f):return struct.unpack('<I',exact(f,4))[0]

def safe_name(s):
 if not s or s.startswith('/') or '\\' in s or ':' in s or '\x00' in s or any(x in ('','.','..') for x in s.split('/')):raise PackError('unexpected PCK path')
 return s

class Pack:
 def __init__(self,path):
  self.path=Path(path);self.size=self.path.stat().st_size;self.entries={}
  with self.path.open('rb') as f:
   magic,version,major,minor,patch,flags,base,directory=struct.unpack('<4s5I2Q',exact(f,40))
   if (magic,version,major,minor,patch,flags)!=(b'GDPC',3,4,6,3,2) or not 40<=base<directory<self.size:raise PackError('unsupported standalone Godot PCK format/version/flags')
   self.header={'pack_format':version,'engine':[major,minor,patch],'flags':flags,'base':base,'directory_offset':directory}
   f.seek(directory);count=uint(f)
   if not 1<=count<=50000:raise PackError('unexpected file count')
   for i in range(count):
    length=uint(f)
    if length<4 or length>8192 or length%4:raise PackError('unexpected padded name length')
    raw=exact(f,length);name=safe_name(raw.rstrip(b'\0').decode('utf-8','strict'))
    if name in self.entries:raise PackError('duplicate PCK path')
    rel,size,md5,entry_flags=struct.unpack('<QQ16sI',exact(f,36));absolute=base+rel
    if entry_flags!=0 or not base<=absolute<=directory or size>directory-absolute:raise PackError('unsupported entry flags or extent')
    self.entries[name]={'offset':absolute,'bytes':size,'md5':md5.hex()}
   self.header['entry_count']=count
 def read(self,name,max_bytes=32*1024*1024):
  name=safe_name(name)
  if name not in self.entries:raise PackError('required PCK entry missing: '+name)
  r=self.entries[name]
  if r['bytes']>max_bytes:raise PackError('entry unexpectedly large: '+name)
  with self.path.open('rb') as f:f.seek(r['offset']);b=exact(f,r['bytes'])
  if hashlib.md5(b).hexdigest()!=r['md5']:raise PackError('entry MD5 mismatch: '+name)
  return b
 def remap(self,name):
  raw=self.read(name+'.remap',8192).decode('utf-8','strict')
  values=re.findall(r'^path="res://([^"\r\n]+)"$',raw,re.M)
  if len(values)!=1:raise PackError('missing or ambiguous remap: '+name)
  return safe_name(values[0])

def project_config(data):
 """Godot ECFG key/value framing. Read exact string variants only."""
 import io
 f=io.BytesIO(data)
 if exact(f,4)!=b'ECFG':raise PackError('unexpected project.binary')
 count=uint(f);values={}
 if not 1<=count<=1000:raise PackError('unexpected project key count')
 for i in range(count):
  n=uint(f)
  if not 1<=n<=4096:raise PackError('bad project key')
  k=exact(f,n).decode('utf-8','strict')
  if k in values:raise PackError('duplicate project key')
  size=uint(f)
  if not 4<=size<=4*1024*1024:raise PackError('bad project value extent')
  v=exact(f,size)
  if struct.unpack_from('<I',v)[0]==4:
   if len(v)<8:raise PackError('bad project string')
   n=struct.unpack_from('<I',v,4)[0]
   if n>len(v)-8 or any(v[8+n:]):raise PackError('bad project string padding')
   values[k]=v[8:8+n].decode('utf-8','strict')
  else:values[k]=None
 if f.read(1):raise PackError('unexpected trailing project data')
 return values

def sha(b):return hashlib.sha256(b).hexdigest()

def inspect_parallel(path,main_scene,layout_sha,script_names):
 p=Pack(path);project=p.read('project.binary',2*1024*1024);cfg=project_config(project)
 if cfg.get('application/run/main_scene')!=main_scene:raise PackError('actual packed main scene mismatch')
 if cfg.get('rendering/renderer/rendering_method')!='gl_compatibility' or cfg.get('rendering/renderer/rendering_method.mobile')!='gl_compatibility':raise PackError('actual packed render method mismatch')
 layout=p.read('candidate-layout.json',16*1024*1024)
 if sha(layout)!=layout_sha:raise PackError('actual packed geometry manifest SHA mismatch')
 scene=main_scene.removeprefix('res://');packed=p.remap(scene);scene_data=p.read(packed,2*1024*1024)
 if not scene_data.startswith(b'RSRC') or b'res://frontier_r46_parallel_fronts_view.gd' not in scene_data:raise PackError('packed scene script reference mismatch')
 scripts={}
 for name in script_names:
  compiled=p.remap(name);payload=p.read(compiled,8*1024*1024)
  if not compiled.endswith('.gdc') or not payload.startswith(b'GDSC'):raise PackError('packed compiled script absent '+name)
  scripts[name]={'remap':compiled,'bytes':len(payload),'sha256':sha(payload)}
 for name in p.entries:
  if 'frontier_r46_parallel_ground_preview' in name or 'proof_parallel_route_native' in name:raise PackError('unqualified housing/proof resource present in fresh-only pilot')
 return {'schema':'vc-r46-packed-resource-proof/1',**p.header,'project_binary_sha256':sha(project),'main_scene':cfg['application/run/main_scene'],'renderer':cfg['rendering/renderer/rendering_method'],'geometry_manifest':{'path':'res://candidate-layout.json','bytes':len(layout),'sha256':sha(layout)},'packed_scene':{'path':packed,'bytes':len(scene_data),'sha256':sha(scene_data)},'compiled_scripts':scripts,'no_housing_override_or_proof_script':True}
