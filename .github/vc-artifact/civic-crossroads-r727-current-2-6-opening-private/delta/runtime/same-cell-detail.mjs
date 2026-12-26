/** Smooth only existing 7 hex or 9 square actual sub-samples. No cross-cell
 * lookup, no fabricated coverage, no hidden masks, no new geometry. */
import {strictInterior} from './actual-topology.mjs';
export const SUPPORT=.66;
export function sampleCenters(hex){const t={hex},out=[];for(let iy=0;iy<3;iy++)for(let ix=0;ix<3;ix++){const q=(ix+.5)/3-.5,r=(iy+.5)/3-.5;if(strictInterior(t,q,r))out.push({ix,iy,q,r});}return out;}
export function weights(hex,q,r){const t={hex};if(!strictInterior(t,q,r))return [];const w=sampleCenters(hex).map(c=>{const dx=q-c.q,dz=r-c.r,x=dx+(hex?.5*dz:0),z=dz*(hex?Math.sqrt(3)*.5:1),v=Math.max(0,1-(x*x+z*z)/(SUPPORT*SUPPORT));return {...c,w:v*v};}),n=w.reduce((a,b)=>a+b.w,0);if(!(n>0))throw Error('HOLD same-cell support');return w.map(c=>({...c,w:c.w/n}));}
export function weightedSamples(hex,q,r,values){const w=weights(hex,q,r);return w.length?w.reduce((a,c)=>a+c.w*values[c.iy*3+c.ix],0):0;}
