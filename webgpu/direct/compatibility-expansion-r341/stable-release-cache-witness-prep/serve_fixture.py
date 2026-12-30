"""Future local fixture HTTP origin; no network operation on import."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import json
import threading

class FixtureOrigin(ThreadingHTTPServer):
    def __init__(self, run_dir):
        self.run_dir=Path(run_dir).resolve()
        self.site=self.run_dir/'site'
        self.events=[]
        self.event_lock=threading.Lock()
        super().__init__(('127.0.0.1', 0), Handler)
        self.daemon_threads=True

    def snapshot(self):
        with self.event_lock:
            return list(self.events)

    def record(self, event):
        with self.event_lock:
            self.events.append(event)

    @property
    def stable_url(self):
        return f'http://127.0.0.1:{self.server_port}/index.html'

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def do_GET(self):
        u=urlsplit(self.path)
        p=u.path
        kind='other'
        source=None
        cache='no-store'
        if p=='/latest.json':
            kind='pointer'
            source=self.server.run_dir/'control/current.json'
            content='application/json'
        elif p.startswith('/packs/sha256/') and len(p.split('/'))==4:
            import re
            if re.fullmatch(r'/packs/sha256/[0-9a-f]{64}\.bin',p) and not u.query:
                kind='chunk'
                source=self.server.site/p.lstrip('/')
                cache='public, max-age=31536000, immutable'
                content='application/octet-stream'
        elif p in ('/index.html','/latest.mjs'):
            kind='stable'
            source=self.server.site/p.lstrip('/')
            cache='public, max-age=300'
            content='text/html; charset=utf-8' if p.endswith('.html') else 'text/javascript; charset=utf-8'
        else:
            import re
            if re.fullmatch(r'/releases/[0-9a-f]{64}/(native-only-manifest\.json|frontier-four-r[0-9]+-native-playable-private\.html|runtime/synthetic-boot\.mjs)', p) and not u.query:
                kind='release'
                source=self.server.site/p.lstrip('/')
                cache='public, max-age=31536000, immutable'
                content='application/json' if p.endswith('.json') else ('text/html; charset=utf-8' if p.endswith('.html') else 'text/javascript; charset=utf-8')
        if source is None or not source.is_file():
            self.send_error(404)
            self.server.record({'path':p,'query':u.query,'kind':kind,'status':404,'bodyBytesServed':0})
            return
        if source.resolve()!=source or not source.is_relative_to(self.server.run_dir):
            self.send_error(404)
            return
        body=source.read_bytes()
        # Synthetic fixtures only; do not accidentally host large actual assets.
        if len(body)>32768:
            self.send_error(413)
            return
        self.send_response(200)
        self.send_header('Content-Type',content)
        self.send_header('Cache-Control',cache)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('X-Content-Type-Options','nosniff')
        self.end_headers()
        served=0
        try:
            self.wfile.write(body)
            self.wfile.flush()
            served=len(body)
        finally:
            self.server.record({'path':p,'query':u.query,'kind':kind,'status':200,'bodyBytesServed':served,
                'responseCacheControl':cache,
                'requestCacheControl':self.headers.get('Cache-Control',''),
                'requestPragma':self.headers.get('Pragma','')})

def switch_to_b(run_dir):
    """Atomic local pointer update; not a web endpoint or public operation."""
    control=Path(run_dir).resolve()/'control'
    target=control/'current.json'
    a=(control/'pointer-A.json').read_bytes()
    b=(control/'pointer-B.json').read_bytes()
    if target.read_bytes()!=a:
        raise RuntimeError('exact previous A pointer required')
    tmp=control/'current.next'
    with tmp.open('xb') as f:
        f.write(b)
    tmp.replace(target)
    if target.read_bytes()!=b:
        raise RuntimeError('exact B pointer update held')
