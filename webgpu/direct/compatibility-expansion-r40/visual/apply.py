"""R40 coherent civic material/light palette; no new geometry or host writes.
Exact R39 immutable source pins. Additive runtime files only.
"""
from pathlib import Path
import hashlib
D=Path(__file__).parent
OLD_M='compatibility-r36-crafted-masonry.mjs'
NEW_M='compatibility-r40-mason-daylight.mjs'
OLD_T='compatibility-r39-settlement-town-pilot.mjs'
NEW_T='compatibility-r40-settlement-town-pilot.mjs'
OLD_L='compatibility-daylight-r29.mjs'
NEW_L='compatibility-daylight-r40.mjs'
PINS={
 OLD_M:'2fd61498ef952eb2ec3a013343e79528ab52f618ef747a5f8460107233c97666',
 OLD_T:'9f3cd0df5980d68e08a189f4d9991326392ca6ab18f27260f095e8ed77d6aeb5',
 OLD_L:'3b929cacc8d6af8ee70fee428dd194f7d6d2a1c1da9d35717a4c87fd0e122849',
}
def once(s,a,b):
 if s.count(a)!=1:raise ValueError(f'R40 exact source anchor {s.count(a)}: {a[:150]}')
 return s.replace(a,b,1)
def exact(src,name):
 b=(Path(src)/'runtime'/name).read_bytes()
 if hashlib.sha256(b).hexdigest()!=PINS[name]:raise ValueError('R40 exact source pin '+name)
 return b.decode()
def material(s):
 # Midtone roof mineral pigment; lighter cool mineral cuts contrast with warm oak.
 # Removing the prior excessive pigment-on-dark-map multiplication matters at RTS scale.
 s=once(s,'[80+mineral+oxide*17+chalk*14,83+mineral+oxide*11+chalk*13,82+mineral+oxide*2+chalk*10]','[112+mineral*.86+oxide*15+chalk*16,126+mineral*.86+oxide*9+chalk*15,138+mineral*.86+oxide*2+chalk*12]')
 s=once(s,'[137+mineral+oxide*16+chalk*12,90+mineral+oxide*10+chalk*9,61+mineral+oxide*2+chalk*11]','[157+mineral*.89+oxide*16+chalk*12,98+mineral*.89+oxide*10+chalk*9,63+mineral*.89+oxide*2+chalk*11]')
 s=once(s,'height[i]=broad*.15+vein*.21+micro*.09+fineGrain*.012+stratum*.028-rift*.025;','height[i]=broad*.14+vein*.19+micro*.065+fineGrain*.008+stratum*.022-rift*.022;')
 s=once(s,'const r=207+vein*22+broad*12+micro*9;','const r=190+vein*22+broad*12+micro*9;')
 s=once(s,'normalFromHeight(height,N,3.25)','normalFromHeight(height,N,2.65)')
 # Ashlar has a pale warm pigment, shaded seams, quieter fine speckles.
 s=once(s,'[139,132,111].map((base,c)=>base+34*r+14*broad+11*vein+9*pits+5*grain+(c===0?12:4)*ox+16*weather)','[169,164,145].map((base,c)=>base+27*r+16*broad+10*vein+6*pits+3*grain+(c===0?10:4)*ox+12*weather)')
 s=once(s,'[67,65,55].map(base=>base+7*broad+5*grain+5*vein)','[96,92,79].map(base=>base+9*broad+3*grain+5*vein)')
 s=once(s,'const edgeWear=(1-q.relief)*q.face*11;','const edgeWear=(1-q.relief)*q.face*13;')
 s=once(s,'height[i]=q.relief*.16+q.face*(pits*.026+vein*.034+grain*.006+r*.035);','height[i]=q.relief*.16+q.face*(pits*.019+vein*.029+grain*.004+r*.033);')
 # Physically graded material multipliers. Keep donor color variations; avoid
 # doubling baked depth as global black. Lower wet patina not black mud.
 s=once(s,'const l=clamp(.18+.85*v,.24,.94)*wear*(ny<-.1?.68:ny<.1?.79:1);out=[l,l,l];','const l=clamp(.41+.61*v,.46,.98)*wear*(ny<-.1?.74:ny<.1?.84:1);out=[l,l,l];')
 s=once(s,'const l=clamp(v*.82+.08,.19,.89)*wear;out=[l*.91,l*.96,l*.96];','const l=clamp(v*.82+.14,.26,.91)*wear;out=[l*.94,l*.98,l];')
 s=once(s,'const l=clamp(v*.93+.02,.13,.96)*wear*(ny<-.1?.73:ny<.1?.97:1);\n   out=[l*(1-.31*damp),l*(1-.23*damp),l*(.97-.22*damp)];','const l=clamp(v*.75+.24,.24,.98)*wear*(ny<-.1?.79:ny<.1?.97:1);\n   out=[l*(1-.22*damp),l*(1-.16*damp),l*(.97-.15*damp)];')
 s=once(s,"const l=clamp(v*(k==='dressed'?.99:.98)+.025,.13,.98)*wear;","const l=clamp(v*(k==='dressed'?.83:.84)+.17,.21,.99)*wear;")
 s=once(s,'out=[l*(1-.34*pat),l*(.99-.25*pat),l*(.92-.21*pat)];','out=[l*(1-.24*pat),l*(.99-.18*pat),l*(.95-.16*pat)];')
 s=once(s,'const l=clamp(.06+.61*v,.09,.74)*wear;out=[l*.88,l*.66,l*.50];','const l=clamp(.15+.66*v,.18,.81)*wear;out=[l*.94,l*.81,l*.66];')
 s=once(s,'const l=clamp(.20+.80*v,.24,.91)*wear*(1-.19*damp);out=[l,l*.96,l*.88];','const l=clamp(.30+.72*v,.32,.97)*wear*(1-.13*damp);out=[l,l*.98,l*.91];')
 s=once(s,"t.name='R36 original '+name","t.name='R40 original '+name")
 s=once(s,"'charcoal slate albedo'","'silver blue-grey mineral slate albedo'")
 s=once(s,"'bonded limestone albedo'","'lime-washed bonded limestone albedo'")
 s=once(s,"material.name='R36 '+k+' '+source.name","material.name='R40 '+k+' '+source.name")
 s=once(s,'export function createR36CraftedMasonry()','export function createR40MasonDaylight()')
 s=once(s,'const stats={actualAuthoredProceduralRoofTextureMaps:4','const stats={actualArchitecturalMaterialProfile:"r40-silver-slate-limewashed-ashlar",actualBalancedVertexAndMapPigment:true,actualSilverBlueSlate:true,actualWarmerOakAndLighterLimestone:true,actualPreservedMaterialAndSamplerCount:true,actualAuthoredProceduralRoofTextureMaps:4')
 return s
