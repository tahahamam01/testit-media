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
RED=mat('red','#f5433d',.32,coat=.6); RDD=mat('rdd','#c92f33',.4,coat=.4); CRM=mat('crm','#fff4e2',.4,coat=.3); NAVY=mat('navy','#1f4fa8',.35,coat=.5); YEL=mat('yel','#ffc81f',.38,coat=.4); YED=mat('yed','#eba900',.45,coat=.3); DK=mat('dk','#262b33',.55); GLS=mat('gls','#173a5e',.12,coat=.8); BRN=mat('brn','#6b3f24',.5); ORG2=ORG; STONE=mat('stone','#e9dcc6',.85); GRASS=mat('grass','#8fd07a',.9); CLD=mat('cld','#ffffff',.9,e=.25); BOARD=mat('board','#c8283c',.4,coat=.4)
WOODS=[mat(f'wd{i}',c,.75) for i,c in enumerate(('#d9a56c','#cf9a60','#e0b07a'))]
SEA=mat('sea','#2b86ea',.12,coat=.3); nt=SEA.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=1.3; nz.inputs['Detail'].default_value=3; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.22
nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],bs(SEA).inputs['Normal'])
def setw(o,pts):
    for b,q in zip(o.data.splines[0].bezier_points,pts): b.co=q
def face(p,xs,y,z,r,mz,mw,th):
    E=[]
    for x in xs:
        e=empty(p,(x,y,z)); q=ball(r,(0,0,0),WH,e); q.scale=(.95,.42,1.12); q=ball(r*.6,(0,-r*.32,0),BK,e); q.scale=(.9,.5,1.1); g=ball(r*.17,(r*.2,-r*.6,r*.25),WH,e); E.append((e,q,g))
    return E,wire([(-mw+mw/2*i,y,mz) for i in range(5)],BK,p,th)
def setface(E,m,y,mz,mw,sm,op,lx,lz,r):
    for i,b in enumerate(m.data.splines[0].bezier_points): x=-mw+mw/2*i; b.co=(x*(1+.12*max(0,sm)),y,mz+mw*.55*sm*((x/mw)**2-.5))
    for e,q,g in E: e.scale=(1,1,max(.08,op)); q.location=(lx*r*.38,-r*.32,lz*r*.4); g.location=(lx*r*.38+r*.2,-r*.62,lz*r*.4+r*.24)
def mkuno(uno,TOP=-.2):
    box(1.45,1.35,.07,(.85,0,TOP+.27),TE,uno,.03)
    box(1.05,.11,.17,(.95,.58,TOP+.38),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.38),BK,uno,.012)
    box(.36,.34,.24,(.24,.28,TOP+.42),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.42),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.35),BK,uno,.012)
    text('UNO',.27,(.98,.13,TOP+.312),WH,uno)
def ring(M,th):
    c=bpy.data.curves.new('r','CURVE'); c.dimensions='3D'; c.bevel_depth=th; c.bevel_resolution=2; s=c.splines.new('BEZIER'); s.bezier_points.add(7); s.use_cyclic_u=True
    for i,b in enumerate(s.bezier_points): a=i*math.pi/4; b.co=(math.cos(a),0,math.sin(a)); b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new('r',c); C.objects.link(o); o.data.materials.append(M); return o
HC=[mat(f'h{i}',c,.7) for i,c in enumerate(('#fff1d6','#bfe3ff','#ffd873'))]; ROOF=mat('roof','#ff6f61',.45,coat=.3); ROOF2=mat('roof2','#7f6bd9',.45,coat=.3)
def house(x,y,w,h,M,Rf):
    g=empty(None,(x,y,0)); box(w,2,h,(0,0,h/2),M,g,.06)
    V=[(-w/2-.15,-1.15,0),(w/2+.15,-1.15,0),(w/2+.15,1.15,0),(-w/2-.15,1.15,0),(0,-1.15,1.2),(0,1.15,1.2)]; m=bpy.data.meshes.new('p'); m.from_pydata(V,[],[(0,3,2,1),(0,1,4),(3,5,2),(0,4,5,3),(1,2,5,4)]); o=bpy.data.objects.new('p',m); o.location=(0,0,h); fin(o,Rf,g,.05)
    for s in(-1,1): box(.6,.08,.9,(0,s*1.01,.45),BRN,g,.03); box(.42,.08,.45,(-.6*s,s*1.01,h*.68),GLS,g,.03)
