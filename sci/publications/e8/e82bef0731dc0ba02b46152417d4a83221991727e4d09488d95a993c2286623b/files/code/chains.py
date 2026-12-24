"""Chains of consecutive confirmed line breaks. A break is confirmed when one line ends and the next line on the
page begins at the same word boundary (each within 2 letters)."""
import numpy as np
D='data/midrash/'
a=np.load(D+'aligned.npz');r=np.load('data/bible/ref.npz');wpos=r['wpos']
ids=np.array([x.split('_')[0] for x in open(D+'pages.txt').read().split('\n') if x]);uid,item=np.unique(ids,return_inverse=True)
def snap(x):
    i=np.clip(np.searchsorted(wpos,x),1,wpos.size-1);lo,hi=wpos[i-1],wpos[i]
    w=np.where(x-lo<hi-x,i-1,i);return w,np.abs(wpos[w]-x)
ok=(a['cost']<=.25*a['n'])&(a['n']>=8)
ws,ds=snap(a['start']);we,de=snap(a['end'])
i=np.arange(ok.size-1)
c=ok[i]&ok[i+1]&(a['page'][i]==a['page'][i+1])&(a['line'][i+1]==a['line'][i]+1)&(we[i]==ws[i+1])&(ds[i+1]<=2)&(de[i]<=2)
# chain: consecutive confirmed breaks
s=np.flatnonzero(c&~np.r_[False,c[:-1]]);e=np.flatnonzero(c&~np.r_[c[1:],False])+1
brk=ws[1:][c];cum=np.r_[0,np.cumsum(c)]
b0=cum[s];b1=cum[e];pg=a['page'][s]
k=(b1-b0)>=3
b0,b1,pg=b0[k],b1[k],pg[k]
first=brk[b0];last=brk[b1-1];good=last>first
b0,b1,pg,first,last=b0[good],b1[good],pg[good],first[good],last[good]
it=item[pg];n=b1-b0
# within one item keep the longest of overlapping chains (repeat photographs)
o=np.lexsort((-n,it));keep=np.zeros(n.size,bool);cur=-1;S=[]
for j in o:
    if it[j]!=cur: cur=it[j];S=[]
    if all(last[j]<x or first[j]>y for x,y in S): keep[j]=True;S.append((first[j],last[j]))
np.savez(D+'chains.npz',brk=brk,b0=b0[keep],b1=b1[keep],page=pg[keep],item=it[keep],uid=uid)
print('confirmed breaks',c.sum(),'chains',k.sum(),'after removing repeats',keep.sum(),'items',np.unique(it[keep]).size)
print('breaks per chain',np.quantile(n[keep],[.1,.5,.9,.99]))
