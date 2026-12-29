import * as T from 'three/webgpu';
/**
 * Layered upland rye/grass drifts. Original geometry, no asset or collision
 * object. Three interleaved fans of seven blades, same 63 triangles.
 * Broader folded foliage catches directional light; lower dark skirt hides
 * root gaps and taller arched blades give the drift a connected silhouette.
 */
export function buildR38Sward(){
 const p=[],c=[],ix=[],pal=[0x273b24,0x3d582b,0x55763a,0x78904b,0x9aa86c,0xa8a06a].map(x=>new T.Color(x));
 const v=(x,y,z,k)=>{const i=p.length/3;p.push(x,y,z);c.push(pal[k].r,pal[k].g,pal[k].b);return i;};
 for(let l=0;l<3;l++){
  const a=l*2.399963+.36,rad=l===0?.052:.094,ax=Math.cos(a)*rad,az=Math.sin(a)*rad;
  for(let j=0;j<7;j++){
   const yaw=j*2.399963+l*1.13,cs=Math.cos(yaw),sn=Math.sin(yaw),r=.017+.012*(j%3),x=ax+cs*r,z=az+sn*r;
   const skirt=j<2,h=skirt?.085+.027*j:.188+.042*(j%4)+.026*(l===0),w=(skirt?.040:.030)+.004*(j%3),bend=skirt?.101+.020*(j%2):.084+.016*(j%3);
   const point=(d,y,s,k)=>v(x+cs*d-sn*s,y,z+sn*d+cs*s,k);
   const b=point(0,.004,-w,0);point(0,.004,w,1);
   point(bend*.31,h*.62,-w*.66,1);point(bend*.31,h*.62,w*.74,2);
   point(bend,h*(skirt?.91:1),0,j%6===0?5:j%4===0?4:3);
   ix.push(b,b+1,b+2,b+1,b+3,b+2,b+2,b+3,b+4);
  }
 }
 const g=new T.BufferGeometry();g.setAttribute('position',new T.Float32BufferAttribute(p,3));g.setAttribute('color',new T.Float32BufferAttribute(c,3));g.setIndex(ix);g.computeVertexNormals();g.computeBoundingBox();return g;
}
// Sharpen meadow silhouette into lush contiguous swathes separated by
// intentionally bare mown/grazed surfaces. Wet/fallow is native land design.
// No grass is placed except by the existing source current ordinary cell gate.
export function r38SwardChance(patch,wet,fallow){
 if(![patch,wet,fallow].every(x=>Number.isFinite(x)&&x>=0&&x<=1))throw Error('native current sward inputs');
 const band=Math.max(0,Math.min(1,(patch-.41)/.34));
 const chance=.008+.015*wet+.965*band*band*(3-2*band);
 const family=fallow*.79+(1-wet)*.21+(.5-patch)*.10>.79?'dry-seedhead':'living-green';
 return {chance:Math.min(.98,chance),family};
}
