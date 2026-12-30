from pathlib import Path
import sys,json,hashlib,re
sys.path.insert(0,'/tmp/vc-r55-prep/native-four-integration')
from inspect_spacing_pck import Pack
D=Path(__file__).parent;A=json.loads((D/'actual-pack-audit.json').read_text())
P=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-export/output/frontier-r83-native-pulse-product.pck')
T=Path('/workspace/scratch/539b1a9434de/vc-r83-four-watchdog-product-private-stage')
p=Pack(P);pins=json.loads(re.search(r'Object.freeze\((\{.*\})\);',(T/'runtime/hd-runtime-pins-r54.mjs').read_text()).group(1))
rows=[]
for x in A['cross_native_web_exact_matches']:
 assert len(x['same_bytes_stage_asset_paths'])==1
 n=x['same_bytes_stage_asset_paths'][0].removeprefix('assets/');entry=p.entries[x['path']]
 assert hashlib.sha256(p.read(x['path'])).hexdigest()==x['sha256']
 modes=[preset for preset in ('full','balanced') if any(q['file']==n and q['sha256']==x['sha256'] and q['bytes']==x['bytes'] for k in ('wall','ground') for q in pins[k+':'+preset])]
 assert modes
 rows.append({'asset_path':n,'pck_path':x['path'],'offset':entry['offset'],'bytes':x['bytes'],'sha256':x['sha256'],'modes':modes})
m={'schema':'vc-r84-shared-pck-image-index/1','pack_sha256':A['pack_sha256'],'pack_bytes':A['pack_bytes'],'directory_offset':p.header['directory_offset'],'rows':sorted(rows,key=lambda r:r['asset_path']),'mode_potential_avoided_http_bytes':{mode:sum(x['bytes'] for x in rows if mode in x['modes']) for mode in ('full','balanced')}}
(D/'shared-pck-image-index.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
print(m['mode_potential_avoided_http_bytes'])
