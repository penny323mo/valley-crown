import fs from 'node:fs';import {createHash} from 'node:crypto';import {validateNativeConstructionStage} from './native-construction-stage-contract.mjs';
const H=b=>createHash('sha256').update(b).digest('hex'),b=fs.readFileSync(process.argv[2]),s=JSON.parse(b),a=s.sites.find(x=>x.id===3);
for(const [dst,src]of [['current','current_b64'],['explored','explored_b64'],['known','known_terrain_b64']])s.terrain[dst]=Uint8Array.from(Buffer.from(s.terrain[src],'base64'));
const q=validateNativeConstructionStage(s,a);
if(q.triangles!==444||q.actual_native_footprint_cells!==21||q.geometry_sha256!=='fd620a7ed92234ed8de63cd9716f56e3f1cd5bdf6f13741dc2fc1043134e7019')throw Error('actual candidate native typed geometry contract mismatch');
console.log(JSON.stringify({actual_candidate_native_packet_sha256:H(b),actual_geometry_sha256:q.geometry_sha256,actual_native_triangles:q.triangles,actual_native_current_cells:q.actual_native_footprint_cells,actual_authenticated_current_native_wire:true,actual_webgpu:false,public:false},null,2));
