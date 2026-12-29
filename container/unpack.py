# SPDX-License-Identifier: GPL-2.0-or-later
import sys,zlib,struct,os
out=sys.argv[1]; d=b''.join(open(f,'rb').read() for f in sys.argv[2:])
p=0; total=0; n=0; seen={}
while p+8<=len(d):
    a,b,sz=struct.unpack_from('<HHI',d,p)
    if (a,b)!=(0x800e,0x800e):
        k=d.find(b'\x0e\x80\x0e\x80',p); print('resync',hex(p),k-p,d[p:p+16].hex())
        if k<0: break
        p=k; continue
    r=zlib.decompress(d[p+8:p+8+sz]) if 0 else zlib.decompressobj().decompress(d[p+8:p+8+sz])
    q=0; name=None; total+=len(r)
    while q+8<=len(r):
        m,t,l=struct.unpack_from('<HHI',r,q); body=r[q+8:q+8+l]
        if t==0x800f: name=body.decode('latin1').rstrip('\0')
        elif t==0x8011:
            rel=name.replace('C:\\','').replace('\\','/')
            assert '..' not in rel and not rel.startswith('/')
            f=os.path.join(out,rel); os.makedirs(os.path.dirname(f) or out,exist_ok=True)
            open(f,'ab' if rel in seen else 'wb').write(body); seen[rel]=seen.get(rel,0)+l
        else: print('chunk',hex(m),hex(t),l,name,body[:32].hex())
        q+=8+((l+3)&~3)
    p+=8+sz; n+=1
    p=(p+3)&~3
print('chunks',n,'end',p,'of',len(d),'expanded',total)
for k,v in seen.items(): print(v,k)
