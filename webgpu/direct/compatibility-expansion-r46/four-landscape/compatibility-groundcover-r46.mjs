import * as T from 'three/webgpu';
import {MEADOW_RGB,MEADOW_SHA} from './compatibility-groundcover-palette-r46.mjs';
/** Existing CC0 photo median RGB graded into living leaves.  Three separate
 * connected rosettes, 9 cupped broad leaves and 6/9 narrow grass blades.
 * Same native ordinary-current grass cell and instance material/batch.
 * Software template trades 9 blades for 6 wider silhouettes; hardware
 * keeps 9. No alpha cutout, texture fetch, extra draw, gameplay entity or
 * new cell. Ground cover bases shade through vertex color, not a fake sun. */
export function buildR46Groundcover(software=false){
 if(typeof software!=='boolean')throw Error('explicit software graphics profile');
 const p=[],c=[],ix=[],grade=[[.54,.80,.54],[.58,.87,.56],[.64,.96,.61],[.73,1.06,.65],[.82,1.11,.70],[.92,1.10,.75]];
 const pal=MEADOW_RGB.map((rgb,i)=>new T.Color().setRGB(...rgb.map((n,k)=>Math.min(1,n*grade[i][k]/255)),T.SRGBColorSpace));
 const v=(x,y,z,k)=>{const i=p.length/3;p.push(x,y,z);c.push(pal[k].r,pal[k].g,pal[k].b);return i;};
 const tri=(a,b,c)=>ix.push(a,b,c);
 // Three overlapping basal leaf fans create broad turf mats with irregular
 // crowns, rather than all blades emerging from one small centre.
 for(let cluster=0;cluster<3;cluster++){
  const a=cluster*2.094395+.23,cr=[.078,.093,.067][cluster],cx=Math.cos(a)*cr,cz=Math.sin(a)*cr;
  for(let j=0;j<3;j++){
   const yaw=a+j*2.094395+.39+Math.sin(cluster*3+j*1.9)*.19,ca=Math.cos(yaw),sa=Math.sin(yaw);
   const len=[.195,.177,.213][(cluster+j)%3],w=[.051,.057,.046][(cluster*2+j)%3],h=[.047,.068,.059][(cluster+j*2)%3];
   const point=(d,y,u,k)=>v(cx+ca*d-sa*u,y,cz+sa*d+ca*u,k);
   // Cupped midrib and 4 triangles; long, slightly bent leaf profile.
   const b=point(0,.006,0,0);
   point(len*.39,h*.43,-w,2);
   point(len,.021,0,4);
   point(len*.51,h*.52,w*.84,3);
   point(len*.45,h,.005,cluster===1?3:4);
   tri(b+4,b,b+1);tri(b+4,b+1,b+2);tri(b+4,b+2,b+3);tri(b+4,b+3,b);
  }
 }
 // Slender grass fringe across all fans, not a uniform radial fountain.
 const upright=software?6:9;
 for(let j=0;j<upright;j++){
  const k=j%3,a=k*2.094395+.23,ca=Math.cos(a),sa=Math.sin(a),offset=.035+.024*(j%2);
  const cx=ca*offset+Math.sin(a)*.017*(j%3-1),cz=sa*offset+Math.cos(a)*.017*(j%3-1);
  const yaw=j*2.399963+.81,cs=Math.cos(yaw),sn=Math.sin(yaw),h=.145+.037*(j%4),bend=.104+.022*(j%3),w=(software?.026:.020)+.004*(j%3);
  const point=(d,y,u,col)=>v(cx+cs*d-sn*u,y,cz+sn*d+cs*u,col);
  const b=point(0,.006,-w,0);point(0,.006,w,1);point(bend*.40,h*.56,-w*.60,2);point(bend*.40,h*.56,w*.60,3);point(bend,h,0,j%4===0?5:4);
  tri(b,b+1,b+2);tri(b+1,b+3,b+2);tri(b+2,b+3,b+4);
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setIndex(ix);g.computeVertexNormals();g.computeBoundingBox();
 g.userData.actualR46GroundcoverSource={sourceSha:MEADOW_SHA,sourcePalette:'integer-luminance-six-bin-photo-derived-median',software,rosettes:3,broadLeaves:9,uprightBlades:upright,triangles:g.index.count/3,wideConnectedLeafFans:true};
 return g;
}
