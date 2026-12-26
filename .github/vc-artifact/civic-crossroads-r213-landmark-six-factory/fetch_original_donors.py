from pathlib import Path
import hashlib,io,json,os,subprocess,sys,zipfile
out=Path(sys.argv[1]);out.mkdir();h=lambda b:hashlib.sha256(b).hexdigest();A=17890750791;R=51892444827;J=160436782708;activation='3096f51fd2e827bd13676eb533448a1233b3a945'
api=lambda s:subprocess.check_output(['gh','api','repos/penny323mo/valley-crown/'+s]);a,r,j=[json.loads(api(s)) for s in [f'actions/artifacts/{A}',f'actions/runs/{R}',f'actions/jobs/{J}']];assert a['id']==A and a['size_in_bytes']==11309604 and a['digest']=='sha256:01860a30a8f7b927a858c34623fd7ade91cdc2c0a6c610fc583bfa9ac0896061' and a['workflow_run']['id']==R==r['id']==j['run_id'] and j['id']==J and a['workflow_run']['head_sha']==r['head_sha']==activation and not a['expired']
# Original R184 overall run intentionally failed some unrelated assets. Only
# independently audited exact landmark prototype members admitted here.
assert r['conclusion']==j['conclusion']=='failure'
b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','180','--max-filesize','11309604','-H','Authorization: Bearer '+os.environ['GH_TOKEN'],a['archive_download_url']]);assert len(b)==11309604 and h(b)=='01860a30a8f7b927a858c34623fd7ade91cdc2c0a6c610fc583bfa9ac0896061'
with zipfile.ZipFile(io.BytesIO(b)) as z:
 assert z.testzip() is None and h(z.read('actual/receipt.json'))=='47d67dc726c19d1ef7a9e028a7cad187cfe5dc77572f76cc592b2ad46f2b9150' and h(z.read('actual/assets/static-candidate.json'))=='3fd41e4ac98ffc46929aa98a779c4d28d7807eee1c80f6a22dd17dfa5637eefc'
 for name,sha in [('flag-central-owner-2.glb','72fdb421d9569a0d99bc8b608c8c6ede3997016c40d84a1be71bf14056b85b78'),('flag-outer-owner-1.glb','81b1c35edcbd4fafc8268d3758f6fe76abb490e8ebdc0ec93299db7c487e0ebf')]:
  x=z.read('actual/assets/'+name);assert h(x)==sha;(out/name).write_bytes(x)
