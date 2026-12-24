import json,numpy as np,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
S=json.load(open('results/label/sample.json'));lab={int(k):v for k,v in json.load(open('results/label/labels.json')).items()};im=dict((a,b) for a,b in S['order']);num={o[0]:n for n,o in enumerate(S['order'])}
q=np.load('results/rates.npz')['q'];it=np.load('data/midrash/pairs.npz')['item'];u=set()
for k in('prose_all','prose_5to7'):
    for i in S['strata'][k]['idx']:
        ab=[int(it[x]) for x in q[i,:2]]
        if 'P' not in [lab[x] for x in ab]: u|={x for x in ab if lab[x]=='U'}
rng=np.random.default_rng(5);P=[x for x in lab if lab[x]=='P'];X=sorted(u,key=lambda x:num[x])+[P[i] for i in rng.choice(len(P),24,replace=False)]
def g(x):
    f=f'data/big/{x}.jpg'
    if not os.path.exists(f): subprocess.run(['curl','-sS','-f','-m','40','-o',f,f'https://images.lib.cam.ac.uk/iiif/{im[x]}.jp2/pct:22,25,50,45/620,/0/default.jpg'])
with ThreadPoolExecutor(5) as e: list(e.map(g,X))
F=ImageFont.load_default(size=18);w,h=400,300
for s in range(0,len(X),25):
    W=Image.new('RGB',(5*w,5*h),'white');d=ImageDraw.Draw(W)
    for k,x in enumerate(X[s:s+25]):
        try: m=Image.open(f'data/big/{x}.jpg').convert('RGB')
        except Exception: continue
        m=m.resize((int(m.width*.85),int(m.height*.85)));c=(m.width-w)//2;W.paste(m.crop((max(c,0),0,max(c,0)+w-4,h-4)),(k%5*w,k//5*h));d.rectangle((k%5*w,k//5*h,k%5*w+52,k//5*h+22),fill='yellow');d.text((k%5*w+3,k//5*h),str(num[x]),fill='black',font=F)
    W.save(f'results/label/audit{s//25}.jpg',quality=88)
print('unclear',len(u),[num[x] for x in X])
