from pathlib import Path
import hashlib
HERE=Path(__file__).resolve().parent
BASE='compatibility-r20-native-ground-cache.mjs'
EXPECTED='e26a6c135c4853a7e880ea5dba84511cac0f2fe4f7d500d75e773d54133c8b9c'
def transform_scene(s):
    a='"./'+BASE+'"'
    if s.count(a)!=1:raise ValueError('R42 exact R20 ground-cache import')
    return s.replace(a,'"./compatibility-r42-native-ground-cache.mjs"',1)
def overlay(src):
    original=src/'runtime'/BASE
    if hashlib.sha256(original.read_bytes()).hexdigest()!=EXPECTED:raise ValueError('R42 exact inherited R20 source')
    return {'runtime/compatibility-r42-native-ground-cache.mjs':(HERE/'compatibility-r42-native-ground-cache.mjs').read_bytes()}
