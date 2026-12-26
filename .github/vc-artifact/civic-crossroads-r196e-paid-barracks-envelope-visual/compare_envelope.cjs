"use strict";
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto"),{PNG}=require("pngjs");
const D=path.resolve(process.argv[2]),P=(...p)=>path.join(D,...p),J=(...p)=>JSON.parse(fs.readFileSync(P(...p))),H=b=>crypto.createHash("sha256").update(b).digest("hex"),eq=(a,b,label)=>assert.deepEqual(a,b,label);
let receipt={schema:"vc-r196e-actual-barracks-envelope-pair-private-v1",actual_same_native_packet:false,actual_geometry_only_private_candidate:false,actual_visual_pair_pass:false,public:false,playable:false,live_browser_input:false,errors:[]};
const save=()=>fs.writeFileSync(P("pair-comparison.json"),JSON.stringify(receipt,null,2)+"\n");
try{
 const a=J("baseline","receipt.json"),b=J("enlarged","receipt.json"),prior=J("archived","actual","receipt.json"),raw=fs.readFileSync(P("archived","native","actual-native-packet.json"));
 const packet=H(raw);assert(packet==="aecda9b6e0888d18508a549e569400aee3f3b647a1b1cca38e8a53b2b2bc9c31");
 for(const [r,arm,scale] of [[a,"baseline",1],[b,"enlarged",1.15]]){
  assert(r.arm===arm&&r.requested_barracks_scale===scale&&r.actual_backend==="webgl2"&&r.actual_game_renderer_pass&&r.actual_paid_completed_barracks_present&&r.actual_barracks_envelope_verified&&!r.errors.length&&r.source_packet_sha256===packet&&r.actual_native_tick===601&&r.actual_native_session===1&&r.actual_native_sequence===7);
  eq(r.source_view,prior.source_view,"same actual source camera"); // authoritative renderer evidence lives under actual.actual
 }
 const ea=a.actual.actual,eb=b.actual.actual;
 for(const k of ["tick","session","sequence","terrain","actors","staticRows","tevy","currentTerrainArt","draws","actual_source_roles_only","actual_world_geometry_loaded","exact_animation_telemetry"])eq(ea[k],eb[k],k);
 assert(!ea.missing.length&&!eb.missing.length&&ea.actualCurrentBarracks.rendered.length===1&&eb.actualCurrentBarracks.rendered.length===1&&!ea.actualCurrentBarracks.held.length&&!eb.actualCurrentBarracks.held.length);
 const x=ea.actualCurrentBarracks.rendered[0],y=eb.actualCurrentBarracks.rendered[0],yc={...y};delete yc.actual_candidate_uniform_scale;delete yc.actual_candidate_full_current_triangle_sat;
 eq(x,yc,"same exact actual paid asset identity/pose/material/triangles/current cells");assert(x.id==="site:3"&&x.triangles===4856&&x.actual_current_occupied_cells===21&&x.actual_full_triangle_sat&&y.actual_candidate_uniform_scale===1.15&&y.actual_candidate_full_current_triangle_sat);
 const roiA=a.actual_paid_site_projected_source_roi,roiB=b.actual_paid_site_projected_source_roi,roi=[Math.min(roiA[0],roiB[0]),Math.min(roiA[1],roiB[1]),Math.max(roiA[2],roiB[2]),Math.max(roiA[3],roiB[3])];
 assert((roiB[2]-roiB[0])>(roiA[2]-roiA[0])&&(roiB[3]-roiB[1])>(roiA[3]-roiA[1]));
 const pngs=["baseline","enlarged"].map((arm,i)=>{const f=P(arm,"actual-three-new-same-native-state.png"),raw=fs.readFileSync(f),r=i?b:a;assert(H(raw)===r.screenshots[0].sha256);return {raw,img:PNG.sync.read(raw),sha256:H(raw),bytes:raw.length};});
 const old=PNG.sync.read(fs.readFileSync(P("archived","actual","actual-three-new-same-native-state.png")));
 for(const q of pngs)eq([q.img.width,q.img.height],[844,390],"actual native CSS viewport");
 const [oldI,newI]=pngs.map(q=>q.img);let inside=0,outside=0,insideSum=0,outsideSum=0,baselineReplayDiff=0;
 for(let y=0;y<390;y++)for(let x=0;x<844;x++){
  const i=(y*844+x)*4,d=Math.max(...[0,1,2].map(k=>Math.abs(oldI.data[i+k]-newI.data[i+k])));
  if(Math.max(...[0,1,2].map(k=>Math.abs(old.data[i+k]-oldI.data[i+k])))>12)baselineReplayDiff++;
  if(x>=roi[0]&&x<roi[2]&&y>=roi[1]&&y<roi[3]){inside+=d>12;insideSum+=d;}else{outside+=d>12;outsideSum+=d;}
 }
 receipt={...receipt,actual_same_native_packet:true,actual_geometry_only_private_candidate:true,source_packet_sha256:packet,actual_site_id:3,actual_triangles:4856,actual_current_cells:21,actual_before_scale:1,actual_after_scale:1.15,actual_before_roi:roiA,actual_after_roi:roiB,actual_union_roi:roi,actual_meaningful_inside_pixels:inside,actual_meaningful_outside_pixels:outside,actual_color_delta_inside_sum:insideSum,actual_color_delta_outside_sum:outsideSum,actual_prior_baseline_replay_meaningful_diff:baselineReplayDiff,actual_prior_baseline_sha256:prior.screenshots[0].sha256,actual_original_before:{sha256:pngs[0].sha256,bytes:pngs[0].bytes},actual_original_after:{sha256:pngs[1].sha256,bytes:pngs[1].bytes},actual_shadow_fit_before:ea.lighting?.actual_shadow_fit,actual_shadow_fit_after:eb.lighting?.actual_shadow_fit,actual_same_draws:ea.draws===eb.draws,actual_visual_pair_pass:inside>=80&&outside<=2500&&baselineReplayDiff<=2500};
 save();assert(receipt.actual_visual_pair_pass,"actual local visual-change/source-repeat gate HOLD");
}catch(e){receipt.errors.push(String(e));save();console.error(e);process.exitCode=1;}
