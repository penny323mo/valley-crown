"""R27 bounded native grove colour and forest floor evolution.
Current stock admission, same source assets, matrices, counts, PBR/alpha,
texture sampler count, native fog, stock/resource/collision and road gates retained.
"""
from pathlib import Path

def once(s,a,b):
 n=s.count(a)
 if n!=1:raise ValueError('R27 terrain exact anchor '+repr(a[:100])+' count='+str(n))
 return s.replace(a,b,1)

def transform_scene(s):
 return once(s,'./compatibility-r24-woodland-cached.mjs','./compatibility-r27-woodland-cached.mjs')

def transform_terrain(s):
 s=once(s,'./compatibility-forest-floor-r24.mjs','./compatibility-forest-floor-r27.mjs')
 s=once(s,'const dryLeaf=color(new T.Color().setRGB(.545,.386,.230,T.SRGBColorSpace));','const dryLeaf=color(new T.Color().setRGB(.60,.411,.233,T.SRGBColorSpace));')
 s=once(s,'const humus=color(new T.Color().setRGB(.246,.209,.149,T.SRGBColorSpace));','const humus=color(new T.Color().setRGB(.293,.245,.171,T.SRGBColorSpace));')
 s=once(s,'const coarseLitter=mix(photoLitter.mul(vec3(.99,.96,.78)),humus,.34);','const coarseLitter=mix(photoLitter.mul(vec3(1.12,1.03,.80)),humus,.45);')
 s=once(s,'let litter=mix(coarseLitter,dryLeaf,ochre.mul(.59));','let litter=mix(coarseLitter,dryLeaf,ochre.mul(.74));')
 s=once(s,'litter=litter.mul(float(1).add(leafDetail.mul(.86)));','litter=litter.mul(float(1).add(leafDetail.mul(1.06)));')
 s=once(s,'const fernMoss=tone.mul(vec3(.54,.80,.47));','''// R27 broad fresh fern-green drifts along the actual irregular crown
  // margin with bright decomposed leaves over dark root humus. The same
  // two licensed photo reads and exact current surface gate drive this.
  const fernMoss=mix(tone.mul(vec3(.52,.80,.46)),tone.mul(vec3(.83,1.04,.58)),decomposed);
  const fernDrift=smoothstep(.085,.38,lum(WB)).mul(float(.33).add(smoothstep(-.15,.14,leafDetail).mul(.67)));
  const gladeHalo=woodlandShade.mul(float(1).sub(smoothstep(.16,.73,woodlandWeight))).mul(float(1).sub(smoothstep(.12,.60,woodlandRoots))).mul(fernDrift);''')
 s=once(s,'const litterCov=smoothstep(.09,.91,woodlandWeight).mul(.78).mul(smoothstep(.028,.25,lum(W)).mul(.47).add(.53));','const litterCov=smoothstep(.055,.83,woodlandWeight).mul(.88).mul(smoothstep(.025,.23,lum(W)).mul(.40).add(.60));')
 s=once(s,'tone=mix(tone,fernMoss,mossFringe.mul(.73));','tone=mix(tone,fernMoss,mossFringe.mul(.79));\n  tone=mix(tone,fernMoss,gladeHalo.mul(.55));')
 s=once(s,'tone=tone.mul(float(1).sub(woodlandShade.mul(.36).mul(dapple))).mul(float(1).sub(rootCov.mul(.12)));','tone=tone.mul(float(1).sub(woodlandShade.mul(.31).mul(dapple))).mul(float(1).sub(rootCov.mul(.12)));')
 return once(s,'actualR26CoherentBasinAndDryCrestPalette:true,','actualR27AmberLeafDriftsAndFernGlades:true,actualR27SameNearestWoodlandAuthorityAndPhotoReads:true,actualR26CoherentBasinAndDryCrestPalette:true,')

