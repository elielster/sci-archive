import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':11,'font.family':'DejaVu Sans'})
f,(a,b)=plt.subplots(1,2,figsize=(12,4.6),gridspec_kw=dict(wspace=.45))
n=['Handwritten prose','Prose, both printed','Mezuzah text\n(handwritten)'];v=[.31,6.65,15.2];c=['#2a6f97','#b5651d','#7a5195']
a.barh(n[::-1],v[::-1],color=c[::-1],height=.55);a.errorbar([.31],[2],xerr=[[.19],[.40]],color='#222',capsize=4)
for y,(x,t) in enumerate(zip(v[::-1],['15.2%','about 6.7%','0.3% (0.1 to 0.7)'])): a.text(x+(.65 if y==2 else .25),y,t,va='center')
a.set_xlim(0,19);a.set_xlabel('Pairs of different copies that share\n8 or more line breaks in a row (%)');a.set_title('A. How often a lookalike passes',loc='left',fontweight='bold')
x=[3,4,5,6,8];r=[91,47,23,14,6];d=[[3,2,0,0,0],[5,2,1,1,0],[160,24,5,2,0],[605,122,35,14,0]]
lo=[min(k[i] for k in d) for i in range(5)];hi=[max(k[i] for k in d) for i in range(5)]
b.fill_between(x,lo,hi,color='#bbb',alpha=.6,label='Four decoy searches (range)');b.plot(x,r,'o-',color='#2a6f97',lw=2,label='Join search')
b.set_yscale('symlog',linthresh=1);b.set_yticks([0,1,10,100,600],['0','1','10','100','600']);b.set_ylim(0,900);b.set_xticks(x)
b.set_xlabel('Rows that must fit, one after the other');b.set_ylabel('Prose pairs found');b.legend(frameon=False,loc='upper right');b.set_title('B. How many rows are enough',loc='left',fontweight='bold')
for q in(a,b): q.spines[['top','right']].set_visible(False)
f.savefig('draft/files/lookalikes.png',dpi=160,bbox_inches='tight',facecolor='white')
