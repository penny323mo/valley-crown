#!/usr/bin/env python3
"""Future signed private scope; fetch only independently pinned actual immutable package."""
from pathlib import Path
import hashlib,json,sys,os,subprocess
H=lambda b:hashlib.sha256(b).hexdigest()
pinfile,pinsha,tool,out=Path(sys.argv[1]),sys.argv[2],Path(sys.argv[3]),Path(sys.argv[4])
p=pinfile.read_bytes();assert H(p)==pinsha;q=json.loads(p);assert q['schema']=='vc-private-current-833-actual-immutable-closure-independent-pin/1' and q['private'] and not q['public'] and not q['publish'] and q['manifest_sha256']=='52b1961eb33c6db2c9279b2eb99f4fb3bf64db163c7066c547da58c33f72d9a2' and q['pck_sha256']=='b1ce164dbc5a5e663c3208198994bd54cac12729c57f7a1ba281dc2e7e776db0' and q['file_count']==833 and q['payload_bytes']==160773617 and q['inner_bytes']==160922035 and q['run']==52040114997 and q['job']==160906616485 and q['head']=='d2275a30dbba1505bcbf8ba16746f93856ab6cf9'
assert H(tool.read_bytes())=='9b17c0c220eb489fac4eaa7b3df890565fbb1c44b2a623159040b23587fba62b'
assert os.environ['GITHUB_REPOSITORY']=='penny323mo/valley-crown' and os.environ.get('GH_TOKEN') and not out.exists()
out.mkdir(parents=True);repo=os.environ['GITHUB_REPOSITORY']
def gh(endpoint):return subprocess.run(['gh','api','repos/'+repo+'/'+endpoint],check=True,capture_output=True).stdout
a=gh('actions/artifacts/'+str(q['artifact']));j=gh('actions/jobs/'+str(q['job']));m=json.loads(a);n=json.loads(j)
assert m['id']==q['artifact'] and m['name']=='civic-rts-833-fixed-source-closure-private-not-public' and not m['expired'] and m['size_in_bytes']==q['outer_bytes'] and m['digest']=='sha256:'+q['outer_sha256'] and m['workflow_run']['head_sha']==q['head'] and m['workflow_run']['id']==n['run_id']==q['run'] and n['id']==q['job'] and n['status']=='completed' and n['conclusion']=='success'
(out/'actual-artifact-meta.json').write_bytes(a);(out/'actual-job-meta.json').write_bytes(j);z=out/'actual.zip'
with z.open('xb') as f:subprocess.run(['gh','api','repos/'+repo+'/actions/artifacts/'+str(q['artifact'])+'/zip'],stdout=f,check=True)
subprocess.run([sys.executable,str(tool),'restore',str(z),q['outer_sha256'],str(q['outer_bytes']),q['closure_receipt_sha256'],str(out/'verified')],check=True)
with (out/'verified/package.zip').open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==q['inner_sha256']
print('Exact private current 833 source package ready; live scope requires separate actual fixture',q['manifest_sha256'])
