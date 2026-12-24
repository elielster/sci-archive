"""Rate of shared line-break runs between certified different copies, by passage type."""
import numpy as np,json,csv,re
from multiprocessing import Pool
import dups as d
from rapidfuzz.distance import Levenshtein as Lv
p,b0,b1,it,pg,brk,wref=d.p,d.b0,d.b1,d.it,d.pg,d.brk,d.rf['wref']
sm={x['system_number']:(x['library_code'],x['call_numbers'].split(' | ')[0]) for x in csv.DictReader(open('data/lib/libraries.csv',encoding='utf-8-sig'))}
lib=np.array([sm[u][0] for u in d.uid])
def shared(ij):
    i,j=ij;lo=max(brk[b0[i]],brk[b0[j]]);hi=min(brk[b1[i]-1],brk[b1[j]-1])
    ref=d.T[d.R[d.wpos[lo]:d.wpos[hi]]].tobytes()
    def cut(k):
        t=d.tx(k);full=d.T[d.R[d.wpos[brk[b0[k]]]:d.wpos[brk[b1[k]-1]]]].tobytes();o0=d.wpos[brk[b0[k]]];u,v=d.wpos[lo]-o0,d.wpos[hi]-o0;A,B=0,len(t)
        for o in Lv.opcodes(full,t):
            if o.src_start<=u<=o.src_end: A=min(o.dest_start+u-o.src_start,o.dest_end)
            if o.src_start<=v<=o.src_end: B=min(o.dest_start+v-o.src_start,o.dest_end);break
        return t[A:B]
    x,y=cut(i),cut(j);dx,dy=Lv.distance(x,ref),Lv.distance(y,ref);return dx,dy,(dx+dy-Lv.distance(x,y))/2
def rr(ref):
    b,cv=ref.rsplit(' ',1);c,v=map(int,cv.split(':'));return b,c,v
def kind(ref):
    b,c,v=rr(ref)
    if b=='Deuteronomy' and ((c==6 and 4<=v<=9) or (c==11 and 13<=v<=21)): return 'mezuzah text'
    if (b,c) in {('Exodus',15),('Deuteronomy',32),('Judges',5),('Samuel_2',22)} and not(b=='Exodus' and v>19) and not(b=='Deuteronomy' and v>43): return 'song layout'
    if b in('Psalms','Proverbs','Job','Lamentations'): return 'verse books'
    if (b,c) in {('Ezra',2),('Ezra',8),('Ezra',10),('Nehemiah',3),('Nehemiah',7),('Nehemiah',10),('Nehemiah',11),('Nehemiah',12),('Joshua',12),('Esther',9)} or (b=='Chronicles_1' and c<=9) : return 'name lists'
    return 'prose'
if __name__=='__main__':
    m=(p[:,2]>=5)&(lib[it[p[:,0]]]!='RNL')&(lib[it[p[:,1]]]!='RNL');q=p[m]
    with Pool(3) as P: s=np.array(P.map(shared,[(a[0],a[1]) for a in q],chunksize=2000))
    mn=np.minimum(s[:,0],s[:,1]);fr=np.where(mn>0,s[:,2]/np.maximum(mn,1),np.nan)
    st=np.where(mn<3,'unclear',np.where(fr>=.5,'same',np.where(fr<=.25,'different','unclear')))
    start=np.array([wref[max(brk[b0[a[0]]],brk[b0[a[1]]])] for a in q]);runr=np.array([wref[x] if x>=0 else '' for x in q[:,5]])
    kd=np.array([kind(r if r else s0) for r,s0 in zip(runr,start)])
    np.savez('results/rates.npz',q=q,s=s,fr=fr,st=st,kd=kd,runr=runr)
    print('pairs',len(q),{k:int((st==k).sum()) for k in('different','same','unclear')})
    for lo in(5,10):
        print(f'\ncomparable >= {lo}')
        for k in('prose','verse books','song layout','name lists','mezuzah text'):
            for S in('different','unclear'):
                w=(q[:,2]>=lo)&(kd==k)&(st==S);r=q[w,4]
                if w.sum(): print(f"{k:13s} {S:9s} n={w.sum():6d} items={np.unique(it[q[w][:,:2]]).size:5d}",{t:int((r>=t).sum()) for t in(1,2,3,4,5,6,8,10,12)})
    w=(st=='different')&(kd=='prose');r=q[w,4];S=[(r>=t).sum() for t in range(1,12)]
    print('\nprose, chance that the longest run reaches n+1 given n:',[f'{S[i+1]}/{S[i]}={S[i+1]/max(S[i],1):.2f}' for i in range(9)])
    w=np.flatnonzero((st=='different')&(q[:,4]>=5)&np.isin(kd,['prose','name lists']));w=w[np.argsort(-q[w,4])]
    print('\nlong runs, different, prose/lists',w.size)
    for i in w[:45]: print(q[i,2:5],runr[i],s[i].round(1),f'{q[i,6]/100:.0f}/{q[i,7]/100:.0f}',sm[d.uid[it[q[i,0]]]],sm[d.uid[it[q[i,1]]]])
