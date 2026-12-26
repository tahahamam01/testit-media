import random
import bpy, sys, math, json, os
from mathutils import Vector, Quaternion
FPS=24
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; C=bpy.context.collection
def rgb(h): 
    v=[int(h[i:i+2],16)/255 for i in (1,3,5)]; return [((x+.055)/1.055)**2.4 if x>.04045 else x/12.92 for x in v]+[1]
def mat(n,h,r=.45,m=0,e=0,coat=0,a=1):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=rgb(h); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Alpha'].default_value=a
    if e: b.inputs['Emission Color'].default_value=rgb(h); b.inputs['Emission Strength'].default_value=e
    return M
CY=mat('cy','#12b8d6',.35,coat=.4); YE=mat('ye','#ffbf1f',.4,coat=.2); BK=mat('bk','#17191d',.5); RU=mat('ru','#1b1c1f',.8); SI=mat('si','#cfd5da',.25,1)
WH=mat('wh','#f3f5f6',.5); BL=mat('bl','#1677c8',.35,coat=.5); TE=mat('te','#0a8ea6',.35,coat=.5); RE=mat('re','#ff4a4a',.4,coat=.3); GR=mat('gr','#2fce8b',.4,coat=.3); PU=mat('pu','#8b78ff',.4,coat=.3); GO=mat('go','#e2b04a',.3,1); MESH=mat('mesh','#2b3036',.6,.6); ORG=mat('or','#ff8a3c',.4,coat=.3)
LEDON=mat('led','#3dff9a',.3,e=9); RING=mat('ring','#19d8ff',.4,e=3.5)
def fin(o,M,p=None,bev=0,seg=3,smooth=True):
    if o.name not in C.objects: C.objects.link(o)
    if M: o.data.materials.append(M)
    if bev:
        b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=seg; b.limit_method='ANGLE'
    if smooth and o.type=='MESH':
        for f in o.data.polygons: f.use_smooth=True
        if bev: o.modifiers.new('w','WEIGHTED_NORMAL')
    if p: o.parent=p
    return o
def box(sx,sy,sz,loc,M,p=None,bev=.04,rot=(0,0,0)):
    x,y,z=sx/2,sy/2,sz/2; m=bpy.data.meshes.new('b')
    m.from_pydata([(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)],[],[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)])
    o=bpy.data.objects.new('b',m); o.location=loc; o.rotation_euler=rot; return fin(o,M,p,bev)
def cyl(r,h,loc,M,p=None,axis='z',bev=.02,n=48,r2=None):
    m=bpy.data.meshes.new('c'); r2=r if r2 is None else r2; V=[];F=[]
    for i in range(n):
        a=2*math.pi*i/n; V+= [(r*math.cos(a),r*math.sin(a),-h/2),(r2*math.cos(a),r2*math.sin(a),h/2)]
    for i in range(n):
        j=(i+1)%n; F.append((2*i,2*j,2*j+1,2*i+1))
    F.append([2*i for i in range(n)][::-1]); F.append([2*i+1 for i in range(n)]); m.from_pydata(V,[],F)
    o=bpy.data.objects.new('c',m); o.location=loc; o.rotation_euler={'z':(0,0,0),'y':(math.pi/2,0,0),'x':(0,math.pi/2,0)}[axis]; return fin(o,M,p,bev,2)
def ball(r,loc,M,p=None):
    import bmesh
    m=bpy.data.meshes.new('s'); b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=32,v_segments=16,radius=r); b.to_mesh(m); b.free()
    o=bpy.data.objects.new('s',m); o.location=loc; return fin(o,M,p)
def empty(p=None,loc=(0,0,0)):
    o=bpy.data.objects.new('e',None); C.objects.link(o); o.location=loc; o.parent=p; return o
def text(s,size,loc,M,p,rot=(0,0,0)):
    c=bpy.data.curves.new('t','FONT'); c.body=s; c.size=size; c.extrude=.004; c.align_x='CENTER'; c.align_y='CENTER'
    try: c.font=FONT
    except Exception: pass
    o=bpy.data.objects.new('t',c); o.location=loc; o.rotation_euler=rot; C.objects.link(o); o.data.materials.append(M); o.parent=p; return o
