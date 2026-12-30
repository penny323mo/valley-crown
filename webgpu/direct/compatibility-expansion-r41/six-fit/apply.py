#!/usr/bin/env python3
"""Apply R41 stock-support integration after other scene composition transforms.
No edits to staged R40 or any shared base. Explicit one-match anchors fail closed."""
import argparse
from pathlib import Path

def swap(s,old,new):
    if s.count(old)!=1:raise ValueError(f'exact stock-fit anchor missing/nonunique: {old[:90]!r}')
    return s.replace(old,new)

def transform(s):
    s=swap(s,"import {sixGroundBuffers,fullStaticBounds,SIX_PROFILE} from './compatibility-six-authority-r39.mjs';",
           "import {sixGroundBuffers,fullStaticBounds,SIX_PROFILE} from './compatibility-six-authority-r39.mjs';\nimport {createSixStockFitCache} from './compatibility-six-stock-fit-r41.mjs';")
    s=swap(s," let pump;"," let pump;\n const stockFitCache=createSixStockFitCache();")
    s=swap(s," function resetWorld(){clearNodes();ground.visible=false;"," function resetWorld(){clearNodes();stockFitCache.clear();ground.visible=false;")
    s=swap(s,"const put=(id,reason,row)=>{missing.push({id,reason,nearNativeCamera:inFrustum(a.view,row.world)});};",
           "const put=(id,reason,row,stockFit)=>{missing.push({id,reason,nearNativeCamera:inFrustum(a.view,row.world),actualWorld:row.world,actualYaw:row.yaw??0,...(stockFit?{stockFit}:{})});};")
    s=swap(s,"   try{\n    let t,k,mask=null,assetSha,triangles;",
           "   let stockFit=null,fitToken=null;\n   try{\n    let t,k,mask=null,assetSha,triangles;")
    s=swap(s,"    let q=live.get(id);",
           """    if(kind==='stocks'){
     // Request has returned a verified immutable source before cache lookup;
     // authority has supplied only an exact current native source mask.
     fitToken=stockFitCache.lookup({session:a.session,id,sourceSha:assetSha,world:r.world,yaw:r.yaw??0,terrain:a.terrain,mask});
     stockFit=fitToken.result;
     if(!fitToken.admissible||stockFit&&!stockFit.ok)throw Error('stock support '+stockFit.classification);
    }
    let q=live.get(id);""")
    s=swap(s,"    if(mask){const sig=JSON.stringify([r.world,r.yaw??0,mask]);if(q.fitSig!==sig){if(!staticNodeFits(q.node,mask,a.terrain))throw Error('actual decoded source full bounds outside current native hex support');q.fitSig=sig;}}",
           """    if(kind==='stocks'){
     stockFit=stockFitCache.evaluate(fitToken,q.node,a.terrain,mask);
     if(!stockFit.ok)throw Error('stock support '+stockFit.classification);
    }else if(mask){const sig=JSON.stringify([r.world,r.yaw??0,mask]);if(q.fitSig!==sig){if(!staticNodeFits(q.node,mask,a.terrain))throw Error('actual decoded source full bounds outside current native hex support');q.fitSig=sig;}}""")
    s=swap(s,"    wanted.add(id);rend.push({id,key:k,assetSha,triangles,fullStaticBounds:!!mask,actualNativePose:pose});",
           """    const vp=new T.Vector3().fromArray(r.world).project(cam);
    const actualViewportCenter=[vp.x,vp.y,vp.z];
    wanted.add(id);rend.push({id,key:k,assetSha,triangles,
     fullStaticBounds:!!mask&&(!stockFit||stockFit.wholeBoundsFits),fullRigidPieceBounds:!!stockFit?.ok,
     actualNativePose:pose,actualWorld:r.world,actualYaw:r.yaw??0,actualViewportCenter,
     centerOnScreen:actualViewportCenter.every(n=>finite(n)&&n>=-1&&n<=1),...(stockFit?{stockFit}:{})});""")
    s=swap(s,"   }catch(e){put(id,String(e),r);}","   }catch(e){put(id,String(e),r,stockFit);}")
    s=swap(s,"assetPool:pool.read()}})},","assetPool:pool.read(),stockFitCache:stockFitCache.read()}})},")
    return s

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('dest',type=Path);a=p.parse_args()
    if a.source.resolve()==a.dest.resolve():raise ValueError('write distinct output only')
    a.dest.write_text(transform(a.source.read_text()))
