"use strict";
const assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
const H=b=>crypto.createHash("sha256").update(b).digest("hex");
async function actualCountNativeMapProof({page,rawProof,capture,out,receipt,save,count,modelIdentity}){
 assert([2,6].includes(count));
 const before=await rawProof.expect(),mapRow=before.snapshot.hud.lifecycle_commands.filter(c=>c.action==="open_map"&&c.label==="大圖");
 assert(before.snapshot.active&&before.snapshot.lineage===3&&before.snapshot.input_allowed&&before.snapshot.hud.lifecycle_state==="battle"&&before.snapshot.hud.selected.length===0&&mapRow.length===1);
 const opened=await rawProof.tapButton("lifecycle","open_map","actual-native-count-expanded-map");
 assert(opened.proof.reply.accepted&&opened.after.snapshot.active&&opened.after.snapshot.hud.lifecycle_state==="map"&&opened.after.snapshot.session===before.snapshot.session&&opened.after.snapshot.native_viewport_recovery.actual_model_identity===modelIdentity&&opened.after.snapshot.hud.selected.length===0);
 receipt.actual_count_native_map_open=opened.proof;save();
 // This is a read-only independent pixel verification, not a drawn deliverable.
 // Compare actual visible full map backing pixels against actual small map and
 // an exact current-authorized fog/marker raster from the same live packet.
 const w=await page.evaluate(async({count,modelIdentity})=>{
  const {createHexMinimap,minimapRows,current,ground}=await import("/__new/console-contract-count.mjs");const q=window.__R185,g=q.game,s=q.client.snapshot,d=g.displayedSnapshot;
  if(!s.active||s.lineage!==3||s.hud.lifecycle_state!=="map"||s.session!==d?.session||s.sequence!==d.sequence||g.evidence.sequence!==s.sequence||g.nativeFallback||s.native_viewport_recovery.actual_model_identity!==modelIdentity||!s.native_viewport_recovery.actual_viewport_disable_3d||s.native_viewport_recovery.hold)throw Error("HOLD actual native map and same displayed current authority");
  const t=s.terrain,n=count===2?98:168;if(t.radius!==n||t.width!==2*n+1||t.hex!==(count===6))throw Error("HOLD exact count topology");
  const map=g.host.querySelector(".vc-map canvas"),full=g.host.querySelector(".vc-life-map");if(!map||!full||full.hidden||full.closest("[hidden]")||full.width!==256||full.height!==256||map.width!==256||map.height!==256)throw Error("HOLD actual current expanded map canvas absent");
  const r=full.getBoundingClientRect();if(r.width<140||r.height<140||document.elementFromPoint(r.left+r.width/2,r.top+r.height/2)!==full)throw Error("HOLD actual full map not visible");
  const size=256,tmp=document.createElement("canvas");tmp.width=tmp.height=size;const c=tmp.getContext("2d",{alpha:false}),bg=document.createElement("canvas");bg.width=bg.height=t.hex?size:t.width;const x=bg.getContext("2d"),data=x.createImageData(bg.width,bg.height);let hex=null;
  const domain=(u,v)=>Math.max(Math.abs(u),Math.abs(v),t.hex?Math.abs(u+v):0)<t.radius;
  let unknown=0,known=0,visible=0;
  for(let i=0;i<t.known.length;i++){const u=i%t.width-t.radius,v=Math.floor(i/t.width)-t.radius;if(!domain(u,v))continue;if(!t.explored[i]){unknown++;if(t.known[i]!==0)throw Error("HOLD unknown physical cell source leaks geography");}else{known++;if(t.current[i])visible++;}}
  if(t.hex){hex=createHexMinimap(t,size);data.data.set(hex.data);}else for(let i=0;i<t.known.length;i++){let rgb=[16,24,22];if(t.explored[i]&&[1,2,3].includes(t.known[i]))rgb=t.current[i]?[[57,76,53],[55,99,118],[123,116,88]][t.known[i]-1]:[[33,46,32],[32,54,66],[64,59,47]][t.known[i]-1];data.data.set([...rgb,255],i*4);}
  x.putImageData(data,0,0);c.imageSmoothingEnabled=false;c.drawImage(bg,0,0,size,size);
  const coord=([u,v])=>t.hex?hex.cellToPixel([u,v]):[(u+n+.5)*size/t.width,(v+n+.5)*size/t.width],team=s.actors.find(a=>a.seat===s.seat)?.team??s.keeps.find(a=>a.id===s.seat)?.team;
  const markerRows=minimapRows(s);for(const a of markerRows){if(!current(t,a.cell))throw Error("HOLD unknown marker rendered");const [u,v]=coord(a.cell);c.fillStyle=a.kind==="stock"?"#c1b681":a.kind==="flag"?"#d3d0c2":a.own?"#a8e8ee":a.team===team?"#a3c6a1":"#d88978";const width=a.kind==="keep"?5:a.kind==="site"?3:2;c.fillRect(u-width/2,v-width/2,width,width);}
  const [vx,vy,vw,vh]=s.view.logical_rect,corners=[[vx,vy],[vx+vw,vy],[vx+vw,vy+vh],[vx,vy+vh]].map(p=>ground(s.view,p));if(corners.every(Boolean)){c.strokeStyle="#f4e3a5";c.lineWidth=1.4;c.beginPath();corners.forEach((p,i)=>{const q=t.hex?hex.worldToPixel(p[0],p[2]):coord([p[0]/t.cell_m,p[2]/t.cell_m]);if(i)c.lineTo(...q);else c.moveTo(...q);});c.closePath();c.stroke();}
  const a=map.getContext("2d",{alpha:false}).getImageData(0,0,size,size).data,b=full.getContext("2d",{alpha:false}).getImageData(0,0,size,size).data,e=c.getImageData(0,0,size,size).data;let mapDiff=0,expectedDiff=0;for(let i=0;i<a.length;i++) {mapDiff+=+(a[i]!==b[i]);expectedDiff+=+(e[i]!==b[i]);}
  const encode=x=>{let r="";for(let i=0;i<x.length;i+=32768)r+=String.fromCharCode(...x.subarray(i,i+32768));return btoa(r)};
  return {actualMappedSource:{session:s.session,sequence:s.sequence,tick:s.tick,modelIdentity,actualCount:count,actualHex:t.hex,width:t.width,radius:t.radius,current_b64:t.current_b64,explored_b64:t.explored_b64,known_b64:t.known_terrain_b64,view:s.view},actualCanvasRect:[r.x,r.y,r.width,r.height],actualPhysicalUnknown:unknown,actualPhysicalKnown:known,actualPhysicalCurrent:visible,actualMarkerRows:markerRows,actualAllMarkersCurrent:true,actualExpandedSmallMapDifferentBytes:mapDiff,actualExpectedSourceFogDifferentBytes:expectedDiff,actualExpandedRgba:encode(b),actualExpandedCanvasPng:full.toDataURL("image/png").split(",")[1]};
 },{count,modelIdentity});
 receipt.actual_count_map_witness={...w,actualExpandedRgba:undefined,actualExpandedCanvasPng:undefined};const pixels=Buffer.from(w.actualExpandedRgba,"base64");assert(pixels.length===256*256*4);fs.writeFileSync(path.join(out,"actual-native-expanded-map-rgba.bin"),pixels,{flag:"wx"});receipt.actual_count_map_witness.actualExpandedRgbaSha256=H(pixels);const mapPng=Buffer.from(w.actualExpandedCanvasPng,"base64");assert(mapPng.subarray(0,8).equals(Buffer.from([137,80,78,71,13,10,26,10])));fs.writeFileSync(path.join(out,"actual-native-expanded-map-canvas.png"),mapPng,{flag:"wx"});receipt.actual_count_map_witness.actualExpandedCanvasPngSha256=H(mapPng);save();
 assert(w.actualExpandedSmallMapDifferentBytes===0&&w.actualExpectedSourceFogDifferentBytes===0&&w.actualPhysicalUnknown>0&&w.actualPhysicalCurrent>0&&w.actualAllMarkersCurrent);
 await capture("04-actual-current-count-native-expanded-map","actual native expanded map lifecycle, exact current fog and actual physical topology (not hidden global map)");
 const closed=await rawProof.tapButton("lifecycle","close_map","actual-native-count-expanded-map-return");assert(closed.proof.reply.accepted&&closed.after.snapshot.active&&closed.after.snapshot.hud.lifecycle_state==="battle"&&closed.after.snapshot.session===before.snapshot.session&&closed.after.snapshot.native_viewport_recovery.actual_model_identity===modelIdentity&&closed.after.snapshot.hud.selected.length===0);
 receipt.actual_count_native_map_close=closed.proof;receipt.actual_count_visible_map_verified=true;save();
}
module.exports={actualCountNativeMapProof};
