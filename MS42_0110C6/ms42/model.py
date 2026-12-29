# Instruction-level functional model for the disassembled NEW routine, not C167 emulator.
# MCR read/write semantics represented by status fixtures and transmission event recording.
import re,random,collections
from pathlib import Path
ls=[]
for line in Path('ms42/tx_listing.txt').read_text().splitlines():
 m=re.match(r'^([0-9A-F]{5})\s+((?:[0-9A-F]{2} )+[0-9A-F]{2})\s+(.+?)(?:\s+;.*)?$',line)
 if m:
  pc=int(m[1],16);num=len(m[2].split());instr=m[3].strip();op,*args=instr.split(None,1)
  ls.append((pc,num,op,args[0].split(', ') if args else []))
assert len(ls)==183
ops={i:(n,op,args) for i,n,op,args in ls}
def run(mem,start_phase,csr=0,m8=0x1080,m9=0x1080):
 mem=dict(mem);mem[0xefa7]=start_phase;mem[0xef00]=csr;mem[0xef01]=csr>>8
 mem[0xef80]=m8&255;mem[0xef81]=m8>>8;mem[0xef90]=m9&255;mem[0xef91]=m9>>8
 regs={'r4':0x6595,'r5':0xABCD,'PSW':0x2345};stack=[];writes=[];steps=0;z=False;carry=False
 def read(arg,byte=False):
  if arg.startswith('#'):return int(arg[1:],0)
  if arg.startswith('['):
   a=int(arg[1:-1],0);return mem.get(a,0) if byte else mem.get(a,0)|(mem.get(a+1,0)<<8)
  if arg.startswith('rl'):return regs['r'+arg[2:]]&255
  if arg.startswith('rh'):return regs['r'+arg[2:]]>>8
  return regs[arg]
 def write(arg,val,byte=False):
  val&=255 if byte else 65535
  if arg.startswith('['):
   a=int(arg[1:-1],0);mem[a]=val&255
   if not byte:mem[a+1]=val>>8
   writes.append((a,val,byte));return
  if arg.startswith('rl'):r='r'+arg[2:];regs[r]=(regs[r]&0xff00)|val;return
  if arg.startswith('rh'):r='r'+arg[2:];regs[r]=(regs[r]&255)|(val<<8);return
  regs[arg]=val
 pc=0x61120
 while True:
  steps+=1;assert steps<=185
  n,op,a=ops[pc];nextpc=pc+n
  if op=='rets':break
  if op=='push':stack.append(read(a[0]))
  elif op=='pop':write(a[0],stack.pop())
  elif op in ['jmpr','jmpa']:
   cond={'cc_EQ':z,'cc_NE':not z,'cc_UC':True,'cc_UGE':not carry,'cc_ULT':carry,'cc_UGT':not carry and not z}[a[0]]
   if cond:nextpc=int(a[1],0)
  elif op in ['mov','movb','movbz']:
   v=read(a[1],op in ['movb','movbz']);write(a[0],v,op=='movb');z=v==0
  elif op in ['add','addb','sub','and','andb','cmp','cmpb','shl','shr']:
   byte=op in ['addb','andb','cmpb'];v=read(a[0],byte);w=read(a[1],byte);mask=255 if byte else 65535
   if op.startswith('add'):q=v+w;carry=q>mask
   elif op=='sub' or op.startswith('cmp'):q=v-w;carry=v<w
   elif op.startswith('and'):q=v&w
   elif op=='shl':q=v<<w
   elif op=='shr':q=v>>w
   else:raise ValueError(op)
   q&=mask;z=q==0
   if not op.startswith('cmp'):write(a[0],q,byte)
  else:raise ValueError((op,a))
  pc=nextpc
 assert regs=={'r4':0x6595,'r5':0xABCD,'PSW':0x2345} and not stack
 assert writes[0]==(0xefe0,0x6595,False)
 assert all(a in [0xefe0,0xefa7,0xef80,0xef90] or 0xef87<=a<=0xef8e or 0xef97<=a<=0xef9e for a,_,_ in writes)
 phase=(start_phase+1)&3
 assert mem[0xefa7]==phase
 expected=0xef80 if phase==0 and not csr&0x8001 and m8&0x30c0==0x1080 else 0xef90 if phase==2 and not csr&0x8001 and m9&0x30c0==0x1080 else None
 actual=[a for a,v,byte in writes if a in [0xef80,0xef90] and v==0xe7ff and not byte]
 assert actual==([expected] if expected else [])
 if expected:
  assert [(a,v) for a,v,_ in writes if a==expected]==[(expected,0xfaff),(expected,0xe7ff)]
  assert {a for a,_,_ in writes if expected+7<=a<=expected+14}==set(range(expected+7,expected+15))
  return bytes(mem[expected+i] for i in range(7,15)),steps
 return None,steps
def put(m,a,v):m[a]=v&255;m[a+1]=v>>8
def expected1(m):
 word=lambda a:m.get(a,0)|(m.get(a+1,0)<<8)
 kr=128-min([128]+[m.get(a,0) for a in range(0xc464,0xc46a) if 0<m.get(a,0)<=128])
 iga=(1796-sum(m.get(a,0) for a in range(0xe53d,0xe543)))//8
 return bytes([(word(0xfc9c)&1023)//4,(m.get(0xfab7,0)*251+128)//256,(word(0xfc9e)&1023)//4,m.get(0xc422,0),m.get(0xc425,0),kr,iga,min(255,(word(0xe39e)+12)//25)])
def expected2(m):
 return bytes(m.get(a,0) for a in [0xe341,0xe42b,0xd090,0xd1fe,0xfa26,0xfa27,0xfa28,0xfa29])
rng=random.Random(42);maxsteps=0
for i in range(10000):
 m={a:rng.randrange(256) for a in [0xfc9c,0xfc9d,0xfc9e,0xfc9f,0xfab7,0xc422,0xc425,0xe39e,0xe39f,0xe341,0xe42b,0xd090,0xd1fe,0xfa26,0xfa27,0xfa28,0xfa29]+list(range(0xc464,0xc46a))+list(range(0xe53d,0xe543))}
 # Cover injection range including sub-saturation and ADC status bits.
 put(m,0xe39e,rng.randrange(8000))
 for phase in [3,1]:
  got,n=run(m,phase);assert got==(expected1(m) if phase==3 else expected2(m)),(phase,got.hex(),(expected1(m) if phase==3 else expected2(m)).hex(),m);maxsteps=max(maxsteps,n)
for phase in range(4):
 for cr in [0,1,0x8000,0x8001,0x100,0x4000]:
  for s1 in [0x1080,0x2080,0x1040,0x10c0,0x1000,0x3080]:
   for s2 in [0x1080,0x2080,0x1040,0x10c0,0x1000,0x3080]:
    run({},phase,cr,s1,s2)
for t in range(65536):
 # Mathematical verification of unrolled saturating conversion for every raw value.
 r=t+12;v=0
 if t>=6363:v=255
 else:
  for bit in range(7,-1,-1):
   if r>=25*(1<<bit):r-=25*(1<<bit);v+=1<<bit
 assert v==min(255,(t+12)//25)
# Verify actual routine schedule for 1000 invocations starting from initialized phase.
counts=collections.Counter()
for i in range(1000):
 g,_=run({},i%4);counts['phase'+str((i+1)%4)]+=g is not None
assert counts['phase0']==counts['phase2']==250 and counts['phase1']==counts['phase3']==0
print('Model: 20000 payload cases, 864 status/phase cases, 65536 injection raw codes; registers/stack restored, max executed instructions',maxsteps,'and 250+250 frames per 1000 healthy hook calls.')
