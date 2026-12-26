from pathlib import Path
import subprocess,json,sys,re
D=Path(__file__).resolve().parent
out=Path(sys.argv[1]);out.mkdir()
p=json.loads((D/'actual-catalog-admission.json').read_bytes())
assert p['schema']=='vc-r185-actual-r181-catalog-input-v1' and p['private'] and not p['public_admission'] and p['actual_role_and_static_exports_independently_reviewed']
def gh(url,path):
 with path.open('xb') as o:subprocess.run(['gh','api','repos/penny323mo/valley-crown/'+url],stdout=o,check=True)
for a in p['artifacts']:
 k=str(a['id']);assert k.isdecimal() and 0<a['bytes']<=250000000
 gh('actions/artifacts/'+k,out/(k+'-meta.json'));gh('actions/runs/'+str(a['run']),out/(k+'-run.json'));gh('actions/jobs/'+str(a['job']),out/(k+'-job.json'))
 # gh follows the official authorized artifact endpoint, no auth URL stored.
 import os
 subprocess.run(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','240','--max-filesize',str(a['bytes']),'-H','Authorization: Bearer '+os.environ['GH_TOKEN'],'https://api.github.com/repos/penny323mo/valley-crown/actions/artifacts/'+k+'/zip','-o',str(out/(k+'.zip'))],check=True)
for a in [*p['assets'].values(),*p['notices'].values()]:
 if 'source_blob' not in a:continue
 sha=a['source_blob'];assert re.fullmatch('[a-f0-9]{40}',sha)
 path=out/(sha+'.blob')
 if path.exists():continue
 import base64
 j=json.loads(subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/git/blobs/'+sha]))
 assert j['sha']==sha and j['encoding']=='base64'
 path.write_bytes(base64.b64decode(j['content']))
