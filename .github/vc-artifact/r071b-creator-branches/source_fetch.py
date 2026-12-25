"""Download pinned official CC0 author source to transient runner only."""
import json,hashlib,sys,subprocess,concurrent.futures
from pathlib import Path
P=Path(__file__).resolve().parent;T=Path(sys.argv[1]);asset=sys.argv[2]
pins=json.loads((P/'pins.json').read_text());spec=pins['assets'][asset]
source=T/'source';source.mkdir(parents=True,exist_ok=False)
rows={asset+'_1k.blend':spec['blend'],**spec['includes']}
prior={x['path']:x for x in pins['prior_actual_source_rows']}
assert set(prior)==set(rows)
assert len(rows)==19
def file_row(pair):
 name,m=pair
 assert not name.startswith('/') and '..' not in Path(name).parts and m['url'].startswith('https://dl.polyhaven.org/file/ph-assets/Models/')
 f=source/name;f.parent.mkdir(parents=True,exist_ok=True)
 subprocess.run(['curl','-fSL','--retry','2','--max-time','900','--max-filesize',str(m['size']),'-H','User-Agent: ValleyCrown/1.0 (https://github.com/penny323mo/valley-crown; CC0 author LOD research)',m['url'],'-o',str(f)],check=True)
 h=hashlib.sha256();md=hashlib.md5();n=0
 with f.open('rb') as x:
  for b in iter(lambda:x.read(1<<20),b''):h.update(b);md.update(b);n+=len(b)
 assert n==m['size'] and md.hexdigest()==m['md5'] and h.hexdigest()==prior[name]['actual_sha256'],name
 return {'path':name,'url':m['url'],'bytes':n,'official_md5':m['md5'],'actual_sha256':h.hexdigest()}
with concurrent.futures.ThreadPoolExecutor(max_workers=3) as e:rows=list(e.map(file_row,rows.items()))
out={'scope':'actual full official creator CC0 blend + exact listed texture source; temporary only, do not upload whole source','asset':asset,'creator_page':spec['official_creator_page'],'license':spec['license'],'license_url':spec['license_url'],'authors':[spec['author_modeling'],spec['author_photography']],'official_files_metadata_sha256':spec['official_files_metadata_sha256'],'rows':rows}
(T/'out/download-proof.json').write_text(json.dumps(out,indent=2)+'\n')
print('ACTUAL EXACT OFFICIAL SOURCE',asset,len(rows),sum(x['bytes'] for x in rows),flush=True)
