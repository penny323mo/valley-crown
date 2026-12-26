"""Hosted only; authorized exact already acquired CC0 donor. No fake art."""
from pathlib import Path
import hashlib,json,sys,os,subprocess
assert os.environ.get('GITHUB_ACTIONS')=='true' and len(sys.argv)==2
D=Path(__file__).resolve().parent;A=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes());acq=J(D/'acquisition-receipt.json');meta=(D/'apple-tree.metadata.json').read_bytes();audit=J(D/'actual-apple-zero-degeneracy-audit.json')
assert H((D/'acquisition-receipt.json').read_bytes())=='b886fd74208c07dcfdcbffcb217a85d9b0da584b64ba1d30d60c065fe0c3cfef' and H(meta)=='c2258cfef6db961f1cc80b11a5a2fdd31684538d42dfdb2759adfdac4a4bacd0' and acq['license']==J(D/'apple-tree.metadata.json')['license']=='CC0-1.0'
r=next(x for x in acq['rows']if x['file']=='apple-tree-lod2.glb');q=audit['actual_rows'];assert len(q)==1 and q[0]['sha256']==r['sha256']=='d842a75ff1923e8558f028f36ff1bd48fe9209df06e5932aa30ec946e61ae100' and q[0]['actual_decoded_triangles']==4398 and q[0]['actual_exact_zero_triangles']==q[0]['actual_degenerate_triangles']==1032 and q[0]['actual_min_nonzero_cross']>.001 and sum(x['exact_zero']for x in q[0]['actual_parts']if x['material']=='apple_lod2')==1032
assert r['source_url']=='https://tevy.dev/models/apple-tree/v1/lod2.glb' and r['bytes']==482968
m=J(A/'verified-assets.json');assert m['schema']=='vc-r185-actual-assets-materialized-v1' and m['files']['statics/stock-0.glb']['sha256']=='93084612a9c78e8d9431b148261c75fa9eb5af7c8504d8db1ff6c55cf5759767' and m['files']['statics/stock-2.glb']['sha256']=='d8a8d0cfab717611fa55bed458432b75c632cc4915461fd1e5e03d39a3f564db'
for x in ['statics/stock-0.glb','statics/stock-2.glb']:
 b=(A/x).read_bytes();assert len(b)==m['files'][x]['bytes'] and H(b)==m['files'][x]['sha256']
b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','90','--max-filesize',str(r['bytes']),r['source_url']]);assert len(b)==r['bytes'] and H(b)==r['sha256'];
for n,b in [('nonwood/apple-tree-lod2.glb',b),('nonwood/apple-tree.metadata.json',meta)]:
 p=A/n;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists() and n not in m['files'];p.write_bytes(b);m['files'][n]={'bytes':len(b),'sha256':H(b)}
m['nonwood_apple_actual_source_verified']={'actual_source_triangles':4398,'actual_exact_zero_faces_to_remove':1032,'actual_render_triangles_expected':3366,'actual_cpu_audit_sha256':H((D/'actual-apple-zero-degeneracy-audit.json').read_bytes()),'source_asset_sha256':r['sha256'],'license':'CC0-1.0','actual_browser_pending':True};(A/'verified-assets.json').write_text(json.dumps(m,indent=2,sort_keys=True)+'\n')
