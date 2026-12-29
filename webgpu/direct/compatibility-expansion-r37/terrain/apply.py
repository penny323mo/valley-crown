"""R37 natural landscape strata and river material. Exact R36 inputs only.
No new textures, draws, resources, topology or native visibility support.
"""
from pathlib import Path
import hashlib
HERE=Path(__file__).parent
OLD='compatibility-expansion-r36-habitat-terrain.mjs';NEW='compatibility-expansion-r37-valley-terrain.mjs'
OLD_WATER='compatibility-native-water-r19.mjs';NEW_WATER='compatibility-native-water-r37.mjs'
FIELDS='landscape-fields-r37.mjs'; ROAD='compatibility-earthwork-r37.mjs'
PINS={OLD:'ab5fa6607a7ccb6ef39d9d00545fd09c0978746eafb708674a4401b5856d5fa3',OLD_WATER:'e96415dc9746d5ef39a5e1e56d48ebcfae2a25a426efe7f2ed125056e786cd68'}
def one(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R37 source anchor {s.count(a)}: {a[:120]}')
 return s.replace(a,b,1)
def exact(src,n):
 b=(Path(src)/'runtime'/n).read_bytes()
 if hashlib.sha256(b).hexdigest()!=PINS[n]:raise ValueError('R37 exact source pin '+n)
 return b.decode()
def transform_scene(s):
 s=one(one(s,'./'+OLD,'./'+NEW),'./'+OLD_WATER,'./'+NEW_WATER)
 return one(s,'currentTerrainArt:terrainArt,','currentTerrainArt:terrainArt,actualR37ConfiguredRiverMaterial:mats[1].userData.actualR37RiverSurface??null,')
def terrain(s):
 for a,b in [('landscape-fields-r36.mjs',FIELDS),('compatibility-earthwork-r35.mjs',ROAD),('broadWet.mul(.39).add(midWet.mul(.21)).add(smallWet.mul(.11)).add(D.b.mul(.54)).sub(D.a.mul(.20))','broadWet.mul(.43).add(midWet.mul(.19)).add(smallWet.mul(.08)).add(D.b.mul(.54)).sub(D.a.mul(.22))'),
 ('const damp=smoothstep(.23,.66,moisture.add(edge));','const damp=smoothstep(.25,.67,moisture.add(edge));'),
 ('const moss=color(new T.Color().setRGB(.19,.335,.18,T.SRGBColorSpace));','const moss=color(new T.Color().setRGB(.155,.285,.145,T.SRGBColorSpace));'),
 ('const graze=color(new T.Color().setRGB(.356,.464,.225,T.SRGBColorSpace));','const graze=color(new T.Color().setRGB(.37,.475,.252,T.SRGBColorSpace));'),
 ('const straw=color(new T.Color().setRGB(.585,.539,.315,T.SRGBColorSpace));','const straw=color(new T.Color().setRGB(.65,.54,.275,T.SRGBColorSpace));'),
 ('const heath=color(new T.Color().setRGB(.403,.422,.262,T.SRGBColorSpace));','const heath=color(new T.Color().setRGB(.42,.37,.20,T.SRGBColorSpace));'),
 ('const marshGrass=color(new T.Color().setRGB(.25,.415,.24,T.SRGBColorSpace));','const marshGrass=color(new T.Color().setRGB(.24,.47,.245,T.SRGBColorSpace));'),
 ('pasture=mix(pasture,marshGrass,lowland.mul(.58));','pasture=mix(pasture,marshGrass,lowland.mul(.71));'),
 ('pasture=mix(pasture,photoHue,.56);','pasture=mix(pasture,photoHue,.43);'),
 ('grain.mul(.63)).add(clumpDetail.mul(1.08)).add(fineDetail.mul(.24))','grain.mul(.68)).add(clumpDetail.mul(.92)).add(fineDetail.mul(.16))'),
 ('const grassThatch=smoothstep(.42,.70,clumpDetail.mul(.55).add(smallWet.mul(.45)).add(dry.mul(.23)));','const grassThatch=smoothstep(.37,.69,clumpDetail.mul(.51).add(smallWet.mul(.49)).add(dry.mul(.24)));'),
 ('const lowerShelf=smoothstep(.16,1.03,float(0).sub(relief.broadProfile));','const lowerShelf=smoothstep(.10,.84,float(0).sub(relief.broadProfile));'),
 ('shadySlope.mul(.66)','shadySlope.mul(.84)'),('sunSlope.mul(.63)','sunSlope.mul(.79)'),
 ('landSlopeX.mul(.62)','landSlopeX.mul(.78)'),('landSlopeZ.mul(.62)','landSlopeZ.mul(.78)'),
 ('const exposedSoil=mix(color(new T.Color().setRGB(.438,.371,.251,T.SRGBColorSpace)),phTrack.mul(vec3(.91,.80,.65)),.50);','const exposedSoil=mix(color(new T.Color().setRGB(.46,.335,.196,T.SRGBColorSpace)),phTrack.mul(vec3(.97,.78,.56)),.61);'),
 ('naturalScuff.mul(.52)','naturalScuff.mul(.66)'),
 ('const wetBankClay=mix(color(new T.Color().setRGB(.24,.205,.138,T.SRGBColorSpace)),phTrack.mul(vec3(.65,.58,.44)),.61);','const wetBankClay=mix(color(new T.Color().setRGB(.255,.185,.111,T.SRGBColorSpace)),phTrack.mul(vec3(.69,.54,.36)),.61);'),
 ('const bankSedge=mix(color(new T.Color().setRGB(.23,.39,.16,T.SRGBColorSpace)),ph.mul(vec3(.72,.84,.52)),.43);','const bankSedge=mix(color(new T.Color().setRGB(.21,.45,.185,T.SRGBColorSpace)),ph.mul(vec3(.74,.92,.56)),.43);'),
 ('const saturatedBank=float(1).sub(smoothstep(.08,.85,bankDistance)).mul(naturalGate);','const saturatedBank=float(1).sub(smoothstep(.08,.96,bankDistance)).mul(naturalGate);'),
 ('const sedgeBank=smoothstep(.18,.74,bankDistance).mul(float(1).sub(smoothstep(.85,2.125,bankDistance))).mul(naturalGate);','const sedgeBank=smoothstep(.17,.83,bankDistance).mul(float(1).sub(smoothstep(1.15,2.125,bankDistance))).mul(naturalGate);'),
 ('actualR35WeatheredLimestoneAndClay:{actualPhotoBodyWeight:.67,actualPhotoTreadWeight:.49,actualMutedPaleRims:true','actualR37OchreGravelAndCutClay:{actualPhotoBodyWeight:.50,actualPhotoTreadWeight:.32,actualWornMineralCrownAndDarkMeasuredTread:true'),
 ('actualPhotoWeight:.56,actualR36HabitatTerrain:{actualNativeWetWeight:.54,actualPhotoBodyWeight:.56','actualPhotoWeight:.43,actualR37ValleyTerrain:{actualBroadInterlockedLowlandPhases:[.109,.152],actualNativeWetWeight:.54,actualPhotoBodyWeight:.43'),
 ('actualDarkerHumusAndSedgeBank:true','actualDeepOliveBasinsGoldenCrestsAndSaturatedBanks:true,actualAmplifiedNormalAndSunAspectMaterialOnly:true'),
 ]:s=one(s,a,b)
 return s

def water(s):
 # Replace material only. Preserve exact authority functions and attributes.
 a=s.index('export function createR12CurrentWaterMaterial(){')
 return s[:a]+(HERE/'water-material-r37.txt').read_text()

def overlay(src):
 return {'runtime/'+NEW:terrain(exact(src,OLD)).encode(),'runtime/'+NEW_WATER:water(exact(src,OLD_WATER)).encode(),'runtime/'+FIELDS:(HERE/FIELDS).read_bytes(),'runtime/'+ROAD:(HERE/ROAD).read_bytes()}