def woodland(s):
 # The actual 36-degree live daylight adopted at R25; keep all three
 # source materials and their texture/opacity/normal data bound.
 s=once(s,'// Original fixed live daylight = normalized (-28,0,19) at 42 degrees.','// Actual live daylight = normalized (-28,0,19) at 36 degrees.')
 s=once(s,'const daylight=vec3(-.6149343399471349,.6691306063588582,.41727687353555576);','const daylight=vec3(-.6694419639165025,.5877852522924731,.4542641898004838);')
 # Clearer silhouettes and species colour differentiation. Reuse source
 # emissive/albedo read and leave ordinary diffuse/alpha unchanged.
 s=once(s,'pine_needles_lod2:{ambient:.35,directional:.53,tint:[1.13,1.15,.72]', 'pine_needles_lod2:{ambient:.46,directional:.57,tint:[1.10,1.33,.62]')
 s=once(s,'spruce_needles_lod2:{ambient:.43,directional:.58,tint:[.72,1.14,.88]', 'spruce_needles_lod2:{ambient:.50,directional:.60,tint:[.60,1.19,.99]')
 s=once(s,'beech_leaves_lod2:{ambient:.34,directional:.46,tint:[1.34,1.23,.62]', 'beech_leaves_lod2:{ambient:.46,directional:.58,tint:[1.48,1.49,.76]')
 s=once(s,'const canopyTint=mix(vec3(.48,.72,.47),vec3(...p.tint),top.mul(.86).add(drift.mul(.14)));','''// Broad alternating crown colours separate sunlit leaf tufts from the
 // enclosed cool core; same source texture, existing canopy nodes only.
 const canopyTint=mix(vec3(.55,.83,.66),vec3(...p.tint),top.mul(.74).add(drift.mul(.26)));''')
 s=once(s,'const leafLight=scatter.mul(float(.42).add(top.mul(.48))).mul(float(.72).add(shade.mul(.28)));','const leafLight=scatter.mul(float(.48).add(top.mul(.49))).mul(float(.76).add(shade.mul(.24)));')
 s=once(s,'maximum_scatter:(p.ambient+p.directional)*1.13,','maximum_scatter:(p.ambient+p.directional)*Math.max(...p.tint)*.97,actualR27Sun36SpeciesFreshCrownAndShade:true,actualR27SourceColourTextureAndAlphaUnchanged:true,')
 return s

def floor(s):
 # Actual transformed tree footprints anchor a wider offset directional
 # leaf drift; unchanged root collars, authority clip, maximum extent,
 # texture resolution, stock checks and exact nearest-cell alpha packing.
 s=once(s,'const wind=.13*Math.sin(dx*2.1+dz*1.6)+.07*Math.cos(dx*.8-dz*2.7);','const rootWind=.13*Math.sin(dx*2.1+dz*1.6)+.07*Math.cos(dx*.8-dz*2.7);\n  const wind=.14*Math.sin(dx*1.5+dz*1.2)+.09*Math.cos(dx*.8-dz*2.2);')
 s=once(s,'tr+wind*.30','tr+rootWind*.30')
 s=once(s,'const shift=Math.min(.44,a.height*.075),ox=dx-.82*shift,oz=dz+.56*shift;','const shift=Math.min(.55,a.height*.092),ox=dx-.82*shift,oz=dz+.56*shift;')
 s=once(s,'const fall=(1-smooth(.28,leaf?2.10:pine?1.83:1.66,c-wind*1.45))*(leaf?.90:.76);','''// Real crown-driven directional wind deposits: coarse broad lobes
  // rather than identical round masks around each resource stock.
  const along=(dx*.82-dz*.56),cross=dx*.56+dz*.82;
  const lee=smooth(-.25,1.12,along),pocket=.09*Math.sin(cross*1.9+along*.7);
  const drift=c-wind*1.52-lee*(leaf?.27:pine?.20:.13)+pocket;
  const fall=(1-smooth(.24,leaf?2.25:pine?1.95:1.74,drift))*(leaf?.94:pine?.84:.80);''')
 s=once(s,'grain=.69+.23*drift+.08*scatter;','grain=.71+.25*drift+.04*scatter;')
 return once(s,'actualR24SpeciesSpecificRootCollars:true,','actualR27DirectionalSpeciesLeafDeposits:true,actualR27SameNativeExcludedSurfaceAndRootBounds:true,actualR24SpeciesSpecificRootCollars:true,')

def overlay(p):
 d=Path(p)/'runtime'
 return {'runtime/compatibility-r27-woodland-cached.mjs':woodland((d/'compatibility-r24-woodland-cached.mjs').read_text()).encode(),
         'runtime/compatibility-forest-floor-r27.mjs':floor((d/'compatibility-forest-floor-r24.mjs').read_text()).encode()}
