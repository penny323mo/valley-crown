import fs from 'node:fs';import crypto from 'node:crypto';import assert from 'node:assert/strict';
import {CONTACT,clipGround,rasterGroundContact} from './ground-contact-raster.mjs';
import {courtMasonryGeometry} from './masonry-court-geometry.mjs';
const H=b=>crypto.createHash('sha256').update(b).digest('hex'),[out,...files]=process.argv.slice(2);assert(!fs.existsSync(out)&&files.length>=2);
const g=courtMasonryGeometry(),rows=[];
for(const f of files){
 const b=fs.readFileSync(f),s=JSON.parse(b),a=s.terrain_art_current,t=s.terrain;
 assert(s.active&&s.lineage===3&&a.eligible&&a.schema==='vc-current-terrain-art/1'&&t.width===257&&!t.hex);
 const current=Buffer.from(t.current_b64,'base64'),known=Buffer.from(t.known_terrain_b64,'base64'),explored=Buffer.from(t.explored_b64,'base64'),authority=Buffer.from(a.authority_b64,'base64'),[ox,oz]=a.origin,[w,h]=a.size;
 assert.equal(authority.length,w*h*4);let nativeCurrent=0,nativeNoncurrent=0;for(let y=0;y<h;y++)for(let x=0;x<w;x++){const q=(oz+y+t.radius)*t.width+ox+x+t.radius,yes=authority[(y*w+x)*4]===255;if(yes){assert(current[q]&&explored[q]&&[1,2,3].includes(known[q]));nativeCurrent++;}else nativeNoncurrent++;}assert.equal(nativeCurrent,a.current_count);
 const polygons=[],keeps=[];for(const row of s.settlement_authority.rows.filter(q=>q.kind==='town_center'&&q.complete&&q.team===0)){
  assert.equal(row.cells.length,81);for(const [x,z] of row.cells){const q=(z+t.radius)*t.width+x+t.radius;assert(current[q]&&explored[q]&&known[q]);}
  const [wx,wy,wz]=row.pose.world,cos=Math.cos(row.pose.yaw),sin=Math.sin(row.pose.yaw);let count=0;
  for(let i=0;i<g.positions.length;i+=9){const tri=[0,3,6].map(j=>{const [x,y,z]=g.positions.slice(i+j,i+j+3);return [wx+x*cos+z*sin,wy+y,wz-x*sin+z*cos]});if(tri.every(v=>v[1]>CONTACT.height))continue;const p=clipGround(tri);if(p.length){polygons.push(p);count++;}}
  keeps.push({id:row.key,actual_native_cells:row.cells.length,real_source_ground_polygons:count});
 }
 const q=rasterGroundContact({origin:a.origin,size:a.size,cell_m:t.cell_m,authority,polygons});assert(q.changed>0&&!q.noncurrent&&q.visits<=CONTACT.maxSamples);const max=q.pixels.reduce((m,x)=>Math.max(m,x),0);assert.equal(max,255);
 rows.push({actual_native_packet_sha256:H(b),tick:s.tick,crop:a.origin.concat(a.size),actual_authorized_current_cells:nativeCurrent,actual_noncurrent_cells:nativeNoncurrent,actual_source_keep_rows:keeps,source_geometry_clipped_polygons:polygons.length,actual_changed_current_texels:q.changed,actual_noncurrent_changed_texels:q.noncurrent,max_raster_value:max,deterministic_cpu_contact_bytes_sha256:H(q.pixels),actual_raster_visits:q.visits});
}
const proof={schema:'vc-r224-current-architecture-contact-cpu-v1',scope:'actual native current crop with exact authored R223 geometry source only, no engine/browser/visual claim',contact:CONTACT,rows,public:false};const output=JSON.stringify(proof,null,2)+'\n';fs.writeFileSync(out,output,{flag:'wx'});console.log(H(output),JSON.stringify(rows.map(r=>({tick:r.tick,changed:r.actual_changed_current_texels,noncurrent:r.actual_noncurrent_changed_texels,polygons:r.source_geometry_clipped_polygons,visits:r.actual_raster_visits}))));
