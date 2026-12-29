export async function resolve(specifier,context,nextResolve){
 if(specifier==="three/webgpu")return {url:"file:///tmp/vc-r30-candidate-v3/package/vendor/three/build/three.webgpu.js",shortCircuit:true};
 return nextResolve(specifier,context);
}
