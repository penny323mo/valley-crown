"""R24: overlap the real accepted native-title opening interval with already
required pinned manifests, module and verified command portraits. No extra
requests on passive title viewing; exact route and ownership barriers retained.
"""
def once(s,a,b):
    if s.count(a)!=1:
        raise ValueError("R24 startup anchor: "+a[:120]+" matches "+str(s.count(a)))
    return s.replace(a,b,1)

# At most one pending preparation for a native-accepted final route. When a
# different route arrives, discard and release late fulfilled portraits. No
# automatic retry; failures propagate to normal static startup HOLD.
HELPER=r'''
function createR24TitlePrewarm(load,dispose,clock=()=>performance.now()){
 let slot=null;
 function discard(){
  const old=slot;slot=null;
  if(old&&!old.claimed){old.abandoned=true;old.promise.then(x=>{if(x.ok)dispose(x.value);});}
 }
 function start(intent){
  if(!intent?.accepted||!["new_variant","continue_variant"].includes(intent.action)||intent.count!==4||intent.lineage!==3)throw Error("HOLD R24 preload requires accepted final native Timber4 title");
  if(slot?.intent===intent)return;
  discard();
  const current={intent,started:clock(),finished:null,claimed:false,abandoned:false,promise:null};
  current.promise=Promise.resolve().then(load).then(value=>{current.finished=clock();return{ok:true,value};},error=>{current.finished=clock();return{ok:false,error};});
  slot=current;
 }
 async function take(intent){
  if(slot?.intent!==intent||slot.claimed||slot.abandoned)throw Error("HOLD R24 opening preparation identity changed");
  const current=slot,waiting=clock();const res=await current.promise;
  if(slot!==current||current.abandoned||current.claimed)throw Error("HOLD R24 stale opening preparation");
  current.claimed=true;slot=null;
  if(!res.ok)throw res.error;
  return {packet:res.value,evidence:{actualFinalTitleAccepted:true,actualPreparedBeforeNativeWaitMs:Math.round(Math.max(0,waiting-current.started)),actualPreparationTotalMs:Math.round(Math.max(0,current.finished-current.started)),actualPreparationResidualWaitMs:Math.round(Math.max(0,clock()-waiting)),actualPreparedFullyBeforeClaim:current.finished<=waiting,actualPreparationUsedOnce:true,actualNoPassiveTitlePrefetch:true}};
 }
 return {start,take,discard};
}
'''
LOADER=r'''
// The exact three battle JSON files + exact route module + exact portrait set
// are already required. Begin those only after an admitted final title reply;
// no native simulation, resource IDs, commands, or readiness synthesized.
async function loadR24TitlePacket(){
 const modulePromise=import(new URL("compatibility-expansion-r24-integrate.mjs",runtimeBase).href);
 const portraitStart=performance.now();
 const prepared=modulePromise.then(async module=>{
   const loaded=await module.prepareR24VerifiedPortraits({assetBase:local("portraits/"),manifestPin:{file:"command-portraits.json",bytes:cfg.assets["portraits/command-portraits.json"].bytes,sha256:cfg.assets["portraits/command-portraits.json"].sha256}});
   let released=false;return {module,portraits:{...loaded,dispose(){if(released)return;released=true;loaded.dispose();}},portraitMs:Math.round(performance.now()-portraitStart)};
 });
 const rows=await Promise.allSettled([exactJSON("assembled-catalog.json"),exactJSON("barracks/barracks-source.json"),exactJSON("barracks/independent-barracks-source-audit.json"),prepared]);
 const fail=rows.find(x=>x.status==="rejected");
 if(fail){if(rows[3].status==="fulfilled")rows[3].value.portraits.dispose();throw fail.reason;}
 return {c:rows[0].value,b:rows[1].value,a:rows[2].value,...rows[3].value};
}
const r24TitlePrewarm=createR24TitlePrewarm(loadR24TitlePacket,p=>p.portraits.dispose());
'''
def transform_launch(s):
    s=once(s,'let openingIntent=null;','let openingIntent=null;\n'+HELPER+LOADER)
    s=once(s,'if(e.kind==="actual-title-ui-request"){\n  const q=e.request,r=e.actualNativeRoute;',
      'if(e.kind==="actual-title-ui-request"){\n  r24TitlePrewarm.discard();\n  const q=e.request,r=e.actualNativeRoute;')
    s=once(s,'i.accepted=true;log("actual-native-opening-intent",{...i});',
      'i.accepted=true;log("actual-native-opening-intent",{...i});if(["new_variant","continue_variant"].includes(i.action)&&i.count===4&&i.lineage===3)r24TitlePrewarm.start(i);')
    # Title continue(count4,lineage0) may open a picker; do not preload there.
    # If it ever directly restores accepted Timber4, existing supported route
    # still works by an ordinary exact prepare in begin, not speculative.
    s=once(s,'const [c,b,a,module]=await Promise.all([exactJSON("assembled-catalog.json"),exactJSON("barracks/barracks-source.json"),exactJSON("barracks/independent-barracks-source-audit.json"),import(new URL("compatibility-expansion-r24-integrate.mjs",runtimeBase).href)]);const nativeCanvas=document.getElementById("canvas");',
      '''let packet,r24Evidence;
 if(["new_variant","continue_variant"].includes(ready.intent.action)){const warm=await r24TitlePrewarm.take(ready.intent);packet=warm.packet;r24Evidence=warm.evidence;}
 else{packet=await loadR24TitlePacket();r24Evidence={actualFinalTitleAccepted:false,actualPreparedFullyBeforeClaim:false,actualPreparationUsedOnce:true,actualNoPassiveTitlePrefetch:true};}
 const {c,b,a,module,portraits:r24Portraits,portraitMs:r24PortraitMs}=packet;const nativeCanvas=document.getElementById("canvas");''')
    s=once(s,'startupStage({stage:"pinned_catalog_and_module_parallel",duration_ms:Math.round(performance.now()-manifestStart),ok:true});\n if(generation!==startGeneration||!eligible(client.snapshot)||client.snapshot.session!==sid||signature(client.snapshot)!==frozenSignature)throw Error("Actual paused native state changed during loading");',
      '''startupStage({stage:"actual_r24_title_preparation",...r24Evidence,ok:true});
 startupStage({stage:"pinned_catalog_and_module_parallel",duration_ms:Math.round(performance.now()-manifestStart),actualR24IncludesVerifiedPortraitSet:true,ok:true});
 if(generation!==startGeneration||!eligible(client.snapshot)||client.snapshot.session!==sid||signature(client.snapshot)!==frozenSignature){r24Portraits.dispose();throw Error("Actual paused native state changed during loading");}''')
    s=once(s,'game=await module.openCompatibilityGame({client,catalog:c.json,',
      'try{game=await module.openCompatibilityGame({preverifiedPortraits:r24Portraits,preverifiedPortraitMs:r24PortraitMs,client,catalog:c.json,')
    s=once(s,'onError:e=>fail(e)});gameSession=sid;',
      'onError:e=>fail(e)});}catch(e){r24Portraits.dispose();throw e;}gameSession=sid;')
    s=once(s,'startGeneration++;openingIntent=null;ownedPause=null;',
      'startGeneration++;r24TitlePrewarm.discard();openingIntent=null;ownedPause=null;')
    # No stale prepared portrait URL if this title route is abandoned due
    # native failure. The current handoff is owned by game / begin cleanup.
    s=once(s,'error(e);fatal=true;r23SetLoading(-1);',
      'error(e);fatal=true;r24TitlePrewarm.discard();r23SetLoading(-1);')
    return s

