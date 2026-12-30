#!/usr/bin/env python3
"""Future approved run only: distinct Landlock+seccomp, no bwrap/fallback.
The runner calls this as a fresh child, before exec of a pinned native engine.
No shared stage inodes; allow only exact stage and read-only system libraries.
No broad home, original workspace, /tmp, or live slot access.
"""
import ctypes as C, socket, errno, hashlib, os, platform, resource, stat, sys
from pathlib import Path
EXPECTED_ENGINE='f64d4ed19fc9df9440321653fcc80df8c6e365ba7b6de0a29e2cfa9fa71bfeb3'
def need(x,m):
 if not x:raise RuntimeError('HOLD isolation: '+m)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 need(len(sys.argv)>3 and platform.system()=='Linux' and platform.machine()=='x86_64','supported exact Linux x86_64 syscall ABI')
 stage=Path(sys.argv[1]).resolve(strict=True); engine=Path(sys.argv[2]).resolve(strict=True)
 need(stage.name=='vc-r343-minimal-cold-live' and stage.is_dir() and stage.stat().st_uid==os.getuid() and stat.S_IMODE(stage.stat().st_mode)==0o700,'exact own private stage')
 need(sha(engine)==EXPECTED_ENGINE,'exact engine hash')
 need(Path.cwd().resolve()==stage/'project','exact project cwd')
 for k in ('HOME','XDG_DATA_HOME','XDG_CACHE_HOME','XDG_CONFIG_HOME','XDG_RUNTIME_DIR','TMPDIR'):
  p=Path(os.environ[k]).resolve(strict=True);need(stage in p.parents and p.is_dir(),'private env '+k)
 need(Path(os.environ['VC_R343_PRIVATE_CAPTURE']).parent.resolve()==stage/'private','private capture env')
 need(all(not k.startswith(('LD_','GODOT_')) for k in os.environ),'no ambient loader/Godot overrides')
 # Preload the exact system library before restricting paths.
 secpath='/usr/lib/x86_64-linux-gnu/libseccomp.so.2';need(Path(secpath).is_file(),'libseccomp available')
 sec=C.CDLL(secpath,use_errno=True);lib=C.CDLL(None,use_errno=True)
 lib.syscall.restype=C.c_long;lib.prctl.restype=C.c_int
 def system(n,*args):
  r=lib.syscall(C.c_long(n),*args)
  need(r>=0,'syscall '+str(n)+' errno '+str(C.get_errno()));return r
 # Kernel Landlock ABI3 is required (TRUNCATE and REFER handled). No
 # unqualified fallback; supported policy must deny all unlisted path access.
 abi=system(444,C.c_void_p(),C.c_size_t(0),C.c_uint(1));need(abi>=3,'Landlock ABI3 or later required')
 EX,RW,RF,RD,RM_D,RM_F,M_CHAR,M_DIR,M_REG,M_SOCK,M_FIFO,M_BLOCK,M_SYM,REF,TRUNC=(1<<i for i in range(15))
 ALL=(1<<15)-1
 class RuleSet(C.Structure):_fields_=[('handled_access_fs',C.c_uint64)]
 class PathRule(C.Structure):_pack_=1;_fields_=[('allowed_access',C.c_uint64),('parent_fd',C.c_int32)]
 rules=RuleSet(ALL);fd=system(444,C.byref(rules),C.c_size_t(C.sizeof(rules)),C.c_uint(0))
 def allow(path,rights):
  q=Path(path).resolve(strict=True);f=os.open(q,os.O_PATH|os.O_CLOEXEC)
  try:
   rule=PathRule(rights,f);system(445,C.c_int(fd),C.c_int(1),C.byref(rule),C.c_uint(0))
  finally:os.close(f)
 try:
  # Fresh stage only. No executable creation or special file rights.
  allow(stage,RF|RD|RW|RM_D|RM_F|M_DIR|M_REG|REF|TRUNC)
  allow(engine,RF|EX)
  # Existing system libraries/resources read-only; loader executable is
  # specifically whitelisted, not /usr/bin or arbitrary user executables.
  for p in ['/usr/lib','/usr/lib64','/usr/share','/etc/fonts']:
   if Path(p).is_dir():allow(p,RF|RD)
  for p in ['/etc/ld.so.cache','/etc/localtime','/etc/os-release','/etc/nsswitch.conf','/etc/passwd','/etc/group']:
   if Path(p).is_file():allow(p,RF)
  allow('/lib64/ld-linux-x86-64.so.2',RF|EX)
  allow('/dev/null',RF|RW);allow('/dev/urandom',RF);allow('/dev/random',RF)
  need(lib.prctl(C.c_int(38),C.c_ulong(1),C.c_ulong(0),C.c_ulong(0),C.c_ulong(0))==0,'no_new_privs')
  system(446,C.c_int(fd),C.c_uint(0))
 finally:os.close(fd)
 # Deny all socket APIs, and alternative network-capable io_uring, on
 # inherited child threads too. No inherited socket fd: parent close_fds.
 sec.seccomp_init.argtypes=[C.c_uint32];sec.seccomp_init.restype=C.c_void_p
 sec.seccomp_release.argtypes=[C.c_void_p]
 sec.seccomp_syscall_resolve_name.argtypes=[C.c_char_p];sec.seccomp_syscall_resolve_name.restype=C.c_int
 sec.seccomp_rule_add.argtypes=[C.c_void_p,C.c_uint32,C.c_int,C.c_uint];sec.seccomp_rule_add.restype=C.c_int
 sec.seccomp_load.argtypes=[C.c_void_p];sec.seccomp_load.restype=C.c_int
 ctx=sec.seccomp_init(0x7fff0000);need(ctx,'seccomp init')
 calls='socket socketpair connect bind listen accept accept4 sendto recvfrom sendmsg recvmsg sendmmsg recvmmsg getsockname getpeername setsockopt getsockopt shutdown io_uring_setup io_uring_enter io_uring_register ptrace process_vm_readv process_vm_writev mount umount2 unshare setns open_by_handle_at name_to_handle_at bpf'.split()
 try:
  for call in calls:
   n=sec.seccomp_syscall_resolve_name(call.encode());need(n>=0,'seccomp syscall '+call)
   need(sec.seccomp_rule_add(ctx,0x00050000|errno.EPERM,n,0)==0,'seccomp deny '+call)
  need(sec.seccomp_load(ctx)==0,'seccomp load')
 finally:sec.seccomp_release(ctx)
 # Limit all child-created files/core; no unbounded disk writes.
 resource.setrlimit(resource.RLIMIT_CORE,(0,0))
 resource.setrlimit(resource.RLIMIT_FSIZE,(32*1024*1024,32*1024*1024))
 # Explicit post-policy proof: original workspace source/read and write
 # must fail. Never access actual user slots. Write challenge uses a
 # nonexistent sibling; opening denied read-only engine is harmless.
 original=Path(os.environ['VC_R343_ORIGINAL_READ_PIN'])
 try:
  fd=os.open(original,os.O_RDONLY|os.O_CLOEXEC)
 except OSError as e:need(e.errno in (errno.EACCES,errno.EPERM),'original read denied by policy')
 else:
  os.close(fd);raise RuntimeError('HOLD isolation: original read unexpectedly accessible')
 # Write challenge targets ONLY the runner-owned generated sentinel
 # outside the stage, never an actual original/user source. No truncate,
 # create or write of sentinel contents; close and HOLD if unexpectedly open.
 sentinel=Path(os.environ['VC_R343_OUTSIDE_WRITE_PROBE'])
 try:
  fd=os.open(sentinel,os.O_WRONLY|os.O_CLOEXEC)
 except OSError as e:need(e.errno in (errno.EACCES,errno.EPERM,errno.EROFS),'original write denied by policy')
 else:
  os.close(fd);raise RuntimeError('HOLD isolation: original write unexpectedly accessible')
 try:
  s=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
 except OSError as e:need(e.errno in (errno.EPERM,errno.EACCES),'socket denied')
 else:
  s.close();raise RuntimeError('HOLD isolation: socket unexpectedly permitted')
 print('R343_ISOLATION_OK landlock_abi='+str(abi)+' outside_read_write_denied=true socket_denied=true',flush=True)
 os.execve(str(engine),[str(engine)]+sys.argv[3:],dict(os.environ))
if __name__=='__main__':main()
