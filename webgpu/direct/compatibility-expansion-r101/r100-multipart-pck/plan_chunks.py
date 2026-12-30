"""Original R100 PCK exact dry chunk manifest; no binary writes."""
import hashlib,json
from pathlib import Path
D=Path(__file__).parent
S=Path('/workspace/scratch/539b1a9434de/vc-r100-native-only-stage')
P='5c22acdab19419da5c2494fa4900374c84c592e1713f7bb2d3fe4f6232d34644'
STEM='frontier-r100-native-playable-private'
PACK=STEM+'-'+P+'.pck'
CHUNK=8*1024*1024
assert hashlib.file_digest((S/'stage-receipt.json').open('rb'),'sha256').hexdigest()=='1047ddf038426af7df7383d4abe9f4e35065ac6cfb30df6c1643257892143054'
h=hashlib.sha256();rows=[];offset=0
with (S/PACK).open('rb') as f:
 while (b:=f.read(CHUNK)):
  x=hashlib.sha256(b).hexdigest();i=len(rows)
  rows.append({'index':i,'offset':offset,'bytes':len(b),'sha256':x,'path':f'packs/{P}/part-{i:04d}-{x}.pckpart'})
  h.update(b);offset+=len(b)
assert offset==145733748 and h.hexdigest()==P
r={'schema':'vc-r99-immutable-multipart-pck/1','pack':{'path':PACK,'sha256':P,'bytes':offset},'chunk_bytes':CHUNK,'chunk_count':len(rows),'chunks':rows,'source_original_stage_receipt_sha256':'1047ddf038426af7df7383d4abe9f4e35065ac6cfb30df6c1643257892143054'}
out=D/'overlay'/('multipart-'+P+'.json')
out.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print('manifest',out.name,len(rows),offset,hashlib.file_digest(out.open('rb'),'sha256').hexdigest())
