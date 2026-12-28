// Original material donor requests COLOR_0; authored geometry must supply it.
// Preserve real source and authored pigments, including the garrison cloth.
export function ensureAuthoredVertexColor(g, material) {
 if (material?.vertexColors !== true) return 'not-required';
 const p=g.getAttribute('position'), existing=g.getAttribute('color');
 if (!p || p.itemSize!==3 || !p.count) throw Error('HOLD authored PBR position contract');
 if (existing) {
  if (existing.itemSize!==3 || existing.count!==p.count) throw Error('HOLD authored PBR existing color shape');
  for(let i=0;i<existing.count;i++) if (![existing.getX(i),existing.getY(i),existing.getZ(i)].every(Number.isFinite)) throw Error('HOLD authored PBR existing color finite');
  return 'preserved';
 }
 const neutral=new Float32Array(p.count*3); neutral.fill(1);
 g.setAttribute('color',new T.Float32BufferAttribute(neutral,3));
 return 'neutral-added';
}
