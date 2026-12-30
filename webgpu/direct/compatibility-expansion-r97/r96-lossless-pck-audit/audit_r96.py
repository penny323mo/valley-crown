"""Read-only R96 exact current native PCK layout and conservative CTEX alias plan."""
from pathlib import Path
import hashlib,json,sys,struct,collections
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration')
from inspect_spacing_pck import Pack
D=Path(__file__).parent
ROOT=Path('/workspace/scratch/539b1a9434de')
E=ROOT/'vc-r96-native-only-export'
T=ROOT/'vc-r96-native-only-stage'
P=E/'output/frontier-r96-native-playable-private.pck'
PIN='3d1f63045d141a95422fe84a6e7205176a80414b30875579470a4a47bf3c310a'
EPIN='49fb60df6b03da1c0fd280b7d5c39af19243428a57a4b0fae75ba1fed94e6a33'
TPIN='001bf3d649bf7d2a98721ded227dcedca688e6f0ed1a99e3fbbc162437213626'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bh(b):return hashlib.sha256(b).hexdigest()
def align(n):return (n+15)&~15
assert sha(P)==PIN and P.stat().st_size==125028088
assert sha(E/'export-receipt.json')==EPIN and sha(T/'stage-receipt.json')==TPIN
stagepack=T/f'frontier-r96-native-playable-private-{PIN}.pck';assert sha(stagepack)==PIN and stagepack.stat().st_size==P.stat().st_size
p=Pack(P);base=p.header['base'];old_pos=new_pos=base;canonical={};groups=collections.defaultdict(list);entries=[];aliases=[]
for name,r in sorted(p.entries.items(),key=lambda x:x[1]['offset']):
 assert r['offset']==old_pos,(name,old_pos,r['offset'])
 old_pos=align(old_pos+r['bytes'])
 b=p.read(name,max_bytes=64*1024*1024);digest=bh(b);key=(digest,r['bytes'])
 category='imported_ctex' if name.startswith('.godot/imported/') and name.endswith('.ctex') else 'raw_image_bytes' if b.startswith((b'\xff\xd8\xff',b'\x89PNG\r\n\x1a\n',b'\xabKTX 20\xbb\r\n\x1a\n')) or b[:4]==b'RIFF' and b[8:12]==b'WEBP' else 'other'
 groups[key].append({'path':name,'category':category})
 eligible=category=='imported_ctex'
 if eligible:
  assert b[:4]==b'GST2'
 if eligible and key in canonical:
  c=canonical[key];new_offset=c['offset']
  aliases.append({'path':name,'canonical_payload_path':c['path'],'bytes':r['bytes'],'sha256':digest,'planned_offset':new_offset})
 else:
  new_offset=new_pos;new_pos=align(new_pos+r['bytes'])
  if eligible:canonical[key]={'path':name,'offset':new_offset}
 entries.append({'path':name,'original_offset':r['offset'],'planned_offset':new_offset,'bytes':r['bytes'],'md5':r['md5'],'sha256':digest,'category':category})
assert old_pos==p.header['directory_offset'] and len(entries)==len(p.entries)
# independently verify exact directory record framing; only entry offsets and
# header directory pointer would change, no flags/path/MD5/size modified.
with P.open('rb') as f:
 f.seek(old_pos);directory=f.read()
off=0;count=struct.unpack_from('<I',directory,off)[0];off+=4;assert count==len(entries)
by={x['path']:x for x in entries};seen=set()
for _ in range(count):
 n=struct.unpack_from('<I',directory,off)[0];off+=4;name=directory[off:off+n].rstrip(b'\0').decode();off+=n
 rel,size,md5,flags=struct.unpack_from('<QQ16sI',directory,off);off+=36
 r=by[name];assert flags==0 and base+rel==r['original_offset'] and size==r['bytes'] and md5.hex()==r['md5'] and name not in seen;seen.add(name)
assert off==len(directory) and len(seen)==len(entries)
# All future aliases share only exact CTEX bytes; verify path-level logical plan.
physical={}
for r in entries:
 k=r['planned_offset']
 if k in physical:
  q=physical[k]
  assert r['category']==q['category']=='imported_ctex' and r['bytes']==q['bytes'] and r['sha256']==q['sha256'] and r['md5']==q['md5']
 else:physical[k]=r
assert sum(align(r['bytes']) for r in physical.values())==new_pos-base
assert all(x['path'] in by and x['canonical_payload_path'] in by for x in aliases)
allgroups=[];rawgroups=[];othergroups=[]
for (h,n),g in groups.items():
 if len(g)<2:continue
 counts=collections.Counter(x['category'] for x in g)
 row={'sha256':h,'payload_bytes':n,'paths':g,'duplicate_bytes':n*(len(g)-1),'categories':dict(counts)}
 allgroups.append(row)
 if counts['raw_image_bytes']>1:rawgroups.append({**row,'raw_image_same_bytes_savings_if_separately_proven':n*(counts['raw_image_bytes']-1)})
 if counts['other']>1:othergroups.append(row)
categories={}
for r in entries:
 k=r['category'];v=categories.setdefault(k,{'entries':0,'bytes':0});v['entries']+=1;v['bytes']+=r['bytes']
size=p.size-(old_pos-new_pos)
assert sha(P)==PIN and sha(stagepack)==PIN
plan={'schema':'vc-r97-r96-native-ctex-alias-dry-plan/1','actual_original_pack':PIN,'actual_export_receipt_sha256':EPIN,'actual_stage_receipt_sha256':TPIN,'actual_original_stage_copy_sha256':sha(stagepack),'original_bytes':p.size,'planned_bytes':size,'planned_savings_bytes':p.size-size,'original_data_base':base,'original_directory_offset':old_pos,'planned_directory_offset':new_pos,'directory_bytes':len(directory),'directory_original_sha256':bh(directory),'entry_count':len(entries),'all_original_payload_sha256_and_md5_verified':True,'all_logical_path_payloads_equal_by_dry_plan':True,'alias_count':len(aliases),'alias_payload_bytes':sum(x['bytes'] for x in aliases),'aliases':aliases,'entries':entries,'categories':categories,'prior_r89_actual_native_mount_evidence':'2139d01e69f734c1589a6dfe16bf45a25eb167ed9325a106aeda6bdeed5420a8','candidate_pack_written':False,'actual_current_engine_mount':False,'actual_browser':False,'public':False}
(D/'r96-ctex-alias-dry-plan.json').write_text(json.dumps(plan,sort_keys=True,indent=2)+'\n')
summary={k:v for k,v in plan.items() if k not in ('aliases','entries')}
summary.update(all_exact_duplicate_group_count=len(allgroups),all_exact_duplicate_payload_bytes=sum(x['duplicate_bytes'] for x in allgroups),raw_image_exact_duplicate_group_count=len(rawgroups),raw_image_exact_duplicate_payload_bytes=sum(x['raw_image_same_bytes_savings_if_separately_proven'] for x in rawgroups),raw_image_duplicate_groups=rawgroups,other_exact_duplicate_groups=othergroups,all_exact_duplicate_groups=allgroups,notes='Only imported .ctex identical physical bytes are planned; raw .bin/png/jpg/other entries remain independent. Different compressed representation of same source pixels or imported raw vs CTEX is not identical and cannot alias. No actual R96 repack/mount/browser.')
(D/'r96-actual-audit.json').write_text(json.dumps(summary,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in summary.items() if not k.endswith('_groups')},indent=2))
