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
# ---------- garden ----------
LAWN=mat('lawn','#b9e25c',.95); FAR=mat('far','#8ed36a',.95); SOIL=mat('soil','#7a4a2e',.95); PNK=mat('pnk','#ff7fb0',.4,coat=.4); VIO=mat('vio','#a583ff',.4,coat=.3); GRN=mat('grn','#2fae55',.5,coat=.2)
box(160,160,.1,(0,40,-.05),LAWN,None,0)
GB=mat('gb','#3fb24f',.7); nt=GB.node_tree; ge=nt.nodes.new('ShaderNodeNewGeometry'); xs=nt.nodes.new('ShaderNodeSeparateXYZ'); mr=nt.nodes.new('ShaderNodeValToRGB')
for e,(p,c) in zip(mr.color_ramp.elements,((.05,'#b9e25c'),(.34,'#3fbb50'))): e.position=p; e.color=rgb(c)
nt.links.new(ge.outputs['Position'],xs.inputs[0]); nt.links.new(xs.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],bs(GB).inputs['Base Color'])
BED=Vector((1.62,-2.2,0)); BR=(1.25,.75)
rs=np.random.RandomState(4); gx=rs.uniform(-5.2,5.2,62000); gy=rs.uniform(-8.5,4.5,62000)
k_=(((gx-BED.x)/BR[0])**2+((gy-BED.y)/BR[1])**2>1.02)&(np.abs(gx)<1.6+(gy+13)*.33); gx=gx[k_]; gy=gy[k_]; NB=len(gx)
gh=rs.uniform(.17,.29,NB); ga=rs.uniform(0,6.283,NB); gl=rs.uniform(.15,.5,NB); gl2=rs.uniform(0,6.283,NB)
F=np.arange(NB)[:,None]*5; F=np.concatenate([F+[0,1,2],F+[1,3,2],F+[2,3,4]]).tolist(); gm=bpy.data.meshes.new('g'); gm.from_pydata(np.zeros((NB*5,3)).tolist(),[],F); fin(bpy.data.objects.new('g',gm),GB)
# fence, shed, trees, hills
for i in range(-9,10):
    x=i*.78; box(.42,.1,1.15,(x,4.9,.6),WH,None,.03); q=cyl(.297,.3,(x,4.9,1.3),WH,None,n=4,r2=.03,bev=0); q.rotation_euler=(0,0,math.pi/4); q.scale=(1,.24,1)
for z in(.4,.9): box(15,.07,.14,(0,5.0,z),WH,None,.02)
for a in((-4.4,12,2.8,2.3,0),(5.4,14,2.6,2.6,1)): house(*a[:4],HC[a[4]],(ROOF,ROOF2)[a[4]])
for x,y,s_,k in((3.0,7.6,1.35,1),(-1.6,9.5,1.5,0),(1.0,13,1.7,3),(-6.6,8,1.5,2),(6.8,8.5,1.4,0),(-3.4,17,1.8,1)): tree(x,y,s_,k)
HL=[mat(f'hl{i}',c,.9) for i,c in enumerate(('#7fd6a8','#a9e07c','#63c4b4'))]
for x,y,r,k in((-12,52,13,0),(12,54,14,1),(0,64,13,2),(28,58,13,2),(-30,58,13,1)): ball(r,(x,y,-r*.42),HL[k]).scale=(1.5,1,.8)
clouds=[]
for x,y,z,s_ in((-6.5,42,15.5,1.4),(7.5,46,20.5,1.5)):
    g=empty(None,(x,y,z)); g.scale=(s_,)*3; clouds.append((g,x))
    for a,b,r in((0,0,1.25),(-1.4,-.25,.85),(1.4,-.2,.95),(.55,.55,.9),(-.6,.4,.8)): ball(r,(a,0,b),CLD,g)
