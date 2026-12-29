/** Crown refinement uses exact same tree asset, source geometry and already
 * admitted native mask. Grow canopy silhouette only inside current stock. */
export function refineR34MatureCrown({matrix,kind,center,otherRoots=[],fits}) {
 const src=matrix.elements,x=src[12],z=src[14],vx=center[0]-x,vz=center[1]-z,L=Math.hypot(vx,vz);
 // Beech is a broad crown; conifers are slightly more restrained, retaining
 // the actual species silhouette. Horizontal only; exact y and ground held.
 const steps=kind==='beech'?[1.38,1.30,1.24,1.18,1.12,1.06]:
             kind==='spruce'?[1.27,1.21,1.16,1.10,1.05]:
             [1.40,1.30,1.24,1.18,1.12,1.06];
 for(const width of steps)for(const inward of [0,.14,.22,.29]){
  const dx=L>1e-8?vx/L*Math.min(inward,L):0,dz=L>1e-8?vz/L*Math.min(inward,L):0;
  // A decorative tree root cannot collapse into another tree. Never reduce
  // already small source distances; cap clearance at 0.52m (native .85m cell).
  if(otherRoots.some(([a,b])=>Math.hypot(x+dx-a,z+dz-b)+1e-7<Math.min(.52,Math.hypot(x-a,z-b))))continue;
  const trial=matrix.clone(),p=trial.elements;
  for(const i of [0,2,8,10])p[i]*=width;
  p[12]+=dx;p[14]+=dz;
  if(fits(trial))return {matrix:trial,width,dx,dz};
 }
 return {matrix:matrix.clone(),width:1,dx:0,dz:0};
}
