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
RED=mat('red','#f5433d',.32,coat=.6); RDD=mat('rdd','#c92f33',.4,coat=.4); CRM=mat('crm','#fff4e2',.4,coat=.3); NAVY=mat('navy','#1f4fa8',.35,coat=.5); YEL=mat('yel','#ffc81f',.38,coat=.4); YED=mat('yed','#eba900',.45,coat=.3); DK=mat('dk','#262b33',.55); GLS=mat('gls','#173a5e',.12,coat=.8); BRN=mat('brn','#6b3f24',.5); ORG2=ORG; STONE=mat('stone','#e9dcc6',.85); GRASS=mat('grass','#7cc58c',.9); CLD=mat('cld','#ffffff',.9,e=.25); BOARD=mat('board','#c8283c',.4,coat=.4)
WOODS=[mat(f'wd{i}',c,.75) for i,c in enumerate(('#d9a56c','#cf9a60','#e0b07a'))]
SEA=mat('sea','#0fa3b8',.12,coat=.3); nt=SEA.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Scale'].default_value=1.3; nz.inputs['Detail'].default_value=3; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.22
nt.links.new(tc.outputs['Object'],nz.inputs['Vector']); nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],bs(SEA).inputs['Normal'])
def setw(o,pts):
    for b,q in zip(o.data.splines[0].bezier_points,pts): b.co=q
# ---------- harbour ----------
WZ=-.75
box(200,200,.1,(0,60,WZ-.05),SEA,None,0)
EX=1.2; FY=-2.75
random.seed(5)
for i in range(34): x=EX-.16-.33*i; box(.3,12.3,.16,(x,FY+6.15,-.08),WOODS[random.randrange(3)],None,.025)
box(11.2,.2,.3,(EX-5.6,FY-.02,-.3),WOODS[1],None,.03); box(.2,12.3,.3,(EX-.02,FY+6.1,-.3),WOODS[1],None,.03)
for x in(-4.6,-2.7,-.8,1.08): cyl(.17,1.3,(x,FY+.0,-.62),BRN,n=24); cyl(.19,.1,(x,FY,.06),CRM,n=24)
for y in(-.4,2.2,4.8): cyl(.17,1.3,(EX,y,-.62),BRN,n=24)
def cont(M,Md,loc,rz=0,ring=False):
    g=empty(None,loc); g.rotation_euler=(0,0,rz); box(1.5,.8,.8,(0,0,.4),M,g,.04)
    for i in range(9):
        x=-.6+.15*i
        for s in(-1,1): box(.07,.05,.64,(x,s*.405,.4),Md,g,.012)
    for x in(-.73,.73):
        for s in(-1,1): box(.09,.09,.84,(x,s*.385,.4),Md,g,.015)
    for s in(-1,1):
        for z in(.03,.77): box(1.5,.07,.08,(0,s*.4,z),Md,g,.015)
    if ring: q=wire([(-.17,0,0),(-.15,0,.13),(0,0,.2),(.15,0,.13),(.17,0,0)],SI,g,.035); q.location=(0,0,.79)
    return g
CC=[(CY,TE),(GR,mat('grd','#1fa56d',.45)),(PU,mat('pud','#6a57dd',.45)),(CRM,mat('crd','#d9cdb8',.5)),(ORG,mat('ord','#d96a20',.45))]
for x,y,z,c in((-3.6,1.9,0,0),(-3.45,1.9,.82,3),(-3.7,3.2,0,2),(-3.6,3.2,.82,4),(-3.55,3.2,1.64,1),(-5.3,2.4,0,1),(-5.2,2.4,.82,2),(-2.0,3.4,0,4),(-1.95,3.4,.82,0)): cont(*CC[c],(x,y,.0),random.uniform(-.05,.05)).location.z=z
def house(x,y,w,h,M):
    g=empty(None,(x,y,0)); box(w,2.4,h,(0,0,h/2),M,g,.05)
    V=[(-w/2-.1,-1.3,0),(w/2+.1,-1.3,0),(w/2+.1,1.3,0),(-w/2-.1,1.3,0),(0,-1.3,1.1),(0,1.3,1.1)]; m=bpy.data.meshes.new('p'); m.from_pydata(V,[],[(0,3,2,1),(0,1,4),(3,5,2),(0,4,5,3),(1,2,5,4)]); o=bpy.data.objects.new('p',m); o.location=(0,0,h); fin(o,RDD if M is not HC[0] else NAVY,g,.05)
    box(1.1,.08,1.2,(0,-1.21,.6),DK,g,.04)
    for q in(-1,1): box(.5,.08,.55,(q*w*.27,-1.21,h*.74),WH,g,.03); box(.38,.1,.43,(q*w*.27,-1.22,h*.74),GLS,g,.02)
