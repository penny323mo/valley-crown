#!/usr/bin/env python3
"""Future one-shot exact native proof then Web export. Never invoked here.
Only fresh isolated copies, no R39 patch or other map/slot mutation."""
import argparse,hashlib,importlib.util,json,math,os,re,shutil,subprocess,tempfile,time
from pathlib import Path
STEM='frontier-duel-r48'
SCENE='res://frontier_r47_duel_view.tscn'
PROFILE='vc-r47-crossroads-duel-two/1'
GEOMETRY='v15_civic_crossroads_2p_geometry_v1'
MODEL='v17_civic_crossroads_timber_model_2p_v1'
SAVE='fresh_only_codec_unqualified'
GODOT='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
TEMPLATE='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
SOURCE=(1833,'93c9ab6f83ffc72e0b1b4b442c69249102da6aff1a85a5213764396dbb6182dd')
IMPORT=(458,'87def4e2a3ed90ef48d2fadfd4b3df58627513842f8fecd497e7bab346b9ff4d')
PROJECT='6886bb9d3549bb35b5dfd72630a34c993daff4bbb1cd857989b6b95d5e8db0bb'
PRESET='89d211e102cbc2d5173cc96cc3b7656f7b450240ac7411d2247fd0d67633cb26'
AUDIT='678fe18a9cc97ba2332e5345a1124a4a5ddf3e2429cf1877bcbbbae6352931b0'
INSPECTOR='e1fa3b477a5a02feb3c51fe19c25daf863b1ccec2c4037ac4f7f7149e1290d3e'
PINS={
 'frontier_r47_duel_pause.gd':'c4ffd99efe8eb8a7b5051b5f78c2d0105942ad8504cb6be839a895fc231de134',
 'frontier_r47_duel_private.gd':'b50d78aec12b71aa3f823d58334c081e9c8e208e8e333b441b3db44a3a6e7832',
 'frontier_r47_duel_render_bridge.gd':'524dacc3e8544f9a788fdecd5fc74e77d4315aa754efabf930da5e38d9da5e64',
 'frontier_r47_duel_scope.gd':'100b689f450a654fd08cce41af0745872f9dd9bd219edba816910107fe90813d',
 'frontier_r47_duel_slot_fence.gd':'fa4ce3473936af6cab89fc11e780b6f950584c1c29b2b1053e3769c8e2ff2ec8',
 'frontier_r47_duel_view.gd':'d2a3bc676e2f9c01aaf16d8dfbf1615f4d5406e5a7f74065eddf9425079f6458',
 'frontier_r47_duel_view.tscn':'1a1e4a937b9741f0a753dae091a7b6c6f98767b564f3fa638ff760720218d4f4',
 'proof_duel_native.gd':'0e70ff2e62d7c5ed1d487abe6c805ea9192d7af69cfa408151d6cca46fd52ee9',
}
BASE={
 'frontier_v17_civic_crossroads_timber_match.gd':'0067e929f598c4965dbc77e09d9e6863789622821b675683e93a796165016691',
 'frontier_v15_civic_crossroads_geometry.gd':'069e68047125c57ee9dd2617f089ef75e8df406d793031b72ad38e04b4204aa1',
 'frontier_v19_civic_crossroads_timber_secure_composition_ai.gd':'a15bac73c5f4d1e38b2513ee3e03d63f574a1c43e2e789d6cd754c0af9ad3004',
 'frontier_v21_crossroads_webgpu_bridge.gd':'6a681ab5b95933798e414f7fc2e0cc111c83b106a14832aac9f203948c42065b',
 'frontier_v22_tevy_settlement_authority.gd':'5e9d349bf9d78e0aea8d196aaf7212bd81c08e59d5aaf1e2ef65561923bb0ec8',
 'frontier_v22_current_stock_art_authority.gd':'c44683ff6d177abc7790e8d4deb3e381b1eb35920f62ab81464caab85f9e0de4',
 'frontier_v23_nonwood_stock_art_authority.gd':'937b9a63abfa3dcdf6abf536623dfe2fb1d255ca321d9cc04d7e44b3bff72229',
 'frontier_v15_civic_crossroads_product_preview_view.gd':'42e5db3d64f4b0a484cdb6edc4aea9488118a3091b26c701241431ef2d561815',
}
OLD={'0616db4e0882823b6ba0ee48b5330f28af03edc60d1f8c1f2cf00d5dfdc5c344','76da90a818d737acc245372431afaefec2603c7ebba2c14532daf239c594effe','64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1','76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b'}
OUTS={STEM+'.'+x for x in ['html','pck','wasm','js','audio.position.worklet.js','audio.worklet.js','apple-touch-icon.png','icon.png','png']}
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def rec(p):return {'bytes':Path(p).stat().st_size,'sha256':sha(p)}
def claim(p,d):
 if Path(p).is_symlink() or sha(p)!=d:raise ValueError('exact SHA mismatch '+str(p))
def dump(p,obj):Path(p).write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('exact anchor '+a)
 return s.replace(a,b,1)
