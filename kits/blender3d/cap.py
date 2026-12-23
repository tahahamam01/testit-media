"""captions + labels + end card over the frames. python cap.py src_dir out_dir f0 f1 step"""
import sys,json,os,re
from PIL import Image,ImageDraw,ImageFont,ImageFilter
src,out,a,b,st=sys.argv[1],sys.argv[2],*map(int,sys.argv[3:6]); os.makedirs(out,exist_ok=True)
FP={w:(lambda s,w=w:ImageFont.truetype(f'inter{w}.ttf',s)) for w in(600,800)}
CAP=[(0,1.55,'put wheels on *two motors*,'),(1.6,3,'and you get a *robot*.'),(3.05,4.65,'except it just *sits there*.'),(4.75,6.45,'so give it a *battery*.'),(6.55,7.95,'now it *moves*...'),(8.05,9.25,"but it *can't stop*."),
(9.35,11.45,'so add a *motor driver*.'),(11.55,13.65,'now it can *stop*,|*reverse* and *turn*.'),(13.75,15.05,'but it has no idea *when*.'),(15.15,17.25,'so give it a *brain*.'),(17.35,19.15,'now it follows *your code*.'),(19.75,20.65,"but it's *blind*."),
(20.75,22.65,'so give it *eyes*.'),(22.8,24.0,'it *hears* the wall,'),(24.0,25.95,'stops, and *turns away*.'),(26.05,27.6,'*now* you got a robot.')]
LB=json.load(open('labels.json')); f1=FP[800](71); f2=FP[800](34)
out3=lambda x:1-(1-x)**3
def words(d,y,s,k):
    for line in s.split('|'):
        parts=[(p,i%2) for i,p in enumerate(line.split('*')) if p]; w=sum(f1.getlength(p) for p,_ in parts); x=540-w/2
        for p,h in parts:
            d.text((x,y),p,font=f1,fill=(255,212,45) if h else (255,255,255),stroke_width=9,stroke_fill=(16,24,32)); x+=f1.getlength(p)
        y+=94
def poly(d,x,y,s,fill,alt):
    x0=x
    L=[(92,'0 0 92 0 92 21 56.5 21 56.5 100 35.5 100 35.5 21 0 21'),(76,'0 0 76 0 76 21 21 21 21 39.5 70 39.5 70 60.5 21 60.5 21 79 76 79 76 100 0 100'),(80,'10 0 80 0 80 21 21 21 21 39.5 70 39.5 80 49.5 80 90 70 100 0 100 0 79 59 79 59 60.5 10 60.5 0 50.5 0 10'),(92,'0 0 92 0 92 21 56.5 21 56.5 100 35.5 100 35.5 21 0 21'),(21,'0 0 21 0 21 100 0 100'),(92,'0 0 92 0 92 21 56.5 21 56.5 100 35.5 100 35.5 21 0 21')]
    for i,(w,p) in enumerate(L):
        n=[float(v) for v in p.split()]; d.polygon([(x+n[j]*s,y+n[j+1]*s) for j in range(0,len(n),2)],fill=fill if i<4 else alt); x+=(w+17)*s
WM=(453+85)
mark=Image.new('RGBA',(1080*2,240)); poly(ImageDraw.Draw(mark),1080-WM*.42,60,.84,(255,255,255,90),(255,255,255,90)); mark=mark.resize((1080,120),Image.LANCZOS)
last=None
for f in range(a,b,st):
    t=f/24
    if f<662:
        im=Image.open(f'{src}/{f:04d}.jpg').convert('RGB').resize((1080,1920),Image.LANCZOS).filter(ImageFilter.UnsharpMask(2,60,2)).convert('RGBA')
        L=LB.get(str(f))
        if L:
            la=Image.new('RGBA',im.size); d=ImageDraw.Draw(la)
            for i,(n,px,py,(dx,dy)) in enumerate(L):
                if n=='MOTOR' and t>.8: continue
                w=f2.getlength(n)+44; cx=min(max(px+dx*120,w/2+30),1050-w/2); cy=py-dy*150
                d.line([(px,py),(cx,cy)],fill=(255,255,255,255),width=5); d.ellipse([px-11,py-11,px+11,py+11],fill=(255,212,45),outline=(255,255,255),width=4)
                d.rounded_rectangle([cx-w/2,cy-33,cx+w/2,cy+33],14,fill=(16,24,32,240)); d.rectangle([cx-w/2,cy-20,cx-w/2+7,cy+20],fill=(25,216,255)); d.text((cx+3,cy),n,font=f2,fill='white',anchor='mm')
            im.alpha_composite(la)
        for s,e,txt in CAP:
            if s<=t<e:
                k=out3(min(1,(t-s)/.16+(1 if s==0 else 0))); la=Image.new('RGBA',im.size); words(ImageDraw.Draw(la),1345+(1-k)*36,txt,k)
                if k<1: la.putalpha(la.getchannel('A').point(lambda v:int(v*k)))
                im.alpha_composite(la)
        im.alpha_composite(mark,(0,1585))
    else:
        q=t-662/24
        if last is None: last=Image.open(f'{src}/0661.jpg').convert('RGB').resize((270,480)).filter(ImageFilter.GaussianBlur(9)).resize((1080,1920),Image.BICUBIC)
        k=out3(min(1,q/.3)); im=Image.blend(last,Image.new('RGB',(1080,1920),(255,255,255)),.9*k).convert('RGBA')
        big=Image.new('RGBA',(2160,3840)); d=ImageDraw.Draw(big); o=(1-k)*80; s=2.9
        poly(d,1080-WM*s/2+0,1120+o,s,(17,22,28),(10,166,198))
        A=lambda y,x,sz,c,w=800:d.text((1080,y+o),x,font=FP[w](sz),fill=c,anchor='mm')
        A(1580,'wire it and code it yourself, free',104,(17,22,28)); A(1720,'testitlab.xyz',120,(10,140,168))
        d.rounded_rectangle([220,1960+o,1940,2500+o],120,fill=(17,22,28)); 
        F=FP[800](168); w=F.getlength('comment TESTIT'); x=1080-w/2; d.text((x,2150+o),'comment ',font=F,fill='white',anchor='lm'); d.text((x+F.getlength('comment '),2150+o),'TESTIT',font=F,fill=(25,216,255),anchor='lm'); A(2345,'for the free Arduino guide',108,(255,255,255))
        big=big.resize((1080,1920),Image.LANCZOS)
        if k<1: big.putalpha(big.getchannel('A').point(lambda v:int(v*k)))
        im.alpha_composite(big)
    im.convert('RGB').save(f'{out}/{f:04d}.jpg',quality=93)