HC=[mat(f'h{i}',c,.7) for i,c in enumerate(('#ff9d8a','#ffd873','#a5dcc4','#b9cdf5'))]
for i,x in enumerate((-9.2,-6.2,-3.2,-.35)): house(x,8.0,2.7,2.5+.5*(i%2),HC[i])
for x,y,r in((9,60,9),(20,64,13),(-14,66,14),(34,60,8)): ball(r,(x,y,WZ-r*.45),GRASS).scale=(1.5,1,.75)
box(260,1,7,(0,58,1.6),GRASS,None,0)
clouds=[]
for x,y,z,s in((-7,40,17,1.5),(9,42,14.5,1.3),(1.5,46,22,1.6)):
    g=empty(None,(x,y,z)); g.scale=(s,s,s); clouds.append((g,x))
    for a,b,r in((0,0,1.25),(-1.4,-.25,.85),(1.4,-.2,.95),(.55,.55,.9),(-.6,.4,.8)): ball(r,(a,0,b),CLD,g)
# sailing boat far off
sb=empty(None,(5.2,17,WZ)); box(1.8,.7,.45,(0,0,.2),CRM,sb,.15); cyl(.04,2.6,(0,0,1.6),BRN,sb)
m=bpy.data.meshes.new('t'); m.from_pydata([(.1,0,.6),(1.2,0,.6),(.1,0,2.8),(-.1,0,.7),(-.8,0,.7),(-.1,0,2.4)],[],[(0,1,2),(3,5,4)]); fin(bpy.data.objects.new('t',m),PU,sb)
# ---------- face helpers ----------
def face(p,xs,y,z,r,mz,mw,th):
    E=[]
    for x in xs:
        e=empty(p,(x,y,z)); q=ball(r,(0,0,0),WH,e); q.scale=(.95,.42,1.12); q=ball(r*.6,(0,-r*.32,0),BK,e); q.scale=(.9,.5,1.1); g=ball(r*.17,(r*.2,-r*.6,r*.25),WH,e); E.append((e,q,g))
    return E,wire([(-mw+mw/2*i,y,mz) for i in range(5)],BK,p,th)
def setface(E,m,y,mz,mw,sm,op,lx,lz,r):
    for i,b in enumerate(m.data.splines[0].bezier_points): x=-mw+mw/2*i; b.co=(x*(1+.12*max(0,sm)),y,mz+mw*.55*sm*((x/mw)**2-.5))
    for e,q,g in E: e.scale=(1,1,max(.08,op)); q.location=(lx*r*.38,-r*.32,lz*r*.4); g.location=(lx*r*.38+r*.2,-r*.62,lz*r*.4+r*.24)
# ---------- crane ----------
R=2.7; JZ=.78; Z0,Z1=3.35,3.86   # head height without / with servo
crane=empty(); box(2.1,2.1,.35,(0,-.1,.175),DK,crane,.06)
for s in(-1,1):
    for q in(-1,1): cyl(.09,.08,(s*.88,-.1+q*.88,.37),SI,crane,n=6,bev=.01)
