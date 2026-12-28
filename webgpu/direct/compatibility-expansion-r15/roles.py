"""R15 readable actual-selected regiment ground marks, one instanced draw
per visible selected role (never more than previous one draw per actor).
Presentation only: no native movement, selection, target or rig change."""
from pathlib import Path

ART='runtime/compatibility-actual-selection-r15.mjs'

def once(s,a,b):
    if s.count(a)!=1: raise ValueError('R15 selection anchor mismatch '+a[:120])
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'import * as T from "three/webgpu";','import * as T from "three/webgpu";\nimport {createActualSelectionBatches} from "./compatibility-actual-selection-r15.mjs";')
    s=once(s,'const ringGeo=new T.RingGeometry(.43,.51,40),ringMat=new T.MeshBasicMaterial({color:0xf1d791,side:T.DoubleSide}),rings=new Map();\n function selection(id,a){let mark=rings.get(id);if(!mark){mark=new T.Mesh(ringGeo,ringMat);mark.rotation.x=-Math.PI/2;entityGroup.add(mark);rings.set(id,mark);}mark.visible=!!a.selected;mark.position.fromArray(a.world);mark.position.y+=.025;}',
    'const r15Selection=createActualSelectionBatches(entityGroup);\n function selection(id,a){r15Selection.add(a);}')
    s=once(s,'for(const n of rings.values())n.visible=false;','r15Selection.begin(s,cameraVisible);')
    s=once(s,'  for(const [kind,list] of [["keep",s.keeps],["site",s.sites],["stock",s.stocks],["flag",s.flags]])for(const a of list){',
    '  const r15Selected=r15Selection.flush();\n  for(const [kind,list] of [["keep",s.keeps],["site",s.sites],["stock",s.stocks],["flag",s.flags]])for(const a of list){')
    s=once(s,'lastEvidence={actualR11Throughput:', 'lastEvidence={actualR15Selection:r15Selected,actualR11Throughput:')
    s=once(s,'if(!currentScope(s)){ridge?.hide();','if(!currentScope(s)){r15Selection.clear();ridge?.hide();')
    s=once(s,'ringGeo.dispose();ringMat.dispose();','r15Selection.dispose();')
    return s

