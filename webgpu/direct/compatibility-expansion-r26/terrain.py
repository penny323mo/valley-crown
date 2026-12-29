"""R26 landscape art direction: coherent sward drifts + earth road shoulder + warmer ash/pine mist.
All new treatment is appearance-only and uses the R25 native/current gates.
No geometry is moved except bounded decorative tufts; no new mesh batches or texture samples.
"""
from pathlib import Path
def once(s,a,b):
    n=s.count(a)
    if n!=1:raise ValueError('R26 terrain anchor '+repr(a[:100])+' count='+str(n))
    return s.replace(a,b,1)

def transform_scene(s):
    s=once(s,'./compatibility-terrain-meadow-r23.mjs','./compatibility-terrain-meadow-r26.mjs')
    return once(s,'./compatibility-r17-atmosphere-incremental.mjs','./compatibility-r26-atmosphere-incremental.mjs')

def transform_terrain(s):
    # Distinct, contiguous natural palettes with the exact existing native-channel weights.
    s=once(s,'const moss=color(new T.Color().setRGB(.225,.382,.218,T.SRGBColorSpace));',
      'const moss=color(new T.Color().setRGB(.175,.344,.205,T.SRGBColorSpace));')
    s=once(s,'const graze=color(new T.Color().setRGB(.319,.453,.247,T.SRGBColorSpace));',
      'const graze=color(new T.Color().setRGB(.365,.465,.255,T.SRGBColorSpace));')
    s=once(s,'const straw=color(new T.Color().setRGB(.532,.513,.326,T.SRGBColorSpace));',
      'const straw=color(new T.Color().setRGB(.571,.505,.300,T.SRGBColorSpace));')
    s=once(s,'pasture=mix(pasture,photoHue,.48);','''// Integrate broad low-varying greens and sunburnt banks instead
  // of uniform pin-prick texture. Same photos and native wet/fallow map.
  const basin=smoothstep(.27,.74,broadWet.mul(.76).add(midWet.mul(.24))).mul(float(.42).add(nativeWetPalette(D.b).mul(.58)));
  const dryCrest=smoothstep(.25,.77,float(1).sub(broadWet.mul(.78).add(midWet.mul(.22)))).mul(float(.49).add(D.a.mul(.51))).mul(float(1).sub(basin.mul(.69)));
  pasture=mix(pasture,color(new T.Color().setRGB(.22,.365,.207,T.SRGBColorSpace)),basin.mul(.48));
  pasture=mix(pasture,color(new T.Color().setRGB(.56,.497,.302,T.SRGBColorSpace)),dryCrest.mul(.54));
  pasture=mix(pasture,photoHue,.32);'''.replace('nativeWetPalette(D.b)','smoothstep(.20,.68,D.b)'))
    # No extra texture lookup; image-driven material variation remains restrained at camera height.
    s=once(s,'pasture=pasture.mul(float(1).add(grain.mul(.49)).add(clumpDetail.mul(.92)).add(fineDetail.mul(.25)));',
      'pasture=pasture.mul(float(1).add(grain.mul(.42)).add(clumpDetail.mul(.78)).add(fineDetail.mul(.18)));')
    # blend worn grass into genuine paved track shoulder; retain existing wheel valleys.
    s=once(s,'tone=r20Road.tone;',
      '''tone=r20Road.tone;
 // R26 gradual scuff and lodged grass along the measured cart-way edge.
 // The native reserved/valid verge is the only additional blend support.
 const livingShoulder=sideCov.mul(reserved).mul(valid).mul(float(1).sub(bedCore)).mul(float(1).sub(wheelCov.max(rutCov)));
 const vergeLoam=mix(field.mul(vec3(1.03,.96,.81)),mix(wornCenter,phTrack.mul(vec3(.84,.78,.65)),.42),smoothstep(.12,.39,shoulderLum));
 tone=mix(tone,vergeLoam,livingShoulder.mul(.77));''')
    return once(s,'actualR25CurvedCrossRidgeMaterialRelief:true,','actualR26CoherentBasinAndDryCrestPalette:true,actualR26SamePhotosAndNativePaintGate:true,actualR26MeasuredLivingShoulderBlend:true,actualR25CurvedCrossRidgeMaterialRelief:true,')