tow=box(1.3,1.1,3.0,(0,0,1.85),RED,crane,.16); box(1.36,1.16,.2,(0,0,.52),CRM,crane,.05); box(1.36,1.16,.16,(0,0,3.24),CRM,crane,.05)
fT=empty(crane,(0,-.55,0)); eT,mT=face(fT,(-.29,.29),-.02,2.72,.27,2.1,.22,.035)
head=empty(crane,(0,0,Z0)); cyl(.5,.14,(0,0,.08),DK,head); box(.7,.6,.5,(0,0,.4),RED,head,.08); cyl(.42,.05,(0,0,.17),SI,head)
for s in(-1,1): box(4.3,.08,.12,(.78,s*.2,JZ),CRM,head,.02)
box(3.0,.07,.07,(1.35,0,JZ+.42),CRM,head,.02)
for i in range(11): x=-1.25+.4*i; box(.06,.4,.07,(x,0,JZ),CRM,head,.01)
for i in range(8):
    x=.05+.36*i
    for s in(-1,1): wire([(x,s*.2,JZ+.04),(x+.18,0,JZ+.42)],RED,head,.022); wire([(x+.18,0,JZ+.42),(x+.36,s*.2,JZ+.04)],RED,head,.022)
for s in(-1,1): wire([(-.1,s*.25,JZ),(0,0,JZ+1.1)],RED,head,.05)
wire([(.1,0,JZ+.42),(0,0,JZ+1.1)],RED,head,.05); ball(.09,(0,0,JZ+1.12),YEL,head); wire([(0,0,JZ+1.08),(2.6,0,JZ+.45)],DK,head,.018); wire([(0,0,JZ+1.08),(-1.25,0,JZ+.05)],DK,head,.018)
box(.42,.7,.5,(-1.2,0,JZ-.26),DK,head,.06); cyl(.14,.12,(R,0,JZ),YEL,head,'y',.02); cyl(.05,.5,(R,0,JZ),DK,head,'y',.01); box(.3,.5,.1,(R+.12,0,JZ+.1),RED,head,.03)
# hook + cable (world)
cable=wire([(0,0,0),(0,0,1)],DK,None,.026); hook=empty(); box(.24,.2,.24,(0,0,-.12),YEL,hook,.05); cyl(.075,.24,(0,0,-.12),DK,hook,'y',.01,20)
wire([(0,0,-.22),(0,0,-.34),(.1,0,-.44),(.08,0,-.56),(-.03,0,-.6),(-.12,0,-.52),(-.12,0,-.45)],SI,hook,.04)
# servo on the tower, shaft on the axis
srv=empty(crane,(0,0,Z0)); box(.86,.46,.38,(-.2,0,.19),BL,srv,.03); box(1.16,.46,.06,(-.2,0,.27),BL,srv,.01); cyl(.17,.08,(0,0,.41),BL,srv,bev=.01); cyl(.07,.12,(0,0,.46),WH,srv,bev=.005,n=20); cyl(.3,.05,(0,0,.48),WH,srv,bev=.01)
# uno on the chest, driver and battery on the foot
US=.74; UL=Vector((-.85*US,-.55,1.25)); uno=empty(crane,UL); uno.scale=(US,)*3
def mkuno(uno,TOP=-.2):
    box(1.45,1.35,.07,(.85,0,TOP+.27),TE,uno,.03)
    box(1.05,.11,.17,(.95,.58,TOP+.38),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.38),BK,uno,.012)
    box(.36,.34,.24,(.24,.28,TOP+.42),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.42),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.35),BK,uno,.012)
    text('UNO',.27,(.98,.13,TOP+.312),WH,uno)
mkuno(uno); led=ball(.05,(.62,.32,.13),LEDON,uno)
hd=lambda i:Vector((UL.x+US*(.625+i*.061),UL.y-.2,UL.z-.58*US)); dd=lambda i:Vector((UL.x+US*(.455+i*.058),UL.y-.2,UL.z+.58*US))
DL=Vector((-.42,-.87,.36)); drv=empty(crane,DL); box(.78,.5,.06,(0,0,.05),BOARD,drv,.02); box(.34,.18,.12,(0,.02,.13),BK,drv,.015); box(.14,.38,.16,(-.3,0,.15),BL,drv,.02); box(.14,.38,.16,(.3,0,.15),BL,drv,.02)
BL_=Vector((.55,-.87,.36)); bat=empty(crane,BL_); box(.74,.42,.36,(0,0,.19),BK,bat,.04); box(.2,.44,.38,(.24,0,.19),ORG,bat,.04); text('9V',.2,(-.12,-.215,.19),WH,bat,(math.pi/2,0,0))
# winch on the head: drum + yellow motor
WX=-.66; winch=empty(head,(WX,0,JZ+.33)); cyl(.17,.36,(0,-.02,0),SI,winch,'y')
for i in range(7): cyl(.2,.045,(0,-.16+.046*i,0),DK,winch,'y',.018,32)
drum=empty(winch)
for y in(-.22,.18):
    cyl(.31,.05,(0,y,0),CY,drum,'y',.012)
    for k in range(4): a=k*math.pi/2; cyl(.055,.07,(.2*math.cos(a),y,.2*math.sin(a)),DK,drum,'y',0,14)
