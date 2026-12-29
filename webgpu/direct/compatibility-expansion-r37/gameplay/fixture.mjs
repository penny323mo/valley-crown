/** Synthetic native and actual Three geometry contract (not browser gameplay). */
import assert from "node:assert/strict";
import {mkdtemp,symlink,copyFile,mkdir,rm} from "node:fs/promises";
import {tmpdir} from "node:os";
import {join,dirname,resolve} from "node:path";
import {fileURLToPath,pathToFileURL} from "node:url";
const here=dirname(fileURLToPath(import.meta.url)),pkg=resolve(process.argv[2]??"/tmp/vc-r36-candidate/package"),tmp=await mkdtemp(join(tmpdir(),"vc-r37-duty-fixture-"));
let checks=0;const ck=(v,m)=>{assert.ok(v,m);checks++;};
try{
 const mod="compatibility-native-selection-duty-r37.mjs";await copyFile(join(here,mod),join(tmp,mod));
 // Symlink same pinned renderer dependency tree. Node resolves real path
 // for dependencies of the R15 marker module; package-local import mapping
 // is needed in both directories, via a copied R15 module.
 await copyFile(join(pkg,"runtime/compatibility-actual-selection-r15.mjs"),join(tmp,"compatibility-actual-selection-r15.mjs"));
 await symlink(join(pkg,"runtime/compatibility-native-map-topology-r6.mjs"),join(tmp,"compatibility-native-map-topology-r6.mjs"));
 await mkdir(join(tmp,"node_modules"));await symlink(join(pkg,"vendor/three"),join(tmp,"node_modules/three"));
 const T=await import(pathToFileURL(join(pkg,"vendor/three/build/three.webgpu.js")).href);
 const {createNativeDutySelectionBatches,nativeDuty,dutyGeometry,readDutyLegend,DUTIES}=await import(pathToFileURL(join(tmp,mod)).href);
 const {selectionMarkerGeometry}=await import(pathToFileURL(join(tmp,"compatibility-actual-selection-r15.mjs")).href);
 const mk=(id,mode='idle',kind='worker',cargo=0,material=0)=>({id,mode,kind,seat:0,team:0,hp:40,selected:true,cell:[id,0],world:[id*.85,0,0],yaw:0,has_cargo:cargo>0,cargo_amount:cargo,cargo_material:material});
 const actors=[mk(1),mk(2,"gather"),mk(3,"gather","worker",8,1),mk(4,"build"),mk(5,"attack","spear"),mk(6,"move","horse"),mk(7,"other","armour")];
 for(const [i,duty] of ["idle","gather","carry","engineer","attack","move","other"].entries())ck(nativeDuty(actors[i]).duty===duty,"exact native mode/cargo");
 ck(nativeDuty(mk(1,"gather","worker",2,3)).duty==="gather","bad cargo material not rendered as loaded");
 ck(nativeDuty(mk(1,"return","worker",0)).duty==="other","return mode is not inferred delivery");
 ck(nativeDuty(mk(1,"gather","spear",5)).duty==="other","soldier cargo not inferred");
 for(const role of ["worker","spear","bow","horse","armour","other"]){
  const old=selectionMarkerGeometry(role),g=dutyGeometry(role);
  ck(g.getAttribute("position").count===240&&JSON.stringify(Array.from(g.getAttribute("position").array))===JSON.stringify(Array.from(old.getAttribute("position").array)),"same exact 80-triangle contour");
  const c=g.getAttribute("color"),o=old.getAttribute("color");ck(c.getX(0)===1&&c.getY(0)===1&&c.getZ(0)===1&&Array.from(c.array.slice(360)).every((v,i)=>v===o.array[360+i]),"white inner band and unchanged dark border");
  old.dispose();g.dispose();
 }
 const width=257,radius=128,area=width*width,mask=()=>new Uint8Array(area).fill(1),terrain={width,radius,hex:false,current:mask(),explored:mask(),known:mask()};
 const state=(rows=actors,patch={},hud={})=>({active:true,lineage:3,seat:0,input_allowed:true,paused:false,session:1,sequence:20,tick:7,terrain,actors:rows,view:{},hud:{lifecycle_state:"battle",selected:rows.map(a=>a.id),...hud},...patch});
 const group=new T.Group(),renderer=createNativeDutySelectionBatches(group);
 const s=state();renderer.begin(s,(_v,w)=>w[0]<7*.85);for(const a of actors)renderer.add(a);
 ck(renderer.add(actors[0])===false,"duplicate prevented");let receipt=renderer.flush();
 ck(receipt.actualSelectedRenderedIds.length===6&&receipt.actualMarkerTriangles===6*80&&receipt.actualInstancedMarkerBatches===3,"six visible units; no increase in triangles or role batches");
 ck(receipt.actualR37DutySelection.rows.find(r=>r.id===3).actual_cargo.amount===8&&receipt.actualR37DutySelection.counts.carry===1&&!receipt.actualR37DutySelection.counts.other,"true cargo and off-camera absence");
 const worker=group.children.find(x=>x.name.endsWith(":worker"));ck(worker.count===4&&worker.instanceColor.count===4,"one worker batch/instance color");
 const color=new T.Color();worker.getColorAt(2,color);ck(color.distanceTo===undefined&&color.r>color.g&&color.g>color.b,"actual instance uses carry color");
 const ev={actualR15Selection:receipt};
 const legend=readDutyLegend(s,ev,true);ck(legend.rendered===6&&legend.total===7&&legend.rows.find(r=>r.duty==="carry").count===1,"legend only actual on-camera markers");
 ck(readDutyLegend({...s,sequence:21},ev,true)===null&&readDutyLegend(s,ev,false)===null,"stale/hold hidden");
 const fake={...s,actors:s.actors.map(a=>a.id===3?{...a,cargo_amount:9}:a)};ck(readDutyLegend(fake,ev,true)===null,"cargo mismatch no legend");
 const bad={...s,hud:{...s.hud,selected:[1,1,2]}};renderer.begin(bad,()=>true);ck(renderer.add(actors[0])===false&&renderer.flush().actualSelectedRenderedIds.length===0&&worker.count===0,"invalid selection clears");
 const hidden={...s,terrain:{...terrain,current:terrain.current.slice()}};hidden.terrain.current[radius*width+radius+2]=0;renderer.begin(hidden,()=>true);
 ck(renderer.add(actors[1])===false&&renderer.add({...actors[0],hp:0})===false&&renderer.add({...actors[0],seat:2})===false&&renderer.add({...actors[0],selected:false})===false,"no fog, dead, other seat, unselected markers");
 renderer.begin(s,()=>true);renderer.add(actors[0]);receipt=renderer.flush();ck(receipt.actualMarkerTriangles===80&&receipt.actualR37DutySelection.counts.idle===1&&worker.count===1,"reuse decreases actual instances");
 renderer.clear();ck(worker.count===0&&worker.visible===false,"clear marker");
 renderer.dispose();ck(group.children.length===0,"dispose all batches");
 console.log(JSON.stringify({scope:"synthetic native/real pinned Three geometry/instance contract only; no live browser or phone claim",checks,pass:true,triangle_count_per_mark:80,extra_draws_per_duty:0,duty_labels:Object.keys(DUTIES),native_readback_only:true},null,2));
}finally{await rm(tmp,{recursive:true,force:true});}
