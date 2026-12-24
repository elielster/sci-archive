import json,numpy as np
from scipy.stats import beta
S=json.load(open('results/label/sample.json'));lab={int(k):v for k,v in json.load(open('results/label/labels.json')).items()};num={n:o[0] for n,o in enumerate(S['order'])}
for n in [38,160,165,213,234,285,320,325,382,395,417,421,422,431,443,447,468,571,577,586,612,624,650,106,531,548,703,135,646]: lab[num[n]]='P'
for n in (41,254): lab[num[n]]='M'
json.dump({str(k):v for k,v in lab.items()},open('results/label/labels_final.json','w'))
q=np.load('results/rates.npz')['q'];it=np.load('data/midrash/pairs.npz')['item']
def cnt(k,f=lambda r:True):
    i=[i for i in S['strata'][k]['idx'] if f(q[i])];l=[''.join(sorted(lab[int(it[x])] for x in q[j,:2])) for j in i]
    return len(i),l.count('MM'),sum(('P' not in x) and x!='MM' for x in l),l
cp=lambda k,n:(beta.ppf(.025,k,n-k+1) if k else 0,beta.ppf(.975,k+1,n-k))
rng=np.random.default_rng(0);N=S['strata']['prose_all']['total']
n,mm,u,l=cnt('prose_all');print('random prose pairs: n',n,'MM',mm,'unclear',u,'any print',n-mm-u,'share print',(n-mm-u)/n,cp(n-mm-u,n))
n5,m5,u5,_=cnt('prose_5to7');n8,m8,u8,_=cnt('prose_8plus');T5=S['strata']['prose_5to7']['total']
print('5-7: n',n5,'MM',m5,'unclear',u5,'of total',T5,'| 8+: n',n8,'MM',m8,'unclear',u8)
f=rng.beta(mm+.5,n-mm+.5,20000)*N;a5=rng.beta(m5+.5,n5-m5+.5,20000)*T5;a8=rng.gamma(m8+.5,1,20000)
q3=lambda x:np.round(100*np.quantile(x,[.5,.025,.975]),2)
print('handwritten pairs est',np.quantile(f,[.5,.025,.975]).round());print('rate >=5 %',q3((a5+a8)/f),'rate >=8 %',q3(a8/f))
pr=N*(n-mm-u)/n;print('pairs with print: rate>=8 %',100*(n8-m8-u8)/pr, 'PP only',100*sum(x=='PP' for x in cnt('prose_8plus')[3])/(N*sum(x=='PP' for x in l)/n))
m=q[S['strata']['prose_8plus']['idx']];print('max run among MM',max(q[i,4] for i in S['strata']['prose_8plus']['idx'] if all(lab[int(it[x])]=='M' for x in q[i,:2])))
g=lambda r:r[2]>=10;print('comparable>=10: random',cnt('prose_all',g)[:3],'8+',cnt('prose_8plus',g)[:3])