box(.74,.26,.32,(-.14,.36,0),YEL,winch,.05); cyl(.12,.3,(-.62,.36,0),SI,winch,'x',.02); 
for y in(-.3,.24): box(.12,.05,.34,(0,y,-.17),RED,winch,.01)
rope=wire([(WX,0,JZ+.55),(R,0,JZ+.13)],DK,head,.024)
# wires
sv0=Vector((-.62,-.12,Z0+.1))
def lead(i,end,M,mids): o=Vector((-.0,-.05*i,0)); return wire([sv0+Vector((0,-.045*i,0)),Vector((-.74,-.2,3.05))+o,Vector((-.72,-.24,2.4))+o]+mids+[end],M,crane,.022)
wS=[lead(0,dd(8),ORG,[Vector((-.73,-.4,1.95)),Vector((-.35,-.82,1.86))]),lead(1,hd(4),RE,[Vector((-.75,-.42,1.2)),Vector((-.5,-.84,.72))]),lead(2,hd(5),BRN,[Vector((-.75,-.5,1.1)),Vector((-.4,-.9,.66))])]
dt=lambda x,y:DL+Vector((x,y,.24))
wD=[wire([dd(10+i),dd(10+i)+Vector((.1+.07*i,-.12,.06)),Vector((.76+.05*i,-.5,1.3)),Vector((.72+.05*i,-.72,.82)),dt(.3,.12-.1*i)],M,crane,.02) for i,M in enumerate((GR,PU))]
wB=[wire([BL_+Vector((-.37,.1-.12*i,.28)),BL_+Vector((-.5,.08-.12*i,.4)),dt(.3,-.08-.08*i)],M,crane,.022) for i,M in enumerate((RE,BK))]+[wire([hd(6),hd(6)+Vector((.02,-.1,-.12)),dt(.26,.17)],BK,crane,.02)]
wM=[wire([(0,0,0)]*6,M,crane,.022) for M in(RE,BK)]
# ---------- ship (length along y, bow toward the camera) ----------
SX,SY=2.62,-.65; ship=empty(None,(SX,SY,WZ))
def hull(w,l,z0,z1,M,fl=.82):
    V=[];F=[]; pr=[(-1,1),(-1,.0),(-.93,-.45),(-.62,-.8),(0,-1.02),(.62,-.8),(.93,-.45),(1,0),(1,1)]
    for z,k in((z0,fl),(z1,1)): V+=[(x*w*k,y*l*(k if y<0 else 1),z) for x,y in pr]
    n=len(pr)
    for i in range(n): j=(i+1)%n; F.append((i,j,j+n,i+n))
    F+=[tuple(range(n))[::-1],tuple(range(n,2*n))]; m=bpy.data.meshes.new('h'); m.from_pydata(V,[],F); return fin(bpy.data.objects.new('h',m),M,ship,.05)
