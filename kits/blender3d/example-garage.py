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
# ---------- pastel street ----------
GND=mat('gnd','#cdb9f5',.95); ROAD=mat('road','#8f86c9',.9); FAR=mat('far','#9fe0c0',.95); PNK=mat('pnk','#ff7fb0',.4,coat=.4)
WALL=mat('wall','#6fdcc0',.45,coat=.3); WALD=mat('wald','#4cc4a6',.5); RAS=mat('ras','#e8336d',.4,coat=.4); INS=mat('ins','#ffe1a8',.8); DOOR=mat('door','#fff3d6',.4,coat=.4); DOR2=mat('dor2','#ffdf9c',.45,coat=.3); CAR=mat('car','#ffb81c',.3,coat=.7); FRG=mat('frg','#58c43c',.4,coat=.4); FRB=mat('frb','#d6f29a',.5); TAIL=mat('tail','#ff3b3b',.3,e=.6); LAMP=mat('lamp','#fff1c0',.4,e=5); IRM=mat('irm','#ff4040',.4,e=5); PUD=mat('pud','#7fb6ff',.05,coat=1); WAT=mat('wat','#a9d8ff',.15,e=.5,coat=.5)
for M in(WAT,IRM,LEDON,LAMP,TAIL,CLD): M.cycles.emission_sampling='NONE'
box(200,160,.1,(0,60,-.05),FAR,None,0); box(60,24,.1,(0,0,-.04),GND,None,0); box(3.3,16,.1,(0,-8.05,-.03),ROAD,None,0)
for s in(-1,1): box(.16,16,.12,(s*1.73,-8.05,.03),CRM,None,.02)
house(-6.6,8.5,2.8,2.8,HC[0],ROOF2); house(6.7,9,2.8,3.2,HC[2],ROOF2); house(-4.3,15,2.8,4.6,HC[1],ROOF); house(5.2,16,2.6,4.4,HC[0],ROOF)
for x,y,s_,k in((-4.1,2.0,1.35,1),(4.3,2.4,1.5,2),(-8,13,1.7,0),(8.6,14,1.8,3),(-4.6,-2.6,.7,2),(4.4,-3.2,.75,1)): tree(x,y,s_,k)
for x,y,r,M in((-15,52,14,TR[0]),(14,56,14,TR[2])): ball(r,(x,y,-r*.45),FAR).scale=(1.5,1,.8)
clouds=[]
for x,y,z,s_ in((-8,42,22,1.6),(8.5,46,27,1.7)):
    g=empty(None,(x,y,z)); g.scale=(s_,)*3; clouds.append((g,x))
    for a,b,r in((0,0,1.25),(-1.4,-.25,.85),(1.4,-.2,.95),(.55,.55,.9),(-.6,.4,.8)): ball(r,(a,0,b),CLD,g)
# ---------- garage: front plane y=0, the door is its mouth ----------
gar=empty(); HW=2.85; DW=1.4; DH=2.45; EV=3.45; RI=1.95; DEP=4.4
for s in(-1,1):
    w=HW-DW; box(w,.24,EV,(s*(DW+w/2),.12,EV/2),WALL,gar,.04); box(.2,DEP,EV,(s*(HW-.1),DEP/2+.1,EV/2),WALL,gar,.03)
    box(w+.1,.34,.22,(s*(DW+w/2+.05),.1,.13),RAS,gar,.04); box(.13,.12,DH,(s*(DW+.065),-.05,DH/2),WH,gar,.03)
    L_=math.hypot(HW+.4,RI*(HW+.4)/HW); an=math.atan2(RI,HW); box(L_,DEP+.7,.2,(s*(HW+.4)/2,DEP/2,EV+RI-RI*(HW+.4)/HW/2+.1),RAS,gar,.06,(0,s*an,0))
