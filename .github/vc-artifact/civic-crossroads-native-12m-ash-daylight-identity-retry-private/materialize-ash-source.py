#!/usr/bin/env python3
"""Prepare exact current Ash completed assets from two immutable private actual native artifacts.
No remote mutation, no hidden source, no public/playable admission."""
import sys,zipfile,hashlib,json,re
from pathlib import Path
A=Path(sys.argv[1]); B=Path(sys.argv[2]); O=Path(sys.argv[3])
H=lambda b:hashlib.sha256(b).hexdigest()
outer=[('aeb4269e88ecc2f02993db3d7d18e6daeae7939c4f0badd578eadb2bc2881e70',9935684,17925271266),('11b0d075ca0e079d8d41ab1f3aaf2b03c176494a6e2067161783465fc57b0d82',9957080,17925365657)]
audits=['853daffefe0f1dac11d87b43b05f29d480bc5e594d8445d390441c956b276c99','0c23859fd07118f28414536773e1e8dac1f9f1c67c95c722d95ecc174376efc2']
matrices=['7a99a9e8bf95a37bfbf823895fcbd4bbcf13e373d989109010087750885aa827','a49deaf82a3baca56f45ccc35be8fd1d6f4afa08e7eea5578303fc6e21a9edfb']
P={'barracks':([6,7],449900,'8900bbb3ef6810a0b7a28a5a10b4693b34a7c28d6adaa9f7d4b3f91db7d2e257',4566,4428,0,['da7883fc1d449d5398f4f1d4dda4d2ad92c90653a0ae4cf0de32ada766b65cfa','b098fda1a9dd87b4f24b53b6f4c06654dca7bdf61f0348a62e1998221a4f9548']),
'housing':([2,3],550536,'549e27bc5c35e9be56c14afe3db958fefd29d42dcd4f79f6d33eb606031db7bd',4667,4667,4,['77948b573a44b214a0dc932b549109b1ddfb60a653c718a20d933b2d6c123b96','9c703283c03fa170f33133761c653dcc76ec000e1671e2e4ce438d0cf0d39ef5']),
'town_center':([2,3],929940,'bce8372e808f7ff56e60843bc85970480c63d061c98331f144b5d23319367a81',5360,5360,0,['a6860350b3a0955b6d2d083d25012627517d1846235df35697999f9c63915957','f7b6f0f2b55c19c4b8b2f6d182c8e66893fac6c9d817f8c113ca428e22051a09']),
'market':([10,11],61944,'649626231289afba278fa57faef70509dfdd6fbe56ca29352e7be3b4965b0fb7',494,0,4,['c55a371ab8b4d089884385da79bb39c94a2d1ba2b6169c6b64c946430ec258b1','7af6cfa2e6dd4d1721bfeb9d9b0202cc94ca20044da4280aec144d71d1b38c63'])}
assert not O.exists()
zs=[]
for p,(sha,n,_) in zip((A,B),outer):
 assert p.stat().st_size==n and H(p.read_bytes())==sha
 z=zipfile.ZipFile(p);assert len(z.namelist())==83==len(set(z.namelist())) and z.testzip() is None;zs.append(z)
def read(z,n,sha=None,count=None):
 b=z.read(n);assert (sha is None or H(b)==sha) and (count is None or len(b)==count),(n,H(b),len(b));return b
items={};witness={};notices={}
for i,z in enumerate(zs):
 au=read(z,'results/independent-actual-ash-source-audit.json',audits[i],3548);m=read(z,'results/actual-ash-source-matrix.json',matrices[i]);a=json.loads(au);doc=json.loads(m)
 assert a['actual_native_source_qualified'] and a['actual_zero_native_errors'] and not a['public'] and a['actual_native_target_seat']==i+2 and a['actual_checks']==[80,77][i] and len(a['actual_rows'])==4 and a['actual_source_textures']==24
 assert read(z,'results/actual.exit')==b'0\n' and json.loads(read(z,'results/actual-strict-cleanup-log.json'))['strict_no_cleanup_or_script_errors']
 items[f'independent-seat-{i+2}.json']=au;witness[f'actual-ash-source-matrix-seat-{i+2}.json']=m
 for k,(ids,n,sha,body,shadow,ground,shas) in P.items():
  pre=f'ash-{k}-{ids[i]}';raw=read(z,'results/'+pre+'-source.json',shas[i]);s=json.loads(raw);g=read(z,'results/'+s['actual_geometry_file'],sha,n)
  assert s['actual_body_triangles']==body and s['actual_ground_effect_triangles']==ground and s['actual_native_secondary_shadow_triangles']==shadow and s['actual_full_native_current_mask'] and s['actual_native_source_only'] and not s['actual_render_material_qualified']
  items[pre+'-source.json']=raw
  if i==0:items[s['actual_geometry_file']]=g
  else: assert g==items[f'ash-{k}-{ids[0]}-geometry.bin']
  phase=doc['actual_captured'][s['actual_native_row']['key']]
  for tag,key in [('native-packet.json','actual_packet_sha256'),('native-authority.json','actual_authority_sha256'),('native.png','actual_native_png_sha256')]:witness[pre+'-'+tag]=read(z,'results/'+pre+'-'+tag,phase[key])
 for t in doc['exact_dedup_texture_files'].values():
  b=read(z,'results/'+t['file'],t['sha256'],t['bytes'])
  if i:assert items[t['file']]==b
  else:items[t['file']]=b
 for q in doc['exact_shader_source_files'].values():
  # Matrix shader rows contain exact source pin.
  b=read(z,'results/'+q['file'],q['sha256'])
  if i:assert items[q['file']]==b
  else:items[q['file']]=b
 for name in z.namelist():
  if name.startswith('results/native-notices/'):
   key=name.split('/')[-1];b=read(z,name)
   if i:assert notices[key]==b
   else:notices[key]=b
assert len([k for k in items if k.startswith('tex-')])==24 and sum(len(v)for k,v in items.items()if k.startswith('tex-'))==7280269
assert len([k for k in items if k.endswith('-geometry.bin')])==4 and sum(len(v)for k,v in items.items()if k.endswith('-geometry.bin'))==1992320
assert len([k for k in items if k.startswith('shader-')])==4 and len(notices)==22
for group,root in [(items,O/'assets'),(witness,O/'native-witness'),(notices,O/'notices')]:
 root.mkdir(parents=True,exist_ok=False)
 for name,b in sorted(group.items()):
  assert re.fullmatch(r'[A-Za-z0-9_.-]+',name) and '..' not in name
  (root/name).write_bytes(b)
manifest={'schema':'vc-actual-ash-completed-source-catalog/1','private':True,'public':False,'playable':False,'actual_native_source_qualified':True,'actual_webgpu_material_qualified':False,'artifacts':[{'id':z[2],'sha256':z[0],'bytes':z[1]} for z in outer],'files':{k:{'file':k,'sha256':H(v),'bytes':len(v)}for k,v in sorted(items.items())},'notices':{k:{'file':k,'sha256':H(v),'bytes':len(v)}for k,v in sorted(notices.items())}}
b=json.dumps(manifest,sort_keys=True,separators=(',',':')).encode();(O/'actual-ash-source-catalog.json').write_bytes(b);print(H(b),len(b),len(items),sum(map(len,items.values())),len(witness),len(notices))
