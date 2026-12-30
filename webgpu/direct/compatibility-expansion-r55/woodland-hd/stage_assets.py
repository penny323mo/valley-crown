"""Copy exactly the two official original LOD1 GLBs to a new stage only, no mutation of any existing path."""
from pathlib import Path
import hashlib,json,shutil,sys
here=Path(__file__).resolve().parent

def stage_assets(stage):
 stage=Path(stage);manifest=json.loads((here/'source-manifest.json').read_text());rows=[]
 for key,p in manifest['sources'].items():
  if p['lod']!=1:continue
  f=here/'donor'/f"{p['slug']}-lod1.glb";dest=stage/'assets'/p['file'];data=f.read_bytes();assert len(data)==p['bytes'] and hashlib.sha256(data).hexdigest()==p['sha256'];dest.parent.mkdir(parents=True,exist_ok=True);assert not dest.exists(),dest;shutil.copyfile(f,dest);rows.append({'path':'assets/'+p['file'],'bytes':len(data),'sha256':p['sha256'],'officialURL':p['url'],'license':p['license']})
 return rows
if __name__=='__main__':print(json.dumps(stage_assets(sys.argv[1]),indent=2))