SOURCE=r"""// A world-space visual annotation of real native selection, NOT an order,
// projected hit region, inferred formation, unit or navigation geometry.
// Contrast stroke + substantial role contour, one mesh per active role;
// each instance has exactly the old 80 triangles. No texture or light.
import * as T from "three/webgpu";
const seg=20, TAU=Math.PI*2;
const themes=Object.freeze({
 worker:{ink:0xf9d58b,description:"amber four-lug work detail",rx:1,rz:1,flutes:4,tip:.025},
 spear:{ink:0xffedb3,description:"ivory angular infantry",rx:1,rz:1,flutes:4,tip:.045},
 bow:{ink:0x9be3db,description:"cool teal soft archery oval",rx:1.06,rz:.97,flutes:2,tip:.03},
 horse:{ink:0xd7eaff,description:"pale silver-blue cavalry ellipse",rx:1,rz:1.32,flutes:2,tip:.025},
 armour:{ink:0xf8dcb8,description:"cream broad heavy infantry",rx:1.07,rz:1.07,flutes:4,tip:.035},
 other:{ink:0xf5e7ab,description:"neutral warm selection",rx:1,rz:1,flutes:0,tip:0}
});
const roleOf = k=>Object.hasOwn(themes,k)?k:"other";
export function selectionMarkerGeometry(kind){
 const t=themes[roleOf(kind)], positions=[],colors=[];
 const bright=new T.Color(t.ink),edge=new T.Color(0x272922);
 // continuous outer dark stroke and thick, independently bright interior.
 // 20 segments * two bands * 2 triangles = 80 old-budget triangles.
 const bands=[[.345,.49,bright],[.49,.59,edge]];
 function point(rad,i){const theta=i*TAU/seg,flute=t.flutes?Math.pow(Math.max(0,Math.cos(theta*t.flutes)),4)*t.tip:0,r=rad+flute*(rad/.59);return [Math.cos(theta)*r*t.rx,0,Math.sin(theta)*r*t.rz];}
 function tri(a,b,c,color){positions.push(...a,...b,...c);for(let j=0;j<3;j++)colors.push(color.r,color.g,color.b);}
 for(const [lo,hi,c] of bands)for(let i=0;i<seg;i++){
   const a=point(lo,i),b=point(hi,i),d=point(lo,i+1),e=point(hi,i+1);
   tri(a,d,b,c);tri(b,d,e,c);
 }
 const g=new T.BufferGeometry();g.setAttribute("position",new T.Float32BufferAttribute(positions,3));g.setAttribute("color",new T.Float32BufferAttribute(colors,3));g.computeBoundingSphere();
 return g;
}
export function createActualSelectionBatches(group){
 const material=new T.MeshBasicMaterial({color:0xffffff,vertexColors:true,side:T.DoubleSide,toneMapped:false,depthWrite:false});
 const cache=new Map(),frame=new Map(),q=new T.Quaternion(),up=new T.Vector3(0,1,0),pos=new T.Vector3(),one=new T.Vector3(1,1,1),mat=new T.Matrix4();
 let scope=null,isOnCamera=null;
 const empty=()=>{for(const row of cache.values()){row.mesh.visible=false;row.mesh.count=0;}};
 function clear(){scope=null;isOnCamera=null;frame.clear();empty();}
 function begin(s,visible){clear();scope=s;isOnCamera=visible;}
 function add(a){
   if(!scope||a.seat!==scope.seat||a.selected!==true||!scope.hud.selected.includes(a.id))return false;
   if(!Array.isArray(a.world)||a.world.length!==3||!a.world.every(Number.isFinite)||!isOnCamera(scope.view,a.world))return false;
   const kind=roleOf(a.kind);if(!frame.has(kind))frame.set(kind,[]);
   // Exactly one current rendered actor id from source; duplicate defensive guard.
   const rows=frame.get(kind);if(rows.some(x=>x.id===a.id))return false;
   rows.push({id:a.id,world:a.world.slice(),yaw:Number.isFinite(a.yaw)?a.yaw:0});return true;
 }
 function flush(){
   const result={actualSelectedRenderedIds:[],actualVisibleSelectedRoleCounts:{},actualMarkerRoleProfiles:{},actualInstancedMarkerBatches:0,actualOldPerActorDrawUpperBound:0,actualMarkerTriangles:0,actualWorldPositionBasis:"native actor world + 0.025m ground marker clearance only",actualNativeSelectionUnchanged:true,noFabricatedOrdersOrFormation:true};
   for(const [kind,rows] of frame){
    if(!rows.length)continue;
    let row=cache.get(kind),n=rows.length;
    if(!row||row.capacity<n){
     const capacity=2**Math.ceil(Math.log2(n));
     const g=row?.geometry??selectionMarkerGeometry(kind);
     if(row){row.mesh.removeFromParent();row.mesh.dispose();}
     const mesh=new T.InstancedMesh(g,material,capacity);mesh.name="actual-r15-selection:"+kind;
     mesh.instanceMatrix.setUsage(T.DynamicDrawUsage);mesh.frustumCulled=false;mesh.renderOrder=2;group.add(mesh);row={geometry:g,mesh,capacity};cache.set(kind,row);
    }
    row.mesh.count=n;row.mesh.visible=true;
    for(let i=0;i<n;i++){
      const a=rows[i];pos.set(a.world[0],a.world[1]+.025,a.world[2]);
      // Round infantry contours don't invent a heading. Only the cavalry
      // ellipse follows its exact native yaw, to fit the elongated horse.
      q.setFromAxisAngle(up,kind==="horse"?a.yaw:0);mat.compose(pos,q,one);row.mesh.setMatrixAt(i,mat);
      result.actualSelectedRenderedIds.push(a.id);
    }
    row.mesh.instanceMatrix.needsUpdate=true;
    result.actualVisibleSelectedRoleCounts[kind]=n;
    result.actualMarkerRoleProfiles[kind]=themes[kind].description;
    result.actualInstancedMarkerBatches++;
    result.actualOldPerActorDrawUpperBound+=n;
    result.actualMarkerTriangles+=(row.geometry.attributes.position.count/3)*n;
   }
   return result;
 }
 return {begin,add,flush,clear,dispose(){clear();for(const row of cache.values()){row.mesh.removeFromParent();row.mesh.dispose();row.geometry.dispose();}cache.clear();material.dispose();}};
}
"""

def overlay(p):return {ART:SOURCE.encode()}