def wire(pts,M,p,r=.032):
    c=bpy.data.curves.new('w','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; c.use_fill_caps=True; s=c.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for b,q in zip(s.bezier_points,pts): b.co=q; b.handle_left_type=b.handle_right_type='AUTO'
    c.bevel_factor_mapping_end='SPLINE'; o=bpy.data.objects.new('w',c); C.objects.link(o); o.data.materials.append(M); o.parent=p; return o
FONT=bpy.data.fonts.load(os.path.abspath('inter800.ttf'))
u=lambda t,a,b:max(0,min(1,(t-a)/(b-a))); mix=lambda a,b,k:a+(b-a)*k
def group(name_loc,fn):
    g=empty(None,name_loc); fn(g); return g
def recol(M,a,b,k):
    A,B=rgb(a),rgb(b); M.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=[A[i]+(B[i]-A[i])*k for i in range(4)]
from mathutils import noise
import bmesh
import numpy as np
bs=lambda M:M.node_tree.nodes['Principled BSDF']
TRK=mat('trk','#ff6a1f',.32,coat=.6); TRD=mat('trd','#d94e10',.4,coat=.4); GLS=mat('gls','#173a5e',.12,coat=.8); BLD=mat('bld','#14c4e4',.3,coat=.6); YEL=mat('yel','#ffc81f',.4,coat=.3); DK=mat('dk','#23262c',.55); ASP=mat('asp','#59616e',.85); PINK=mat('pink','#ff8fc0',.35,coat=.5); CREAM=mat('cream','#fff1dc',.4,coat=.3); CONE=mat('cone','#e2a04e',.7); BEAC=mat('beac','#ffb02e',.3,e=2.5); HL=mat('hl','#fff3c9',.3,e=1.6); WIN=mat('win','#ffd16b',.5,e=1.1); PINE=mat('pine','#1f8f6b',.8); TRUNK=mat('trunk','#80553a',.8); BRN=mat('brn','#6b3f24',.5); DOOR=mat('door','#7a4a33',.6)
SNOW=mat('snow','#e6eefa',.75); nt=SNOW.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=5; nz.inputs['Detail'].default_value=4; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.08
nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],bs(SNOW).inputs['Normal'])
BX=5.4  # the speed bump
# ---------- snow fields ----------
def field(x0,x1,y0,y1,s,fn):
    xs=np.arange(x0,x1+s/2,s); ys=np.arange(y0,y1+s/2,s); X,Y=np.meshgrid(xs,ys,indexing='ij'); nx,ny=X.shape; I=np.arange(nx*ny).reshape(nx,ny)
    F=np.stack([I[:-1,:-1],I[1:,:-1],I[1:,1:],I[:-1,1:]],-1).reshape(-1,4); m=bpy.data.meshes.new('f'); m.from_pydata(np.stack([X,Y,fn(X,Y)],-1).reshape(-1,3).tolist(),[],F.tolist())
    return fin(bpy.data.objects.new('f',m),SNOW),X,Y
nn=lambda X,Y:.5*np.sin(X*1.3+.7*np.sin(Y*1.1))*np.cos(Y*1.7+.5*np.sin(X*.8))+.3*np.sin(X*3.1+Y*2.3)+.2*np.sin(X*5.3-Y*4.1)
ss=lambda a:np.clip(a,0,1)**2*(3-2*np.clip(a,0,1))
def base(X,Y):
    A=np.abs(Y); return mix(.47+.08*ss((X-.2)/2.6)*ss((2.0-A)/.4),.52+.05*(A-2)+.012*(A-2)**2,ss((A-1.7)/.6))+.055*nn(X,Y)
field(-46,30,2.15,24,.22,base); field(-46,30,-24,-2.15,.22,base)
RF,RX,RY=field(-24,18,-2.25,2.25,.06,base); RB=base(RX,RY); RN=nn(RX*1.7,RY*1.7)
box(80,4.6,.2,(-8,0,-.1),ASP,None,0)
for x in np.arange(-23,18,1.7): box(.8,.12,.012,(x,0,.006),WH,None,0)
for i in range(10):   # speed bump, striped
    o=cyl(.36,.36,(BX,-1.62+.36*i,0),YEL if i%2 else DK,None,'y',.0,40); o.scale=(1,.62,1)
hump=lambda x:.2*math.exp(-((x-BX)/.42)**2)
# ---------- face helpers ----------
def face(p,xs,y,z,r,mz,mw,th):
    E=[]
    for x in xs:
        e=empty(p,(x,y,z)); q=ball(r,(0,0,0),WH,e); q.scale=(.95,.42,1.12); q=ball(r*.6,(0,-r*.32,0),BK,e); q.scale=(.9,.5,1.1); g=ball(r*.17,(r*.2,-r*.6,r*.25),WH,e); E.append((e,q,g))
    return E,wire([(-mw+mw/2*i,y,mz) for i in range(5)],BK,p,th)
