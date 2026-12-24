"""Search all Bible pages for a right piece A and left piece B whose lines complete each other, row after row.
Row rule: B starts -2..+10 letters after A stops, and B stops within 2 letters of where A's next line starts."""
import numpy as np,numba as nb,csv,time
D='data/midrash/';a=np.load(D+'aligned.npz');c=np.load(D+'chains.npz');uid=c['uid']
ids=np.array([x.split('_')[0] for x in open(D+'pages.txt').read().split('\n') if x]);item=np.searchsorted(uid,ids)
sm={x['system_number']:(x['library_code'],x['call_numbers'].split(' | ')[0]) for x in csv.DictReader(open('data/lib/libraries.csv',encoding='utf-8-sig'))}
rnl=np.array([sm[u][0]=='RNL' for u in uid])
ok=(a['cost']<=.25*a['n'])&(a['n']>=5)&~rnl[item[a['page']]]
P,Ln,S,E=a['page'][ok],a['line'][ok],a['start'][ok].astype(np.int64),a['end'][ok].astype(np.int64);I=item[P]
nx=np.r_[(P[1:]==P[:-1])&(Ln[1:]==Ln[:-1]+1)&(S[1:]>E[:-1]+2)&(S[1:]-S[:-1]<120),False]   # a gap follows: the line is incomplete
o=np.argsort(S,kind='stable');So=S[o]
@nb.njit
def run(S,E,I,P,nx,o,So,cap):
    A=np.empty((cap,2),np.int64);n=0
    for i in range(S.size):
        if not nx[i]: continue
        k=np.searchsorted(So,E[i]-2)
        while k<So.size and So[k]<=E[i]+10:
            j=o[k];k+=1
            if I[j]!=I[i] and abs(S[i+1]-E[j])<=2 and n<cap: A[n,0]=i;A[n,1]=j;n+=1
    return A[:n]
t=time.time();A=run(S,E,I,P,nx,o,So,30_000_000)
# consecutive rows: (i,j)->(i+1,j+1)
key=A[:,0]*len(S)+A[:,1];key.sort();step=len(S)+1
isn=np.isin(key-step,key,assume_unique=True);st=key[~isn];L=np.ones(st.size,int);cur=st.copy();al=np.ones(st.size,bool)
while al.any():
    cur=cur+step;al&=np.isin(cur,key);L[al]+=1
i,j=st//len(S),st%len(S);w=np.load('data/bible/ref.npz');wp,wr=w['wpos'],w['wref']
np.savez('results/joins.npz',i=i,j=j,L=L,pi=P[i],pj=P[j],s=S[i])
print('row matches',len(A),'secs',round(time.time()-t,1),{k:int((L>=k).sum()) for k in(1,2,3,4,5,6,8,10,12,15)})
ii,jj=I[i],I[j];seen=set();f=lambda x:' '.join(sm[uid[x]]).replace('Cambridge University Library Ms. ','')
for k in np.argsort(-L):
    if L[k]<6 or len(seen)>=70: break
    t_=(min(ii[k],jj[k]),max(ii[k],jj[k]))
    if t_ in seen: continue
    seen.add(t_);print(L[k],wr[np.searchsorted(wp,S[i[k]],'right')-1],'|',f(ii[k]),'|',f(jj[k]))
