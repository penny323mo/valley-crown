import {pathToFileURL} from 'node:url';
export async function resolve(spec,ctx,next) {
 if(spec==="three/webgpu")return {url:pathToFileURL(process.env.VC_R34_PACKAGE+"/vendor/three/build/three.webgpu.js").href,shortCircuit:true};
 return next(spec,ctx);
}