def setface(E,m,y,mz,mw,sm,op,lx,lz,r):
    for i,b in enumerate(m.data.splines[0].bezier_points): x=-mw+mw/2*i; b.co=(x*(1+.12*max(0,sm)),y,mz+mw*.55*sm*((x/mw)**2-.5))
    for e,q,g in E: e.scale=(1,1,max(.08,op)); q.location=(lx*r*.38,-r*.32,lz*r*.4); g.location=(lx*r*.38+r*.2,-r*.62,lz*r*.4+r*.24)
def mkwheel(p,x,y,r,w,M):
    e=empty(p,(x,y,r)); cyl(r,w,(0,0,0),RU,e,'y',.07,48); cyl(r*.58,w+.04,(0,0,0),M,e,'y',.03,32)
    for i in range(5): a=i*2*math.pi/5; cyl(r*.12,w+.06,(r*.36*math.cos(a),0,r*.36*math.sin(a)),DK,e,'y',.0,14)
    for i in range(16): a=i*2*math.pi/16; box(.07,w-.02,.07,(r*math.cos(a),0,r*math.sin(a)),RU,e,.015,(0,-a,0))
    return e
# ---------- truck, forward = +x ----------
truck=empty(); wh=[mkwheel(truck,x,y,.5,.36,YEL) for x in(-1.05,1.0) for y in(-.86,.86)]; bod=empty(truck)
box(3.2,1.2,.2,(0,0,.62),DK,bod,.04); cab=box(1.25,1.9,1.62,(.98,0,1.6),TRK,bod,.2); box(1.0,1.6,.1,(.95,0,2.42),TRD,bod,.05)
box(.06,1.5,.62,(1.6,0,1.92),GLS,bod,.1); box(.16,2.0,.24,(1.6,0,.82),DK,bod,.05)
for s in(-1,1):
    box(.62,.05,.5,(.98,s*.95,1.92),GLS,bod,.08); cyl(.15,.08,(1.62,s*.74,1.2),HL,bod,'x',.02); box(.1,.2,.3,(1.45,s*1.12,1.9),DK,bod,.04)
    for x in(1.0,-1.05): box(1.15,.3,.1,(x,s*.86,1.1),TRD,bod,.05)
beac=cyl(.15,.24,(.8,0,2.58),BEAC,bod,bev=.06)
box(1.95,1.9,.1,(-.65,0,.98),TRD,bod,.03); box(1.95,.08,.26,(-.65,.95,1.12),TRK,bod,.03); box(1.95,.08,.26,(-.65,-.95,1.12),TRK,bod,.03); box(.08,1.9,.26,(-1.62,0,1.12),TRK,bod,.03)
fT=empty(bod,(1.62,0,0)); fT.rotation_euler=(0,0,math.pi/2); eT,mT=face(fT,(-.34,.34),-.02,1.92,.3,1.2,.24,.035)
# snow cap that lands on the cab
cap=empty()
for a,b,r in((0,0,.62),(.28,.45,.42),(-.2,-.5,.45),(.15,-.3,.4),(-.25,.35,.42)): q=ball(r,(a,b,0),SNOW,cap); q.scale=(1,1,.62)
# blade, hinge at the front of the chassis
PV=Vector((1.6,0,.6)); hinge=empty(bod,PV); blade=empty(hinge)
def curved(w,z0,z1,x0,M,dx=0):
    n=12; V=[];F=[]
    for k in range(n+1):
        z=mix(z0,z1,k/n); q=(z+.56)/.94; x=x0-.2*math.sin(math.pi*min(1,max(0,q)))+dx
        V+=[(x,-w,z),(x,w,z),(x-.07,-w,z),(x-.07,w,z)]
    for k in range(n): i=4*k; F+=[(i,i+1,i+5,i+4),(i+2,i+6,i+7,i+3),(i,i+4,i+6,i+2),(i+1,i+3,i+7,i+5)]
    F+=[(0,2,3,1),(4*n,4*n+1,4*n+3,4*n+2)]; m=bpy.data.meshes.new('bl'); m.from_pydata(V,[],F); return fin(bpy.data.objects.new('bl',m),M,blade,.012)
