"""Future local private witness server. No binary copies, no public exposure.
Only launched explicitly by a later browser witness; no network publication."""
from pathlib import Path
from http.server import HTTPServer,BaseHTTPRequestHandler
import argparse,hashlib,json,mimetypes,re,urllib.parse
from generate import sha,pin,safe,need
CHUNK=8*1024*1024
def verify_routes(dry,source_sha,original_stage):
 dry=dry.resolve();S=original_stage.resolve();O=dry/'overlay'
 need(sha(dry/'source-receipt.json')==source_sha,'explicit exact dry source receipt')
 r=json.loads((dry/'source-receipt.json').read_text());need(r['schema']=='vc-r103-source-only-native-multipart-package/1' and r['actual_pack_chunks_written'] is False and r['actual_wasm_chunks_written'] is False and r['actual_runtime'] is False and r['public'] is False,'exact dry private source status')
 need(sha(S/'stage-receipt.json')==r['source_stage_sha256'],'exact original stage receipt')
 actual={p.relative_to(O).as_posix() for p in O.rglob('*') if p.is_file()};need(actual==set(r['files']),'exact source overlay closure')
 route={};parts={}
 for base,rows in ((O,r['files']),(S,r['original_companions'])):
  for n,v in rows.items():
   need(safe(n) and n not in route and n not in parts,'unique physical route')
   p=base/n;need(not p.is_symlink() and p.resolve().is_relative_to(base.resolve()) and pin(p)==v and v['bytes']<100*1024*1024,'exact physical file '+n)
   route[n]=(p,v)
 mf=json.loads((O/r['immutable_manifest']).read_text())
 for kind,artifact,manifest in [('pck',r['original_pack'],mf['multipart'])]:
  f=O/manifest['path'];need(pin(f)=={k:manifest[k] for k in ('bytes','sha256')},'exact chunk manifest')
  a=json.loads(f.read_text());p=S/artifact['path'];need(pin(p)=={k:artifact[k] for k in ('bytes','sha256')} and a['artifact']==artifact and a['kind']==kind and a['schema']=='vc-r103-immutable-native-multipart/1','exact whole original local artifact')
  need(a['chunk_bytes']==CHUNK and a['chunk_count']==len(a['chunks']),'bounded chunk manifest')
  offset=0;aggregate=hashlib.sha256()
  with p.open('rb') as src:
   for i,row in enumerate(a['chunks']):
    expected=f'parts/{kind}/{artifact["sha256"]}/part-{i:04d}-{row["sha256"]}.bin'
    need(row['path']==expected and row['index']==i and row['offset']==offset and row['bytes']==min(CHUNK,artifact['bytes']-offset) and 0<row['bytes']<=CHUNK and expected not in route and expected not in parts,'exact chunk range/path')
    b=src.read(row['bytes']);need(len(b)==row['bytes'] and hashlib.sha256(b).hexdigest()==row['sha256'],'actual original local chunk SHA')
    aggregate.update(b);offset+=len(b);parts[expected]=(p,row)
   need(src.read(1)==b'' and offset==artifact['bytes'] and aggregate.hexdigest()==artifact['sha256'],'actual whole local source read')
  need(artifact['path'] not in route and artifact['path'] not in parts,'no physical full artifact route')
 return route,parts,r
