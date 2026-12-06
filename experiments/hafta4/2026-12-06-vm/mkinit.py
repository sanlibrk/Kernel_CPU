#!/usr/bin/env python3
from pathlib import Path
from stat import S_IFREG,S_IFDIR,S_IFLNK
import gzip, re, subprocess, sys
root=Path(__file__).resolve().parent
ent={}
def add(name, mode, contents=b''):
 parent=name.rpartition('/')[0]
 if parent and parent not in ent:add(parent,S_IFDIR|0o755)
 ent[name]=(mode,contents)
def add_file(source, dest, mode):add(dest.lstrip('/'),S_IFREG|mode,Path(source).read_bytes())
for name in ['bin','proc','dev','sys','tmp','run']:add(name,S_IFDIR|0o755)
add_file(root/'guest/usr/bin/busybox','bin/busybox',0o755)
for name in ['sh','mount','grep','cat','uname','sleep','dd','poweroff','date','ls','timeout','sha256sum','echo','id','mknod']:
 add('bin/'+name,S_IFLNK|0o777,b'busybox')
add_file(root/'guest-init','init',0o755)
for package in sorted(root.glob('*packages.log')): add_file(package,'etc/'+package.name,0o644)
for config in (root/'guest/boot').glob('config-*'):add_file(config,'etc/kernel-config',0o644)
if len(sys.argv)>1:
 for f in sys.argv[1:]:
  p=Path(f); add_file(p,'bin/'+p.name,0o755)
  dependencies=subprocess.run(['ldd',p],text=True,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,check=False).stdout
  for line in dependencies.splitlines():
   if 'not found' in line:raise RuntimeError(line)
   m=re.search(r'(/[\w./+-]+) ',line)
   if m:add_file(m[1],m[1],0o755)
def hdr(idx,filename,mode,data):
 name=filename.encode()+b'\0'
 fields=(idx,mode,0,0,1,0,len(data),0,0,0,0,len(name),0)
 h=b'070701'+(''.join(f'{f:08x}' for f in fields)).encode()+name
 return h+b'\0'*(-len(h)%4)+data+b'\0'*(-len(data)%4)
with (root/'initramfs.cpio.gz').open('wb') as out,gzip.GzipFile(fileobj=out, mode='wb',mtime=0,filename='') as archive:
 for i,(name,(mode,data)) in enumerate(ent.items(),1):archive.write(hdr(i,name,mode,data))
 archive.write(hdr(len(ent)+1,'TRAILER!!!',0,b''))
