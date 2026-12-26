'use strict';
const assert=require('node:assert/strict');
// Only used after genuine current v4 browser Continue and actual dynamic
// renderer submit. Same original wide R237 strict caps, no frozen fallback.
function actualV4VisualGates(q){
 const s=q.displayed,e=q.evidence,d=q.device,shadow=d.actualShadowTarget,l=e.lighting;
 const t=s.terrain,cur=Buffer.from(t.current_b64,'base64'),known=Buffer.from(t.known_terrain_b64,'base64');let wet=0;
 assert.equal(cur.length,257*257);assert.equal(known.length,cur.length);for(let i=0;i<cur.length;i++)if(cur[i]>0&&known[i]===2)wet++;
 const river=e.currentRiverwoodWaterRelief;
 assert(s.lineage===4&&s.riverwood_live?.actual_product_scope===true&&e.actualRiverwoodLive===true&&e.actualRiverwoodFrozen===false&&e.tick===s.tick&&e.session===s.session&&e.sequence===s.sequence);
 assert(e.status==='PRIVATE_PLAYABLE_RENDERER_RESEARCH'&&e.missing.length===0&&!q.nativeFallback&&!q.errors.length);
 assert(river?.status==='PRIVATE_CURRENT_COHERENT_RIVERWOOD_ART'&&river.currentWaterCells===wet&&wet>0&&river.noNewWaterCells&&river.noHiddenTerrainArt&&river.currentOnlyWetBankInsideActualWater&&river.logicalMapUnchanged);
 assert(e.currentFogVeil?.unknown_geography_rendered===false&&e.currentFogVeil?.source_visibility_unchanged&&e.actual_world_geometry_loaded===false);
 const house=s.sites.find(x=>x.kind==='housing'&&x.done&&x.owner===0),barracks=s.sites.find(x=>x.kind==='barracks'&&x.done&&x.owner===0);
 assert(house&&barracks);
 assert(e.tevy.rendered.some(x=>x.id==='site:'+house.id&&x.actual_full_triangle_sat===true&&x.actual_current_occupied_cells===9));
 assert(e.actualCurrentBarracks.rendered.some(x=>x.id==='site:'+barracks.id&&x.actual_full_triangle_sat===true&&x.actual_current_occupied_cells===21));
 assert(Number.isInteger(e.draws)&&e.draws<=284,'strict existing wide draw cap, no waiver');
 assert(l.within_target_texel===true&&l.shadow_world_units_per_texel<=.04,'strict existing world texel gate');
 const n=l.actualShadowResolution[0];
 assert(Number.isInteger(n)&&n<=2560&&n<=shadow.actualDeviceMaxDimension&&shadow.actualRenderTargetWidth===n&&shadow.actualDepthTextureImageWidth===n&&shadow.actualGPUTextureWidth===n&&shadow.actualGPUTextureHeight===n,'actual depth target, no configured-only claim');
 return {actualCurrentWetCells:wet,actualPaidHouse:house.id,actualPaidBarracks:barracks.id,draws:e.draws,shadowTexel:l.shadow_world_units_per_texel,actualDepthWidth:shadow.actualGPUTextureWidth,actualSourceTick:s.tick};
}
async function actualCanvasWitness(page){
 return page.evaluate(()=>{const q=window.__R252d,g=q.game,s=g?.displayedSnapshot,c=g?.canvas,host=g?.host;if(!c||!host||!s?.active||g.nativeFallback)return null;const r=c.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect;
 const modal=host.querySelector('.vc-life-modal'),card=host.querySelector('.vc-life-card'),native=document.querySelector('canvas#canvas');
 const cs=getComputedStyle(c),ms=modal&&getComputedStyle(modal),ns=native&&getComputedStyle(native);
 const rect=e=>{const r=e.getBoundingClientRect();return [r.left,r.top,r.width,r.height]};const cR=rect(c),mR=modal&&rect(modal),nR=native&&rect(native);
 const contained=(x,y,a)=>x>=a[0]&&x<a[0]+a[2]&&y>=a[1]&&y<a[1]+a[3];
 // Paused world must NOT accept pointers: modal scrim is intentionally above
 // the genuine new canvas. Prove the actual browser paint stack, exact translucent
 // scrim, and original PNG pixels outside opaque modal card and actual HUD.
 const paused=s.paused===true&&s.input_allowed===false&&s.hud.lifecycle_state==='paused'&&q.client.snapshot?.paused===true&&!q.client.snapshot.input_allowed;
 const rgba=ms?.backgroundColor?.match(/^rgba\(14, 23, 23, ([0-9.]+)\)$/);
 const exactScrim=!!rgba&&Math.abs(Number(rgba[1])-160/255)<.001;
 const styleOK=paused&&modal&&!modal.hidden&&card&&!!native&&native!==c&&host.contains(c)&&host.contains(modal)&&modal.contains(card)&&!host.hidden&&cR[2]>0&&cR[3]>0&&cR.every((v,i)=>Math.abs(v-mR[i])<.01&&Math.abs(v-nR[i])<.01)&&cs.visibility==='visible'&&cs.display!=='none'&&Number(cs.opacity)===1&&ms.visibility==='visible'&&ms.display!=='none'&&ms.pointerEvents==='auto'&&Number(ms.opacity)===1&&exactScrim&&ns.visibility==='hidden'&&ns.pointerEvents==='none';
 if(!styleOK)return {actualPausedPaintStack:false,paused,modal:ms?.backgroundColor,rects:[cR,mR,nR],nativeStyle:[ns?.visibility,ns?.pointerEvents],canvasStyle:[cs.visibility,cs.display,cs.opacity]};
 const exclusions=[card,...host.querySelectorAll('.vc-resources,.vc-phase,.vc-message,.vc-map,.vc-inspector,.vc-deck,.vc-native-deck-toggle,.vc-hold')].filter(e=>!e.hidden&&getComputedStyle(e).visibility==='visible'&&getComputedStyle(e).display!=='none').map(rect).filter(a=>a[2]>0&&a[3]>0);
 const on=(x,y)=>{x+=.5;y+=.5;if(x<0||y<0||x>=innerWidth||y>=innerHeight||exclusions.some(a=>contained(x,y,a)))return false;const stack=document.elementsFromPoint(x,y),mi=stack.indexOf(modal),ci=stack.indexOf(c);return document.elementFromPoint(x,y)===modal&&mi===0&&ci>mi&&!stack.includes(native);};
 const pixels=[];for(let y=Math.ceil(r.top+.15*r.height);y<r.top+.86*r.height;y+=4)for(let x=Math.ceil(r.left+.08*r.width);x<r.left+.92*r.width;x+=4)if(on(x,y))pixels.push([x,y]);
 const project=world=>{const p=q.project(s.view,world);return [Math.round(r.left+(p[0]-vx)/vw*r.width),Math.round(r.top+(p[1]-vy)/vh*r.height)]};
 const waters=[],cur=Uint8Array.from(atob(s.terrain.current_b64),c=>c.charCodeAt(0)),known=Uint8Array.from(atob(s.terrain.known_terrain_b64),c=>c.charCodeAt(0));for(let i=0;i<cur.length;i++)if(cur[i]>0&&known[i]===2){const x=i%257-128,z=Math.floor(i/257)-128,p=project([x*.85,0,z*.85]);if(on(...p))waters.push(p)}
 return {pixels,waters,rect:cR,source:{session:s.session,sequence:s.sequence,tick:s.tick},actualPausedPaintStack:true,actualModalInterceptsEverySample:true,actualModalScrim:ms.backgroundColor,actualNativeCanvasHidden:true,actualOpaqueExclusions:exclusions,actualAliveCurrent:false,paused:true};});
}
function visibleOriginalPng(im,w,priorNative){
 assert(w?.actualPausedPaintStack&&w.actualModalInterceptsEverySample&&w.actualNativeCanvasHidden&&w.paused&&!w.actualAliveCurrent&&w.pixels.length>=100,'actual paused visible new canvas composite and modal interception witness');
 // Known source-over scrim alpha 160/255 leaves 95/255 of canvas
 // optical contrast. Quantized diversity in this *paused* composite is
 // evaluated on normalized numeric samples only; never reconstruct output
 // pixels or claim an unpaused original image. The actual raw PNG luma and
 // extremes, actual stack and actual prior blank comparison stay strict.
 assert(priorNative&&priorNative.width===im.width&&priorNative.height===im.height,'exact prior native paused original PNG');
 const rawBins=new Set(),correctedBins=new Set();let nearBlack=0,nearWhite=0,lo=255,hi=0,changed=0;const alpha=160/255,transmission=95/255,scrim=[14,23,23];
 const normalized=(v,c)=>Math.max(0,Math.min(255,Math.round((v-alpha*c)/transmission)));
 for(const [x,y]of w.pixels){const i=(y*im.width+x)*4,r=im.data[i],g=im.data[i+1],b=im.data[i+2],l=.2126*r+.7152*g+.0722*b;rawBins.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));const R=normalized(r,scrim[0]),G=normalized(g,scrim[1]),B=normalized(b,scrim[2]);correctedBins.add(((R>>4)<<8)|((G>>4)<<4)|(B>>4));lo=Math.min(lo,l);hi=Math.max(hi,l);nearBlack+=l<8;nearWhite+=l>247;changed+=r!==priorNative.data[i]||g!==priorNative.data[i+1]||b!==priorNative.data[i+2];}
 const metrics={pixels:w.pixels.length,rawBins:rawBins.size,normalizedNumericBins:correctedBins.size,actualModalAlpha:alpha,actualTransmission:transmission,normalizedMetricNotUnpausedPixels:true,originalPngUnmodified:true,nearBlack:nearBlack/w.pixels.length,nearWhite:nearWhite/w.pixels.length,range:hi-lo,actualDifferentPriorNativePixels:changed,currentWaterScreenSamples:w.waters.length,actualSource:w.source};
 assert(correctedBins.size>=32&&nearBlack/w.pixels.length<.9&&nearWhite/w.pixels.length<.9&&hi-lo>=24&&changed===w.pixels.length,'actual nonblank visible paused new WebGPU composite; exact physical scrim and original prior difference');
 return metrics;
}
module.exports={actualV4VisualGates,actualCanvasWitness,visibleOriginalPng};
