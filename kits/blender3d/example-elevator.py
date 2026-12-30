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
TR0=mat('tr0','#2fae7a',.6,coat=.2)
def setw(o,pts):
    for b,q in zip(o.data.splines[0].bezier_points,pts): b.co=q
# ---------- playroom: mint wall, lilac floor ----------
WALL=mat('wall','#7fdcc4',.9); FLO=mat('flo','#b9a4f0',.8); SKT=mat('skt','#f7fbf9',.6)
box(60,40,.1,(0,8,-.05),FLO,None,0); box(60,.2,30,(0,7,15),WALL,None,0); box(60,.12,.7,(0,6.85,.35),SKT,None,.03)
PIN=mat('pin','#ff8fb4',.4,coat=.4); PID=mat('pid','#f0648f',.4,coat=.4); COR=mat('cor','#ff6b57',.45,coat=.35); LIL=mat('lil','#cdbcff',.7); BUT=mat('but','#ffe39a',.7); MIN=mat('min','#a9e6ff',.7); SHF=mat('shf','#27466b',.7); NUM=mat('num','#5f8fc4',.6); WOD=mat('wod','#d29a62',.6); GRY=mat('gry','#7d8796',.6); GRL=mat('grl','#eef1f4',.6); CHO=mat('cho','#7a4630',.4,coat=.4); FLM=mat('flm','#ffb52e',.4,e=6)
for x,y,s,M,r in((-4.6,3.6,1.3,YEL,.3),(-4.2,3.9,1.0,RED,.1),(4.7,4.0,1.5,CY,-.25),(-3.9,.2,.7,GR,.5),(3.9,-.1,.75,ORG,-.4)): 
    z=s/2+(1.3 if M is RED else 0); box(s,s,s,(x,y,z),M,None,.1,(0,0,r))
ball(.5,(4.0,1.7,.5),RED); ball(.36,(-3.6,-1.4,.36),PU)
# ---------- house ----------
F=[.2,1.85,3.5]; TOPZ=5.3; XS=-1.5; XE=-.66
box(5.3,2.2,.2,(0,1.0,.1),COR,None,.05)
for s in(-1,1): box(.14,2.1,5.3,(s*2.56,1.0,2.75),COR,None,.04)
box(1.9,.1,5.2,(-1.6,2.0,2.8),SHF,None,0)
for i,(z,M) in enumerate(zip(F,(BUT,LIL,MIN))):
    h=(F+[TOPZ])[i+1]-z; box(3.2,.1,h,(.96,2.0,z+h/2),M,None,0); box(3.02,1.9,.03,(1.0,1.0,z+.015),WOD,None,0)
    if i: box(3.0,2.05,.16,(1.01,1.0,z-.08),COR,None,.03)
    box(3.1,.06,.12,(.93,1.93,z+.08),WH,None,.01)
    text(str(i+1),.95,(XS,1.93,z+.8),NUM,None,(math.pi/2,0,0))
