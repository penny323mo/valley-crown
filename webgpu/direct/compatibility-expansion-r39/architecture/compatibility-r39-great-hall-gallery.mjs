/** Original courtyard great-hall gallery and paired west roof dormers.
 * Physically connected to the existing hall; existing exact material buckets.
 * No new gameplay geometry, assets, material draws or outside cell support.
 */
import {appendRoofBucket} from './compatibility-r34-hall-lantern.mjs';
const ck=(v,m)=>{if(!v)throw Error('R39 hall gallery '+m)};
const sub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0);
const palette={timber:[.69,.48,.28],daub:[.98,.92,.76],roof:[.75,.92,.99],lead:[.80,.83,.81],recess:[.10,.13,.14],dressed:[.96,.91,.79]};
const scale={timber:.83,daub:1.5,roof:1.1,lead:.9,recess:1,dressed:1.35};
const shade=(k,s=1)=>palette[k].map(v=>Math.min(v*s,1));
export function buildHallGalleryR39(){
 const rows=new Map(),stats={actualHallGallery:0,actualGalleryOpenFrontBays:0,actualGalleryLoadBearingPosts:0,actualGalleryDiagonalBrackets:0,actualGalleryBalusters:0,actualGableOpenLouvres:0,actualDeepGabledDormers:0,actualDormerRecessedLights:0,actualGalleryAndDormerRoofTiles:0,actualGalleryWidthMetres:2.75,actualGalleryProjectionMetres:.88,actualMaximumNewRoofHeight:4.45,actualNative81CellsUnchanged:true};
 function tri(k,a,b,c,o,color=shade(k)){
  let n=cross(sub(b,a),sub(c,a)),l=Math.hypot(...n);ck(l>1e-9,'nondegenerate face');
  if(dot(n,o)<0){[b,c]=[c,b];n=n.map(x=>-x);}n=n.map(x=>x/l);
  let r=rows.get(k);if(!r){r={position:[],normal:[],uv:[],color:[]};rows.set(k,r);}
  const axis=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),s=scale[k];
  for(const p of[a,b,c]){ck(p.every(Number.isFinite)&&Math.abs(p[0])<=3.78&&Math.abs(p[2])<=3.78&&p[1]>=0&&p[1]<=4.45,'within existing hall/keep envelope '+p);
   r.position.push(...p);r.normal.push(...n);r.color.push(...color);r.uv.push(...(axis===1?[p[0]/s,p[2]/s]:axis===0?[(n[0]>0?-p[2]:p[2])/s,p[1]/s]:[(n[2]>0?p[0]:-p[0])/s,p[1]/s]));
  }
 }
 const quad=(k,a,b,c,d,o,col)=>{tri(k,a,b,c,o,col);tri(k,a,c,d,o,col)};
 function solid(k,v,col=shade(k)){
  const mid=v.reduce((a,p)=>a.map((q,i)=>q+p[i]/8),[0,0,0]);
  for(const ids of[[0,1,2,3],[4,7,6,5],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]){const a=ids.map(i=>v[i]),m=a.reduce((q,p)=>q.map((z,i)=>z+p[i]/4),[0,0,0]);quad(k,...a,sub(m,mid),col);}
 }
 function box(k,x,X,y,Y,z,Z,col=shade(k)){ck(x<X&&y<Y&&z<Z,'positive solid');solid(k,[[x,y,z],[X,y,z],[X,y,Z],[x,y,Z],[x,Y,z],[X,Y,z],[X,Y,Z],[x,Y,Z]],col);}
 function beam(k,a,b,w,d,col=shade(k)){
  const p=sub(b,a),l=Math.hypot(...p),u=p.map(v=>v/l),s=cross(u,Math.abs(u[1])>.9?[1,0,0]:[0,1,0]),v=s.map(q=>q/Math.hypot(...s)),n=cross(u,v);
  const at=(q,i,j)=>q.map((x,k)=>x+i*v[k]*w/2+j*n[k]*d/2);
  solid(k,[at(a,-1,-1),at(a,1,-1),at(a,1,1),at(a,-1,1),at(b,-1,-1),at(b,1,-1),at(b,1,1),at(b,-1,1)],col);
 }
 // Projecting timber gallery on the old hall courtyard facade Z=.79.
 // Floor and structural braces seat directly in its stone/jetty, open
 // entrance and windows remain. Front is a real three-bay arcade, not wall.
 const L=-2.53,R=.22,mid=(L+R)/2,back=.74,front=1.67,deck=1.70,eave=2.94,peak=4.32;
 box('timber',L,R,1.54,deck,back,front,shade('timber',.84));
 const posts=[L+.09,L+.96,L+1.85,R-.09];
 for(const x of posts){
  box('timber',x-.083,x+.083,deck,eave,front-.13,front+.02,shade('timber',.92));stats.actualGalleryLoadBearingPosts++;
  box('dressed',x-.095,x+.095,deck-.018,deck+.09,front-.145,front+.035);
  beam('timber',[x,1.15,back],[x,1.55,front-.12],.105,.09,shade('timber',.80));stats.actualGalleryDiagonalBrackets++;
 }
 box('timber',L-.015,R+.015,eave-.14,eave,front-.15,front+.04);
 box('timber',L,R,deck+.46,deck+.55,front-.10,front+.01,shade('timber',.88));
 for(let j=0;j<posts.length-1;j++){
  const a=posts[j],b=posts[j+1];
  for(const x of[a+.19,a+.37,a+.55,a+.73])if(x<b-.14){
   box('timber',x-.026,x+.026,deck+.045,deck+.47,front-.083,front-.016,shade('timber',.96));stats.actualGalleryBalusters++;
  }
  for(const [x,sgn] of[[a,1],[b,-1]]){beam('timber',[x,eave-.46,front-.054],[x+sgn*.28,eave-.105,front-.054],.075,.085,shade('timber',.88));stats.actualGalleryDiagonalBrackets++;}
  stats.actualGalleryOpenFrontBays++;
 }
 for(const x of[L+.03,R-.03]){
  box('timber',x-.045,x+.045,deck+.46,deck+.55,back,front-.10);
  beam('timber',[x,deck+.09,back+.20],[x,deck+.46,front-.13],.06,.06);
 }
 // Broad cream timber-framed projecting gable provides actual silhouette.
 // The backing around the central louvres is segmented, no pasted window.
 const z=front+.035;
 const wx=mid-.20,WX=mid+.20,wy=3.23,WY=3.76;
 const gableY=x=>eave+(peak-eave)*(1-Math.abs(x-mid)/(R-mid));
 const P=(x,y,d=0)=>[x,y,z+d];
 tri('daub',P(L,eave),P(wx,eave),P(wx,gableY(wx)),[0,0,1]);
 tri('daub',P(WX,eave),P(R,eave),P(WX,gableY(WX)),[0,0,1]);
 quad('daub',P(wx,eave),P(WX,eave),P(WX,wy),P(wx,wy),[0,0,1]);
 quad('daub',P(wx,WY),P(WX,WY),P(WX,gableY(WX)),P(wx,gableY(wx)),[0,0,1]);
 tri('daub',P(wx,gableY(wx)),P(WX,gableY(WX)),P(mid,peak),[0,0,1]);
 quad('recess',P(wx,wy,-.13),P(WX,wy,-.13),P(WX,WY,-.13),P(wx,WY,-.13),[0,0,1]);
 for(const x of[wx,WX])quad('timber',P(x,wy),P(x,WY),P(x,WY,-.13),P(x,wy,-.13),[x===wx?1:-1,0,0]);
 for(let i=0;i<5;i++){const y=wy+.035+i*.095;quad('timber',P(wx,y,-.058),P(WX,y,-.058),P(WX,y+.043,-.09),P(wx,y+.043,-.09),[0,1,1],shade('timber',.77));stats.actualGableOpenLouvres++;}
 for(const [a,b] of [[[L,eave,z+.013],[mid,peak,z+.013]],[[R,eave,z+.013],[mid,peak,z+.013]],[[L,eave+.06,z+.014],[R,eave+.06,z+.014]],[[wx,wy-.06,z+.014],[wx,WY+.06,z+.014]],[[WX,wy-.06,z+.014],[WX,WY+.06,z+.014]],[[wx,wy-.055,z+.014],[WX,wy-.055,z+.014]],[[wx,WY+.055,z+.014],[WX,WY+.055,z+.014]],[[mid,WY+.09,z+.013],[mid,peak-.06,z+.013]],[[L+.45,eave+.12,z+.014],[wx-.10,3.78,z+.014]],[[R-.45,eave+.12,z+.014],[WX+.10,3.78,z+.014]]]){
  beam('timber',a,b,.09,.074,shade('timber',.97));
 }
 // Slate sheets and physically overlapping courses over the gallery and dormers.
 function tiled(P,out,normalSide,N,M){
  quad('roof',P(0,0),P(1,0),P(1,1),P(0,1),out,shade('roof',.78));
  quad('timber',P(0,0),P(1,0),P(1,0,-.08),P(0,0,-.08),normalSide,shade('timber',.84));
  for(let y=0;y<M;y++)for(let x=-1;x<N;x++){
    let a=Math.max(0,(x-(y%2)*.5)/N+.004),b=Math.min(1,(x+1-(y%2)*.5)/N-.004);if(b-a<.025)continue;
    let lo=y/M,hi=Math.min(1,(y+1.14)/M),c=.83+.16*((x*19+y*31+108)%13)/12;
    quad('roof',P(a,lo,.024),P(b,lo,.024),P(b,hi,.009),P(a,hi,.009),out,shade('roof',c));
    quad('roof',P(a,lo,.003),P(b,lo,.003),P(b,lo,.024),P(a,lo,.024),normalSide,shade('roof',c*.72));stats.actualGalleryAndDormerRoofTiles++;
  }
 }
 for(const [edge,sg]of[[L-.08,-1],[R+.08,1]]){
  const f=(u,t,h=0)=>[edge+(mid-edge)*t,eave+(peak-eave)*t+h,back-.025+(front+.11-back+.025)*u];
  tiled(f,[sg,1,0],[sg,0,0],6,8);
 }
 box('lead',mid-.04,mid+.04,peak,peak+.045,back-.015,front+.11);
 stats.actualHallGallery++;
 // Two western dormers lie inside actual original sloping roof bounds.
 // Their gable peaks stop below the existing 4.47m ridge, and their
 // inner ends join the original slate slope (not floating components).
 for(const cz of[-2.34,.49]){
  const x=-2.46,X=-1.72,lo=cz-.32,hi=cz+.32,bottom=3.14,sill=3.42,head=3.84,top=3.99,ridge=4.39;
  const W=(u,y,d=0)=>[x+d,y,cz+u],out=[-1,0,0];
  const a=-.18,b=.18;
  quad('daub',W(-.32,bottom),W(.32,bottom),W(.32,sill),W(-.32,sill),out);
  for(const [u,U] of[[-.32,a],[b,.32]])quad('daub',W(u,sill),W(U,sill),W(U,top),W(u,top),out);
  quad('daub',W(a,head),W(b,head),W(b,top),W(a,top),out);
  tri('daub',W(-.32,top),W(.32,top),W(0,ridge),out);
  quad('recess',W(a,sill,.155),W(b,sill,.155),W(b,head,.155),W(a,head,.155),out);
  for(const u of[a,b])quad('timber',W(u,sill),W(u,sill,.155),W(u,head,.155),W(u,head),[0,0,u===a?1:-1]);
  box('dressed',x-.048,x+.145,sill-.044,sill,cz-.225,cz+.225);
  for(const u of[a,b])beam('timber',W(u,sill,-.011),W(u,head,-.011),.072,.065);
  for(const y of[sill,head,(sill+head)/2])beam('timber',W(a,y,-.012),W(b,y,-.012),.052,.055);
  beam('timber',W(0,sill,-.012),W(0,head,-.012),.052,.055);
  for(const [v,sg] of[[lo,-1],[hi,1]]){
   // Side cheek extends down to underlying actual main roof.
   quad('daub',[x,bottom,v],[X,3.87,v],[X,top,v],[x,top,v],[0,0,sg],shade('daub',.88));
   beam('timber',[x,top,v],[X,top,v],.072,.070);
   beam('timber',[x,top,v],[x,ridge,cz],.083,.068);
   const f=(u,t,h=0)=>[x-.045+(X-x+.075)*u,top+(ridge-top)*t+h,(v+sg*.045)+(cz-(v+sg*.045))*t];
   tiled(f,[0,1,sg],[0,0,sg],4,5);
  }
  box('lead',x-.047,X+.03,ridge,ridge+.045,cz-.031,cz+.031);
  stats.actualDeepGabledDormers++;stats.actualDormerRecessedLights++;
 }
 const added=[...rows.values()].reduce((n,r)=>n+r.position.length/9,0);
 ck(added<2600&&stats.actualHallGallery===1&&stats.actualDeepGabledDormers===2&&stats.actualGalleryOpenFrontBays===3,'bounded attached hall works');
 return {rows,added,stats};
}
export function createR39HallGallery(){
 let cache=null;
 return {augment(root,e){
  ck(e?.actualR34QualifiedTotalTriangles===36413&&e?.actualR36CraftedMasonry?.actualRoofBatches===4,'exact existing crafted keep');
  if(!cache){const b=buildHallGalleryR39(),entries=new Map();
   try{for(const [k,r] of b.rows){const name='actual-original-warden-'+k,m=root.getObjectByName(name);
    ck(m?.isMesh&&m.material?.isMeshStandardMaterial&&m.material.vertexColors&&!m.material.transparent,'exact licensed/current PBR donor '+name);
    entries.set(name,{old:m.geometry,material:m.material,next:appendRoofBucket(m.geometry,r)});
   }}catch(err){for(const p of entries.values())p.next.dispose();throw err;}
   cache={entries,report:{...b.stats,actualAddedTriangles:b.added,actualExistingMaterialTextureObjectsUnchanged:true,actualSourcePositionsNormalsUVsRetained:true,actualNoAdditionalDraws:true,actualNoNewTextureFetches:true,actualNativeModelMutation:false}};
  }
  for(const [name,p] of cache.entries){const m=root.getObjectByName(name);ck(m?.geometry===p.old&&m.material===p.material,'exact immutable donor '+name);m.geometry=p.next;}
  return cache.report;
 },dispose(){for(const p of cache?.entries.values()??[])p.next.dispose();cache=null;}};
}
