import fs from 'node:fs';import {createHash} from 'node:crypto';
import {actualRiverwoodTerrain,buildRiverwoodKnownGeometry} from './riverwood-current-water-topology.mjs';
import {currentNaturalRiverField} from './current-natural-river-field.mjs';
const h=b=>createHash('sha256').update(b).digest('hex'),rows=[];
for(const file of process.argv.slice(2)){
 const raw=fs.readFileSync(file),s=JSON.parse(raw),t=actualRiverwoodTerrain(s),data=buildRiverwoodKnownGeometry(t),old=h(Buffer.from(data.position.buffer)),a=currentNaturalRiverField(t,data);
 if(h(Buffer.from(data.position.buffer))!==old||h(fs.readFileSync(file))!==h(raw)||a.evidence.actualCurrentWetVertices!==data.currentWaterVertices)throw Error('source altered');
 rows.push({file,source_sha256:h(raw),tick:s.tick,actual_current_water_cells:data.currentWaterCells,source_position_sha256:old,candidate_position_sha256:h(Buffer.from(a.position.buffer)),candidate_normal_sha256:h(Buffer.from(a.normal.buffer)),candidate_field_sha256:h(Buffer.from(a.field.buffer)),...a.evidence});
}
console.log(JSON.stringify({schema:'vc-r239-actual-native-source-cpu-field/1',rows,actual_source_packets:true,actual_gpu_render:false,public:false},null,2));