curved(1.42,-.54,.38,.86,BLD); curved(1.44,-.57,-.42,.875,YEL); curved(1.44,.30,.4,.875,WH)
for s in(-1,1): box(.8,.13,.13,(.36,s*.45,-.05),SI,blade,.03); cyl(.1,.2,(.0,s*.45,-.05),DK,blade,'y')
# servo + horn + link
SV=Vector((1.86,-.62,1.24)); srv=empty(bod,SV); box(.46,.24,.42,(0,0,0),BL,srv,.03); box(.64,.24,.05,(0,0,.1),BL,srv,.01); cyl(.1,.09,(.1,-.16,.06),BL,srv,'y',.01); cyl(.045,.1,(.1,-.23,.06),WH,srv,'y',.005,20)
horn=empty(srv,(.1,-.27,.06)); box(.42,.05,.09,(.17,0,0),WH,horn,.03); cyl(.075,.06,(0,0,0),WH,horn,'y',.01,24)
link=wire([(0,0,0),(0,0,1)],SI,bod,.025)
# uno + battery in the bed
UL=Vector((-1.4,0,1.04)); uno=empty(bod,UL); US=.84; uno.scale=(US,)*3
def mkuno(uno,TOP=-.2):
    box(1.45,1.35,.07,(.85,0,TOP+.27),TE,uno,.03)
    box(1.05,.11,.17,(.95,.58,TOP+.38),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.38),BK,uno,.012)
    box(.36,.34,.24,(.24,.28,TOP+.42),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.42),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.35),BK,uno,.012)
    text('UNO',.27,(.98,.13,TOP+.312),WH,uno)
mkuno(uno); led=ball(.05,(.62,.32,.13),LEDON,uno)
bat=empty(bod,(-1.34,0,1.03)); 
hd=lambda i:Vector((UL.x+US*(.625+i*.061),-.58*US,UL.z+.23)); dd=lambda i:Vector((UL.x+US*(.455+i*.058),.58*US,UL.z+.23))
sb=SV+Vector((-.2,-.05,-.16))
def lead(i,end,M,over):
    z=1.52-.055*i; o=Vector((0,-.02*i,0)); return wire([sb+Vector((0,-.03,.0-.04*i)),Vector((1.5,-1.02,z-.02))+o,Vector((.9,-1.04,z))+o,Vector((.28,-1.0,z))+o]+over+[end],M,bod,.022)
wS=[lead(0,dd(8),ORG,[Vector((-.35,-.3,1.72)),Vector((-.72,.3,1.6))]),lead(1,hd(4),RE,[Vector((-.2,-.8,1.5))]),lead(2,hd(5),BRN,[Vector((-.15,-.86,1.42))])]
# ---------- ice cream van ----------
van=empty(); vw=[mkwheel(van,x,y,.4,.3,WH) for x in(-.95,.95) for y in(-.72,.72)]; vb=empty(van)
box(2.9,1.7,1.0,(0,0,.98),PINK,vb,.16); box(2.7,1.62,.95,(-.08,0,1.75),CREAM,vb,.2); box(.06,1.3,.55,(1.28,0,1.78),GLS,vb,.08); box(1.2,.05,.5,(-.3,-.82,1.8),GLS,vb,.05); box(1.4,.5,.06,(-.3,-1.0,2.14),PINK,vb,.02)
cyl(.03,.6,(-.1,0,2.5),CONE,vb,bev=0,r2=.27,n=30); ball(.31,(-.1,0,2.9),PINK,vb); ball(.24,(-.1,0,3.22),CREAM,vb); ball(.07,(-.1,0,3.48),RE,vb)
for s in(-1,1): cyl(.12,.06,(1.46,s*.6,.95),HL,vb,'x',.02)
fV=empty(vb,(1.32,0,0)); fV.rotation_euler=(0,0,math.pi/2); eV,mV=face(fV,(-.28,.28),-.02,1.78,.24,1.12,.18,.03); mV.location.y=-.15
# ---------- village ----------
def prism(w,d,h,loc,M,rot,p=None):  # ridge along x
    V=[(-w/2,-d/2,0),(w/2,-d/2,0),(w/2,d/2,0),(-w/2,d/2,0),(-w/2,0,h),(w/2,0,h)]; m=bpy.data.meshes.new('p'); m.from_pydata(V,[],[(0,3,2,1),(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5)]); o=bpy.data.objects.new('p',m); o.location=loc; return fin(o,M,p,.12,3)
def house(x,y,w,h,M,s):   # s = side the front looks to (-1 -> toward -y)
    g=empty(None,(x,y,.35)); g.rotation_euler=(0,0,0 if s<0 else math.pi)
    box(w,2.6,h,(0,0,h/2),M,g,.05); prism(w+.05,2.65,1.5,(0,0,h),M,0,g); r=prism(w+.6,3.3,1.75,(0,0,h+.04),SNOW,0,g)
    for q in(-1,1): 
        box(.62,.06,.72,(q*w*.27,-1.31,h*.62),WH,g,.02); box(.48,.08,.58,(q*w*.27,-1.32,h*.62),WIN,g,.01); box(.7,.2,.1,(q*w*.27,-1.36,h*.62-.4),SNOW,g,.04)
        box(.08,.55,.65,(w/2,q*.6,h*.6),WIN,g,.01)
    box(.6,.08,1.1,(0,-1.31,.55),DOOR,g,.03); box(.45,.45,1.1,(w*.28,.5,h+1.5),DOOR,g,.03); box(.6,.6,.16,(w*.28,.5,h+2.1),SNOW,g,.07)
