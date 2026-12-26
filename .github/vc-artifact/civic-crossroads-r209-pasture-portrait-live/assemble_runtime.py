"""Compose exact runtime from reviewed actual donor paths. Source-only;
refuse until root-approved actual forest + raw input prerequisites are bound."""
from pathlib import Path
import json,hashlib,sys
D=Path(__file__).resolve().parent
H=lambda b:hashlib.sha256(b).hexdigest()
G=lambda b:hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
J=lambda p:json.loads(p.read_bytes())
base,out=map(Path,sys.argv[1:])
old=D
t=J(D/'actual-r206-568-opening-toggle-hold.json');assert H((D/'actual-r206-568-opening-toggle-hold.json').read_bytes())=='955e6312efa4e05f6f933d4ee49fe5573eed8d1dcc4e68f3004f3ea79ce9bae7' and not t['public']
p=J(D/'portrait-actual-pins.json');assert p['manifest_sha256']=='6485da903d2b2c13a94eca144fd1dbb9b4736d907189725757e388539aab31ff' and p['actual_studio_source_render'] and not p['actual_gameplay_screenshot'] and not p['public']
assert H((D/'actual-pasture-paired-proof.json').read_bytes())=='aedaf43593b560fd60cf5158233142bc2e6a927ae3e33e26a02477f5bfe73615' and H((D/'current-terrain-pbr-r193.mjs').read_bytes())=='80320143418d296be4c05d1f5a31685bd30a958d161e58a8513fd4bb87f7bd8c'
q=J(D/'actual-r206-prerequisites.json')
assert q['schema']=='vc-r206-actual-live-prerequisite-binding-v1' and not q['actual_prior_full_direct_pass'] and q['actual_cold_resume_not_qualified'] and not q['public']
assert H((D/'actual-official-pin.json').read_bytes())==q['actual_r204_official_pin_sha256']=='3bfd25667d655d65d25d5e8697f34cc667c7244f97d35bd423c90763cb1e5123'
assert H((D/'actual-r196e-envelope-pair-admission.json').read_bytes())==q['actual_r196e_barracks_pair_sha256']
p=J(D/'actual-prerequisites.json')
assert p['schema']=='vc-r202-combined-actual-prerequisites-v1' and p['root_reviewed_scoped_actual_prerequisites'] is True and not p['public']
assert p['actual_prior_selection_pass'] is True and p['actual_prior_move_pass'] is False
assert p['r193_actual_pair_sha256']=='9c4459174a3f585290be6ba529ccf5c2f87a99d3363f112a77c3ae7b150823f4'
for n in ('r188-568','r188-844','r192c-select-only','r197-same-packet','r192d-old-move-exclusion'):
 assert H((D/(n+'.json')).read_bytes())==p[n],n
for n in ('r188-568','r188-844'):
 a=J(D/(n+'.json'));assert a['actual_art_visible_scope'] and a['actual_rendered_tree_count']==18 and a['actual_held_woodland_count']==0 and a['actual_backend']=='webgl2'
a=J(D/'r192c-select-only.json');assert a['actual_strict_selection_scope'] and not a['actual_direct_move_scope'] and a['actual_job_conclusion']=='failure'
a=J(D/'r197-same-packet.json');assert a['actual_common_authority_exact'] and a['new_tree_count']==30 and a['actual_held_woodland_count']==0 and a['actual_no_live_gameplay']
a=J(D/'r192d-old-move-exclusion.json');assert a['actual_native_terminal_status']=='已選主城。' and a['actual_new_move_not_run']
pins=J(old/'actual-r187-base-git-blobs.json');assert set(pins)=={str(x.relative_to(base)) for x in base.rglob('*') if x.is_file()}
for n,g in pins.items():assert G((base/n).read_bytes())==g,n
rows={}
manifest=J(D/'source-runtime-files.json');assert manifest['exact_base_pck_sha256']=='2b5f12a314c2c086978906d7183bf3716d421a28a3fcf1c60b8e6b3612ae9b9f'
for n in manifest['base']:
 assert n in pins and n not in manifest['overlay'] and n not in ('approved.json','SHA256SUMS');rows[n]=(base/n).read_bytes()
for n,h in manifest['overlay'].items():
 f=D/n if (D/n).is_file() else old/n;b=f.read_bytes();assert H(b)==h,n;rows[n]=b
assert not out.exists();out.mkdir()
for n,b in rows.items():
 f=out/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
(out/'SHA256SUMS').write_text(''.join(f'{H(b)}  {n}\n' for n,b in sorted(rows.items())))
