"""Independent exact input-frame gate. The old R57 visual gate is unchanged.
For a future live smoke import R58's existing native_gate, trusted, exact_ack
and movement, plus R54 framebuffer_scope (force software only in smoke).
This requires actual R63 source fields; no artificial empty queue or test flag.
"""
def current_input_frame(d,pack,*,native_gate,trusted,framebuffer_scope,geometry,model):
 if not native_gate(d,pack):return False
 h=d['presentation'];r=h.get('renderer') or {};a=h.get('authority') or {};el=(d.get('elements') or {}).get('canvas') or {}
 art=((r.get('actualR41SixArt') or {}).get('ground') or {}).get('actualR46ParallelGround') or {}
 prog=(r.get('diagnostics') or {}).get('progressive') or {}
 if not (h.get('progressiveNativeFirst') is True and h.get('actualThreeInteractiveScope') is True and h.get('nativeCanvasRetained') is True and prog.get('profile')=='vc-r63-progressive-native-first/1' and prog.get('baselineCommitted') is True and prog.get('allArtQualified') is False and prog.get('nativeMutation') is False):return False
 if not (h.get('previewOpen') is True and not h.get('previewFault') and trusted(d,'vc-r46-parallel-preview') and r.get('actualFrame') is True and r.get('backend')=='webgl2' and r.get('actualMapCount')==6 and r.get('actualNativeGeometry')==geometry and r.get('actualNativeModel')==model and r.get('unknownGeometry') is False and r.get('nativeMutation') is False and r.get('nativeDrawLease') is False and r.get('readOnly') is True and r.get('playable') is False and all(r.get(k)==h.get(k) for k in ('session','sequence','tick'))):return False
 if not (r.get('actualKnownCells')==a.get('knownCells') and r.get('actualCurrentCells')==a.get('currentCells') and r.get('actualTerrainTriangles')==a.get('knownCells',-1)*6 and r.get('actualNativeCurrentRoadCells')==a.get('nativeCurrentRoadCells') and r.get('actualNativeKnownBlockedHighlandCells')==a.get('nativeKnownHighlandCells') and r.get('actualNativeCurrentBlockedHighlandCells')==a.get('nativeCurrentHighlandCells') and art.get('knownBlockedHighlandVertices')==a.get('nativeKnownHighlandCells',-1)*7 and art.get('currentBlockedHighlandVertices')==a.get('nativeCurrentHighlandCells',-1)*7 and art.get('currentReservedRoadVertices')==a.get('nativeCurrentRoadCells',-1)*7 and art.get('nativeHeightInvented') is False and art.get('addedGeometry')==0 and art.get('addedDrawCalls')==0 and art.get('addedSamplers')==0):return False
 rows=r.get('rendered')
 if not(isinstance(r.get('actualCamera'),dict) and isinstance(rows,list) and r.get('missing')==[] and any(x.get('key')=='actor:worker:0' and x.get('centerOnScreen') is True and x.get('actualNativePose') is True for x in rows) and any(x.get('id','').startswith('keep:') and x.get('centerOnScreen') is True and (x.get('fullStaticBounds') is True or x.get('fullPaddedTriangleSupport') is True or x.get('fullRigidPieceBounds') is True) for x in rows) and any(x.get('id','').startswith('stock:') and (x.get('stockFit') or {}).get('ok') is True for x in rows)):return False
 f=framebuffer_scope(d)
 return bool(h.get('interaction',{}).get('available') is True and f and f.get('actualSoftwareRenderer') is True and el.get('connected') is True and el.get('hidden') is False and el.get('visibility')=='visible' and el.get('width',0)>0 and el.get('height',0)>0)
