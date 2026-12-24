import json,sys,os
from PIL import Image,ImageDraw,ImageFont
o=json.load(open('results/label/sample.json'))['order'];a,b=int(sys.argv[1]),int(sys.argv[2]);C,R,w,h=8,5,248,300
F=ImageFont.load_default(size=20)
for s in range(a,b):
    W=Image.new('RGB',(C*w,R*h),'white');d=ImageDraw.Draw(W)
    for k in range(C*R):
        n=s*C*R+k
        if n>=len(o): break
        x,y=(k%C)*w,(k//C)*h;f=f'data/thumb/{o[n][1]}.jpg'
        if os.path.exists(f) and os.path.getsize(f)>500:
            m=Image.open(f).convert('RGB');m=m.resize((w-4,max(1,int(m.height*(w-4)/m.width))));W.paste(m.crop((0,0,w-4,h-4)),(x,y))
        d.rectangle((x,y,x+46,y+24),fill='yellow');d.text((x+2,y+1),str(n),fill='black',font=F)
    W.save(f'results/label/s{s:02d}.jpg',quality=88)
