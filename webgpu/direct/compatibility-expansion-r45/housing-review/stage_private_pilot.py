#!/usr/bin/env python3
"""Future private route staging from actual separately exported and verified PCK.
Never writes R44/R45 or public route; creates a separate complete candidate.
"""
import argparse,hashlib,json,os,shutil
from pathlib import Path
from build_private_pilot import PINS,STEM
from prepare_sources import replace
HERE=Path(__file__).resolve().parent
OLD='64faffd16ea5d4c3ea97d3c3db4e61ce1e70eebca3d251a3f63f0c750421c4e1'
SHELL='840f1fd8db121940710cabb71e5403986ff3022739154c42142307064949f90d'
BASE_STAGE_PIN='955d8dd3d0edd2f5b9fbff2bbf2c3b208cd6f1d74a6fd955381060c5d7813e09'
PREPARED={
 'compatibility-six-host-r45-housing-pilot.mjs':'485d44c9a55c2021b2fae0d0b54a46ca78140d4cf91748093411ae849986c71b',
 'compatibility-six-interaction-r45-housing-pilot.mjs':'e287334eabf32922c34fd1cc0bbc581e243c87d464a574e987a2d11aa3176696',
 'compatibility-six-placement-r45-housing-pilot.mjs':'33e2e583b68df7ee074d06b5434992726d9571e38ceb7e1e0127fb8bcddf5a36',
 'compatibility-six-ground-preview-consumer-r45-housing-pilot.mjs':'0edbf40b07a64d79c0e0d7728f797617b843a5ecd04bec9ba50f4736438867ba',
}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def inspect_file(p,row):
 if p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:raise ValueError('export bytes mismatch '+str(p))