def light(s):
 s=once(s,'renderer.toneMappingExposure=canopy?1.025:1.035;','renderer.toneMappingExposure=canopy?1.015:1.025;')
 s=once(s,'sun.color.setRGB(1,.945,.86,T.SRGBColorSpace);sun.intensity=canopy?3.14:3.20;','sun.color.setRGB(1,.966,.912,T.SRGBColorSpace);sun.intensity=canopy?2.94:3.00;')
 s=once(s,'hemisphere.color.setRGB(.83,.91,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.60,.56,.47,T.SRGBColorSpace);hemisphere.intensity=canopy?1.31:1.27;','hemisphere.color.setRGB(.90,.95,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.69,.655,.565,T.SRGBColorSpace);hemisphere.intensity=canopy?1.60:1.55;')
 s=once(s,'hemisphere.color.setRGB(.84,.92,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.61,.57,.48,T.SRGBColorSpace);','hemisphere.color.setRGB(.91,.96,1,T.SRGBColorSpace);hemisphere.groundColor.setRGB(.70,.665,.575,T.SRGBColorSpace);')
 a='lighting:{sun_intensity:sun.intensity,'
 if s.count(a)!=2:raise ValueError('R40 daylight receipt closure')
 s=s.replace(a,'lighting:{actualR40BalancedDaylight:true,actualR40SkyColor:hemisphere.color.toArray(),actualR40GroundBounceColor:hemisphere.groundColor.toArray(),actualR40SunColor:sun.color.toArray(),actualR40SolarAzimuthProjectionUnchanged:true,actualR40SameTwoLightsAndShadowPolicy:true,sun_intensity:sun.intensity,')
 return s
def town(s):
 s=once(s,"import {createR36CraftedMasonry} from './compatibility-r36-crafted-masonry.mjs';","import {createR40MasonDaylight} from './compatibility-r40-mason-daylight.mjs';")
 s=once(s,'r36Masonry=createR36CraftedMasonry()','r36Masonry=createR40MasonDaylight()')
 s=once(s,'composed.evidence.actualR36CraftedMasonry=r36Masonry.augment(composed.node,composed.evidence);','composed.evidence.actualR40MasonDaylight=r36Masonry.augment(composed.node,composed.evidence);\n       composed.evidence.actualR36CraftedMasonry={...composed.evidence.actualR40MasonDaylight,actualSupersededByR40MaterialPalette:true};')
 return s
def transform_scene(s):
 return once(once(s,'./'+OLD_T,'./'+NEW_T),'./'+OLD_L,'./'+NEW_L)
def overlay(src):
 return {'runtime/'+NEW_M:material(exact(src,OLD_M)).encode(),'runtime/'+NEW_T:town(exact(src,OLD_T)).encode(),'runtime/'+NEW_L:light(exact(src,OLD_L)).encode()}