# ---------- flowers ----------
q=ball(1,BED,SOIL); q.scale=(BR[0],BR[1],.16)
def flower(x,y,h,P,r):
    g=empty(None,(BED.x+x,BED.y+y,.08)); cyl(.045,h,(0,.05,h/2),GRN,g,n=16); hd_=empty(g,(0,0,h)); pet=empty(hd_)
    for i in range(9):
        a=i*2*math.pi/9; o=ball(r*.46,(r*1.0*math.cos(a),.05,r*1.0*math.sin(a)),P,pet); o.scale=(1.15,.38,.8); o.rotation_euler=(0,-a,0)
    o=ball(r*.82,(0,0,0),YEL if P is not YEL else CRM,hd_); o.scale=(1,.42,1); E,m=face(hd_,(-r*.32,r*.32),-r*.38,r*.16,r*.25,-r*.3,r*.24,.016)
    A=[]
    for s in(-1,1): e=empty(g,(0,.02,h*.42)); o=ball(.2,(s*.2,0,0),GRN,e); o.scale=(1.15,.25,.45); A.append((e,s))
    return dict(g=g,h=hd_,E=E,m=m,r=r,A=A,H=h,pet=pet)
FL=[flower(-.62,-.1,.85,PNK,.32),flower(.08,.12,1.2,WH,.36),flower(.74,-.12,.8,VIO,.32)]
# the plain tulip that gets mown
TUL=Vector((.72,-1.2,0)); tul=empty(None,TUL); cyl(.035,.5,(0,0,.25),GRN,tul,n=12); th=empty(tul,(0,0,.55)); cups=[]
for i in range(5): a=i*2*math.pi/5; o=ball(.12,(.07*math.cos(a),.07*math.sin(a),.05),RE,th); o.scale=(.75,.75,1.4)
bits=[ball(.075,(0,0,-5),RE) for _ in range(14)]
for o in bits: o.scale=(1,.35,1.3)
clip=[ball(.05,(0,0,-5),GRN) for _ in range(46)]
for o in clip: o.scale=(.5,.3,1.8)
# ---------- mower: forward is -Y ----------
mow=empty(); bod=empty(mow); box(1.5,1.9,.74,(0,0,.74),CY,bod,.2); box(1.56,1.96,.16,(0,0,.42),CRM,bod,.07); box(1.0,.95,.1,(0,.12,1.13),TE,bod,.04); cyl(.6,.07,(0,0,.27),SI,bod)
for x in(-.56,.56): wire([(x,.75,.95),(x*.98,1.2,1.55),(x*.9,1.7,2.05)],SI,bod,.045)
o=cyl(.075,1.3,(0,1.72,2.07),BK,bod,'x'); cyl(.085,.28,(0,1.72,2.07),RE,bod,'x')
eM,mM=face(bod,(-.31,.31),-.955,.92,.25,.6,.22,.034)
for s in(-1,1): q=ball(.09,(s*.58,-.93,.66),PNK,bod); q.scale=(1.2,.3,.8)
mot=[]
for s in(-1,1):
    e=empty(mow,(0,0,0)); box(.26,.74,.3,(s*.86,.2,.44),YEL,e,.04); cyl(.13,.3,(s*.86,-.27,.44),SI,e,'y'); cyl(.05,.3,(s*1.0,.42,.44),WH,e,'x')
    w=empty(e,(s*1.16,.42,.44)); cyl(.44,.24,(0,0,0),RU,w,'x',.05); cyl(.27,.26,(0,0,0),CRM,w,'x',.02); cyl(.09,.3,(0,0,0),YEL,w,'x',.01)
    for i in range(5): a=i*2*math.pi/5; cyl(.05,.275,(0,.17*math.cos(a),.17*math.sin(a)),DK,w,'x',0,16)
    for i in range(16): a=i*2*math.pi/16; box(.25,.09,.06,(0,.44*math.cos(a),.44*math.sin(a)),RU,w,.01,(a+math.pi/2,0,0))
    c=ball(.13,(s*.45,-.7,.13),SI,e); mot.append((e,w,s))
