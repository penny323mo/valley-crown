"""R13: bounded independent startup pilot waves, exact source admission unchanged.

R12 real startup observed nonwood 2874 ms, woodland 1695 ms,
construction-stage 1092 ms, completed-storehouse 1060 ms. The R13
scene starts these two *pairs* concurrently and waits for the exact
same validated source factories before taking the first snapshot.
No render, native data, or art change; no speculative cache/load.
"""
from pathlib import Path
import re

def extract(body, prefix):
    rows=body.splitlines(keepends=True)
    pick=[x for x in rows if x.startswith(prefix)]
    if len(pick)!=1:
        raise ValueError(f'R13 startup expected one {prefix!r}, got {len(pick)}')
    return pick[0]

def split_exact(line, name):
    a=' const '+name+'='
    if not line.startswith(a) or not line.endswith(';\n'):
        raise ValueError('unexpected declaration '+name)
    rhs=line[len(a):-2]
    if ':null' not in rhs or not rhs.endswith(':null') or '?await timed(' not in rhs:
        raise ValueError('unexpected startup task '+name)
    return rhs.replace('?await timed(', '?timed(',1)

HELPER=''' // Each startup wave is bounded to two independent source factories.
 // No task changes native state or renders. Enqueue after both scope checks,
 // wait until both settle even if one fails; no unfinished background preload,
 // renderer/decoder use after fault, or incomplete artwork on first render.
 const r13Pair=async(stage,first,second)=>{
  const started=performance.now();
  const rows=await Promise.allSettled([Promise.resolve().then(first),Promise.resolve().then(second)]);
  const bad=rows.find(x=>x.status==="rejected");
  onStartupStage({stage,duration_ms:Math.round(performance.now()-started),parallel_width:2,source_factories_settled:true,ok:!bad});
  if(bad)throw bad.reason;
  return rows.map(x=>x.value);
 };
'''

def transform_scene(s):
    # Avoid dependency overlap with other lanes: only scheduling declarations
    # are relocated. Preserve complete exact argument lists from their
    # transformed module calls (including future R13 art options).
    mark=extract(s,' const renderer=new T.WebGPURenderer(')
    s=s.replace(mark,HELPER+mark,1)
    nw=extract(s,' const nonwood=candidateNonwood?')
    woods=extract(s,' const woods=woodsRequested?')
    nw_expr=split_exact(nw,'nonwood')
    woods_expr=split_exact(woods,'woods')
    # Existing woodland/ref pass was executed after nonwood awaited; only
    # validation is moved before start by removing declaration below.
    s=s.replace(nw,'',1).replace(woods,
      ' const [nonwood,woods]=await r13Pair("resource_source_pair",()=>'+nw_expr+',()=>'+woods_expr+');\n',1)
    # Construction v2 and storehouse are independent, but both require
    # candidateNativeConstructionProgressArt exact scope; preserve gates.
    stage=extract(s,' const stageArtV2=candidateNativeConstructionSourceArt?')
    store=extract(s,' let storehouseSource=null,storehouseSourceFailure=null;')
    stage_expr=split_exact(stage,'stageArtV2')
    # Preserve optional absence and old failure-to-fallback behavior for
    # completed storehouse. Native construction stage failures still HOLD.
    pattern=r' let storehouseSource=null,storehouseSourceFailure=null;if\(candidateCompletedStorehouse\)\{try\{storehouseSource=await (timed\(.*\))\;}catch\(e\)\{storehouseSourceFailure=String\(e\)\}\}\n'
    got=re.fullmatch(pattern,store)
    if not got:raise ValueError('unexpected completed storehouse source declaration')
    store_task=got.group(1)
    replacement=(' const [stageArtV2,r13Storehouse]=await r13Pair("construction_and_storage_source_pair",()=>'+stage_expr+
      ',async()=>{if(!candidateCompletedStorehouse)return {source:null,failure:null};try{return {source:await '+store_task+',failure:null};}catch(e){return {source:null,failure:String(e)};}});\n'
      ' let storehouseSource=r13Storehouse.source,storehouseSourceFailure=r13Storehouse.failure;\n')
    s=s.replace(stage,'',1).replace(store,replacement,1)
    return s

def overlay(p):return {}
