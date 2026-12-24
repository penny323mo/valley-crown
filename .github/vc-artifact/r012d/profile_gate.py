"""Exact reviewed three-scene complete profile, no tolerance or mixed profiles."""
import hashlib,json,struct
from pathlib import Path
from scene_fields import expand,canonical
H=lambda b:hashlib.sha256(b).hexdigest()
row=lambda b:{'bytes':len(b),'sha256':H(b)}
Q=Path(__file__).with_name('exact-profile.json').read_bytes()
assert H(Q)=='45428fb5fe1a5e92a81cd420330996371bfe69ead613610c5c058a0c944f32fd'
PROFILE=json.loads(Q)
assert PROFILE['publication'] is False and PROFILE['strict_prior_failure_retained'] is True
def classify_exact_profile(entries,P):
 assert PROFILE['source_commit']==P['source_commit'] and PROFILE['source_tree']==P['source_tree'] and PROFILE['prior_pack']==P['prior_pack']
 records=PROFILE['three_scene_rows'];assert len(records)==3
 assert set(records)<=set(P['canonical_scenes'])
 old={k:v['canonical'] for k,v in P['canonical_scenes'].items()}
 newer=old|{k:v['actual_canonical'] for k,v in records.items()}
 assert all(v['old_canonical']==old[k] for k,v in records.items())
 assert sum(len(v['exact_angle_changes']) for v in records.values())==5
 # Exact entire canonical record, not a numeric tolerance. Only the
 # known complete prior or known complete diagnostic profile is allowed.
 parsed={k:canonical(expand(entries[k])[0])[0] for k in old}
 seen={k:row(v) for k,v in parsed.items()}
 if seen==old:return 'prior_exact',{}
 assert seen==newer,('unknown or mixed canonical scene profile',[k for k in seen if seen[k] not in (old[k],newer[k])])
 # Additional exact reversal proof: restoring ONLY observed literal
 # words to the prior value recomputes the original pinned canonical hash.
 for k,v in records.items():
  actual=parsed[k];restored=bytearray(actual)
  for r in v['exact_angle_changes']:
   offset=r['offset'];before=r['old_word'];after=r['new_word']
   assert struct.unpack_from('<H',actual,offset)[0]==after
   assert r['channel']=='compressed normal/tangent axis-angle W'
   key=actual.rfind(b'vertex_data\0',0,offset);start=key+20
   typ,size=struct.unpack_from('<II',actual,key+12)
   countkey=actual.find(b'vertex_count\0',start);n=struct.unpack_from('<I',actual,countkey+17)[0]
   fmtkey=actual.rfind(b'format\0',0,key);fmt=struct.unpack_from('<Q',actual,fmtkey+11)[0]
   assert fmt==r['format'] and fmt&0x20000000 and fmt&7==7 and typ==31 and size==12*n and n==r['vertex_count'] and offset-start==r['vertex']*8+6
   assert abs(before-after)==1 and (before>32767)==(after>32767)
   struct.pack_into('<H',restored,offset,before)
  assert row(restored)==old[k]
 return 'exact_observed_ci_five_angle_words',{k:v['actual_canonical'] for k,v in records.items()}