TL=math.radians(52)
def tilt(loc): e=empty(bod,loc); e.rotation_euler=(TL,0,0); return e
UP=Vector((-.40,.1,1.52)); unoH=tilt(UP); uno=empty(unoH,(-.85*.47,0,0)); uno.scale=(.47,)*3; mkuno(uno); led=ball(.05,(.62,.32,.13),LEDON,uno); sup=[box(.6,.3,.42,(-.4,.33,1.33),DK,bod,.03),box(.5,.3,.42,(.4,.33,1.33),DK,bod,.03)]
DP=Vector((.40,.1,1.52)); drv=tilt(DP); box(.6,.6,.04,(0,0,0),RE,drv,.015); box(.3,.2,.26,(0,.12,.14),BK,drv,.01)
for i in range(6): box(.02,.2,.12,(-.13+.052*i,.12,.31),BK,drv,0)
for x,y,a,b in((-.25,0,.08,.26),(.25,0,.08,.26),(-.1,-.24,.3,.09)): box(a,b,.1,(x,y,.07),BL,drv,.01)
text('L298N',.1,(0,-.1,.026),WH,drv)
pU=lambda x,y,z=.04: unoH.location+Quaternion((1,0,0),TL)@Vector((x,y,z)); pD=lambda x,y,z=.06: drv.location+Quaternion((1,0,0),TL)@Vector((x,y,z))
wD=[]
for i,M in enumerate((ORG,GR,PU,WH)):
    a=pU(-.05+.07*i,.27,.09); b=pD(.09+.045*i,-.27,.06); wD.append(wire([a,a+Vector((.02,-.1,.14-.02*i)),Vector((.0+.03*i,-.13-.02*i,1.62-.05*i)),b+Vector((-.03,-.12,-.02)),b],M,bod,.016))
wM=[]
for s in(-1,1):
    for i,M in enumerate((RE,BK)):
        a=pD(s*.27,.05-.1*i,.12); 
        P=[a,a+Vector((s*.1,-.08,.1)),Vector((s*.72,.05-.1*i,1.2)),Vector((s*.83,.0-.1*i,.85)),Vector((s*.88,.05-.12*i,.58))] if s>0 else [a,Vector((.03,.42,1.86-.05*i)),Vector((-.5,.45,1.84-.05*i)),Vector((-.76,.3-.1*i,1.25)),Vector((-.86,.12-.1*i,.85)),Vector((-.88,.05-.12*i,.58))]
        wM.append(wire(P,M,bod,.018))
SP=Vector((0,-.72,1.3)); sen=empty(bod,SP); box(1.0,.06,.46,(0,0,0),BL,sen,.02)
for s in(-1,1): cyl(.18,.24,(s*.28,-.14,.01),SI,sen,'y',.015); cyl(.14,.02,(s*.28,-.265,.01),DK,sen,'y',0)
text('HC-SR04',.075,(0,-.035,.185),WH,sen,(math.pi/2,0,0))
wH=[]
for i,(M,x,y) in enumerate(((RE,.0,-.27),(GR,.16,.27),(PU,.12,.27),(BK,.06,-.27))):
    a=SP+Vector((-.09+.06*i,.05,-.1)); b=pU(x,y,.09); wH.append(wire([a,a+Vector((-.05,.12,.03)),(a+b)/2+Vector((-.03*i,-.03,.1 if y<0 else .32)),b+Vector((0,-.1,.08)),b],M,bod,.016))
