// Native current road-neighbor only. Same 72-triangle instance budget,
// real silhouettes of low weathered shale/gravel rather than upright cones.
import * as T from 'three/webgpu';
export function buildVergeBank(){
 const positions=[],colors=[],indices=[];
 const palette=[0x293b26,0x435c37,0x748b4e,0x9dac68,0x928754,0x4d4839,0x6f6957,0x8b816a,0xa0957d].map(n=>new T.Color(n));
 const vertex=(x,y,z,c)=>{const j=positions.length/3;positions.push(x,y,z);colors.push(...palette[c].toArray());return j};
 const tri=(a,b,c)=>indices.push(a,b,c);
 const leaf=(x,z,a,len,w,h)=>{const C=Math.cos(a),S=Math.sin(a),at=(u,v,y,c)=>vertex(x+C*u-S*v,y,z+S*u+C*v,c);
 const p=at(0,-w*.14,.006,0),q=at(len*.44,-w,h*.63,1),r=at(len*.57,0,h,2),s=at(len*.48,w,h*.68,2),t=at(len,0,h*.28,3);
 tri(p,q,r);tri(p,r,s);tri(q,t,r);tri(r,t,s);};
 // Each stone has five irregular base and five upper-ring vertices; the
 // upper surface is deliberately broad and asymmetric rather than pointed.
 // Low silhouettes are non-interactive, no resource-like piles or walls.
 const shale=(x,z,a,r,w,h,i)=>{const b=positions.length/3,C=Math.cos(a),S=Math.sin(a);
  const point=(u,v,y,k)=>vertex(x+C*u-S*v,y,z+S*u+C*v,k);
  const rr=[.82,1.00,.78,.94,.79];
  for(let j=0;j<5;j++){const t=j*2*Math.PI/5+.13;point(Math.cos(t)*r*rr[(i+j)%5],Math.sin(t)*w*rr[(i+2*j)%5],.004,5+(j%2));}
  for(let j=0;j<5;j++){const t=j*2*Math.PI/5+.22;point(Math.cos(t)*r*.66*rr[(i+j)%5]+r*.09,Math.sin(t)*w*.68*rr[(i+2*j)%5],h*(.76+.16*Math.sin(j*1.61+i)),7+(j%2));}
  for(let j=0;j<5;j++){const k=(j+1)%5;tri(b+j,b+j+5,b+k);tri(b+k,b+j+5,b+k+5);}
  tri(b+5,b+9,b+8);tri(b+5,b+8,b+7);tri(b+5,b+7,b+6);
 };
 shale(-.19,.032,.66,.106,.064,.055,0);
 shale(-.075,-.015,-.9,.072,.045,.036,1);
 shale(.105,.05,1.12,.086,.054,.044,2);
 shale(.224,-.023,.25,.061,.041,.028,3);
 for(let i=0;i<5;i++){const a=i*2.399963+.5;leaf(-.064+Math.cos(a)*.07,.022+Math.sin(a)*.052,a,.105+.016*(i%3),.030+.005*(i%2),.099+.018*(i%3));}
 // 4 low stones x 13 + 5 leaves x 4 = 72; current-cell fit unchanged.
 const g=new T.BufferGeometry();
 g.setAttribute('position',new T.Float32BufferAttribute(positions,3));g.setAttribute('color',new T.Float32BufferAttribute(colors,3));g.setIndex(indices);g.computeVertexNormals();g.computeBoundingBox();
 if(g.index.count/3!==72)throw Error('R35 weathered verge exact triangle count');
 return g;
}