def pine(x,y,s):
    g=empty(None,(x,y,.45)); g.scale=(s,s,s); cyl(.14,.6,(0,0,.2),TRUNK,g,n=12)
    for i in range(3): r=1.0-.25*i; z=.75+.72*i; cyl(r,.95,(0,0,z),PINE,g,bev=.03,n=14,r2=.1); cyl(r*.72,.62,(0,0,z+.25),SNOW,g,bev=.04,n=14,r2=.06)
HC=[mat(f'h{i}',c,.7) for i,c in enumerate(('#ff8a78','#ffd062','#7fd1b0','#8fb6f2','#f6a5bd','#fff0dc'))]
for i,x in enumerate((-31,-26.5,-22,-17.5,-13,-8.5,-4,.5,5,9.5)): house(x,5.6+.7*(i%2),3.1,2.1+.5*(i*2%3),HC[i%6],-1)
for i,x in enumerate((-31,-26,-21,-16.4,-11.6)): house(x,-6.0-.6*(i%2),3.1,2.2+.4*(i%3),HC[(i*2+3)%6],1)
for x,y,s in((-1.8,3.3,.75),(7.3,3.5,.8),(-10.9,3.3,.8),(2.8,3.4,.6),(-8.2,-4.0,.8),(-14,-3.7,.7),(-19.5,3.4,.8),(-6,8.8,1.7),(3,9.3,1.8),(-15,9,1.7),(-24,-3.6,.8),(11.8,3.4,.7),(12,9,1.8)): pine(x,y,s)
for x,y,r,z in((-52,-16,17,-7),(-56,6,20,-8),(-50,26,17,-6),(-30,32,14,-5),(-10,34,14,-5)): ball(r,(x,y,z),SNOW).scale=(1,1,.75)
# a snowman by the road
sm=empty(None,(5.9,2.95,.5)); sm.rotation_euler=(0,0,.35)
for r,z in((.48,.3),(.35,.95),(.27,1.45)): ball(r,(0,0,z),SNOW,sm)
cyl(.05,.36,(.33,-.05,1.45),ORG,sm,'x',0,14,r2=.008)
for y in(-.1,.1): ball(.04,(.24,y,1.54),BK,sm)
cyl(.3,.04,(0,0,1.68),DK,sm,n=30); cyl(.19,.3,(0,0,1.84),DK,sm,n=30); cyl(.3,.12,(0,0,1.2),RE,sm,bev=.05,n=30)
random.seed(3); flakes=[(ball(random.choice((.025,.035,.045)),(0,0,0),WH),random.uniform(-7,7),random.uniform(-4.5,4.5),random.uniform(0,9),random.uniform(.7,1.3),random.uniform(0,6)) for _ in range(110)]
bits=[(ball(random.uniform(.05,.13),(0,0,0),SNOW),random.random(),random.choice((-1,1)),random.uniform(.5,1.4),random.uniform(1.8,3.6),random.uniform(-1,1)) for _ in range(46)]
# ---------- light ----------
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
KL=light((8,-7,7),(0,0,1),5,520,(1,.93,.84))
sl=bpy.data.lights.new('sun','SUN'); sl.angle=.04; sl.energy=2.7; sl.color=(1,.86,.68); so=bpy.data.objects.new('sun',sl); C.objects.link(so); so.rotation_euler=(-Vector((.35,-.8,.62))).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; WN=wd.node_tree; tc=WN.nodes.new('ShaderNodeTexCoord'); sx=WN.nodes.new('ShaderNodeSeparateXYZ'); rp=WN.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements.new(.12)
for e,(p,c) in zip(rp.color_ramp.elements,((0,'#ffdcc2'),(.13,'#a9dcf5'),(.5,'#4aa8ea'))): e.position=p; e.color=rgb(c)
WN.links.new(tc.outputs['Generated'],sx.inputs[0]); WN.links.new(sx.outputs[2],rp.inputs[0]); WN.links.new(rp.outputs[0],WN.nodes['Background'].inputs[0]); WN.nodes['Background'].inputs[1].default_value=.8
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
io=lambda x:x*x*(3-2*x); out=lambda x:1-(1-x)**3
def snap(t,a,d=.42):
    k=u(t,a,a+d)-1; return max(0,-(k*k*(2.5*k+1.5)))