rings=[ring(RING,.022) for _ in range(5)]
# ---------- snail ----------
sn=empty(); SK=mat('sk','#ffd9a8',.5,coat=.3); q=ball(.16,(0,0,.1),SK,sn); q.scale=(2.1,.8,.6); q=ball(.14,(.34,0,.24),SK,sn); q.scale=(.85,.8,1.2); q=ball(.25,(-.06,0,.33),PNK,sn); q.scale=(1,.62,1); q=ball(.16,(-.06,-.07,.33),CRM,sn); q.scale=(1,.62,1); q=ball(.08,(-.06,-.13,.33),PNK,sn)
for s in(-1,1): cyl(.018,.2,(.38,s*.06,.44),SK,sn,n=10,bev=0); ball(.055,(.38,s*.06,.56),WH,sn); ball(.032,(.41,s*.06-.035,.565),BK,sn)
wire([(.38,-.105,.22),(.42,-.1,.195),(.455,-.06,.21)],BK,sn,.011)
# ---------- light ----------
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
KL=light((4,-9,8),(0,0,2),5,420,(1,.95,.88))
sl=bpy.data.lights.new('sun','SUN'); sl.angle=.05; sl.energy=3.0; sl.color=(1,.92,.78); so=bpy.data.objects.new('sun',sl); C.objects.link(so); so.rotation_euler=(-Vector((-.5,-.75,.75))).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; WN=wd.node_tree; tc=WN.nodes.new('ShaderNodeTexCoord'); sx=WN.nodes.new('ShaderNodeSeparateXYZ'); rp=WN.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements.new(.16)
for e,(p,c) in zip(rp.color_ramp.elements,((0,'#fff6c9'),(.16,'#9fe8f2'),(.5,'#38a6ee'))): e.position=p; e.color=rgb(c)
WN.links.new(tc.outputs['Generated'],sx.inputs[0]); WN.links.new(sx.outputs[2],rp.inputs[0]); WN.links.new(rp.outputs[0],WN.nodes['Background'].inputs[0]); WN.nodes['Background'].inputs[1].default_value=.85
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
io=lambda x:x*x*(3-2*x); out=lambda x:1-(1-x)**3
def snap(t,a,d=.42):
    k=u(t,a,a+d)-1; return max(0,-(k*k*(2.5*k+1.5)))
def vis(o,v):
    for q in [o]+list(o.children_recursive): q.hide_render=not v
END=14.2; ZOOM=.76
def look(loc,to,lens,f=None,fst=5):
    cam.location=loc; d=Vector(to)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens*ZOOM; cam.data.dof.focus_distance=(Vector(f or to)-Vector(loc)).length; cam.data.dof.aperture_fstop=fst/10
def keys(t,K,e=io):
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b: return mix(x,y,e(u(t,a,b)))
    return K[-1][1]
from mathutils import Matrix
def keys(t,K,e=io):
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b: return mix(x,y,e(u(t,a,b)))
    return K[-1][1]
lin=lambda x:x
CUT=8.78; DT=1/96; TAB={}
def run(t0,t1,p,yaw,V):
    x,y=p; d=0; n=0
    for i in range(round(t0/DT),round(t1/DT)+1):
        t=i*DT; a=math.radians(yaw(t)); v=keys(t,V,lin); TAB[i]=(x,y,a,d,v); x+=math.sin(a)*v*DT; y-=math.cos(a)*v*DT; d+=v*DT
MA=(-1.25,1.55); MB=(-1.6,1.3)
run(0,CUT-DT,MA,lambda t:38,[(5.35,0),(5.6,1.0),(6.9,1.05),(7.65,1.1),(7.9,.0),(8.15,0),(8.3,-.5),(CUT,-.35)])
run(CUT,14.3,MB,lambda t:keys(t,[(8.78,38),(10.7,38),(11.75,42),(12.4,-16),(13.3,-10),(14.3,6)]),[(8.78,0),(10.69,0),(10.8,1.5),(11.35,1.5),(11.7,0),(12.25,0),(12.6,1.7),(14.3,2.0)])
mp=lambda t:TAB[min(max(round(t/DT),0),max(TAB))]
def cutT(t0,t1):
    c=np.full(NB,99.)
    for i in range(round(t0/DT),round(t1/DT),3):
        x,y,a,d,v=TAB[i]; m=((gx-x)**2+(gy-y)**2<.74**2)&(c>90); c[m]=i*DT
    return c
