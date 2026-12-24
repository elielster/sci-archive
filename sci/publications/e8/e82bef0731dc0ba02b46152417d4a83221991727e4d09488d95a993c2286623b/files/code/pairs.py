"""All pairs of chains from different items over the same passage: comparable breaks, longest shared run."""
import numpy as np, numba as nb, time
D='data/midrash/';z=np.load(D+'chains.npz');brk,b0,b1,it=z['brk'],z['b0'],z['b1'],z['item']
wp=np.r_[np.load('data/bible/ref.npz')['wpos'],10**9]
o=np.argsort(brk[b0],kind='stable');b0,b1,it,pg=b0[o],b1[o],it[o],z['page'][o]
@nb.njit
def sweep(brk,b0,b1,it,wp,cap,MINC):
    out=np.empty((cap,8),np.int32);n=0;N=b0.size
    for i in range(N):
        for j in range(i+1,N):
            if brk[b0[j]]>brk[b1[i]-1]: break
            if it[i]==it[j]: continue
            lo=brk[b0[j]];hi=min(brk[b1[i]-1],brk[b1[j]-1])
            x=b0[i]
            while brk[x]<lo: x+=1
            y=b0[j];x0=x;run=0;best=0;sh=0;xs=-1
            nx=0
            while x<b1[i] and brk[x]<=hi: nx+=1;x+=1
            x=x0;ny=0;t=y
            while t<b1[j] and brk[t]<=hi: ny+=1;t+=1
            px=-9;py=-9
            X=x0;Y=y
            while X<x0+nx and Y<y+ny:
                if brk[X]==brk[Y]:
                    sh+=1
                    run=run+1 if (px==X-1 and py==Y-1) else 1
                    px=X;py=Y
                    if run>best: best=run;xs=X-run+1
                    X+=1;Y+=1
                elif brk[X]<brk[Y]: X+=1
                else: Y+=1
            c=min(nx,ny)
            if c<MINC: continue
            if n==cap: return out,n
            wi=(wp[brk[b1[i]-1]]-wp[brk[b0[i]]])/(b1[i]-b0[i]-1);wj=(wp[brk[b1[j]-1]]-wp[brk[b0[j]]])/(b1[j]-b0[j]-1)
            out[n,0]=i;out[n,1]=j;out[n,2]=c;out[n,3]=sh;out[n,4]=best;out[n,5]=brk[xs] if xs>=0 else -1;out[n,6]=int(wi*100);out[n,7]=int(wj*100);n+=1
    return out,n
t=time.time();out,n=sweep(brk,b0,b1,it,wp,12_000_000,5);out=out[:n]
print('pairs',n,round(time.time()-t,1),'s')
np.savez(D+'pairs.npz',p=out,b0=b0,b1=b1,item=it,page=pg)
for m in (5,10,15):
    q=out[out[:,2]>=m];print(f'comparable>={m}: {len(q)} pairs;', 'share with run>=',{k:f"{(q[:,4]>=k).mean():.2e} ({(q[:,4]>=k).sum()})" for k in (1,2,3,4,5,6,8,10,12,15,20)})