TR=[mat(f'tr{i}',c,.6,coat=.2) for i,c in enumerate(('#2fae7a','#ff8fb0','#53c79a','#ffb35c'))]; TRK=mat('trk','#a8693f',.7)
def tree(x,y,s,k):
    g=empty(None,(x,y,0)); g.scale=(s,)*3; cyl(.11,.9,(0,0,.45),TRK,g,n=20)
    if k%2: ball(.62,(0,0,1.3),TR[k],g)
    else: cyl(.7,1.0,(0,0,1.15),TR[k],g,r2=.3,bev=.05); cyl(.52,.95,(0,0,1.8),TR[k],g,r2=.03,bev=.05)
# ---------- funfair ----------
GND=mat('gnd','#c9b6f2',.95); PATH=mat('path','#ffe9c9',.95); FAR=mat('far','#8fdcc0',.95); PNK=mat('pnk','#ff7fb0',.4,coat=.4); MINT=mat('mint','#7fe3c8',.4,coat=.4); PEACH=mat('peach','#ffab7d',.4,coat=.4); LIL=mat('lil','#a78bff',.4,coat=.4); SKYB=mat('skb','#6cc4ff',.4,coat=.4); BASE=mat('base','#ff6f91',.35,coat=.5); BUL=mat('bul','#fff0b8',.4,e=.4); STAR=mat('star','#fff4c8',.5,e=0); MOON=mat('moon','#fff3c4',.6,e=1); BUL.cycles.emission_sampling='NONE'; STAR.cycles.emission_sampling='NONE'; MOON.cycles.emission_sampling='NONE'; LEDON.cycles.emission_sampling='NONE'
box(200,160,.1,(0,60,-.05),FAR,None,0); box(60,22,.1,(0,4,-.04),GND,None,0); cyl(3.9,.06,(0,-.6,.03),PATH,None,n=64)
def tent(x,y,r,h,A,B):
    g=empty(None,(x,y,0)); n=16
    for kk,M in enumerate((A,B)):
        V=[];F=[]
        for i in range(kk,n,2):
            a,b=2*math.pi*i/n,2*math.pi*(i+1)/n; q=len(V); c=lambda a,r,z:(r*math.cos(a),r*math.sin(a),z)
            V+=[c(a,r,0),c(b,r,0),c(b,r,h),c(a,r,h),c(a,r*1.15,h-.12),c(b,r*1.15,h-.12),(0,0,h*2)]; F+=[(q,q+1,q+2,q+3),(q+4,q+5,q+6)]
        m=bpy.data.meshes.new('t'); m.from_pydata(V,[],F); fin(bpy.data.objects.new('t',m),M,g,smooth=False)
    ball(.18,(0,0,h*2+.1),YEL,g)
tent(-5.0,9,2.3,2.2,RED,WH); tent(5.2,10.5,2.5,2.5,MINT,WH); tent(.6,15,2.6,2.4,LIL,CRM)
for x,y,s_,k in((-2.0,12,1.3,0),(2.7,8.0,1.1,1),(-8.5,14,1.7,3),(8.8,15,1.7,2),(-1.6,20,1.8,3),(4.2,20,1.9,0)): tree(x,y,s_,k)
HL=[mat(f'hl{i}',c,.9) for i,c in enumerate(('#7fd6c4','#ffc58a','#9ccf7a'))]
for x,y,r,k in((-14,52,13,0),(13,54,13,1),(0,66,13,2)): ball(r,(x,y,-r*.45),HL[k]).scale=(1.5,1,.8)
# bunting
for (x0,x1,y,z) in((-7,0,5.2,4.6),(0,7,5.2,4.6)):
    P=[(mix(x0,x1,i/10),y,z-1.0*(1-((i/10)*2-1)**2)) for i in range(11)]; wire(P,WH,None,.02)
    for i in range(10):
        a,b=Vector(P[i]),Vector(P[i+1]); c=(a+b)/2; m=bpy.data.meshes.new('f'); m.from_pydata([a+(b-a)*.12,b-(b-a)*.12,c+Vector((0,0,-.5))],[],[(0,1,2)]); fin(bpy.data.objects.new('f',m),(RED,YEL,MINT,LIL,PEACH)[i%5])
for x in(-7,0,7): cyl(.06,4.7,(x,5.25,2.35),WH)
clouds=[]
for x,y,z,s_ in((-7.5,42,17,1.5),(8,46,23,1.6)):
    g=empty(None,(x,y,z)); g.scale=(s_,)*3; clouds.append((g,x))
    for a,b,r in((0,0,1.25),(-1.4,-.25,.85),(1.4,-.2,.95),(.55,.55,.9),(-.6,.4,.8)): ball(r,(a,0,b),CLD,g)
