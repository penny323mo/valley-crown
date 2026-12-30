"""R55 mobile HUD host source overlay. No path/pack/route/renderer changes."""
import hashlib,json
from pathlib import Path
BASE_SHA='933640c18b1919631052a48c2581fe2712e7e74006757bf531c40d961583dffc'
BASE=Path('/tmp/vc-r54-parallel-private/runtime/compatibility-parallel-host-r54-hq.mjs')
ROOT=Path(__file__).resolve().parent

def transform_host(source):
    def change(old,new):
        nonlocal source
        if source.count(old)!=1:raise ValueError('R55 host expected one exact anchor: '+old[:100])
        source=source.replace(old,new)
    change("import {mountParallelHud} from './compatibility-parallel-command-hud-r48.mjs';","import {mountParallelHud} from './compatibility-parallel-mobile-hud-r55.mjs';")
    change("inputToggle.textContent=i.enabled?'停止觸控試玩':'啟用觸控試玩'","inputToggle.textContent=i.enabled?'停用觸控':'啟用觸控'")
    change("h.pending?'等候原生回應':h.reason==='no unambiguous eligible native action'?'目標不清楚・請點模型底部或返回原生（未送指令）':i.ready?'點選・採集／進攻明確目標・框選・雙指移動':'同步原生畫面後才接收觸控'):'實際戰場預覽・可另開有限觸控'","h.pending?'等待原生回應':h.reason==='no unambiguous eligible native action'?'目標不清楚・未發送指令':i.ready?'點選／框選・雙指移動':'等待原生畫面同步'):'原生戰局運行中 · 可啟用有限觸控'")
    change("hudFault=String(e);hud.element.remove();hud=null;","hudFault=String(e);hud.dispose?.();hud.element.remove();hud=null;")
    change("status.textContent=r?.actualFrame?'同步六人原生戰場・Tick '+r.tick+'・已渲染 '+(r.rendered?.length??0)+'・未有來源 '+(r.missingCount??0):'載入已核實美術…';","status.textContent=r?.actualFrame?'六人戰場 · 同步預覽':'載入已核實美術…';status.title=r?.actualFrame?'Tick '+r.tick+' · 已渲染 '+(r.rendered?.length??0)+' · 未有來源 '+(r.missingCount??0):'';")
    change("top:'max(46px, calc(env(safe-area-inset-top) + 46px))',left:'8px',padding:'4px',pointerEvents:'none',color:'#efdeb2',background:'#17231fdd',font:'13px system-ui',border:'1px solid #b59a62'","top:'max(53px, calc(env(safe-area-inset-top,0px) + 51px))',left:'max(8px,calc(env(safe-area-inset-left,0px) + 5px))',padding:'3px 7px',pointerEvents:'none',color:'#efdeb2',background:'#17231fbb',font:'600 11px system-ui',border:'1px solid #b59a6288',borderRadius:'3px'")
    change("close.textContent='返回原生戰局';Object.assign(close.style,{position:'absolute',right:'10px',bottom:'10px',minHeight:'44px',padding:'8px 12px',background:'#25352c',color:'#f9e4aa',border:'1px solid #b59a62',font:'bold 13px system-ui'});","close.textContent='返回戰局';close.setAttribute('aria-label','返回原生戰局');Object.assign(close.style,{position:'absolute',right:'max(8px,calc(env(safe-area-inset-right,0px) + 5px))',top:'max(7px,calc(env(safe-area-inset-top,0px) + 5px))',minHeight:'44px',minWidth:'92px',padding:'8px 9px',background:'linear-gradient(145deg,#4a5544,#202c24)',color:'#f9e4aa',border:'1px solid #b59a62',borderRadius:'3px',font:'bold 12px system-ui',boxShadow:'0 2px 6px #0b130db0',touchAction:'manipulation',zIndex:'4'});")
    change("inputToggle.textContent='啟用觸控試玩';inputToggle.disabled=true;","inputToggle.textContent='啟用觸控';inputToggle.disabled=true;")
    change("Object.assign(inputToggle.style,{position:'absolute',right:'10px',top:'8px',minHeight:'44px',padding:'8px 12px',background:'#25352c',color:'#f9e4aa',border:'1px solid #b59a62',font:'bold 13px system-ui',touchAction:'manipulation'});","Object.assign(inputToggle.style,{position:'absolute',right:'calc(max(8px,calc(env(safe-area-inset-right,0px) + 5px)) + 98px)',top:'max(7px,calc(env(safe-area-inset-top,0px) + 5px))',minHeight:'44px',minWidth:'92px',padding:'8px 9px',background:'linear-gradient(145deg,#4a5544,#202c24)',color:'#f9e4aa',border:'1px solid #b59a62',borderRadius:'3px',font:'bold 12px system-ui',boxShadow:'0 2px 6px #0b130db0',touchAction:'manipulation',zIndex:'4'});")
    change("Object.assign(inputNote.style,{position:'absolute',top:'55px',right:'10px',maxWidth:'45%',padding:'5px',background:'#18231fce',color:'#efdeb2',font:'11px system-ui',pointerEvents:'none'});","Object.assign(inputNote.style,{position:'absolute',top:'max(53px,calc(env(safe-area-inset-top,0px) + 51px))',right:'max(8px,calc(env(safe-area-inset-right,0px) + 5px))',maxWidth:'35%',padding:'3px 6px',background:'#18231fbb',color:'#efdeb2',font:'11px system-ui',pointerEvents:'none',textAlign:'right',borderRadius:'3px'});")
    change("hudMounted:!!hud,hudFault,lastNativeHandoff","hudMounted:!!hud,hudFault,actualR55MobileHud:hud?.read?.()??null,lastNativeHandoff")
    return source

# Only regenerate detached illustration for source testing; stage owner controls new names.
if __name__=='__main__':
    source=BASE.read_bytes();assert hashlib.sha256(source).hexdigest()==BASE_SHA
    out=transform_host(source.decode());(ROOT/'detached-host-r55-mobile.mjs').write_text(out)
    print(json.dumps({'source_sha256':BASE_SHA,'detached_sha256':hashlib.sha256(out.encode()).hexdigest(),'runtime_additions':['runtime/compatibility-parallel-mobile-hud-r55.mjs','runtime/compatibility-parallel-mobile-hud-styles-r55.mjs'],'scope':'source-only transform; route/scene selection and pack unchanged, no browser, deployment, or gameplay proof'}))