for s in(-1,1): cyl(.04,5.0,(XS+s*.62,1.78,2.8),SI,None,n=20)
RG=empty(); box(5.5,2.3,.2,(0,1.0,TOPZ+.1),COR,RG,.05); box(5.5,.1,.16,(0,2.1,TOPZ+.26),CRM,RG,.03); RZ=TOPZ+.2
# ground: armchair, lamp ; middle: cat, plant ; top: cake
ac=empty(None,(1.55,1.3,F[0])); box(1.0,.8,.34,(0,0,.25),CY,ac,.1); box(1.0,.24,.95,(0,.34,.5),CY,ac,.1)
for s in(-1,1): box(.22,.8,.55,(s*.5,0,.32),CY,ac,.09)
cyl(.03,1.1,(.55,1.5,F[0]+.55),DK,None,n=16); cyl(.27,.32,(.55,1.5,F[0]+1.15),ORG,None,r2=.16); cyl(.17,.05,(.55,1.5,F[0]+.03),DK)
cyl(.2,.32,(2.05,1.45,F[1]+.18),ORG,None,r2=.25)
for i in range(7): a=i*.9; q=ball(.2,(2.05+.17*math.cos(a),1.45+.12*math.sin(a),F[1]+.62+.09*(i%3)),TR0 if i%2 else GR); q.scale=(.6,.6,1.2)
box(.62,.04,.62,(1.35,1.92,F[1]+1.0),WH,None,.02); box(.5,.05,.5,(1.35,1.905,F[1]+1.0),PIN,None,.01)
cyl(.52,.07,(1.65,1.0,F[2]+.55),WH,bev=.03); cyl(.06,.5,(1.65,1.0,F[2]+.28),SI); cyl(.26,.05,(1.65,1.0,F[2]+.05),SI)
ck=empty(None,(1.65,1.0,F[2]+.59)); cyl(.4,.26,(0,0,.13),CHO,ck,bev=.03); cyl(.42,.09,(0,0,.27),PIN,ck,bev=.04); cyl(.26,.2,(0,0,.41),CHO,ck,bev=.03); cyl(.28,.08,(0,0,.52),WH,ck,bev=.035)
for i in range(8): a=i*math.pi/4; ball(.05,(.35*math.cos(a),.35*math.sin(a),.34),RED,ck)
cyl(.025,.2,(0,0,.65),CY,ck,n=12); fl=ball(.045,(0,0,.8),FLM,ck); fl.scale=(.8,.8,1.5)
BN=(RED,YEL,CY,PU,GR,ORG,PIN)
for i in range(7):
    x=-.35+.42*i; z=TOPZ-.12-.22*(1-((i-3)/3.2)**2); m=bpy.data.meshes.new('f'); m.from_pydata([(-.15,0,0),(.15,0,0),(0,0,-.3)],[],[(0,1,2)]); o=bpy.data.objects.new('f',m); o.location=(x,1.85,z); fin(o,BN[i])
# ---------- faces ----------
def face(p,xs,y,z,r,mz,mw,th):
    E=[]
    for x in xs:
        e=empty(p,(x,y,z)); q=ball(r,(0,0,0),WH,e); q.scale=(.95,.42,1.12); q=ball(r*.6,(0,-r*.32,0),BK,e); q.scale=(.9,.5,1.1); g=ball(r*.17,(r*.2,-r*.6,r*.25),WH,e); E.append((e,q,g))
    return E,wire([(-mw+mw/2*i,y,mz) for i in range(5)],BK,p,th)
def setface(E,m,y,mz,mw,sm,op,lx,lz,r):
    for i,b in enumerate(m.data.splines[0].bezier_points): x=-mw+mw/2*i; b.co=(x*(1+.12*max(0,sm)),y,mz+mw*.55*sm*((x/mw)**2-.5))
    for e,q,g in E: e.scale=(1,1,max(.08,op)); q.location=(lx*r*.38,-r*.32,lz*r*.4); g.location=(lx*r*.38+r*.2,-r*.62,lz*r*.4+r*.24)
# ---------- cabin (origin at its floor) ----------
cab=empty(None,(XS,.95,F[0])); W=1.5; H=1.4
box(W,1.5,.09,(0,0,.045),YED,cab,.03); box(W,1.5,.13,(0,0,H-.065),YEL,cab,.05); box(W,.07,H,(0,.72,H/2),CRM,cab,.02); box(.08,1.5,H,(-W/2+.04,0,H/2),YEL,cab,.03)
box(W,.12,.74,(0,-.72,.37),YEL,cab,.05); box(W+.04,.15,.09,(0,-.72,.76),CRM,cab,.03); cyl(.045,H-.1,(W/2-.06,-.71,H/2),YEL,cab,n=20)
fC=empty(cab,(0,-.78,0)); eC,mC=face(fC,(-.24,.24),-.02,.48,.2,.17,.17,.03)
flag=box(.34,.12,.07,(W/2+.06,-.6,1.005),RED,cab,.02)
# ---------- pig ----------
def limb(p,r,loc,M,sc): q=ball(r,loc,M,p); q.scale=sc; return q
pig=empty(); limb(pig,.33,(0,0,.36),PIN,(1,.9,1)); 
for s in(-1,1): limb(pig,.1,(s*.15,-.03,.07),PID,(1,1.2,.8))
ph=empty(pig,(0,0,.62)); limb(ph,.34,(0,0,.28),PIN,(1.05,.92,.95)); q=cyl(.13,.12,(0,-.33,.22),PID,ph,'y',.03); q.scale=(1.2,.9,1)
for s in(-1,1):
    limb(ph,.028,(s*.055,-.4,.22),CHO,(1,.5,1.4)); e=cyl(.13,.2,(s*.2,0,.6),PID,ph,r2=.02,n=24); e.rotation_euler=(.35,s*.35,0)
