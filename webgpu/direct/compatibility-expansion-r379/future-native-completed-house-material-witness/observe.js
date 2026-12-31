// Observe native publications and trusted real touch only; no native call or mutation.
function observeSix(){
 const at=performance.now(),r=window.ValleyCrownR222NativeRoute,n=window.ValleyCrownR122SixNativeReadback,c=document.getElementById('canvas'),gl=window.__vcR284GL,g=window.__r127GLWitness;
 const b=window.__vcR284Readback?.(),rect=c?.getBoundingClientRect(),s=c?getComputedStyle(c):null;
 const worker=actualWorkerPickCandidate(r,n,at);
 let candidates=[];
 // Genuine current visible native R316 local footprint scan. No guessed
 // terrain legality, hidden occupancy, synthetic order or path preflight.
 const exactHousingMask=x=>{const c=x?.cell,rows=x?.actual_native_footprint;if(x?.footprint_count!==13||!Array.isArray(c)||c.length!==2||!c.every(Number.isInteger)||!Array.isArray(rows)||rows.length!==13||!rows.every(row=>Array.isArray(row.cell)&&row.cell.length===2&&row.cell.every(Number.isInteger)))return false;return JSON.stringify(rows.map(row=>`${row.cell[0]-c[0]},${row.cell[1]-c[1]}`).sort())===JSON.stringify(["-2,1","-1,-1","-1,0","-1,1","-1,2","0,-1","0,0","0,1","1,-2","1,-1","1,0","1,1","2,-1"].sort());};
 const local=n?.r316_native_local_placement;
 if(sixActive(r,n,at)&&r.input_allowed&&n.input_allowed&&r.own_selected?.length===1&&n.picked?.length===1&&local?.schema==='vc-r316-visible-footprint-local-preview/1'&&local.tick===n.tick&&local.kind==='housing'&&local.native_legal_permission_claimed===false&&local.actual_candidate_scan_limit===18&&local.candidates?.length<=3){
  const v=r.viewport,actor=r.own_selected[0];
  for(const x of local.candidates){
   if(x.kind!=='housing'||x.cell?.length!==2||!x.cell.every(Number.isInteger)||same(x.cell,[47,-119])||x.point?.length!==2||!x.point.every(Number.isFinite)||x.full_current_visible!==true||x.native_local_clear_only!==true||x.native_legal_permission_claimed!==false||x.known_blocked_cells!==0||x.known_reason_short!==''||x.known_reason_detail!==''||!exactHousingMask(x)||x.actual_static_road_cells?.length!==0||!x.actual_native_footprint.every(y=>y.cell?.length===2&&y.blockers?.length===0))continue;
   const p=[rect.x+(x.point[0]-v[0])*rect.width/v[2],rect.y+(x.point[1]-v[1])*rect.height/v[3]];
   if(document.elementFromPoint(...p)?.id!=='canvas')continue;
   candidates.push({cell:x.cell,logical:x.point,css:p,actualModelTick:n.tick,actualSelectedId:actor.id,actual_native_local_clear_footprint:x,native_legal_permission_claimed:false});
  }
 }
 const compact=n?Object.fromEntries(Object.entries(n).filter(([k])=>k!=='current_b64')):null;
 return {dispatch:window.ValleyCrownR291NativeTouchDispatch??null,compactAim:window.ValleyCrownR289CurrentAim??null,compactAimAge:window.ValleyCrownR289CurrentAim?at-window.ValleyCrownR289CurrentAim.published_browser_ms:null,r,n:compact,boot:b,now:at,routeAge:r?at-r.published_browser_ms:null,sixAge:n?at-n.published_browser_ms:null,active:sixActive(r,n,at),worker,groundCandidates:candidates,canvas:c?{rect:[rect.x,rect.y,rect.width,rect.height],backing:[c.width,c.height],visible:s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)===1,gl:gl?{notLost:!gl.isContextLost(),buffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],maxTextureImageUnits:gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS),maxCombinedTextureImageUnits:gl.getParameter(gl.MAX_COMBINED_TEXTURE_IMAGE_UNITS)}:null}:null,draw:g?{count:g.actualAnyDrawCount,age:at-g.actualAnyLastDrawBrowserMs,method:g.actualAnyLastDrawMethod}:null,events:window.__vcR284Touches??[],sw:!!navigator.serviceWorker?.controller,oldFour:!!window.ValleyCrownSpacingReadback,oldParallel:!!window.ValleyCrownParallelFrontsReadback,oldDuel:!!window.ValleyCrownR87NativeReadback};
}
