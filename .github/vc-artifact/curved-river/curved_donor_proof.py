"""Strict actual Royal donor proof. No engine, remote or mutation."""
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
 raw=outer.read_bytes();assert row(raw)=={'bytes':64221036,'sha256':'5cff2590a293c287ba2a3c292a9e223a827cdf346dcd79dff5f56b1166028290'}
 with ZipFile(io.BytesIO(raw)) as z:
  assert sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'] and z.testzip() is None
  audit=z.read('reference/reference-audit.json');cache=z.read('cache-application.json');packa=z.read('pack-audit.json');inner=z.read('reference/reference.zip')
 assert H(audit)=='1a2648642c1091e2162c5427e05776c713dd245a2ae904bb26af6ad9ec4f7523' and H(cache)=='65431d66bf5180cd4dad7fadf6be21b47ca59a80da7412676bd4672726ae31c9' and H(packa)=='8ab57f79275757361061ace1dbfae63049bc205dbfa66efc5b3c85a87c5474ec'
 assert row(inner)=={'bytes':63663608,'sha256':'75d118fb7644ce2080d0ffbd61677016f3fd8671e7eaa38f8265fa281377095f'}
 p=json.loads(audit);c=json.loads(cache);a=json.loads(packa)
 assert p['source_commit']=='844fcca5b511b1b9dcf10400a10adbec5d55f275' and p['source_tree']=='0def1681da9908c33d522caaa51f0fe14b9d1e23' and p['archive']==row(inner)
 assert all(p[k]==v for k,v in a.items()) and p['source_count']==1325 and p['entry_count']==1322 and p['uid_count']==631 and p['old_uid_exact_plus27'] and p['scene_count']==41 and p['changed_and_added_first_second_raw_exact'] and not p['release_ready'] and not p['publish']
 with ZipFile(io.BytesIO(inner)) as z:
  assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))==60
  files={k:z.read(k) for k in z.namelist()};assert {k:row(v) for k,v in files.items()}==p['files']
 pack=files['index.pck'];assert row(pack)==p['pack']=={'bytes':54674488,'sha256':'7df63e9bfcd7ca07d4c2c52d432de89118e64f5c379b9fc41333e0b0e88ae2d2'}
 base,index,t,e=parse(pack);assert len(e)==1322 and {k:row(v) for k,v in e.items()}==p['entries'] and len(uid_map(e[UID]))==631 and sum(k.endswith('.scn') for k in e)==41
 scene=p['scene_proof'];assert len(scene)==39 and c['generated_rows']=={k:p['entries'][k] for k in scene}
 for k,v in scene.items():
  assert row(e[k])==v['raw'];can,f=canonical(expand(e[k])[0]);assert row(can)==v['canonical'] and f==v['field']
 assert sum(k.startswith('.godot/exported/') for k in scene)==13 and len(scene)==39
 assert len({i for v in scene.values() for i in v['field']['node_ids']})==sum(len(v['field']['node_ids']) for v in scene.values())==97
 return p,files,pack,base,t,e,scene
if __name__=='__main__':
 p,files,pack,base,t,e,scene=load_exact_donor(Path(sys.argv[1]));print('ACTUAL Royal donor PASS',p['pack'],len(scene))
