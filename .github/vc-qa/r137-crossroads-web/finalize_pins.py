"""Offline packaging only. Inputs must be independently streamed official artifact receipts.
Usage: finalize_pins.py artifact.zip actual_metadata.json [output_dir]
Does not contact network or start workflow. metadata must contain artifact/run/job evidence."""
import json,hashlib,zipfile,io,sys
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
path,meta=map(Path,sys.argv[1:3]); dst=Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).parent
m=json.loads(meta.read_text()); b=path.read_bytes()
assert len(b)==67168605 and sha(b)=='870a967b177b6f75b63c0e73d88a05d0ea9ccaaa2f91ea4a243012cf227d318d'
assert m['id']==17869984708 and m['name']=='civic-crossroads-r137-exact-reference-NOT-PUBLIC' and m['digest']=='sha256:'+sha(b) and m['size_in_bytes']==len(b) and m['workflow_run']['id']==51841385652 and m['workflow_run']['head_sha']=='f373bddcbb882af451f6288e14187c33008bda1c' and not m['expired']
with zipfile.ZipFile(io.BytesIO(b)) as z:
    assert z.testzip() is None and sorted(z.namelist())==['cache-application.json','pack-audit.json','reference/reference-audit.json','reference/reference.zip']
    ca=z.read('cache-application.json'); pa=z.read('pack-audit.json'); ra=z.read('reference/reference-audit.json'); i=z.read('reference/reference.zip')
a=json.loads(ra); assert a['source_commit']=='834ada923bdbd09bc9815229183ea73acd051cb2' and not a['publish'] and not a['release_ready']; assert a['ordinary_primary_shell']=='index-regional-royal.html' and a['ordinary_primary_args']==[]; assert a['archive']=={'bytes':len(i),'sha256':sha(i)}
with zipfile.ZipFile(io.BytesIO(i)) as z:
    assert z.testzip() is None and len(z.namelist())==len(set(z.namelist())) and set(z.namelist())==set(a['files'])
    for k in z.namelist():
        t=z.read(k); assert a['files'][k]=={'bytes':len(t),'sha256':sha(t)},k
    q=z.read('index.pck'); assert a['pack']=={'bytes':len(q),'sha256':sha(q)}
pin={'artifactId':m['id'],'artifactName':m['name'],'outerBytes':len(b),'outerSha256':sha(b),'runId':51841385652,'jobId':160272753722,'activation':m['workflow_run']['head_sha'],'sourceCommit':a['source_commit'],'sourceTree':a['source_tree'],'sourceCount':a['source_count'],'entryCount':a['entry_count'],'uidCount':a['uid_count'],'sceneCount':a['scene_count'],'shellCount':len(a['shells']),'fileCount':len(a['files']),'pckBytes':len(q),'pckSha256':sha(q),'innerBytes':len(i),'innerSha256':sha(i),'referenceAuditSha256':sha(ra),'packAuditSha256':sha(pa),'cacheAuditSha256':sha(ca)}
(dst/'pin.json').write_text(json.dumps(pin,indent=2)+'\n')
# checksum manifest excludes approval marker; no approved.json written here.
files=['README.md','actual-public-dependency-preflight.json','actual-ui-anchor-templates.json','actual_crossroads.cjs','anchors.json','civic-pair-slot-inspect.cjs','crossroads-slot-inspect.cjs','genuine-seed-state.json','materialize_official.py','npm-public-pins.jsonl','run_in_debian.sh','pin.json','finalize_pins.py']
(dst/'SHA256SUMS').write_text(''.join(sha((dst/f).read_bytes())+'  '+f+'\n' for f in files))
print(json.dumps({'scope':'offline source package only; not an approved marker','pin':pin,'reviewed_payload_sha256':sha((dst/'SHA256SUMS').read_bytes()),'pin_sha256':sha((dst/'pin.json').read_bytes())},indent=2))