box(2*DW+.02,.24,EV-DH,(0,.12,(EV+DH)/2),WALL,gar,.004); box(2*DW+.26,.12,.13,(0,-.05,DH+.065),WH,gar,.03)
V=[(-HW,0,0),(HW,0,0),(0,0,RI),(-HW,.24,0),(HW,.24,0),(0,.24,RI)]; m=bpy.data.meshes.new('g'); m.from_pydata(V,[],[(0,1,2),(3,5,4),(0,3,4,1),(1,4,5,2),(2,5,3,0)]); o=bpy.data.objects.new('g',m); o.location=(0,0,EV); fin(o,WALL,gar,0,smooth=False)
box(2*HW-.3,.1,EV+.2,(0,DEP,EV/2),INS,gar,0); box(2*HW-.4,DEP,.04,(0,DEP/2,.02),CRM,gar,0)
for s in(-1,1): box(.04,DEP-.4,EV-.1,(s*(HW-.23),DEP/2+.15,EV/2),INS,gar,0)
# inside: shelf, tyres, tools, bulbs
box(3.0,.45,.09,(0,DEP-.3,1.75),BRN,gar,.02)
for i,(x,M,h) in enumerate(((-1.15,CY,.4),(-.75,PU,.28),(-.35,RE,.46),(.1,GR,.3),(.55,ORG,.42),(1.0,PNK,.34))): cyl(.16,h,(x,DEP-.35,1.8+h/2),M,gar)
for s in(-1,1):
    for z in(.18,.5): cyl(.42,.28,(s*1.5,DEP-.7,z),RU,gar,'z',.07); cyl(.2,.3,(s*1.5,DEP-.7,z),SI,gar,'z',.02)
for i in range(7): ball(.09,(-1.2+.4*i,DEP-.12,2.32-.12*math.sin(math.pi*i/6)),(LAMP,RING,IRM)[i%3],gar)
pl=bpy.data.lights.new('in','AREA'); pl.size=2; pl.energy=130; pl.color=(1,.84,.6); po=bpy.data.objects.new('in',pl); C.objects.link(po); po.location=(0,2,3.2)
SL=[]; NS_=5; SH=DH/NS_
for i in range(NS_):
    e=empty(gar); box(2*DW-.02,.09,SH-.015,(0,0,0),DOOR if i%2==0 else DOR2,e,.03)
    for x in(-.95,-.32,.32,.95): box(.44,.03,SH*.5,(x,-.045,0),DOR2 if i%2==0 else DOOR,e,.012)
    SL.append(e)
hnd=empty(SL[0],(0,-.09,-.05)); box(.6,.06,.08,(0,-.05,0),RAS,hnd,.03); 
for s in(-1,1): box(.06,.09,.08,(s*.26,0,0),RAS,hnd,.01)
def setdoor(q):
    for i,e in enumerate(SL):
        z=(i+.5)*SH+q*(DH-.1); top=DH+.35; R=.35
        if z<top: e.location=(0,.3,z); e.rotation_euler=(0,0,0)
        else:
            a=(z-top)/R
            if a<math.pi/2: e.location=(0,.3+R*(1-math.cos(a)),top+R*math.sin(a)); e.rotation_euler=(-a,0,0)
            else: e.location=(0,.3+R+(a-math.pi/2)*R,top+R); e.rotation_euler=(-math.pi/2,0,0)
EZ=4.2; eG,mG=face(gar,(-.55,.55),-.03,EZ,.36,EZ-.5,.2,.035)
for s in(-1,1): q=ball(.14,(s*1.12,-.02,EZ-.3),PNK,gar); q.scale=(1.2,.3,.8)
brow=[box(.46,.07,.1,(s*.55,-.1,EZ+.52),RAS,gar,.03) for s in(-1,1)]
# ---------- car: heads for +y ----------
car=empty(); cb=empty(car)
box(1.75,3.0,.6,(0,0,.68),CAR,cb,.2); box(1.6,1.0,.2,(0,1.0,.98),CAR,cb,.1); box(1.6,.7,.16,(0,-1.1,.98),CAR,cb,.08); box(1.5,1.5,.12,(0,-.08,2.12),CAR,cb,.06)
for s in(-1,1):
    for y in(-.74,.58): box(.09,.1,1.15,(s*.69,y,1.53),CAR,cb,.02)
    q=ball(.13,(s*.66,-1.48,.84),TAIL,cb); q.scale=(1.2,.4,.8); q=ball(.15,(s*.6,1.48,.78),LAMP,cb); q.scale=(1,.4,1); box(.03,.3,.06,(s*.885,-.35,.86),SI,cb,.01)
