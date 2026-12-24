"""Error-sharing index for a pair: d(a,b)/(d(a,ref)+d(b,ref)) over reference words both chains cover.
About 1 = unrelated errors (different copies); about 0 = the same mistakes (same leaf or photograph).
Uses letters only, never line breaks."""
import numpy as np,csv,collections,time
from rapidfuzz.distance import Levenshtein as Lv
D='data/midrash/';z=np.load(D+'pairs.npz');p,b0,b1,it,pg=[z[k] for k in('p','b0','b1','item','page')]
ch=np.load(D+'chains.npz');brk,uid=ch['brk'],ch['uid'];rf=np.load('data/bible/ref.npz');R=rf['R'];wpos=np.r_[rf['wpos'],R.size]
a=np.load(D+'aligned.npz');ap,al,as_,ae,ac,an=[a[k] for k in('page','line','start','end','cost','n')]
ln=np.load(D+'lines.npz');ls,le=ln['ls'],ln['le'];L=np.asarray(np.load(D+'letters.npy',mmap_mode='r')[:le[-1]])
T=np.r_[np.arange(65,91),np.full(230,35)].astype(np.uint8)
def text(k):
    """running text of a chain: letters + ref position of every line start"""
    q=np.searchsorted(ap,pg[k]);e=np.searchsorted(ap,pg[k],'right');lo,hi=wpos[brk[b0[k]]],wpos[brk[b1[k]-1]]
    s=[i for i in range(q,e) if as_[i]>=lo-2 and ae[i]<=hi+2 and ac[i]<=.25*an[i]]
    return b''.join(T[L[ls[al[i]]:le[al[i]]]].tobytes() for i in s)
C={}
def tx(k):
    if k not in C: C[k]=text(k)
    return C[k]
def index(i,j):
    lo=max(brk[b0[i]],brk[b0[j]]);hi=min(brk[b1[i]-1],brk[b1[j]-1])
    if hi-lo<8: return np.nan,0
    ref=T[R[wpos[lo]:wpos[hi]]].tobytes();x,y=tx(i),tx(j)
    def cut(t,k):   # portion covering lo..hi, found by global alignment of ref inside t
        full=T[R[wpos[brk[b0[k]]]:wpos[brk[b1[k]-1]]]].tobytes();u=wpos[lo]-wpos[brk[b0[k]]];v=wpos[hi]-wpos[brk[b0[k]]]
        ops=Lv.opcodes(full,t);A=0;B=len(t)
        for o in ops:
            if o.src_start<=u<=o.src_end: A=min(o.dest_start+u-o.src_start,o.dest_end)
            if o.src_start<=v<=o.src_end: B=min(o.dest_start+v-o.src_start,o.dest_end);break
        return t[A:B]
    x,y=cut(x,i),cut(y,j);dx,dy=Lv.distance(x,ref),Lv.distance(y,ref)
    return (Lv.distance(x,y)/(dx+dy) if dx+dy else np.nan),dx+dy
if __name__=='__main__':
    sm={x['system_number']:(x['library_code'],x['call_numbers'].split(' | ')[0]) for x in csv.DictReader(open('data/lib/libraries.csv',encoding='utf-8-sig'))}
    lib=np.array([sm[u][0] for u in uid]);rng=np.random.default_rng(0);t=time.time()
    long=p[:,2]>=10;rnl=(lib[it[p[:,0]]]=='RNL')|(lib[it[p[:,1]]]=='RNL')
    for nm,m in [('RNL run>=8',long&rnl&(p[:,4]>=8)),('other run>=8',long&~rnl&(p[:,4]>=8)),('other run 3-7',long&~rnl&(p[:,4]>=3)&(p[:,4]<8)),('other run<=2',long&~rnl&(p[:,4]<=2)),('RNL run<=2',long&rnl&(p[:,4]<=2))]:
        q=p[m];s=q[rng.choice(len(q),min(1500,len(q)),replace=False)] if len(q) else q
        v=np.array([index(a[0],a[1]) for a in s]);ok=v[:,1]>=6
        print(f"{nm}: pairs {len(q)}, scored {ok.sum()}, index deciles",np.round(np.nanquantile(v[ok,0],[.05,.1,.25,.5,.75,.9,.95]),2),round(time.time()-t))
        if nm=='other run>=8':
            o=np.argsort(-np.nan_to_num(v[:,0]))[:25]
            for k in o: print('   ',np.round(v[k],2),s[k][2:5],rf['wref'][s[k][5]],sm[uid[it[s[k][0]]]],sm[uid[it[s[k][1]]]])
