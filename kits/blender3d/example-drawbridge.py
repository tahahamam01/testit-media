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
# ---------- toy land: pink sky, blue river along y, green banks ----------
WZ=-.5
box(9,220,.1,(0,40,WZ-.05),SEA,None,0)
for s in(-1,1): box(60,130,2,(s*31.9,40,-1),GRASS,None,.14); box(.3,130,.14,(s*1.98,40,.03),STONE,None,.05)
random.seed(8)
TR=[mat(f'tr{i}',c,.6,coat=.2) for i,c in enumerate(('#2fae7a','#ff8fb0','#53c79a','#ffb35c'))]; TRK=mat('trk','#a8693f',.7)
def tree(x,y,s,k):
    g=empty(None,(x,y,0)); g.scale=(s,)*3; cyl(.11,.9,(0,0,.45),TRK,g,n=20)
    if k%2: ball(.62,(0,0,1.3),TR[k],g)
    else: cyl(.7,1.0,(0,0,1.15),TR[k],g,r2=.3,bev=.05); cyl(.52,.95,(0,0,1.8),TR[k],g,r2=.03,bev=.05)
for x,y,s,k in((-5.4,3.6,1.1,1),(-5.0,6.5,1.5,0),(-3.4,9,1.4,2),(-5.6,11,1.7,3),(3.2,4.4,1.1,0),(4.6,7.5,1.5,1),(3.3,10.5,1.4,3),(5.9,12.5,1.7,2),(3.5,-3.2,.8,3),(-4.6,-4.5,.9,2),(-6.5,-6,1.3,1),(5.6,-5.5,1.2,0),(-3.6,16,1.6,0),(3.8,17,1.6,2),(-6.5,1.0+3,1.4,3)): tree(x,y,s,k)
HC=[mat(f'h{i}',c,.7) for i,c in enumerate(('#fff1d6','#bfe3ff','#ffd873'))]; ROOF=mat('roof','#ff6f61',.45,coat=.3); ROOF2=mat('roof2','#7f6bd9',.45,coat=.3)
def house(x,y,w,h,M,Rf):
    g=empty(None,(x,y,0)); box(w,2,h,(0,0,h/2),M,g,.06)
    V=[(-w/2-.15,-1.15,0),(w/2+.15,-1.15,0),(w/2+.15,1.15,0),(-w/2-.15,1.15,0),(0,-1.15,1.2),(0,1.15,1.2)]; m=bpy.data.meshes.new('p'); m.from_pydata(V,[],[(0,3,2,1),(0,1,4),(3,5,2),(0,4,5,3),(1,2,5,4)]); o=bpy.data.objects.new('p',m); o.location=(0,0,h); fin(o,Rf,g,.05)
    for s in(-1,1): box(.6,.08,.9,(0,s*1.01,.45),BRN,g,.03); box(.42,.08,.45,(-.6*s,s*1.01,h*.68),GLS,g,.03)
for a in((-4.6,14,2.2,2.2,0),(5.0,15,2.2,2.6,1),(6.6,9.5,2,2,2),(-7.4,8.5,2.2,2.4,1),(-7.5,-15,2.2,2.2,0),(-10,-24,2.4,2.2,2)): house(*a[:4],HC[a[4]],(ROOF,ROOF2,ROOF)[a[4]])
HL=[mat(f'hl{i}',c,.9) for i,c in enumerate(('#b7a4ea','#8fd6b4','#d3b4ee'))]
for x,y,r,k in((-12,62,13,0),(14,66,15,2),(0,72,11,1),(26,60,12,1),(-28,60,12,1),(-16,-62,13,0),(6,-66,15,2),(-34,-55,12,1)): ball(r,(x,y,-r*.42),HL[k]).scale=(1.5,1,.8)
clouds=[]
for x,y,z,s in((-6.5,42,15.5,1.4),(8.5,46,18.5,1.5),(1,50,24,1.6),(-12,-40,14,1.4)):
    g=empty(None,(x,y,z)); g.scale=(s,s,s); clouds.append((g,x))
    for a,b,r in((0,0,1.25),(-1.4,-.25,.85),(1.4,-.2,.95),(.55,.55,.9),(-.6,.4,.8)): ball(r,(a,0,b),CLD,g)
