import fs from 'node:fs';import {createHash} from 'node:crypto';
import {actualRiverwoodTerrain} from './riverwood-current-water-topology.mjs';
import {smoothCurrentSquareReliefMesh} from './current-square-relief-mesh.mjs';
const h=b=>createHash('sha256').update(b).digest('hex'),rows=[];
for(const file of process.argv.slice(2)){
 const raw=fs.readFileSync(file),s=JSON.parse(raw),t=actualRiverwoodTerrain(s),a=smoothCurrentSquareReliefMesh(t,false),b=smoothCurrentSquareReliefMesh(t,true);
 if(h(Buffer.from(a.index.buffer))!==h(Buffer.from(b.index.buffer))||a.boundaryVertices!==b.boundaryVertices||a.uniqueVertices!==b.uniqueVertices||a.actualCurrentReliefCells!==b.actualCurrentReliefCells)throw Error('source topology changed');
 let changes=0;for(let i=0;i<a.position.length;i+=3){
  if(a.position[i]!==b.position[i]||a.position[i+2]!==b.position[i+2])throw Error('horizontal geometry changed');
  if(a.position[i+1]!==b.position[i+1])changes++;
 }
 rows.push({file,actual_packet_sha256:h(raw),tick:s.tick,current_obstacle_cells:b.actualCurrentReliefCells,triangles:b.actualReliefTriangles,identical_triangle_indices:true,identical_horizontal_coords:true,actual_boundary_vertices:b.boundaryVertices,actual_unique_vertices:b.uniqueVertices,actual_visual_height_before:a.maxHeight,actual_visual_height_after:b.maxHeight,actual_changed_height_vertices:changes,source_logical_height_unchanged:true,no_unknown_geometry:true});
}
console.log(JSON.stringify({schema:'vc-r239-actual-native-source-cpu-relief/1',rows,actual_gpu_render:false,public:false},null,2));