def create_server(dry,source_sha,original_stage,port=0):
 route,parts,r=verify_routes(dry,source_sha,original_stage)
 telemetry=[]
 class Handler(BaseHTTPRequestHandler):
  protocol_version='HTTP/1.1'
  def log_message(self,*_):pass
  def answer(self,status,data,content_type,cache):
   self.send_response(status);self.send_header('Content-Type',content_type);self.send_header('Content-Length',str(len(data)));self.send_header('Cache-Control',cache);self.send_header('X-Content-Type-Options','nosniff');self.send_header('Connection','close');self.close_connection=True;self.end_headers()
   if self.command!='HEAD':
    try:self.wfile.write(data)
    except (BrokenPipeError,ConnectionResetError):
     telemetry.append({'method':self.command,'path':self.path,'status':status,'body_bytes':None,'client_disconnected':True});return
   telemetry.append({'method':self.command,'path':self.path,'status':status,'body_bytes':len(data) if self.command!='HEAD' else 0})
  def do_HEAD(self):self.do_GET()
  def do_GET(self):
   u=urllib.parse.urlsplit(self.path);n=u.path.removeprefix('/') or 'index.html'
   if not safe(n) or u.path not in ('/','/'+n) or u.fragment or u.scheme or u.netloc:
    self.answer(404,b'not admitted','text/plain','no-store');return
   # Stable pointer nonce and immutable entry launch flag only.
   if u.query and not (n=='latest-native.json' and re.fullmatch(r'fresh=[A-Za-z0-9-]+',u.query) or n==r['entry'] and u.query=='from-latest=1'):
    self.answer(404,b'query not admitted','text/plain','no-store');return
   if n in parts:
    p,row=parts[n]
    with p.open('rb') as f:f.seek(row['offset']);b=f.read(row['bytes'])
    if len(b)!=row['bytes'] or hashlib.sha256(b).hexdigest()!=row['sha256']:
     self.answer(409,b'exact virtual chunk source changed','text/plain','no-store');return
    self.answer(200,b,'application/octet-stream','public,max-age=31536000,immutable');return
   if n in route:
    p,v=route[n]
    typ='text/javascript' if n.endswith(('.js','.mjs')) else 'application/wasm' if n.endswith('.wasm') else mimetypes.guess_type(n)[0] or 'application/octet-stream'
    cache='no-store' if n in ('index.html','latest-native.json') else 'public,max-age=31536000,immutable'
    # Exact same local open descriptor; hash in bounded blocks then seek,
    # official WASM companion is not loaded whole into server memory.
    with p.open('rb') as f:
     h=hashlib.sha256();size=0
     while (block:=f.read(256*1024)):h.update(block);size+=len(block)
     if size!=v['bytes'] or h.hexdigest()!=v['sha256']:
      self.answer(409,b'exact file bytes changed','text/plain','no-store');return
     f.seek(0);self.send_response(200);self.send_header('Content-Type',typ);self.send_header('Content-Length',str(size));self.send_header('Cache-Control',cache);self.send_header('X-Content-Type-Options','nosniff');self.send_header('Connection','close');self.close_connection=True;self.end_headers()
     sent=0
     if self.command!='HEAD':
      try:
       while (block:=f.read(256*1024)):self.wfile.write(block);sent+=len(block)
      except (BrokenPipeError,ConnectionResetError):
       telemetry.append({'method':self.command,'path':self.path,'status':200,'body_bytes':None,'client_disconnected':True});return
     telemetry.append({'method':self.command,'path':self.path,'status':200,'body_bytes':sent})
    return
   self.answer(404,b'not admitted','text/plain','no-store')
 # Single handler bounds virtual PCK range reads <=8MiB; unchanged WASM
 # is a normal physical companion file, streamed from local storage.
 server=HTTPServer(('127.0.0.1',port),Handler)
 return server,telemetry,r
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dry',type=Path,required=True);p.add_argument('--source-sha',required=True);p.add_argument('--original-stage',type=Path,required=True);p.add_argument('--port',type=int,default=0);p.add_argument('--actual-private-serve',action='store_true');a=p.parse_args()
 need(a.actual_private_serve,'Explicit future private serve required')
 server,events,r=create_server(a.dry,a.source_sha,a.original_stage,a.port);print(json.dumps({'bind':'127.0.0.1','port':server.server_port,'entry':r['entry'],'actual_browser_run':False,'binary_chunks_written':False}),flush=True)
 try:server.serve_forever()
 finally:server.server_close();print(json.dumps({'actual_virtual_requests':events}),flush=True)
if __name__=='__main__':main()
