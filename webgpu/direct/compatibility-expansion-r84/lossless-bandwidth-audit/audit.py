from pathlib import Path
import hashlib,json,collections,sys,io
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration')
from inspect_spacing_pck import Pack
D=Path(__file__).parent
P=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-export/output/frontier-r83-native-pulse-product.pck')
ROOT=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-private-stage')
PINS={'pack':'a93723fc9b58881a209b0071e0e08d1a12671f88de279374bcc89293c79b5e40','stage':'fe6a264f80d7a52c4b66824a1114d52f87783306199d1394d2d40818454be742'}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def bsha(b):return hashlib.sha256(b).hexdigest()
assert sha(P)==PINS['pack'] and sha(ROOT/'stage-receipt.json')==PINS['stage']
r=json.loads((ROOT/'stage-receipt.json').read_text());p=Pack(P)
group=collections.defaultdict(list);groups=collections.Counter();raw=[];stage_matches=[]
stage_bysha=collections.defaultdict(list)
for n,v in r['stage_files'].items():
 if n.startswith('assets/'):stage_bysha[v['sha256']].append(n)
for k,v in p.entries.items():
 g='/'.join(k.split('/')[:2]) if k.startswith('art/') else '.godot/imported' if k.startswith('.godot/imported/') else 'other'
 groups[g]+=v['bytes'];group[(v['md5'],v['bytes'])].append(k)
 if k.endswith('.bin') and k.startswith('art/native-'):
  b=p.read(k);h=bsha(b)
  row={'path':k,'bytes':len(b),'sha256':h,'same_bytes_stage_asset_paths':stage_bysha.get(h,[])}
  raw.append(row)
  if row['same_bytes_stage_asset_paths']:
   for n in row['same_bytes_stage_asset_paths']:
    assert sha(ROOT/n)==h
   stage_matches.append(row)
dups=[]
for (md5,size),names in group.items():
 if len(names)>1 and size>=4096:
  hashes=[bsha(p.read(n)) for n in names]
  assert len(set(hashes))==1
  dups.append({'bytes_each':size,'paths':names,'sha256':hashes[0],'potential_duplicate_bytes':size*(len(names)-1)})
# Actual PCK metadata import destination accounting, not guessed content.
audit_path=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-post-proof/post-export-byte-audit.json')
audit=json.loads(audit_path.read_text());assert audit['pack_sha256']==PINS['pack']
import_rows=[]
for dest,v in audit['runtime_remaps'].items():
 if dest in p.entries:import_rows.append({'path':dest,'source':v['source'],'bytes':p.entries[dest]['bytes']})
result={'schema':'vc-r84-actual-r83-pack-bandwidth-audit/1','pack_bytes':P.stat().st_size,'pack_sha256':PINS['pack'],'stage_receipt_sha256':PINS['stage'],'packed_entry_count':len(p.entries),'groups_bytes':dict(groups),'duplicate_identical_entries':sorted(dups,key=lambda x:-x['potential_duplicate_bytes']),'potential_exact_in_pack_duplicate_bytes':sum(x['potential_duplicate_bytes'] for x in dups),'raw_art_files':raw,'raw_art_bytes':sum(x['bytes'] for x in raw),'cross_native_web_exact_matches':stage_matches,'cross_native_web_exact_matched_raw_bytes':sum(x['bytes'] for x in stage_matches),'new_raw_asset_count':len(raw),'import_source_mapping':sorted(import_rows,key=lambda x:-x['bytes']),'largest_entries':[{**v,'path':k} for k,v in sorted(p.entries.items(),key=lambda x:-x[1]['bytes'])[:35]],'actual_export':False,'actual_runtime':False,'browser':False,'deployment':False}
(D/'actual-pack-audit.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k not in ('import_source_mapping','largest_entries','raw_art_files')},indent=2))
