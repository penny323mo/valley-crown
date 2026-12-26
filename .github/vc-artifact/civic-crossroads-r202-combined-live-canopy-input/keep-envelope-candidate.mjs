/** Apply only to explicit candidate Tevy keep wrapper BEFORE unchanged real
 * triangle SAT/vertex footprint validation. No geometry inflation elsewhere. */
import {KEEP_SCALE,KEEP_MODEL} from "./opening-composition.mjs";
export function candidateKeepEnvelope(node,row,template,enabled){
 if(enabled!==true||row.kind!=="town_center")return {scale:1,changed:false};
 if(template.actual_source_sha!==KEEP_MODEL.source_sha||template.actual_source_triangles!==15600||row.team!==0||row.complete!==true||!Array.isArray(row.cells)||row.cells.length!==81)throw Error("HOLD candidate keep exact source/occupied mask");
 if(!node?.scale||!node.scale.toArray().every(x=>Math.abs(x-1)<1e-6))throw Error("HOLD candidate keep unexpected root scale");
 node.scale.setScalar(KEEP_SCALE);node.updateMatrixWorld(true);
 return {scale:KEEP_SCALE,changed:true,footprintAuthorityUnchanged:true,requiresOriginalFullTriangleSAT:true};
}