hull(.98,2.1,-.3,.16,RDD,.88); hull(1.02,2.16,.14,.62,NAVY,.93); hull(1.06,2.2,.60,.72,CRM,.99); hull(.93,2.0,.70,.75,WOODS[2],1)
DECK=WZ+.75
box(1.55,1.0,1.75,(0,1.35,1.6),CRM,ship,.12); box(1.75,1.2,.14,(0,1.35,2.5),NAVY,ship,.05); cyl(.24,.7,(0,1.55,2.9),RED,ship); cyl(.25,.18,(0,1.55,3.1),CRM,ship)
fS=empty(ship,(0,.85,0)); eS,mS=face(fS,(-.33,.33),-.02,2.0,.27,1.5,.2,.035)
for s in(-1,1): cyl(.17,.08,(s*1.03,-.3,.38),CRM,ship,'x',.02)
puffs=[ball(1,(0,0,0),CLD) for _ in range(6)]
# ---------- cargo + gull ----------
box0=cont(YEL,YED,(0,0,0),0,True)
gull=empty(); gb=empty(gull); q=ball(.21,(0,0,.3),WH,gb); q.scale=(1.35,.95,.9); ball(.15,(.2,0,.55),WH,gb); cyl(.05,.2,(.41,0,.53),ORG,gb,'x',0,14,r2=.012)
for s in(-1,1): ball(.032,(.3,s*.105,.6),BK,gb); cyl(.016,.16,(.02,s*.07,.08),ORG,gb,n=8,bev=0); box(.12,.08,.02,(.05,s*.07,.01),ORG,gb,.005)
wing=[]
for s in(-1,1): e=empty(gb,(0,s*.15,.38)); q=ball(.2,(-.06,s*.05,-.06),SI if 0 else mat(f'wg{s}','#aebccb',.6),e); q.scale=(1.3,.35,.72); wing.append(e)
box(.2,.12,.04,(-.33,0,.33),DK,gb,.01,(0,.3,0))
# ---------- light ----------
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
KL=light((4,-9,8),(0,0,2),5,420,(1,.95,.88))
sl=bpy.data.lights.new('sun','SUN'); sl.angle=.05; sl.energy=3.0; sl.color=(1,.92,.78); so=bpy.data.objects.new('sun',sl); C.objects.link(so); so.rotation_euler=(-Vector((-.5,-.75,.75))).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; WN=wd.node_tree; tc=WN.nodes.new('ShaderNodeTexCoord'); sx=WN.nodes.new('ShaderNodeSeparateXYZ'); rp=WN.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements.new(.16)
for e,(p,c) in zip(rp.color_ramp.elements,((0,'#fff2c4'),(.16,'#9fe6d3'),(.5,'#35b5c9'))): e.position=p; e.color=rgb(c)
WN.links.new(tc.outputs['Generated'],sx.inputs[0]); WN.links.new(sx.outputs[2],rp.inputs[0]); WN.links.new(rp.outputs[0],WN.nodes['Background'].inputs[0]); WN.nodes['Background'].inputs[1].default_value=.85
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
io=lambda x:x*x*(3-2*x); out=lambda x:1-(1-x)**3
def snap(t,a,d=.42):
    k=u(t,a,a+d)-1; return max(0,-(k*k*(2.5*k+1.5)))
def vis(o,v):
    for q in [o]+list(o.children_recursive): q.hide_render=not v
END=13.6; ZOOM=.76
def look(loc,to,lens,f=None,fst=5):
    cam.location=loc; d=Vector(to)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens*ZOOM; cam.data.dof.focus_distance=(Vector(f or to)-Vector(loc)).length; cam.data.dof.aperture_fstop=fst/10
def keys(t,K,e=io):
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b: return mix(x,y,e(u(t,a,b)))
    return K[-1][1]
PA,PB=-27,-145   # over the ship / over the container
def phi(t):
    d=keys(t,[(0,PA),(5.55,PA),(6.75,PB),(11.35,PB),(12.45,PA),(20,PA)])
    if 1.95<t<3.6: d+=2.6*math.sin((t-1.95)*30)*min(1,(t-1.95)*3)*u(3.6-t,0,.3)-5*io(u(t,1.95,2.2))*(1-io(u(t,3.1,3.35)))
    if 6.75<t<8: d+=-3.5*math.exp(-(t-6.75)*5)*math.sin((t-6.75)*13)
    if 12.45<t<14: d+=2.0*math.exp(-(t-12.45)*5)*math.sin((t-12.45)*13)
    return math.radians(d)
def Lc(t):  # cable length
    return keys(t,[(0,.55),(10.05,.55),(10.75,LDN),(10.95,LDN),(11.5,LUP),(12.4,LUP),(13.0,LDK),(20,LDK)])
