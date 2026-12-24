import json,numpy as np,subprocess,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image,ImageDraw,ImageFont
S=json.load(open('results/label/sample.json'));lab={int(k):v for k,v in json.load(open('results/label/labels.json')).items()};im=dict((a,b) for a,b in S['order']);num={o[0]:n for n,o in enumerate(S['order'])}
r=np.load('results/rates.npz');q=r['q'];z=np.load('data/midrash/pairs.npz');it=z['item']
P=[]
for i in S['strata']['prose_8plus']['idx']:
    a,b=[int(it[x]) for x in q[i,:2]];l=lab[a]+lab[b]
    if 'P' not in l or l in('MP','PM'): P.append((i,a,b,l))
need=sorted({x for p in P for x in p[1:3]})
def g(x):
    f=f'data/big/{x}.jpg'
    if not os.path.exists(f): subprocess.run(['curl','-sS','-f','-m','40','-o',f,f'https://images.lib.cam.ac.uk/iiif/{im[x]}.jp2/pct:22,25,50,45/620,/0/default.jpg'])
with ThreadPoolExecutor(5) as e: list(e.map(g,need))
F=ImageFont.load_default(size=18);w,h=490,400
for s in range(0,len(P),8):
    W=Image.new('RGB',(4*w,4*(h+24)),'white');d=ImageDraw.Draw(W)
    for k,(i,a,b,l) in enumerate(P[s:s+8]):
        for e,x in enumerate((a,b)):
            X=((k%2)*2+e)*w;Y=(k//2)*(h+24)
            try: m=Image.open(f'data/big/{x}.jpg').convert('RGB')
            except Exception: continue
            m=m.resize((w-6,int(m.height*(w-6)/m.width)));W.paste(m.crop((0,0,w-6,h)),(X,Y+22));d.text((X,Y),f"{chr(65+s+k)}{e+1} #{num[x]} {lab[x]} {im[x][6:-10]} run{q[i,4]}",fill='red',font=F)
    W.save(f'results/label/big{s//8}.jpg',quality=88)
print(len(P),len(need));[print(chr(65+k),num[a],num[b],l,q[i,2:5],r['runr'][i]) for k,(i,a,b,l) in enumerate(P)]
