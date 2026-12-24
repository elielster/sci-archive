"""Decoy searches + recovery of earlier proposals. Reuses the arrays of joinsearch.py."""
import re,io,contextlib,sys,json
src=open('src/joinsearch.py').read().split("t=time.time();A=run")[0];exec(src)
sys.path.insert(0,'src');from rates import kind
w=np.load('data/bible/ref.npz');wp,wr=w['wpos'],w['wref']
@nb.njit
def rn(S,E,I,nx,o,So,lo,hi,off,cap):
    A=np.empty((cap,2),np.int64);n=0
    for i in range(S.size-1):
        if not nx[i]: continue
        k=np.searchsorted(So,E[i]+lo)
        while k<So.size and So[k]<=E[i]+hi:
            j=o[k];k+=1
            if I[j]!=I[i] and abs(S[i+1]+off-E[j])<=2 and n<cap: A[n,0]=i;A[n,1]=j;n+=1
    return A[:n]
def runs(A):
    N=len(S);key=A[:,0]*N+A[:,1];key.sort();st=key[~np.isin(key-N-1,key)];L=np.ones(st.size,int);cur=st.copy();al=np.ones(st.size,bool)
    while al.any(): cur=cur+N+1;al&=np.isin(cur,key);L[al]+=1
    return st//N,st%N,L
def summ(nm,i,j,L):
    kd=np.array([kind(str(wr[np.searchsorted(wp,s,'right')-1])) for s in S[i[L>=3]]]);l=L[L>=3];pr=list(zip(np.minimum(I[i],I[j])[L>=3],np.maximum(I[i],I[j])[L>=3]))
    print(nm)
    for k in('prose','verse books','song layout','name lists','mezuzah text'): print('   ',k,{t:len({p for p,a,b in zip(pr,l,kd) if a>=t and b==k}) for t in(3,4,5,6,8)})
i,j,L=runs(rn(S,E,I,nx,o,So,-2,10,0,10**7));summ('REAL rule',i,j,L)
for off in(-14,-9,9,14): 
    a_,b_,c_=runs(rn(S,E,I,nx,o,So,-2,10,off,10**7));summ(f'DECOY: left piece must stop {off} letters from the next line start',a_,b_,c_)
nm=np.array([' '.join(sm[u]).replace('Cambridge University Library Ms. ','').replace('CUL ','') for u in uid]);ix={}
for k,x in enumerate(nm): ix.setdefault(x,k)
best={}
for a_,b_,l in zip(I[i],I[j],L): t=(min(a_,b_),max(a_,b_));best[t]=max(best.get(t,0),int(l))
print('\nearlier side-by-side proposals')
for x,y in [('T-S NS 82.8','T-S NS 82.71'),('T-S NS 64.39','T-S NS 172.109'),('T-S A32.161','T-S NS 289.69'),('T-S A 32.161','T-S NS 289.69'),('T-S AS 5.18','T-S AS 14.187'),('T-S NS 3.26','T-S AS 28.312'),('T-S NS 3.26','T-S AS 13.9'),('T-S AS 42.115','T-S AS 42.236'),('T-S AS 44.161','Rylands B 2046')]:
    a_,b_=ix.get(x),ix.get(y);print('  ',x,'+',y,'rows',None if a_ is None or b_ is None else best.get((min(a_,b_),max(a_,b_)),0))
print([x for x in nm if '2046' in x and 'Manch' in x][:4])