cA=cutT(5.36,CUT-.05); cB=cutT(10.7,14.25)
def grass(t):
    G=keys(t,[(0,.6),(1.9,.6),(3.4,1.95),(3.74,2.0)]) if t<3.75 else (1.5 if t<5.45 else 1.2)
    c=(cA<t)|((t>=CUT)&(cB<t)); h=gh*G; full=h.copy(); h=np.where(c,.06,h); ln=gl*h+np.where(c,0,.035*np.sin(t*2.6+gx*1.3+gy*.7)*full/.25)
    ca,sa=np.cos(ga),np.sin(ga); lx,ly=np.cos(gl2)*ln,np.sin(gl2)*ln; w=.026
    V=np.zeros((NB,5,3)); 
    for j,(s,f,k) in enumerate(((-1,0,0),(1,0,0),(-.8,.5,.3),(.8,.5,.3),(0,1,1))): V[:,j,0]=gx+s*w*ca+lx*k; V[:,j,1]=gy+s*w*sa+ly*k; V[:,j,2]=h*f
    gm.vertices.foreach_set('co',V.ravel()); gm.update()
HITT=7.72
CR=np.random.RandomState(2).uniform(-1,1,(60,4))
def pose(t):
    L=[]; x,y,a,d,v=mp(t); grass(t)
    hop=0
    on=t>=3.9; k=snap(t,3.9,.4)
    low=-.27 if t<4.15 else mix(-.27,0,out(u(t,4.15,4.4)))+.09*math.exp(-(t-4.15)*6)*math.sin((t-4.15)*17)
    str_=(1.95<t<3.4); shx=.035*math.sin(t*55)*str_; lean=0
    if str_: lean=.05*math.sin((t-1.95)*9)
    mow.location=(x+shx,y,0); mow.rotation_euler=(0,0,a+.02*math.sin(t*50)*str_)
    vib=.008*math.sin(t*60)*(abs(v)>.1)
    if t>7.65: lean+=.16*math.exp(-(t-7.65)*5)*math.cos((t-7.65)*12)*(t<8.78)
    if t>11.45: lean+=.10*math.exp(-(t-11.45)*5)*math.cos((t-11.45)*12)
    bod.location=(0,0,low+vib); bod.rotation_euler=(lean,0,0)
    sq=1-(.10*math.exp(-t*4)*math.sin(t*15) if t<1.4 else 0)
    for b in(4.3,9.35): sq*=1-(.06*math.exp(-(t-b)*8)*math.sin((t-b)*22) if t>b else 0)
    bod.scale=(1+(1-sq)*.5,1+(1-sq)*.5,sq)
    for e,w,s in mot:
        vis(e,on); e.location=(s*2.2*k,-.3*k,.9*k); w.rotation_euler=(-d/.44 if t>5.3 else (-6*k),0,0)
        if 11.75<t<12.5: w.rotation_euler=(-d/.44+s*(t-11.75)*5,0,0)
    von=t>=4.25; k=snap(t,4.25,.35); vis(drv,von); drv.location=DP+Vector((.5*k,-1.2*k,1.3*k)); drv.rotation_euler=(TL-.8*k,0,.6*k)
    k=snap(t,4.4,.35); vis(unoH,t>=4.4); sup[0].hide_render=t<4.4; sup[1].hide_render=t<4.25; unoH.location=UP+Vector((-.6*k,-1.2*k,1.3*k)); unoH.rotation_euler=(TL-.8*k,0,-.6*k); led.hide_render=t<5.2
    g=u(t,4.72,5.1)
    for o in wD+wM: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<=.01
    vis(sen,t>=9.0); k=snap(t,9.0,.4); sen.location=SP+Vector((.6*k,-1.8*k,1.2*k)); sen.rotation_euler=(.7*k,0,1.0*k); g=u(t,9.42,9.85)
    for o in wH: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<=.01
    fw=Vector((math.sin(a),-math.cos(a),0)); rt=Vector((math.cos(a),math.sin(a),0)); O=Vector((x,y,0)); base=O+fw*1.05+Vector((0,0,1.3)); D=2.0
    ro=(9.95<t<10.7) or (10.85<t<11.9)
    for i,o in enumerate(rings):
        q=(t*1.7+i/5)%1; o.hide_render=not ro or q<.06; r=.13+.26*q; o.scale=(r,1,r); o.location=base+(fw*D+Vector((0,0,-.45)))*q; o.rotation_euler=(0,0,a)
    # clippings fly to both sides
    for i,o in enumerate(clip):
        T=.55; ph=(t/T+i/len(clip)); q=ph%1; tb=t-q*T; mv=(5.5<tb<7.75) or (10.72<tb<11.6) or tb>12.5; r=CR[i]
        if not mv or tb<0: o.hide_render=True; continue
        bx,by,ba,_,_=mp(tb); s=1 if i%2 else -1; R=Vector((math.cos(ba),math.sin(ba),0)); Fd=Vector((math.sin(ba),-math.cos(ba),0)); qs=q*T
        p=Vector((bx,by,.3))+R*s*(.75+qs*(1.5+r[0]*.7))+Fd*(-.2+r[1]*.5)+Vector((0,0,qs*(3.0+r[2])-6.5*qs*qs)); o.location=p; o.hide_render=p.z<.03; o.rotation_euler=(t*9+i,t*7+i*2,i)
    hit=t>=HITT; vis(th,not hit); tul.scale=(1,1,.35) if hit else (1,1,1); tul.rotation_euler=(0,.06*math.sin(t*2.4)+(.12*math.sin(t*28) if 7.0<t<HITT else 0),0)
    for i,o in enumerate(bits):
        q=t-HITT; r=CR[20+i]
        if q<0 or t>CUT: o.hide_render=True; continue
        p=TUL+Vector((r[0]*1.7*q,-.3*q+r[1]*1.2*q,.6+q*(3.4+r[2])-4.2*q*q)); o.location=(p.x,p.y,max(p.z,.12)); o.hide_render=False; o.rotation_euler=(q*8*r[0],q*7*r[1],i)
    # snail
    if t<3.75: sx=keys(t,[(0,-2.5),(3.75,1.35)],lin); sn.location=(sx,-.35-.15*u(t,0,3.75),.0+.02*abs(math.sin(t*9))); sn.rotation_euler=(0,0,-.1); sn.scale=(1.25*(1+.06*math.sin(t*9)),1.25,1.25); sn.parent=None
    elif t<8.78: sn.location=(3.0,-.6,0) ; sn.rotation_euler=(0,0,-.3); sn.hide_render=False
    vis(sn,t<3.75 or t>=10.7)
    if t>=10.7: sn.parent=bod; sn.location=(.42,.75,1.1); sn.rotation_euler=(0,0,-math.pi/2-a+.9+.12*math.sin(t*6)); sn.scale=(1.1,)*3
    if t>=10.7: sn.location=(0,1.72,2.14+.015*math.sin(t*20)); sn.rotation_euler=(0,0,-.35)
    # faces
    bl=1
    for q in(.9,3.85,5.2,9.95,10.95,12.6,13.6): bl*=1-max(0,1-abs(t-q)/.09)
    sm=keys(t,[(0,1.1),(1.7,1.1),(1.95,-1),(3.8,-1),(4.5,.9),(5.4,1.3),(7.68,1.5),(7.76,-1.2),(8.8,-1),(9.5,.8),(11.35,1.0),(11.5,.1),(12.2,.3),(12.7,1.4),(20,1.5)])
    op=keys(t,[(0,1),(1.95,1),(2.1,.5),(3.2,.5),(3.45,1.05),(5.7,1.05),(5.95,.13),(7.7,.13),(7.78,1.25),(8.5,1.1),(11.35,1.05),(11.45,1.25),(12.2,1.0),(20,1.05)])
    lx=keys(t,[(0,-.9),(1.6,.0),(1.95,-.2),(2.4,-.9),(3.4,.6),(3.9,-.7),(5.3,-.7),(5.6,0),(7.8,.3),(8.7,-.2),(9.0,0),(10.0,-.4),(10.8,.3),(11.8,.3),(12.6,-.2),(13.4,.3),(20,.1)]); lz=keys(t,[(0,-.5),(1.95,-.5),(3.7,-.3),(4.2,.7),(5.3,.2),(7.7,0),(7.9,-.7),(8.9,-.2),(9.2,.8),(9.9,.5),(10.7,0),(20,.1)])
    setface(eM,mM,-.955,.6,.22,sm,op*bl,lx,lz,.25)
    fear=keys(t,[(0,0),(6.3,0),(6.7,1),(8.78,1)]) if t<8.78 else keys(t,[(10.7,0),(10.9,.0),(11.2,1),(11.9,1),(12.3,0),(20,0)]); joy=u(t,12.2,12.5)
    for i,f in enumerate(FL):
        b=1-max(0,1-abs(((t+i*.7)%2.3)-1)/.09) if fear<.3 else 1
        f['g'].rotation_euler=(0,.05*math.sin(t*2.2+i)+fear*(.16+.05*math.sin(t*37+i))+joy*.16*math.sin(t*8.1+i*.9),0); f['g'].location.z=.08+joy*.12*abs(math.sin(t*8.1+i))
        f['pet'].rotation_euler=(0,joy*1.4*(t-12.2),0); r=f['r']
        setface(f['E'],f['m'],-r*.38,-r*.32,r*.24,mix(1.1,-1.2,fear)+joy*.5,b*(1+.22*fear),mix(.5*math.sin(t*1.3+i),-.9,fear) if not joy else -.6,mix(-.1,.6,fear),r*.25)
        for e,s in f['A']: e.rotation_euler=(0,-s*(.25+fear*.9+joy*(.6+.35*math.sin(t*16+i))),0)
    for g_,x_ in clouds: g_.location.x=x_+.12*t
    # camera
    if t<1.85: q=t/1.85; look((-.75+.1*q,-6.0+.4*io(q),2.9),(-1.05,.6,.98),50,(-1,.6,.8),9)
    elif t<3.75: q=(t-1.85)/1.9; look((-.65-.15*q,-5.6+.5*io(q),2.75-.5*q),(-1.05,.6,.98),50,(-1,.6,.8),9)
    elif t<5.45: q=t-3.75; look((-2.7+.25*q,-4.7+.1*q,3.0),(-1.2,1.3,1.05),50,(-1.2,.9,1.2),9)
    elif t<7.15: q=(t-5.45)/1.7; look((-.1+.3*q,-10.8+1.0*io(q),4.3),(.25+.25*q,-.3-.3*q,1.4),50,(0,0,.6),12)
    elif t<8.78: q=(t-7.15)/1.63; look((.5,-9.6+.5*io(q),3.3),(.72,-1.2,1.45),50,(.8,-1.6,.8),12)
    elif t<10.7: q=t-8.78; look((-.25-.2*q,-4.3+.1*q,2.8),(-1.4,1.0,1.3),50,(-1.6,.3,1.3),10)
    else: q=u(t,10.7,14.2); look((.1+.1*io(q),-11.0-.5*io(q),4.4+.7*io(q)),(.3-.1*io(q),-.75,1.45-.2*io(q)),50,(0,-1,.7),12)
    KL.location=cam.location+Vector((1.5,-1.5,4)); KL.rotation_euler=(Vector((0,0,1))-KL.location).to_track_quat('-Z','Y').to_euler(); KL.data.energy=300
    W=lambda p:tuple(O+Matrix.Rotation(a,3,'Z')@(Vector(p)+Vector((0,0,0))))
    if 4.3<t<5.45: L=[('2 MOTORS',W((-.98,.0,.5)),(.6,-3.0))]
    if 4.65<t<5.45: L+=[('L298N DRIVER',W((.4,-.1,1.62)),(1.2,2.2))]
    if 9.4<t<10.7: L=[('HC-SR04 (TRIG 7, ECHO 8)',W((0,-.95,1.12)),(.4,-2.4))]
    return L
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