box(1.6,.16,.18,(0,-1.52,.46),CRM,cb,.06); box(1.6,.16,.18,(0,1.52,.46),CRM,cb,.06); box(.6,.04,.2,(0,-1.52,.72),WH,cb,.02); text('FROG 1',.14,(0,-1.545,.72),BK,cb,(math.pi/2,0,0))
box(.55,.16,.7,(.34,-.62,1.2),PNK,cb,.07); box(.55,.16,.5,(-.36,-.66,1.1),PNK,cb,.07)
WHS=[]
for s in(-1,1):
    for y in(-.95,.95): e=empty(car,(s*.82,y,.36)); cyl(.36,.27,(0,0,0),RU,e,'x',.05); cyl(.2,.29,(0,0,0),CRM,e,'x',.02); box(.3,.07,.28,(0,0,0),SI,e,.01); WHS.append(e)
# ---------- frog (looks to -y) ----------
frog=empty(); fb=empty(frog); q=ball(.36,(0,0,.42),FRG,fb); q.scale=(1,.88,1.15); q=ball(.29,(0,-.12,.38),FRB,fb); q.scale=(.9,.78,1.05)
fh=empty(fb,(0,0,.92)); q=ball(.38,(0,0,0),FRG,fh); q.scale=(1.18,.95,.8); q=ball(.33,(0,-.08,-.08),FRB,fh); q.scale=(1.08,.9,.6)
for s in(-1,1): ball(.17,(s*.23,-.02,.27),FRG,fh); q=ball(.06,(s*.33,-.3,-.02),PNK,fh); q.scale=(1.2,.5,.8)
eF,mF=face(fh,(-.23,.23),-.12,.3,.135,-.08,.17,.02)
arm=[]
for s in(-1,1):
    e=empty(fb,(s*.33,0,.62)); q=ball(.09,(0,0,-.17),FRG,e); q.scale=(.9,.9,2.3); ball(.105,(0,0,-.37),FRG,e); arm.append(e)
