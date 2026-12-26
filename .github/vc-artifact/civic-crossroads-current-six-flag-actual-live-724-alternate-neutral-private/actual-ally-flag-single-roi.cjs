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
function auditOwned({packageDir,frame,originalPng,viewport,dpr,outDir}){
 assert.equal(frame.flag.owner,1);assert.equal(frame.flag.owner_team,0);assert.equal(frame.flag.id,1);assert.equal(frame.flag.marker_shape,'outer');
 const catalog=JSON.parse(fs.readFileSync(path.join(packageDir,'assets/assembled-catalog.json')));
 const nativeAudit=fs.readFileSync(path.join(packageDir,'assets/flags/ACTUAL-FLAG-SOURCE-FACTORY-AUDIT.json'));assert.equal(sha(nativeAudit),'cbba65482f32ee5a2917e3fe34088557f477140e498f233be41589734678a91a');
 const key='flag:outer:team:0',rs=catalog.statics.filter(x=>x.key===key);assert.equal(rs.length,1);const r=rs[0],a=frame.art;assert.equal(a.key,key);assert.equal(a.actual_owner,1);assert.equal(a.actual_owner_team,0);assert.equal(a.actual_marker_shape,'outer');assert.equal(a.actual_source_asset_sha256,r.sha256);assert.equal(a.actual_source_tint_hex,'#71a8bb');assert.equal(a.actual_source_triangles,174);
 const g=glb(packageDir,r);const raw=fs.readFileSync(originalPng),im=PNG.sync.read(raw);eq([im.width,im.height],[viewport[0]*dpr,viewport[1]*dpr]);const v=frame.view,[vx,vy,vw,vh]=v.logical_rect,[rx,ry,rw,rh]=frame.canvasRect,h=v.keep_aspect===1?v.orthographic_size:v.orthographic_size*vh/vw,w=h*vw/vh,yaw=frame.flag.yaw,origin=frame.flag.world,cos=Math.cos(yaw),sin=Math.sin(yaw);
 const points=[];for(let o=0;o<g.pos.length;o+=12){const x=g.pos.readFloatLE(o),y=g.pos.readFloatLE(o+4),z=g.pos.readFloatLE(o+8),p=[origin[0]+x*cos+z*sin,origin[1]+y,origin[2]-x*sin+z*cos],delta=p.map((n,i)=>n-v.position[i]),dot=b=>b.reduce((n,x,i)=>n+x*delta[i],0),lx=vx+vw*(.5+dot(v.basis[0])/w),ly=vy+vh*(.5-dot(v.basis[1])/h),ox=(rx+(lx-vx)*rw/vw)*dpr,oy=(ry+(ly-vy)*rh/vh)*dpr;assert(ox>=rx*dpr&&ox<(rx+rw)*dpr&&oy>=ry*dpr&&oy<(ry+rh)*dpr&&ox>=0&&ox<im.width&&oy>=0&&oy<im.height);points.push([ox,oy]);}
 assert.equal(g.idx.length/3,6);const pixels=new Set;
 for(let o=0;o<g.idx.length;o+=3){const [a,b,c]=[...g.idx.subarray(o,o+3)].map(i=>points[i]);assert(a&&b&&c);const det=(b[1]-c[1])*(a[0]-c[0])+(c[0]-b[0])*(a[1]-c[1]);if(Math.abs(det)<.001)continue;
 for(let y=Math.floor(Math.min(a[1],b[1],c[1]));y<=Math.ceil(Math.max(a[1],b[1],c[1]));y++)for(let x=Math.floor(Math.min(a[0],b[0],c[0]));x<=Math.ceil(Math.max(a[0],b[0],c[0]));x++){if(x<0||y<0||x>=im.width||y>=im.height)continue;const u=((b[1]-c[1])*(x+.5-c[0])+(c[0]-b[0])*(y+.5-c[1]))/det,q=((c[1]-a[1])*(x+.5-c[0])+(a[0]-c[0])*(y+.5-c[1]))/det;if(Math.min(u,q,1-u-q)>=.05)pixels.add(y*im.width+x)}}
 assert(pixels.size>=20,'actual owned pennant mask too small');const blue=[];let colored=0;for(const p of pixels){const i=p*4,R=im.data[i],G=im.data[i+1],B=im.data[i+2];assert.equal(im.data[i+3],255);blue.push(B-R);if(B-R>3&&G-R>3)colored++}
 const metrics={pixels:pixels.size,blueRedMedian:med(blue),blueGreenColorCount:colored};assert(metrics.blueRedMedian>3&&colored>=Math.ceil(pixels.size*.45),'actual owned visible source pennant hue HOLD '+JSON.stringify(metrics));
 const xs=points.map(p=>p[0]),ys=points.map(p=>p[1]),x0=Math.max(0,Math.floor(Math.min(...xs))-2),y0=Math.max(0,Math.floor(Math.min(...ys))-2),x1=Math.min(im.width,Math.ceil(Math.max(...xs))+3),y1=Math.min(im.height,Math.ceil(Math.max(...ys))+3);
 const c=new PNG({width:x1-x0,height:y1-y0});PNG.bitblt(im,c,x0,y0,c.width,c.height,0,0);const b=PNG.sync.write(c);fs.writeFileSync(path.join(outDir,'actual-ally-owned-pennant-single-crop.png'),b,{flag:'wx'});
 return{actualOwnedSourceVisible:true,actualHumanClaim:false,actualBeforeAfterPair:false,flagId:1,actualOwner:1,actualOwnerTeam:0,sourceSha256:r.sha256,originalSha256:sha(raw),cropSha256:sha(b),cropRectDevice:[x0,y0,x1-x0,y1-y0],metrics};
}
module.exports={auditOwned};
