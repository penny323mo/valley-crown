#!/usr/bin/env python3
"""Opt-in private, lossless physical CTEX aliasing (Godot 4.6.3 PCK v3).
All names/remaps/raw paths and content bytes remain independent logically.
Never edits original pack, source assets, exports, release, or web loader.
Explicit new path only; requires original exact SHA. No public deploy.
"""
from __future__ import annotations
import argparse,hashlib,json,os,re,struct,tempfile
from pathlib import Path
from collections import defaultdict
def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load_index(p):
 with p.open('rb') as f:
  h=f.read(112)
  m,v,ma,mi,pa,flags,base,di=struct.unpack_from('<4s5I2Q',h)
  if len(h)!=112 or (m,v,ma,mi,pa,flags,base)!=(b'GDPC',3,4,6,3,2,112) or any(h[40:]) or di<base or di%16 or di+4>p.stat().st_size:
   raise ValueError('unsupported pack format/header/flags')
  f.seek(di);cnt,=struct.unpack('<I',f.read(4));entries=[]
  if cnt<1 or cnt>100000:raise ValueError('directory count outside bound')
  for i in range(cnt):
   n,=struct.unpack('<I',f.read(4))
   if n<1 or n>4096 or n%4:raise ValueError('invalid path length')
   pathraw=f.read(n);name=pathraw.rstrip(b'\0').decode('utf8')
   unpadded=pathraw.rstrip(b'\0')
   if len(pathraw)!=n or not unpadded or len(unpadded)+(-len(unpadded)%4)!=n or any(ord(c)<32 or ord(c)==127 for c in name) or '\\' in name or ':' in name or any(x in ('','.','..') for x in name.split('/')):
    raise ValueError('noncanonical relative pack path')
   o,s,md,fl=struct.unpack('<QQ16sI',f.read(36))
   if fl or o%16 or s<=0 or s>64*1024*1024 or base+o+s>di:raise ValueError('unsupported encrypted/patch/sparse/unaligned entry')
   entries.append({'name':name,'pathraw':pathraw,'offset':o,'size':s,'md5':md,'flags':fl})
  if f.read():raise ValueError('unexpected directory suffix')
  if len({x['name'] for x in entries})!=cnt:raise ValueError('duplicate path')
  return h,base,di,entries
def manifest(p,base,entries):
 out={}
 with p.open('rb') as f:
  for r in entries:
   f.seek(base+r['offset']); b=f.read(r['size'])
   if len(b)!=r['size'] or hashlib.md5(b).digest()!=r['md5']:raise ValueError('native entry digest mismatch '+r['name'])
   out[r['name']]=[r['size'],hashlib.sha256(b).hexdigest(),r['md5'].hex(),r['flags']]
 return out
