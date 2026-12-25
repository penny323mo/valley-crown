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
 raw=outer.read_bytes();assert row(raw)=={'bytes':63977865,'sha256':'79f163b6f91daea2c996f2886849a14de2004f83bb48aa1b31c681fffbfa7d5c'}
 with ZipFile(io.BytesIO(raw)) as z:
  assert sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'] and z.testzip() is None
  audit=z.read('reference/reference-audit.json');cache=z.read('cache-application.json');packa=z.read('pack-audit.json');inner=z.read('reference/reference.zip')
 assert H(audit)=='914b6ace93909510ea1ea438b413ebfeb5c0b113e41acaae2952172feb7be059' and H(cache)=='e4ab4e69f74b2aa21b98a23dc91d457cd7b7a33c53f98de574f7ecf839e37a31' and H(packa)=='a2ad9cc0240b7fd3532d382811a937f37416ae453b8ab0bd93f411f493fde192'
 assert row(inner)=={'bytes':63459151,'sha256':'07f28fd75d45d0f64528eeea18fe7e8d86c9729d599f02c9be0afffb15bc8536'}
 p=json.loads(audit);c=json.loads(cache);a=json.loads(packa)
 assert p['source_commit']=='13d5ec45f351d4106684cdc3dcff0022ce29f85a' and p['source_tree']=='8f7221f0cbe33ebe731bdb502aa0c740da8fd430' and p['archive']==row(inner)
 assert all(p[k]==v for k,v in a.items()) and p['source_count']==1269 and p['entry_count']==1265 and p['uid_count']==604 and p['old_uid_exact_plus1'] and p['scene_count']==40 and p['changed_and_added_first_second_raw_exact'] and not p['release_ready'] and not p['publish']
 with ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==58
  files={k:z.read(k) for k in z.namelist()};assert {k:row(v) for k,v in files.items()}==p['files']
 pack=files['index.pck'];assert row(pack)==p['pack']=={'bytes':54463432,'sha256':'22ea9467440375ceab331f1a428f864414f2f1fffec274b40ca043b10362400a'}
 base,index,t,e=parse(pack);assert len(e)==1265 and {k:row(v) for k,v in e.items()}==p['entries'] and len(uid_map(e[UID]))==604 and sum(k.endswith('.scn') for k in e)==40
 scene=p['scene_proof'];assert len(scene)==38 and c['generated_rows']=={k:p['entries'][k] for k in scene}
 for k,v in scene.items():
  assert row(e[k])==v['raw'];can,f=canonical(expand(e[k])[0]);assert row(can)==v['canonical'] and f==v['field']
 assert sum(k.startswith('.godot/exported/') for k in scene)==12 and len(scene)==38
 assert len({i for v in scene.values() for i in v['field']['node_ids']})==sum(len(v['field']['node_ids']) for v in scene.values())==96
 return p,files,pack,base,t,e,scene
if __name__=='__main__':
 p,files,pack,base,t,e,scene=load_exact_donor(Path(sys.argv[1]));print('ACTUAL R057 donor PASS',p['pack'],len(scene))