legs=[]
for s in(-1,1): q=ball(.14,(s*.2,-.1,.06),FRG,frog); q.scale=(1.1,1.7,.5); legs.append(q)
rem=empty(arm[0],(0,-.02,-.46)); box(.2,.09,.42,(0,0,-.08),BK,rem,.03); 
for i in range(6): cyl(.026,.02,(-.05+.05*(i%3),-.05,-.0-.09*(i//3)),(RE,WH,CY)[i%3],rem,'y',.004,12); cyl(.026,.02,(-.05+.05*(i%3),.05,-.0-.09*(i//3)),(RE,WH,CY)[i%3],rem,'y',.004,12)
sweat=[ball(.05,(0,0,0),WAT) for _ in range(5)]
# ---------- electronics ----------
q90=math.pi/2; X0=2.12
MP=Vector((0,-.3,2.98)); mot=empty(None,MP); drum=empty(mot); cyl(.13,1.9,(-.1,0,0),WH,drum,'x',.01); 
for x in(-1.05,-.45,.2,.85): cyl(.21,.06,(x,0,0),RE,drum,'x',.015)
for a_ in range(3): box(1.9,.03,.03,(-.1,.125*math.cos(a_*2.1),.125*math.sin(a_*2.1)),RE,drum,.005)
box(.52,.36,.36,(1.17,0,0),YE,mot,.06); cyl(.13,.24,(1.5,0,0),SI,mot,'x',.02); text('M',.22,(1.17,-.19,0),BK,mot,(q90,0,0))
for x in(-1.2,): box(.07,.34,.34,(x,.1,0),SI,mot,.02)
ropes=[wire([(0,0,0),(0,0,1)],BK,None,.022) for _ in(0,1)]
UP=Vector((X0,-.08,2.5)); unoH=empty(None,UP); unoH.rotation_euler=(q90,0,0); uno=empty(unoH,(-.85*.72,0,.1)); uno.scale=(.72,)*3; mkuno(uno); led=ball(.05,(.62,.32,.13),LEDON,uno)
RP=Vector((X0,-.08,1.52)); drv=empty(None,RP); drv.rotation_euler=(q90,0,0); box(.82,.74,.05,(0,0,.03),BOARD,drv,.015); box(.4,.26,.3,(0,.18,.2),DK,drv,.01)
for i in range(4): box(.03,.27,.32,(-.15+.1*i,.18,.21),BK,drv,.004)
box(.13,.36,.15,(-.34,0,.12),BL,drv,.01); box(.36,.12,.15,(-.12,-.3,.12),BL,drv,.01); box(.3,.07,.12,(.22,-.32,.1),BK,drv,.01); text('L298N',.1,(.08,-.12,.062),WH,drv)
BP=Vector((X0,-.3,.55)); bat=empty(None,BP); box(1.0,.36,.5,(0,0,0),DK,bat,.05); box(.32,.37,.52,(-.32,0,0),ORG,bat,.05); text('BATTERY',.13,(.16,-.19,0),WH,bat,(q90,0,0))
V=Vector; W1=[]
def w(pts,M,L,r=.024): L.append(wire([V(p) for p in pts],M,None,r))
for k,M in enumerate((RE,BK)): w([(1.63,-.32,2.98-.07*k),(1.68+.03*k,-.5,2.7),(1.5-.06*k,-.4,1.9),(1.62,-.38,1.62-.12*k),(1.76,-.24,1.6-.14*k)],M,W1)
for k,M in enumerate((GR,PU,YE)): w([(X0+.13+.08*k,-.22,1.18),(X0+.15+.09*k,-.42,1.05),(2.72-.05*k,-.42,1.5),(2.74-.04*k,-.4,2.6),(2.62-.08*k,-.4,3.02+.04*k),(X0-.02+.09*k,-.24,2.92)],M,W1,.02)
for k,M in enumerate((RE,BK)): w([(X0-.2+.1*k,-.24,1.2),(X0-.2+.1*k,-.46,1.08),(X0-.3+.1*k,-.52,.95),(X0-.3+.12*k,-.36,.79)],M,W1)
w([(X0-.02,-.24,1.2),(X0-.0,-.44,1.1),(1.55,-.42,1.35),(1.6,-.42,2.0),(1.95,-.34,2.0),(2.05,-.22,2.08)],BK,W1,.02)
BT=V((-2.12,-.12,1.35)); btn=empty(None,BT); box(.56,.18,.56,(0,.03,0),YE,btn,.06); btc=cyl(.18,.14,(0,-.12,0),RE,btn,'y',.03); wb=[]
for k,M in enumerate((CY,BK)): w([BT+V((-.1+.1*k,-.02,.26)),(-2.2+.1*k,-.14,1.9),(-1.95+.08*k,-.1,2.6),(-1.65,-.12,3.28+.05*k),(0,-.08,3.33+.05*k),(1.5,-.14,3.26+.05*k),(X0-.2+.09*k,-.3,3.05),(X0-.28+.09*k,-.24,2.92)],M,wb,.02)
IP=V((-2.12,-.1,2.35)); ir=empty(None,IP); box(.5,.05,.42,(0,.03,0),DK,ir,.02); box(.3,.16,.3,(0,-.07,.02),BK,ir,.04); q=ball(.11,(0,-.15,.03),BK,ir); q.scale=(1,.7,1); text('IR',.1,(0,-.0,-.17),WH,ir,(q90,0,0)); wi=[]
for k,M in enumerate((GR,RE,BK)): w([IP+V((-.08+.08*k,-.02,.2)),IP+V((-.02+.06*k,-.16,.5)),(-1.55,-.16,3.13-.05*k),(-1.2,-.13,3.24-.02*k),(0,-.12,3.24-.02*k),(1.5,-.2,3.16-.03*k),(X0-.3+.1*k if k==0 else 1.55,-.32,3.0 if k==0 else 2.7),((X0-.1,-.24,2.92) if k==0 else (X0-.12+.1*k-.05,-.24,2.09))],M,wi,.02)
rg=[ring(IRM,.09) for _ in range(6)]
# ---------- rain ----------
g_=np.random.default_rng(5); NR=900; ico=bpy.data.meshes.new('i'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bm.to_mesh(ico); bm.free()
IV=np.array([v.co for v in ico.vertices]); IF=np.array([p.vertices for p in ico.polygons]); wm=bpy.data.meshes.new('rain'); wm.from_pydata(np.zeros((NR*len(IV),3)).tolist(),[],(IF[None]+np.arange(NR)[:,None,None]*len(IV)).reshape(-1,3).tolist()); rain=bpy.data.objects.new('rain',wm); fin(rain,WAT)
RX=g_.uniform(-6,6,NR); RY=g_.uniform(-8.5,3,NR); RZ_=g_.uniform(0,9,NR); SPL=[(cyl(1,.012,(g_.uniform(-3.4,3.4),g_.uniform(-7.5,-.8),.035),WAT,bev=0,n=24),g_.uniform(0,1)) for _ in range(26)]
pud=[cyl(1,.012,p,PUD,bev=0,n=48) for p in((-2.5,-3.2,.022),(2.7,-4.4,.022),(-.3,-7.2,.035))]
def setrain(t,on,cy_):
    rain.hide_render=not on
    for o,ph in SPL: q=(t*2.2+ph)%1; o.hide_render=not on; r=.05+.16*q; o.scale=(r,r,1-.9*q)
    if not on: return
    z=(RZ_-t*11)%9; ok=np.ones(NR,bool); lim=EV+RI*(1-abs(RX)/HW)+.35; ok&=~((abs(RX)<HW+.4)&(RY>-.4)&(z<lim)); ok&=~((abs(RX)<.95)&(abs(RY-cy_)<1.6)&(z<2.2))
    X=IV[None]*np.array([.011,.011,.17])*ok[:,None,None]+np.c_[RX,RY,z][:,None]; wm.vertices.foreach_set('co',X.astype(np.float32).ravel()); wm.update()
# ---------- light ----------
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
KL=light((3,-9,9),(0,0,3),5,520,(1,.95,.9))
sl=bpy.data.lights.new('sun','SUN'); sl.angle=.06; so=bpy.data.objects.new('sun',sl); C.objects.link(so); so.rotation_euler=(-Vector((-.55,-.8,.85))).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; WN=wd.node_tree; tc=WN.nodes.new('ShaderNodeTexCoord'); sx=WN.nodes.new('ShaderNodeSeparateXYZ'); rp=WN.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements.new(.16)
WN.links.new(tc.outputs['Generated'],sx.inputs[0]); WN.links.new(sx.outputs[2],rp.inputs[0]); WN.links.new(rp.outputs[0],WN.nodes['Background'].inputs[0])
def sky(r):
    for e,p,a,b in zip(rp.color_ramp.elements,(0,.16,.5),('#fff0e0','#ffc4d6','#ff9cc4'),('#b9c4ec','#8b98dc','#6670c4')):
        A,B=rgb(a),rgb(b); e.position=p; e.color=[A[i]+(B[i]-A[i])*r for i in range(4)]
    WN.nodes['Background'].inputs[1].default_value=.8; sl.energy=3-2.2*r; sl.color=(1,.93-.03*r,.84+.16*r); KL.data.energy=520-120*r
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
io=lambda x:x*x*(3-2*x); out=lambda x:1-(1-x)**3
def snap(t,a,d=.42):
    k=u(t,a,a+d)-1; return max(0,-(k*k*(2.5*k+1.5)))
def snap(t,a,d=.42): return (1-u(t,a,a+d))**3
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
def bump(t,a,d=8,f=24): return math.exp(-(t-a)*d)*math.sin((t-a)*f) if t>a else 0
T1=5.42; T2=11.12 # door opens: button, remote
def pose(t):
    L=[]
    for g,x in clouds: g.location.x=x+.15*t
    r=1. if t>=7.62 else 0.; sky(r)
    # door
    if t<3.85: q=.13*io(u(t,2.15,2.45))+.012*math.sin(t*55)*(2.3<t<3.05); q*=1-u(t,3.05,3.15)**2; q=max(q,0)
    elif t<7.62: q=keys(t,[(T1+.05,0),(T1+1.25,1)])
    else: q=keys(t,[(T2+.35,0),(T2+1.2,1)])
    setdoor(q); drum.rotation_euler=(-q*9,0,0)
    hz=SL[0].location.z-.05
    for o,x in zip(ropes,(-.75,.52)):
        g=u(t,4.5,4.7); o.hide_render=g<=0; o.data.bevel_factor_end=max(g,.001); hx=.26*(1 if x>0 else -1); setw(o,[(x,-.42,2.96),(hx,.14,max(hz+.02,.1)) if hz<2.3 else (hx,.14,2.32)]); 
    # garage body
    j=bump(t,3.12,7,26)*.04+bump(t,T1,5,20)*.03+bump(t,4.0,8,24)*.02+bump(t,12.95,6,20)*.03; gar.scale=(1+j*.5,1,1-j)
    bl=1
    for b in(.7,4.75,8.6,10.6,13.75): bl*=1-max(0,1-abs(t-b)/.09)
    op=keys(t,[(0,.85),(2.1,.85),(2.3,.2),(3.02,.2),(3.12,1.2),(3.8,.9),(5.4,1),(5.6,1.2),(7.6,1.1),(7.65,.75),(9.5,.75),(9.8,1.1),(11.4,1.0),(11.8,1.2),(13.3,1.2),(14.2,1.1)])
    gx=keys(t,[(0,-.1),(1.9,0),(3.9,0),(4.15,.9),(5.2,.7),(5.5,0),(7.62,0),(9.5,0),(9.75,-.9),(10.6,-.8),(11.1,0)]); gz=keys(t,[(0,-.9),(3.8,-.9),(4.1,-.5),(7.6,-.8),(14,-.9)])
    sm=keys(t,[(0,-1.2),(3.9,-1.1),(4.6,.4),(5.5,1.4),(7.55,1.4),(7.65,-1.2),(9.5,-1),(10,.6),(11.3,.8),(11.7,1.5)])
    setface(eG,mG,-.03,EZ-.5,.2,sm,op*bl,gx,gz,.36); mG.hide_render=True
    for o,s in zip(brow,(-1,1)): o.rotation_euler=(0,-s*-.32*(1 if sm<0 else -.35)*min(1,abs(sm)),0); o.location.z=EZ+.52+.06*max(0,sm)
    # car
    if t<1.88: cy_=mix(-6.7,-4.6,out(u(t,0,.75))); vc=True
    elif t<T1-.04: cy_=-4.6; vc=False
    elif t<7.62: cy_=-5.2; vc=True
    else: cy_=mix(-4.9,2.1,io(u(t,12.2,13.45))); vc=True
    vis(car,vc); car.location=(0,cy_,0); cb.location=(0,0,.012*math.sin(t*38)+.03*bump(t,.75)); cb.rotation_euler=(.05*bump(t,.6,6,16)-.03*math.sin(math.pi*u(t,12.2,12.7)),0,0)
    for x in WHS: x.rotation_euler=(-cy_/.36,0,0)
    # frog
    vf=not 3.85<=t<T1-.04; vis(frog,vf); inc=t<1.88 or t>=7.62; fs=1.0; dy=0; fr=fh_=0; a0=a1=(.0,0,0); lean=0; mouth=.5; eo=1; ex=0; sg=0
    if inc:
        frog.location=(-.38,cy_-.12,.72+cb.location.z)
        if t<1.88: h=keys(t,[(0,-2.6),(.8,-2.6),(1.05,-1.15),(1.9,-1.0)]); mouth=-.6; a0=(-1.2,0,0); a1=(-1.2-.3*max(0,math.sin(t*14)),0,0)
        elif t<9.42: h=-1.05+.12*math.sin(t*9); mouth=-1.3; a0=(-1.7,0,-.4+.2*math.sin(t*12)); a1=(-1.1,0,0)
        elif t<T2+.75: h=keys(t,[(9.42,-1.1),(10.9,-1.1),(11.2,-1.75)]); mouth=1.2; a0=(-1.65-.1*bump(t,11.2,6,20),0,-.1); a1=(-1.1,0,0)
        else: h=keys(t,[(11.9,-1.4),(12.3,-2.7)]); mouth=1.4; a0=(-1.4,0,0); a1=(-1.4,0,0)
        fr=h if t>=7.62 and t<12 else mix(h,-2.8,.5); fh_=h-fr
    elif t<3.85:
        up=q/.13*.3; pull=1 if t<3.1 else 0; frog.location=(0,-.62,0); fr=math.pi; lean=.0; a0=a1=(-.75-.25*pull+.03*math.sin(t*50)*pull,0,0); dy=.06*up; fh_=keys(t,[(3.2,0),(3.45,-2.3)]); mouth=-1.2; eo=.9
        if t>3.1: frog.location=(0,-.62-.3*io(u(t,3.1,3.25)),.0); lean=-.25*(1-u(t,3.3,3.6))*u(t,3.1,3.2); a0=a1=(-.1,0,0)
        k_=.02*math.sin(t*55)*(2.3<t<3.05); frog.location.x=k_
    else:
        pr=u(t,T1-.02,T1+.1); frog.location=(-2.12,-.78,0); fr=keys(t,[(5.9,math.pi),(6.2,math.pi*2-.25+0)]); fh_=0; a0=(-1.45,0,0) if t<5.9 else (-2.9,0,.0); a1=(-1.45,0,0) if t<5.7 else ((-.2,0,0) if t<5.95 else (-2.9,0,0)); mouth=1.4
        frog.location.z=.22*abs(math.sin((t-6.05)*8.5))*(t>6.05); 
    frog.rotation_euler=(lean,0,fr); fh.rotation_euler=(0,.08*math.sin(t*5),fh_); fb.scale=(1-dy*.5,1,1+dy)
    for o in legs: o.hide_render=not vf or inc
    for e,a in zip(arm,(a0,a1)): e.rotation_euler=a
    if inc: arm[0].scale=arm[1].scale=(1,1,1)
    dbl=1-max(0,1-abs(((t*.7)%2)-1)/.06); setface(eF,mF,-.40,-.1,.17,mouth,eo*dbl,ex,.1,.135)
    for b in mF.data.splines[0].bezier_points: b.co.y=-.372+1.15*b.co.x**2
    vis(rem,vf and t>=9.62); k=snap(t,9.62,.35); rem.scale=(1.6*(1-k)+.01,)*3; rem.rotation_euler=(-1.35*(1-u(t,10.95,11.1)),0,0)
    for i,o in enumerate(sweat): a=((t-3.1)*2.0+i*.0); v=0<a<1; o.hide_render=not v; an=math.pi*(i+.5)/5; o.location=(.75*math.cos(an)*(.5+a),-.95,1.3+.9*math.sin(an)*(.4+a)-.9*a*a); o.scale=(1,1,1.4)
    # parts
    for o,P,a,rx in((mot,MP,3.9,0),(unoH,UP,4.08,q90),(drv,RP,4.24,q90),(bat,BP,4.4,0),(btn,BT,4.32,0),(ir,IP,9.72,0)):
        k=snap(t,a,.34); vis(o,t>=a); s=-1 if P.x<-1 else (1 if P.x>1 else 0); o.location=P+Vector((1.3*k*s,-1.8*k,1.3*k)); o.rotation_euler=(rx-.8*k,0,.6*k*s)
    led.hide_render=t<5.2
    btc.location.y=-.12+.07*u(t,T1-.03,T1+.03)*(1-u(t,5.75,5.9))
    g=u(t,4.65,5.2)
    for o in W1+wb: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<.01
    g=u(t,10.0,10.55)
    for o in wi: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<.01
    setrain(t,t>=7.62,cy_)
    for i,o in enumerate(pud): p=.55+.12*(t-7.6); o.hide_render=t<7.62; o.scale=(p*1.2,p*.7,1)
    # IR flashes from the remote to the receiver
    bpy.context.view_layer.update(); A=rem.matrix_world@Vector((0,0,-.3)); B=IP+Vector((0,-.25,.03)); D=B-A
    for i,o in enumerate(rg):
        q=(t-T2)*2.6-i*.13; o.hide_render=not 0<q<1; o.location=A+D*max(0,min(1,q)); R=.1+.1*q; o.scale=(R,R,R); o.rotation_euler=D.to_track_quat('Y','Z').to_euler()
    # camera
    if t<1.88: q=t/1.88; look((-2.9+.3*q,-16.6+.9*io(q),5.6),(.05,-1.0,3.05),51,(0,-1,2),14)
    elif t<3.82: q=(t-1.88)/1.94; look((-1.2+.5*q,-10.6+.5*io(q),2.4),(0,-.2,2.95),44,(0,-.6,1.2),14)
    elif t<T1-.04: q=(t-3.82)/1.56; look((2.1-.3*q,-11.4+.3*q,3.2),(.55,0,3.0),44,(1.2,-.2,2.5),13)
    elif t<7.62: q=(t-T1+.04)/2.24; look((-2.2+.5*io(q),-16.0+.8*io(q),5.4),(0,-.9,3.05),51,(0,-.5,2),14)
    elif t<9.42: q=(t-7.62)/1.8; look((-5.6+.3*q,-12.2+.5*q,3.7),(-.3,-3.0,2.55),41,(-.4,-4.9,1.7),12)
    elif t<11.08: q=(t-9.42)/1.66; look((-5.0+.2*q,-11.6+.2*q,3.3),(-.2,-2.4,2.7),40,(-1.2,-3.0,2),12)
    else: q=u(t,11.08,14.2); look((-3.6+1.5*io(q),-16.2+1.0*io(q),5.5-.6*io(q)),(0,-1.0,3.05),51,(0,-1,2),16)
    KL.location=cam.location+Vector((1.5,-.5,5)); KL.rotation_euler=(Vector((0,0,2.6))-KL.location).to_track_quat('-Z','Y').to_euler()
    if 4.2<t<T1-.04: L=[('MOTOR',MP+Vector((1.17,-.2,.1)),(-1.0,.55))]
    if 4.62<t<T1-.04: L+=[('L298N (PINS 7, 8, 9)',RP+Vector((-.3,-.2,0)),(-2.4,-.5)),('BUTTON (PIN 2)',BT+Vector((0,-.25,0)),(1.3,-1.5))]
    if 10.0<t<11.04: L=[('IR RECEIVER (PIN 11)',IP+Vector((0,-.2,0)),(1.2,-1.3))]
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