HB=.60; TOPB=.8+.17
LDN=Z1+JZ-(TOPB+HB-.1); LUP=LDN-1.75; LDK=LDN-DECK
CP=Vector((R*math.cos(math.radians(PB)),R*math.sin(math.radians(PB)),0))
def sway(t):  # tangential lag of the hanging hook
    h=.04; a=(phi(t+h)-2*phi(t)+phi(t-h))/h/h if 4<t else 0
    return max(-.35,min(.35,-a*.035))
def pose(t):
    L=[]; nz.inputs['W'].default_value=t*.35; ph=phi(t); hz=Z0
    # head lifts, the servo slides under it
    hz=keys(t,[(0,Z0),(3.72,Z0),(4.02,Z0+.8),(4.4,Z0+.8),(4.62,Z1),(20,Z1)]); 
    if t>4.62: hz-=.05*math.exp(-(t-4.62)*9)*math.cos((t-4.62)*26)
    # squash: the crane bends down to reach
    sq=1-.05*math.exp(-(t-4.62)*8)*math.cos((t-4.62)*24)*(t>4.62)
    sq*=1-keys(t,[(0,0),(7.05,0),(7.4,.17),(7.55,.12),(7.85,.2),(8.15,.18),(8.45,0),(20,0)]); 
    sq*=1-.035*u(t,10.9,11.05)*(1-u(t,11.1,11.5))
    if t<1.4: sq*=1-.12*math.exp(-t*4)*math.sin(t*15)
    wd_=1+(1-sq)*.45; crane.scale=(wd_,wd_,sq); shk=.016*math.sin(t*70)*(1.95<t<3.35 or 7.4<t<8.15); crane.location=(shk,0,0)
    head.location=(0,0,hz); head.rotation_euler=(0,0,ph)
    # hook
    l=Lc(t); tip=Vector((wd_*R*math.cos(ph)+shk,wd_*R*math.sin(ph),sq*(hz+JZ))); tan=Vector((-math.sin(ph),math.cos(ph),0)); sw=sway(t)
    if t<3.7: sw+=.12*math.sin(t*5)*math.exp(-t*.6)
    if 7<t<8.6: sw+=.12*math.sin((t-7)*11)*u(t,7.2,7.6)*(1-u(t,8.2,8.6))
    if 6.75<t<7.5: sw+=.2*math.sin((t-6.75)*9)*math.exp(-(t-6.75)*3)
    if 12.45<t<13.0: sw+=.12*math.sin((t-12.45)*11)*(1-u(t,12.45,12.9))
    if 10.6<t<11.35: sw=0
    hp=tip+tan*(math.sin(sw)*l)+Vector((0,0,-math.cos(sw)*l)); cable.data.splines[0].bezier_points[0].co=tip+Vector((0,0,-.12)); cable.data.splines[0].bezier_points[1].co=hp; hook.location=hp
    hq=Quaternion(Vector((math.cos(ph),math.sin(ph),0)),sw); yaw=ph-math.radians(PB); hook.rotation_mode='QUATERNION'; hook.rotation_quaternion=hq@Quaternion((0,0,1),yaw*.75)
    # ship
    land=(-.12*math.exp(-(t-13.0)*3)*math.sin((t-13.0)*9)) if t>13.0 else 0
    bob=.04*math.sin(t*2.4)*(1-.0*u(t,12.3,12.9))*(1-u(t,12.2,12.7)); ship.location=(SX,SY-1.6*(1-out(u(t,0,1.1))),WZ+bob+land); ship.rotation_euler=(.018*math.sin(t*2.1),.025*math.sin(t*1.7)*(1-u(t,12.2,12.7))+land*.25,0)
    # cargo
    box0.rotation_mode='QUATERNION'
    if t<10.95: box0.location=CP; box0.rotation_quaternion=(1,0,0,0)
    elif t<13.0: q=hq@Quaternion((0,0,1),yaw*.76); box0.rotation_quaternion=q; box0.location=hp+q@Vector((0,0,-(TOPB+HB-.1)))
    else: box0.rotation_quaternion=Quaternion((0,0,1),math.radians(PA-PB)*.76); box0.location=(R*math.cos(math.radians(PA)),R*math.sin(math.radians(PA)),DECK+land)
    # gull on the box
    bq=box0.rotation_quaternion; gull.rotation_mode='QUATERNION'; hop=0
    for a,h in((2.0,.16),(6.8,.14),(10.75,.2)):
        q=(t-a)/.34
        if 0<q<1: hop=h*4*q*(1-q)
    gull.location=box0.location+bq@Vector((-.5,-.08,.8+hop)); gull.rotation_quaternion=bq@Quaternion((0,0,1),-.75+.12*math.sin(t*1.3)); 
    if t>13.02:
        q=io(u(t,13.02,13.42)); st=gull.location.copy(); en=Vector((SX-.5,SY+1.1,WZ+2.58+land)); gull.location=st.lerp(en,q)+Vector((0,-.3,.55))*(4*q*(1-q)); gull.rotation_quaternion=(bq@Quaternion((0,0,1),-.75)).slerp(Quaternion((0,0,1),-2.2),q); hop=1 if q<1 else 0
    up=keys(t,[(0,.0),(6.4,0),(6.8,.45),(10.1,.45),(10.8,.05),(20,0)]); gb.rotation_euler=(0,-up*.6,0)
    fl=math.sin(t*34)*.55+.6 if (hop>0 or 11.0<t<12.3) else 0
    for s,e in zip((-1,1),wing): e.rotation_euler=(s*1.9*fl,0,0)
    # servo, uno
    vis(srv,t>=4.05); vis(uno,t>=4.5); led.hide_render=t<5.35
    k=snap(t,4.05,.35); srv.location=(-2.4*k,-1.6*k,Z0+.02+.25*k); srv.rotation_euler=(0,-.5*k,.5*k)
    k=snap(t,4.5,.4); uno.location=UL+Vector((.5*k,-2.2*k,.6*k)); uno.rotation_euler=(math.pi/2-.5*k,0,.5*k)
    g=u(t,4.95,5.3)
    for w in wS: w.data.bevel_factor_end=max(g,.001); w.hide_render=g<=.01
    # winch, driver, battery
    vis(winch,t>=8.85); vis(drv,t>=9.15); vis(bat,t>=9.3); rope.hide_render=t<9.3
    k=snap(t,8.85,.4); winch.location=(WX-1.0*k,.6*k,JZ+.33+1.9*k); winch.rotation_euler=(.5*k,.6*k,0); drum.rotation_euler=(0,(Lc(t)-.55)/.2,0); rope.data.bevel_factor_end=max(.001,u(t,9.3,9.6))
    k=snap(t,9.15,.35); drv.location=DL+Vector((-1.2*k,-1.4*k,.8*k)); k=snap(t,9.3,.35); bat.location=BL_+Vector((1.2*k,-1.4*k,.8*k))
    g=u(t,9.55,9.9)
    c,s=math.cos(ph),math.sin(ph); hw=lambda x,y,z:Vector((x*c-y*s,x*s+y*c,hz+z))
    for i,w in enumerate(wM):
        o=.05*i; m0=hw(WX-.76,.36+o,JZ+.33); setw(w,[m0,hw(WX-.6,.62,JZ-.2),Vector((.72+o,.1,3.3)),Vector((.74+o,-.25,2.3)),Vector((.74+o,-.62,.95)),dt(-.3+0,.1-.18*i)+Vector((.6,0,0))])
    for w in wD+wB+wM: w.data.bevel_factor_end=max(g,.001); w.hide_render=g<=.01
    # faces
    bl=1
    for q in(.9,3.7,5.4,8.6,10.0,11.4): bl*=1-max(0,1-abs(t-q)/.09)
    sm=keys(t,[(0,1.1),(1.6,1.1),(1.95,-1),(4.6,-1),(5.4,.8),(6.7,1.3),(7.1,.4),(7.4,-1.1),(9.2,-1),(9.7,.8),(11.2,1.2),(20,1.5)])
    op=keys(t,[(0,1),(1.95,1),(2.1,.55),(3.2,.55),(3.5,1.05),(7.35,1.05),(7.45,.6),(8.1,.6),(8.4,1),(20,1.05)])
    lx=keys(t,[(0,.6),(1.55,.6),(1.8,-1),(3.6,-1),(3.8,-.3),(5.5,.2),(5.7,.9),(6.6,-1),(8.6,-.9),(8.9,.7),(9.6,.5),(10.1,-1),(11.35,-1),(12.4,1),(20,.9)]); lz=keys(t,[(0,-.4),(1.55,-.4),(1.8,-.8),(3.6,-.7),(3.8,1),(4.7,1),(5.0,-1),(5.4,-.4),(5.7,.4),(6.7,.4),(7.0,-.9),(8.6,-.9),(8.9,1),(9.2,.9),(9.5,-1),(10.1,-.6),(11.3,.2),(12.5,-.2),(13,-.8),(20,-.6)])
    setface(eT,mT,-.02,2.1,.22,sm,op*bl,lx,lz,.27)
    ss_=keys(t,[(0,.6),(1.9,.5),(2.2,-.7),(5.8,-.7),(6.4,.6),(7.2,.6),(7.5,-.8),(11.0,-.6),(11.5,.8),(13.0,1.0),(13.15,1.6),(20,1.6)]); b2=1
    for q in(1.3,2.9,6.2,8.2,10.6,12.2): b2*=1-max(0,1-abs(t-q)/.09)
    setface(eS,mS,-.02,1.5,.2,ss_,b2*(1 if t<2.1 or t>5.6 else .7),keys(t,[(0,-.3),(5.8,-.6),(6.6,-1),(11.4,-1),(12.4,-.2),(20,0)]),keys(t,[(0,.5),(5.8,.8),(6.8,.3),(11.3,.4),(11.6,1),(12.4,1),(13.0,-.6),(20,-.4)]),.27)
    for i,o in enumerate(puffs):
        q=((t*.7+i/6)%1); r=.1+.24*q; o.scale=(r,r,r); o.location=(ship.location.x+.35*q+.1*math.sin(i*2+t),ship.location.y+1.55,WZ+3.3+1.5*q); o.hide_render=q>.93 or t-q/.7<0
        if q>.7: r*=(1-(q-.7)/.25); o.scale=(max(r,.01),)*3
    for g_,x in clouds: g_.location.x=x+.12*t
    # camera
    if t<1.8: q=t/1.8; look((1.0-.3*q,-14.6+.8*q,3.9+.1*q),(.15-.05*q,0,3.0),50,(0,-.5,2.5),9)
    elif t<3.68: q=(t-1.8)/1.88; look((-.9-.2*q,-12.0+.7*io(q),3.8),(-.35,0,2.95),50,(0,-.5,2.6),9)
    elif t<5.5: q=t-3.68; look((-2.7+.25*q,-9.0+.1*q,5.0),(-.05,-.1,3.75),50,(-.1,-.5,2.8),8)
    elif t<8.78: q=(t-5.5)/3.28; look((-.3-.5*io(q),-14.3+1.0*io(q),4.3),(.1-.5*io(q),-.3,2.95),50,(-.3,-.8,2.4),10)
    elif t<10.0: q=t-8.78; look((2.9-.2*q,-8.7,5.1),(.15,-.1,3.45),50,(.1,-.5,3),8)
    else: q=u(t,10,13.6); look((-.4+1.2*io(q),-13.9+.5*io(q),4.4+.2*q),(-.05+.5*io(q),-.4,2.85),50,(0,-1.0,2.2),10)
    KL.location=cam.location+Vector((1.5,-1.5,4)); KL.rotation_euler=(Vector((0,0,2))-KL.location).to_track_quat('-Z','Y').to_euler()
    if 4.62<t<5.5: L=[('SERVO (PIN 9)',(-.45,-.24,Z0+.2),(-.3,-1.2) if 0 else (2.6,.2))]
    if 5.0<t<5.5: L+=[('ARDUINO UNO',(.3,-.62,1.2),(1.0,-1.0))]
    if 9.25<t<10.0: w=hw(WX-.1,.3,JZ+.4); L=[('WINCH + MOTOR',tuple(w),(.6,1.3))]
    if 9.6<t<10.0: L+=[('MOTOR DRIVER',tuple(DL+Vector((0,-.1,.2))),(-.6,-1.1))]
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
