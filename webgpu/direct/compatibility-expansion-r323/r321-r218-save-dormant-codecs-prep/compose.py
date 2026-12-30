#!/usr/bin/env python3
"""Exact source-only dormant codec plan on actual R321; no materialization."""
from pathlib import Path
import hashlib,json,re
D=Path(__file__).resolve().parent;W=D.parent;B=W/'vc-r321-integrated-private-source';P=B/'project'
def need(v,m):
 if not v:raise RuntimeError('HOLD '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def load(p,h):
 need(sha(p)==h,'pin '+str(p));return json.loads(p.read_text())
def dump(p,o):p.write_text(json.dumps(o,sort_keys=True,indent=2)+'\n')
a=load(B/'actual-import-receipt.json','9a217f9e6301b2b29dda262cfe365d0be2a526b932d2af23693a9a8e29b37a20');b=load(B/'source-receipt.json','8836c69adcc54bb3a89d309d46a6b7767cff78edede7979d3eb96c81c10dfb2b');need(a['actual_import_exit']==0 and a['changed_imports']=={} and a['source_receipt_sha256']==sha(B/'source-receipt.json') and b['actual_materialization'] and a['shared_mutable_inode_count']==0,'exact actual R321 closure')
src=load(B/'actual-source-files.json',a['source_files_sha256']);imp=load(B/'actual-import-files.json',a['import_files_sha256']);full=load(B/'actual-full-files.json',a['full_files_sha256']);need(len(src)==2643 and len(imp)==810 and len(full)==3545 and src=={k:v for k,v in full.items() if not k.startswith('.godot/')} and imp=={k:v for k,v in full.items() if k.startswith('.godot/imported/')},'actual R321 source/import/full ledgers')
phases=[('vc-r218-save-geometry-finite-stock-prep','d53479fdee7f8d8e927dbf6c607a9b4a86899a34d04e6a47017adccfd71b0f87','c7f364c3f49f0ed1aa6d44c072230e9293d21a69a32c154f60eafd72848988f6'),('vc-r218-save-actor-site-state-prep','507b78ffb3a2fa838f1e07608d9b10a07db685fd3fc457743e20fe30df51d661','9f9580e1a262457ef10cd7510df5c7b43be9960c18681d07335ef75a38de15bd'),('vc-r218-save-ai-fog-view-prep','2b39b6b46b59ad4714d3918745d43f4116539a2b3a3dd931009550272d3dade8','7d499bf566e6b01abd7e9de1af980d1b8152ff2add04d9e9c09091865996d395'),('vc-r218-save-full-session-stage-prep','3d6543e7a8b9fca2d7b16021e735b68545ffd3a8367db78ed5b8b8daac865081','c797632f47e23d9e8d83203e6dd2a0b3dd13deec12a0c8777a8d828c8fda049f')]
rows={};pins={};sources={}
for dirname,rh,fh in phases:
 d=W/dirname;r=load(d/'source-receipt.json',rh);k=r['candidate_new_source_path'];f=d/k
 need(r['source_only'] and r['candidate_not_integrated'] and r['candidate_uid_not_created'] and not r['actual_import'] and not r['actual_runtime'] and not r['durable_save_qualified'] and sha(f)==fh==r['candidate_new_source_sha256'],'exact dormant source '+k)
 need(k not in src and k+'.uid' not in src and not (P/k).exists() and not (P/(k+'.uid')).exists(),'no existing path collision '+k)
 rows[k]={'sha256':fh,'bytes':f.stat().st_size,'source':str(f.relative_to(W)),'phase_receipt_sha256':rh};pins[str((d/'source-receipt.json').relative_to(W))]=rh;sources[k]=f.read_text()
 if dirname==phases[-1][0]:
  previous=r['unchanged_actual_source_pins']
  review=load(D/'rebase-review.json','1a1c4c66a47f3b689e897ced8aff9c4f14250323cd2f07599b62590202e22be6')
  former=load(W/'vc-r308-integrated-private-source'/'actual-source-files.json','9188190547ebfdd7a266e18ef2ea23ef82d232437ff8a8f82fae1785b7450bd3')
  need({k:{'old':former.get(k),'new':src.get(k)} for k in sorted(set(former)|set(src)) if former.get(k)!=src.get(k)}==review['actual_source_delta'],'exact reviewed R308→R321 delta')
  revised={n:src[n] for n in previous if src[n]!=previous[n]}
  need(set(revised)=={'frontier_r122_cinematic_direct_title.gd','frontier_r158_native_title_modes.gd','frontier_r306_six_fort_caps.gd','frontier_r46_parallel_fronts_view.gd'},'only four critical presentation pin changes')
  critical={n:src[n] for n in previous}
  critical['frontier_r316_six_worker_wool.gd']=src['frontier_r316_six_worker_wool.gd']
  need(all(src[n]==h==sha(P/n) for n,h in critical.items()),'exact live R321 source chain guarded')
  need(all(former[n]==previous[n] for n in previous),'prior R308 phase4 source pin chain')
need(len(rows)==4,'exact four scripts')
# Static preload dependency audit: existing exact R321 resources or earlier
# declared dormant components. No new scene, autoload, title/router or script
# registration; project.godot and all actual source files unchanged.
order=list(rows);deps={}
for i,k in enumerate(order):
 text=sources[k];ds=re.findall(r'preload\("res://([^" ]+)"\)',text);need(ds and all(n in src or n in order[:i] for n in ds),'closed earlier script preload dependencies '+k)
 need(all(n in rows or sha(P/n)==src[n] for n in ds),'actual preload dependency bytes '+k)
 need('func _ready(' not in text and 'extends RefCounted' in text and 'FileAccess.open(' not in text and 'DirAccess' not in text and 'JavaScriptBridge' not in text,'dormant no scene or file writes '+k)
 deps[k]=ds
# Ensure original R321 has no references into the new candidate names via
# project/scene/source. Scan actual text only; no large asset reads.
need('project.godot' in src and sha(P/'project.godot')==src['project.godot'],'exact project autoload/main scene retained')
for n in src:
 if not n.endswith(('.gd','.tscn','.godot','.cfg')):continue
 t=(P/n).read_text(errors='replace')
 need(not any(k in t for k in rows),'existing source must not activate new component '+n)
pre=src|{k:r['sha256'] for k,r in rows.items()};pre_full=full|{k:r['sha256'] for k,r in rows.items()}
for name,data in [('source',pre),('import',imp),('pre-import-full',pre_full)]:dump(D/('expected-'+name+'-files.json'),data)
uid=sorted(k+'.uid' for k in rows)
need(len(pre)==2647 and len(pre_full)==3549 and len(imp)==810 and len(uid)==4,'expected exact dormant source and sidecar arithmetic')
proof=D/'proof_r218_detached_session_external.gd';need('extends SceneTree' in proof.read_text() and 'FileAccess.WRITE' not in proof.read_text() and 'v.advance_one();v.refresh(0.0)' in proof.read_text(),'external read-only actual native witness draft')
dump(D/'source-receipt.json',{'schema':'vc-r321-dormant-r218-four-save-codecs-source-only-overlay/1','public':False,'source_only':True,'actual_materialization':False,'actual_import':False,'actual_parser':False,'actual_runtime':False,'actual_cold_restore':False,'durable_save_qualified':False,'base':str(P),'base_actual_import_receipt_sha256':sha(B/'actual-import-receipt.json'),'base_source_receipt_sha256':sha(B/'source-receipt.json'),'base_source_files_sha256':a['source_files_sha256'],'base_import_files_sha256':a['import_files_sha256'],'base_full_files_sha256':a['full_files_sha256'],'new_source':rows,'source_component_receipt_pins':pins,'unchanged_existing_source_count':len(src),'unchanged_existing_import_count':len(imp),'existing_source_changes':{},'new_source_sidecar_paths_expected_on_future_successful_import':uid,'new_sidecar_contents_unknown_until_actual_import':True,'expected_pre_import_source_count':2647,'expected_pre_import_full_count':3549,'expected_post_import_source_count_if_exact_uid_creation':2651,'expected_post_import_full_count_if_only_expected_uid_and_same_cache_paths':3553,'expected_post_import_import_count':810,'expected_new_import_paths':[],'expected_source_files_sha256':sha(D/'expected-source-files.json'),'expected_import_files_sha256':sha(D/'expected-import-files.json'),'expected_pre_import_full_files_sha256':sha(D/'expected-pre-import-full-files.json'),'static_preload_dependencies':deps,'existing_reference_scan_no_activation':True,'static_parse_audit_only':True,'critical_actual_source_pins':critical,'critical_revised_presentation_pins':revised,'reviewed_rebase_sha256':sha(D/'rebase-review.json'),'wire_codec_bytes_unchanged':True,'external_witness_not_project_resource':str(proof.relative_to(W)),'external_witness_sha256':sha(proof),'external_witness_actual_run':False,'materializer_recipe_sha256':sha(D/'materialize.py'),'materializer_recipe_not_invoked':True,'scope':'Add exactly four dormant RefCounted GDScript resources only, no scene/autoload/router/title/UI/slot/export activation, no existing source edits. Future isolated preimport apply recipe requires exact independent base; expect precisely four new Godot UID path names, actual content and parser/import still unknown. External native witness never writes files; isolated native view opens and progresses actual model/AI, compares canonical original vs reconstructed continuation and fog, optionally consumes exact serialized private temp bytes in a fresh process with expected final hashes. No actual prove, no live swap, no durable save claim.'})
print('R321_DORMANT_SAVE_CODEC_SOURCE_ONLY',sha(D/'source-receipt.json'),len(rows),len(pre),len(imp),len(pre_full),len(uid))