eP,mP=face(ph,(-.14,.14),-.285,.39,.105,.03,.1,.017)
arms=[limb(pig,.09,(s*.33,-.05,.45),PIN,(.8,.8,1.7)) for s in(-1,1)]
# ---------- cat (looks up as the lift goes by) ----------
cat=empty(None,(.55,.95,F[1]+.03)); limb(cat,.3,(0,0,.28),GRY,(1,.95,1.05)); limb(cat,.19,(0,-.17,.25),GRL,(1,.7,1.2)); chd=empty(cat,(0,-.02,.58)); limb(chd,.27,(0,0,.14),GRY,(1.12,.95,.92))
for s in(-1,1): e=cyl(.1,.2,(s*.17,0,.4),GRY,chd,r2=.01,n=20); e.rotation_euler=(0,s*.25,0); limb(cat,.08,(s*.13,-.27,.05),GRL,(1,1.2,.7))
limb(chd,.03,(0,-.27,.1),PID,(1.3,.7,.8)); eA,mA=face(chd,(-.115,.115),-.225,.19,.085,.02,.055,.012)
wire([(.2,.12,.1),(.45,.1,.1),(.56,.05,.3),(.5,.02,.5)],GRY,cat,.05)
# ---------- winch + motor on the roof ----------
WN_=empty(RG,(XS,.45,RZ)); box(1.7,.7,.07,(0,0,.035),CRM,WN_,.02)
for s in(-.52,.42): box(.08,.42,.75,(s,0,.4),SI,WN_,.02)
drum=empty(WN_,(-.05,0,.56)); cyl(.2,.82,(0,0,0),CRM,drum,'x',.01)
for s in(-.36,.36): cyl(.33,.06,(s,0,0),RED,drum,'x',.015)
for i in range(6): a=i*math.pi/3; [cyl(.05,.07,(s,.22*math.cos(a),.22*math.sin(a)),WH,drum,'x',.0,14) for s in(-.36,.36)]
for i in range(7): cyl(.225,.05,(-.2+.066*i,0,0),BRN,drum,'x',.02,28)
mot=empty(WN_,(.72,0,.56)); box(.5,.42,.46,(-.02,0,0),YEL,mot,.05); cyl(.18,.34,(.36,0,0),SI,mot,'x',.03); cyl(.06,.4,(-.36,0,0),SI,mot,'x',.01,20); text('MOTOR',.115,(-.02,-.216,0),BK,mot,(math.pi/2,0,0))
rope=cyl(.028,1,(0,0,0),BRN,None,n=14,bev=0)
# ---------- driver, uno, battery ----------
Y0=.05
drv=empty(RG); DRL=Vector((.42,Y0,RZ+.45)); box(.84,.07,.84,(0,0,0),BOARD,drv,.02); box(.4,.24,.4,(.0,-.14,.17),DK,drv,.01)
for i in range(5): box(.03,.05,.4,(-.16+.08*i,-.27,.17),DK,drv,0)
box(.12,.16,.32,(-.35,-.09,.15),BL,drv,.015); box(.12,.16,.32,(.35,-.09,.15),BL,drv,.015); box(.3,.16,.12,(-.22,-.09,-.34),BL,drv,.015); box(.34,.12,.08,(.2,-.08,-.35),BK,drv,.01); text('L298N',.17,(0,-.04,-.15),WH,drv,(math.pi/2,0,0))
US=.8; UL=Vector((.98,Y0,RZ+.57)); uno=empty(RG,UL); uno.scale=(US,)*3; TOP=-.2
box(1.45,1.35,.07,(.85,0,TOP+.27),TE,uno,.03); box(1.05,.11,.17,(.95,.58,TOP+.38),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.38),BK,uno,.012)
box(.36,.34,.24,(.24,.28,TOP+.42),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.42),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.35),BK,uno,.012); text('UNO',.27,(.98,.13,TOP+.312),WH,uno)
led=ball(.05,(.62,.32,.13),LEDON,uno)
bat=empty(RG); BTL=Vector((-.28,Y0+.55,RZ+.4)); box(.5,.34,.62,(0,0,0),DK,bat,.05); box(.51,.35,.2,(0,0,.22),ORG,bat,.05); text('9V',.2,(0,-.18,-.08),WH,bat,(math.pi/2,0,0))
hd=lambda i:UL+Vector((US*(.625+i*.061),-.2,-.58*US)); dd=lambda i:UL+Vector((US*(.455+i*.058),-.2,.58*US)); V=Vector
D=DRL
wM=[wire([V((XS+1.08,.45,RZ+.66-.12*k)),V((-.25,.1-.1*k,RZ+.98-.12*k)),D+V((-.5,-.25,.28-.16*k)),D+V((-.37,-.17,.22-.14*k))],M,RG,.022) for k,M in enumerate((RE,BK))]
wB=[wire([BTL+V((-.08+.16*k,-.1,.31)),BTL+V((-.06+.1*k,-.5,.36)),BTL+V((.0+.1*k,-.72,-.1)),D+V((-.3+.1*k,-.35,-.42)),D+V((-.29+.1*k,-.17,-.34))],M,RG,.022) for k,M in enumerate((BK,RE))]
# D7 + D8 to IN1 + IN2, 5V and GND
wD=[wire([D+V((.1+.07*k,-.13,-.35)),D+V((.12+.07*k,-.42,-.3)),V((.93-.06*k,Y0-.42,RZ+.7)),V((1.05-.04*k,Y0-.4,RZ+1.22+.07*k)),dd(9+k*1.4)+V((-.06,-.13,.16)),dd(9+k*1.4)],M,RG,.02) for k,M in enumerate((GR,PU))]+[wire([D+V((.25+.07*k,-.13,-.35)),D+V((.3+.07*k,-.36,-.38+.03*k)),V((1.15,Y0-.42,RZ+.07+.05*k)),hd(4+k)+V((-.03,-.12,-.05)),hd(4+k)],M,RG,.02) for k,M in enumerate((RE,BK))]
# ---------- limit switch at the top of the shaft ----------
sw=empty(); SWL=V((-.42,.33,TOPZ-.42)); box(.1,.3,.62,(.24,.05,.1),SI,sw,.02); box(.36,.24,.46,(0,0,0),BK,sw,.03); [cyl(.045,.02,(0,-.125,z),SI,sw,'y',.003,16) for z in(-.14,.14)]; box(.1,.1,.06,(-.07,0,-.25),RED,sw,.01)
lev=empty(sw,(.14,0,-.26)); box(.38,.12,.025,(-.19,0,0),SI,lev,.005); cyl(.06,.13,(-.38,0,0),WH,lev,'y',.01,20)
wS=[wire([SWL+V((.08-.1*k,-.1,.2)),SWL+V((.1-.1*k,-.4,.3)),V((-.2-.09*k,-.32,TOPZ+.1)),V((.1,-.36-.03*k,RZ+.12+.0*k)),V((.75,Y0-.5,RZ+.05+.06*k)),e+V((o,-.16,-.12)),e] if k else [SWL+V((.08,-.1,.2)),SWL+V((.12,-.42,.3)),V((-.15,-.34,TOPZ+.1)),V((.1,-.5,RZ+1.0)),V((.9,-.4,RZ+1.32)),e+V((-.05,-.13,.2)),e],M,None,.022) for k,(e,o,M) in enumerate(((dd(15.3),0,CY),(hd(6),0,DK)))]
# ---------- light ----------
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
light((3.5,-9,8),(0,1,2.6),4.5,760,(1,.95,.88)); light((-6,-7,4),(0,1,3),5,260,(.88,.94,1)); light((0,2,13),(0,3,0),7,420)
for z in F: light((1.0,.7,z+1.42),(1.0,1,z),.9,9,(1,.88,.7))
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=rgb('#dcefff'); wd.node_tree.nodes['Background'].inputs[1].default_value=.55
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
io=lambda x:x*x*(3-2*x)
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
UP=5.45; HIT=6.62; DROP=10.7; ARR=11.85; MX=3.7; ST=3.3
HITS=[HIT+.42*i for i in range(5)]
def zc(t):
    if t<UP:
        for a,h,d in((1.85,.3,.42),(2.4,.42,.46),(3.0,.26,.4)):
            q=(t-a)/d
            if 0<q<1: return h*4*q*(1-q)
        return 0
    if t<HIT: q=u(t,UP,HIT); return MX*q**1.7
    if t<8.62: q=((t-HIT)/.42)%1; return MX-.3*4*q*(1-q)
    if t<DROP: return 0
    q=u(t,DROP,ARR); return ST*(q*q*(3-2*q)*.6+q*.4)
