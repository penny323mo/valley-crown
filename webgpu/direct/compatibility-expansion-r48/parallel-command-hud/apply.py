#!/usr/bin/env python3
"""Exact additive R48 UI route over the frozen R47 parallel presentation stage."""
import hashlib,json,argparse
from pathlib import Path
HERE=Path(__file__).resolve().parent
PINS={
'parallel-art-stage-receipt-r47.json':'511499e2ca2de2eb30d677e19ac1ab152e503f29b40c3e0b98572f9b929fe92f',
'runtime/compatibility-parallel-host-r47-art.mjs':'01c94773dcfb80691decf8f3ccf0d9f0cafe59f8c5e71a78b8cd30b17c65a271',
'runtime/compatibility-six-interaction-r44.mjs':'f26602c7c6d0fba605983180aee0ec620f9f265881c6613d96b715b5b89b8119',
'runtime/boot_verified_parallel_r47_art.mjs':'9caf694a7726c6ed5d12a7908ae7a07dd47cedd78fecac0c0f84f3b0ab719118',
'frontier-six-r47-parallel-art-pilot.html':'b6827af42ef511ae1d62c8a68124894a1dfa1f7b8be607ce070a32a3ae4758ea',
'runtime/compatibility-parallel-authority-r46.mjs':'02317e05ed68a92fba2926bf41e275cd8139344e6fca4645699a1fc698ec48ac',
'runtime/actual-topology.mjs':'6f1795f981d4b130f51a9c8605facb99c050403f7646ca92fc5f8d1ce626543a',
}
HUD='compatibility-parallel-command-hud-r48.mjs'
def sha(b):return hashlib.sha256(b).hexdigest()
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('nonunique exact source anchor '+a[:100])
 return s.replace(a,b,1)
def transform_interaction(s):
 s=once(s,"import {current} from './compatibility-six-authority-r39.mjs';",f"import {{current}} from './compatibility-parallel-authority-r46.mjs';\nimport {{parseHudRows,sameCommand,mapIntent}} from './{HUD}';")
 s=once(s,"pending:h.pending,rally:h.rally};","pending:h.pending,rally:h.rally,hud:parseHudRows(raw)};")
 s=once(s," function send(c,command,releasedAt,releaseEvent){",''' // Only exact authorized native button or one bounded camera action.
 function pressHUD(e,intent){
  if(!e?.isTrusted||!intent||gesture)return deny('HUD untrusted or active gesture');
  const c=ctx(),t=now(),failure=eventFailure(c,t);
  if(failure)return deny(failure);
  let command=null;
  if(intent.kind==='command'){
   const row=c.surface.hud?.rows.find(x=>x.token===intent.row?.token);
   if(!sameCommand(row,intent.row))return deny('HUD native token changed');
   command={type:'command',token:row.token,expected:{kind:'native-command',action:row.action,label:row.label}};
  }else if(intent.kind==='map'){
   command=mapIntent(c.a,intent.world,project);
  }else if(intent.kind==='zoom'&&[.8,1.25].includes(intent.zoom)){
   command={type:'camera',pan:[0,0],zoom:intent.zoom,expected:{kind:'camera'}};
  }
  if(!command)return deny('HUD no eligible native action');
  send(c,command,t,eventTiming(e,t));return true;
 }
 function send(c,command,releasedAt,releaseEvent){''')
 s=once(s,"type:rest.type,at:rest.at??null,","type:rest.type,token:rest.token??null,at:rest.at??null,")
 s=once(s,"return {bind,unbind,close,toggle,observe,acknowledge,uiState()","return {bind,unbind,close,toggle,observe,acknowledge,pressHUD,hudState(){return {ready:ready(),pending:!!pending,lastReply:lastReply?{...lastReply}:null}},uiState()")
 return s
