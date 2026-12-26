"use strict";
/** Genuine pair gate for actual native authorized 12m camera and complete
 * paid house/garrison/market appearance. No crop, no public claim. */
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),assert=require('node:assert/strict'),{PNG}=require('pngjs');
const [D,pkt,arm]=process.argv.slice(2),J=p=>JSON.parse(fs.readFileSync(p)),H=p=>crypto.createHash('sha256').update(fs.readFileSync(p)).digest('hex');
const s=J(pkt),old=J(path.join(D,'old/receipt.json')),now=J(path.join(D,'new/receipt.json'));
for(const [r,v]of[[old,'old'],[now,'new']]) assert(r.variant===v&&r.arm===arm&&r.actual_backend==='webgpu'&&r.actual_close_visual_source_qualified&&r.actual_mature_frontage_visual_arm_qualified&&r.actual_frozen_diagnostic_rendered&&!r.errors.length&&r.actual_native_fixture_exit_cleanup_HOLD&&r.source_packet_sha256===H(pkt)&&r.source_view.orthographic_size===12&&r.actual_close_projection.not_crop_or_upscale&&!r.full_art_admission&&!r.public&&!r.playable);
assert.deepEqual(old.actual_native_authorized_camera_stage,now.actual_native_authorized_camera_stage);
assert.deepEqual(old.source_view,now.source_view);assert.deepEqual(old.module_sha256,now.module_sha256);
const a=old.actual.actual,b=now.actual.actual;
for(const k of ['artProfile','actors','currentWoodsArt','currentTerrainArt','currentFogVeil','currentTufts','currentNonwoodArt','actualNonwoodWithheld','terrain','staticRows','missing','tick','session','sequence'])assert.deepEqual(a[k],b[k],k);
assert.deepEqual(a.lighting.lighting,b.lighting.lighting);assert(b.lighting.within_target_texel);
assert.deepEqual(a.tevy.rendered.filter(x=>x.kind==='town_center'),b.tevy.rendered.filter(x=>x.kind==='town_center'));
const ids=[],rois=[],v=s.view,W=844,Ht=390,aspect=v.logical_rect[2]/v.logical_rect[3],height=v.orthographic_size,project=p=>{const d=p.map((x,i)=>x-v.position[i]),dot=q=>q.reduce((n,x,i)=>n+x*d[i],0);return[W*(.5+dot(v.basis[0])/(height*aspect)),Ht*(.5-dot(v.basis[1])/height)];};
const kinds={housing:[10982,2014,9,1.275,1.275,3.18],barracks:[4856,1330,21,2.125,2.125,3.83],market:[4368,3512,21,2.125,2.125,3.27]};
const oldRows=[...a.tevy.rendered.filter(x=>x.kind==='housing'||x.kind==='market'),...a.actualCurrentBarracks.rendered],newRows=[...b.tevy.rendered.filter(x=>x.kind==='housing'||x.kind==='market'),...b.actualCurrentBarracks.rendered];
assert(oldRows.length===6&&newRows.length===6);
const roi=(points,pad=8)=>[Math.floor(Math.min(...points.map(x=>x[0])))-pad,Math.floor(Math.min(...points.map(x=>x[1])))-pad,Math.ceil(Math.max(...points.map(x=>x[0])))+pad,Math.ceil(Math.max(...points.map(x=>x[1])))+pad];
for(const x of oldRows){const y=newRows.find(r=>r.id===x.id),[ot,nt,mask,hx,hz,hi]=kinds[x.kind],q=s.settlement_authority.rows.find(z=>z.key===x.id);assert(y&&q&&x.kind===y.kind&&x.triangles===ot&&y.triangles===nt&&x.actual_full_triangle_sat&&y.actual_full_triangle_sat&&x.actual_current_occupied_cells===mask&&y.actual_current_occupied_cells===mask&&q.cells.length===mask);assert.deepEqual(x.world,y.world);assert.equal(x.yaw,y.yaw);assert.deepEqual(y.world,q.pose.world);assert.equal(y.yaw,q.pose.yaw);
 const [wx,wy,wz]=y.world,theta=y.yaw,c=Math.cos(theta),z=Math.sin(theta),pts=[],shadow=[];
 for(const X of[-hx,hx])for(const Y of[0,hi])for(const Z of[-hz,hz]){const p=[wx+c*X+z*Z,wy+Y,wz-z*X+c*Z];pts.push(project(p));shadow.push(project([p[0]-3.1,wy,p[2]-3.1]),project([p[0]+3.1,wy,p[2]+3.1]),project([p[0]-3.1,wy,p[2]+3.1]),project([p[0]+3.1,wy,p[2]-3.1]));}
 const body=roi(pts,6),full=roi([...pts,...shadow],10);
 rois.push({id:x.id,kind:x.kind,actual_body_roi:body,actual_shadow_conservative_roi:full,meaningful_body:0,meaningful_with_shadow:0});
 ids.push({id:x.id,kind:x.kind,actual_same_position:x.world,actual_same_yaw:x.yaw,actual_current_mask_cells:mask,old_triangles:ot,new_triangles:nt,actual_full_triangle_sat:true});
}
const A=a.currentArchitectureContact,B=b.currentArchitectureContact;
assert(A.status==='PRIVATE_ACTUAL_ARCHITECTURE_CONTACT'&&B.status===A.status&&A.noncurrent_changed===0&&B.noncurrent_changed===0&&!A.actual_model_or_camera_mutation&&!B.actual_model_or_camera_mutation);
assert.deepEqual(A.actual_scene_roots.map(r=>r.id).sort(),B.actual_scene_roots.map(r=>r.id).sort());
assert(b.draws<=a.draws+12,'actual same close GPU draw budget');
const fn='actual-three-frozen-native-count.png',P=path.join(D,'old',fn),Q=path.join(D,'new',fn);assert(H(P)===old.screenshots[0].sha256&&H(Q)===now.screenshots[0].sha256);
const X=PNG.sync.read(fs.readFileSync(P)),Y=PNG.sync.read(fs.readFileSync(Q));assert.deepEqual([X.width,X.height,Y.width,Y.height],[844,390,844,390]);
const target={'paid-house':'site:0','paid-market':'site:8','paid-barracks':'site:4'}[arm];assert(target);let inside=0,outside=0;
const hit=(b,x,y)=>x>=b[0]&&x<b[2]&&y>=b[1]&&y<b[3];
for(let y=0;y<Ht;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4,diff=Math.max(...[0,1,2].map(k=>Math.abs(X.data[i+k]-Y.data[i+k])));if(diff<12)continue;const q=rois.filter(r=>hit(r.actual_shadow_conservative_roi,x,y));if(q.length){inside++;for(const r of q)r.meaningful_with_shadow++;}else outside++;for(const r of rois)if(hit(r.actual_body_roi,x,y))r.meaningful_body++;}
const t=rois.find(r=>r.id===target);assert(t&&t.meaningful_body>=500,'actual visible close major target architecture change');assert(outside<=Math.max(128,inside*.03),'actual bounded changed region including conservative source architecture shadow');const result={schema:'vc-actual-mature-three-frontage-close-pair/1',arm,actual_native_same_exact_current_packet:H(pkt),actual_native_fixture_cleanup_HOLD:true,actual_same_camera:old.source_view,actual_original_png_old_sha256:H(P),actual_original_png_new_sha256:H(Q),actual_old_new_same_model_fog_inputs:true,actual_full_native_paid_sat:ids,actual_target:t,actual_changed_pixels:{meaningful_inside:inside,meaningful_outside:outside},actual_rois:rois,actual_old_draws:a.draws,actual_new_draws:b.draws,actual_current_contact_old:A.actual_current_samples,actual_current_contact_new:B.actual_current_samples,actual_no_hidden_contact:true,actual_source_geometry_mature_candidate:true,actual_original_844x390_frames:true,no_crop_upscale:true,visual_review_pending:true,public:false,playable:false};fs.writeFileSync(path.join(D,'actual-mature-frontage-pair-proof.json'),JSON.stringify(result,null,2)+'\n');console.log(result);
