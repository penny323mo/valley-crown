from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
BASE='compatibility-measured-raster-r41.mjs'
EXPECTED='1f76589eca2fea9b8ff8be4b758b2f0831ffe7ad7d66ee839a09befde0985751'
def transform_scene(s):
 a='"./'+BASE+'"'
 if s.count(a)!=1:raise ValueError('R43 exact R41 inherited raster import')
 return s.replace(a,'"./compatibility-measured-raster-r43.mjs"',1)
def overlay(src):
 original=src/'runtime'/BASE
 if hashlib.sha256(original.read_bytes()).hexdigest()!=EXPECTED:raise ValueError('R43 inherited exact raster source')
 return {'runtime/compatibility-measured-raster-r43.mjs':(HERE/'compatibility-measured-raster-r43.mjs').read_bytes()}
