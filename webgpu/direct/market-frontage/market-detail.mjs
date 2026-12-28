// Original market architecture refinement; modifies visual rows only.
// All new geometry lives inside the existing conservative 21-cell envelope.
export function refineMarketFrontage(base){
 const rows=structuredClone(base.rows),before=base.triangles,details={stoneSteps:0,crates:0,signs:0,braces:0};
 const dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0), sub=(a,b)=>a.map((v,i)=>v-b[i]), cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]];
 function face(k,verts,out){const r=rows[k];for(let i=1;i<verts.length-1;i++){
  let p=[verts[0],verts[i],verts[i+1]],n=cross(sub(p[1],p[0]),sub(p[2],p[0]));if(dot(n,out)<0){p=[p[0],p[2],p[1]];n=cross(sub(p[1],p[0]),sub(p[2],p[0]));}const len=Math.hypot(...n);if(len<1e-8)throw Error('degenerate detail');n=n.map(x=>x/len);const major=n.map(Math.abs).indexOf(Math.max(...n.map(Math.abs))),rep=k==='stone'?.76:1.06;
  for(const v of p){r.indices.push(r.positions.length/3);r.positions.push(...v);r.normals.push(...n);r.uv.push(...(major===1?[v[0]*rep,v[2]*rep]:major===0?[v[2]*rep,v[1]*rep]:[v[0]*rep,v[1]*rep]));}
 }}
 // 8-corner bevelled cross-section: no razor-sharp block highlights.
 function beam(k,p,q,w,h=w){const d=sub(q,p),len=Math.hypot(...d),v=d.map(x=>x/len),a=Math.abs(v[1])>.85?[1,0,0]:[0,1,0],u0=cross(v,a),ul=Math.hypot(...u0),u=u0.map(x=>x/ul),n=cross(v,u),s=[[-1,-.68],[-.68,-1],[.68,-1],[1,-.68],[1,.68],[.68,1],[-.68,1],[-1,.68]],ring=c=>s.map(([x,y])=>c.map((v,i)=>v+x*w*u[i]+y*h*n[i])),A=ring(p),B=ring(q);for(let i=0;i<8;i++){const j=(i+1)%8;face(k,[A[i],A[j],B[j],B[i]],A[i].map((x,k)=>x-p[k]+A[j][k]-p[k]));}face(k,A,v.map(x=>-x));face(k,B,v);}
 function box(k,x0,x1,y0,y1,z0,z1){let p=[[x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[x0,y1,z0],[x1,y1,z0],[x1,y1,z1],[x0,y1,z1]];for(const [ids,n]of [[[0,1,2,3],[0,-1,0]],[[4,7,6,5],[0,1,0]],[[0,3,7,4],[-1,0,0]],[[1,2,6,5],[1,0,0]],[[0,4,5,1],[0,0,-1]],[[3,2,6,7],[0,0,1]]])face(k,ids.map(i=>p[i]),n);}
 // Distinct physical dressed stones along facade edge, and wide masonry stairs.
 // Stay inside existing platform; just visually split the crest/edge, not collision.
 for(let i=0;i<9;i++){const x=-1.17+i*.26;box('stone',x,x+.245,.145,.205,1.825,1.895);details.stoneSteps++}
 for(let i=0;i<5;i++){const x=-.665+i*.266;box('stone',x,x+.254,.065,.111,1.91,2.055);details.stoneSteps++}
 // Wares under the front counter: slatted wooden packing crates with raised
 // corner battens and cross braces. No new gameplay inventory.
 for(const [x,z,h] of [[-.71,1.28,.48],[.66,1.26,.42]]){
  const a=x-.22,b=x+.22,c=z-.17,d=z+.17,y=.205;
  box('dark',a+.02,b-.02,y+.015,y+h-.022,c+.015,d-.015);
  for(let i=0;i<4;i++){const u=y+i*h/4;box('wood',a,b,u,u+h/4-.008,d-.02,d);box('wood',a,b,u,u+h/4-.008,c,c+.02);box('wood',a,a+.02,u,u+h/4-.008,c,d);box('wood',b-.02,b,u,u+h/4-.008,c,d);}
  for(const xx of[a+.018,b-.018])for(const zz of[c+.018,d-.018])box('oak',xx-.025,xx+.025,y,y+h,zz-.025,zz+.025);
  box('oak',a-.008,b+.008,y+h-.04,y+h,d-.032,d+.012);
  beam('oak',[a+.045,y+.045,d+.006],[b-.045,y+h-.05,d+.006],.018,.012);details.crates++;
 }
 // Architectural merchant badge: deep hand-hewn frame, inset carved trade
 // motif (scale silhouette) on front gable, recognisable at tactical zoom.
 const z=.071;
 box('dark',-.315,.315,2.615,2.895,z-.026,z+.016);
 for(const x of[-.332,.298])box('oak',x,x+.034,2.598,2.912,z-.014,z+.036);
 for(const y of[2.598,2.878])box('oak',-.332,.332,y,y+.034,z-.014,z+.036);
 beam('wood',[0,2.651,z+.04],[0,2.845,z+.04],.023,.019);
 beam('wood',[-.19,2.795,z+.041],[.19,2.795,z+.041],.017,.013);
 for(const s of[-1,1]){beam('wood',[s*.19,2.79,z+.041],[s*.125,2.714,z+.041],.009,.009);beam('wood',[s*.19,2.79,z+.041],[s*.25,2.714,z+.041],.009,.009);box('wood',s*.19-.065,s*.19+.065,2.703,2.723,z+.026,z+.066);}
 details.signs++;
 // Exposed awning knee braces, paired timber carpentry with beveled section.
 for(const s of[-1,1]){const x=s*1.035;beam('oak',[x,1.42,.75],[x,1.74,.37],.031,.025);beam('oak',[x,1.59,.14],[x,1.91,.42],.026,.022);details.braces+=2}
 let triangles=0;for(const [kind,r] of Object.entries(rows)){r.triangles=r.indices.length/3;triangles+=r.triangles;
  // Donor GLTF materials use vertexColors=true. Authored rows have no source
  // vertex color, so explicitly use neutral white, not an implicit GPU default.
  // Never overwrite authored or retained CC0 source colors.
  if(kind!=='stone'&&!r.colors)r.colors=new Array(r.positions.length).fill(1);
 }
 return {...base,rows,triangles,frontageDetails:details,detailTriangles:triangles-before};
}