moon=ball(1.7,(5.5,44,24),MOON); rr=random.Random(5); stars=[ball(rr.uniform(.06,.15),(rr.uniform(-14,14),50,rr.uniform(8,31)),STAR) for _ in range(60)]
# ---------- wheel ----------
ZC=4.35; RW=2.1; N=6; YB=.35
base=empty(); box(4.4,1.9,1.1,(0,-.1,.57),BASE,base,.16); box(4.6,2.1,.16,(0,-.1,.1),CRM,base,.06); box(4.5,2.0,.12,(0,-.1,1.12),CRM,base,.05)
eB,mB=face(base,(-.36,.36),-1.06,.72,.27,.36,.24,.036)
for s in(-1,1): q=ball(.1,(s*.68,-1.05,.45),YEL,base); q.scale=(1.2,.3,.8)
def beam(a,b,r,M,p=None):
    a,b=Vector(a),Vector(b); o=cyl(r,(b-a).length,(a+b)/2,M,p,n=24); o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); return o
for y in(-.92,.78):
    for s in(-1,1): beam((s*1.75,y,1.15),(0,y,ZC),.085,WH)
beam((0,-.95,ZC),(0,.85,ZC),.11,SI)
whl=empty(None,(0,0,ZC))
def tor(R,th,y,M,p):
    o=ring(M,th/R); o.scale=(R,R,R); o.location=(0,y,0); o.parent=p; return o
tor(RW,.085,YB,RED,whl); tor(RW*.55,.05,YB,YEL,whl); q=cyl(.42,.2,(0,YB,0),YEL,whl,'y',.05); q=cyl(.26,.14,(0,YB-.14,0),PNK,whl,'y',.04)
for i in range(N):
    a=i*math.pi/3; beam((0,YB,0),(RW*math.sin(a),YB,RW*math.cos(a)),.055,WH,whl); a+=math.pi/6; beam((0,YB,0),(RW*math.sin(a),YB,RW*math.cos(a)),.03,YEL,whl)
    beam((RW*math.sin(a-math.pi/6),YB,RW*math.cos(a-math.pi/6)),(RW*math.sin(a-math.pi/6),-.55,RW*math.cos(a-math.pi/6)),.05,SI,whl)
for i in range(24): a=(i+.5)*math.pi/12; ball(.075,(RW*math.sin(a),YB-.1,RW*math.cos(a)),BUL,whl)
for i in range(12): a=(i+.5)*math.pi/6; ball(.05,(RW*.55*math.sin(a),YB-.07,RW*.55*math.cos(a)),BUL,whl)
AN=[('chick','#ffd83d',RED),('bear','#a8673a',MINT),('frog','#58c95b',PEACH),('bunny','#fff6ee',LIL),('pig','#ff9dbd',YEL),('cat','#ff9b45',SKYB)]
CAB=[]
for i,(nm,c,TM) in enumerate(AN):
    g=empty(); M=mat(nm,c,.55,coat=.15); k_=empty(g)
    cyl(.36,.4,(0,-.15,-.82),TM,g,r2=.45,bev=.05); cyl(.47,.07,(0,-.15,-.61),WH,g,bev=.02); cyl(.5,.2,(0,-.15,-.03),TM,g,r2=.1,bev=.03); cyl(.52,.05,(0,-.15,-.14),WH,g,bev=.01)
    for s in(-1,1): beam((s*.42,-.05,-.62),(s*.42,-.05,-.12),.022,WH,g)
    h=empty(g,(0,-.2,-.42)); q=ball(.26,(0,0,0),M,h); q.scale=(1.1,.95,1); q=ball(.2,(0,0,-.25),M,h)
    if nm=='bear':
        for s in(-1,1): ball(.09,(s*.21,.02,.19),M,h)
        q=ball(.1,(0,-.21,-.06),CRM,h); q.scale=(1.2,.6,.85)
    if nm=='frog':
        for s in(-1,1): ball(.1,(s*.13,-.03,.2),M,h)
    if nm=='bunny':
        for s in(-1,1): q=ball(.07,(s*.2,-.1,.17),M,h); q.scale=(1.9,.6,.8); q.rotation_euler=(0,s*.5,0)
    if nm=='cat':
        for s in(-1,1): q=cyl(.09,.16,(s*.17,0,.22),M,h,r2=.01,bev=0,n=16); q.rotation_euler=(0,s*.35,0)
    if nm=='pig':
        for s in(-1,1): q=cyl(.08,.13,(s*.18,0,.21),M,h,r2=.02,bev=0,n=16); q.rotation_euler=(0,s*.5,0)
        q=ball(.075,(0,-.25,-.03),PNK,h); q.scale=(1.25,.6,.9)
    if nm=='chick': q=cyl(.06,.13,(0,-.3,-.02),ORG,h,'y',r2=.005,bev=0,n=16); q.rotation_euler=(math.pi/2,0,0); q=ball(.05,(0,0,.27),RED,h)
    E,m=face(h,(-.105,.105),-.225,.06,.075,-.12,.06,.012)
    ar=[]
    for s in(-1,1): e=empty(h,(s*.24,-.05,-.2)); q=ball(.07,(s*.06,-.02,.1),M,e); q.scale=(.8,.8,1.9); ar.append((e,s))
    st=[ball(.04,(0,0,0),YEL,h) for _ in range(5)]
    CAB.append(dict(g=g,h=h,E=E,m=m,ar=ar,st=st,ph=i*math.pi/3))
