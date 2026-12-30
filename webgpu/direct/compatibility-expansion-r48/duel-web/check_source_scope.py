#!/usr/bin/env python3
"""Read-only source/static contract checks. Neither native/export/stage execution."""
import ast,importlib.util,sys,json,hashlib
from pathlib import Path
H=Path(__file__).resolve().parent;sys.dont_write_bytecode=True
BASE=Path('/tmp/vc-r38-work/native/project');ROUTE=Path('/tmp/vc-r47-prep/two-player-map')
def load(n):
 spec=importlib.util.spec_from_file_location(n,H/n);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
m=load('duel-export-r48.py');s=load('duel-stage-r48.py')
checks=[]
def check(n,c):
 assert c,n
 checks.append(n)
for f in [*H.glob('*.py')]:ast.parse(f.read_text())
check('exact original pinned 1v1 native dependencies',all(m.sha(BASE/n)==d for n,d in m.BASE.items()))
check('all eight exact new R47 native source pins',all(m.sha(ROUTE/n)==d for n,d in m.PINS.items()))
check('actual historical proof/audit bytes pinned but new proof not claimed',m.sha(ROUTE/'audit-result.json')==m.AUDIT and json.loads((ROUTE/'audit-result.json').read_text())['actual_prior_native_row']['count']==2)
check('exact original source project config and preset pins',m.sha(BASE/'project.godot')==m.PROJECT and m.sha(BASE/'export_presets.cfg')==m.PRESET)
p,pr=m.config((BASE/'project.godot').read_text(),(BASE/'export_presets.cfg').read_text())
check('pure in-memory route replacement exact config anchor',('run/main_scene="'+m.SCENE+'"') in p and p.count('run/main_scene=')==1 and 'variant/thread_support=false' in pr and 'progressive_web_app/enabled=false' in pr and 'proof_duel_native.gd,proof_duel_native.gd.uid' in pr)
b=(ROUTE/'frontier_r47_duel_render_bridge.gd').read_text();v=(ROUTE/'frontier_r47_duel_view.gd').read_text()
check('native source expressly denies terrain atlas and native draw lease',all(x in b for x in ['func _set_terrain_art','func _native_draw_opted()->bool:return false','"terrain_pbr_admitted":false','"host_native_draw_lease":false']))
check('JS host exact identity matches actual native mount requirements',all(x in b and x in (H/'duel-authority-r48.mjs').read_text() for x in [m.PROFILE,m.GEOMETRY,m.MODEL,'r47-duel-current-core']))
check('native view denies old saves/recovery',all(x in v for x in ['func restore_realm_session(_text:String)->bool:return false','func external_viewport_resume_from_bridge()->bool:return false','func external_viewport_recovery_snapshot()->Dictionary:return {}']))
check('new route proof exactly 22 planned native assertions',(ROUTE/'proof_duel_native.gd').read_text().count('check(')-1==22)
try:m.validate_route({'pass':True})
except ValueError:check('fabricated partial proof rejected',True)
else:raise AssertionError('partial proof accepted')
check('reviewed source stage pins exact',m.sha(H/'duel-export-r48.py')==s.EXPORT_TOOL_SHA and all(m.sha(H/n)==d for n,d in s.WEB_PINS.items()))
host=(H/'duel-host-r48.mjs').read_text();boot=(H/'boot-verified-duel-r48.mjs').read_text()
check('native canvas no callback storage/dispatch or renderer',all(x not in host for x in ['createElement','getContext','addEventListener','localStorage','sessionStorage','_ignoredCallback(']) and 'commandsForwarded:0' in host)
check('verified same buffer boot no implicit startGame', 'preloadFile(buf,m.pack.path)' in boot and "args:['--main-pack',m.pack.path]" in boot and 'engine.startGame(' not in boot and "redirect:'error'" in boot and "cache:'no-store'" in boot)
result={'pass':True,'checks':len(checks),'cases':checks,'scope':'lightweight exact source pins and pure in-memory config anchors; no actual Godot, export, browser, stage, device or native proof execution'}
print(json.dumps(result,sort_keys=True))
