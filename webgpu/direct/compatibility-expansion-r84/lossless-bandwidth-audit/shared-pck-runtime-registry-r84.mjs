/** Future source-only integration; module-local registry, no global fetch hooks. */
import {createSharedPckReader} from './shared-pck-reader-r84.mjs';
let reader=null,timer=null;
export function installSharedPckAssets(args){
 if(reader)throw Error('R84 shared image registry already installed');
 reader=createSharedPckReader(args);
 // Bound extra memory. This timer only releases optional duplicate bytes,
 // never expires a battle, lease or required native image.
 timer=setTimeout(releaseSharedPckAssets,90000);
 return reader.diagnostics();
}
export async function readSharedPckAsset(assetBase,row){
 if(!reader)return null;
 return reader.read(assetBase,row);
}
export function sharedPckAssetDiagnostics(){return reader?.diagnostics()??null;}
export function releaseSharedPckAssets(){
 if(timer!==null)clearTimeout(timer);timer=null;
 reader?.dispose();reader=null;
}
