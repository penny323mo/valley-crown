import fs from 'node:fs';import path from 'node:path';import {createHash} from 'node:crypto';
const root=path.resolve('recovery-r811-count6-paid-hex-native-source/count6-presentation-explored-source/actual-845-count6-explored-private/package');
const {authorizedMask,triangleSupported}=await import('file://'+root+'/runtime/actual-footprint-fit.mjs');
const {countAwareScope}=await import('file://'+root+'/runtime/count-aware-scene-authority.mjs');
const H=b=>createHash('sha256').update(b).digest('hex');
const file=path.resolve('recovery-current-count-cold-910c-union-source/paid-qa/count6/actual-count6-phase-4.json'),raw=fs.readFileSync(file),s=JSON.parse(raw);
for(const [k,p] of [['current','current_b64'],['explored','explored_b64'],['known','known_terrain_b64']])s.terrain[k]=Uint8Array.from(Buffer.from(s.terrain[p],'base64'));
if(!countAwareScope(s,6))throw Error('actual native count scope');
const row=s.settlement_authority.rows.find(x=>x.kind==='barracks'&&x.complete),mask=authorizedMask(s.terrain,row.cells),m=JSON.parse(fs.readFileSync(root+'/assets/barracks/barracks-source.json')),rawGeom=fs.readFileSync(root+'/assets/barracks/'+m.geometry_file);
if(H(rawGeom)!==m.geometry_sha256)throw Error('geometry pin');
const data=(x,integer=false)=>{const b=rawGeom.subarray(x.offset,x.offset+x.bytes);if(H(b)!==x.sha256)throw Error('stream pin');return integer?new Int32Array(b.buffer,b.byteOffset,b.byteLength/4):new Float32Array(b.buffer,b.byteOffset,b.byteLength/4)};
const [wx,,wz]=row.pose.world,co=Math.cos(row.pose.yaw),si=Math.sin(row.pose.yaw);
let total=0,failed=0,rows=[];
for(const f of m.surfaces){const v=data(f.streams.position),idx=data(f.streams.index,true),M=f.local_matrix;let fail=0,first=null;const trans=i=>{const x=v[i*3],y=v[i*3+1],z=v[i*3+2],a=M[0]*x+M[4]*y+M[8]*z+M[12],b=M[2]*x+M[6]*y+M[10]*z+M[14];return [wx+co*a+si*b,wz-si*a+co*b]};for(let i=0;i<idx.length;i+=3){const pts=[trans(idx[i]),trans(idx[i+1]),trans(idx[i+2])];total++;if(!triangleSupported(s.terrain,mask,pts)){failed++;fail++;first??=pts}}
rows.push({node:f.node_path,surface:f.surface,triangles:f.triangles,failed:fail,first});}
console.log(JSON.stringify({actual_source_packet_sha256:H(raw),nativeCount:6,nativeComplete:true,cell:row.cell,mask:row.cells.length,yaw:row.pose.yaw,geom_sha:m.geometry_sha256,triangles:total,failed,rows},null,2))
