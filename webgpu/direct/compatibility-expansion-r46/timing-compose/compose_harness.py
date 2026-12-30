#!/usr/bin/env python3
"""Exact R45 harness source → R46 private loopback overlay runner, no browser."""
from pathlib import Path
import hashlib,sys
from compose import edit
HERE=Path(__file__).resolve().parent
R45_RUNNER_SHA='7229b655877df63fb8455e4e1dbeb00ad037e169b31dad32bd5d61f178e160f9'
R45_KEEP_GATE_SHA='924129f379cddfb60897beedea424c977a43d32b1d975836aafaf0d0930ebfcf'
OVERLAY_RECEIPT_SHA='fc3941ae17b958ae398a686d1b7c32b253d0eb3d52ed797c52b509182a49ad10'
src=Path(sys.argv[1] if len(sys.argv)>1 else '/tmp/vc-r45-prep/harness-six')
out=Path(sys.argv[2] if len(sys.argv)>2 else HERE/'smoke_profile.py')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
if sha(src/'smoke_bridge.py')!=R45_RUNNER_SHA or sha(src/'keep_gate.py')!=R45_KEEP_GATE_SHA or sha(HERE/'keep_gate.py')!=R45_KEEP_GATE_SHA:raise ValueError('R45 exact harness/gate mismatch')
if sha(HERE/'overlay-receipt.json')!=OVERLAY_RECEIPT_SHA:raise ValueError('overlay receipt mismatch')
s=(src/'smoke_bridge.py').read_text()
s=edit(s,'"""One R45 browser run: native New + focused genuine compound preview, diagnostic receipts, trusted Close.','"""One R46 private browser run on R45 exact rich keep: native New, preview, one profiled release zoom, trusted Close.')
s=edit(s,'from keep_gate import source_contract, marker, renderer, keep_row, visual_bracket, baseline_compare','from keep_gate import source_contract, marker, renderer, keep_row, visual_bracket, baseline_compare\nfrom overlay_verify import verify_overlay, OverlayHandler')
s=edit(s,'a=p.parse_args()','''p.add_argument("--profile-overlay",type=Path,default=Path(__file__).resolve().parent/"overlay")
p.add_argument("--profile-receipt",type=Path,default=Path(__file__).resolve().parent/"overlay-receipt.json")
a=p.parse_args()
if not a.release_gesture:p.error("R46 profile runner requires explicit --release-gesture; do not opt into live camera")
a.web_dir=a.web_dir.resolve();a.profile_overlay=a.profile_overlay.resolve()
overlay_contract=verify_overlay(a.web_dir,a.profile_overlay,a.profile_receipt,a.stage_receipt)
keep_contract=overlay_contract.pop("keep_source_contract")''')
s=edit(s,"assert (a.web_dir/'frontier-six-r45.html').is_file()\nclass Handler(SimpleHTTPRequestHandler):\n    def end_headers(self):\n        self.send_header(\"Cache-Control\",\"no-store\");super().end_headers()\n    def log_message(self,*_):pass\nserver=ThreadingHTTPServer((\"127.0.0.1\",0),partial(Handler,directory=a.web_dir))",
 '''assert (a.profile_overlay/'frontier-six-r46-profile.html').is_file()
server=ThreadingHTTPServer(("127.0.0.1",0),partial(OverlayHandler,base=a.web_dir,overlay=a.profile_overlay,pins=overlay_contract["overlay_pins"]))''')
s=edit(s,'res={"schema":"vc-r45-native-six-compound-browser-preview/1",','res={"schema":"vc-r46-native-six-timing-profile-browser-preview/1","profile_overlay_contract":overlay_contract,')
s=edit(s,'genuine authored compound on exact current keep mask; desktop Chromium SwiftShader;','genuine authored compound on exact current keep mask plus single bounded diagnostic profile; desktop Chromium SwiftShader;')
s=edit(s,'def one_interaction(page):','''def collect_profile(page):
    # The actual profile is read once before any debug-heavy readback after
    # the trusted gesture, even if CDP fails. Missing/expired is inconclusive.
    if res.get("timing_profile_collection_attempted") or not res.get("timing_profile_arm_admitted"):return
    res["timing_profile_collection_attempted"]=True
    try:
        capture=page.evaluate("""()=>{const p=globalThis.__vcR46TimingProfile;if(!p)return null;p.stop();return {profile:p.read(),samePageTimeOrigin:performance.timeOrigin};}""")
        if not capture:res["timing_profile_collection_failure"]="profile unavailable";return
        res["timing_profile"]=capture["profile"]
        res["timing_profile_same_page_time_origin_ms"]=capture["samePageTimeOrigin"]
    except Exception as exc:res["timing_profile_collection_failure"]=repr(exc)
def one_interaction(page):''')
# compose source is pinned: this exact session anchor only occurs once.
s=edit(s,"    session=page.context.new_cdp_session(page)\n    t=time.monotonic();res['interaction_gesture']['cdp_call_started_ms']=(t-started)*1000",
 '''    session=page.context.new_cdp_session(page)
    # Arm only the telemetry capture; no game command and no debug read.
    # Immediately issue the inherited, planned one trusted release zoom.
    try:res["timing_profile_arm_admitted"]=page.evaluate("()=>globalThis.__vcR46TimingProfile?.arm({durationMs:4000,userTiming:false})===true")
    except Exception as exc:res["timing_profile_arm_error"]=repr(exc)
    t=time.monotonic();res['interaction_gesture']['cdp_call_started_ms']=(t-started)*1000''')
s=edit(s,"        res['interaction_gesture']['cdp_error']=repr(exc)\n        # Collect actual browser input witness",
 '''        res['interaction_gesture']['cdp_error']=repr(exc)
        collect_profile(page)
        # Collect actual browser input witness''')
s=edit(s,"        now=time.monotonic();res['interaction_gesture']['cdp_call_returned_ms']=(now-started)*1000;res['interaction_gesture']['cdp_call_elapsed_ms']=(now-t)*1000;persist()",
 '''        now=time.monotonic();res['interaction_gesture']['cdp_call_returned_ms']=(now-started)*1000;res['interaction_gesture']['cdp_call_elapsed_ms']=(now-t)*1000
        collect_profile(page);persist()''')
s=edit(s,'page.goto(f"{origin}/frontier-six-r45.html"','page.goto(f"{origin}/frontier-six-r46-profile.html"')
s=edit(s,'actual-r45-six-preview-candidate.png','actual-r46-profile-preview-candidate.png')
s=edit(s,'actual-r45-six-keep-court.png','actual-r46-profile-keep-court.png')
s=edit(s,'actual-r45-six-fallback-tevy.png','actual-r46-profile-fallback-tevy.png')
s=edit(s,'    res["keep_source_contract"]=source_contract(a.web_dir,a.stage_receipt);persist()','    res["keep_source_contract"]=keep_contract;persist()')
s=edit(s,'prefix="r45-six-browser-profile-"','prefix="r46-six-browser-profile-"')
# No extra archive capture, retry, commands, native packets, Save, or live toggle.
if out.exists():raise ValueError('refusing to overwrite generated runner')
out.write_text(s)
print(hashlib.sha256(out.read_bytes()).hexdigest(),out)
