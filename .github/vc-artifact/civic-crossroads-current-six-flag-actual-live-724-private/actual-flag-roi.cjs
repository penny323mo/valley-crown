'use strict';
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict');
const {PNG}=require('pngjs');
const sha=b=>crypto.createHash('sha256').update(b).digest('hex');
const eq=(a,b)=>assert.deepEqual(a,b);
function glb(p,r){
 const b=fs.readFileSync(path.join(p,'assets',r.file));assert.equal(b.length,r.bytes);assert.equal(sha(b),r.sha256);
 assert.equal(b.readUInt32LE(0),0x46546c67);assert.equal(b.readUInt32LE(4),2);assert.equal(b.readUInt32LE(8),b.length);
 const n=b.readUInt32LE(12);assert.equal(b.readUInt32LE(16),0x4e4f534a);const j=JSON.parse(b.subarray(20,20+n));
 assert.equal(b.readUInt32LE(24+n),0x004e4942);const bin=b.subarray(28+n,28+n+b.readUInt32LE(20+n));
 assert.equal(j.meshes.length,2);assert(!j.nodes.some(x=>x.matrix||x.translation||x.rotation||x.scale));assert.equal(j.meshes[1].primitives.length,1);
 const pr=j.meshes[1].primitives[0];assert((pr.mode??4)===4);
 function read(k,typ,com){const a=j.accessors[k],v=j.bufferViews[a.bufferView];assert.equal(a.type,typ);assert.equal(a.componentType,com);assert(!a.sparse);assert.equal(v.buffer,0);
 const stride=typ==='VEC3'?12:1;assert.equal(v.byteStride??stride,stride);const o=(v.byteOffset??0)+(a.byteOffset??0);assert(o+a.count*stride<=bin.length);
 return bin.subarray(o,o+a.count*stride)}
 return {pos:read(pr.attributes.POSITION,'VEC3',5126),idx:read(pr.indices,'SCALAR',5121)};
}
const med=a=>{assert(a.length);a.sort((x,y)=>x-y);return a[Math.floor(a.length/2)]};
function audit({packageDir,before,after,beforePng,afterPng,viewport,dpr,outDir,ownerClaim=false}){
 assert([1,2,3].includes(dpr));const catalog=JSON.parse(fs.readFileSync(path.join(packageDir,'assets/assembled-catalog.json')));
 const nativeAudit=fs.readFileSync(path.join(packageDir,'assets/flags/ACTUAL-FLAG-SOURCE-FACTORY-AUDIT.json'));
 assert.equal(sha(nativeAudit),'cbba65482f32ee5a2917e3fe34088557f477140e498f233be41589734678a91a');
 assert.equal(before.flag.owner,-1);assert.equal(before.flag.owner_team,-1);assert(after.flag.owner>=0);assert.equal(after.flag.owner_team,0);if(ownerClaim)assert.equal(after.flag.owner,0);
 for(const k of ['id','world','cell','yaw','marker_shape'])eq(before.flag[k],after.flag[k]);eq(before.view,after.view);eq(before.canvasRect,after.canvasRect);
 const shape=before.flag.marker_shape;assert(['central','outer'].includes(shape));
 function source(f,a,t){const key='flag:'+shape+':team:'+t;const row=catalog.statics.filter(x=>x.key===key);assert.equal(row.length,1);const r=row[0];
 assert.equal(a.key,key);assert.equal(a.actual_owner,f.owner);assert.equal(a.actual_owner_team,f.owner_team);assert.equal(a.actual_marker_shape,shape);assert.equal(a.actual_source_asset_sha256,r.sha256);assert.equal(a.actual_source_tint_hex,r.flag_tint_hex);assert.equal(a.actual_source_triangles,r.triangles);return {r,g:glb(packageDir,r)}}
 const B=source(before.flag,before.art,'neutral'),A=source(after.flag,after.art,'0');eq(B.g.pos,A.g.pos);eq(B.g.idx,A.g.idx);
 const pngB=fs.readFileSync(beforePng),pngA=fs.readFileSync(afterPng),ib=PNG.sync.read(pngB),ia=PNG.sync.read(pngA);
 eq([ib.width,ib.height],[viewport[0]*dpr,viewport[1]*dpr]);eq([ia.width,ia.height],[ib.width,ib.height]);
 const v=before.view,[vx,vy,vw,vh]=v.logical_rect,[rx,ry,rw,rh]=before.canvasRect;const h=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*vh/vw,w=h*vw/vh;
 const yaw=before.flag.yaw, origin=before.flag.world;assert(Number.isFinite(yaw)&&origin.length===3);
 const cos=Math.cos(yaw),sin=Math.sin(yaw);
 function project(x,y,z){const p=[origin[0]+x*cos+z*sin,origin[1]+y,origin[2]-x*sin+z*cos],delta=p.map((n,i)=>n-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*delta[i],0);
 const lx=vx+vw*(.5+dot(v.basis[0])/w),ly=vy+vh*(.5-dot(v.basis[1])/h);
 const ox=(rx+(lx-vx)*rw/vw)*dpr,oy=(ry+(ly-vy)*rh/vh)*dpr;
 assert(ox>=rx*dpr&&ox<(rx+rw)*dpr&&oy>=ry*dpr&&oy<(ry+rh)*dpr&&ox>=0&&ox<ib.width&&oy>=0&&oy<ib.height,'pennant must be fully inside actual camera canvas');return [ox,oy]}
 const points=[];for(let o=0;o<B.g.pos.length;o+=12)points.push(project(B.g.pos.readFloatLE(o),B.g.pos.readFloatLE(o+4),B.g.pos.readFloatLE(o+8)));
 assert.equal(B.g.idx.length/3,shape==='central'?40:6);const pixels=new Set;
 for(let o=0;o<B.g.idx.length;o+=3){const [a,b,c]=[...B.g.idx.subarray(o,o+3)].map(i=>points[i]);assert(a&&b&&c);const det=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);if(Math.abs(det)<.001)continue;
 for(let y=Math.floor(Math.min(a[1],b[1],c[1]));y<=Math.ceil(Math.max(a[1],b[1],c[1]));y++)for(let x=Math.floor(Math.min(a[0],b[0],c[0]));x<=Math.ceil(Math.max(a[0],b[0],c[0]));x++){if(x<0||y<0||x>=ib.width||y>=ib.height)continue;const u=((b[1]-c[1])*(x+.5-c[0])+(c[0]-b[0])*(y+.5-c[1]))/det, q=((c[1]-a[1])*(x+.5-c[0])+(a[0]-c[0])*(y+.5-c[1]))/det;if(Math.min(u,q,1-u-q)>=.05)pixels.add(y*ib.width+x)}}
 assert(pixels.size>=20,'visible actual pennant mask insufficient');
 const pre=[],post=[],delta=[];let changed=0;for(const p of pixels){const i=p*4,r=ib.data[i],g=ib.data[i+1],b=ib.data[i+2],R=ia.data[i],G=ia.data[i+1],B=ia.data[i+2];assert.equal(ib.data[i+3],255);assert.equal(ia.data[i+3],255);pre.push(b-r);post.push(B-R);delta.push((B-R)-(b-r));if(Math.abs(R-r)+Math.abs(G-g)+Math.abs(B-b)>24)changed++}
 const metrics={pixels:pixels.size,changed,preBlueRedMedian:med(pre),postBlueRedMedian:med(post),deltaBlueRedMedian:med(delta)};
 assert(changed>=Math.max(12,Math.ceil(.15*pixels.size))&&metrics.preBlueRedMedian<-10&&metrics.postBlueRedMedian>3&&metrics.deltaBlueRedMedian>=12,'actual rendered pennant color change HOLD: '+JSON.stringify(metrics));
 const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]),x0=Math.max(0,Math.floor(Math.min(...xs))-2),y0=Math.max(0,Math.floor(Math.min(...ys))-2),x1=Math.min(ib.width,Math.ceil(Math.max(...xs))+3),y1=Math.min(ib.height,Math.ceil(Math.max(...ys))+3);
 const crop=(im,name)=>{const c=new PNG({width:x1-x0,height:y1-y0});PNG.bitblt(im,c,x0,y0,c.width,c.height,0,0);const raw=PNG.sync.write(c);fs.writeFileSync(path.join(outDir,name),raw,{flag:'wx'});return sha(raw)};
 return {actualOwnClaim:ownerClaim,actualVisualChange:true,shape,flagId:before.flag.id,actualOwner:after.flag.owner,actualOwnerTeam:0,sourceBefore:B.r.sha256,sourceAfter:A.r.sha256,originalBefore:sha(pngB),originalAfter:sha(pngA),cropRectDevice:[x0,y0,x1-x0,y1-y0],beforeCrop:crop(ib,'actual-neutral-pennant-crop.png'),afterCrop:crop(ia,'actual-warden-pennant-crop.png'),metrics};
}
module.exports={audit};