# ---------- motor, driver, uno ----------
MP=Vector((0,-1.1,ZC)); mt=empty(None,MP); box(.46,.3,.95,(0,0,-.2),YEL,mt,.05); cyl(.17,.5,(0,0,-.88),SI,mt,'z',.03); box(.3,.36,.08,(0,0,-.7),DK,mt,.02); cyl(.14,.1,(0,-.18,0),WH,mt,'y',.02); hubm=empty(mt,(0,-.24,0)); box(.09,.05,.24,(0,0,0),DK,hubm,.01); box(.24,.05,.09,(0,0,0),DK,hubm,.01)
cap_=cyl(.2,.12,(0,-1.0,ZC),YEL,None,'y',.04)
q90=math.pi/2
UP=Vector((-1.6,-1.1,.6)); unoH=empty(None,UP); unoH.rotation_euler=(q90,0,0); uno=empty(unoH,(-.85*.62,0,0)); uno.scale=(.62,)*3; mkuno(uno); led=ball(.05,(.62,.32,.13),LEDON,uno)
DP=Vector((1.62,-1.1,.6)); drv=empty(None,DP); drv.rotation_euler=(q90,0,0); box(.78,.78,.05,(0,0,0),RE,drv,.015); box(.4,.24,.3,(0,-.18,.16),BK,drv,.01)
for i in range(6): box(.025,.24,.12,(-.16+.064*i,-.18,.34),BK,drv,0)
for x,y,a,b in((-.33,0,.1,.3),(.33,0,.1,.3),(-.14,.32,.34,.11)): box(a,b,.12,(x,y,.08),BL,drv,.01)
text('L298N',.14,(0,.1,.03),WH,drv)
wD=[]
for i,M in enumerate((ORG,GR,PU,WH)):
    a=UP+Vector((-.05+.09*i,-.16,.36)); b=DP+Vector((.1+.06*i,-.1,.32)); z=1.3+.05*i; wD.append(wire([a,a+Vector((.05,-.06,.22)),Vector((-.8+.05*i,-1.16-.02*i,z)),Vector((.8,-1.16-.02*i,z)),b+Vector((-.06,-.06,.24)),b],M,None,.02))
wM=[]
for i,M in enumerate((RE,BK)):
    a=DP+Vector((.36,-.15,.07-.14*i)); wM.append(wire([a,a+Vector((.18,-.06,.12)),Vector((1.95-.08*i,-1.05,1.4)),Vector((1.12-.06*i,-1.06,2.4)),Vector((.42-.08*i,-1.1,3.35)),MP+Vector((.06-.12*i,-.05,-1.12))],M,None,.024))
# ---------- button and mouse ----------
BP=Vector((.95,-2.55,0)); bt=empty(None,BP); cyl(.5,.42,(0,0,.21),YEL,bt,r2=.42,bev=.05); cyl(.36,.08,(0,0,.45),WH,bt,bev=.02); knob=empty(bt,(0,0,.48)); cyl(.28,.2,(0,0,.08),RED,knob,bev=.07); text('PIN 2',.15,(0,-.475,.2),DK,bt,(q90-.18,0,0))
wB=[]
for i,(M,x,zz) in enumerate(((GR,.36,.36),(BK,-.08,.36))):
    a=BP+Vector((-.45,.05+.12*i,.1)); b=UP+Vector((x,-.16,zz)); X=-.92+.1*i; wB.append(wire([a,Vector((.1,-2.2+.13*i,.11)),Vector((X+.1,-1.6+.12*i,.14)),Vector((X,-1.33,.5)),Vector((X-.05,-1.3,.95)),b+Vector((.03,-.08,.12)),b],M,None,.024))
