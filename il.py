import struct
from clr import CLR
N=[(0x00,'nop',0),(0x01,'break',0)]
for i in range(4): N.append((0x02+i,f'ldarg.{i}',0))
for i in range(4): N.append((0x06+i,f'ldloc.{i}',0))
for i in range(4): N.append((0x0a+i,f'stloc.{i}',0))
N+=[(0x0e,'ldarg.s','u1'),(0x0f,'ldarga.s','u1'),(0x10,'starg.s','u1'),(0x11,'ldloc.s','u1'),(0x12,'ldloca.s','u1'),(0x13,'stloc.s','u1'),
(0x14,'ldnull',0)]
for i,n in enumerate(['m1']+[str(x) for x in range(9)]): N.append((0x15+i,f'ldc.i4.{n}',0))
N+=[(0x1f,'ldc.i4.s','i1'),(0x20,'ldc.i4','i4'),(0x21,'ldc.i8','i8'),(0x22,'ldc.r4','r4'),(0x23,'ldc.r8','r8'),(0x25,'dup',0),(0x26,'pop',0),
(0x28,'call','tok'),(0x29,'calli','tok'),(0x2a,'ret',0)]
for i,n in enumerate(['br.s','brfalse.s','brtrue.s','beq.s','bge.s','bgt.s','ble.s','blt.s','bne.un.s','bge.un.s','bgt.un.s','ble.un.s','blt.un.s']): N.append((0x2b+i,n,'b1'))
for i,n in enumerate(['br','brfalse','brtrue','beq','bge','bgt','ble','blt','bne.un','bge.un','bgt.un','ble.un','blt.un']): N.append((0x38+i,n,'b4'))
N+=[(0x45,'switch','sw')]
for i,n in enumerate(['ldind.i1','ldind.u1','ldind.i2','ldind.u2','ldind.i4','ldind.u4','ldind.i8','ldind.i','ldind.r4','ldind.r8','ldind.ref','stind.ref','stind.i1','stind.i2','stind.i4','stind.i8','stind.r4','stind.r8','add','sub','mul','div','div.un','rem','rem.un','and','or','xor','shl','shr','shr.un','neg','not','conv.i1','conv.i2','conv.i4','conv.i8','conv.r4','conv.r8','conv.u4','conv.u8']): N.append((0x46+i,n,0))
N+=[(0x6f,'callvirt','tok'),(0x70,'cpobj','tok'),(0x71,'ldobj','tok'),(0x72,'ldstr','tok'),(0x73,'newobj','tok'),(0x74,'castclass','tok'),(0x75,'isinst','tok'),(0x76,'conv.r.un',0),
(0x79,'unbox','tok'),(0x7a,'throw',0),(0x7b,'ldfld','tok'),(0x7c,'ldflda','tok'),(0x7d,'stfld','tok'),(0x7e,'ldsfld','tok'),(0x7f,'ldsflda','tok'),(0x80,'stsfld','tok'),(0x81,'stobj','tok'),
(0x8c,'box','tok'),(0x8d,'newarr','tok'),(0x8e,'ldlen',0),(0x8f,'ldelema','tok'),(0x90,'ldelem.i1',0),(0x91,'ldelem.u1',0),(0x92,'ldelem.i2',0),(0x93,'ldelem.u2',0),(0x94,'ldelem.i4',0),(0x95,'ldelem.u4',0),
(0x96,'ldelem.i8',0),(0x97,'ldelem.i',0),(0x98,'ldelem.r4',0),(0x99,'ldelem.r8',0),(0x9a,'ldelem.ref',0),(0x9b,'stelem.i',0),(0x9c,'stelem.i1',0),(0x9d,'stelem.i2',0),(0x9e,'stelem.i4',0),(0x9f,'stelem.i8',0),
(0xa0,'stelem.r4',0),(0xa1,'stelem.r8',0),(0xa2,'stelem.ref',0),(0xa3,'ldelem','tok'),(0xa4,'stelem','tok'),(0xd1,'conv.u2',0),(0xd2,'conv.u1',0),(0xd3,'conv.i',0),(0xde,'leave.s','b1'),(0xdd,'leave','b4'),
(0xe0,'conv.u',0),(0xd0,'ldtoken','tok'),(0x6e,'conv.u8x',0),(0xb3,'conv.ovf.i1',0),(0xb4,'conv.ovf.u1',0),(0x27,'jmp','tok'),(0x65,'dummy',0)]
OP={c:(n,t) for c,n,t in N}
# fix: 0x6e is conv.u8? (0x6e = conv.u8), 0x6d conv.u4
OP.update({0xd6:('add.ovf',0),0xd7:('add.ovf.un',0),0xd8:('mul.ovf',0),0xd9:('mul.ovf.un',0),0xda:('sub.ovf',0),0xdb:('sub.ovf.un',0),0xb5:('conv.ovf.i2',0),0xb7:('conv.ovf.i4',0),0xb8:('conv.ovf.u4',0),0xb6:('conv.ovf.u2',0),0xd4:('conv.ovf.i',0),0x5f:('and',0)});OP[0x6d]=('conv.u4',0); OP[0x6e]=('conv.u8',0); OP[0x69]=('conv.i4',0)
OP2={0x01:('ceq',0),0x02:('cgt',0),0x03:('cgt.un',0),0x04:('clt',0),0x05:('clt.un',0),0x09:('ldarg','u2'),0x0c:('ldloc','u2'),0x0e:('stloc','u2'),0x06:('ldftn','tok')}
def name_tok(c,tk):
    t=tk>>24; r=(tk&0xffffff)-1
    try:
        if t==0x06: return c.S(c.T[6][r][3])
        if t==0x0a: return 'ref:'+c.S(c.T[0xa][r][1])
        if t==0x04: return 'field:'+c.S(c.T[4][r][1])
        if t==0x0a: return 'ref'
        if t==0x70:
            us=c.us; o=us[0]+ (tk&0xffffff); b=c.d[o]; 
            if b&0x80==0: ln=b;p=o+1
            else: ln=((b&0x3f)<<8)|c.d[o+1];p=o+2
            return repr(c.d[p:p+ln-1].decode('utf-16le'))
    except Exception as e: return f'tok{tk:08x}'
    return f'tok{tk:08x}'