def face(p,xs,y,z,r,mz,mw,th):
    E=[]
    for x in xs:
        e=empty(p,(x,y,z)); q=ball(r,(0,0,0),WH,e); q.scale=(.95,.42,1.12); q=ball(r*.6,(0,-r*.32,0),BK,e); q.scale=(.9,.5,1.1); g=ball(r*.17,(r*.2,-r*.6,r*.25),WH,e); E.append((e,q,g))
    return E,wire([(-mw+mw/2*i,y,mz) for i in range(5)],BK,p,th)
def setface(E,m,y,mz,mw,sm,op,lx,lz,r):
    for i,b in enumerate(m.data.splines[0].bezier_points): x=-mw+mw/2*i; b.co=(x*(1+.12*max(0,sm)),y,mz+mw*.55*sm*((x/mw)**2-.5))
    for e,q,g in E: e.scale=(1,1,max(.08,op)); q.location=(lx*r*.38,-r*.32,lz*r*.4); g.location=(lx*r*.38+r*.2,-r*.62,lz*r*.4+r*.24)
# ---------- road + towers ----------
HX,HZ=-1.85,.67; LEN=3.75; ROAD=mat('road','#5b6270',.8); PNK=mat('pnk','#ff7fa8',.35,coat=.5)
for s in(-1,1):
    x0=1.93 if s>0 else -1.98; box(12,1.36,.62,(x0+s*6,.65,.31),STONE,None,.05); box(12,1.2,.09,(x0+s*6,.65,.70),ROAD,None,.03)
    for i in range(6): box(.42,.07,.02,(x0+s*(.5+.95*i),.65,.75),WH,None,0)
TX,TY=-2.75,-.65
crane=empty(None,(TX,TY,0)); box(1.55,1.2,.3,(0,.04,.15),STONE,crane,.06); box(1.3,1.1,3.2,(0,0,1.6),YEL,crane,.13); box(1.4,1.2,.14,(0,0,3.14),CRM,crane,.05); box(1.36,1.16,.12,(0,0,.5),CRM,crane,.04)
def roof(p,r,h,z): o=cyl(r,h,(0,0,z+h/2),PNK,p,n=4,r2=.05,bev=.05); o.rotation_euler=(0,0,math.pi/4); ball(.11,(0,0,z+h+.05),CRM,p); return o
roof(crane,1.08,.95,3.2)
back=empty(None,(TX,2.0,0)); box(1.15,1.05,.3,(0,0,.15),STONE,back,.06); box(.95,.9,3.2,(0,0,1.6),YEL,back,.1); box(1.05,1.0,.14,(0,0,3.14),CRM,back,.05); roof(back,.84,.8,3.2)
for z in(2.55,2.8): box(.16,1.8,.16,(TX+.2,.75,z),CRM,None,.03)
fT=empty(crane,(0,-.55,0)); eT,mT=face(fT,(-.29,.29),-.02,2.6,.27,2.02,.22,.035)
# ---------- leaf ----------
leaf=empty(None,(HX,0,HZ)); box(LEN,1.24,.1,(LEN/2,.65,-.03),BRN,leaf,.02)
for i in range(15): box(.235,1.3,.08,(.125+.25*i,.65,.05),WOODS[i%3] if i<13 else (RE if i%2 else WH),leaf,.02)
for y in(.04,1.26):
    box(LEN-.1,.07,.07,(LEN/2,y,.42),CY,leaf,.02)
    for i in range(7): box(.07,.07,.4,(.12+.585*i,y,.24),CY,leaf,.015)
