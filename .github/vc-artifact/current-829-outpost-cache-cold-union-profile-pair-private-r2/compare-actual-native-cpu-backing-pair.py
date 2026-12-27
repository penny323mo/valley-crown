from pathlib import Path
import json,hashlib,sys,statistics,math
R=Path(sys.argv[1]);M=Path(sys.argv[2]);H=lambda b:hashlib.sha256(b).hexdigest()
def load(p):b=p.read_bytes();return b,json.loads(b)
def arm(name):
 mr,m=load(M/name/'manifest.json');rr,r=load(R/name/'actual/receipt.json')
 assert m['actual_native_cpu_backing_arm']==name and m['schema']=='vc-private-829-native-cpu-outpost-cache-cold-union-same-pack-profile-pair/1' and r['schema']=='vc-current-exact-static-829-native-cpu-outpost-cache-cold-union-same-pack-profile-actual/1' and r['manifest_sha256']==H(mr) and r['pck_sha256']==m['files']['index.pck']['sha256']
 assert r['complete'] and not r['errors'] and not r['actualUnexpectedSafeHoldMarkers'] and not r['public'] and r['viewport']==[844,390] and r['actualNativeCpuBackingHostFlag']=='vc-current-native-cpu-terrain-backing/1' and r['actualNativeOutpostCacheHostFlag']==('vc-current-native-outpost-support-cpu-cache/1' if name=='candidate' else None)
 p=r['actualStageProfile'];assert p['complete'] and p['actualNoStorageMutation'] and p['actualNoPaidAction'] and p['moving']['actualOneNativeMove']['actualTrustedNativeTapOnce'] and p['moving']['actualArrival']['cell']==p['moving']['actualOneNativeMove']['plan']['cell']
 def phase(which):
  y=p[which];f=y['stage']['file'];raw,z=load(R/name/'actual'/f['file']);assert H(raw)==f['sha256'] and len(raw)==f['bytes'] and z['before']==y['before'] and z['after']==y['after']
  ring=z['actualStageRingCoverage'];rb,rring=load(R/name/'actual'/('actual-'+which+'-stage-ring-boundary.json'));assert ring==rring and ring['actualSchema']=='vc-private-source-stage-wall-clock-profile/1' and ring['actualInstrumentationOverheadIncluded'] and ring['actualFifoCompletionOrder'] and ring['actualFullMeasuredWindowRetained'] and ring['windowStart']==y['before']['browserClock'] and ring['windowEnd']==y['after']['browserClock'] and ring['observedReadClock']>=ring['windowEnd'] and (ring['actualDropped']==0 or ring['actualOldestRetainedEnd']<=ring['windowStart'])
  fg=z['actualForegroundFrameGapWindow'];assert fg['schema']=='vc-actual-foreground-raf-wall-gaps/1' and fg['completeWindow'] and fg['actualCallbackWallClock'] and fg['notCappedSimulationDelta'] and fg['windowStart']==y['before']['browserClock'] and fg['windowEnd']==y['after']['browserClock']
  gaps=sorted(q['gapMs'] for q in fg['rows']);assert gaps and len(gaps)==y['stage']['actualForegroundFrameGapSummary']['sampleCount'] and all(q['visibility']=='visible' and q['start']>=fg['windowStart'] and q['end']<=fg['windowEnd'] and abs(q['gapMs']-(q['end']-q['start']))<1e-6 for q in fg['rows'])
  a,b=y['before']['actualGLGetterObservation'],y['after']['actualGLGetterObservation'];assert a['schema']==b['schema']=='vc-actual-webgl-getter-shape-counts/1' and a['dropped']==b['dropped']==0
  key=lambda x:json.dumps([x['name'],x['identity'],x['argsShape']],sort_keys=True,separators=(',',':'))
  prior={key(x):x for x in a['rows']};delta=[]
  for x in b['rows']:
   q=prior.get(key(x),{'calls':0,'wallMs':0,'throws':0});c=x['calls']-q['calls'];t=x['wallMs']-q['wallMs'];e=x['throws']-q['throws'];assert c>=0 and t>=0 and e>=0
   if c:delta.append({'name':x['name'],'identity':x['identity'],'argsShape':x['argsShape'],'calls':c,'wallMs':t,'throws':e})
  assert delta==z['actualGLGetterDelta']['rows']==y['stage']['actualGLGetterDelta']['rows']
  by={};ticks=y['after']['tick']-y['before']['tick'];wall=y['after']['browserClock']-y['before']['browserClock'];assert ticks>0 and wall>0
  for x in delta:
   q=by.setdefault(x['name'],{'calls':0,'wallMs':0,'throws':0});q['calls']+=x['calls'];q['wallMs']+=x['wallMs'];q['throws']+=x['throws']
  for q in by.values():q.update(callsPerNativeTick=q['calls']/ticks,wallMsPerNativeTick=q['wallMs']/ticks,callsPerSecond=q['calls']/(wall/1000))
  c=y['cpu'];cb,cp=load(R/name/'actual'/c['file']);assert H(cb)==c['sha256'] and len(cb)==c['bytes'] and cp['samples']
  nodes={n['id']:n for n in cp['nodes']};self_getters={}
  assert len(cp['samples'])==len(cp['timeDeltas'])
  for k,dt in zip(cp['samples'],cp['timeDeltas']):
   f0=nodes[k]['callFrame']['functionName']
   if f0 in ('getBufferSubData','readPixels','getParameter'):self_getters[f0]=self_getters.get(f0,0)+dt/1000
  return {'actualForegroundSampleCount':len(gaps),'medianWallGapMs':statistics.median(gaps),'p99WallGapMs':gaps[math.ceil(len(gaps)*.99)-1],'worstWallGapMs':gaps[-1],'nativeTicks':ticks,'actualIntervalWallMs':wall,'actualGLMethods':by,'actualGLGetterCpuSelfSampledMs':self_getters,'actualCpuSampleCount':len(cp['samples']),'actualFullStageRingWindowRetained':True,'actualStageRingBoundarySha256':H(rb),'actualPriorRingDroppedCount':ring['actualDropped'],'rawStageRowsSha256':H(raw),'rawCpuProfileSha256':H(cb),'actualNoGPUFrameTimeClaim':True}
 return m,r,p,{'stable':phase('stable'),'moving':phase('moving'),'actualReceiptSha256':H(rr)}
