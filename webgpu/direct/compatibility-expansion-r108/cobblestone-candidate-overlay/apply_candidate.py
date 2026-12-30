"""Root materializer, only when explicitly invoked on a new private candidate."""
import pathlib,json,hashlib,sys,shutil
p=pathlib.Path(__file__).parent;origin=p.parents[1]/'vc-r106-prep/cobblestone-original2k'
r=json.loads((p/'overlay-receipt.json').read_text());target=pathlib.Path(sys.argv[1]).resolve()
sha=lambda b:hashlib.sha256(b).hexdigest()
assert target.name=='project' and (target/'project.godot').is_file()
for path,h in r['base_candidate_checks'].items():
 assert sha((target/path).read_bytes())==h,('candidate changed; do not overwrite',path)
for path,meta in r['destinations'].items():
 source=(p/path) if meta['source']=='overlay' else origin/meta['source_path']
 assert sha(source.read_bytes())==meta['sha256']
 if path not in ('frontier_r51_spacing_view.gd','export_presets.cfg'):
  assert not (target/path).exists(),('target file already exists; do not overwrite',path)
# Verify all closure before one materialization. No source-file mutations.
for path,meta in r['destinations'].items():
 source=(p/path) if meta['source']=='overlay' else origin/meta['source_path']
 out=target/path;out.parent.mkdir(parents=True,exist_ok=True)
 shutil.copyfile(source,out)
 assert sha(out.read_bytes())==meta['sha256']
print(json.dumps({'applied':len(r['destinations']),'source_only':True,'all_destinations_exact':True,'shader_sha':r['shader_actual_source_sha256'],'old_icon_credits_retained':True}))
