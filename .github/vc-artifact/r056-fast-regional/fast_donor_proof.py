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
 raw=outer.read_bytes();assert row(raw)=={'bytes':63802013,'sha256':'6fae0e604dcfc19176d780cfda58dd33968b278caeba87b9308efb6aa4ef7ed5'}
 with ZipFile(io.BytesIO(raw)) as z:
  assert sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'] and z.testzip() is None
  audit=z.read('reference/reference-audit.json');cache=z.read('cache-application.json');packa=z.read('pack-audit.json');inner=z.read('reference/reference.zip')
 assert H(audit)=='6f87fe92a781cda6bc7836c7818f4addd1643c4c0fbb1c280f27f2b396fdcd6b' and H(cache)=='76bb3ff1e9ba0a82b0eeb94473b4ef635531bab6ab116c562fe4748801d344c6' and H(packa)=='c7dbead829edb66ceed30304baf4366d988d29219fd8e80fcdeb93a4f587e8ef'
 assert row(inner)=={'bytes':63269147,'sha256':'36e9b822b8fc477abf5d89c538b12b7a9f62318c778a9a52a14550028a9ae266'}
 p=json.loads(audit);c=json.loads(cache);a=json.loads(packa)
 assert p['source_commit']=='9b82205b24e8ccbd36f2bca1468a27dd50a1b279' and p['source_tree']=='0fb60ae122a4aebdcabb49872861cb0b634f57f3' and p['archive']==row(inner)
 assert all(p[k]==v for k,v in a.items()) and p['source_count']==1265 and p['entry_count']==1261 and p['uid_count']==602 and p['old_uid_exact_plus41'] and p['old_scene_count']==38 and p['new_scene_count']==2 and p['new_scene_first_second_raw_exact'] and not p['release_ready'] and not p['publish']
 with ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==58
  files={k:z.read(k) for k in z.namelist()};assert {k:row(v) for k,v in files.items()}==p['files']
 pack=files['index.pck'];assert row(pack)==p['pack']=={'bytes':54271944,'sha256':'f7ebc2051f6c57ed51ee5e8d5b3bc41f691f3b4cdd0d5f628361dc93e2407e39'}
 base,index,t,e=parse(pack);assert len(e)==1261 and {k:row(v) for k,v in e.items()}==p['entries'] and len(uid_map(e[UID]))==602 and sum(k.endswith('.scn') for k in e)==40
 old=p['old_scene_proof'];new=p['new_scene_proof'];assert len(old)==36 and len(new)==2 and set(old).isdisjoint(new)
 scene=old|{k:{'raw':v['new_raw'],'canonical':v['canonical'],'field':v['actual_field']} for k,v in new.items()}
 assert c['old_generated_rows']=={k:p['entries'][k] for k in old} and c['new_generated_rows']=={k:p['entries'][k] for k in new}
 for k,v in scene.items():
  assert row(e[k])==v['raw'];can,f=canonical(expand(e[k])[0]);assert row(can)==v['canonical'] and f==v['field']
 assert sum(k.startswith('.godot/exported/') for k in scene)==12 and len(scene)==38
 assert len({i for v in scene.values() for i in v['field']['node_ids']})==sum(len(v['field']['node_ids']) for v in scene.values())==96
 return p,files,pack,base,t,e,scene
if __name__=='__main__':
 p,files,pack,base,t,e,scene=load_exact_donor(Path(sys.argv[1]));print('ACTUAL R054e donor PASS',p['pack'],len(scene))
