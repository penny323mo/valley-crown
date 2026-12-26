"use strict";
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto"),{PNG}=require("pngjs");
const D=path.resolve(process.argv[2]),H=b=>crypto.createHash("sha256").update(b).digest("hex"),J=p=>JSON.parse(fs.readFileSync(p));
const source=J(path.join(D,"assembled","actual-ab-source-binding.json")),native=J(path.join(D,"native","actual-native-proof.json")),rows=["baseline","canopy"].map(a=>{const p=path.join(D,a,"receipt.json");return {dir:path.dirname(p),r:J(p),receiptSha:H(fs.readFileSync(p))}});
const [a,b]=rows.map(x=>x.r);
for(const [i,x] of rows.entries()){
 const r=x.r;assert(r.schema==="vc-r197-same-actual-stock-packet-canopy-visual/1"&&r.arm===["baseline","canopy"][i]&&r.private&&!r.public&&!r.live_gameplay&&!r.playable&&r.actual_game_renderer_pass&&r.actual_stock_mask_geometry_verified&&!r.errors.length);
 assert(r.source_packet_sha256===native.packet_sha256&&r.source_packet_bytes===native.packet_bytes&&r.native_png_sha256===native.actual_native_same_state_png_sha256&&r.actual_native_tick===native.tick&&r.actual_native_session===native.session&&r.actual_native_sequence===native.sequence);
 assert.deepEqual(r.module_sha256,source[r.arm]);const p=path.join(x.dir,r.screenshots[0].file),bytes=fs.readFileSync(p);assert(H(bytes)===r.screenshots[0].sha256&&r.screenshots[0].unmodified&&r.screenshots[0].actual_pixels.nonblank);x.png=PNG.sync.read(bytes);assert.deepEqual([x.png.width,x.png.height],[844,390]);
}
assert.deepEqual(a.source_view,b.source_view);
assert.deepEqual(a.actual_current_stock_ids,b.actual_current_stock_ids);
assert(a.actual_woodland_count===b.actual_woodland_count&&a.actual_tree_count===a.actual_woodland_count*3&&b.actual_tree_count===b.actual_woodland_count*5);
assert(b.actual_woodland_source_triangles>a.actual_woodland_source_triangles);
const x=a.actual.actual,y=b.actual.actual;for(const k of ["tevy","currentTerrainArt","actors","staticRows","terrain","tick","session","sequence"])assert.deepEqual(x[k],y[k],k);
assert(x.lighting.lighting.hemisphere_intensity===1.38&&y.lighting.lighting.hemisphere_intensity===2.1&&y.lighting.source_material_unchanged);
let changed=0,luma0=0,luma1=0,n=0;const im0=rows[0].png,im1=rows[1].png;
for(let i=0;i<im0.data.length;i+=4){const [r0,g0,b0]=im0.data.subarray(i,i+3),[r1,g1,b1]=im1.data.subarray(i,i+3);changed+=Math.max(Math.abs(r0-r1),Math.abs(g0-g1),Math.abs(b0-b1))>12?1:0;luma0+=.2126*r0+.7152*g0+.0722*b0;luma1+=.2126*r1+.7152*g1+.0722*b1;n++}
assert(changed>1000);
const out={schema:"vc-r197-actual-stock-same-packet-private-visual-pair/1",actual_same_packet_both_webgl2:true,actual_native_tick:native.tick,actual_native_sequence:native.sequence,actual_native_session:native.session,source_packet_sha256:native.packet_sha256,actual_source_view_unchanged:true,actual_same_wood_stock_ids:a.actual_current_stock_ids,actual_old_tree_count:a.actual_tree_count,actual_new_tree_count:b.actual_tree_count,actual_old_source_triangles:a.actual_woodland_source_triangles,actual_new_source_triangles:b.actual_woodland_source_triangles,actual_baseline_draws:x.draws,actual_candidate_draws:y.draws,changed_pixels_above12:changed,total_pixels:n,mean_luma_baseline:luma0/n,mean_luma_candidate:luma1/n,actual_old_png_sha256:a.screenshots[0].sha256,actual_new_png_sha256:b.screenshots[0].sha256,actual_receipt_sha256s:rows.map(r=>r.receiptSha),only_changed_three_source_files:true,art_quality_root_review_pending:true,physical_iphone_perf_unverified:true,live_gameplay:false,public:false};
fs.writeFileSync(path.join(D,"actual-ab-visual-proof.json"),JSON.stringify(out,null,2)+"\n",{flag:"wx"});
console.log(JSON.stringify(out));