ms=empty(); MG=mat('mg','#9aa7bd',.6); q=ball(.2,(0,0,.2),MG,ms); q.scale=(1,.95,1.05); q=ball(.19,(0,-.05,.45),MG,ms)
for s in(-1,1): q=ball(.12,(s*.17,.0,.61),MG,ms); q.scale=(1,.35,1); q=ball(.08,(s*.17,-.035,.61),PNK,ms); q.scale=(1,.3,1); q=ball(.06,(s*.1,-.12,.03),PNK,ms); q=ball(.05,(s*.2,-.12,.27),MG,ms)
eS,mS=face(ms,(-.075,.075),-.225,.5,.055,.37,.05,.011); ball(.03,(0,-.25,.43),PNK,ms); wire([(0,.17,.1),(.2,.3,.08),(.36,.22,.2),(.42,.28,.36)],PNK,ms,.018)
# balloon
bal=empty(); q=ball(.36,(0,0,0),RED,bal); q.scale=(1,1,1.18); cyl(.06,.08,(0,0,-.45),RED,bal,r2=.02,bev=0); wire([(0,0,-.48),(.05,0,-.8),(-.04,0,-1.15),(.02,0,-1.5)],WH,bal,.01)
# ---------- light ----------
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
KL=light((3,-9,9),(0,0,3),5,420,(1,.95,.88))
sl=bpy.data.lights.new('sun','SUN'); sl.angle=.05; so=bpy.data.objects.new('sun',sl); C.objects.link(so)
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; WN=wd.node_tree; tc=WN.nodes.new('ShaderNodeTexCoord'); sx=WN.nodes.new('ShaderNodeSeparateXYZ'); rp=WN.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements.new(.16)
for e,p in zip(rp.color_ramp.elements,(0,.16,.5)): e.position=p
WN.links.new(tc.outputs['Generated'],sx.inputs[0]); WN.links.new(sx.outputs[2],rp.inputs[0]); WN.links.new(rp.outputs[0],WN.nodes['Background'].inputs[0])
SKY=[('#fff8dc','#b4f0dd','#4fcfd0'),('#ffd0a0','#ff8f7a','#b65fae'),('#7a5cc0','#3b3a9c','#1c1f5e')]
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
io=lambda x:x*x*(3-2*x); out=lambda x:1-(1-x)**3
def snap(t,a,d=.42):
    k=u(t,a,a+d)-1; return max(0,-(k*k*(2.5*k+1.5)))
def vis(o,v):
    for q in [o]+list(o.children_recursive): q.hide_render=not v
END=14.2; ZOOM=.85
def look(loc,to,lens,f=None,fst=5):
    cam.location=loc; d=Vector(to)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens*ZOOM; cam.data.dof.focus_distance=(Vector(f or to)-Vector(loc)).length; cam.data.dof.aperture_fstop=fst/10
def keys(t,K,e=io):
    if t<=K[0][0]: return K[0][1]
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b: return mix(x,y,e(u(t,a,b)))
    return K[-1][1]
lin=lambda x:x
GO=5.42; PR=11.23; PR2=13.55
# wheel speed (rad/s), angle and cabin swing integrated once
DT=1/240; TB=[]; a_=.12; w_=0; sw=[0]*N; sv=[0]*N
VK=[(0,0),(GO,0),(GO+.45,1.5),(7.2,1.5),(8.2,3.6),(PR,3.6),(PR+.6,0),(PR2,0),(PR2+.4,1.6),(20,1.6)]
for i in range(int(15/DT)):
    t=i*DT; w=keys(t,VK,lin); dw=(w-w_)/DT; w_=w
    a_+=w*DT; T2=dict(); row=[]
    for j in range(N):
        p=a_+j*math.pi/3; ax=RW*(dw*math.cos(p)-w*w*math.sin(p)); az=RW*(-dw*math.sin(p)-w*w*math.cos(p)); s=sw[j]
        acc=-(14+az)*math.sin(s)/.75+ax*math.cos(s)/.75*.55-3.2*sv[j]; sv[j]+=acc*DT; sw[j]+=sv[j]*DT; sv[j]=0 if abs(sw[j])>.7 and sv[j]*sw[j]>0 else sv[j]; sw[j]=max(-.7,min(.7,sw[j])); row.append(max(-.75,min(.75,sw[j])))
    TB.append((a_,w,row))
