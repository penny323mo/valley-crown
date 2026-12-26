from pathlib import Path
import hashlib,io,json,os,subprocess,sys,zipfile
pin,out=Path(sys.argv[1]),Path(sys.argv[2]);p=json.loads(pin.read_bytes());h=lambda b:hashlib.sha256(b).hexdigest()
assert not out.exists();out.mkdir();assert p['private'] and not p['public'] and p['tick']==350 and p['actual_paid_native_only'] and p['actual_native_complete']
A=p['artifact'];R=p['run'];J=p['job'];api=lambda s:subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+s]);a=api(f'actions/artifacts/{A}');r=api(f'actions/runs/{R}');j=api(f'actions/jobs/{J}')
for n,b in [('artifact-meta.json',a),('run-meta.json',r),('job-meta.json',j)]: (out/n).write_bytes(b)
a,r,j=map(json.loads,(a,r,j));assert a['id']==A and a['name']==p['name'] and a['size_in_bytes']==p['outer_bytes'] and a['digest']=='sha256:'+p['outer_sha256'] and not a['expired'];assert a['workflow_run']['id']==R==r['id']==j['run_id'] and j['id']==J and a['workflow_run']['head_sha']==p['activation']==r['head_sha'] and r['conclusion']==j['conclusion']=='success'
b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','180','--max-filesize',str(p['outer_bytes']),'-H','Authorization: Bearer '+os.environ['GH_TOKEN'],a['archive_download_url']]);assert len(b)==p['outer_bytes'] and h(b)==p['outer_sha256']
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and set(z.namelist())==set(p['members'])
 for name,row in p['members'].items():
  v=z.read(name);assert len(v)==row['bytes'] and h(v)==row['sha256'],name
  if name.startswith('results/actual-4/'):(out/Path(name).name).write_bytes(v)
q=json.loads((out/'receipt.json').read_bytes());s=json.loads((out/'actual-native-packet.json').read_bytes());assert not q['failures'] and q['native_only'] and not q['webgpu_rendered'] and q['paid_facts']['ticks']==s['tick']==350 and q['paid_facts']['bank']==s['hud']['bank']==[219,115,64] and len(q['paid_facts']['orders'])==8 and s['settlement_authority']['eligible'] and s['terrain_art_current']['eligible'];assert (out/'actual.exit').read_text().strip()=='0'
assert all(x in {row['key'] for row in s['settlement_authority']['rows']} for x in ('keep:0','site:0','site:4'))
