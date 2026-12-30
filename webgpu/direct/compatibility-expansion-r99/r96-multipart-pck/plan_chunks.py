"""Original R96 PCK exact dry chunk manifest; no binary writes."""
import hashlib,json
from pathlib import Path
D=Path(__file__).parent
S=Path('/workspace/scratch/539b1a9434de/vc-r96-native-only-stage')
P='3d1f63045d141a95422fe84a6e7205176a80414b30875579470a4a47bf3c310a'
STEM='frontier-r96-native-playable-private'
PACK=STEM+'-'+P+'.pck'
CHUNK=8*1024*1024
assert hashlib.file_digest((S/'stage-receipt.json').open('rb'),'sha256').hexdigest()=='001bf3d649bf7d2a98721ded227dcedca688e6f0ed1a99e3fbbc162437213626'
h=hashlib.sha256();rows=[];offset=0
with (S/PACK).open('rb') as f:
 while (b:=f.read(CHUNK)):
  x=hashlib.sha256(b).hexdigest();i=len(rows)
  rows.append({'index':i,'offset':offset,'bytes':len(b),'sha256':x,'path':f'packs/{P}/part-{i:04d}-{x}.pckpart'})
  h.update(b);offset+=len(b)
assert offset==125028088 and h.hexdigest()==P
r={'schema':'vc-r99-immutable-multipart-pck/1','pack':{'path':PACK,'sha256':P,'bytes':offset},'chunk_bytes':CHUNK,'chunk_count':len(rows),'chunks':rows,'source_original_stage_receipt_sha256':'001bf3d649bf7d2a98721ded227dcedca688e6f0ed1a99e3fbbc162437213626'}
out=D/'overlay'/('multipart-'+P+'.json')
out.write_text(json.dumps(r,sort_keys=True,indent=2)+'\n')
print('manifest',out.name,len(rows),offset,hashlib.file_digest(out.open('rb'),'sha256').hexdigest())