def pose(t):
    L=[]; A,w,sws=TB[min(int(t/DT+.5),len(TB)-1)]
    strain=u(t,1.95,2.1)*(1-u(t,3.3,3.5)); jig=.028*math.sin(t*46)*strain+.05*strain*math.sin((t-1.95)*8); A+=jig
    whl.rotation_euler=(0,A,0)
    n=keys(t,[(0,0),(7.7,0),(8.35,1),(8.95,2),(20,2)],lin); i0=min(int(n),1); kk=n-i0
    for e,a,b in zip(rp.color_ramp.elements,SKY[i0],SKY[i0+1]): a,b=rgb(a),rgb(b); e.color=[mix(a[j],b[j],kk) for j in range(4)]
    ng=n/2; WN.nodes['Background'].inputs[1].default_value=mix(.8,.75,ng); sl.energy=keys(n,[(0,3.0),(1,2.2),(2,.9)],lin); sl.color=[mix(a,b,ng) for a,b in zip((1,.92,.78),(.62,.68,1))]
    so.rotation_euler=(-Vector((mix(-.5,.6,ng),-.75,mix(.75,.65,ng)))).to_track_quat('-Z','Y').to_euler()
    lit=u(n,1.2,1.6); bs(BUL).inputs['Emission Strength'].default_value=mix(.4,5,lit)*(1-.35*lit*(math.sin(t*9)>0)); bs(STAR).inputs['Emission Strength'].default_value=5*u(n,1.4,2)
    for o in stars: o.hide_render=n<1.4
    moon.hide_render=n<1.2; moon.location.z=mix(15,23.5,out(u(t,8.45,9.3)))
    bs(CLD).inputs['Emission Strength'].default_value=mix(.25,.0,ng)
    for g_,x_ in clouds: g_.location.x=x_+.12*t+(3*u(t,7.5,9.2))
    # base
    base.location=(.03*math.sin(t*55)*strain,0,0); sq=1-(.07*math.exp(-t*4)*math.sin(t*15) if t<1.4 else 0)
    for b in(4.1,4.35,9.6): sq*=1-(.05*math.exp(-(t-b)*8)*math.sin((t-b)*22) if t>b else 0)
    base.scale=(1+(1-sq)*.4,1,sq)
    bl=1
    for q in(1.2,3.75,5.0,6.6,9.1,10.5,12.6): bl*=1-max(0,1-abs(t-q)/.09)
    sm=keys(t,[(0,1.2),(1.75,1.2),(1.98,-1),(3.6,-.9),(4.2,.9),(5.4,1.0),(5.6,1.5),(7.3,1.5),(7.6,-1.2),(9.4,-1.1),(9.8,.7),(11.2,.6),(11.8,1.5),(13.6,1.5),(13.75,-1.2),(20,-1.2)])
    op=keys(t,[(0,1),(1.95,1),(2.1,.3),(3.2,.3),(3.45,1.05),(5.6,1.05),(7.3,1),(7.55,1.25),(9.4,1.2),(9.9,1),(13.55,1),(13.7,1.28),(20,1.28)])
    lx=keys(t,[(0,.2),(1.95,0),(2.4,0),(3.4,.7),(4.0,-.7),(4.35,.8),(4.6,-.8),(5.3,0),(9.3,0),(9.6,.8),(20,.7)]); lz=keys(t,[(0,.8),(2,.6),(3.4,.7),(3.9,.9),(4.3,-.1),(4.9,0),(5.5,.9),(9.3,.8),(9.6,-.7),(11.3,-.6),(11.7,.7),(13.5,.4),(13.7,-.5),(20,-.5)])
    if 7.6<t<9.4: lx=math.sin(-A)*.9; lz=.3+.6*math.cos(A)
    setface(eB,mB,-1.06,.36,.24,sm,op*bl,lx,lz,.27)
    # cabins
    joy=u(t,5.5,5.8)*(1-u(t,7.2,7.6)); diz=u(t,7.9,8.5)*(1-u(t,12.3,13.0)); rel=u(t,12.1,12.6)*(1-u(t,PR2,PR2+.15)); sho=u(t,PR2,PR2+.15); sad=u(t,2.2,2.6)*(1-u(t,4.1,4.4))
    for j,c in enumerate(CAB):
        p=A+c['ph']; c['g'].location=(RW*math.sin(p),0,ZC+RW*math.cos(p)); c['g'].rotation_euler=(0,sws[j]*-1+.05*math.sin(t*2+j)*(w<.1)+strain*.10*math.sin(t*16+j),0)
        hp=(1-u(t,1.7,2.1))*abs(math.sin(t*7+j*1.1)); hp=max(hp,joy*abs(math.sin(t*8+j)),rel*abs(math.sin(t*8+j)))
        c['h'].location=(0,-.2,-.42+.07*hp); c['h'].rotation_euler=(0,.28*diz*math.sin(t*5+j)+.08*math.sin(t*2.3+j),0)
        b=1-max(0,1-abs(((t+j*.53)%2.1)-1)/.08); lk=(math.sin(t*1.5+j)*.6,-.2); 
        if diz>.3: lk=(math.cos(t*13+j),math.sin(t*13+j)); b=1
        smile=1.2-2.2*sad-2.3*diz*(1-rel)-2.2*sho; mt_=max(-1.3,min(1.5,smile+.4*joy))
        setface(c['E'],c['m'],-.225,-.12,.06,mt_,b*(1+.25*max(diz,sho)-.35*sad),lk[0],lk[1],.075)
        if c['ph']==0: c['m'].hide_render=False
        up_=max(hp*.9,joy,rel)*1.0
        for e,s in c['ar']: e.rotation_euler=(0,s*(.2+up_*.5+.25*up_*math.sin(t*15+j)),0); e.location.z=-.2+.12*up_
        for i,o in enumerate(c['st']):
            q=t*6+i*2*math.pi/5; o.location=(.34*math.cos(q),.0+.2*math.sin(q),.33+.04*math.sin(q*2)); o.hide_render=not(diz>.15 and j%2==0) ; o.scale=(max(diz,.01),)*3
    # parts
    k=snap(t,3.95,.4); vis(mt,t>=3.95); cap_.hide_render=t>=4.1; mt.location=MP+Vector((1.2*k,-2.6*k,.9*k)); mt.rotation_euler=(.5*k,0,.9*k); hubm.rotation_euler=(0,A,0)
    k=snap(t,4.22,.35); vis(drv,t>=4.22); drv.location=DP+Vector((1.2*k,-1.6*k,1.0*k)); drv.rotation_euler=(q90-.8*k,0,.6*k)
    k=snap(t,4.4,.35); vis(unoH,t>=4.4); unoH.location=UP+Vector((-1.2*k,-1.6*k,1.0*k)); unoH.rotation_euler=(q90-.8*k,0,-.6*k); led.hide_render=t<5.2
    g=u(t,4.72,5.15)
    for o in wD+wM: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<=.01
    k=snap(t,9.45,.4); vis(bt,t>=9.45); bt.location=BP+Vector((1.0*k,-.6*k,1.6*k)); bt.rotation_euler=(0,.5*k,0); g=u(t,9.85,10.35)
    for o in wB: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<=.01
    # mouse: hops in from the right, jumps on the button at PR and PR2
    vis(ms,t>=10.3); bz=.66; sm2=1.2; hp=0; pr=0
    if t<PR-.45: q=u(t,10.3,PR-.45); hx=mix(2.9,1.75,q); hz=.22*abs(math.sin(q*math.pi*2)); yy=-2.75
    elif t<PR: q=u(t,PR-.45,PR); hx=mix(1.75,.95,q); hz=mix(0,bz,q)+1.1*4*q*(1-q)*.7; yy=mix(-2.75,-2.55,q)
    elif t<13.1: hx,yy=.95,-2.55; pr=1-.75*u(t,PR+.1,PR+.35); hz=bz-.09*pr
    elif t<PR2: q=u(t,13.1,PR2); hx,yy=.95,-2.55; hz=bz+.85*4*q*(1-q)
    else: hx,yy=.95,-2.55; pr=1-.75*u(t,PR2+.1,PR2+.35); hz=bz-.09*pr
    knob.location.z=.48-.09*pr; ms.location=(hx,yy,hz); ms.rotation_euler=(0,0,-.35 if t<PR-.45 else mix(-.35,-.1,u(t,PR-.45,PR)))
    q=max(math.exp(-(t-PR)*8)*math.sin((t-PR)*24) if t>PR else 0,math.exp(-(t-PR2)*8)*math.sin((t-PR2)*24) if t>PR2 else 0); ms.scale=(1.15*(1+.25*q),1.15*(1+.25*q),1.15*(1-.3*q))
    setface(eS,mS,-.225,.37,.05,1.3,1.0,mix(-.8,0,u(t,PR,PR+.3)),mix(.2,.8,u(t,PR+.4,PR+.7)*(1-u(t,12.9,13.1))),.055)
    q=u(t,1.75,5.0); bal.location=(-2.35+.15*math.sin(t*2),-1.3,.4+7.5*q); vis(bal,1.75<t<5.0); bal.rotation_euler=(0,.08*math.sin(t*2.5),0)
    # camera
    if t<1.88: q=t/1.88; look((-.9+.35*q,-13.2+.9*io(q),2.4),(0,0,3.8),50,(0,-.5,4),14)
    elif t<3.82: q=(t-1.88)/1.94; look((.3+.25*q,-11.6+.7*io(q),1.75),(0,-.2,3.5),46,(0,-.9,2),14)
    elif t<GO-.04: q=(t-3.82)/1.56; look((.9-.4*q,-10.4+.2*q,3.3),(.0,-.6,3.25),41,(0,-1,2.5),12)
    elif t<7.3: q=(t-GO+.04)/1.92; look((-1.6+1.5*io(q),-13.6+.8*io(q),2.0),(0,0,3.8),50,(0,-.5,4),14)
    elif t<9.36: q=(t-7.3)/2.06; look((.9-.5*q,-12.4-.5*q,2.5),(0,0,3.85),50,(0,-.5,4),14)
    elif t<PR+.32: q=(t-9.36)/(PR+.32-9.36); look((.55-.1*q,-9.2-.3*q,2.7),(.15,-1.4,1.65),44,(.6,-2.2,.6),11)
    else: q=u(t,PR+.32,14.2); look((-.5+.5*io(q),-13.6-.3*io(q),2.9),(0,0,3.6),50,(0,-1,3.4),16)
    KL.location=cam.location+Vector((1.5,-.5,5)); KL.rotation_euler=(Vector((0,0,3))-KL.location).to_track_quat('-Z','Y').to_euler(); KL.data.energy=mix(520,620,ng); KL.data.color=[mix(a,b,ng) for a,b in zip((1,.95,.88),(1,.86,.95))]
    if 4.35<t<GO-.04: L=[('MOTOR',MP+Vector((.23,-.1,-.3)),(1.7,1.6))]
    if 4.65<t<GO-.04: L+=[('L298N DRIVER',DP+Vector((0,-.1,-.1)),(-1.4,-1.0))]
    if 9.95<t<11.1: L=[('BUTTON (PIN 2, GND)',BP+Vector((-.2,-.3,.4)),(-1.7,-1.6))]
    return [(n,tuple(p),d) for n,p,d in L]
