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
 return page.evaluate(()=>{const q=window.__R252d,g=q.game,s=g?.displayedSnapshot,c=g?.canvas;if(!c||!s?.active||g.nativeFallback)return null;const r=c.getBoundingClientRect(),[vx,vy,vw,vh]=s.view.logical_rect;
 const on=(x,y)=>x>=0&&y>=0&&x<innerWidth&&y<innerHeight&&document.elementFromPoint(x+.5,y+.5)===c;
 const pixels=[];for(let y=Math.ceil(r.top+.15*r.height);y<r.top+.86*r.height;y+=4)for(let x=Math.ceil(r.left+.08*r.width);x<r.left+.92*r.width;x+=4)if(on(x,y))pixels.push([x,y]);
 const project=world=>{const p=q.project(s.view,world);return [Math.round(r.left+(p[0]-vx)/vw*r.width),Math.round(r.top+(p[1]-vy)/vh*r.height)]};
 const waters=[],cur=Uint8Array.from(atob(s.terrain.current_b64),c=>c.charCodeAt(0)),known=Uint8Array.from(atob(s.terrain.known_terrain_b64),c=>c.charCodeAt(0));for(let i=0;i<cur.length;i++)if(cur[i]>0&&known[i]===2){const x=i%257-128,z=Math.floor(i/257)-128,p=project([x*.85,0,z*.85]);if(on(...p))waters.push(p)}
 return {pixels,waters,rect:[r.left,r.top,r.width,r.height],source:{session:s.session,sequence:s.sequence,tick:s.tick},actualElementHitCanvas:true,actualAliveCurrent:s.input_allowed===true,paused:s.paused};});
}
function visibleOriginalPng(im,w){
 assert(w?.actualElementHitCanvas&&w.pixels.length>=100,'actual visible new canvas hit witness');
 const bins=new Set();let nearBlack=0,nearWhite=0,lo=255,hi=0;
 for(const [x,y]of w.pixels){const i=(y*im.width+x)*4,r=im.data[i],g=im.data[i+1],b=im.data[i+2],l=.2126*r+.7152*g+.0722*b;bins.add(((r>>4)<<8)|((g>>4)<<4)|(b>>4));lo=Math.min(lo,l);hi=Math.max(hi,l);nearBlack+=l<8;nearWhite+=l>247;}
 assert(bins.size>=32&&nearBlack/w.pixels.length<.9&&nearWhite/w.pixels.length<.9&&hi-lo>=24,'actual nonblank visible new WebGPU canvas pixels');
 return {pixels:w.pixels.length,bins:bins.size,nearBlack:nearBlack/w.pixels.length,nearWhite:nearWhite/w.pixels.length,range:hi-lo,currentWaterScreenSamples:w.waters.length,actualSource:w.source};
}
module.exports={actualV4VisualGates,actualCanvasWitness,visibleOriginalPng};
