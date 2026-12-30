#!/usr/bin/env python3
"""R42 candidate only: apply to a distinct composed R41 scene source.
Do not stage or publish before next owner-aligned R42 development cycle."""
import argparse
from pathlib import Path

def swap(s,old,new):
    if s.count(old)!=1:raise ValueError(f'exact candidate anchor missing/nonunique: {old[:90]!r}')
    return s.replace(old,new)

def transform(s):
    s=swap(s,"import {createSixStockFitCache} from './compatibility-six-stock-fit-r41.mjs';",
           "import {createSixStockFitCache,stockArtPlacement} from './compatibility-six-stock-fit-r42.mjs';")
    s=swap(s,"   let stockFit=null,fitToken=null;","   let stockFit=null,fitToken=null,stockPlacement=null;")
    s=swap(s,"     fitToken=stockFitCache.lookup({session:a.session,id,sourceSha:assetSha,world:r.world,yaw:r.yaw??0,terrain:a.terrain,mask});",
           """     stockPlacement=stockArtPlacement({kind:r.kind,sourceSha:assetSha,nativeYaw:r.yaw});
     fitToken=stockFitCache.lookup({session:a.session,id,sourceSha:assetSha,world:r.world,yaw:r.yaw??0,kind:r.kind,nativeYawAbsent:r.yaw===undefined,terrain:a.terrain,mask});""")
    s=swap(s,"    q.node.position.fromArray(r.world);q.node.rotation.y=finite(r.yaw)?r.yaw:0;",
           "    q.node.position.fromArray(r.world);q.node.rotation.y=stockPlacement?stockPlacement.renderedYaw:finite(r.yaw)?r.yaw:0;")
    s=swap(s,"fullRigidPieceBounds:!!stockFit?.ok,",
           "fullRigidPieceBounds:!!stockFit?.ok&&!stockFit.componentBoundsRejectedCount,fullPaddedTriangleSupport:!!stockFit?.ok&&stockFit.componentBoundsRejectedCount>0,")
    s=swap(s,"actualNativePose:pose,actualWorld:r.world,actualYaw:r.yaw??0,actualViewportCenter,",
           "actualNativePose:pose,actualWorld:r.world,actualYaw:r.yaw??0,...(stockPlacement?{actualStockPlacement:stockPlacement}:{}),actualViewportCenter,")
    return s

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('dest',type=Path);a=p.parse_args()
    if a.source.resolve()==a.dest.resolve():raise ValueError('write distinct output only')
    a.dest.write_text(transform(a.source.read_text()))