S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=0; cy.volume_bounces=0; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.sample_clamp_indirect=4
S.render.use_persistent_data=True; S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=.28
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
S.render.resolution_percentage=100
if os.environ.get('TH'): S.render.threads_mode='FIXED'; S.render.threads=int(os.environ['TH'])
try: cy.denoising_prefilter='FAST'; cy.denoising_quality='BALANCED'
except Exception as e: print(e)
if sys.argv[1]=='proj':
    from bpy_extras.object_utils import world_to_camera_view as wc
    S.render.resolution_x,S.render.resolution_y=1080,1920; RL={}
    for f in range(int(END*FPS)):
        L=pose(f/FPS); bpy.context.view_layer.update()
        if L: RL[f]=[(n,*(lambda c:(c.x*1080,(1-c.y)*1920))(wc(S,cam,Vector(p))),d) for n,p,d in L]
    json.dump(RL,open('labels.json','w'))
else:
    S.cycles.transparent_max_bounces=6; o,Wd,H,smp,a,b,st=sys.argv[1],*map(int,sys.argv[2:8]); S.render.resolution_x,S.render.resolution_y=Wd,H; cy.samples=smp; os.makedirs(o,exist_ok=True)
    fr=[int(v) for v in sys.argv[8].split(',')] if len(sys.argv)>8 else range(a,b,st)
    for f in fr:
        p=f'{o}/{f:04d}.jpg'
        if os.path.exists(p): continue
        pose(f/FPS); S.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