def vis(o,v):
    for q in [o]+list(o.children_recursive): q.hide_render=not v
END=12.4; ZOOM=.76
def look(loc,to,lens,f=None,fst=5):
    cam.location=loc; d=Vector(to)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens*ZOOM; cam.data.dof.focus_distance=(Vector(f or to)-Vector(loc)).length; cam.data.dof.aperture_fstop=fst/10
def keys(t,K,e=io):
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b: return mix(x,y,e(u(t,a,b)))
    return K[-1][1]
HIT=5.5
def X(t):
    if t<1.5: return mix(-3.0,-1.05,out(u(t,0,1.5)))
    if t<2.95: return -1.05+.28*u(t,1.5,2.4)+.05*math.sin(t*22)*(1.55<t<2.55)
    if t<4.0: return mix(-.77,-2.5,io(u(t,2.95,3.4)))
    if t<HIT: q=u(t,4.0,HIT); return mix(-2.5,2.72,q**1.5)
    if t<7: return 2.72-.45*u(t,HIT,HIT+.25)+.45*u(t,6.05,6.3)**2-.4*u(t,6.3,6.6)
    if t<8.55: return 2.32
    if t<9.85: return mix(2.32,6.4,io(u(t,8.55,9.95)))
    return 6.0+(t-9.85)*1.75
