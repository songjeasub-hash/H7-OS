"""Deterministic SquashFS v4, zlib, no fragment cache, sorted directories."""
import struct,zlib,hashlib,stat,posixpath as pp
from collections import defaultdict
def pk(fmt,*a):return struct.pack('<'+fmt,*a)
def md(f,b):
 for i in range(0,len(b),8192):
  data=b[i:i+8192];f.write(pk('H',32768+len(data)));f.write(data)
def loc(n):return (n//8192*8194,n%8192)
def squash(dest,tree,read):
 paths=sorted(tree,key=lambda k:k.encode())
 assert paths[0]=='/'
 ident={p:i+1 for i,p in enumerate(paths)}
 kids=defaultdict(list);kind={}
 for p in paths:
  mode=tree[p][1]
  kind[p]=1 if stat.S_ISDIR(mode) else 3 if stat.S_ISLNK(mode) else 2
  if p!='/':kids[pp.dirname(p)].append(p)
 stamp=1798761600
 sz=131072
 pack={};hashes={}
 with dest.open('wb') as f:
  f.write(bytes(96))
  ino=bytearray();points={}
  for p in paths:
   points[p]=loc(len(ino))
   i,mode,amount,target=tree[p]
   k=kind[p]
   if k==1:
    ino.extend(bytes(40));continue
   ino.extend(pk('4HII',k,mode&0o777,0,0,stamp,ident[p]))
   if k==3:
    b=target.encode();ino.extend(pk('II',1,len(b))+b);continue
   if i not in pack:
    dat=read(p,i);assert len(dat)==amount,(p,len(dat),amount)
    offsets=[];begin=f.tell()
    for off in range(0,len(dat),sz):
     raw=dat[off:off+sz];b=zlib.compress(raw,3)
     if len(b)<len(raw):f.write(b);offsets.append(len(b))
     else:f.write(raw);offsets.append(len(raw)|(1<<24))
    pack[i]=(pk('IIII',begin,0xffffffff,0,amount)+pk('I'*len(offsets),*offsets),hashlib.sha256(dat).hexdigest())
   b,digest=pack[i];ino.extend(b);hashes[p]=digest
  dirs=bytearray()
  for p in paths:
   if kind[p]!=1:continue
   base=len(dirs);links=2
   entries=[];block=-1
   for child in kids[p]:
    sec,offset=points[child];num=ident[child];nm=pp.basename(child).encode()
    assert 0<len(nm)<=255
    if sec!=block or num-first>32767 or total==256 or bytes_used+8+len(nm)>8000:
     block=sec;first=num;total=0;ptr=len(dirs)
     dirs.extend(pk('III',0,block,num));bytes_used=12
    struct.pack_into('<I',dirs,ptr,total)
    dirs.extend(pk('HhHH',offset,num-first,kind[child],len(nm)-1)+nm)
    bytes_used+=8+len(nm);total+=1
    links+=kind[child]==1
   pg,at=points[p];pos=pg//8194*8192+at
   size=len(dirs)-base+3
   sec,off=loc(base)
   data=pk('4HII',8,tree[p][1]&0o777,0,0,stamp,ident[p])+pk('IIIIHHI',links,size,sec,ident[pp.dirname(p)],0,off,0xffffffff)
   assert len(data)==40
   ino[pos:pos+40]=data
  it=f.tell();md(f,ino);dt=f.tell();md(f,dirs)
  ids=f.tell();md(f,pk('I',0));index=f.tell();f.write(pk('Q',ids))
  end=f.tell();f.write(bytes(-end%4096));f.seek(0)
  missing=2**64-1
  f.write(pk('5I6H8Q',0x73717368,len(paths),stamp,sz,0,1,17,0x211,1,4,0,0,end,index,missing,it,dt,ids,missing))
  assert f.tell()==96
 print('SquashFS',len(paths),len(hashes),'bytes',end)
 return hashes
