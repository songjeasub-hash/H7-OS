import struct,re
def u(b,i):return struct.unpack_from('<I',b,i)[0]
def put(b,i,n):struct.pack_into('<I',b,i,n)
def lfn(name,sfn):
 checksum=0
 for b in sfn:checksum=(((checksum>>1)|((checksum&1)<<7))+b)&255
 data=name.encode('utf-16le')
 if len(data)%26:
  data+=b'\0\0';data+=b'\xff'*(-len(data)%26)
 pieces=[]
 for j in range(0,len(data),26):
  b=data[j:j+26]
  pieces.append(bytes([j//26+1+(64 if j+26==len(data) else 0)])+b[:10]+bytes([15,0,checksum])+b[10:22]+b'\0\0'+b[22:])
 return b''.join(reversed(pieces))
def fat(src,files,dirs=(),mixed=False,full=False):
 bpb=bytearray(src[:90])+bytearray(422)
 bpb[510:512]=b'\x55\xaa'
 assert bpb[11:13]==b'\0\x02' and bpb[14:17]==b' \0\x02' and u(bpb,44)==2
 size=bpb[13]*512;tot=u(bpb,32);fs=u(bpb,36)*512
 start=16384+2*fs
 count=(tot*512-start)//size
 assert count>=65525 and (count+2)*4<=fs
 tab=bytearray(fs);put(tab,0,0xffffff8);put(tab,4,0xfffffff)
 tree={}
 def subdir(d):
  p=tree
  if d:
   for component in d.split('/'):
    assert component not in ('','.','..')
    p=p.setdefault(component,{})
  return p
 for d in dirs:subdir(d)
 for k,v in files.items():
  d,_,key=k.rpartition('/');p=subdir(d)
  assert key not in p and isinstance(v,(bytes,bytearray))
  p[key]=v
 def entry(short,flag,cluster,length):
  assert len(short)==11
  date=(46<<9)|(12<<5)|28
  return struct.pack('<11sBBBHHHHHHHI',short,flag,0,0,0,date,date,cluster>>16,0,date,cluster&65535,length)
 nextc=2
 chunks=[]
 def alloc(n):
  nonlocal nextc
  if n==0:return 0
  first=nextc;nextc+=(n+size-1)//size
  assert nextc<=count+2
  for k in range(first,nextc):put(tab,k*4,k+1 if k+1<nextc else 0xfffffff)
  return first
 def folder(d,parent=None):
  rows=[];shorts=set()
  for i,(nm,obj) in enumerate(d.items(),1):
   name=nm.upper()
   if not mixed and re.fullmatch(r'[A-Z0-9_-]{1,8}(?:[.][A-Z0-9_-]{1,3})?',name):
    part,_,ext=name.partition('.');sf=(part.ljust(8)+ext.ljust(3)).encode('ascii');long=b''
   else:
    ext=(name.rpartition('.')[2][:3] if '.' in name else '')
    sf=('L%07d'%i+re.sub('[^A-Z0-9]','_',ext).ljust(3)).encode('ascii');long=lfn(nm,sf)
   assert sf not in shorts
   shorts.add(sf);rows.append((long,sf,obj))
  length=(1 if parent is None else 2)*32+32+sum(len(l)+32 for l,s,v in rows)
  c=alloc(length)
  blob=bytearray(entry(bpb[71:82],8,0,0) if parent is None else entry(b'.          ',16,c,0)+entry(b'..         ',16,0 if parent==2 else parent,0))
  for l,s,v in rows:
   if isinstance(v,dict):child=folder(v,c);item=entry(s,16,child,0)
   else:
    child=alloc(len(v));item=entry(s,32,child,len(v))
    if v:chunks.append((child,v))
   blob+=l+item
  chunks.append((c,blob));return c
 assert folder(tree)==2
 free=count-nextc+2
 info=bytearray(512)
 for offset,v in [(0,0x41615252),(484,0x61417272),(488,free),(492,nextc),(508,0xaa550000)]:put(info,offset,v)
 out=bytearray(tot*512 if full else start+(nextc-2)*size)
 for k in (0,3072):out[k:k+1024]=bpb+info
 out[16384:16384+fs]=tab;out[16384+fs:start]=tab
 for first,payload in chunks:
  pos=start+(first-2)*size;out[pos:pos+len(payload)]=payload
 print('FAT',bpb[71:82],len(files),'free',free*size,'used',start+size*(nextc-2))
 return bytes(out)
