import * as T from 'three/webgpu';
/** Mixed radial grass and groundcover, 63 triangles per existing instance.
 * Original folded foliage: 7 broad basal rosettes at 6 triangles each,
 * 7 gently arching blades at 3 triangles each. Width and light-valued
 * leaves yield an interconnected sward at standard RTS camera, not
 * tiny upright dark specks. No added mesh/material/texture or game entity.
 */
export function buildR39MeadowTurf(){
 const p=[],c=[],ix=[],pal=[0x3e512d,0x5e7438,0x7f924e,0x9ca961,0xb6bb83,0xb7a76b].map(x=>new T.Color(x));
 const v=(x,y,z,k)=>{const i=p.length/3;p.push(x,y,z);c.push(pal[k].r,pal[k].g,pal[k].b);return i;};
 for(let j=0;j<7;j++){
  const yaw=j*2.399963+.37,cs=Math.cos(yaw),sn=Math.sin(yaw),r=.021+.010*(j%3),x=cs*r,z=sn*r,len=.175+.017*(j%3),h=.057+.018*(j%4),w=.034+.008*(j%3);
  const point=(d,y,s,k)=>v(x+cs*d-sn*s,y,z+sn*d+cs*s,k);
  const b=point(0,.007,0,0);point(len*.29,h*.41,-w*.65,1);point(len*.67,h*.82,-w,2);point(len,.024,0,j%2?4:3);point(len*.67,h*.78,w,2);point(len*.29,h*.41,w*.65,1);point(len*.48,h,0,j%3?3:4);
  for(let k=0;k<6;k++)ix.push(b+6,b+k,b+(k+1)%6);
 }
 for(let j=0;j<7;j++){
  const yaw=j*2.399963+.61,cs=Math.cos(yaw),sn=Math.sin(yaw),x=cs*.052,z=sn*.052,h=.185+.032*(j%5),w=.021+.003*(j%3),bend=.12+.018*(j%3);
  const point=(d,y,s,k)=>v(x+cs*d-sn*s,y,z+sn*d+cs*s,k);
  const b=point(0,.006,-w,0);point(0,.006,w,1);point(bend*.34,h*.63,-w*.63,2);point(bend*.34,h*.63,w*.63,3);point(bend,h,0,j%4===0?5:4);
  ix.push(b,b+1,b+2,b+1,b+3,b+2,b+2,b+3,b+4);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setIndex(ix);g.computeVertexNormals();g.computeBoundingBox();return g;
}
