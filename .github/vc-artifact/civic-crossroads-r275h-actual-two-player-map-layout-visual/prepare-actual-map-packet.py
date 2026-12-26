from pathlib import Path
import hashlib,json,zipfile,sys
A=Path(sys.argv[1]);D=Path(sys.argv[2]);D.mkdir(exist_ok=False)
h=lambda b:hashlib.sha256(b).hexdigest()
b=A.read_bytes();assert len(b)==2897436 and h(b)=='32a0dd066c7ab591d21e725587ed322c103bb575187ccbb7720444877b2f70af'
with zipfile.ZipFile(A) as z:
 assert z.testzip() is None and len(z.namelist())==len(set(z.namelist()))
 rb=z.read('actual/receipt.json')
assert h(rb)=='25fbc02b7efa788fe70ca1da3b99a5546ddb5cc6c68fc6b46216cbc7fc35b936'
r=json.loads(rb);rec=r['actualSemanticSnapshots'][-1];s=rec['before']
anchor=rec['actualDomAnchor'];delivery=rec['actualDelivery'];assert anchor['action']=='close_map' and anchor['nativeSequence']==anchor['displayedSequence']==436 and anchor['session']==1 and delivery['ok'] and delivery['trusted'] and delivery['same'] and delivery['current']['sequence']==delivery['current']['shownSequence']==442 and delivery['current']['state']=='map' and delivery['current']['token']==anchor['token']
assert s['session']==1 and s['tick']==133 and s['sequence']==434 and s['hud']['lifecycle_state']=='map' and not s['hud']['selected'] and not s['input_allowed']
assert s['native_viewport_recovery']['actual_model_identity']=='-9223371767697897395'
p=(json.dumps(s,sort_keys=True,separators=(',',':'),ensure_ascii=False)+'\n').encode();assert len(p)==818379 and h(p)=='178ff05e2b858a22c5862235301292adf36e83041286ba1c8d297db2fd709841'
(D/'actual-packet.json').write_bytes(p)
proof={'schema':'vc-r275h-actual-current-native-map-packet-receipt/1','actual_archive_sha256':h(b),'actual_receipt_sha256':h(rb),'actual_packet_sha256':h(p),'actual_native_packet_bytes':len(p),'actual_source_session':1,'actual_source_tick':133,'actual_source_sequence':434,'actual_native_commands':s['hud']['lifecycle_commands'],'actual_no_native_action_in_review':True,'actual_source_count':2,'actual_source_public':False,'public':False};(D/'actual-proof.json').write_bytes((json.dumps(proof,sort_keys=True,indent=2)+'\n').encode())
