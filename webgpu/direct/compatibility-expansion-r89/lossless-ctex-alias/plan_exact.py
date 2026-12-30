"""Dry-run only conservative PCK imported CTEX alias plan. Never writes PCK."""
from pathlib import Path
import hashlib,json,sys
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration')
from inspect_spacing_pck import Pack
D=Path(__file__).parent
p=Pack('/workspace/scratch/539b1a9434de/vc-r87-four-combined-product-export/output/frontier-r86-native-combined-product.pck')
assert hashlib.file_digest(p.path.open('rb'),'sha256').hexdigest()=='c2f1af2c135a7aa6fedd98ba7a7f70c360da591953677b221ddd7ecd7c7c88c1'
def align(x):return (x+15)&~15
sha=lambda b:hashlib.sha256(b).hexdigest()
rows=sorted(p.entries.items(),key=lambda x:x[1]['offset'])
base=p.header['base'];old_pos=base;new_pos=base;canonical={};aliases=[];entries=[]
for name,r in rows:
 assert r['offset']==old_pos, 'unexpected original physical layout gap'
 old_pos=align(old_pos+r['bytes'])
 # Reuse only byte-identical imported .ctex payload, never scripts, scene,
 # remaps, native metadata, query/body resources or path identities.
 data=p.read(name);h=sha(data);key=(h,r['bytes'])
 eligible=name.startswith('.godot/imported/') and name.endswith('.ctex')
 if eligible and key in canonical:
  c=canonical[key];new_offset=c['offset']
  aliases.append({'path':name,'canonical_payload_path':c['path'],'bytes':r['bytes'],'sha256':h,'planned_offset':new_offset})
 else:
  new_offset=new_pos;new_pos=align(new_pos+r['bytes'])
  if eligible:canonical[key]={'path':name,'offset':new_offset}
 entries.append({'path':name,'original_offset':r['offset'],'planned_offset':new_offset,'bytes':r['bytes'],'md5':r['md5'],'sha256':h})
assert old_pos==p.header['directory_offset'], 'original native PCK payload layout differs from plan assumptions'
assert len(entries)==len(p.entries)
# No output archive. Future candidate must keep exact header version/flags,
# all directory bytes except header directory offset and entry offsets;
# payload bytes and path names entirely unchanged; require actual Godot.
size=p.size-(old_pos-new_pos)
r={'schema':'vc-r84-dry-run-pck-ctex-alias-layout/1','actual_original_pack':'c2f1af2c135a7aa6fedd98ba7a7f70c360da591953677b221ddd7ecd7c7c88c1','entry_count':len(entries),'all_payload_sha256_verified':True,'original_bytes':p.size,'planned_bytes':size,'planned_savings_bytes':p.size-size,'alias_count':len(aliases),'alias_payload_bytes':sum(x['bytes'] for x in aliases),'original_data_base':base,'original_directory_offset':old_pos,'planned_directory_offset':new_pos,'directory_size_unchanged':p.size-old_pos,'candidate_pack_written':False,'actual_engine_alias_support_verified':False,'notes':'Only exact physical CTEX bytes would be deduped; no source path or resource identity changes. Actual Godot resource/UID/path/mipmap and browser tests on isolated repacked candidate mandatory. If shared offsets unsupported, use source importer resource canonicalization with exact equivalent material pins instead.','aliases':aliases,'entries':entries}
(D/'dry-run-ctex-alias-layout.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
print(json.dumps({k:v for k,v in r.items() if k not in ('aliases','entries')},indent=2))