cyl(.11,1.34,(0,.65,0),SI,leaf,'y'); 
arm=empty(leaf,(0,-.05,0)); cyl(.17,.06,(0,0,0),WH,arm,'y',.01); box(.95,.06,.17,(.42,0,0),WH,arm,.03); cyl(.05,.05,(.78,-.04,0),SI,arm,'y',.005,16)
# ---------- servo on the hinge axis, uno on the chest ----------
srv=empty(); srv.rotation_mode='QUATERNION'; box(.86,.46,.38,(-.2,0,.19),BL,srv,.03); box(1.16,.46,.06,(-.2,0,.27),BL,srv,.01); cyl(.17,.08,(0,0,.41),BL,srv,bev=.01); text('SERVO',.17,(-.2,0,-.006),WH,srv,(math.pi,0,math.pi/2))
from mathutils import Matrix
SQ=Matrix(((0,1,0),(0,0,1),(1,0,0))).to_quaternion(); SL=Vector((HX,-.55,HZ))
US=.74; UL=Vector((-.85*US,-.55,1.12)); uno=empty(crane,UL); uno.scale=(US,)*3
def mkuno(uno,TOP=-.2):
    box(1.45,1.35,.07,(.85,0,TOP+.27),TE,uno,.03)
    box(1.05,.11,.17,(.95,.58,TOP+.38),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.38),BK,uno,.012)
    box(.36,.34,.24,(.24,.28,TOP+.42),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.42),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.35),BK,uno,.012)
    text('UNO',.27,(.98,.13,TOP+.312),WH,uno)
mkuno(uno); led=ball(.05,(.62,.32,.13),LEDON,uno)
T0=Vector((TX,TY,0))
hd=lambda i:T0+Vector((UL.x+US*(.625+i*.061),UL.y-.2,UL.z-.58*US)); dd=lambda i:T0+Vector((UL.x+US*(.455+i*.058),UL.y-.2,UL.z+.58*US))
s0=lambda i:Vector((HX-.1+.05*i,-.5,.06))
wS=[wire([s0(0),Vector((HX+.0,-.95,.0)),Vector((HX-.08,-1.35,.7)),Vector((HX-.2,-1.4,1.55)),dd(8)+Vector((.12,-.12,.16)),dd(8)],ORG,None,.022),
    wire([s0(1),Vector((HX-.1,-.95,.03)),Vector((HX-.35,-1.36,.25)),hd(4)+Vector((.03,-.1,-.16)),hd(4)],RE,None,.022),
    wire([s0(2),Vector((HX-.0,-1.0,-.04)),Vector((HX-.3,-1.42,.17)),hd(5)+Vector((.04,-.12,-.2)),hd(5)],BRN,None,.022)]
# ---------- HC-SR04 on the upstream side ----------
SN=Vector((TX+.05,2.6,1.95)); SA=math.radians(-24); sen=empty(None,SN); box(1.2,.07,.56,(0,0,0),BL,sen,.02); box(.3,.3,.2,(0,-.14,0),DK,sen,.03)
for s in(-1,1): cyl(.215,.28,(s*.34,.16,.02),SI,sen,'y',.015); cyl(.165,.02,(s*.34,.30,.02),DK,sen,'y',0)
text('HC-SR04',.095,(0,.042,.215),WH,sen,(math.pi/2,0,math.pi)); 
wH=[]
for i,(M,end) in enumerate(((RE,hd(4)),(GR,dd(10)),(PU,dd(11)),(BK,hd(6)))):
    o=.055*i; low=i in(0,3)
    P=[SN+Vector((.09-.06*i,-.05,-.27)),SN+Vector((-.35-.0*o,.08-o*.3,-.5-o)),Vector((TX-.53-o*.3,2.35-o,2.3)),Vector((TX-.55,1.9-o,2.95)),Vector((TX-.69-o*.2,-.1-o,2.98)),Vector((TX-.71-o*.3,TY-.35-o*.4,2.2))]
    P+=[Vector((TX-.74+o*.2,TY-.6,1.0)),Vector((TX-.45,TY-.68,.42+o*.4)),end+Vector((-.02,-.1,-.14)),end] if low else [Vector((TX-.6+o,TY-.66,1.84+o*.5)),end+Vector((-.1,-.1,.13+o*.3)),end]
    wH.append(wire(P,M,None,.022))
