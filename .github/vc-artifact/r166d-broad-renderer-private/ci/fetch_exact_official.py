from pathlib import Path
import hashlib,json,io,zipfile,sys
root=Path(sys.argv[1]);H=lambda b:hashlib.sha256(b).hexdigest();J=lambda p:json.loads(p.read_bytes())
a=J(root/'artifact-meta.json');r=J(root/'run-meta.json');j=J(root/'job-meta.json')
assert a['id']==17887885695 and a['name']=='civic-crossroads-r164-timber-garrison-exact-reference-NOT-PUBLIC' and not a['expired']
assert a['workflow_run']['id']==r['id']==j['run_id']==51884758393 and j['id']==160412227328 and r['status']==j['status']=='completed' and r['conclusion']==j['conclusion']=='success'
assert a['workflow_run']['head_sha']==r['head_sha']=='de41304a1bb5dbbfb9c4d88983adb264560a5700'
assert a['size_in_bytes']==67347040 and a['digest']=='sha256:962bbec7ef2d713925943df9fea37c941225d149eba2ce4a9651295ea66f54cc'
outer=(root/'official.zip').read_bytes();assert len(outer)==a['size_in_bytes'] and H(outer)==a['digest'][7:]
with zipfile.ZipFile(io.BytesIO(outer)) as z:
 assert sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip'] and z.testzip() is None
 inner=z.read('reference/reference.zip');assert len(inner)==66646345 and H(inner)=='73fcf5f486da8213c48876e5f497628143fa057d1d92437127283711e4f0941a'
 for path,key,expected in [('reference/reference-audit.json','reference-audit.json','d7f618b7c92fea674499f21342c9878a7d983c3269f457a0780bb5c206bc596a'),('pack-audit.json','pack-audit.json','799675cea0eea9106087cc325b69608110c8b468ae6eff66d8af476fd50c453e')]:
  data=z.read(path);assert H(data)==expected;(root/key).write_bytes(data)
ref=J(root/'reference-audit.json')
assert ref['source_commit']=='07e9f68268e804a676dc1d8706f38f06ff0426d4' and ref['source_tree']=='e4225a421a4ee5cb391f7ed6e2d83a29f7d6dbfe' and not ref['publish'] and not ref['release_ready']
with zipfile.ZipFile(io.BytesIO(inner)) as z:
 assert z.testzip() is None and len(set(z.namelist()))==len(z.namelist())==60
 pck=z.read('index.pck');assert len(pck)==57857676 and H(pck)=='9cd1436d4b63163b54af58c458f0c0aec1f1c00857f0d85a0166d01f2987a9c5'
(root/'index.pck').write_bytes(pck)
(root/'official.zip').unlink() # only CI-disposable exact downloaded ZIP, not evidence
print('Actual prior official PCK verified; one native-readable official pack, no legacy overlay')