def lift(t): return math.radians(28)*keys(t,[(0,0),(8.1,0),(8.45,1),(9.5,1),(9.75,0)])
def pose(t):
    L=[]; x=X(t); has=t>=3.3; bxf=x+2.46
    fr=0 if t<4.0 else (max(0,bxf-.02) if t<HIT else (mix(5.16,6.3,out(u(t,HIT,HIT+.3))) if t<9.4 else max(6.3,bxf)))
    # snow on the road
    A=np.abs(RY); cl=ss((fr-RX)/.3+.5)*ss((1.72-A-.05*RN)/.34)
    H=RB*(1-cl)+(-.05)*cl+.30*ss((fr-RX)/.6)*np.exp(-((A-1.82)/.24)**2)*(1+.3*RN)
    H=np.where((RX>-.4)|(A>1.5),H,H)
    pile=0
    if 4.15<t<HIT: pile=.24*u(t,4.5,5.0)
    if t>=9.75: pile=.2*u(t,9.75,10.1)
    if t<4.1: pile=.22*u(t,.7,2.2)*(1-u(t,3.0,3.3)); H=H+pile*np.exp(-((RX-(x+2.0))/.35)**2)*np.exp(-(RY/1.1)**4)*ss((RX-x-1.68)/.1)
    else: H=H+pile*np.exp(-np.maximum(0,RX-bxf-.1)**2/.3)*(RX>bxf-.05)*np.exp(-(RY/1.45)**6)*(1+.25*RN)
    if t<9: cl2=(RX<-.05)
    co=np.stack([RX,RY,H],-1).astype(np.float32).reshape(-1); RF.data.vertices.foreach_set('co',co); RF.data.update()
    # truck
    spin=1.5*(t-1.45)*6 if 1.45<t<2.6 else (0 if t<=1.45 else 10.35); zf,zr=hump(x+1.0),hump(x-1.05); 
    sink=.12*u(t,.6,1.6)*(1-u(t,4.1,4.5)); jo=.018*math.sin(t*31)*(t<1.5 or 1.55<t<2.6 or 4.1<t<HIT or t>8.55)
    hitk=(math.exp(-(t-HIT)*4.5)*math.cos((t-HIT)*13) if t>=HIT else 0)+(.6*math.exp(-(t-6.3)*5)*math.cos((t-6.3)*13) if t>=6.3 else 0)
    truck.location=(x,0,(zf+zr)/2+.02); pit=-(zf-zr)/2.05+.13*hitk-.05*(u(t,1.5,1.7)-u(t,2.5,2.7)); truck.rotation_euler=(0,pit,0)
    if t<4.1: truck.location.z+=.17*u(x,-2.0,-1.0)*0+.06
    plop=math.exp(-(t-2.5)*7)*math.sin((t-2.5)*16) if t>=2.5 else 0; bod.location.z=jo-.1*plop; bod.scale=(1+.04*plop,1+.04*plop,1-.08*plop)
    for w in wh: w.rotation_euler=(0,x/.5+spin,0)
    # snow cap
    vis(cap,1.95<t<6.4)
    if t<2.5: cap.location=(x+.95,0,2.58+14*(2.5-t)**1.35); cap.scale=(.85,.85,1.15)
    elif t<HIT: cap.location=(x+.95,0,2.58-.1*plop); q=1+.35*max(0,plop); cap.scale=(q,q,1/q)
    else: q=t-HIT; cap.location=(x+.95+3.4*q,.7*q,2.6+2.6*q-7.5*q*q); cap.rotation_euler=(0,5*q,0); cap.hide_render=cap.location.z<.2; 
    if t>=HIT and cap.location.z<.2: vis(cap,False)
    # blade
    vis(hinge,has); k=snap(t,3.32,.45); hinge.location=PV+Vector((2.4*k,-.8*k,1.9*k)); hinge.rotation_euler=(.5*k,-.9*k,.5*k); th=lift(t); blade.rotation_euler=(0,-th,0)
    # servo, uno
    vis(srv,t>=7.1); vis(uno,t>=7.35); link.hide_render=t<7.62; led.hide_render=t<8.0
    k=snap(t,7.1,.4); srv.location=SV+Vector((1.0*k,-1.2*k,1.6*k)); srv.rotation_euler=(.6*k,-.5*k,.6*k)
    k=snap(t,7.35,.4); uno.location=UL+Vector((0,-.5*k,2.2*k)); uno.rotation_euler=(-.4*k,.3*k,0)
    ha=math.radians(-38)+th*3.2; horn.rotation_euler=(0,-ha,0); tip=SV+Vector((.1+.34*math.cos(ha),-.3,.06+.34*math.sin(ha))); c,s=math.cos(th),math.sin(th); bx_,bz_=.80,.36; pt=PV+Vector((bx_*c-bz_*s,-.92,bx_*s+bz_*c))
    P=link.data.splines[0].bezier_points; P[0].co=tip; P[1].co=pt
    g=u(t,7.72,8.02)
    for w in wS: w.data.bevel_factor_end=max(g,.001); w.hide_render=g<=.01
    # faces
    bl=1
    for q in(.9,3.2,5.0,6.75,9.0,11.3): bl*=1-max(0,1-abs(t-q)/.09)
    dz=(HIT<t<6.1); smi=keys(t,[(0,.9),(1.4,.9),(1.7,-1),(3.3,-1),(3.7,1.1),(5.45,1.2),(5.55,-1.2),(8.1,-1),(8.5,1.2),(20,1.3)])
    op=keys(t,[(0,1),(2.42,1.1),(2.52,.35),(2.8,.6),(3.3,1.05),(5.46,1),(5.54,1.2),(6.3,.8),(7.1,1.05),(20,1.05)])
    lx,lz=(math.cos(t*13),math.sin(t*13)) if dz else (keys(t,[(0,-.3),(3.3,-.3),(3.5,0),(7,0),(7.15,-.9),(8.4,-.9),(8.6,-.3)]),keys(t,[(0,-.3),(1.8,-.4),(2.1,1),(2.45,1),(2.6,-.5),(5.4,-.5),(6.2,-.9),(8.4,-.7),(8.7,0)]))
    setface(eT,mT,-.02,1.2,.24,smi,op*bl,lx,lz,.3)
    # van follows
    vx=min(-6.2+.4*u(t,0,1.2),99) if t<8.8 else (mix(-5.8,1.4,io(u(t,8.8,10.6))) if t<9.85 else None)
    if t>=9.85: vx=x-4.6+.35*math.sin(t*1.7)
    elif t>4.1: vx=max(-5.8,min(-5.8+1.4*u(t,4.4,6),-4.4))
    van.location=(vx,0,.02+hump(vx)); vb.location.z=.05*abs(math.sin(t*7)) if t>9.85 else .012*math.sin(t*30); vb.rotation_euler=(.03*math.sin(t*7) if t>9.85 else 0,0,0)
    for w in vw: w.rotation_euler=(0,vx/.4,0)
    sv=keys(t,[(0,-.8),(9.8,-.8),(9.9,1.3),(20,1.3)]); setface(eV,mV,-.0,1.12,.18,sv,(1 if t>9.8 else .7)*bl,-.2,0,.24)
    # flakes and flying snow
    cx=cam_c[0]
    for o,a,b,z,v,ph in flakes: o.location=(x+a+.3*math.sin(t+ph),b+.3*math.cos(t*1.3+ph),(z-v*t)%8+.3); o.hide_render=(o.location-Vector((x+.5,-.2,1.4))).length<2.2
    for i,(o,ph,sd,vy,vz,vx_) in enumerate(bits):
        o.hide_render=True
        if 1.55<t<2.65 and i<26: q=((t*1.7+ph)%1)*.6; o.hide_render=t-q<1.5; o.location=(x-1.3-2.2*q-.4*ph,sd*(.9+.5*vy*q),.35+1.1*vz*q-5*q*q)
        elif 4.55<t<HIT+.1 or t>9.85: q=((t*1.5+ph)%1)*.67; o.hide_render=(t-q<4.55 or HIT<t-q<9.8); o.location=(X(t-q)+2.55+.6*vx_*q+.9*q,sd*(1.25+1.2*vy*q),.55+vz*.85*q-5.5*q*q)
        elif HIT+.1<=t<6.5: q=t-HIT; o.location=(5.35+(1.6+vx_)*q*1.2,sd*(.2+vy*q*1.6+ph*.9),.55+vz*1.25*q-5.5*q*q); o.hide_render=False
        if 2.5<=t<3.1 and i>=26: q=t-2.5; o.hide_render=False; an=i*2.4; o.location=(x+.95+(1+vy)*q*math.cos(an)*1.5+.5*math.cos(an),.6*math.sin(an)+(1+vy)*q*math.sin(an)*1.5,2.7+vz*.6*q-6*q*q)
        if o.location.z<.0: o.hide_render=True
    # camera
    if t<3.05: look((6.0-.1*t,-4.3+.1*t,3.7),(-.5,.12,2.0),50,(x+1.3,0,1.6))
    elif t<4.15: q=t-3.05; look((5.4-.2*q,-5.6,3.4),(-.35,-.05,1.75),50,(x+1.7,-.3,1.4),7)
    elif t<7.0: q=t-4.15; m=max(-1.4,x) if t<HIT else mix(2.72,2.5,u(t,HIT,HIT+.6)); sh=.07*math.exp(-(t-HIT)*7)*math.sin((t-HIT)*50) if t>HIT else 0; look((m+7.3,-4.9,4.0+sh),(m+1.0,0,2.0+sh),49,(m+1.7,0,1.4))
    elif t<8.55: q=t-7.0; look((7.3-.15*q,-6.6+.1*q,4.7),(3.0,-.25,1.6),51,(2.9,-.7,1.2),7)
    elif t<9.8: q=t-8.55; look((10.6+.75*q,-5.6,3.2),(4.75+1.45*q,0,1.85),47,(x+1.7,0,1.3))
    else: q=t-9.8; look((x+8.3-.25*q,-4.9,6.5+.15*q),(x-1.5,.1,1.35),43,(x+.5,0,1.4),7)
    KL.location=cam.location+Vector((0,-2.5,3)); KL.rotation_euler=(Vector((x,0,1))-KL.location).to_track_quat('-Z','Y').to_euler()
    for o,*_ in flakes: o.hide_render=o.hide_render or (o.location-cam.location).length<3.2
    m=Vector((x,0,.02))
    if 3.8<t<4.15: L=[('BLADE',(x+2.35,-.9,.85),(-.2,-1.3))]
    if 5.75<t<7.0: L=[('SPEED BUMP',(BX,-1.1,.2),(-2.6,.5))]
    if 7.6<t<8.55: L=[('SERVO (PIN 9)',tuple(m+SV+Vector((0,-.1,-.1))),(.6,-2.1)),('ARDUINO UNO',tuple(m+UL+Vector((.6,-.2,.15))),(-1,1.2))]
    return L
