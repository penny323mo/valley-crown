// Observe native publications and trusted real touch only; no native call or mutation.
function observeSix(){
 const at=performance.now(),r=window.ValleyCrownR222NativeRoute,n=window.ValleyCrownR122SixNativeReadback,c=document.getElementById('canvas'),gl=window.__vcR284GL,g=window.__r127GLWitness;
 const b=window.__vcR284Readback?.(),rect=c?.getBoundingClientRect(),s=c?getComputedStyle(c):null;
 const worker=actualWorkerPickCandidate(r,n,at);
 let candidates=[];
 // Project only a currently visible axial cell from published native projection.
 // This is a physical tap candidate, NOT a pre-certified native empty ground.
 if(sixActive(r,n,at)&&r.input_allowed&&n.input_allowed&&r.own_selected?.length===1&&n.picked?.length===1&&n.ground){
  const p=r.own_selected[0], v=r.viewport, b=n.ground,rad=n.radius,fog=atob(n.current_b64),[ox,oy]=b.origin_point,[cx,cy]=b.origin_cell,[qx,qy]=b.q_axis,[rx,ry]=b.r_axis;
  const norm=(x,y)=>Math.max(Math.abs(x),Math.abs(y),Math.abs(x+y));
  const blocked=(x,y,margin)=>n.world_input_exclusions?.some(([a,b,w,h])=>x>=a-margin&&x<=a+w+margin&&y>=b-margin&&y<=b+h+margin);
  for(let dy=-10;dy<=10;dy++)for(let dx=-10;dx<=10;dx++){
   const dist=norm(dx,dy);if(dist<6||dist>9)continue;
   const ax=p.cell[0]+dx,ay=p.cell[1]+dy;
   if(norm(ax,ay)>=rad-3||fog.charCodeAt((ay+rad)*n.width+ax+rad)===0)continue;
   let fogSafe=true;for(let yy=-3;yy<=3;yy++)for(let xx=-3;xx<=3;xx++)if(norm(xx,yy)<=3&&fog.charCodeAt((ay+yy+rad)*n.width+ax+xx+rad)===0)fogSafe=false;if(!fogSafe)continue;
   const x=ox+(ax-cx)*qx+(ay-cy)*rx,y=oy+(ax-cx)*qy+(ay-cy)*ry;
   if(!Number.isFinite(x+y)||x<48||y<48||x>v[2]-48||y>v[3]-48||blocked(x,y,18))continue;
   if(n.own_current_worker_points?.some(w=>Math.hypot(x-w.point[0],y-w.point[1])<55))continue;
   const css=[rect.x+x*rect.width/v[2],rect.y+y*rect.height/v[3]];
   if(document.elementFromPoint(...css)?.id!=='canvas')continue;
   candidates.push({cell:[ax,ay],logical:[x,y],css,dist,currentFog:true,actualSelectedId:p.id,actualModelTick:n.tick});
  }
  candidates.sort((a,b)=>Math.abs(a.dist-7)-Math.abs(b.dist-7)||a.cell[0]-b.cell[0]||a.cell[1]-b.cell[1]);
 }
 const compact=n?Object.fromEntries(Object.entries(n).filter(([k])=>k!=='current_b64')):null;
 return {dispatch:window.ValleyCrownR291NativeTouchDispatch??null,compactAim:window.ValleyCrownR289CurrentAim??null,compactAimAge:window.ValleyCrownR289CurrentAim?at-window.ValleyCrownR289CurrentAim.published_browser_ms:null,r,n:compact,boot:b,now:at,routeAge:r?at-r.published_browser_ms:null,sixAge:n?at-n.published_browser_ms:null,active:sixActive(r,n,at),worker,groundCandidates:candidates,canvas:c?{rect:[rect.x,rect.y,rect.width,rect.height],backing:[c.width,c.height],visible:s.visibility==='visible'&&s.display!=='none'&&Number(s.opacity)===1,gl:gl?{notLost:!gl.isContextLost(),buffer:[gl.drawingBufferWidth,gl.drawingBufferHeight],maxTextureImageUnits:gl.getParameter(gl.MAX_TEXTURE_IMAGE_UNITS),maxCombinedTextureImageUnits:gl.getParameter(gl.MAX_COMBINED_TEXTURE_IMAGE_UNITS)}:null}:null,draw:g?{count:g.actualAnyDrawCount,age:at-g.actualAnyLastDrawBrowserMs,method:g.actualAnyLastDrawMethod}:null,events:window.__vcR284Touches??[],sw:!!navigator.serviceWorker?.controller,oldFour:!!window.ValleyCrownSpacingReadback,oldParallel:!!window.ValleyCrownParallelFrontsReadback,oldDuel:!!window.ValleyCrownR87NativeReadback};
}
