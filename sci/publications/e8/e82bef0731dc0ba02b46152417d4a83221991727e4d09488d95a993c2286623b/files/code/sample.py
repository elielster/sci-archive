"""Stratified blind sample of 'different' pairs (Cambridge T-S only) for manuscript/print labelling."""
import numpy as np,csv,re,json
r=np.load('results/rates.npz');q,st,kd=r['q'],r['st'],r['kd'];z=np.load('data/midrash/pairs.npz');it,pg=z['item'],z['page']
uid=np.load('data/midrash/chains.npz')['uid'];ids=[x for x in open('data/midrash/pages.txt').read().split('\n') if x]
sm={x['system_number']:x['call_numbers'] for x in csv.DictReader(open('data/lib/libraries.csv',encoding='utf-8-sig'))}
def url(k):
    m=re.search(r'T-S (NS|AS|Misc\.|[A-K]) ?(\d+)\.(\d+)(?= \||$)',sm[uid[it[k]]])
    if not m: return None
    s={'NS':'NS','AS':'AS','Misc.':'MISC'}.get(m[1],m[1]);n=int(re.search(r'_P(\d+)_',ids[pg[k]])[1])
    return f'MS-TS-{s}-{int(m[2]):05d}-{int(m[3]):05d}-000-{n:05d}'
U=[url(k) for k in range(len(it))];ok=np.array([U[a] is not None and U[b] is not None for a,b in q[:,:2]])
base=ok&(st=='different');run=q[:,4];rng=np.random.default_rng(20261224);S={}
def take(name,m,n):
    i=np.flatnonzero(m);S[name]=dict(total=int(i.size),idx=[int(x) for x in (i if i.size<=n else rng.choice(i,n,replace=False))]);print(name,i.size,len(S[name]['idx']))
P=base&(kd=='prose')
take('prose_all',P,150);take('prose_5to7',P&(run>=5)&(run<=7),150);take('prose_8plus',P&(run>=8),400)
take('mez_8plus',base&(kd=='mezuzah text')&(run>=8),30);take('verse_6plus',base&(kd=='verse books')&(run>=6),60);take('song_list_6plus',base&np.isin(kd,['song layout','name lists'])&(run>=6),40)
im={};
for s in S.values():
    for i in s['idx']:
        for k in q[i,:2]: im.setdefault(int(it[k]),U[k])
o=list(im);rng.shuffle(o);json.dump(dict(strata=S,order=[[int(x),im[x]] for x in o]),open('results/label/sample.json','w'))
print('images',len(o));open('results/label/urls.txt','w').write('\n'.join(im[x] for x in o)+'\n')