ma,ra,a,sa=arm('baseline');mb,rb,b,sb=arm('candidate')
assert ma['files']['index.pck']==mb['files']['index.pck'] and {k for k in ma['files'] if ma['files'][k]!=mb['files'][k]}=={'vc-launch.js'}
movea=a['moving']['actualOneNativeMove'];moveb=b['moving']['actualOneNativeMove']
assert a['stable']['before']['own']['id']==b['stable']['before']['own']['id'] and a['stable']['before']['own']['cell']==b['stable']['before']['own']['cell'] and movea['plan']['cell']==moveb['plan']['cell'] and a['moving']['actualArrival']['cell']==b['moving']['actualArrival']['cell']
for phase in ('stable','moving'):
 for pos in ('before','after'):assert a[phase][pos]['view']==b[phase][pos]['view'],(phase,pos)
witness=[]
for key in ('actualInitialWireWitness','actualFinalWireWitness'):
 x,y=a[key],b[key];assert x['actualMatchingNativeDisplayed'] and y['actualMatchingNativeDisplayed'] and x['view']==y['view'] and x['own']['id']==y['own']['id'] and x['own']['cell']==y['own']['cell']
 same_tick=x['tick']==y['tick'];same_fields=x['fields']==y['fields']
 if same_tick:assert same_fields,'same actual native tick/view wire mismatch'
 witness.append({'stage':key,'baselineTick':x['tick'],'candidateTick':y['tick'],'sameActualTick':same_tick,'sameNineWireDigests':same_fields,'actualCrossArmWireParityAdmittedOnlyAtMatchedTick':same_tick and same_fields,'sameNativeCameraView':True,'sameActorCell':True,'sameBank':x['bank']==y['bank'],'baselineFields':x['fields'],'candidateFields':y['fields']})
assert all('readPixels' not in arm[phase]['actualGLMethods'] for arm in [sa,sb] for phase in ['stable','moving'])
assert len(a['actualInitialWireWitness']['fields'])==len(b['actualInitialWireWitness']['fields'])==len(a['actualFinalWireWitness']['fields'])==len(b['actualFinalWireWitness']['fields'])==9
before=sa['moving']['actualGLMethods'].get('getBufferSubData',{'calls':0,'callsPerNativeTick':0})
after=sb['moving']['actualGLMethods'].get('getBufferSubData',{'calls':0,'callsPerNativeTick':0})
out={'schema':'vc-current-actual-native-outpost-cache-cold-union-same-pack-foreground-profile-pair/1','actualCpuBackingEnabledBothArms':True,'actualPriorNativeReadPixelsRemainZeroBothArms':True,'actualOutpostCacheRawMovingBufferCalls':{'baseline':before,'candidate':after,'actualPerNativeTickReductionMeasured':before['callsPerNativeTick']>after['callsPerNativeTick']},'actualNoUniversalSpeedClaim':True,'actualOnlyArmFileChanged':'vc-launch.js','actualSameOfficialPck':ma['files']['index.pck'],'actualSameCameraViewportRawMoveOriginAndDestination':True,'actualIndependentNaturalTickSchedules':True,'actualMatchedWireEvidence':witness,'baseline':sa,'candidate':sb,'actualWholeModelAcrossDifferentTicksNotClaimed':True,'actualNoPaidNoStorageInThisScope':True,'actualNoIPhoneOrGPUFrameTimeClaim':True,'public':False}
raw=(json.dumps(out,indent=2,sort_keys=True)+'\n').encode();(R/'actual-cpu-backing-paired-profile.json').write_bytes(raw);print(json.dumps({'actual_pair_receipt_sha256':H(raw),'baseline_tail':sa,'candidate_tail':sb},sort_keys=True))
