"""captions + labels + end card over the frames. python cap.py src_dir out_dir f0 f1 step"""
import sys,json,os,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,out,a,b,st=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); os.makedirs(out,exist_ok=True)
FP={w:(lambda s,w=w:ImageFont.truetype(f'inter{w}.ttf',s)) for w in(600,800)}
CAP=[(0,1.85,'this is a|*ferris wheel*.'),(1.92,3.78,'but it *can\'t turn*.'),(3.82,5.36,'so add a *motor*.'),(7.35,9.3,'but it *can\'t stop*!'),(9.4,11.2,'so add a *button*.')]
LB=json.load(open('labels.json')); f1=FP[800](84); f2=FP[800](34)
out3=lambda x:1-(1-x)**3
def words(d,y,s,k):
    for line in s.split('|'):
        parts=[(p,i%2) for i,p in enumerate(line.split('*')) if p]; w=sum(f1.getlength(p) for p,_ in parts); x=540-w/2
        for p,h in parts:
            d.text((x,y),p,font=f1,fill=(120,240,255) if h else (255,255,255),stroke_width=9,stroke_fill=(16,24,32)); x+=f1.getlength(p)
        y+=94
def poly(d,x,y,s,fill,alt):
    x0=x
    L=[(92,'0 0 92 0 92 21 56.5 21 56.5 100 35.5 100 35.5 21 0 21'),(76,'0 0 76 0 76 21 21 21 21 39.5 70 39.5 70 60.5 21 60.5 21 79 76 79 76 100 0 100'),(80,'10 0 80 0 80 21 21 21 21 39.5 70 39.5 80 49.5 80 90 70 100 0 100 0 79 59 79 59 60.5 10 60.5 0 50.5 0 10'),(92,'0 0 92 0 92 21 56.5 21 56.5 100 35.5 100 35.5 21 0 21'),(21,'0 0 21 0 21 100 0 100'),(92,'0 0 92 0 92 21 56.5 21 56.5 100 35.5 100 35.5 21 0 21')]
    for i,(w,p) in enumerate(L):
        n=[float(v) for v in p.split()]; d.polygon([(x+n[j]*s,y+n[j+1]*s) for j in range(0,len(n),2)],fill=fill if i<4 else alt); x+=(w+17)*s
WM=(453+85)
mark=Image.new('RGBA',(1080*2,240)); poly(ImageDraw.Draw(mark),1080-WM*.42,60,.84,(255,255,255,85),(255,255,255,85)); mark=mark.resize((1080,120),Image.LANCZOS)
DM=Image.new('RGBA',mark.size,(20,40,70,0)); DM.putalpha(mark.getchannel('A').point(lambda v:int(v*.8)))
last=None
for f in (eval(sys.argv[6]) if len(sys.argv)>6 else range(a,b,st)):
    t=f/24
    if f<341:
        im=Image.open(f'{src}/{f:04d}.jpg').convert('RGB').resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)).convert('RGBA')
        L=LB.get(str(f))
        if L:
            la=Image.new('RGBA',im.size); d=ImageDraw.Draw(la)
            for i,(n,px,py,(dx,dy)) in enumerate(L):
                pass
                w=f2.getlength(n)+44; cx=min(max(px+dx*120,w/2+30),1050-w/2); cy=py-dy*150
                d.line([(px,py),(cx,cy)],fill=(255,255,255,255),width=5); d.ellipse([px-11,py-11,px+11,py+11],fill=(255,212,45),outline=(255,255,255),width=4)
                d.rounded_rectangle([cx-w/2,cy-33,cx+w/2,cy+33],14,fill=(16,24,32,240)); d.rectangle([cx-w/2,cy-20,cx-w/2+7,cy+20],fill=(25,216,255)); d.text((cx+3,cy),n,font=f2,fill='white',anchor='mm')
            im.alpha_composite(la)
        for s,e,txt in CAP:
            if s<=t<e:
                k=out3(min(1,(t-s)/.16+(1 if s==0 else 0))); la=Image.new('RGBA',im.size); words(ImageDraw.Draw(la),262+(1-k)*36,txt,k)
                if k<1: la.putalpha(la.getchannel('A').point(lambda v:int(v*k)))
                im.alpha_composite(la)
        im.alpha_composite(DM if t<8.3 else mark,(0,1715))
    else:
        q=t-341/24
        if last is None: last=Image.open(f'{src}/0340.jpg').convert('RGB').resize((270,480)).filter(ImageFilter.GaussianBlur(9)).resize((1080,1920),Image.BICUBIC)
        k=out3(min(1,q/.3)); im=Image.blend(last,Image.new('RGB',(1080,1920),(255,255,255)),.9*k).convert('RGBA')
        big=Image.new('RGBA',(2160,3840)); d=ImageDraw.Draw(big); o=(1-k)*80; s=2.9
        poly(d,1080-WM*s/2+0,1120+o,s,(17,22,28),(10,166,198))
        A=lambda y,x,sz,c,w=800:d.text((1080,y+o),x,font=FP[w](sz),fill=c,anchor='mm')
        A(1580,'build it free in your browser',104,(17,22,28)); A(1720,'testitlab.xyz',120,(10,140,168))
        d.rounded_rectangle([220,1960+o,1940,2500+o],120,fill=(17,22,28)); 
        F=FP[800](168); w=F.getlength('comment TESTIT'); x=1080-w/2; d.text((x,2150+o),'comment ',font=F,fill='white',anchor='lm'); d.text((x+F.getlength('comment '),2150+o),'TESTIT',font=F,fill=(25,216,255),anchor='lm'); A(2345,'for the free Arduino guide',108,(255,255,255))
        big=big.resize((1080,1920),Image.LANCZOS)
        if k<1: big.putalpha(big.getchannel('A').point(lambda v:int(v*k)))
        im.alpha_composite(big)
    im.convert('RGB').save(f'{out}/{f:04d}.jpg',quality=93)
