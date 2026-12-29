# SPDX-License-Identifier: GPL-2.0-or-later
import sys,os,struct
img,out=sys.argv[1:3]
d=open(img,'rb').read()
bps,spc,res,nf,re_,_,_,spf=struct.unpack_from('<HBHBHHBH',d,11)
fat=d[res*bps:(res+spf)*bps]; root=(res+nf*spf)*bps; data=root+re_*32
def nx(c):
    v=struct.unpack_from('<H',fat,c*3//2)[0]; return v>>4 if c&1 else v&0xfff
def chain(c):
    b=b''
    while 2<=c<0xff0:
        o=data+(c-2)*spc*bps; b+=d[o:o+spc*bps]; c=nx(c)
    return b
def walk(b,p):
    for i in range(0,len(b),32):
        e=b[i:i+32]
        if e[0]==0: break
        if e[0]==0xe5 or e[11]==15: continue
        n=e[:8].decode('latin1').strip(); x=e[8:11].decode('latin1').strip()
        if n in('.','..'): continue
        a=e[11]; dt,cl,sz=struct.unpack('<HHI',e[24:32])
        name=(n+('.'+x if x else '')).replace('/','_')
        q=os.path.join(p,name)
        print(f"{q:32} {sz:9} {1980+(dt>>9)}-{dt>>5&15:02}-{dt&31:02} attr={a:02x}")
        if a&8: continue
        if a&16:
            os.makedirs(os.path.join(out,q),exist_ok=True); walk(chain(cl),q)
        else:
            os.makedirs(os.path.join(out,p),exist_ok=True); open(os.path.join(out,q),'wb').write(chain(cl)[:sz])
walk(d[root:data],'')
