"use strict";
const fs=require("node:fs"),path=require("node:path"),assert=require("node:assert/strict"),crypto=require("node:crypto"),{PNG}=require("pngjs");
const D=path.resolve(process.argv[2]),P=n=>path.join(D,n),J=n=>JSON.parse(fs.readFileSync(P(n))),H=b=>crypto.createHash("sha256").update(b).digest("hex");
const pairs=[];
for(const n of [2,6]){
 const c=n+"p",a=J("baseline/"+c+"/new/receipt.json"),b=J("candidate/"+c+"/new/receipt.json");
 assert(a.actual_frozen_diagnostic_rendered&&b.actual_frozen_diagnostic_rendered&&!a.errors.length&&!b.errors.length&&a.actual_backend==="webgl2"&&b.actual_backend==="webgl2");
 for(const k of ["source_packet_sha256","source_packet_bytes","native_receipt_sha256","actual_native_tick","actual_native_sequence","actual_native_session","source_view"])assert.deepEqual(a[k],b[k],k);
 const mod=Object.keys(a.module_sha256).filter(x=>a.module_sha256[x]!==b.module_sha256[x]);assert.deepEqual(mod,["current-terrain-pbr-r199.mjs"]);assert(b.module_sha256[mod[0]]==="c134e48ea22ea5520aacfca5f06bb0ef240aad17344c25a30c6f7e0c0370d9df");
 const xa=a.actual.actual,xb=b.actual.actual;
 for(const k of ["actors","terrain","tevy","currentWoodsArt","currentNonwoodArt","staticRows","lighting","draws","currentTerrainArt"]){if(k in xa)assert.deepEqual(xa[k],xb[k],k);}
 const x=fs.readFileSync(P("baseline/"+c+"/new/"+a.screenshots[0].file)),y=fs.readFileSync(P("candidate/"+c+"/new/"+b.screenshots[0].file));assert(H(x)===a.screenshots[0].sha256&&H(y)===b.screenshots[0].sha256);
 const i=PNG.sync.read(x),j=PNG.sync.read(y);assert.deepEqual([i.width,i.height,j.width,j.height],[844,390,844,390]);let changed=0;for(let k=0;k<i.data.length;k+=4){if(Math.max(...[0,1,2].map(c=>Math.abs(i.data[k+c]-j.data[k+c])))>12)changed++;}
 assert(changed>1000);pairs.push({count:n,before:H(x),after:H(y),actual_changed_pixels_gt12:changed,actual_same_native_packet:a.source_packet_sha256,actual_backend:b.actual_backend});
}
fs.writeFileSync(P("actual-count-pasture-pairs.json"),JSON.stringify({schema:"vc-r215-actual-count-aware-pasture",pairs,private:true,public:false,live_gameplay:false,only_changed_renderer_module:"current-terrain-pbr-r199.mjs"},null,2)+"\n",{flag:"wx"});
