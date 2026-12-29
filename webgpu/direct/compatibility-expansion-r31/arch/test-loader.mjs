const base='file:///tmp/vc-r30-candidate-v3/package/vendor/three/build/';
export async function resolve(specifier, context, nextResolve) {
 if(specifier==='three/webgpu')return {url:base+'three.webgpu.js',shortCircuit:true};
 if(specifier==='three')return {url:base+'three.module.js',shortCircuit:true};
 if(specifier==='three/tsl')return {url:base+'three.tsl.js',shortCircuit:true};
 return nextResolve(specifier,context);
}
