"use strict";
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto"),{PNG}=require("pngjs");
const D=path.resolve(process.argv[2]),p=n=>path.join(D,n),J=n=>JSON.parse(fs.readFileSync(p(n))),H=b=>crypto.createHash("sha256").update(b).digest("hex");
const a=J("baseline/combined/receipt.json"),b=J("actual/combined/receipt.json");
assert(a.actual_game_renderer_pass&&b.actual_game_renderer_pass&&a.actual_integrated_terrain_fog_keep_canopy_verified&&b.actual_integrated_terrain_fog_keep_canopy_verified);
assert(a.actual_frozen_compact_hud_verified&&b.actual_frozen_compact_hud_verified&&!a.errors.length&&!b.errors.length);
assert(a.source_packet_sha256===b.source_packet_sha256&&a.source_packet_sha256==="cf0f3d33b36b4e84869755deae0458a5707a8ace9f879aa837e441b55f38cbf2");
for(const k of ["actual_native_tick","actual_native_session","actual_native_sequence","source_view","native_png_sha256","actual_current_stock_ids","actual_tree_count","actual_woodland_source_triangles"])assert.deepEqual(a[k],b[k],k);
const diff=Object.keys(a.module_sha256).filter(x=>a.module_sha256[x]!==b.module_sha256[x]);assert.deepEqual(diff,["current-terrain-pbr-r193.mjs"]);
assert(b.module_sha256[diff[0]]==="80320143418d296be4c05d1f5a31685bd30a958d161e58a8513fd4bb87f7bd8c");
for(const k of ["actors","terrain","tevy","currentWoodsArt","currentFogVeil","currentTufts","lighting","draws"])assert.deepEqual(a.actual.actual[k],b.actual.actual[k],k);
const pairs=[];for(let n=0;n<2;n++){const x=a.screenshots[n],y=b.screenshots[n],u=fs.readFileSync(p("baseline/combined/"+x.file)),v=fs.readFileSync(p("actual/combined/"+y.file));assert(H(u)===x.sha256&&H(v)===y.sha256);
 const i=PNG.sync.read(u),j=PNG.sync.read(v);assert.deepEqual([i.width,i.height,j.width,j.height],[844,390,844,390]);let changed=0,abs=0;for(let k=0;k<i.data.length;k+=4){let d=Math.max(...[0,1,2].map(c=>Math.abs(i.data[k+c]-j.data[k+c])));changed+=d>12;abs+=d;}assert(changed>1000);pairs.push({before:x.sha256,after:y.sha256,actual_pixels_change_gt12:changed,total:i.width*i.height,mean_max_channel_delta:abs/(i.width*i.height)});}
const proof={schema:"vc-r208-matched-real-pasture/1",actual_same_native_packet:true,source_packet_sha:a.source_packet_sha256,actual_same_actors_terrain_woods_keep_fog_hud_camera:true,only_changed_module:diff[0],actual_render_backend:b.actual_backend,same_authoritative_cell_mask:true,pairs,private:true,public:false,live_gameplay:false,visual_quality_pending_human_review:true};
fs.writeFileSync(p("actual-pasture-paired-proof.json"),JSON.stringify(proof,null,2)+"\n",{flag:"wx"});console.log(proof);
