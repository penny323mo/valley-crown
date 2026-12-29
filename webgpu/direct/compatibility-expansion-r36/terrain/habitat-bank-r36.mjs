/** Low-detail, bounded actual current foliage. Same instanced batches,
 * no new game entities. Existing native cell eligibility chooses a site. */
import * as T from 'three/webgpu';
function writer(palette){
 const rgb=palette.map(v=>new T.Color(v)),pos=[],col=[],idx=[];
 function v(x,y,z,k){const i=pos.length/3;pos.push(x,y,z);const c=rgb[k];col.push(c.r,c.g,c.b);return i;}
 const tri=(a,b,c)=>idx.push(a,b,c);
 const finish=()=>{const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(pos,3));g.setAttribute('color',new T.Float32BufferAttribute(col,3));g.setIndex(idx);g.computeVertexNormals();g.computeBoundingBox();return g;};
 return {v,tri,finish};
}
export function buildR36Understory(){
 const {v,tri,finish}=writer([0x263623,0x486136,0x728c46,0xa0ad6c,0xb29d58,0x75603d,0x4e422e]);
 // Five different arching fronds, broad midrib, paired tapered folded
 // leaflets. Two fronds dip toward soil, three arch above them.
 // Low broad root-level foliage, genuine varied radial silhouette.
 for(let j=0;j<5;j++){
  const a=j*2.399963+.36,cs=Math.cos(a),sn=Math.sin(a),r=.225+.019*(j%3),h=[.20,.34,.27,.35,.22][j],root=.028+.006*(j%2),dry=j===4;
  const point=(d,y,w,k)=>v(cs*d-sn*w,y,sn*d+cs*w,k),d=t=>root+r*t,y=t=>.008+h*Math.sin(t*2.45);
  for(let k=0;k<2;k++){
   const t0=k*.5,t1=(k+1)*.5,w0=.007*(1-.7*t0),w1=.007*(1-.7*t1);
   const i=point(d(t0),y(t0),-w0,0),b=point(d(t0),y(t0),w0,1),c=point(d(t1),y(t1),-w1,dry?5:1),e=point(d(t1),y(t1),w1,dry?4:2);
   tri(i,b,c);tri(b,e,c);
  }
  for(let k=0;k<3;k++){
   const t=.25+.24*k,w=.114*Math.sin(Math.PI*t)*(1-.16*t),len=.054*(1-.45*t);
   for(const sign of [-1,1]){
    const i=point(d(t)-len*.4,y(t),0,0),b=point(d(t)+len*.2,y(t)+.023,sign*w*.45,dry?5:1),c=point(d(t)+len,y(t)-.022,sign*w,dry?4:3),e=point(d(t)+len*.62,y(t)+.025,0,dry?4:2);
    tri(i,b,e);tri(b,c,e);
   }
  }
 }
 // Three near-horizontal folded woodland leaf blades over the actual
 // forest-ground material. No tree/crop/resource representation.
 for(let j=0;j<3;j++){
  const a=j*2.094+.81,cs=Math.cos(a),sn=Math.sin(a),point=(d,y,w,k)=>v(cs*d-sn*w,y,sn*d+cs*w,k);
  const i=point(.035,.012,0,0),a0=point(.098,.045,-.059,1),m=point(.126,.061,0,2),b=point(.098,.044,.057,1),e=point(.192,.018,0,j===1?4:3);
  tri(i,a0,m);tri(i,m,b);tri(a0,e,m);tri(m,e,b);
 }
 // Four brown low fallen-leaf faces at the base, never floating.
 for(let j=0;j<4;j++){
  const a=j*1.91+.4,cs=Math.cos(a),sn=Math.sin(a),p=(d,w,y,k)=>v(cs*d-sn*w,y,sn*d+cs*w,k);
  const i=p(.043,0,.003,6),b=p(.092,-.024,.012,5),c=p(.095,.026,.010,4),e=p(.146,.009,.017,5);
  tri(i,b,c);tri(b,e,c);
 }
 return finish(); // 100 triangles vs R35 132
}
export function buildR36Shore(){
 const {v,tri,finish}=writer([0x374830,0x607744,0x92a05d,0xc4ba71,0x644637,0x9c794b,0x70695d,0x9f9985]);
 // Strong spreading fan of native wet-edge sedges: curved blades, dark
 // bases and warm dry ends. Wider profile from fewer long thin triangles.
 for(let j=0;j<11;j++){
  const a=j*2.399963+.23,cs=Math.cos(a),sn=Math.sin(a),r=.028+.014*(j%3),x=cs*r,z=sn*r,h=.23+.047*(j%5),bend=.105+.011*(j%4),w=.021+.005*(j%3);
  const p=(y,d,u,c)=>v(x+cs*d-sn*u,y,z+sn*d+cs*u,c);
  const i=p(.005,0,-w,0),b=p(.005,0,w,0),c=p(h*.56,bend*.38,-w*.56,1),d=p(h*.56,bend*.38,w*.56,2),e=p(h,bend,0,j%3===0?3:2);
  tri(i,b,c);tri(b,d,c);tri(c,d,e);
 }
 // Two rust-coloured cattail seed heads, subtle faceted silhouettes with
 // actual round-volume four-sided base, ruddy tips; no spawn/resource.
 for(let j=0;j<2;j++){
  const a=j*2.37+.68,cs=Math.cos(a),sn=Math.sin(a),x=cs*.065,z=sn*.065,h=.43+.07*j;
  for(let k=0;k<2;k++){
   const u=k*Math.PI*.5+a,c=Math.cos(u),s=Math.sin(u),i=v(x-c*.010,.004,z-s*.010,0),b=v(x+c*.010,.004,z+s*.010,0),
     d=v(x+cs*.045+c*.005,h,z+sn*.045+s*.005,2),e=v(x+cs*.045-c*.005,h,z+sn*.045-s*.005,1);
   tri(i,b,d);tri(i,d,e);
  }
  const X=x+cs*.045,Z=z+sn*.045,rings=[[-.026,.010],[.002,.019],[.068,.010]],rows=[];
  for(let i=0;i<3;i++){rows.push(Array.from({length:4},(_,k)=>{const q=k*Math.PI*.5+a;return v(X+Math.cos(q)*rings[i][1],h+rings[i][0],Z+Math.sin(q)*rings[i][1],i===2?5:4);}));}
  for(let i=0;i<2;i++)for(let k=0;k<4;k++){const n=(k+1)%4;tri(rows[i][k],rows[i][n],rows[i+1][k]);tri(rows[i][n],rows[i+1][n],rows[i+1][k]);}
  const t=v(X,h+.084,Z,5);for(let k=0;k<4;k++)tri(rows[2][k],rows[2][(k+1)%4],t);
 }
 // Low mineral shoreline shale, three little convex pebbles. Their
 // bounds remain inside the existing measured grass-cell shore guard.
 for(let j=0;j<3;j++){
  const a=j*2.11+.4,x=Math.cos(a)*.13,z=Math.sin(a)*.13,k=.03+.004*j;
  const i=v(x-k,.003,z,6),b=v(x,.003,z-k,6),c=v(x+k,.003,z,7),d=v(x,.003,z+k,6),e=v(x+.003,.025,z+.002,7);
  tri(i,b,e);tri(b,c,e);tri(c,d,e);tri(d,i,e);
 }
 return finish(); // 93 triangles vs R35 129
}
