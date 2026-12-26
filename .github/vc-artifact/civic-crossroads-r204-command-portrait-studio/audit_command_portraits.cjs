"use strict";
const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto"),assert=require("node:assert/strict"),{PNG}=require("pngjs");
const D=path.resolve(process.argv[2]),source=path.resolve(process.argv[3]),P=(...q)=>path.join(D,...q),J=p=>JSON.parse(fs.readFileSync(p)),H=b=>crypto.createHash("sha256").update(b).digest("hex"),read=p=>fs.readFileSync(p);
const m=J(P("command-portraits.json")),r=J(P("studio-receipt.json")),pins=J(source),names=["worker-team0","spear-team0","bow-team0","tevy-housing","tevy-market","tevy-keep","complete-barracks"];
assert(m.schema==="vc-actual-command-portraits-v1"&&m.private===true&&!m.public&&!m.gameplay_screenshot&&m.actual_source_render&&m.backend==="webgl2"&&r.complete&&r.actual_backend==="webgl2"&&!r.errors.length&&r.gameplay_screenshot===false&&r.actual_native_world_rendered===false&&r.manifest_sha256===H(read(P("command-portraits.json")))&&r.source_pins_sha256===H(read(source)));
assert.deepEqual(Object.keys(m.entries).sort(),names.slice().sort());assert.deepEqual(Object.keys(r.entries).sort(),names.slice().sort());
const gaf=path.join(path.dirname(source),"actual-role-source-geometry-audit.json"),ga=J(gaf);assert(H(read(gaf))===pins.actual_role_geometry_audit_sha256&&ga.status==="ACTUAL_REUSABLE_ROLE_SKINS_CLIPS_EXPORT_VERIFIED"&&!ga.public);
for(const [key,p] of Object.entries(pins.roles)){const q=ga.roles.find(r=>r.file===path.basename(p.file)&&r.team===0);assert(q&&q.sha256===p.sha256&&q.bytes===p.bytes&&q.source_geometry.triangles===p.source_triangles&&q.actual_role_factory&&!q.whole_world_geometry);}
let rows=[],seen=new Set(),credit=new Set(),total=0;
for(const name of names){
 const x=m.entries[name],e=r.entries[name],p=pins.roles[name]??pins.tevy[name]??pins.barracks,expected=p.sha256??p.source_asset_sha256;
 assert(x.source_asset_sha256===expected&&x.source_triangles===p.source_triangles&&x.backend==="webgl2"&&x.actual_source_render&&x.file==="icons/"+name+".png"&&x.sha256===e.sha256&&x.bytes===e.bytes&&e.actual_studio_proof.actual_canvas_direct_png&&e.actual_studio_proof.actual_alpha_context&&!e.actual_studio_proof.gameplay_screenshot);
 assert.deepEqual(x.license_refs,p.license_refs);assert(x.license_refs.length>0);
 for(const f of x.license_refs){const b=read(P(f.file));assert(b.length===f.bytes&&H(b)===f.sha256,"exact actual source credit "+f.file);credit.add(f.file);}
 const b=read(P(x.file));assert(b.length===x.bytes&&H(b)===x.sha256&&!seen.has(x.sha256));seen.add(x.sha256);total+=b.length;
 assert(b.readUInt32BE(16)===256&&b.readUInt32BE(20)===256&&b[24]===8&&b[25]===6);
 const im=PNG.sync.read(b);let bg=0,fg=0,part=0,loX=256,loY=256,hiX=-1,hiY=-1,bins=new Set(),edge=0;
 for(let y=0;y<256;y++)for(let x=0;x<256;x++){const i=(y*256+x)*4,q=im.data[i+3];if(q===0)bg++;else{loX=Math.min(loX,x);loY=Math.min(loY,y);hiX=Math.max(hiX,x);hiY=Math.max(hiY,y);if(y<3||x<3||y>=253||x>=253)edge++;if(q<255)part++;}if(q>=128){fg++;bins.add(((im.data[i]>>4)<<8)|((im.data[i+1]>>4)<<4)|(im.data[i+2]>>4));}}
 assert(bg>=8000&&fg>=1500&&bins.size>=24&&edge===0&&loX>=5&&loY>=5&&hiX<=250&&hiY<=250);
 assert.deepEqual(e.alpha.actual_alpha_bounds,[loX,loY,hiX+1,hiY+1]);assert(e.alpha.transparent_pixels===bg&&e.alpha.foreground_pixels===fg&&e.alpha.partial_alpha_pixels===part&&e.alpha.actual_rgb_bins===bins.size);
 if(pins.roles[name]){const a=e.actual_studio_proof.actual_source_pose;assert(a.actual_source_animation_pose&&a.clip===p.pose_clip&&a.seconds===p.pose_seconds&&a.actual_joint_count===p.actual_joint_count&&a.actual_max_joint_pose_delta>1e-4);}
 if(name==="complete-barracks")assert(e.actual_studio_proof.actual_paid_current_sat&&e.actual_studio_proof.actual_paid_source_id===3&&e.actual_studio_proof.actual_paid_source_tick===601);
 rows.push({key:name,file:x.file,sha256:x.sha256,bytes:x.bytes,source_asset_sha256:x.source_asset_sha256,source_triangles:x.source_triangles,backend:x.backend,alpha:{foreground:fg,transparent:bg,partially_transparent:part,bounds:[loX,loY,hiX+1,hiY+1],color_bins:bins.size},actual_source_render:true});
}
assert(total<=7*512000&&!r.errors.length);
const out={schema:"vc-r204-independent-actual-command-portraits-audit-v1",actual_all7_source_images:true,actual_direct_rgba8_png:true,actual_original_model_sources_verified:true,actual_exact_license_files:credit.size,actual_source_pins_sha256:H(read(source)),actual_manifest_sha256:H(read(P("command-portraits.json"))),actual_studio_receipt_sha256:H(read(P("studio-receipt.json"))),actual_total_png_bytes:total,rows,gameplay_screenshot:false,public:false};
fs.writeFileSync(P("independent-portrait-audit.json"),JSON.stringify(out,null,2)+"\n",{flag:"wx"});console.log(JSON.stringify(out,null,2));
