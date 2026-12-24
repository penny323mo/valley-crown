#!/usr/bin/env python3
"""Observe actual failed strict audit bytes only. Never generate playable shells or approve a pack."""
import hashlib,json,sys,shutil,importlib.util
from pathlib import Path
D=Path(__file__).resolve().parent
R=Path(sys.argv[1]).resolve();strict_rc=int(sys.argv[2]);assert strict_rc!=0
F=R/'official';T=R/'project';O=R/'failed-diagnostic'
assert not O.exists() and not (R/'candidate'/'candidate-audit.json').exists()
assert all((R/k).read_text().strip()=='0' for k in ('import.exit','check-only.exit','check-roster.exit','check-flag.exit','export.exit'))
assert (R/'strict-audit.exit').read_text().strip()==str(strict_rc)
H=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':H(b)}
O.mkdir()
s=importlib.util.spec_from_file_location('strict_build_verifier',D/'verify-build.py')
V=importlib.util.module_from_spec(s);s.loader.exec_module(V)
P=V.P;V.verify_source(T)
from scene_fields import expand,canonical
b,entries=V.read(F/'index.pck');actual={k:row(v) for k,v in entries.items()};expected=P['entries']
added=set(actual)-set(expected);removed=set(expected)-set(actual)
changed=sorted(k for k in set(actual)&set(expected) if actual[k]!=expected[k])
assert len(P['canonical_scenes'])==30
scene_rows={};mismatch=[]
for k,pin in sorted(P['canonical_scenes'].items()):
 record={'expected_raw':pin['previous_raw'],'expected_expanded':pin['previous_expanded'],'expected_canonical':pin['canonical'],'expected_field':pin['previous_field'],'actual_raw':actual.get(k),'raw_changed':k in changed}
 try:
  raw=entries[k];expanded,storage=expand(raw);c,f=canonical(expanded)
  canonical_equal=row(c)==pin['canonical']
  field_equal=all(f.get(key)==pin['previous_field'].get(key) for key in f if key!='node_ids')
  record|={'actual_expanded':row(expanded),'actual_canonical':row(c),'actual_field':f,'actual_storage':storage,'canonical_equal':canonical_equal,'field_layout_equal':field_equal,'classification':'same canonical bytes' if canonical_equal and field_equal else 'canonical or field differs; UNQUALIFIED'}
  if not (canonical_equal and field_equal):mismatch.append(k)
 except Exception as error:
  record|={'classification':'unverifiable; UNQUALIFIED','exception_type':type(error).__name__};mismatch.append(k)
 scene_rows[k]=record
covered='.godot/imported/covered-ram-game.glb-2b3f293cdd6bfd45b417ed6e698b9c04.scn'
assert covered in P['canonical_scenes']
covered_files={}
if covered in entries:
 p=O/'covered-ram-pck-entry.scn';p.write_bytes(entries[covered]);covered_files[p.name]=row(p.read_bytes())
 try:
  expanded,_=expand(entries[covered]);c,f=canonical(expanded)
  p=O/'covered-ram-pck-expanded.canonical';p.write_bytes(c);covered_files[p.name]=row(p.read_bytes())
 except Exception:pass
generated=T/covered
if generated.is_file():
 p=O/'covered-ram-generated-import.scn';shutil.copyfile(generated,p);covered_files[p.name]=row(p.read_bytes())
 if covered in entries:covered_files['generated_equals_actual_pck_entry']=generated.read_bytes()==entries[covered]
engine={}
for k,want in [('downloads/godot.zip','godot_zip_sha256'),('downloads/templates.tpz','templates_tpz_sha256'),('downloads/Godot_v4.6.3-stable_linux.x86_64','godot_engine_sha256'),('data/godot/export_templates/4.6.3.stable/web_nothreads_release.zip','web_release_template_sha256')]:
 r=row((R/k).read_bytes());assert r['sha256']==P[want],k;engine[k]=r
# Actual UID raw artifact retained as own diagnostic file, not modified.
uid='.godot/uid_cache.bin';assert uid in entries
p=O/'actual-pck-uid-cache.bin';p.write_bytes(entries[uid])
uid_row={'expected':expected[uid],'actual':row(entries[uid]),'raw_exact':actual[uid]==expected[uid],'generated_equals_actual_pck':(T/uid).read_bytes()==entries[uid]}
meta={k:row((R/k).read_bytes()) for k in ('import.log','import.exit','check-only.log','check-only.exit','check-roster.log','check-roster.exit','check-flag.log','check-flag.exit','export.log','export.exit','strict-audit.log','strict-audit.exit','main-ancestry-initial.json','main-ancestry-final.json')}
audit={'schema':'vc-r012d-failed-strict-audit-diagnostic-v2','scope':'FAILED UNQUALIFIED diagnostics only; never play, publish, or replace qualified prior pack','strict_audit_exit':strict_rc,'source_commit':P['source_commit'],'source_tree':P['source_tree'],'pins_sha256':H((D/'pins.json').read_bytes()),'source_1009_exact':True,'engine_rows':engine,'actual_pack':row(b),'expected_prior_pack':P['prior_pack'],'actual_pack_entry_count':len(actual),'expected_prior_entry_count':len(expected),'added':sorted(added),'removed':sorted(removed),'changed':changed,'unexpected_changed_outside_named_scene_set':sorted(set(changed)-set(P['canonical_scenes'])),'all_actual_entry_rows':actual,'all_30_named_scene_rows':scene_rows,'canonical_or_field_mismatches':mismatch,'covered_ram_diagnostic_files':covered_files,'uid':uid_row,'actual_build_logs_and_status':meta,'publication':False,'qualification':False}
(O/'FAILED-UNQUALIFIED-diagnostic.json').write_text(json.dumps(audit,sort_keys=True,indent=2)+'\n')
print('FAILED_UNQUALIFIED_DIAGNOSTICS_ONLY',row(b),'canonical_mismatches',mismatch)
