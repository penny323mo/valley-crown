// Observe native publications and trusted real touch only; no native call or mutation.
function observeSix(){
 const at=performance.now(),r=window.ValleyCrownR222NativeRoute,n=window.ValleyCrownR122SixNativeReadback,c=document.getElementById('canvas'),gl=window.__vcR284GL,g=window.__r127GLWitness;
 const b=window.__vcR284Readback?.(),rect=c?.getBoundingClientRect(),s=c?getComputedStyle(c):null;
 const worker=actualWorkerPickCandidate(r,n,at);
 let candidates=[];
 // Genuine current visible native R316 local footprint scan. No guessed
 // terrain legality, hidden occupancy, synthetic order or path preflight.
 const exactCompactBarracksMask=x=>{const c=x?.cell,rows=x?.actual_native_footprint;if(x?.footprint_count!==19||!Array.isArray(c)||c.length!==2||!c.every(Number.isInteger)||!Array.isArray(rows)||rows.length!==19||!rows.every(row=>Array.isArray(row.cell)&&row.cell.length===2&&row.cell.every(Number.isInteger)))return false;const got=rows.map(row=>`${row.cell[0]-c[0]},${row.cell[1]-c[1]}`).sort();return JSON.stringify(got)===JSON.stringify(["-2,0","-2,1","-2,2","-1,-1","-1,0","-1,1","-1,2","0,-2","0,-1","0,0","0,1","0,2","1,-2","1,-1","1,0","1,1","2,-2","2,-1","2,0"].sort());};
 const local=n?.r316_native_local_placement;
 if(sixActive(r,n,at)&&r.input_allowed&&n.input_allowed&&r.own_selected?.length===1&&n.picked?.length===1&&local?.schema==='vc-r316-visible-footprint-local-preview/1'&&local.tick===n.tick&&local.kind==='barracks'&&local.native_legal_permission_claimed===false&&local.actual_candidate_scan_limit===18&&local.candidates?.length<=3){
  const v=r.viewport,actor=r.own_selected[0];
  for(const x of local.candidates){
   if(x.kind!=='barracks'||x.cell?.length!==2||!x.cell.every(Number.isInteger)||same(x.cell,[47,-119])||x.point?.length!==2||!x.point.every(Number.isFinite)||x.full_current_visible!==true||x.native_local_clear_only!==true||x.native_legal_permission_claimed!==false||x.known_blocked_cells!==0||x.known_reason_short!==''||x.known_reason_detail!==''||!exactCompactBarracksMask(x)||x.actual_static_road_cells?.length!==0||!x.actual_native_footprint.every(y=>y.cell?.length===2&&y.blockers?.length===0))continue;
   const p=[rect.x+(x.point[0]-v[0])*rect.width/v[2],rect.y+(x.point[1]-v[1])*rect.height/v[3]];
   if(document.elementFromPoint(...p)?.id!=='canvas')continue;
   candidates.push({cell:x.cell,logical:x.point,css:p,actualModelTick:n.tick,actualSelectedId:actor.id,actual_native_local_clear_footprint:x,native_legal_permission_claimed:false});
  }
 }
 // Choose only actual currently visible projected ground for a selected
 // newly trained spear. No exposed hidden enemies, no guarantee of path or
 // terrain. Native world event and goal transition must accept the tap.
 let moveCandidates=[];
 if(sixActive(r,n,at)&&r.input_allowed&&n.input_allowed&&r.own_selected?.length===1&&r.own_selected[0].kind==='spear'&&n.picked?.length===1&&n.ground&&n.pending===''){
  const p=r.own_selected[0],v=r.viewport,b=n.ground,rad=n.radius,fog=atob(n.current_b64),[ox,oy]=b.origin_point,[cx,cy]=b.origin_cell,[qx,qy]=b.q_axis,[rx,ry]=b.r_axis;
  const norm=(x,y)=>Math.max(Math.abs(x),Math.abs(y),Math.abs(x+y));
  const blocked=(x,y,m)=>n.world_input_exclusions?.some(([a,b,w,h])=>x>=a-m&&x<=a+w+m&&y>=b-m&&y<=b+h+m);
  for(let dy=-7;dy<=7;dy++)for(let dx=-7;dx<=7;dx++){
   const dist=norm(dx,dy);if(dist<4||dist>6)continue;
   const ax=p.cell[0]+dx,ay=p.cell[1]+dy;if(norm(ax,ay)>=rad||fog.charCodeAt((ay+rad)*n.width+ax+rad)===0)continue;
   const x=ox+(ax-cx)*qx+(ay-cy)*rx,y=oy+(ax-cx)*qy+(ay-cy)*ry;
   if(!Number.isFinite(x+y)||x<48||y<48||x>v[2]-48||y>v[3]-48||blocked(x,y,18))continue;
   if(window.ValleyCrownR289CurrentAim?.rows?.some(w=>Math.hypot(x-w.point[0],y-w.point[1])<35))continue;
   const css=[rect.x+x*rect.width/v[2],rect.y+y*rect.height/v[3]];
   if(document.elementFromPoint(...css)?.id!=='canvas')continue;
   // Prefer visible ground closer to map centre, toward scout/front rather
   // than further into the home edge; never infer an enemy target.
   moveCandidates.push({cell:[ax,ay],logical:[x,y],css,dist,currentFog:true,actualSelectedId:p.id,actualModelTick:n.tick,actualCurrentTerrainLegalClaim:false,actualDistanceToCentre:norm(ax,ay)});
  }
  moveCandidates.sort((a,b)=>a.actualDistanceToCentre-b.actualDistanceToCentre||Math.abs(a.dist-5)-Math.abs(b.dist-5)||a.cell[0]-b.cell[0]||a.cell[1]-b.cell[1]);
 }
 const compact=n?Object.fromEntries(Object.entries(n).filter(([k])=>k!=='current_b64')):null;
 return {dispatch:window.ValleyCrownR291NativeTouchDispatch??null,compactAim:window.ValleyCrownR289CurrentAim??null,compactAimAge:window.ValleyCrownR289CurrentAim?at-window.ValleyCrownR289CurrentAim.published_browser_ms:null,r,n:compact,boot:b,now:at,routeAge:r?at-r.published_browser_ms:null,sixAge:n?at-n.published_browser_ms:null,active:sixActive(r,n,at),worker,groundCandidates:candidates,moveCandidates,canvas:c?{rect:[rect.x,rect.y,rect.width,rect.height],backing:[c.width,c.height],visible:s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)===1,gl:gl?{notLost:!gl.isContextLost(),buffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],maxTextureImageUnits:gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS),maxCombinedTextureImageUnits:gl.getParameter(gl.MAX_COMBINED_TEXTURE_IMAGE_UNITS)}:null}:null,draw:g?{count:g.actualAnyDrawCount,age:at-g.actualAnyLastDrawBrowserMs,method:g.actualAnyLastDrawMethod}:null,events:window.__vcR284Touches??[],sw:!!navigator.serviceWorker?.controller,oldFour:!!window.ValleyCrownSpacingReadback,oldParallel:!!window.ValleyCrownParallelFrontsReadback,oldDuel:!!window.ValleyCrownR87NativeReadback};
}
