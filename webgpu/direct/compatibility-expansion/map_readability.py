#!/usr/bin/env python3
"""Scope to the exact previous private compatibility console. Returns source
files for a separate compatibility path. Does not mutate package or manifest."""
from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
BASE_SHA='78ca31c9a154904358721d0f73bad8bf33febcf30d2bd8e860ab4a2a17c58e91'
def once(s,a,b):
 if s.count(a)!=1:raise ValueError('unexpected console anchor '+a[:90])
 return s.replace(a,b,1)
def overlay(package):
 p=Path(package)
 raw=(p/'runtime/compatibility-console.mjs').read_bytes()
 if hashlib.sha256(raw).hexdigest()!=BASE_SHA:raise ValueError('exact base console required')
 s=raw.decode()
 s=once(s,'import {mountAuthoritativePlacementPreview}', 'import {stockSymbolMap,drawResourceStock} from "./compatibility-stock-markers.mjs";\nimport {mountAuthoritativePlacementPreview}')
 s=once(s,'map.setAttribute("aria-label","已探索地圖；點擊可移向指定方向")','map.setAttribute("aria-label","已探索地圖；黃色圓形糧食、綠色三角木材、藍色菱形鐵礦；點擊可移向指定方向")')
 s=once(s,'make("div","vc-minimap-caption","戰術地圖 · 點按移動")','make("div","vc-minimap-caption","● 糧食 ▲ 木材 ◆ 鐵礦")')
 s=once(s,'  for(const a of minimapRows(s)){const [x,y]=coord(a.cell);','  const resourceSymbols=stockSymbolMap(s,current);\n  for(const a of minimapRows(s)){const [x,y]=coord(a.cell);\n   if(a.kind==="stock"){drawResourceStock(c,x,y,resourceSymbols.get(a.id));continue;}')
 return {'runtime/compatibility-resource-console.mjs':s.encode(),'runtime/compatibility-stock-markers.mjs':(HERE/'stock-markers.mjs').read_bytes()}
if __name__=='__main__':
 import sys
 out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
 for n,b in overlay(sys.argv[1]).items():
  f=out/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(b)
