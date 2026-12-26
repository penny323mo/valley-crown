/** Original authored coherent low masonry perimeter inside the native 81-cell
 * keep only. Profiled wall course, buttress/pillar and physically open gate;
 * no new building, collision, gameplay, or free standing fake arch. */
export const COURT_MASONRY=Object.freeze({outerAxis:3.49,outerHalfMax:.23,gatePillarX:1.22,gateClear:1.98,wallHeight:1.06,pillarHeight:1.25,capUVPerMetre:.62});
const bounds=(p)=>[Math.min(...p.map(q=>q[0])),Math.min(...p.map(q=>q[1])),Math.min(...p.map(q=>q[2])),Math.max(...p.map(q=>q[0])),Math.max(...p.map(q=>q[1])),Math.max(...p.map(q=>q[2]))];
const vsub=(a,b)=>a.map((x,i)=>x-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
export function courtMasonryGeometry(){
 const p=[],n=[],uv=[],ids=[],partRows=[];
 function tri(a,b,c,out){let v=cross(vsub(b,a),vsub(c,a));if(v.reduce((s,x,i)=>s+x*out[i],0)<0){[b,c]=[c,b];v=cross(vsub(b,a),vsub(c,a));}const L=Math.hypot(...v);if(!(L>1e-9))throw Error('degenerate authored stone triangle');const normal=v.map(x=>x/L),axis=normal.map(Math.abs),m=axis.indexOf(Math.max(...axis)),o=p.length/3;for(const q of[a,b,c]){p.push(...q);n.push(...normal);const F=COURT_MASONRY.capUVPerMetre;uv.push(...(m===1?[q[0]*F,q[2]*F]:m===0?[q[2]*F,q[1]*F]:[q[0]*F,q[1]*F]));}ids.push(o,o+1,o+2);}
 function quad(a,b,c,d,out){tri(a,b,c,out);tri(a,c,d,out);}
 function part(name,rings,skipEdges=[]){
  const first=p.length/3,base=rings[0],count=base.length,pts=rings.flat(),cx=pts.reduce((a,q)=>a+q[0],0)/pts.length,cz=pts.reduce((a,q)=>a+q[2],0)/pts.length;
  for(let i=0;i<rings.length-1;i++)for(let j=0;j<count;j++){if(skipEdges.includes(j))continue;const k=(j+1)%count,a=rings[i][j],b=rings[i][k],c=rings[i+1][k],d=rings[i+1][j],out=[(a[0]+b[0]+c[0]+d[0])/4-cx,0,(a[2]+b[2]+c[2]+d[2])/4-cz];quad(a,b,c,d,out);}
  const top=rings.at(-1),bottom=rings[0];
  for(let j=1;j<count-1;j++){tri(top[0],top[j],top[j+1],[0,1,0]);tri(bottom[0],bottom[j],bottom[j+1],[0,-1,0]);}
  partRows.push({name,triangles:(p.length/3-first)/3,bounds:bounds(pts)});
 }
 const a=COURT_MASONRY.outerAxis,b=.21,inner=a-b;
 // Long wall profiles include battered footing, stacked masonry course
 // shoulders and a sloped coping. Straight runs terminate against connected
 // corner/gate piers (no overlapping duplicate end faces).
 const W=[[0,.18],[.15,.18],[.22,.145],[.84,.145],[.90,.18],[1.00,.18],[1.06,.13]];
 function wall(name,long,center,l,h){
  const ring=(y,w)=>long==='x'?[[l,y,center-w],[h,y,center-w],[h,y,center+w],[l,y,center+w]]:[[center-w,y,l],[center+w,y,l],[center+w,y,h],[center-w,y,h]];
  part(name,W.map(([y,w])=>ring(y,w)),long==='x'?[1,3]:[0,2]);
 }
 wall('rear-curtain','x',-a,-inner,inner);wall('left-curtain','z',-a,-inner,inner);wall('right-curtain','z',a,-inner,inner);
 wall('front-left-curtain','x',a,-inner,-COURT_MASONRY.gatePillarX-b);wall('front-right-curtain','x',a,COURT_MASONRY.gatePillarX+b,inner);
 const P=[[0,.22,.035],[.17,.22,.035],[.23,.21,.032],[.99,.21,.032],[1.06,.23,.032],[1.18,.23,.032],[1.25,.175,.035]];
 function pillar(name,x,z){const ring=(y,w,c)=>[[-w+c,-w],[w-c,-w],[w,-w+c],[w,w-c],[w-c,w],[-w+c,w],[-w,w-c],[-w,-w+c]].map(([u,v])=>[x+u,y,z+v]);part(name,P.map(([y,w,c])=>ring(y,w,c)));}
 for(const x of[-a,a])for(const z of[-a,a])pillar('corner-'+x+':'+z,x,z);
 for(const x of[-COURT_MASONRY.gatePillarX,COURT_MASONRY.gatePillarX])pillar('gate-pier-'+x,x,a);
 const result={positions:p,normals:n,uv,indices:ids,parts:partRows,triangles:ids.length/3};
 if(result.triangles!==788)throw Error('exact authored architecture mesh budget '+result.triangles);
 return result;
}