def manifest(root,imported=False):
 rows={}
 for f in root.rglob('*'):
  if f.is_symlink():raise ValueError('symlink '+str(f))
  if not f.is_file():continue
  r=f.relative_to(root)
  if imported:
   if not str(r).startswith('.godot/imported/'):continue
  elif any(q.startswith('.') for q in r.parts):continue
  rows[str(r)]=sha(f)
 raw=''.join(f'{n}\0{d}\n' for n,d in sorted(rows.items())).encode()
 return len(rows),hashlib.sha256(raw).hexdigest()
def config(project,preset):
 project=once(project,'run/main_scene="res://frontier_v37_food_access_view.tscn"','run/main_scene="'+SCENE+'"')
 if 'variant/thread_support=false' not in preset or 'progressive_web_app/enabled=false' not in preset or 'script_export_mode=2' not in preset or 'proof_duel_native.gd' in preset:raise ValueError('Web preset scope')
 preset,n=re.subn(r'(?m)^exclude_filter="([^"\n]+)"$',r'exclude_filter="\1,proof_duel_native.gd,proof_duel_native.gd.uid"',preset)
 if n!=1:raise ValueError('exclude proof anchor')
 return project,preset
def validate_route(q):
 if q.get('pass') is not True or q.get('checks')!=22 or q.get('failures')!=[]:raise ValueError('all 22 new actual native checks required')
 m=q.get('mount',{});o=q.get('opening',{});h=q.get('paid_native_housing',{})
 if not all(m.get(k) is True for k in ['entry','controller','precinct','grand_controls','storehouse','rebuild','pause_mount','bound_controller','view_scope','no_legacy_save_button']) or m.get('error')!='':raise ValueError('native title/mount')
 if o.get('model')!=MODEL or o.get('geometry')!=GEOMETRY or o.get('session')!=1 or o.get('map_hidden_violations')!=0 or not all(type(o.get(k)) is int and o[k]>0 for k in ['actors','keeps','stocks','settlements','wood_rows','food_ore_rows','wire_bytes']):raise ValueError('native opening')
 if o['wire_bytes']>=2*1024*1024 or o['keeps']>2 or type(o.get('tick')) is not int or o['tick']<0 or q.get('end_tick')!=o['tick']+1 or o.get('camera_size')!=31 or not math.isclose(q.get('camera_after',0),27.9,abs_tol=.001):raise ValueError('native camera/tick')
 b=h.get('before');a=h.get('after');plot=h.get('plot')
 if not all(isinstance(x,list) and len(x)==3 and all(type(y) is int and y>=0 for y in x) for x in [b,a]) or b[1]-a[1]!=45 or b[0]!=a[0] or b[2]!=a[2] or not isinstance(plot,list) or len(plot)!=2 or not all(type(i) is int and abs(i)<98 for i in plot) or type(h.get('site')) is not int or h['site']<0 or type(h.get('worker')) is not int or h['worker']<0:raise ValueError('actual paid house proof')
 return q
def generated_config(html,files):
 cfgs=re.findall(r'const GODOT_CONFIG = (\{[^\n]+\});',html)
 if len(cfgs)!=1 or 'const GODOT_THREADS_ENABLED = false;' not in html:raise ValueError('exact no-thread exported HTML')
 c=json.loads(cfgs[0]); sizes=c.get('fileSizes',{})
 if c.get('executable')!=STEM or c.get('mainPack',STEM+'.pck')!=STEM+'.pck' or sizes.get(STEM+'.pck')!=files[STEM+'.pck']['bytes'] or sizes.get(STEM+'.wasm')!=files[STEM+'.wasm']['bytes'] or c.get('experimentalVK') is not False or c.get('serviceWorker') or c.get('args')!=[]:raise ValueError('wrong exact loader')
 return c
def inspect_pack(path,inspector):
 claim(inspector,INSPECTOR)
 spec=importlib.util.spec_from_file_location('exact_pack_inspector',inspector);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
 p=mod.Pack(path);blob=p.read('project.binary',2*1024*1024);c=mod.project_config(blob)
 if c.get('application/run/main_scene')!=SCENE or c.get('rendering/renderer/rendering_method')!='gl_compatibility' or c.get('rendering/renderer/rendering_method.mobile')!='gl_compatibility':raise ValueError('actual packed native scene/backend')
 packed=p.remap(SCENE.removeprefix('res://'));data=p.read(packed,2*1024*1024)
 if not data.startswith(b'RSRC') or b'res://frontier_r47_duel_view.gd' not in data:raise ValueError('actual packed scene script')
 scripts={}
 for n in [x for x in [*PINS,*BASE] if x.endswith('.gd') and x!='proof_duel_native.gd']:
  fn=p.remap(n);bb=p.read(fn,8*1024*1024)
  if not fn.endswith('.gdc') or not bb.startswith(b'GDSC'):raise ValueError('compiled script '+n)
  scripts[n]={'remap':fn,'bytes':len(bb),'sha256':hashlib.sha256(bb).hexdigest()}
 if any('proof_duel_native' in n or 'frontier_r46_parallel' in n or 'frontier_r47_parallel' in n for n in p.entries):raise ValueError('unexpected new proof/other route resource in duel-only export')
 return {'schema':'vc-r48-duel-packed-resource-proof/1',**p.header,'project_binary_sha256':hashlib.sha256(blob).hexdigest(),'main_scene':SCENE,'renderer':'gl_compatibility','packed_scene':{'path':packed,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)},'compiled_scripts':scripts}