def stage(base,base_receipt,export,out):
 base=base.resolve();export=export.resolve();out=out.resolve()
 if out.exists() or out==base or base in out.parents or out in base.parents or export in out.parents or out in export.parents:raise ValueError('isolated fresh output required')
 shell=base/'frontier-six-r44.html'
 if sha(shell)!=SHELL or sha(base_receipt)!=BASE_STAGE_PIN:raise ValueError('R44 shell/source receipt mismatch')
 br=json.loads(base_receipt.read_text())
 if br.get('new_entry')!='frontier-six-r44.html' or br.get('private') is not True or br.get('public') is not False:raise ValueError('wrong base scope')
 for n,row in br['added'].items():inspect_file(base/n,row)
 for n,pin in {'compatibility-six-authority-r39.mjs':'02e773cdb05e1408a37c1a54fa6cc286327cc010886442c9ae0239237e29bceb','actual-topology.mjs':'6f1795f981d4b130f51a9c8605facb99c050403f7646ca92fc5f8d1ce626543a'}.items():
  if sha(base/'runtime'/n)!=pin:raise ValueError('base input pin '+n)
 build=export/'build-receipt.json';b=json.loads(build.read_text());target=export/'target-native-qualification.json'
 if b.get('schema')!='r45-housing-exact-native-export/1' or b.get('private') is not True or b.get('public') is not False or b.get('actual_export') is not True or b.get('stem')!=STEM:raise ValueError('unqualified export')
 if b.get('prior_r44_qualification_sha256')!=PINS['source_qualification'] or b.get('target_native_qualification_sha256')!=sha(target):raise ValueError('native source proof mismatch')
 t=json.loads(target.read_text());q=t.get('result',{})
 if not t.get('actual') or t.get('source_pins',{}).get('frontier_r44_current_ground_preview.gd')!=PINS['source_module'] or t.get('source_pins',{}).get('frontier_v21_crossroads_webgpu_bridge.gd')!=PINS['source_bridge'] or q.get('count')!=6 or q.get('paid') is not True or q.get('model_read_only') is not True or q.get('failures')!=[] or q.get('bank_before',[0,0])[1]-q.get('bank_after',[0,0])[1]!=45 or len(q.get('preview',{}).get('footprint',[]))!=13:raise ValueError('invalid target native proof')
 if b['source_pins'].get('frontier_v21_crossroads_webgpu_bridge.gd')!=PINS['source_bridge'] or b['source_pins'].get('frontier_r44_current_ground_preview.gd')!=PINS['source_module']:raise ValueError('native source pins differ')
 # Verify all actual output bytes, then permit reuse of old engine only if
 # its compiled JS/WASM/audio worklet bytes equal the new exact export.
 for n,row in b['outputs'].items():
  if '/' in n or '..' in n or not n.startswith(STEM+'.'):raise ValueError('unexpected export file')
  inspect_file(export/n,row)
 for suffix in ('js','wasm','audio.position.worklet.js','audio.worklet.js'):
  inspect_file(base/('frontier-six-r39.'+suffix),b['outputs'][STEM+'.'+suffix])
 pack=b['outputs'][STEM+'.pck'];ph=pack['sha256']
 if ph==OLD or len(ph)!=64 or any(c not in '0123456789abcdef' for c in ph):raise ValueError('old or invalid PCK')
 if sha(base/'frontier-six-r39.pck')!=OLD:raise ValueError('wrong native base')
 ppath='frontier-six-r45-housing-'+ph+'.pck'
 m={'schema':'r45-private-six-housing-pilot/1','private':True,'public':False,'executable':'frontier-six-r39','pack':{'path':ppath,**pack},'sourceModuleSha256':PINS['source_module'],'sourceBridgeSha256':PINS['source_bridge'],'sourceQualificationSha256':PINS['source_qualification'],'buildReceiptSha256':sha(build),'targetNativeQualificationSha256':sha(target)}
 for n,pin in PREPARED.items():
  if sha(HERE/'prepared'/n)!=pin:raise ValueError('reviewed source pin mismatch '+n)
 # Inherit only exact private base package. New source + pack filenames
 # are exclusive; never modify existing route contents/category source.
 shutil.copytree(base,out,copy_function=os.link)
 with (export/(STEM+'.pck')).open('rb') as src,(out/ppath).open('xb') as dst:shutil.copyfileobj(src,dst)
 manifest=out/'housing-pilot-manifest.json'
 with manifest.open('x') as f:f.write(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 for n in PREPARED:
  s=(HERE/'prepared'/n).read_text()
  if n=='compatibility-six-placement-r45-housing-pilot.mjs':s=replace(s,'const QUALIFIED_NATIVE_PACK_SHA256=null;',f"const QUALIFIED_NATIVE_PACK_SHA256='{ph}';")
  with (out/'runtime'/n).open('x') as f:f.write(s)
 boot=replace((HERE/'boot_verified_housing.mjs').read_text(),'__PILOT_MANIFEST_SHA__',sha(manifest))
 with (out/'runtime/boot_verified_housing.mjs').open('x') as f:f.write(boot)
 html=replace(shell.read_text(),'<script type="module">import {installSixHost} from \'./runtime/compatibility-six-host-r44.mjs\';installSixHost();</script>','<!-- Dedicated verified housing pilot boot; no default native host -->')
 html=replace(html,'engine.startGame({',"import('./runtime/boot_verified_housing.mjs').then(({bootVerifiedHousing})=>bootVerifiedHousing(engine,{")
 html=replace(html,'}).then(() => {','})).then(() => {')
 # Config names exact active pack rather than keeping stale old fileSizes.
 html=replace(html,'"frontier-six-r39.pck":58262604',json.dumps(ppath)+':'+str(pack['bytes']))
 html=replace(html,'"executable":"frontier-six-r39",','"executable":"frontier-six-r39","mainPack":'+json.dumps(ppath)+',')
 with (out/'frontier-six-r45-housing-pilot.html').open('x') as f:f.write(html)
 receipt={'schema':'r45-housing-private-stage/1','manifest_sha256':sha(manifest),'actual_export':True,'browser':False,'public':False,'route':'frontier-six-r45-housing-pilot.html','files':{n:sha(out/'runtime'/n) for n in PREPARED},'pack':m['pack']}
 with (out/'housing-pilot-stage-receipt.json').open('x') as f:f.write(json.dumps(receipt,indent=2)+'\n')
 return receipt
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('base',type=Path);p.add_argument('base_receipt',type=Path);p.add_argument('export',type=Path);p.add_argument('out',type=Path);a=p.parse_args();print(json.dumps(stage(a.base,a.base_receipt,a.export,a.out),indent=2))
