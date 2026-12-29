const fs=require("fs"),assert=require("assert"),vm=require("vm");
const path=process.argv[2]||"/tmp/vc-r34-work/maps/qualified-launch.js";
const src=fs.readFileSync(path,"utf8"),a=src.indexOf("const makeStaticCrossroadsTitle=(()=>{"),b=src.indexOf("return installCrossroadsTitle;})();",a);
assert(a>=0&&b>a);
class Element{
 constructor(tag){this.tag=tag;this.children=[];this.dataset={};this.attrs={};this.classList={add:()=>{}};this.handlers={}}
 append(...x){this.children.push(...x)}
 replaceChildren(...x){this.children=x}
 setAttribute(k,v){this.attrs[k]=String(v)}
 addEventListener(k,v){this.handlers[k]=v}
}
const root=new Element("body"),window={ValleyCrownNewEngineSaveNamespace:"vc-three-v1"},document={body:root,createElement:t=>new Element(t),createElementNS:(ns,t)=>new Element(t),createTextNode:t=>t};
const sandbox={window,document,structuredClone,r29MountReleasePanel:()=>{},r29MenuChanged:()=>{}};
vm.createContext(sandbox);vm.runInContext(src.slice(a,b+"return installCrossroadsTitle;})();".length)+"\nthis.factory=makeStaticCrossroadsTitle",sandbox);
let checks=0;function ok(x,l){assert(x,l);checks++}
const packets=[],host=sandbox.factory({enabled:true,saveNamespace:"vc-three-v1",expectedBackend:"webgl2",qualifiedTimber4Only:true});
const native=window.ValleyCrownTitleBridge,lease="title:r34-census-test";
native.attach(s=>packets.push(JSON.parse(s)),lease);
const rows=[];for(const n of [2,4,6])for(const act of ["new","continue"]){rows.push({token:"title_button:"+(rows.length+1),name:(act==="new"?"NewPockets":"ContinuePockets")+n,action:act,label:act,count:n,lineage:0,enabled:true,rect:[0,0,44,44]})}
const snapshot={schema:"vc-crossroads-title/1",lease,generation:1,sequence:1,active:true,state:"crossroads_title",rows,viewport:[844,390],labels:{},picker_count:0};
function receive(s){native.receive(JSON.stringify({schema:snapshot.schema,lease,type:"snapshot",snapshot:s}),lease)}
function flatten(n){if(!n||typeof n==="string")return[];return[n,...n.children.flatMap(flatten)]}
receive(snapshot);
let nodes=flatten(root);ok(nodes.filter(x=>x.dataset?.mapOpeningCount).length===3,"three real native count cards rendered");
for(const n of [2,4,6]){
 const btn=nodes.filter(x=>x.dataset?.actualTitleCount===String(n));
 ok(btn.length===2,"both actual native controls present");
 ok(btn.every(x=>x.disabled===(n!==4)),"4 only enabled");
 ok(nodes.some(x=>x.dataset?.mapOpeningCount===String(n)),"count-specific actual summary");
}
ok(nodes.some(x=>x.dataset?.balancedDistance==="false"&&x.textContent.includes("公平性仍需評估")),"six-player disparity disclosed");
host.route(rows[0]);host.route(rows[4]);ok(packets.length===0,"blocked direct route 2/6 even when native enabled");
for(const x of nodes.filter(x=>["2","6"].includes(x.dataset?.actualTitleCount)))x.handlers.click?.();ok(packets.length===0,"disabled row cannot create request");
host.route(rows[2]);ok(packets.length===1&&packets[0].token===rows[2].token,"4P real native token preserved");
const variant={...snapshot,generation:2,sequence:2,state:"new_variant",picker_count:4,rows:[
 {...rows[2],name:"CrossroadsNewStandard",action:"new_variant",lineage:2,token:"title_button:31"},
 {...rows[2],name:"CrossroadsNewTimber",action:"new_variant",lineage:3,token:"title_button:32"}
]};receive(variant);nodes=flatten(root);ok(nodes.filter(x=>x.dataset?.actualTitleLineage==="2").length===0,"standard unavailable variant not made playable");
ok(nodes.filter(x=>x.dataset?.actualTitleLineage==="3").some(x=>!x.disabled),"Timber4 native actual button preserved");
host.route(variant.rows[0]);ok(packets.length===1,"standard route rejected");
host.route(variant.rows[1]);ok(packets.length===2&&packets[1].token===variant.rows[1].token,"Timber4 exact lineage token preserved");
console.log(JSON.stringify({scope:"detached actual title factory with explicit native protocol snapshot fixture, no live browser or mobile qualification",checks,passed:checks,blocked_2_6:true,actual_timber4_route_unchanged:true}));