def transform_host(s):
 s=once(s,"import {createSixInteraction,parseNativeInputSurface} from './compatibility-six-interaction-r44.mjs';",f"import {{createSixInteraction,parseNativeInputSurface,ground,project}} from './compatibility-parallel-interaction-r48.mjs';\nimport {{mountParallelHud}} from './{HUD}';")
 s=once(s,'let nativeCallback=null,inputSurface=null,inputToggle=null,inputNote=null;','let nativeCallback=null,inputSurface=null,inputToggle=null,inputNote=null,hud=null,hudFault=null;')
 s=once(s,"if(inputNote)inputNote.textContent=i.enabled?(i.ready?'雙指移動／縮放（放手生效）・單指點選或框選':'同步原生畫面後才接收觸控'):'實際戰場預覽・可另開有限觸控';","if(inputNote)inputNote.textContent=i.enabled?(i.ready?'雙指移動／縮放・單指框選':'同步原生畫面後才接收觸控'):'實際戰場預覽・可另開有限觸控';\n  if(hud){try{const h=interaction.hudState();if(attempt?.shown&&!attempt.fault&&last?.active)hud.update(last,inputSurface,h,h.lastReply);else if(!hud.element.hidden)hud.clear();}catch(e){hudFault=String(e);hud.element.remove();hud=null;}}")
 s=once(s,"top:'8px',left:'8px',padding:'7px'","top:'max(46px, calc(env(safe-area-inset-top) + 46px))',left:'8px',padding:'4px',pointerEvents:'none'")
 s=once(s,"bottom:'12px',left:'10px',padding:'5px'","top:'55px',right:'10px',maxWidth:'45%',padding:'5px'")
 s=once(s,'arena.append(inputNote);inputUI();doc.body.append(arena);','arena.append(inputNote);try{hud=mountParallelHud(doc,arena,(e,intent)=>{interaction.pressHUD(e,intent);inputUI()},ground,project)}catch(e){hudFault=String(e)}inputUI();doc.body.append(arena);')
 s=once(s,"readOnly:!interaction.read().enabled,playable:false","hudMounted:!!hud,hudFault,readOnly:!interaction.read().enabled,playable:false")
 return s
def compose(base,out):
 base,out=Path(base),Path(out)
 if out.exists() or out.resolve().is_relative_to(base.resolve()):raise ValueError('fresh detached output required')
 for n,pin in PINS.items():
  if sha((base/n).read_bytes())!=pin:raise ValueError('exact input '+n)
 stage=json.loads((base/'parallel-art-stage-receipt-r47.json').read_text())
 if stage['route']!='frontier-six-r47-parallel-art-pilot.html' or stage['native_pack']['sha256']!='76e859804318be7ca2d238333530ef6ed36901759fd87147e75d6c2ac5bbc35b' or stage['native_manifest_sha256']!='2deb0e705d2fb0c1222621d683560e9f340ea63135234fbbd28b53bd3381f1a3':raise ValueError('exact parallel native stage')
 r=base/'runtime'
 files={
 'runtime/'+HUD:(HERE/HUD).read_text(),
 'runtime/compatibility-parallel-interaction-r48.mjs':transform_interaction((r/'compatibility-six-interaction-r44.mjs').read_text()),
 'runtime/compatibility-parallel-host-r48-hud.mjs':transform_host((r/'compatibility-parallel-host-r47-art.mjs').read_text()),
 'runtime/boot_verified_parallel_r48_hud.mjs':once((r/'boot_verified_parallel_r47_art.mjs').read_text(),"from './compatibility-parallel-host-r47-art.mjs'","from './compatibility-parallel-host-r48-hud.mjs'"),
 'frontier-six-r48-parallel-hud-pilot.html':once(once((base/'frontier-six-r47-parallel-art-pilot.html').read_text(),'boot_verified_parallel_r47_art.mjs','boot_verified_parallel_r48_hud.mjs'),'Parallel Fronts R47 Art Pilot','Parallel Fronts R48 Tactical HUD'),
 }
 if any((base/n).exists() for n in files):raise ValueError('additive routes only')
 out.mkdir(parents=True)
 for n,s in files.items():
  f=out/n;f.parent.mkdir(exist_ok=True,parents=True);f.write_text(s)
 result={'schema':'vc-r48-parallel-command-hud-compose/1','native_pack_unchanged':stage['native_pack'],'native_manifest_sha256':stage['native_manifest_sha256'],'prior_stage_sha256':PINS['parallel-art-stage-receipt-r47.json'],'new_files':{n:{'bytes':(out/n).stat().st_size,'sha256':sha((out/n).read_bytes())} for n in files},'scope':'source-only detached, no browser or actual gameplay/phone/deployment'}
 (out/'compose-receipt.json').write_text(json.dumps(result,indent=2)+'\n');return result
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('base');p.add_argument('out');a=p.parse_args();print(json.dumps(compose(a.base,a.out),indent=2))
