import * as T from 'three/webgpu';
/** Three interlocking blades fans across the native grass cell, rather than
 * separate upright glitter dots. Every blade has a two-piece curved spine;
 * shadowed base and moss green tips, no seed/crop or alpha object. */
export function buildR34Sward(){
 const p=[],c=[],ix=[],pal=[0x293d27,0x3f562c,0x56733a,0x6b8945,0x81994f].map(x=>new T.Color(x));
 const v=(x,y,z,k)=>{const i=p.length/3;p.push(x,y,z);c.push(pal[k].r,pal[k].g,pal[k].b);return i};
 for(let l=0;l<3;l++){
  const a=l*2.399963+.3,rad=l===0?.08:.13,ax=Math.cos(a)*rad,az=Math.sin(a)*rad;
  for(let j=0;j<7;j++){
   const yaw=j*2.399963+l*1.13,cs=Math.cos(yaw),sn=Math.sin(yaw),r=.020+.014*(j%3),x=ax+cs*r,z=az+sn*r;
   const h=.092+.024*(j%4)+.024*(l===0),w=.026+.004*(j%3),bend=.066+.014*(j%3);
   const point=(d,y,s,k)=>v(x+cs*d-sn*s,y,z+sn*d+cs*s,k);
   const b=point(0,.004,-w,0);point(0,.004,w,1);
   point(bend*.34,h*.49,-w*.64,1);point(bend*.34,h*.49,w*.64,2);
   point(bend,h,0,j%5===0?4:3);ix.push(b,b+1,b+2,b+1,b+3,b+2,b+2,b+3,b+4);
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setIndex(ix);g.computeVertexNormals();g.computeBoundingBox();return g;
}
// Broad low meadow swath; native wet/fallow remains authority for dry family.
// Sharper density falloff between swathes reduces isolated noisy speckles.
export function r34SwardChance(patch,wet,fallow){
 if(![patch,wet,fallow].every(x=>Number.isFinite(x)&&x>=0&&x<=1))throw Error('native current sward inputs');
 const band=Math.max(0,Math.min(1,(patch-.43)/.42));
 const chance=.012+.028*wet+.96*band*band*(3-2*band);
 const family=fallow*.79+(1-wet)*.21+(.5-patch)*.10>.79?'dry-seedhead':'living-green';
 return {chance:Math.min(.98,chance),family};
}