def ring(M,th):
    c=bpy.data.curves.new('r','CURVE'); c.dimensions='3D'; c.bevel_depth=th; c.bevel_resolution=2; s=c.splines.new('BEZIER'); s.bezier_points.add(7); s.use_cyclic_u=True
    for i,b in enumerate(s.bezier_points): a=i*math.pi/4; b.co=(math.cos(a),0,math.sin(a)); b.handle_left_type=b.handle_right_type='AUTO'
    o=bpy.data.objects.new('r',c); C.objects.link(o); o.data.materials.append(M); return o
rings=[ring(RING,.03) for _ in range(5)]
# ---------- boat (bow toward the camera) ----------
SX=.42; ship=empty(None,(SX,6,WZ))
def hull(w,l,z0,z1,M,fl=.82):
    V=[];F=[]; pr=[(-1,1),(-1,.0),(-.93,-.45),(-.62,-.8),(0,-1.02),(.62,-.8),(.93,-.45),(1,0),(1,1)]
    for z,k in((z0,fl),(z1,1)): V+=[(x*w*k,y*l*(k if y<0 else 1),z) for x,y in pr]
    n=len(pr)
    for i in range(n): j=(i+1)%n; F.append((i,j,j+n,i+n))
    F+=[tuple(range(n))[::-1],tuple(range(n,2*n))]; m=bpy.data.meshes.new('h'); m.from_pydata(V,[],F); return fin(bpy.data.objects.new('h',m),M,ship,.05)
hull(.9,1.95,-.3,.14,NAVY,.88); hull(.94,2.0,.12,.58,RED,.93); hull(.98,2.04,.56,.68,CRM,.99); hull(.86,1.86,.66,.71,WOODS[2],1)
box(1.45,1.0,1.75,(0,1.15,1.55),CRM,ship,.12); box(1.65,1.2,.14,(0,1.15,2.45),RED,ship,.05); cyl(.22,.65,(.3,1.4,2.8),NAVY,ship); cyl(.23,.16,(.3,1.4,3.0),CRM,ship)
fS=empty(ship,(0,.65,0)); eS,mS=face(fS,(-.33,.33),-.02,1.98,.27,1.47,.2,.035)
MY=-.95; mast=empty(ship,(0,MY,.68)); cyl(.065,3.2,(0,0,1.6),BRN,mast,n=20); ball(.1,(0,0,3.24),YEL,mast); cyl(.12,.1,(0,0,.05),DK,mast)
m=bpy.data.meshes.new('fl'); m.from_pydata([(.06,0,3.1),(.06,0,2.5),(.95,0,2.8)],[],[(0,1,2)]); fin(bpy.data.objects.new('fl',m),CY,mast)
puffs=[ball(1,(0,0,0),CLD) for _ in range(6)]
FOAM=mat('foam','#e9fbff',.6); foams=[ball(1,(0,0,0),FOAM) for _ in range(14)]
# ---------- car ----------
car=empty(None,(0,.6,.75)); box(1.0,.62,.3,(0,0,.27),PU,car,.1); box(.56,.54,.28,(-.05,0,.53),GLS,car,.09); box(.6,.56,.06,(-.05,0,.68),PU,car,.03); ball(.06,(.5,-.2,.3),YEL,car); ball(.06,(.5,.2,.3),YEL,car)
whl=[]
for x in(-.3,.3):
    for s in(-1,1): w=empty(car,(x,s*.31,.13)); cyl(.14,.1,(0,0,0),RU,w,'y',.02,28); cyl(.07,.11,(0,0,0),CRM,w,'y',.01,6); whl.append(w)
