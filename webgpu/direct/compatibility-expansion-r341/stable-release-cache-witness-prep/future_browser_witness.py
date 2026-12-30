"""Source-only future controlled synthetic A→B→B witness. NOT run this hour."""
from pathlib import Path
import argparse, hashlib, json, os, subprocess, threading
from serve_fixture import FixtureOrigin, switch_to_b

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('fresh_run_dir',type=Path)
    ap.add_argument('--chromium',type=Path,default=Path('/tmp/chromium'))
    ap.add_argument('--authorize-private-synthetic-browser',action='store_true')
    args=ap.parse_args()
    if not args.authorize_private_synthetic_browser:
        raise SystemExit('HOLD: require separate explicit approval for future private browser run')
    root=Path(__file__).resolve().parent
    out=args.fresh_run_dir.resolve()
    if out.exists() or not args.chromium.is_file():
        raise SystemExit('HOLD: need fresh run directory and existing Chromium (no installation)')
    subprocess.run(['node',str(root/'fixture.mjs'),str(out)],check=True)
    from playwright.sync_api import sync_playwright
    expected=json.loads((out/'control/expected.json').read_text())
    events=[]
    receipt={'schema':'vc-r341-controlled-synthetic-browser-witness/1','synthetic_only':True,
             'actual_game':False,'actual_phone':False,'actual_home_screen':False,'actual_public':False,
             'actual_browser_cache_qualified':False,'source_sha256':digest(Path(__file__)),
             'launches':[],'status':'HOLD'}
    origin=FixtureOrigin(out)
    t=threading.Thread(target=origin.serve_forever,daemon=True)
    t.start()
    try:
        env={k:v for k,v in os.environ.items() if k.lower() not in ('http_proxy','https_proxy','all_proxy','no_proxy')}
        # Never route/intercept requests (Playwright routing disables HTTP cache).
        # Keep one fresh persistent context for all three navigations, no cache
        # clearing, no cache-bypass flags, no hard reload, no devtools session.
        with sync_playwright() as pw:
            context=pw.chromium.launch_persistent_context(str(out/'profile'),executable_path=str(args.chromium),
                headless=True,env=env, service_workers='block',
                args=['--no-sandbox','--no-proxy-server','--disable-dev-shm-usage'],
                viewport={'width':900,'height':500},timeout=60000)
            try:
                page=context.pages[0] if context.pages else context.new_page()
                stable=origin.stable_url
                receipt['actual_stable_start_url']=stable
                for step,version in enumerate(('A','B','B')):
                    if step==1:
                        switch_to_b(out)
                    f=expected[version]
                    from_event=len(origin.snapshot())
                    expected_url=stable.rsplit('/',1)[0]+'/'+f['releasePath']+f['entry']
                    page.goto(stable,wait_until='commit',timeout=20000)
                    page.wait_for_url(expected_url,wait_until='load',timeout=20000)
                    page.wait_for_function("window.VCSyntheticReleaseWitness && document.querySelector('#synthetic-status').dataset.verified==='true'",timeout=20000)
                    w=page.evaluate('window.VCSyntheticReleaseWitness')
                    label=page.locator('#synthetic-status').inner_text()
                    ev=origin.snapshot()[from_event:]
                    pointers=[x for x in ev if x['kind']=='pointer']
                    chunk_events=[x for x in ev if x['kind']=='chunk']
                    timings=w['transfers']
                    assert page.url==expected_url
                    assert w['version']==f['version'] and w['manifestSha']==f['manifestSha'] and w['packSha']==f['packSha'] and w['packBytes']==f['packBytes']
                    assert f['version'] in label and f['packSha'] in label and 'NOT GAMEPLAY' in label
                    assert len(pointers)==1 and pointers[0]['status']==200 and pointers[0]['query'].startswith('v=')
                    # One actual exact chunk URL, real resource timing and actual server observations.
                    assert len(timings)==1 and timings[0]['name']==stable.rsplit('/',1)[0]+'/'+f['chunkPath']
                    assert timings[0]['decodedBodySize']==f['packBytes']
                    served=sum(x['bodyBytesServed'] for x in chunk_events)
                    row={'step':step,'startUrl':stable,'actualEntry':page.url,'visibleLabel':label,
                         'immutable':w,'pointer':pointers[0],'actualChunkRequests':chunk_events,
                         'actualChunkBodyBytesServed':served}
                    receipt['launches'].append(row)
                    if step<2:
                        assert len(chunk_events)==1 and served==f['packBytes'] and timings[0]['transferSize']>0
                    else:
                        # Strict reuse criterion; report HOLD if actual browser
                        # transfers the body again even if version selection works.
                        assert len(chunk_events)==0 and served==0 and timings[0]['transferSize']==0
                assert len({r['pointer']['query'] for r in receipt['launches']})==3
                receipt['actual_browser_cache_qualified']=True
                receipt['status']='PASS'
            finally:
                context.close()
    except Exception as e:
        receipt['failure']=str(e)
    finally:
        origin.shutdown();origin.server_close();t.join(timeout=3)
        receipt['server_events']=origin.snapshot()
        (out/'browser-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))
    return 0 if receipt['status']=='PASS' else 1
if __name__=='__main__':
    raise SystemExit(main())
