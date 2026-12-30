from pathlib import Path
HERE=Path(__file__).resolve().parent
def transform_scene(s):
 a='"./compatibility-measured-raster-r32.mjs"'
 if s.count(a)!=1:raise ValueError('exact raster import')
 return s.replace(a,'"./compatibility-measured-raster-r41.mjs"',1)
def overlay(src):return {'runtime/compatibility-measured-raster-r41.mjs':(HERE/'compatibility-measured-raster-r41.mjs').read_bytes()}