cam_c=[0]
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=0; cy.volume_bounces=0; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.sample_clamp_indirect=4
S.render.use_persistent_data=True; S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=.28
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
S.render.resolution_percentage=100
if os.environ.get('TH'): S.render.threads_mode='FIXED'; S.render.threads=int(os.environ['TH'])
try: cy.denoising_prefilter='FAST'; cy.denoising_quality='BALANCED'
except Exception as e: print(e)
if sys.argv[1]=='proj':
    from bpy_extras.object_utils import world_to_camera_view as wc
    S.render.resolution_x,S.render.resolution_y=1080,1920; R={}
    for f in range(int(END*FPS)):
        L=pose(f/FPS); bpy.context.view_layer.update()
        if L: R[f]=[(n,*(lambda c:(c.x*1080,(1-c.y)*1920))(wc(S,cam,Vector(p))),d) for n,p,d in L]
    json.dump(R,open('labels.json','w'))
else:
    S.cycles.transparent_max_bounces=6; o,Wd,H,smp,a,b,st=sys.argv[1],*map(int,sys.argv[2:8]); S.render.resolution_x,S.render.resolution_y=Wd,H; cy.samples=smp; os.makedirs(o,exist_ok=True)
    fr=[int(v) for v in sys.argv[8].split(',')] if len(sys.argv)>8 else range(a,b,st)
    for f in fr:
        p=f'{o}/{f:04d}.jpg'
        if os.path.exists(p): continue
        pose(f/FPS); S.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
