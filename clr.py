import struct
class CLR:
    def __init__(s,path):
        d=s.d=open(path,'rb').read()
        pe=struct.unpack_from('<I',d,0x3c)[0]
        nsec=struct.unpack_from('<H',d,pe+6)[0]; osz=struct.unpack_from('<H',d,pe+20)[0]
        opt=pe+24; magic=struct.unpack_from('<H',d,opt)[0]
        dd=opt+(96 if magic==0x10b else 112)
        s.secs=[(lambda v:(v[1],v[0],v[3],v[2]))(struct.unpack_from('<8xIIII',d,opt+osz+i*40)) for i in range(nsec)]
        cli_rva=struct.unpack_from('<I',d,dd+14*8)[0]
        cli=s.off(cli_rva)
        md_rva=struct.unpack_from('<I',d,cli+8)[0]; s.md=s.off(md_rva)
        m=s.md; vl=struct.unpack_from('<I',d,m+12)[0]; p=m+16+vl+2
        ns=struct.unpack_from('<H',d,p)[0]; p+=2; s.st={}
        for _ in range(ns):
            o,sz=struct.unpack_from('<II',d,p); p+=8
            e=d.index(b'\0',p); nm=d[p:e].decode(); p=(e+4)&~3 if False else p+((e-p+1+3)&~3)
            s.st[nm]=(m+o,sz)
        s.strs=d[s.st['#Strings'][0]:s.st['#Strings'][0]+s.st['#Strings'][1]]
        s.us=s.st.get('#US'); s.blob=s.st['#Blob']
        s.parse_tables()
    def off(s,rva):
        for va,vs,ro,rs in s.secs:
            if va<=rva<va+max(vs,rs): return rva-va+ro
    def S(s,i):
        e=s.strs.index(b'\0',i); return s.strs[i:e].decode('utf8','replace')
    def parse_tables(s):
        d=s.d; t,_=s.st['#~']; hs=d[t+6]; 
        valid=struct.unpack_from('<Q',d,t+8)[0]; p=t+24
        rows={}
        for i in range(64):
            if valid>>i&1: rows[i]=struct.unpack_from('<I',d,p)[0]; p+=4
        s.rows=rows
        big=lambda i:(hs>>i&1)
        sI=4 if big(0) else 2; gI=4 if big(1) else 2; bI=4 if big(2) else 2
        def idx(*tabs):
            return 4 if max(rows.get(x,0) for x in tabs)>=(1<<(16-(len(tabs)-1).bit_length())) else 2
        def tI(x): return 4 if rows.get(x,0)>=65536 else 2
        cc={'TDOR':(2,[2,1,0x1b]),'HC':(2,[4,8,0x17]),'HCA':(5,[6,4,1,2,3,0x14,0x12,8,9,0xa,0,0xe,0x17,0x1a,0x1b,0x20,0x23,0x26,0x27,0x28,0x2a,0x2c]),
            'HFM':(1,[4,8]),'HDS':(2,[6,4,0x20]),'MDOR':(1,[4,6]),'MF':(1,[4,6]),'TOM':(1,[2,6]),'MRP':(3,[2,1,0x1a,0x23,0x1b]),'IMPL':(2,[0x26,0x23,0x27]),
            'CAT':(3,[0,0,6,0xa,0,0,0,0]),'RS':(2,[0,0x1a,0x23,0x24]),'TORM':(1,[2,6])}
        def C(k):
            b,tabs=cc[k]; return 4 if max(rows.get(x,0) for x in tabs)>=(1<<(16-b)) else 2
        sch={0:[2,sI,gI,gI,gI],1:[C('RS'),sI,sI],2:[4,sI,sI,C('TDOR'),tI(4),tI(6)],4:[2,sI,bI],6:[4,2,2,sI,bI,tI(8)],8:[2,2,sI],
             9:[tI(2),C('TDOR')],0xa:[C('MRP'),sI,bI],0xb:[2,2,C('HC'),bI],0xc:[C('HCA'),C('CAT'),bI],0xd:[C('HFM'),bI],0xe:[2,C('HDS'),bI],
             0xf:[2,4,tI(2)],0x10:[4,tI(4)],0x11:[bI],0x12:[tI(2),tI(0x14)],0x14:[2,sI,C('TDOR')],0x15:[tI(2),tI(0x17)],0x17:[2,sI,bI],
             0x18:[2,tI(6),C('HS') if 0 else 2],0x19:[tI(2),C('MDOR'),C('MDOR')],0x1a:[sI],0x1b:[bI],0x1c:[2,C('MF'),sI,tI(0x1a)],0x1d:[4,tI(4)],
             0x20:[4,2,2,2,2,4,bI,sI,sI],0x21:[4],0x22:[4,4,4],0x23:[2,2,2,2,4,bI,sI,sI,bI],0x24:[4,tI(0x23)],0x25:[4,4,4,tI(0x23)],
             0x26:[4,sI,bI],0x27:[4,4,sI,sI,C('IMPL')],0x28:[4,4,sI,C('IMPL')],0x29:[tI(2),tI(2)],0x2a:[2,2,C('TORM'),sI],0x2c:[tI(0x2a),C('TDOR')],0x2b:[C('MDOR'),bI],0x18:[2,tI(6),C('HS') if False else 2]}
        # HasSemantics coded idx (1 bit: event/property)
        hs_=4 if max(rows.get(0x14,0),rows.get(0x17,0))>=32768 else 2
        sch[0x18]=[2,tI(6),hs_]
        s.T={}
        for tb in sorted(rows):
            cols=sch[tb]; rs=sum(cols); lst=[]
            for r in range(rows[tb]):
                v=[]
                for w in cols: v.append(int.from_bytes(d[p:p+w],'little')); p+=w
                lst.append(v)
            s.T[tb]=lst
    def types(s):
        out=[]; td=s.T[2]; md=s.T[6]; fd=s.T.get(4,[])
        for i,t in enumerate(td):
            m0=t[5]-1; m1=(td[i+1][5]-1) if i+1<len(td) else len(md)
            f0=t[4]-1; f1=(td[i+1][4]-1) if i+1<len(td) else len(fd)
            out.append((s.S(t[2]),s.S(t[1]),[(s.S(md[j][3]),md[j][0],md[j][1],md[j][2]) for j in range(m0,m1)],[s.S(fd[j][1]) for j in range(f0,f1)]))
        return out
