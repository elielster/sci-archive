"""Transcriptions.txt -> letters.npy (0-21, final forms merged), line table, page table."""
import numpy as np, numba as nb, time
D='data/midrash/'
raw=np.memmap(D+'Transcriptions.txt',dtype=np.uint8,mode='r')
FIN={0x9a:0x9b,0x9d:0x9e,0x9f:0xa0,0xa3:0xa4,0xa5:0xa6}
lut=np.full(256,255,np.uint8); k=0
for b in range(0x90,0xab):
    if b not in FIN: lut[b]=k; k+=1
for a,b in FIN.items(): lut[a]=lut[b]
assert k==22
@nb.njit(cache=True)
def run(raw,lut,L,ls,le,lp,fl,hs,he):
    n=raw.size;i=0;nl=0;np_=0;m=0
    while i<n:
        j=i
        while j<n and raw[j]!=10: j+=1
        if j-i>8 and raw[i]==61 and raw[i+1]==61 and raw[i+2]==62:
            hs[np_]=i+4;he[np_]=j-4;np_+=1
        elif np_>0:
            s=m;first=0;last=0
            p=i
            while p<j:
                c=raw[p]
                if c==0xD7 and p+1<j:
                    v=lut[raw[p+1]]
                    if v<22:
                        L[m]=v;m+=1;last=0
                    p+=2;continue
                if c==91 or c==93:      # [ or ]
                    if m==s: first=1
                    last=1
                p+=1
            if m>s:
                ls[nl]=s;le[nl]=m;lp[nl]=np_-1;fl[nl]=first+2*last;nl+=1
        i=j+1
    return m,nl,np_
t=time.time(); N=raw.size
L=np.lib.format.open_memmap(D+'letters.npy',mode='w+',dtype=np.uint8,shape=(N//2,))
M=40_000_000
ls=np.empty(M,np.int64);le=np.empty(M,np.int64);lp=np.empty(M,np.int32);fl=np.empty(M,np.uint8)
hs=np.empty(3_000_000,np.int64);he=np.empty(3_000_000,np.int64)
m,nl,npg=run(raw,lut,L,ls,le,lp,fl,hs,he)
np.savez(D+'lines.npz',ls=ls[:nl],le=le[:nl],lp=lp[:nl],fl=fl[:nl])
with open(D+'pages.txt','w') as f:
    for a,b in zip(hs[:npg],he[:npg]): f.write(bytes(raw[a:b]).decode()+'\n')
print('letters',m,'lines',nl,'pages',npg,round(time.time()-t,1),'s; flags',np.bincount(fl[:nl]))