# ---------- frog on a lily pad ----------
FG=mat('fg','#4fcf5e',.35,coat=.5); PAD=mat('pad','#2c9a5b',.5,coat=.2); FR=Vector((-1.25,-2.9,WZ+.02)); pad=cyl(.5,.05,FR,PAD,n=40); frog=empty(None,FR); q=ball(.27,(0,0,.24),FG,frog); q.scale=(1.1,.95,.85)
for s in(-1,1):
    ball(.105,(s*.14,-.08,.47),FG,frog); ball(.075,(s*.14,-.13,.49),WH,frog); ball(.042,(s*.13,-.185,.5),BK,frog); q=ball(.13,(s*.24,.02,.12),FG,frog); q.scale=(.8,1.2,.8)
wire([(-.13,-.235,.27),(-.06,-.262,.235),(0,-.265,.225),(.06,-.262,.235),(.13,-.235,.27)],BK,frog,.013)
# ---------- light ----------
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
KL=light((4,-9,8),(0,0,2),5,420,(1,.95,.88))
sl=bpy.data.lights.new('sun','SUN'); sl.angle=.05; sl.energy=3.0; sl.color=(1,.92,.78); so=bpy.data.objects.new('sun',sl); C.objects.link(so); so.rotation_euler=(-Vector((-.5,-.75,.75))).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; WN=wd.node_tree; tc=WN.nodes.new('ShaderNodeTexCoord'); sx=WN.nodes.new('ShaderNodeSeparateXYZ'); rp=WN.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements.new(.16)
for e,(p,c) in zip(rp.color_ramp.elements,((0,'#fff0dc'),(.16,'#ffc3d6'),(.5,'#a08cf0'))): e.position=p; e.color=rgb(c)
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
def ang(t):   # leaf angle in degrees
    d=keys(t,[(0,0),(5.55,0),(6.3,74),(20,74)]) if t<6.95 else keys(t,[(6.95,74),(7.3,0),(11.2,0),(12.05,78),(20,78)],(lambda x:x*x) if t<7.3 else io)
    if 1.95<t<3.6: d+=1.1*abs(math.sin((t-1.95)*17))*u(3.6-t,0,.3)
    if 6.3<t<6.95: d+=3*math.exp(-(t-6.3)*6)*math.sin((t-6.3)*16)
    if 7.3<t<8: d+=5*math.exp(-(t-7.3)*7)*abs(math.sin((t-7.3)*15))
    if t>12.05: d+=3*math.exp(-(t-12.05)*5)*math.sin((t-12.05)*14)
    return d
def sy(t):   # boat centre
    if 8.78<=t<10.7: return 60
    if t<8.78: return keys(t,[(0,5.6),(1.95,2.42),(2.2,2.62),(2.75,2.42),(3.0,2.58),(3.4,2.42),(3.6,2.5),(5.3,5.4),(6.1,5.4),(7.42,2.42),(7.7,2.95),(8.78,3.6)],io if t>1.95 else (lambda x:x*(1.25-.25*x)))
    return keys(t,[(10.7,8.6),(14.2,-3.6)],lambda x:x)
