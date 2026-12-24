import numpy as np,csv,re,os,subprocess,json,sys
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,'src')
from rates import kind
z=np.load('results/joins.npz');w=np.load('data/bible/ref.npz');wp,wr=w['wpos'],w['wref'];ids=[x for x in open('data/midrash/pages.txt').read().split('\n') if x]
sm={x['system_number']:x['call_numbers'].split(' | ')[0] for x in csv.DictReader(open('data/lib/libraries.csv',encoding='utf-8-sig'))}
def url(p):
    s=sm[ids[p].split('_')[0]];m=re.search(r'T-S (NS|AS|Misc\.|[A-K]) ?(\d+)\.(\d+)$',s);n=int(re.search(r'_P(\d+)_',ids[p])[1])
    return s.replace('Cambridge University Library Ms. ',''),(f"MS-TS-{'MISC' if m[1]=='Misc.' else m[1]}-{int(m[2]):05d}-{int(m[3]):05d}-000-{n:05d}" if m else None)
best={}
for k in np.argsort(-z['L']):
    if z['L'][k]<6: break
    a,b=url(z['pi'][k]),url(z['pj'][k]);ref=str(wr[np.searchsorted(wp,z['s'][k],'right')-1]);t=tuple(sorted((a[0],b[0])))
    if t not in best: best[t]=dict(L=int(z['L'][k]),ref=ref,kind=kind(ref),right=a,left=b)
import collections
print('pairs with >=6 rows',len(best),collections.Counter(v['kind'] for v in best.values()));json.dump(list(best.values()),open('results/top_pairs.json','w'),indent=1)
V=[v for v in best.values() if v['kind']!='song layout' and v['right'][1] and v['left'][1]];print(len(V))
def g(u):
    f=f'data/pairs/{u}.jpg'
    if not os.path.exists(f): subprocess.run(['curl','-sS','-f','-m','40','-o',f,f'https://images.lib.cam.ac.uk/iiif/{u}.jp2/full/!520,520/0/default.jpg'])
with ThreadPoolExecutor(5) as e: list(e.map(g,{x[1] for v in V for x in(v['right'],v['left'])}))
F=ImageFont.load_default(size=16)
for s in range(0,len(V),8):
    W=Image.new('RGB',(2000,2*560),'white');d=ImageDraw.Draw(W)
    for k,v in enumerate(V[s:s+8]):
        X=(k%4)*500;Y=(k//4)*560;d.text((X,Y),f"{s+k} {v['ref']} rows {v['L']}\n{v['left'][0]} (L) + {v['right'][0]} (R)",fill='red',font=F)
        for e,x in enumerate((v['left'][1],v['right'][1])):
            try: m=Image.open(f'data/pairs/{x}.jpg').convert('RGB')
            except Exception: continue
            m.thumbnail((246,515));W.paste(m,(X+e*248,Y+42))
    W.save(f'results/label/pairs{s//8}.jpg',quality=90)
