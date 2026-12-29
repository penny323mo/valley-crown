/** Warden civic great hall: an attached, sheltered roof lantern with actual
 * open timber framing and recessed louvres, stepped stone chimney and slate
 * raised ridge. Appends facets to the existing real licensed PBR buckets.
 * No added buildings, collisions, draws, materials or texture reads. */
import * as T from 'three/webgpu';
const ck=(q,m)=>{if(!q)throw Error('R34 Warden roof craft: '+m)};
const attrs=['position','normal','uv','color'];
const tint={stone:[.90,.83,.73],dressed:[.99,.93,.80],timber:[.68,.48,.30],roof:[.50,.72,.94],lead:[.78,.81,.83],recess:[.09,.11,.13],daub:[.98,.93,.79]};
const scales={stone:2.65,dressed:1.35,timber:.83,roof:1.10,lead:.90,recess:1,daub:1.5};
const names=Object.fromEntries(Object.keys(tint).map(k=>[k,'actual-original-warden-'+k]));
const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
export function buildRoofLantern(){
 const rows=new Map(),stats={actualOpenRoofLanterns:0,actualRoofLanternShutterLouvres:0,actualPhysicalSlateTiles:0,actualTimberPosts:0,actualExternalChimneys:0,actualChimneySteps:0,actualChimneyFlues:0,actualLanternClearFramedBays:0,actualLanternRoofPeakM:6.62,actualNativeFootprintUnchanged:true};
 const rgb=(k,m=1)=>tint[k].map(x=>Math.min(1,x*m));
 function tri(k,a,b,c,out,colour=rgb(k)){
  let n=cross(sub(b,a),sub(c,a)),l=Math.hypot(...n);ck(l>1e-9,'nondegenerate detail');
  if(dot(n,out)<0){[b,c]=[c,b];n=n.map(v=>-v)}n=n.map(v=>v/l);
  if(!rows.has(k))rows.set(k,{position:[],normal:[],uv:[],color:[]});
  const r=rows.get(k),axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),s=scales[k];
  for(const p of[a,b,c]){ck(p.every(Number.isFinite)&&p[0]>=-1.98&&p[0]<=.21&&p[1]>=3.36&&p[1]<=6.69&&p[2]>=-2.67&&p[2]<=.68,'strict in-hall occupied roof envelope');r.position.push(...p);r.normal.push(...n);r.color.push(...colour);r.uv.push(...(axis===1?[p[0]/s,p[2]/s]:axis===0?[(n[0]>0?-p[2]:p[2])/s,p[1]/s]:[(n[2]>0?p[0]:-p[0])/s,p[1]/s]));}
 }
 const quad=(k,a,b,c,d,out,colour)=>{tri(k,a,b,c,out,colour);tri(k,a,c,d,out,colour)};
 function solid(k,vs,colour=rgb(k)){
  const mid=vs.reduce((m,v)=>m.map((a,i)=>a+v[i]/8),[0,0,0]);
  for(const ids of [[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]){const p=ids.map(i=>vs[i]),fm=p.reduce((m,v)=>m.map((a,i)=>a+v[i]/4),[0,0,0]);quad(k,...p,sub(fm,mid),colour)}
 }
 const box=(k,x,X,y,Y,z,Z,colour=rgb(k))=>solid(k,[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z],[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],colour);
 function beam(k,a,b,w,d,colour=rgb(k)){
  const dir=sub(b,a),l=Math.hypot(...dir),axis=dir.map(x=>x/l),r=cross(axis,Math.abs(axis[1])>.9?[1,0,0]:[0,1,0]),rlen=Math.hypot(...r),u=r.map(x=>x/rlen),v=cross(axis,u),at=(p,s,t)=>p.map((x,i)=>x+u[i]*s*w/2+v[i]*t*d/2);
  solid(k,[at(a,-1,-1),at(a,1,-1),at(a,1,1),at(a,-1,1),at(b,-1,-1),at(b,1,-1),at(b,1,1),at(b,-1,1)],colour);
 }
 const cx=-1.125,cz=-.72,x=cx-.52,X=cx+.52,z=cz-.66,Z=cz+.66;
 // Saddle mounted into the real hall roof (ridge y4.47, eave 2.985);
 // the lower sheathing is intersected by existing roof and its sill bridges the ridge.
 const outerY=4.00,base=4.65,sill=4.83,cap=5.68;
 box('timber',x,X,outerY,base,z,Z,rgb('timber',.81));
 box('dressed',x-.035,X+.035,base-.025,sill-.075,z-.035,Z+.035,rgb('dressed',.88));
 box('timber',x-.048,X+.048,sill-.075,sill,z-.048,Z+.048);
 // Open bays between real posts; all four walls retain open arched bays
 // and visible diagonal oak braces. Inner dark louvre sets do not fill
 // the upper opening, so model has thickness / recess rather than stencil.
 for(const px of [x+.075,X-.075])for(const pz of[z+.075,Z-.075]){
   box('timber',px-.075,px+.075,sill,cap,pz-.075,pz+.075,rgb('timber',.9));stats.actualTimberPosts++;
 }
 box('timber',cx-.60,cx+.60,cap-.12,cap+.025,z-.035,z+.08);
 box('timber',cx-.60,cx+.60,cap-.12,cap+.025,Z-.08,Z+.035);
 box('timber',x-.035,x+.08,cap-.12,cap+.025,z+.08,Z-.08);
 box('timber',X-.08,X+.035,cap-.12,cap+.025,z+.08,Z-.08);
 for(const [v,sign] of [[z,-1],[Z,1]]){
  for(const px of [x+.075,X-.075]){
   const side=px<cx?1:-1;
   beam('timber',[px,cap-.44,v+sign*.012],[px+side*.26,cap-.13,v+sign*.012],.069,.08,rgb('timber',.95));
  }
  // Arch-like braces leave a genuinely unobstructed central opening;
  // four recessed angled louvres inside each bay.
  for(let i=0;i<4;i++){
   const y=sill+.05+i*.118,inner=v-sign*.145;
   const p=[[x+.17,y+.025,inner],[X-.17,y+.025,inner],[X-.17,y+.078,inner-sign*.10],[x+.17,y+.078,inner-sign*.10]];
   quad('timber',...p,[0,.8,sign],rgb('timber',.72+i*.035));stats.actualRoofLanternShutterLouvres++;
  }
  stats.actualLanternClearFramedBays++;
  tri('daub',[x,cap,v],[X,cap,v],[cx,6.49,v],[0,0,sign]);
  beam('timber',[x,cap,v+sign*.014],[cx,6.49,v+sign*.014],.082,.065);
  beam('timber',[X,cap,v+sign*.014],[cx,6.49,v+sign*.014],.082,.065);
  beam('timber',[cx,cap+.02,v+sign*.015],[cx,6.49,v+sign*.015],.085,.055,rgb('timber',.96));
 }
 for(const [v,sign] of [[x,-1],[X,1]]){
  for(const pz of[z+.075,Z-.075]){
   const side=pz<cz?1:-1;
   beam('timber',[v+sign*.012,cap-.44,pz],[v+sign*.012,cap-.13,pz+side*.30],.069,.08,rgb('timber',.95));
  }
  for(let i=0;i<4;i++){
   const y=sill+.05+i*.118,inner=v-sign*.145;
   quad('timber',[inner,y+.025,z+.16],[inner,y+.025,Z-.16],[inner-sign*.10,y+.078,Z-.16],[inner-sign*.10,y+.078,z+.16],[sign,.8,0],rgb('timber',.72+i*.035));stats.actualRoofLanternShutterLouvres++;
  }stats.actualLanternClearFramedBays++;
 }
 // Distinct deep eaves and layered weathered slate; all original hall and
 // donjon roof meshes remain intact. Real tiles take existing roof UV scale.
 for(const [edge,sgn] of [[cx-.66,-1],[cx+.66,1]]){
   const P=(u,t,h=0)=>[edge+(cx-edge)*t,5.69+(6.62-5.69)*t+h,z-.13+(Z-z+.26)*u],out=[sgn,1,0];
   quad('roof',P(0,0),P(1,0),P(1,1),P(0,1),out,rgb('roof',.86));
   quad('timber',P(0,0),P(1,0),P(1,0,-.09),P(0,0,-.09),[sgn,0,0],rgb('timber',.88));
   for(const u of[0,1])quad('timber',P(u,0),P(u,1),P(u,1,-.075),P(u,0,-.075),[0,0,u===0?-1:1],rgb('timber',.95));
   for(let j=0;j<6;j++)for(let i=-1;i<8;i++){
     const a=Math.max(0,(i-(j%2)*.5)/8+.004),b=Math.min(1,(i+1-(j%2)*.5)/8-.004);
     if(b-a<.02)continue;
     const lo=j/6,hi=Math.min(1,(j+1.13)/6),c=.82+.16*((i*17+j*23+89)%13)/12;
     quad('roof',P(a,lo,.026),P(b,lo,.026),P(b,hi,.008),P(a,hi,.008),out,rgb('roof',c));
     quad('roof',P(a,lo,.004),P(b,lo,.004),P(b,lo,.026),P(a,lo,.026),[sgn,0,0],rgb('roof',c*.74));stats.actualPhysicalSlateTiles++;
   }
 }
 box('lead',cx-.044,cx+.044,6.62,6.665,z-.13,Z+.13,rgb('lead',.9));
 stats.actualOpenRoofLanterns++;
 // A substantial stone kitchen chimney placed beneath the existing rear
 // roof slope, detached from the lantern but seated in the hall itself.
 // Its corbelled cap contains two genuinely open vertical flue holes.
 const sx=-.56,SX=.02,sz=-2.42,SZ=-1.88;
 box('stone',sx,SX,3.40,5.56,sz,SZ,rgb('stone',.9));
 box('dressed',sx-.036,SX+.036,5.49,5.61,sz-.036,SZ+.036);stats.actualChimneySteps++;
 box('stone',sx-.068,SX+.068,5.61,5.72,sz-.068,SZ+.068,rgb('stone',.97));stats.actualChimneySteps++;
 // two flues, rims in dressed stone around each cavity with dark inner
 // surface recessed into masonry above the real roof. No fake decal.
 const u=sx-.08,U=SX+.08,v=sz-.077,V=SZ+.077,mid=(u+U)/2,flueY=5.72,flueTop=6.00;
 for(const [a,b] of[[u,mid-.02],[mid+.02,U]]){
   const w=.083;
   box('dressed',a,b,flueY,flueTop,v,v+w);
   box('dressed',a,b,flueY,flueTop,V-w,V);
   box('dressed',a,a+w,flueY,flueTop,v+w,V-w);
   box('dressed',b-w,b,flueY,flueTop,v+w,V-w);
   quad('recess',[a+w,flueY+.006,v+w],[b-w,flueY+.006,v+w],[b-w,flueY+.006,V-w],[a+w,flueY+.006,V-w],[0,1,0],rgb('recess'));
   stats.actualChimneyFlues++;
 }
 stats.actualExternalChimneys++;
 const added=[...rows.values()].reduce((n,r)=>n+r.position.length/9,0);
 ck(added<=1400&&stats.actualOpenRoofLanterns===1&&stats.actualRoofLanternShutterLouvres===16&&stats.actualChimneyFlues===2,'bounded authored roof works');
 return {rows,stats,added};
}
export function appendRoofBucket(g,row){
 ck(attrs.every(k=>g.getAttribute(k)?.isBufferAttribute)&&Object.keys(g.attributes).length===4&&!Object.keys(g.morphAttributes).length,'exact prior bucket attributes');
 const src=g.index?g.toNonIndexed():g,ng=new T.BufferGeometry();
 for(const k of attrs){const a=src.getAttribute(k),extra=row[k],v=new Float32Array(a.array.length+extra.length);v.set(a.array);v.set(extra,a.array.length);ng.setAttribute(k,new T.Float32BufferAttribute(v,a.itemSize,a.normalized));}
 if(src!==g)src.dispose();ng.computeBoundingBox();ng.computeBoundingSphere();return ng;
}
export function createR34HallLantern(){
 let cache=null;
 return {augment(root,e){
   ck(e?.actualR26QualifiedTotalTriangles===35531&&e?.actualR31CivicMineralMaterials?.actualGradedMeshBuckets>=4,'exact admitted R33 civic keep');
   if(!cache){
    const b=buildRoofLantern(),entries=new Map();
    for(const [k,r]of b.rows){const name=names[k],m=root.getObjectByName(name);ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&!m.material.transparent,'exact existing real PBR bucket '+name);
      entries.set(name,{old:m.geometry,material:m.material,next:appendRoofBucket(m.geometry,r)});
    }
    cache={entries,report:{...b.stats,actualAddedTriangles:b.added,actualExistingMaterialTextureObjectsUnchanged:true,actualSourcePositionsNormalsUvsRetained:true,actualNoAdditionalDraws:true,actualNoNativeEntityAdded:true,actualTotalTriangleIncreasePct:b.added/35531*100}};
   }
   for(const [name,p]of cache.entries){const m=root.getObjectByName(name);ck(m?.geometry===p.old&&m.material===p.material,'identical previous immutable source '+name);m.geometry=p.next;}
   return cache.report;
 },dispose(){for(const p of cache?.entries.values()??[])p.next.dispose();cache=null;}};
}