HIT=(1.95,2.75,3.4,7.42)
def pose(t):
    L=[]; nz.inputs['W'].default_value=t*.35; A=math.radians(ang(t)); leaf.rotation_euler=(0,-A,0)
    shk=.018*math.sin(t*70)*(1.95<t<3.35); crane.location=(TX+shk,TY,0)
    sq=1-(.10*math.exp(-t*4)*math.sin(t*15) if t<1.4 else 0)
    for a in(4.0,4.45,7.3,12.05): sq*=1-(.05*math.exp(-(t-a)*8)*math.sin((t-a)*22) if t>a else 0)
    crane.scale=(1+(1-sq)*.4,1+(1-sq)*.4,sq)
    # boat
    y=sy(t); v=(sy(t+.02)-sy(t-.02))/.04 if not(8.7<t<10.75) else -3; ship.location=(SX,y,WZ+.035*math.sin(t*2.6)); w=0
    for a in HIT:
        if t>a: w+=-.20*math.exp(-(t-a)*3)*abs(math.sin((t-a)*11)) if a<7 else -.34*math.exp(-(t-a)*2.2)*abs(math.sin((t-a)*9))
    mast.rotation_euler=(w,.04*math.sin(t*3)+w*.3*math.sin(t*14),0); ship.rotation_euler=(.02*math.sin(t*2.1)-w*.12,.03*math.sin(t*1.9)+(.05*math.sin(t*16)*math.exp(-(t-7.42)*2.5) if t>7.42 else 0),0)
    for i,o in enumerate(puffs):
        q=((t*.7+i/6)%1); r=.09+.22*q
        if q>.7: r*=(1-(q-.7)/.25)
        o.scale=(max(r,.01),)*3; o.location=(SX+.3+.3*q,y+1.4,WZ+3.15+1.4*q); o.hide_render=q>.93
    for i,o in enumerate(foams):
        q=((t*1.5+i/14)%1); s=-1 if i%2 else 1; r=.12*math.sin(math.pi*q)*min(1,abs(v)/2); o.scale=(max(r,.004)*1.5,max(r,.004)*1.5,max(r,.004)*.5); o.location=(SX+s*(.12+.95*q),y-1.95+(2.0*q if v<0 else 1.5*q),WZ+.02); o.hide_render=r<.015
    # car
    cx=keys(t,[(0,-.9),(1.55,2.95),(20,2.95)],lambda x:x*(1.6-.6*x)); hop=0
    for a in(7.3,12.6,13.1,13.6):
        q=(t-a)/.35
        if 0<q<1: hop=.22*4*q*(1-q)
    car.location=(cx,.6,.75+hop); car.rotation_euler=(0,.03*math.sin(t*25)*(t<1.5),0)
    for o in whl: o.rotation_euler=(0,cx/.14,0)
    # frog
    fh=0
    for a in(1.95,7.42,12.0):
        q=(t-a)/.4
        if 0<q<1: fh=.45*4*q*(1-q)
    frog.location=FR+Vector((0,0,fh+.02*math.sin(t*3))); frog.rotation_euler=(0,0,.35*math.sin(t*.9)); 
    # servo, uno
    vis(srv,t>=3.9); vis(uno,t>=4.35); led.hide_render=t<5.2; vis(arm,t>=3.9)
    k=snap(t,3.9,.35); srv.location=SL+Vector((1.6*k,-2.0*k,1.4*k)); srv.rotation_quaternion=Quaternion((0,0,1),.8*k)@SQ; arm.location=(0,-.05-2.0*k,0); arm.scale=(1-.0*k,)*3
    k=snap(t,4.35,.4); uno.location=UL+Vector((-.4*k,-2.2*k,.6*k)); uno.rotation_euler=(math.pi/2-.5*k,0,.5*k)
    g=u(t,4.8,5.15)
    for o in wS: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<=.01
    # sensor
    vis(sen,t>=9.0); k=snap(t,9.0,.4); sen.location=SN+Vector((1.6*k,2.4*k,1.0*k)); sen.rotation_euler=(.6*k,0,SA+1.2*k); g=u(t,9.4,9.85)
    for o in wH: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<=.01
    d=Vector((SX-SN.x,max(1.0,y-.8-SN.y) if t>10.7 else 6,-.3 if t>10.7 else .1)); D=d.length; d/=D
    on=(9.95<t<10.7) or (10.75<t<12.2)
    for i,o in enumerate(rings):
        q=((t*1.7+i/5)%1); o.hide_render=not on or q<.06; r=.16+.3*q; o.scale=(r,1,r); o.location=SN+Vector((0,.35,0))+d*(D-.5)*q; o.rotation_euler=(0,0,-math.atan2(d.x,d.y)); 
    # faces
    bl=1
    for q in(.9,3.75,5.3,9.9,10.9,13.2): bl*=1-max(0,1-abs(t-q)/.09)
    sm=keys(t,[(0,1.1),(1.7,1.1),(1.95,-1),(4.5,-1),(5.2,.8),(6.2,1.4),(7.25,1.4),(7.4,-1.1),(8.8,-1),(10.7,.7),(12,1.4),(20,1.5)])
    op=keys(t,[(0,1),(1.95,1),(2.1,.55),(3.2,.55),(3.5,1.05),(6.2,1.05),(6.4,.12),(7.28,.12),(7.38,1.25),(8.3,1.15),(20,1.05)])
    lx=keys(t,[(0,.8),(1.5,1),(3.5,1),(3.8,.9),(5.5,.8),(7.3,.8),(7.5,1),(10.7,1),(12.5,1),(14,.6)]); lz=keys(t,[(0,-.4),(1.8,-.6),(3.6,-.5),(3.9,-.8),(5.3,-.8),(6.1,.6),(7.3,.3),(7.6,-.5),(11,-.2),(12,.6),(13,-.5),(20,-.5)])
    setface(eT,mT,-.02,2.02,.22,sm,op*bl,lx,lz,.27); b2=1
    for q in(1.2,2.45,5.8,11.6,13.0): b2*=1-max(0,1-abs(t-q)/.09)
    s2=keys(t,[(0,1.0),(1.9,1.0),(2.0,-1),(5.4,-.7),(6.0,1.2),(7.38,1.2),(7.46,-1.2),(8.78,-1),(10.7,.9),(20,1.6)])
    dz=(7.45<t<8.78); setface(eS,mS,-.02,1.47,.2,s2,b2*(1.2 if 1.95<t<2.3 or dz else 1),.9*math.cos(t*13) if dz else keys(t,[(0,-.3),(2,-.6),(20,-.4)]),.9*math.sin(t*13) if dz else keys(t,[(0,0),(2.0,-.5),(6,.7),(11,.6),(13,.2),(20,-.2)]),.27)
    for g_,x in clouds: g_.location.x=x+.12*t
    # camera
    if t<1.8: q=t/1.8; look((.45-.2*q,-14.3+.8*io(q),4.8),(-.32,0,1.95),50,(-1,-.5,2.2),9)
    elif t<3.75: q=(t-1.8)/1.95; look((-.4-.2*q,-13.0+.5*io(q),4.7),(-.6,.3,1.75),50,(-.8,0,1.9),10)
    elif t<5.45: q=t-3.75; look((-1.0+.2*q,-9.3+.1*q,3.3),(-1.95,-.6,1.75),50,(-2.3,-1.1,1.4),7)
    elif t<8.78: q=(t-5.45)/3.33; look((.1-.5*io(q),-14.5+1.1*io(q),5.1),(-.36-.1*io(q),0,2.15),50,(-.9,-.3,2.0),10)
    elif t<10.7: q=t-8.78; look((-.5-.25*q,10.2-.2*q,3.2),(-2.3,2.2,2.0),50,(TX,2.6,1.95),7)
    else: q=u(t,10.7,14.2); look((-.1+.5*io(q),-14.0-.6*io(q),5.2-.3*q),(-.42+.08*io(q),0,2.15-.15*q),50,(-.6,-.6*q,1.8),10)
    bk=8.78<=t<10.7
    KL.location=cam.location+Vector((1.5,1.5 if bk else -1.5,4)); KL.rotation_euler=(Vector((0,0,2))-KL.location).to_track_quat('-Z','Y').to_euler(); KL.data.energy=620 if bk else 420
    if 4.25<t<5.45: L=[('SERVO (PIN 9)',(HX,-.56,.5),(1.3,1.6))]
    if 4.8<t<5.45: L+=[('ARDUINO UNO',(TX+.1,TY-.7,.85),(-.3,-2.3))]
    if 9.4<t<10.7: L=[('HC-SR04 (TRIG 7, ECHO 6)',tuple(SN+Vector((.2,.1,-.2))),(.3,-2.3))]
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
