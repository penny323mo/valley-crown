"use strict";
const fs=require("node:fs"),path=require("node:path"),H=b=>require("node:crypto").createHash("sha256").update(b).digest("hex"),J=p=>JSON.parse(fs.readFileSync(p)),assert=require("node:assert/strict"),{PNG}=require("pngjs");
const root=process.argv[2],f=(...a)=>path.join(root,...a),raw=fs.readFileSync(f("archived/native/actual-native-packet.json")),s=JSON.parse(raw),past=J(f("archived/actual/receipt.json")),a=J(f("baseline/receipt.json")),b=J(f("layered/receipt.json"));
for(const [r,arm] of [[a,"baseline"],[b,"layered"]]){
 assert.equal(fs.readFileSync(f(arm+".exit"),"utf8").trim(),"0");assert.equal(r.arm,arm);
 assert(r.actual_game_renderer_pass&&!r.live_gameplay&&!r.playable&&!r.public&&!r.errors.length);
 assert.equal(r.source_packet_sha256,H(raw));assert.equal(r.actual_native_tick,s.tick);assert.equal(r.actual_native_sequence,s.sequence);assert.equal(r.actual_native_session,s.session);assert.deepEqual(r.source_view,s.view);
 assert(r.actual.firstFrame.webgl2_context_confirmed&&r.actual.actual.actual_backend==="webgl2"&&!r.actual.actual.actual_world_geometry_loaded&&!r.actual.actual.terrain.unknownRendered);
}
const x=a.actual.actual,y=b.actual.actual;
for(const key of ["actors","staticRows","terrain","lighting","tevy","missing","session","tick","sequence"])assert.deepEqual(y[key],x[key],"same actual presentational state "+key);
assert.equal(a.module_sha256["dynamic-battle-scene.mjs"],"5f93f020f33c14f5b7106f6c481aa7c338278f0fb0a84c274f5fa9e054559c86");
assert.equal(b.module_sha256["dynamic-battle-scene.mjs"],"4b01264557b42da176a53be12f0d1068f935f15a18b9871da204b5d9bb9d5072");
for(const key of ["bridge-client.mjs","tevy-pilot.mjs","tevy-catalog-loader.mjs","current-terrain-pbr.mjs","live-directed-daylight.mjs"])assert.equal(a.module_sha256[key],b.module_sha256[key]);
assert(b.actual_r193_local_layers_verified);
const cur=Buffer.from(s.terrain.current_b64,"base64"),exp=Buffer.from(s.terrain.explored_b64,"base64"),known=Buffer.from(s.terrain.known_terrain_b64,"base64");
let kc=0,cc=0;for(let i=0;i<known.length;i++){const k=exp[i]>0&&[1,2,3].includes(known[i]),c=cur[i]>0;assert(!c||k);kc+=k;cc+=c;}
assert.equal(y.currentFogVeil.knownCount,kc);assert.equal(y.currentFogVeil.currentCount,cc);assert.equal(y.currentFogVeil.unknownCount,known.length-kc);
for(const key of ["current","reserved","paid","gate","unknown_or_noncurrent_zero","source_shader_sha","crop","all_hidden_payload_zero"])assert.deepEqual(y.currentTerrainArt[key],x.currentTerrainArt[key],"same exact terrain authority "+key);
function png(r,dir){
 const p=f(dir,"actual-three-new-same-native-state.png"),bytes=fs.readFileSync(p);assert.equal(H(bytes),r.screenshots[0].sha256);assert.equal(bytes.length,r.screenshots[0].bytes);assert(r.screenshots[0].actual_pixels.nonblank&&r.screenshots[0].unmodified);const q=PNG.sync.read(bytes);assert.deepEqual([q.width,q.height],[844,390]);return {q,sha:H(bytes),bytes:bytes.length};
}
const old=png(a,"baseline"),next=png(b,"layered");let changes=0,sum=0,box=[844,390,-1,-1];for(let i=0;i<844*390;i++){let d=0;for(let c=0;c<3;c++)d+=Math.abs(old.q.data[i*4+c]-next.q.data[i*4+c]);sum+=d;if(d){changes++;const u=i%844,v=Math.floor(i/844);box=[Math.min(box[0],u),Math.min(box[1],v),Math.max(box[2],u),Math.max(box[3],v)];}}
assert(changes>0);
const receipt={schema:"vc-r193-actual-same-packet-layered-pair-v1",actual_same_native_packet:true,source_packet_sha256:H(raw),actual_session:s.session,actual_tick:s.tick,actual_sequence:s.sequence,actual_view:s.view,actual_backend:"webgl2",actual_fog_counts:{known:kc,current:cc,unknown:known.length-kc},actual_tufts:y.currentTufts,actual_same_entities_camera_terrain_authority:true,baseline:{sha256:old.sha,bytes:old.bytes,receipt_sha256:H(fs.readFileSync(f("baseline/receipt.json")))},layered:{sha256:next.sha,bytes:next.bytes,receipt_sha256:H(fs.readFileSync(f("layered/receipt.json")))},archived_original_three_sha256:past.screenshots[0].sha256,pixel_difference:{changed:changes,total:844*390,mean_rgb_channel_delta:sum/(844*390*3),bbox:box},actual_visual_proof:true,root_visual_review_required:true,visual_quality_admitted:false,live_gameplay:false,playable:false,physical_iphone:false,webgpu:false,public:false};
fs.writeFileSync(f("actual-comparison.json"),JSON.stringify(receipt,null,2)+"\n",{flag:"wx"});