def disasm(c,rva):
    d=c.d; p=c.off(rva); b=d[p]
    if b&3==2: size=b>>2; p+=1; hdr='tiny'
    else:
        fl=struct.unpack_from('<H',d,p)[0]; hsz=(fl>>12)*4; size=struct.unpack_from('<I',d,p+4)[0]; p+=hsz
    end=p+size; base=p; out=[]
    while p<end:
        o=p-base; b=d[p]; p+=1
        if b==0xfe: b2=d[p];p+=1; n,t=OP2.get(b2,(f'fe{b2:02x}',0))
        else: n,t=OP.get(b,(f'op{b:02x}',0))
        arg=''
        if t=='i1': arg=struct.unpack_from('<b',d,p)[0];p+=1
        elif t=='u1': arg=d[p];p+=1
        elif t=='u2': arg=struct.unpack_from('<H',d,p)[0];p+=2
        elif t=='i4': arg=struct.unpack_from('<i',d,p)[0];p+=4
        elif t=='i8': arg=struct.unpack_from('<q',d,p)[0];p+=8
        elif t=='r4': arg=struct.unpack_from('<f',d,p)[0];p+=4
        elif t=='r8': arg=struct.unpack_from('<d',d,p)[0];p+=8
        elif t=='tok': tk=struct.unpack_from('<I',d,p)[0];p+=4;arg=name_tok(c,tk)
        elif t=='b1': r=struct.unpack_from('<b',d,p)[0];p+=1;arg=f'IL_{p-base+r:04x}'
        elif t=='b4': r=struct.unpack_from('<i',d,p)[0];p+=4;arg=f'IL_{p-base+r:04x}'
        elif t=='sw':
            k=struct.unpack_from('<I',d,p)[0];p+=4; tg=struct.unpack_from('<%di'%k,d,p);p+=4*k; arg=[f'IL_{p-base+x:04x}' for x in tg]
        out.append(f'IL_{o:04x}: {n} {arg}'.rstrip())
    return out
def method(c,cls,mname):
    for ns,name,ms,fs in c.types():
        if name==cls:
            for m in ms:
                if m[0]==mname: return disasm(c,m[1])
