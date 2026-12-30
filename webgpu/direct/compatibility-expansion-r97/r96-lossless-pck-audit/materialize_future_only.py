"""Future explicit isolated PCK physical alias experiment, not executed today.
Preserve original PCK bytes and every logical path/payload; no actual engine
support claimed until separate real native+browser qualification.
"""
from pathlib import Path
import argparse,hashlib,json,struct,sys
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration')
from inspect_spacing_pck import Pack
D=Path(__file__).parent
ORIGINAL=Path('/workspace/scratch/539b1a9434de/vc-r96-native-only-export/output/frontier-r96-native-playable-private.pck')
PLAN=D/'r96-ctex-alias-dry-plan.json'
PLAN_SHA='d1a8eff60c5ee03560311299d78b4d7e54d288f2cc38f4def90407db3ce7d1eb'
def hash_file(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def need(x,msg):
 if not x:raise ValueError(msg)
def align(n):return (n+15)&~15
def execute(dest):
 need(hash_file(PLAN)==PLAN_SHA,'exact current R96 dry plan pin');plan=json.loads(PLAN.read_text());need(hash_file(ORIGINAL)==plan['actual_original_pack']=='3d1f63045d141a95422fe84a6e7205176a80414b30875579470a4a47bf3c310a','exact original SHA')
 need(not dest.exists() and dest.parent.is_dir() and str(dest.resolve()).startswith('/workspace/scratch/') and dest.suffix=='.pck','fresh scratch output only')
 old=Pack(ORIGINAL);rows={r['path']:r for r in plan['entries']}
 need(set(rows)==set(old.entries) and len(rows)==plan['entry_count'],'exact original path closure')
 with ORIGINAL.open('rb') as f:
  header=bytearray(f.read(plan['original_data_base']));struct.pack_into('<Q',header,32,plan['planned_directory_offset'])
  f.seek(plan['original_directory_offset']);directory=bytearray(f.read())
 off=0;n=struct.unpack_from('<I',directory,off)[0];off+=4;need(n==len(rows),'directory entry count')
 seen=set()
 for _ in range(n):
  name_len=struct.unpack_from('<I',directory,off)[0];off+=4
  name=bytes(directory[off:off+name_len]).rstrip(b'\0').decode('utf-8');off+=name_len
  need(name in rows and name not in seen,'exact original path')
  seen.add(name);r=rows[name];record=old.entries[name]
  rel,size,md5,flags=struct.unpack_from('<QQ16sI',directory,off)
  need(rel+plan['original_data_base']==record['offset']==r['original_offset'] and size==record['bytes']==r['bytes'] and md5.hex()==record['md5']==r['md5'] and flags==0,'exact original directory record')
  struct.pack_into('<Q',directory,off,r['planned_offset']-plan['original_data_base']);off+=36
 need(off==len(directory),'directory complete, no unsupported trailer')
 planned_physical={}
 for name,r in rows.items():
  k=r['planned_offset']
  if k in planned_physical:
   c=planned_physical[k]
   need(name.endswith('.ctex') and c['path'].endswith('.ctex') and r['sha256']==c['sha256'] and r['bytes']==c['bytes'],'only exact imported CTEX aliases')
  else:planned_physical[k]=r
 with dest.open('xb') as f:
  f.write(header)
  for k,r in sorted(planned_physical.items()):
   need(f.tell()==k,'exact new physical offset')
   b=old.read(r['path']);need(hashlib.sha256(b).hexdigest()==r['sha256'],'exact original payload')
   f.write(b);f.write(bytes(align(f.tell())-f.tell()))
  need(f.tell()==plan['planned_directory_offset'],'exact new directory offset');f.write(directory)
 need(dest.stat().st_size==plan['planned_bytes'],'exact new size')
 new=Pack(dest);need(set(new.entries)==set(old.entries) and new.header['engine']==old.header['engine'] and new.header['flags']==old.header['flags'],'exact path and native version semantics');need(new.size==112760472,'exact expected R96 candidate size')
 for name,r in rows.items():
  need(new.entries[name]['offset']==r['planned_offset'] and hashlib.sha256(new.read(name)).hexdigest()==r['sha256'],'exact new logical payload '+name)
 need(hash_file(ORIGINAL)==plan['actual_original_pack'],'original unchanged')
 return {'candidate_path':str(dest),'candidate_sha256':hash_file(dest),'candidate_bytes':dest.stat().st_size,'original_bytes':old.size,'all_logical_payloads_equal':True,'actual_engine_alias_support_verified':False,'actual_game_runtime':False,'actual_browser':False,'public':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--materialize',type=Path);a=p.parse_args()
 if not a.materialize:print('DRY SOURCE ONLY: no PCK written. Explicit later isolated candidate materialization required.');sys.exit(0)
 try:print(json.dumps(execute(a.materialize),indent=2))
 except Exception as e:sys.exit(str(e))
