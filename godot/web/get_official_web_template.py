#!/usr/bin/env python3
import argparse,hashlib,json,struct,urllib.request,urllib.parse,zipfile,zlib
from pathlib import Path
URL='https://github.com/godotengine/godot-builds/releases/download/4.6.3-stable/Godot_v4.6.3-stable_export_templates.tpz'
HOSTS={'github.com','release-assets.githubusercontent.com','objects.githubusercontent.com'}
N=1255918323;FULL_SHA='3fbe2c0e2dec9d537ab9ec97bcf8da91dcf23357fc51f67092dd068d839290a8'
MEMBER=b'templates/web_nothreads_release.zip';M=9574223;MEMBER_SHA='1446f79dc12f60ce5d244c39fb6628ec298337ca5c4f91a16491feea72aa1bc9'
LIMIT=16*1024*1024;spent=0
def need(x,m):
 if not x:raise RuntimeError(m)
class GuardRedirect(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,req,fp,code,msg,headers,newurl):
  u=urllib.parse.urlsplit(newurl)
  need(u.scheme=='https' and u.hostname in HOSTS and not u.username and not u.password and u.port in (None,443),'HTTPS release redirect')
  return super().redirect_request(req,fp,code,msg,headers,newurl)
open_http=urllib.request.build_opener(GuardRedirect()).open
def get(lo,hi):
 global spent
 n=hi-lo+1;need(0<=lo<=hi<N and spent+n<=LIMIT,'range budget')
 req=urllib.request.Request(URL,headers={'Range':f'bytes={lo}-{hi}','Accept-Encoding':'identity','User-Agent':'VC-Manual-Official-Web-Template'})
 with open_http(req,timeout=15) as r:
  need(r.status==206 and r.headers.get('Content-Range')==f'bytes {lo}-{hi}/{N}','exact 206 required')
  need(r.headers.get('Content-Encoding','identity')=='identity' and r.headers.get('Content-Length')==str(n),'exact range length')
  body=r.read(n+1);need(len(body)==n,'range length mismatch')
 spent+=n;return body
def digest(b):return hashlib.sha256(b).hexdigest()
def range_member():
 tail=get(N-65557,N-1);candidates=[]
 for i in range(len(tail)-22,-1,-1):
  if tail[i:i+4]!=b'PK\x05\x06':continue
  x=struct.unpack_from('<4s4H2LH',tail,i)
  if i+22+x[-1]==len(tail):candidates.append((i,x))
 need(len(candidates)==1,'unique terminal EOCD')
 i,x=candidates[0];_,disk,cd_disk,disk_n,total,cd_size,cd_off,comment=x
 need(disk==cd_disk==0 and disk_n==total and 0<total<65535 and 0<cd_size<=1024*1024 and cd_off+cd_size==N-65557+i,'ordinary single-disk non-ZIP64')
 cd=get(cd_off,cd_off+cd_size-1);rows=[];i=0
 for _ in range(total):
  need(i+46<=len(cd),'central directory truncated')
  y=struct.unpack_from('<4s6H3L5H2L',cd,i)
  sig,_,_,flags,method,_,_,crc,csize,usize,nlen,xlen,clen,dstart,_,ext,off=y
  finish=i+46+nlen+xlen+clen;need(sig==b'PK\x01\x02' and finish<=len(cd),'central record scope')
  name=cd[i+46:i+46+nlen];i=finish
  if name==MEMBER:rows.append((flags,method,crc,csize,usize,dstart,ext,off))
 need(i==len(cd) and len(rows)==1,'unique exact template member')
 flags,method,crc,csize,usize,dstart,ext,off=rows[0]
 need(not flags&1 and method in (0,8) and dstart==0 and usize==M and 0<csize<=LIMIT-65557-1024*1024 and off+30<cd_off and ((ext>>16)&0xf000) in (0,0x8000),'regular member bounds')
 h=get(off,off+29);sig,_,lf,method2,_,_,crc2,cs2,us2,nl,xl=struct.unpack('<4s5H3L2H',h)
 need(sig==b'PK\x03\x04' and lf==flags and method2==method and nl==len(MEMBER) and xl<65536,'local/central identity')
 need(flags&8 or (crc2,cs2,us2)==(crc,csize,usize),'local/central sizes')
 need(get(off+30,off+29+nl)==MEMBER,'exact local path')
 start=off+30+nl+xl;need(start+csize<=cd_off,'compressed data before central directory')
 raw=get(start,start+csize-1)
 if method==0:b=raw
 else:
  dec=zlib.decompressobj(-15);b=dec.decompress(raw,M+1)
  need(dec.eof and not dec.unconsumed_tail and not dec.unused_data,'complete bounded deflate member')
 need(len(b)==M and zlib.crc32(b)&0xffffffff==crc,'member length/CRC')
 return b
def full_member(scratch):
 p=scratch/'Godot_v4.6.3-stable_export_templates.tpz';need(not p.exists(),'fresh archive')
 req=urllib.request.Request(URL,headers={'Accept-Encoding':'identity','User-Agent':'VC-Manual-Official-Web-Template'})
 with open_http(req,timeout=15) as r,p.open('xb') as f:
  need(r.status==200 and r.headers.get('Content-Encoding','identity')=='identity' and r.headers.get('Content-Length')==str(N),'exact full length')
  n=0;h=hashlib.sha256()
  while True:
   chunk=r.read(1024*1024)
   if not chunk:break
   n+=len(chunk);need(n<=N,'archive exceeds known length');h.update(chunk);f.write(chunk)
  need(n==N and h.hexdigest()==FULL_SHA,'official TPZ hash/length')
 with zipfile.ZipFile(p) as z:
  rows=[i for i in z.infolist() if i.filename==MEMBER.decode()]
  need(len(rows)==1 and rows[0].file_size==M and not rows[0].flag_bits&1 and not rows[0].is_dir(),'unique web member')
  with z.open(rows[0]) as f:b=f.read(M+1)
 p.unlink();return b
def main():
 a=argparse.ArgumentParser();a.add_argument('mode',choices=['range','full']);a.add_argument('output',type=Path);a.add_argument('scratch',type=Path);q=a.parse_args()
 need(not q.output.exists() and q.scratch.is_dir(),'fresh output/scratch')
 try:b=range_member() if q.mode=='range' else full_member(q.scratch)
 except Exception as e:
  print('VC_TEMPLATE_HOLD mode='+q.mode+' error='+type(e).__name__,flush=True);raise SystemExit(1)
 need(len(b)==M and digest(b)==MEMBER_SHA,'pinned member hash')
 q.output.parent.mkdir(parents=True,exist_ok=True);q.output.write_bytes(b)
 print('VC_TEMPLATE '+json.dumps({'mode':q.mode,'bytes':M,'sha256':MEMBER_SHA,'full_tpz_verified':q.mode=='full','network_body_bytes':spent if q.mode=='range' else N}))
if __name__=='__main__':main()