def transform_integrate(s):
    s=once(s,'export async function openCompatibilityGame({client,catalog',
      '''// Same verified portrait loader, usable in the accepted native title interval.
export async function prepareR24VerifiedPortraits(opts){return loadVerifiedCommandPortraits(opts);}
export async function openCompatibilityGame({preverifiedPortraits=null,preverifiedPortraitMs=null,client,catalog''')
    s=once(s,'try{verifiedPortraits=await loadVerifiedCommandPortraits({assetBase:portraitBase,manifestPin:portraitManifestPin});onStartupStage({stage:"verified_command_portraits",duration_ms:Math.round(performance.now()-portraitStart),ok:true});',
      '''try{if(preverifiedPortraits){if(preverifiedPortraits.manifestSha256!==portraitManifestPin?.sha256||typeof preverifiedPortraits.element!=="function"||typeof preverifiedPortraits.dispose!=="function")throw Error("HOLD R24 exact preverified portrait identity");verifiedPortraits=preverifiedPortraits;}else verifiedPortraits=await loadVerifiedCommandPortraits({assetBase:portraitBase,manifestPin:portraitManifestPin});onStartupStage({stage:"verified_command_portraits",duration_ms:Math.round(performance.now()-portraitStart),...(preverifiedPortraits?{actualR24VerifiedDuringNativeOpening:true,actualPreparationElapsedMs:preverifiedPortraitMs}:{}),ok:true});''')
    return s
