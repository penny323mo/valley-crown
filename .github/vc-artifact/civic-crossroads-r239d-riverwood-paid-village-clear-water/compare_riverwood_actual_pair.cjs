'use strict';const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict'),crypto=require('node:crypto'),{PNG}=require('pngjs');
const [dir,pkt,label]=process.argv.slice(2),J=p=>JSON.parse(fs.readFileSync(p)),H=b=>crypto.createHash('sha256').update(b).digest('hex'),a=J(path.join(dir,'old/receipt.json')),b=J(path.join(dir,'new/receipt.json')),raw=fs.readFileSync(pkt),s=JSON.parse(raw);
for(const r of [a,b])assert(r.actual_game_renderer_pass&&r.actual_backend==='webgpu'&&!r.errors.length&&r.source_packet_sha256===H(raw)&&r.label===label&&r.actual_native_tick===s.tick&&r.actual_native_session===s.session&&r.actual_native_sequence===s.sequence&&r.actual.actual.actualRiverwoodFrozen&&!r.playable&&!r.public&&r.actual_current_water_relief.actualSmoothShore);
const A=a.actual.actual,B=b.actual.actual;for(const f of ['source_view','native_png_sha256','source_packet_sha256','module_sha256'])assert.deepEqual(a[f],b[f]);for(const f of ['actors','staticRows','currentWoodsArt','currentFogVeil','currentTufts','terrain','actualCurrentBarracks','currentArchitectureContact','tevy'])assert.deepEqual(A[f],B[f],f+' source role/fee/fog/current contact unchanged');
const strip=x=>{const y={...x};delete y.actualLandscapeDefinition;return y};assert.deepEqual(strip(A.currentTerrainArt),strip(B.currentTerrainArt));
const L=A.lighting,M=B.lighting;assert.deepEqual(L,M,'exact accepted shadow/camera/caster fit remains');assert(L.actualAdaptiveShadow&&L.within_target_texel&&L.shadow_world_units_per_texel<=.04);
const x=fs.readFileSync(path.join(dir,'old/actual-riverwood-three-same-state.png')),y=fs.readFileSync(path.join(dir,'new/actual-riverwood-three-same-state.png'));assert(H(x)===a.screenshots[0].sha256&&H(y)===b.screenshots[0].sha256);
const prior={'paid-home':{old:'348927bb940ef12535bd218c1de5337fe2d4bc56c9870f31fd55f325c77f1462',draws:220,cap:237},'village-river-corridor':{old:'46e5b93634707c3e9ec191b050d4ab528d3a3f7ea12ddd451e5dedabd2930855',draws:276,cap:284}}[label];assert(prior&&H(x)===prior.old&&A.draws===prior.draws,'exact previously qualified R239 paid village baseline replay');
const p=PNG.sync.read(x),q=PNG.sync.read(y),W=844,HH=390;assert.deepEqual([p.width,p.height,q.width,q.height],[W,HH,W,HH]);
const t=s.terrain,cur=Buffer.from(t.current_b64,'base64'),seen=Buffer.from(t.explored_b64,'base64'),known=Buffer.from(t.known_terrain_b64,'base64'),v=s.view,cell=t.cell_m;
function cellAt(i,j){
 const sx=((i+.5)/W-.5)*v.orthographic_size*(W/HH),sy=(.5-(j+.5)/HH)*v.orthographic_size,[right,up,back]=v.basis;
 const O=v.position.map((x,k)=>x+sx*right[k]+sy*up[k]),z=O[1]/back[1],w=O.map((x,k)=>x-z*back[k]);return [Math.round(w[0]/cell),Math.round(w[2]/cell)];
}
function kind(q,r){if(Math.max(Math.abs(q),Math.abs(r))>=t.radius)return 0;const i=(r+t.radius)*t.width+q+t.radius;return cur[i]&&seen[i]&&[1,2,3].includes(known[i])?known[i]:0;}
let meaningful=0,delta=0,outside=0,wet=0,grass=0,boundary=0;
for(let j=0;j<HH;j++)for(let i=0;i<W;i++){
 const k=(j*W+i)*4,d=Math.abs(p.data[k]-q.data[k])+Math.abs(p.data[k+1]-q.data[k+1])+Math.abs(p.data[k+2]-q.data[k+2]);delta+=d;if(d<12)continue;meaningful++;
 const [u,vv]=cellAt(i,j),direct=kind(u,vv);if(direct===2)wet++;else if(direct===1)grass++;else {
  let support=false;for(let dz=-1;dz<=1;dz++)for(let dx=-1;dx<=1;dx++)if(kind(u+dx,vv+dz))support=true;
  if(support)boundary++;else outside++;
 }
}
const proof={private:true,public:false,playable:false,actualWebGPUSamePacket:true,label,sourcePacketSha256:H(raw),sameNativeCameraAndTick:true,sameActorsAndCurrentStockArt:true,noHiddenTerrainArt:true,logicalMapUnchanged:true,oldPngSha256:H(x),newPngSha256:H(y),actualChangedPixels12:meaningful,sumAbsoluteRgbDelta:delta,actualCurrentWaterChangedPixels:wet,actualCurrentGrassChangedPixels:grass,oneCellBoundaryPixels:boundary,actualOutsideCurrentOrBoundaryROI:outside,actualOriginalDraws:A.draws,actualNewDraws:B.draws,actualDrawGuard:prior.cap,actualTexel:M.shadow_world_units_per_texel,physicalMobilePerformanceUnverified:true};
fs.writeFileSync(path.join(dir,'paired-receipt.json'),JSON.stringify(proof,null,2)+'\n',{flag:'wx'});console.log(proof);
assert(B.draws===A.draws&&B.draws<=prior.cap&&M.shadow_world_units_per_texel<=.04&&outside===0,'strict original draw/shadow and current authority');if(label==='paid-home')assert(H(x)===H(y)&&meaningful===0,'exact zero-water paid village original pixel replay');else{const X=a.actual_current_water_relief.naturalBankEvidence,Y=b.actual_current_water_relief.naturalBankEvidence;assert(meaningful>=500&&wet>=500&&grass===0&&boundary===0&&Y.actualCore80Vertices>X.actualCore80Vertices*1.2&&Y.actualCore95Vertices>X.actualCore95Vertices&&Y.actualExactDryBoundaryVertices===X.actualExactDryBoundaryVertices,'clear water changes only true current wet pixels on actual paid corridor');}
