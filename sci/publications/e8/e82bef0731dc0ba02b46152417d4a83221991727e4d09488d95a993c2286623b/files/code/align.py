"""Find Bible pages and align every line to the reference text.
Step 1: 9-letter seeds inside a line. Step 2: densest 3000-letter window per page.
Step 3: semi-global edit alignment of each line near its seed -> start, end, cost."""
import numpy as np, numba as nb, json, time
D='data/midrash/'; K=9; W=3000
B=json.load(open('data/bible/bible.json'))
AL='אבגדהוזחטיכלמנסעפצקרשת'; ix={c:i for i,c in enumerate(AL)}
seq=[];wb=[];bs=[];wpos=[];wref=[]
for bi,b in enumerate(B):
    bs.append(len(seq))
    for w,r in zip(b['words'],b['refs']):
        wpos.append(len(seq)); wref.append(f"{b['book']} {r}"); seq+=[ix[c] for c in w]
    seq+=[30]*50                                  # wall between books
R=np.array(seq,np.uint8); wpos=np.array(wpos,np.int64)
np.savez('data/bible/ref.npz',R=R,wpos=wpos,bs=np.array(bs),wref=np.array(wref))
H=1<<22
@nb.njit(cache=True)
def build(R,K,H):
    key=np.full(H,-1,np.int64);head=np.full(H,-1,np.int32);nxt=np.full(R.size,-1,np.int32)
    for i in range(R.size-K+1):
        c=0;ok=True
        for j in range(K):
            if R[i+j]>21: ok=False;break
            c=c*22+R[i+j]
        if not ok: continue
        h=(c*0x9E3779B97F4A7C1>>20)&(H-1)
        while key[h]!=-1 and key[h]!=c: h=(h+1)&(H-1)
        key[h]=c;nxt[i]=head[h];head[h]=i
    return key,head,nxt
@nb.njit(cache=True)
def sellers(q,R,lo,hi):
    n=q.size;m=hi-lo
    prev=np.zeros(m+1,np.int32);ps=np.arange(m+1)
    cur=np.empty(m+1,np.int32);cs=np.empty(m+1,np.int64)
    for i in range(1,n+1):
        cur[0]=i;cs[0]=0
        for j in range(1,m+1):
            a=prev[j-1]+(q[i-1]!=R[lo+j-1]);s=ps[j-1]
            if prev[j]+1<a: a=prev[j]+1;s=ps[j]
            if cur[j-1]+1<a: a=cur[j-1]+1;s=cs[j-1]
            cur[j]=a;cs[j]=s
        prev,cur=cur,prev;ps,cs=cs,ps
    e=0
    for j in range(m+1):
        if prev[j]<prev[e]: e=j
    return prev[e],lo+ps[e],lo+e
@nb.njit(parallel=True,cache=True)
def main(L,ls,le,lp,pg0,pg1,R,key,head,nxt,K,H,W,out,win,nhit):
    P=pg0.size
    for p in nb.prange(P):
        a,b=pg0[p],pg1[p]
        if b-a<4: continue
        hl=np.empty(20000,np.int32);hd=np.empty(20000,np.int64);n=0
        for l in range(a,b):
            s,e=ls[l],le[l]
            if e-s<K: continue
            last=-10**9
            for i in range(s,e-K+1):
                c=0
                for j in range(K): c=c*22+L[i+j]
                h=(c*0x9E3779B97F4A7C1>>20)&(H-1)
                while key[h]!=-1 and key[h]!=c: h=(h+1)&(H-1)
                if key[h]==-1: continue
                r=head[h];t=0
                while r!=-1 and t<12:
                    d=r-(i-s)
                    if d!=last and n<20000: hl[n]=l;hd[n]=d;n+=1;last=d
                    r=nxt[r];t+=1
        if n<4: continue
        o=np.argsort(hd[:n]);best=0;bi=0;j=0
        cnt=np.zeros(b-a,np.int32);u=0
        for i in range(n):
            x=hl[o[i]]-a;cnt[x]+=1
            if cnt[x]==1:u+=1
            while hd[o[i]]-hd[o[j]]>W:
                y=hl[o[j]]-a;cnt[y]-=1
                if cnt[y]==0:u-=1
                j+=1
            if u>best: best=u;bi=j
        nhit[p]=best
        if best<4: continue
        w0=hd[o[bi]];win[p]=w0
        i=bi
        while i<n and hd[o[i]]-w0<=W:
            l=hl[o[i]];d=hd[o[i]];ln=le[l]-ls[l]
            lo=max(0,d-12);hi=min(R.size,d+ln+12)
            c,s,e=sellers(L[ls[l]:le[l]],R,lo,hi)
            if out[l,0]<0 or c<out[l,2]: out[l,0]=s;out[l,1]=e;out[l,2]=c
            i+=1
t=time.time();key,head,nxt=build(R,K,H);print('index',round(time.time()-t,1))
z=np.load(D+'lines.npz');ls,le,lp=z['ls'],z['le'],z['lp']
L=np.load(D+'letters.npy',mmap_mode='r');P=int(lp.max())+1
pg0=np.searchsorted(lp,np.arange(P));pg1=np.searchsorted(lp,np.arange(P),side='right')
out=np.full((ls.size,3),-1,np.int32);win=np.full(P,-1,np.int64);nhit=np.zeros(P,np.int32)
main(np.asarray(L),ls,le,lp,pg0,pg1,R,key,head,nxt,K,H,W,out,win,nhit)
nl=(pg1-pg0);good=(nhit>=4)&(nhit>=.4*nl)
print('pages with >=4 hit lines',(nhit>=4).sum(),'Bible pages',good.sum(),round(time.time()-t,1),'s')
keep=good[lp]&(out[:,0]>=0)
np.savez(D+'aligned.npz',line=np.flatnonzero(keep),page=lp[keep],start=out[keep,0],end=out[keep,1],cost=out[keep,2],n=(le-ls)[keep],fl=z['fl'][keep],good=good,nhit=nhit,nl=nl)
print('aligned lines',keep.sum(),'median error rate',np.median(out[keep,2]/(le-ls)[keep]))