def aligned(n):return (n+15)//16*16
def padding(f):f.write(bytes(aligned(f.tell())-f.tell()))
def repack(old,new,expected_sha):
 original_sha=digest(old)
 if original_sha!=expected_sha:raise ValueError('source pack SHA mismatch')
 h,base,di,rows=load_index(old);content=manifest(old,base,rows)
 # Confirm original physical region has no hidden payload or overlap.
 ordered=sorted(rows,key=lambda r:r['offset'])
 with old.open('rb') as f:
  pos=base
  for r in ordered:
   at=base+r['offset']
   if at<pos:raise ValueError('original overlap not supported')
   f.seek(pos)
   if any(f.read(at-pos)):raise ValueError('nonzero unknown inter-entry data')
   pos=at+r['size']
  f.seek(pos)
  if any(f.read(di-pos)):raise ValueError('nonzero unknown directory padding')
 # Keep all directory paths and per-path sizes/digests/flags; only share
 # physical offset of two actual byte-identical .ctex imported textures.
 aliases={};map_out={};stats=[]
 with old.open('rb') as fi,new.open('r+b') as fo:
  fo.write(h)
  for r in ordered:
   name=r['name'];size=r['size'];key=(size,content[name][1])
   fi.seek(base+r['offset']);data=fi.read(size)
   if name.startswith('.godot/imported/') and name.endswith('.ctex') and key in aliases:
    leader=aliases[key]
    fi.seek(base+leader['old']);leaderdata=fi.read(size)
    if leaderdata!=data:raise ValueError('second actual byte comparison mismatch')
    newoff=leader['new'];stats.append({'path':name,'leader':leader['name'],'bytes':size,'sha256':key[1]})
   else:
    padding(fo);newoff=fo.tell()-base;fo.write(data)
    if name.startswith('.godot/imported/') and name.endswith('.ctex'):aliases[key]={'name':name,'old':r['offset'],'new':newoff}
   map_out[name]=newoff
  padding(fo);new_di=fo.tell()
  fo.seek(32);fo.write(struct.pack('<Q',new_di));fo.seek(new_di)
  fo.write(struct.pack('<I',len(rows)))
  for r in rows:
   p=r['pathraw'];fo.write(struct.pack('<I',len(p)));fo.write(p);fo.write(struct.pack('<QQ16sI',map_out[r['name']],r['size'],r['md5'],r['flags']))
 # Exact full logical content proof after writing. No trust in directory only.
 nh,nb,nd,nrows=load_index(new);final=manifest(new,nb,nrows)
 if final!=content or [r['pathraw'] for r in rows]!=[r['pathraw'] for r in nrows] or nh[:32]+nh[40:]!=h[:32]+h[40:] or digest(old)!=original_sha:raise ValueError('lossless logical member equivalence failed')
 # Verify every derived shared physical offset is exactly a declared CTEX alias;
 # no unintentional intersections or overlapping different-length entries.
 physical=defaultdict(list)
 for r in nrows:physical[(r['offset'],r['size'])].append(r['name'])
 expected_aliases={frozenset((r['path'],r['leader'])) for r in stats};actual_aliases=set()
 old_offsets={r['name']:r['offset'] for r in rows}
 for names in physical.values():
  if len(names)<2:continue
  if not all(x.startswith('.godot/imported/') and x.endswith('.ctex') and final[x]==final[names[0]] for x in names):raise ValueError('nonidentical or non-imported physical alias')
  leader=min(names,key=lambda x:old_offsets[x]);actual_aliases.update(frozenset((x,leader)) for x in names if x!=leader)
 if actual_aliases!=expected_aliases:raise ValueError('physical alias groups differ')
 regions=sorted(physical)
 if any(o+n>next_o for (o,n),(next_o,_) in zip(regions,regions[1:])):raise ValueError('unexpected physical overlap')
 if new.stat().st_size>=old.stat().st_size:raise ValueError('no positive saving')
 d={'status':'LOSSLESS_MEMBER_EQUIVALENCE_PASS_ENGINE_NOT_RUN','original':{'bytes':old.stat().st_size,'sha256':original_sha},'derived':{'bytes':new.stat().st_size,'sha256':digest(new)},'saved_bytes':old.stat().st_size-new.stat().st_size,'all_logical_paths_same':True,'all_member_sha256_md5_size_flags_same':True,'logical_content_manifest_sha256':hashlib.sha256(json.dumps(final,sort_keys=True).encode()).hexdigest(),'aliased_only_ctex':stats,'no_raw_pin_or_name_removed':True,'source_original_unchanged':True,'actual_browser':False,'actual_phone':False,'public':False,'official_export_stays_separate':True}
 return d
def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('original',type=Path);ap.add_argument('new',type=Path);ap.add_argument('receipt',type=Path)
 ap.add_argument('--expected-original-sha256',required=True);a=ap.parse_args()
 # Never rewrite any input or existing path, including dangling symlinks.
 if not a.original.is_file() or os.path.lexists(a.new) or os.path.lexists(a.receipt):
  raise ValueError('regular source and two fresh output names required')
 old,new,receipt=a.original.resolve(),a.new.resolve(),a.receipt.resolve()
 if old==new or receipt in (old,new) or old.parent in new.parents or old.parent in receipt.parents or not new.parent.is_dir() or not receipt.parent.is_dir():
  raise ValueError('distinct pre-existing non-source output directories required')
 if not re.fullmatch('[0-9a-f]{64}',a.expected_original_sha256):raise ValueError('exact lowercase original SHA-256 required')
 # Build under private pending names. Publish only after complete validation;
 # O_EXCL-like hard links refuse existing destinations (same FS as each temp).
 pending_pack=None;pending_receipt=None;linked_pack=False
 try:
  with tempfile.NamedTemporaryFile(prefix='.private-ctex-',suffix='.pending',dir=new.parent,delete=False) as f:
   pending_pack=Path(f.name)
  d=repack(old,pending_pack,a.expected_original_sha256)
  with tempfile.NamedTemporaryFile(prefix='.private-ctex-',suffix='.pending',dir=receipt.parent,delete=False) as f:
   pending_receipt=Path(f.name)
   f.write((json.dumps(d,indent=2)+'\n').encode('utf8'))
  os.link(pending_pack,new);linked_pack=True
  try:os.link(pending_receipt,receipt)
  except BaseException:
   if linked_pack and new.is_file() and os.path.samefile(new,pending_pack):new.unlink()
   raise
  print(json.dumps({k:v for k,v in d.items() if k!='aliased_only_ctex'}))
 finally:
  if pending_pack is not None:pending_pack.unlink(missing_ok=True)
  if pending_receipt is not None:pending_receipt.unlink(missing_ok=True)
if __name__=='__main__':main()
