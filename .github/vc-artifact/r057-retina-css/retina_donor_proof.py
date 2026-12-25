"""Strict actual R054e donor proof. No engine, remote or mutation."""
import sys,io,json,struct
from pathlib import Path
from zipfile import ZipFile
D=Path(__file__).resolve().parent;W=D.parent
sys.path.insert(0,str(D.parent/'r025-guarded'))
from notice_container import parse,row,H,align16,KNOWN_NOTICE_PATHS,contiguous_notice_block
from scene_fields import expand,canonical
UID='.godot/uid_cache.bin'
def uid_map(b):
 n,=struct.unpack_from('<I',b);o=4;d={}
 for _ in range(n):
  u,l=struct.unpack_from('<QI',b,o);o+=12;assert 0<u<2**63 and 0<l<=len(b)-o
  k=b[o:o+l].decode();o+=l;assert k.startswith('res://') and k not in d;d[k]=u
 assert o==len(b) and n==len(set(d.values()));return d
def load_exact_donor(outer):
 raw=outer.read_bytes();assert row(raw)=={'bytes':63972184,'sha256':'82aca6d9637bca08870f3c7d3500f5b602289338363529856c8ee0ea95bb3bf1'}
 with ZipFile(io.BytesIO(raw)) as z:
  assert sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'] and z.testzip() is None
  audit=z.read('reference/reference-audit.json');cache=z.read('cache-application.json');packa=z.read('pack-audit.json');inner=z.read('reference/reference.zip')
 assert H(audit)=='89a4e58b905b22657be6317fca8e38560c915641f9c0ffb838ec499fee971dcf' and H(cache)=='f5ddf7be2e64b181a12591e35c08f28610d485e018b9ca1bc8304968c6f7e245' and H(packa)=='90fa076b9d4d830c0026ee8c8e7543ac00192ee28b0bcbacd3e6698602ddde87'
 assert row(inner)=={'bytes':63454584,'sha256':'c9ad8e06a9682092ecd246c3315dccc625dda3bc2718c1d3a067f054c4edb9bf'}
 p=json.loads(audit);c=json.loads(cache);a=json.loads(packa)
 assert p['source_commit']=='690febaf5085952d69cab6dd8f7ebbfd988c893f' and p['source_tree']=='a9d375a980705dd03654f2e45fe89179f2fd5c9b' and p['archive']==row(inner)
 assert all(p[k]==v for k,v in a.items()) and p['source_count']==1267 and p['entry_count']==1263 and p['uid_count']==603 and p['old_uid_exact_plus1'] and p['scene_count']==40 and p['changed_and_added_first_second_raw_exact'] and not p['release_ready'] and not p['publish']
 with ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==58
  files={k:z.read(k) for k in z.namelist()};assert {k:row(v) for k,v in files.items()}==p['files']
 pack=files['index.pck'];assert row(pack)==p['pack']=={'bytes':54457652,'sha256':'e6cb02e06f5be5241c8db29b9446301d538475fbba2250b4aa73179020352c74'}
 base,index,t,e=parse(pack);assert len(e)==1263 and {k:row(v) for k,v in e.items()}==p['entries'] and len(uid_map(e[UID]))==603 and sum(k.endswith('.scn') for k in e)==40
 scene=p['scene_proof'];assert len(scene)==38 and c['generated_rows']=={k:p['entries'][k] for k in scene}
 for k,v in scene.items():
  assert row(e[k])==v['raw'];can,f=canonical(expand(e[k])[0]);assert row(can)==v['canonical'] and f==v['field']
 assert sum(k.startswith('.godot/exported/') for k in scene)==12 and len(scene)==38
 assert len({i for v in scene.values() for i in v['field']['node_ids']})==sum(len(v['field']['node_ids']) for v in scene.values())==96
 return p,files,pack,base,t,e,scene
if __name__=='__main__':
 p,files,pack,base,t,e,scene=load_exact_donor(Path(sys.argv[1]));print('ACTUAL R056 donor PASS',p['pack'],len(scene))
