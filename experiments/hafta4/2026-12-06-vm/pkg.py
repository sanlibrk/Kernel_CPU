import hashlib, lzma, sys, pathlib, subprocess
r=pathlib.Path(__file__).parent; base=sys.argv[1]; sources={"debian":('https://deb.debian.org/debian/',["debian-Packages.xz"]),"ubuntu":('https://archive.ubuntu.com/ubuntu/',["ubuntu-Main.xz","ubuntu-Universe.xz"])}
site,names=sources[base]; requested=sys.argv[3:]; found={}
for name in names:
 with lzma.open(r/'download'/name,'rt') as fd:
  row={}
  for l in fd:
   if l=='\n':
    if row.get('Package') in requested and row['Package'] not in found: found[row['Package']]=row
    row={}; continue
   if l[:1].isspace():continue
   k,sep,v=l.partition(': ');
   if sep: row[k]=v.rstrip()
 assert len(found)<=len(requested)
for p in requested:
 row=found[p]; f=r/'download'/pathlib.Path(row['Filename']).name
 if not f.exists(): subprocess.run(['curl','-fLsS','--retry','2',site+row['Filename'],'-o',str(f)+'.tmp'],check=True); pathlib.Path(str(f)+'.tmp').rename(f)
 assert hashlib.file_digest(f.open('rb'),'sha256').hexdigest()==row['SHA256'],p
 if sys.argv[2]!='-': subprocess.run(['dpkg-deb','-x',str(f),str(r/sys.argv[2])],check=True)
 print(p,row['Version'],row['SHA256'],flush=True)
