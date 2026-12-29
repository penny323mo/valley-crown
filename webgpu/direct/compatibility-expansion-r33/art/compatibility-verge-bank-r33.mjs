// Actual native-road-adjacent decorative low grass bank (not a resource,
// impassable hedge, new path or stock). Long direction local X; native
// caller rotates it along verified native road edge. 72 vs prior 74 triangles,
// five original instance/material batches, no added alpha textures.
import * as T from 'three/webgpu';
export function buildVergeBank(){
 const positions=[],colors=[],indices=[];
 const palette=[0x253d24,0x385835,0x67814a,0x95a36a,0x9b8b50,0xcbaf65,0x655d4b,0x938b70].map(x=>new T.Color(x));
 const vertex=(x,y,z,c)=>{const j=positions.length/3;positions.push(x,y,z);colors.push(...palette[c].toArray());return j};
 const tri=(a,b,c)=>indices.push(a,b,c);
 // Six low, broad leaves with central vein/ridge. Broad 3D ground cover
 // rather than isolated thin vertical blade tips. Four triangles each.
 const leaf=(x,z,ang,len,w,h,t)=>{const C=Math.cos(ang),S=Math.sin(ang),at=(u,v,y,c)=>vertex(x+C*u-S*v,y,z+S*u+C*v,c);
 const a=at(0,-w*.23,.012,0),b=at(len*.48,-w,h*.78,1),c=at(len*.62,0,h,2),d=at(len*.48,w,h*.65,t),e=at(len,0,h*.43,3);
 tri(a,b,c);tri(a,c,d);tri(b,e,c);tri(c,e,d);};
 // 11 broad leaves in two staggered clusters along the edge; vegetation
 // stays low so there is no new selectable-looking obstacle.
 for(let i=0;i<12;i++){
  if(i===5)continue;
  const side=i<6?-1:1,j=i%6,x=side*(.099+.009*(j%3)),z=(j%2?.047:-.018),a=j*2.399963+side*.4;
  leaf(x,z,a,.089+.018*(j%3),.028+.005*(j%2),.115+.021*(j%4),j%3?2:4);
 }
 // Four forked stems at different angles, only 2 triangles each.
 for(let i=0;i<4;i++){
  const x=[-.15,-.07,.08,.155][i],z=[.024,-.032,.036,-.04][i],h=.22+.029*(i%3),b=.018*(i%2?1:-1);
  const a=vertex(x-.008,.010,z,0),c=vertex(x+.008,.010,z,0),d=vertex(x+b+.003,h,z+.025,2),e=vertex(x+b-.003,h,z+.025,1);tri(a,c,d);tri(a,d,e);
 }
 // Three seed fans catch light at close view without looking like tall
 // crops. Total 12 triangles; preserve old budget.
 for(let i=0;i<3;i++){
  const x=[-.15,-.07,.08][i]+.018*(i%2?1:-1),z=[.024,-.032,.036][i]+.025,h=.22+.029*(i%3);
  for(let j=0;j<4;j++){
   const ang=j*Math.PI/2+i*.8,C=Math.cos(ang),S=Math.sin(ang);
   const a=vertex(x,h-.015,z,4),b=vertex(x+C*.027-S*.008,h+.027,z+S*.027+C*.008,5),c=vertex(x+C*.024+S*.008,h+.035,z+S*.024-C*.008,5);tri(a,b,c);
  }
 }
 // Two small shale shards show real stone at roots, not an icon/deposit.
 for(const [x,z,r,H] of [[-.23,.01,.045,.032],[.21,-.055,.055,.028]]){
  const a=vertex(x-r,.008,z-r*.25,6),b=vertex(x+r*.46,.008,z-r*.65,7),c=vertex(x+r,.008,z+r*.27,6),d=vertex(x-r*.28,.008,z+r*.75,6),e=vertex(x+.008,H,z-.007,7);
  tri(a,b,e);tri(b,c,e);tri(c,d,e);tri(d,a,e);
 }
 // 44 + 8 + 12 + 8 = 72 triangles (prior verge had 74).
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(positions,3));
 g.setAttribute('color',new T.Float32BufferAttribute(colors,3));

 g.setIndex(indices);g.computeVertexNormals();g.computeBoundingBox();
 if(g.index.count/3!==72)throw Error('bounded R33 verge geometry budget');
 return g;
}