def pose(t):
    L=[]; z=zc(t); up=t>=UP
    hit=0
    for a in HITS:
        if a<=t<8.62: hit+=math.exp(-(t-a)*9)*abs(math.cos((t-a)*20))
    sx=.03*math.sin(t*75)*(1.85<t<3.4 and z<.02)+.02*math.sin(t*60)*(HIT<t<8.62)
    land=0
    for a in(2.27,2.86,3.4,ARR):
        if t>a: land+=math.exp(-(t-a)*9)*math.sin((t-a)*24)
    if t<1.2: land+=.7*math.exp(-t*4)*math.sin(t*15)
    cab.location=(XS+sx,.95,F[0]+z); cab.scale=(1+.04*land+.05*hit,1,1-.07*land-.08*hit)
    # rope, drum
    motor=t>=3.7; k=snap(t,3.62,.42); WN_.location=(XS-.6*k,.45-1.0*k,RZ+2.4*k); WN_.rotation_euler=(.4*k,-.5*k,0); vis(WN_,motor)
    turn=z if t<8.62 else z; sl=0
    if HIT<t<8.62: sl=(t-HIT)*2
    drum.rotation_euler=((turn+sl)/.22,0,0)
    g=u(t,4.35,4.75); rope.hide_render=not(g>0); zt=RZ+.45; zb=mix(zt-.05,F[0]+z+1.38,g); rope.location=(XS-.05,.95-.28,(zt+zb)/2); rope.scale=(1,1,max(.05,zt-zb))
    RG.location=(0,0,.09*hit); 
    # boards
    for o,P,a,dx in((bat,BTL,4.15,-.5),(drv,DRL,4.3,.2),(uno,UL,4.45,1.0)):
        vis(o,t>=a); k=snap(t,a,.36); o.location=P+Vector((dx*k,-1.6*k,2.2*k)); o.rotation_euler=((math.pi/2 if o is uno else 0)-.5*k,0,.6*k)
    run=UP<=t<8.62 or DROP<=t<ARR; led.hide_render=not(t>5.0)
    g=u(t,4.8,5.2)
    for o in wM+wB+wD: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<=.01
    # switch
    vis(sw,t>=8.85); k=snap(t,8.85,.4); sw.location=SWL+Vector((-1.2*k,-2.0*k,-.6*k)); sw.rotation_euler=(.5*k,0,-1.0*k)
    g=u(t,9.3,9.8)
    for o in wS: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<=.01
    pr=0
    if 9.98<t<10.5: pr=max(0,math.sin((t-9.98)/.26*math.pi))
    pr=max(pr,u(z,ST-.2,ST) if t>DROP else 0); lev.rotation_euler=(0,-.5*(1-pr),0)
    # pig
    x,y,pz=XS+sx,.85,F[0]+z+.17; sqp=1-.12*hit-.08*land; rz=0; hp=0
    if t>12.3:
        for a,x0,x1 in((12.3,XS,-.45),(12.72,-.45,.55)):
            if t>=a: q=u(t,a,a+.36); x=mix(x0,x1,q); hp=.34*4*q*(1-q)
        pz=F[2]+.03+(.14*(1-u(t,12.3,12.6)))
        for a in(13.2,13.62):
            q=(t-a)/.36
            if 0<q<1: hp=.3*4*q*(1-q)
        rz=.75*u(t,12.3,12.5)*1.0
    if UP<t<HIT: sqp*=mix(.9,1,u(t,UP,HIT))
    if t<HIT and t>1.85 and t<3.4: hp=.35*z
    pig.location=(x,y,pz+hp); pg=mix(.86,1,u(t,12.35,12.8)); pig.scale=(pg*(1+(1-sqp)*.5),pg*(1+(1-sqp)*.5),pg*sqp); pig.rotation_euler=(0,.03*math.sin(t*4),rz)
    am=keys(t,[(0,.2),(5.4,.2),(5.7,2.3),(6.6,2.3),(6.7,2.7),(8.6,2.7),(8.7,.3),(10.7,.3),(11.0,1.2),(12,2.4),(20,2.4)]); 
    for s,o in zip((-1,1),arms): o.rotation_euler=(0,s*(-am-.15*math.sin(t*14)*(am>1)),0); o.location=(s*(.31+.05*math.sin(am)),-.06,.47+.09*(am>1))
    bl=1
    for q in(.8,3.6,5.25,9.9,11.2,13.4): bl*=1-max(0,1-abs(t-q)/.09)
    P=lambda K:keys(t,K); diz=HIT+.1<t<8.62
    sm=P([(0,1.1),(1.7,1.1),(1.95,-1),(4.4,-.8),(5.2,.9),(6.5,1.5),(6.66,-1.3),(8.6,-1.2),(8.7,.6),(10.7,.8),(12,1.6),(20,1.6)])
    op=P([(0,1),(1.85,1),(1.95,.45),(3.4,.5),(3.7,1.05),(6.5,1.05),(6.62,1.3),(20,1.05)])
    lx,lz=(.9*math.cos(t*13),.9*math.sin(t*13)) if diz else (P([(0,.3),(1.6,.5),(3.7,.2),(5.4,.5),(11.8,.4),(12.4,1),(20,1)]),P([(0,.9),(1.6,1),(1.9,.2),(3.6,1),(11.6,1),(12.1,.1),(20,.1)]))
    setface(eC,mC,-.02,.17,.17,sm,op*bl,lx,lz,.2); b2=1
    for q in(1.3,4.0,5.8,12.1): b2*=1-max(0,1-abs(t-q)/.09)
    s2=P([(0,1),(1.8,1),(2.0,-1),(5.3,-.8),(5.7,1.4),(6.55,1.4),(6.68,-1.4),(8.6,-1.4),(8.7,.8),(12,1.6),(20,1.8)])
    ox,oz=(-.9*math.cos(t*12),.9*math.sin(t*12)) if diz else (P([(0,.6),(12.4,.6),(12.8,.6),(20,.6)]),P([(0,.9),(1.8,.9),(2,-.3),(3.6,.9),(11.5,.7),(12.2,0),(20,.1)]))
    setface(eP,mP,-.285,.03,.1,s2,b2*(1.25 if diz else 1),ox,oz,.105)
    cz=max(-1,min(1,(z-1.2)/1.4)); chd.rotation_euler=(0,-.10*cz,-.55); setface(eA,mA,-.225,.02,.055,.8 if not diz else -.8,1 if diz or up or t<.0 else .55*bl+.1,-.9,cz,.085)
    fl.scale=(.8,.8,1.5+.3*math.sin(t*19)); ck.location=(1.65,1.0,F[2]+.59)
    # camera
    if t<1.75: q=io(t/1.75); look((.7-.4*q,-11.3+.7*q,3.7),(0,.6,3.15),50,(-1.2,.2,2),12)
    elif t<3.75: q=(t-1.75)/2; look((-.7-.2*q,-7.2+.5*io(q),2.9),(-.62,.5,2.45),50,(XS,.2,.9),9)
    elif t<5.4: q=(t-3.75)/1.65; look((.45-.3*q,-8.9+.4*q,6.9),(.1,.4,6.0),50,(.2,.1,5.9),9)
    elif t<HIT: q=u(t,5.4,HIT); look((-.2,-11.8+.4*q,4.4),(0,.6,3.95),50,(-1.2,.2,3),12)
    elif t<8.62: q=u(t,HIT,8.62); h=.05*hit*math.sin(t*50); look((-1.0+.3*q+h,-7.4+.6*io(q),4.5),(-.62+h,.5,5.05),50,(XS,.2,4.6),9)
    elif t<DROP: q=u(t,8.62,DROP); look((-1.35+.25*q,-5.3+.25*q,4.7),(-.3,.3,5.35),50,(-.45,.2,4.9),8)
    else: q=io(u(t,DROP+.2,12.4)); r=u(t,12.4,14.2); look((-.2+.5*q,-11.8+3.3*q+.3*r,4.4+.3*q),(0+.08*q,.6,3.95+.75*q),50,(-.8,.3,3+1.2*q),12)
    if 4.35<t<5.4: L=[('DRIVER',tuple(DRL+V((0,-.3,-.05))),(-.0,-2.0))] if t>4.65 else []
    if 9.35<t<DROP: L=[('LIMIT SWITCH (PIN 2)',tuple(SWL+V((0,-.13,-.02))),(1.6,-2.2))]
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