def build(a):
 base,route,godot,template,out,inspector=[Path(getattr(a,n)).resolve() for n in ['base','route','godot','template','out','inspector']]
 if out.exists() or any(out==p or out in p.parents or p in out.parents for p in [base,route,godot,template,inspector]):raise ValueError('separate fresh output')
 for p,d in [(godot,GODOT),(template,TEMPLATE),(inspector,INSPECTOR),(route/'audit-result.json',AUDIT)]:claim(p,d)
 for n,d in PINS.items():claim(route/n,d)
 for n,d in BASE.items():claim(base/n,d)
 if manifest(base)!=SOURCE or manifest(base,True)!=IMPORT:raise ValueError('exact original R38 source/import cache')
 out.mkdir()
 with tempfile.TemporaryDirectory(prefix='vc-r48-duel-web-') as x:
  tmp=Path(x);clone=tmp/'project';shutil.copytree(base,clone)
  claim(clone/'project.godot',PROJECT);claim(clone/'export_presets.cfg',PRESET)
  for n,d in PINS.items():
   with (route/n).open('rb') as r,(clone/n).open('xb') as w:shutil.copyfileobj(r,w)
   claim(clone/n,d)
  p=clone/'project.godot';e=clone/'export_presets.cfg';pc,ec=config(p.read_text(),e.read_text());p.write_text(pc);e.write_text(ec)
  transformed={'project.godot':sha(p),'export_presets.cfg':sha(e)}
  t=tmp/'data'/'godot/export_templates/4.6.3.stable';t.mkdir(parents=True);shutil.copyfile(template,t/'web_nothreads_release.zip')
  for d in ('config','cache'):(tmp/d).mkdir()
  env=dict(os.environ,XDG_DATA_HOME=str(tmp/'data'),XDG_CONFIG_HOME=str(tmp/'config'),XDG_CACHE_HOME=str(tmp/'cache'))
  begin=time.monotonic();log=out/'target-native-route.log'
  with log.open('x') as f:subprocess.run([str(godot),'--headless','--path',str(clone),'--script','res://proof_duel_native.gd'],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=180,check=True)
  lines=[l.split('R47_DUEL_ROUTE_PROOF ',1)[1] for l in log.read_text().splitlines() if 'R47_DUEL_ROUTE_PROOF ' in l]
  if len(lines)!=1:raise ValueError('one actual native proof marker')
  result=validate_route(json.loads(lines[0]))
  target={'schema':'vc-r48-target-duel-native-proof/1','actual_native':True,'engine_sha':GODOT,'process_exit':0,'source_pins':PINS,'base_source_pins':BASE,'prior_audit_sha256':AUDIT,'run_log_sha256':sha(log),'wall_seconds':round(time.monotonic()-begin,3),'result':result}
  dump(out/'target-native-qualification.json',target)
  for n,d in {**PINS,**BASE,**transformed}.items():claim(clone/n,d)
  with (out/'export.log').open('x') as f:subprocess.run([str(godot),'--headless','--path',str(clone),'--export-release','Web',str(out/(STEM+'.html'))],env=env,stdout=f,stderr=subprocess.STDOUT,timeout=240,check=True)
  files={q.name:rec(q) for q in out.glob(STEM+'.*') if q.is_file()}
  if set(files)!=OUTS or files[STEM+'.pck']['sha256'] in OLD:raise ValueError('wrong new export closure')
  generated_config((out/(STEM+'.html')).read_text(),files)
  packed=inspect_pack(out/(STEM+'.pck'),inspector);dump(out/'packed-resource-proof.json',packed)
  for n,d in {**PINS,**BASE,**transformed}.items():claim(clone/n,d)
  if manifest(base)!=SOURCE or manifest(base,True)!=IMPORT:raise ValueError('original source changed')
  receipt={'schema':'vc-r48-private-duel-native-export/1','actual_export':True,'private':True,'public':False,'browser':False,'stem':STEM,'main_scene':SCENE,'profile':PROFILE,'geometry':GEOMETRY,'model':MODEL,'save_mode':SAVE,'native_canvas_only':True,'terrain_pbr_admitted':False,'source_pins':PINS,'base_source_pins':BASE,'transformed':transformed,'prior_audit_sha256':AUDIT,'target_native_qualification_sha256':sha(out/'target-native-qualification.json'),'packed_resource_proof_sha256':sha(out/'packed-resource-proof.json'),'r38_source_pin':SOURCE,'r38_import_pin':IMPORT,'tool_sha':GODOT,'template_sha':TEMPLATE,'native_proof_runs':1,'export_runs':1,'export_log_sha256':sha(out/'export.log'),'outputs':files}
  dump(out/'export-receipt.json',receipt)
 return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ['base','route','godot','template','out','inspector']:p.add_argument('--'+n,required=True,type=Path)
 print(json.dumps(build(p.parse_args()),indent=2))