def tufts(s):
    # Same five batches/caps and same native per-cell admission and adaptive exact bounds.
    a=s.index(' const a=.5+.5*Math.sin(cx*.25+Math.sin(cz*.16)*1.7)')
    b=s.index('\n}',a)
    s=s[:a]+''' // Coherent metre-scale irregular swathes, with sparse lawn gaps.
 const a=.5+.5*Math.sin(cx*.185+Math.sin(cz*.155)*1.9)*Math.cos(cz*.195+Math.sin(cx*.11)*1.72);
 const b=.5+.5*Math.sin(cx*.39+cz*.24+Math.sin(cz*.28)*1.30);
 const patch=.76*a+.24*b;
 const coverage=Math.max(0,Math.min(1,(patch-.28)/.55));
 const chance=.018+.085*wet+.88*Math.pow(coverage,2.05);
 const dryness=fallow*.77+(1-wet)*.23+(.5-patch)*.11;
 return {patch,chance,family:dryness>.74?'dry-seedhead':'living-green'};
'''+s[b:]
    # More organic low/wide grass silhouette instead of uniformly tall separate dots.
    s=once(s,'0x324528,0x5c853d,0x91aa66,0xb9a76b,0x967849,0xd3bf87,0x77705d,0xa49b86,0xd4c68e,0xc0a263',
      '0x2b4028,0x527735,0x7e9858,0xa3955b,0x887248,0xb8a36e,0x6a6959,0x998f7c,0xc4b77e,0xb99b5e')
    s=once(s,'scale=.76+rnd(h^0xff1234aa)*.55,yaw=','scale=.76+rnd(h^0xff1234aa)*.62+c.patch*.16,yaw=')
    s=once(s,'new T.Vector3(scale,scale*(.62+.35*c.lush+.50*c.patch+.19*rnd(h^0xf0f2a917)),scale)',
      'new T.Vector3(scale,scale*(.47+.29*c.lush+.43*c.patch+.20*rnd(h^0xf0f2a917)),scale)')
    return once(s,'actualR23CoherentNativeCurrentMeadowDrifts:true,','actualR26BroadLowSwardDrifts:true,actualR26ReducedScatteredSeedheads:true,actualR26SameDrawBatchAndCellBounds:true,actualR23CoherentNativeCurrentMeadowDrifts:true,')

def atmosphere(s):
    # Never change fog opacity/mask/drivers; only the aesthetic palette and tonal composition.
    s=once(s,'const dark=color(new T.Color(0x19292e)),storm=color(new T.Color(0x4b5c65)),pale=color(new T.Color(0x81928f));',
      'const dark=color(new T.Color(0x17221f)),storm=color(new T.Color(0x434d45)),pale=color(new T.Color(0x777f6e));')
    s=once(s,'const baseMist=mix(dark,storm,smoothstep(.08,.94,clouds));',
      'const baseMist=mix(dark,storm,smoothstep(.18,.94,clouds));')
    s=once(s,'bank.mul(float(.32).add(billows.mul(.08))).mul(.77)','bank.mul(float(.25).add(billows.mul(.09))).mul(.69)')
    return once(s,'cloudLayers:3,disclosedMaskOnly:true,','cloudLayers:3,actualR26AshPineMistColorOnly:true,actualR26OpacityAndFogRasterUnchanged:true,disclosedMaskOnly:true,')

def overlay(p):
    d=Path(p)/'runtime'
    return {
      'runtime/compatibility-terrain-meadow-r26.mjs':tufts((d/'compatibility-terrain-meadow-r23.mjs').read_text()).encode(),
      'runtime/compatibility-r26-atmosphere-incremental.mjs':atmosphere((d/'compatibility-r17-atmosphere-incremental.mjs').read_text()).encode()
    }
