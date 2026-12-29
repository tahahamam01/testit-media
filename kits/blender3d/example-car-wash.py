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
# ---------- toy street ----------
GND=mat('gnd','#f3d9b4',.95); ROAD=mat('road','#8b90b8',.9); FAR=mat('far','#a9d98a',.95); PNK=mat('pnk','#ff7fb0',.4,coat=.4); MINT=mat('mint','#7fe3c8',.4,coat=.4); LIL=mat('lil','#a78bff',.4,coat=.4)
WB=mat('wb','#2478f0',.32,coat=.6); WBD=mat('wbd','#1558c4',.35,coat=.5); B1=mat('b1','#ff5f9e',.75); B2=mat('b2','#ffe066',.75); BODY=mat('body','#ff5f8f',.35,coat=.5); MUD=mat('mud','#6e4526',.8); FOAM=mat('foam','#ffffff',.5,e=.12); WAT=mat('wat','#5cc8ff',.12,e=.45,coat=.6); PUD=mat('pud','#58b9f2',.06,coat=1); DUST=mat('dust','#d9b98c',.95); DKY=mat('dky','#ffd21f',.55,coat=.2); BAR=mat('bar','#19b9a4',.4,coat=.4)
for M in(FOAM,WAT,RING,LEDON,CLD): M.cycles.emission_sampling='NONE'
box(200,160,.1,(0,60,-.05),FAR,None,0); box(60,20,.1,(0,3,-.04),GND,None,0); box(3.1,60,.1,(0,8,-.03),ROAD,None,0)
for y in range(3,36,3): box(.16,1.3,.02,(0,y+.6,.025),WH,None,0)
for s in(-1,1): box(.16,60,.12,(s*1.63,8,.03),CRM,None,.02)
house(-4.6,9.5,2.6,2.6,HC[1],ROOF); house(4.9,11,2.8,3.0,HC[0],ROOF2); house(-6.2,15,2.8,3.4,HC[2],ROOF2); house(4.0,17.5,2.6,3.6,HC[1],ROOF)
for x,y,s_,k in((-2.7,7.0,1.1,1),(3.0,7.2,1.2,0),(-3.1,13,1.4,2),(8.3,14,1.7,3),(-9,13,1.7,0),(2.7,13,1.1,3),(-2.6,20,1.6,0)): tree(x,y,s_,k)
HL=[mat(f'hl{i}',c,.9) for i,c in enumerate(('#8fd08a','#79c79c','#b9d977'))]
for x,y,r,k in((-14,52,13,0),(13,54,13,1),(0,70,13,2)): ball(r,(x,y,-r*.45),HL[k]).scale=(1.5,1,.8)
clouds=[]
for x,y,z,s_ in((-7.5,42,19,1.5),(8,46,24,1.6)):
    g=empty(None,(x,y,z)); g.scale=(s_,)*3; clouds.append((g,x))
    for a,b,r in((0,0,1.25),(-1.4,-.25,.85),(1.4,-.2,.95),(.55,.55,.9),(-.6,.4,.8)): ball(r,(a,0,b),CLD,g)
# ---------- car wash ----------
gate=empty(); PX=1.92
for s in(-1,1):
    box(1.1,1.7,3.5,(s*PX,0,1.8),WB,gate,.1); box(1.24,1.84,.24,(s*PX,0,.14),YEL,gate,.05)
    for z in(1.2,1.9,2.6): q=cyl(.07,.16,(s*1.33,-.62,z),SI,gate,'x',.01,20)
beamo=empty(gate,(0,0,0)); box(5.1,1.84,1.35,(0,0,4.12),WB,beamo,.16); box(5.24,1.94,.14,(0,0,3.47),YEL,beamo,.05); box(5.24,1.94,.14,(0,0,4.8),YEL,beamo,.05)
for i in range(9): q=ball(.075,(-2.2+.55*i,-.98,4.8),WH,beamo)
c=bpy.data.curves.new('t','FONT'); c.body='CAR WASH'; c.size=.86; c.extrude=.09; c.bevel_depth=.018; c.align_x='CENTER'; c.align_y='BOTTOM'; c.font=FONT; sign=bpy.data.objects.new('t',c); C.objects.link(sign); sign.data.materials.append(RED); sign.parent=beamo; sign.rotation_euler=(math.pi/2,0,0); sign.location=(0,-.3,4.92)
eG,mG=face(beamo,(-.62,.62),-.95,4.28,.33,3.86,.3,.045)
for s in(-1,1): q=ball(.13,(s*1.15,-.93,3.95),PNK,beamo); q.scale=(1.2,.3,.8)
NZ=[]
for x in(-.95,-.48,0,.48,.95):
    for y in(-.62,.5): cyl(.055,.16,(x,y,3.36),SI,gate,'z',.01,20); NZ.append((x,y,3.28,0,0,-1))
for s in(-1,1):
    for z in(1.2,1.9,2.6): NZ.append((s*1.22,-.62,z,-s,0,.25))
def brush(R,h,p,n=16,tw=1.3,m=26):
    g=empty(p); cyl(.09,h+.24,(0,0,0),SI,g,n=20)
    for kk,M in enumerate((B1,B2)):
        V=[];F=[]
        for i in range(n):
            if i%2!=kk: continue
            for j in range(m+1):
                a0=2*math.pi*i/n+tw*j/m*2; z=-h/2+h*j/m; rr=R*(1+.05*math.sin(j*2.1+i)); d=2*math.pi/n*.62; q=len(V)
                V+=[(.1*math.cos(a0-d),.1*math.sin(a0-d),z),(rr*math.cos(a0),rr*math.sin(a0),z),(.1*math.cos(a0+d),.1*math.sin(a0+d),z)]
                if j: F+=[(q-3,q-2,q+1,q),(q-2,q-1,q+2,q+1)]
        ms_=bpy.data.meshes.new('br'); ms_.from_pydata(V,[],F); fin(bpy.data.objects.new('br',ms_),M,g,smooth=False)
    return g
bR=[]
for s in(-1,1): e=empty(gate,(s*1.2,.1,1.3)); bR.append((e,brush(.44,2.1,e),s))
eT=empty(gate,(0,.1,2.9)); eT.rotation_euler=(0,math.pi/2,0); bT=brush(.36,2.3,eT)
for s in(-1,1): box(.1,.14,.9,(0,s*0,0),SI,eT,.02).location=(-.45,0,s*1.2)
# ---------- car ----------
car=empty(); cb=empty(car)
box(1.62,2.6,.72,(0,0,.72),BODY,cb,.2); box(1.3,1.45,.72,(0,.2,1.36),BODY,cb,.2); box(1.1,.06,.44,(0,-.53,1.4),GLS,cb,.05); 
for s in(-1,1): box(.06,1.05,.42,(s*.65,.2,1.4),GLS,cb,.05)
box(1.5,.2,.2,(0,-1.3,.42),CRM,cb,.08); 
for s in(-1,1): q=ball(.1,(s*.62,-1.29,.72),PNK,cb); q.scale=(1.1,.3,.8)
WHS=[]
for sx_ in(-1,1):
    for y in(-.8,.8): e=empty(car,(sx_*.76,y,.33)); cyl(.33,.26,(0,0,0),RU,e,'x',.05); cyl(.18,.28,(0,0,0),CRM,e,'x',.02); box(.29,.07,.26,(0,0,0),SI,e,.01); WHS.append(e)
eC,mC=face(cb,(-.33,.33),-1.31,.9,.22,.58,.17,.03)
r_=random.Random(4); MB=[]
SP=[(x,-1.31,z,(1,.25,.8)) for x,z in((-.68,1.0),(.05,1.0),(.7,.55),(-.6,.5),(.02,.68),(.66,1.02))]+[(r_.uniform(-.65,.65),r_.uniform(-1.15,-.65),1.09,(1,1,.25)) for _ in range(7)]+[(s*.82,r_.uniform(-1.1,1.1),r_.uniform(.5,1.0),(.25,1,.8)) for s in(-1,1) for _ in range(4)]+[(r_.uniform(-.5,.5),r_.uniform(-.35,.8),1.73,(1,1,.25)) for _ in range(5)]+[(x,-.57,z,(1,.25,.8)) for x,z in((-.42,1.3),(.35,1.5))]
for x,y,z,sc in SP: R_=r_.uniform(.12,.21); o=ball(R_,(x,y,z),MUD,cb); MB.append((o,sc,r_.random()))
FM=[]
for i in range(34):
    a=r_.random(); 
    if i<12: p=(r_.uniform(-.7,.7),r_.uniform(-1.2,-.6),1.12)
    elif i<20: p=(r_.uniform(-.55,.55),r_.uniform(-.4,.8),1.76)
    elif i<26: p=(r_.choice((-.62,.62)),-1.28,r_.uniform(.45,1.05))
    else: p=(r_.choice((-.82,.82)),r_.uniform(-1.1,1),r_.uniform(.6,1.1))
    FM.append((ball(r_.uniform(.12,.22),p,FOAM,cb),a))
fly=[ball(.035,(0,0,0),BK) for _ in range(4)]
# ---------- duck ----------
duck=empty(); q=ball(.3,(0,.05,.33),DKY,duck); q.scale=(1,1.2,.88); q=ball(.1,(0,.4,.45),DKY,duck); q.scale=(.9,1.2,1); hd=empty(duck,(0,-.14,.66)); ball(.21,(0,0,0),DKY,hd)
bk1=ball(.1,(0,-.22,-.04),ORG,hd); bk1.scale=(1.15,1,.35); bk2=ball(.09,(0,-.2,-.075),ORG,hd); bk2.scale=(1.05,.9,.3)
eD,mD=face(hd,(-.09,.09),-.17,.06,.062,-.3,.01,.001); mD.hide_render=True; mD.hide_viewport=True
bw=[box(.12,.03,.03,(s*.09,-.215,.15),BK,hd,.008) for s in(-1,1)]
wg=[]
for s in(-1,1): e=empty(duck,(s*.27,0,.42)); q=ball(.16,(s*.03,.06,-.08),DKY,e); q.scale=(.35,1.1,.75); wg.append((e,s))
for s in(-1,1): q=ball(.09,(s*.13,-.08,.03),ORG,duck); q.scale=(1,1.4,.35)
ball(.05,(0,.0,.22),DKY,hd)
# ---------- electronics on the right pillar ----------
q90=math.pi/2; FY=-.87
UP=Vector((PX,FY,2.78)); unoH=empty(None,UP); unoH.rotation_euler=(q90,0,0); uno=empty(unoH,(-.85*.6,0,.08)); uno.scale=(.6,)*3; mkuno(uno); led=ball(.05,(.62,.32,.13),LEDON,uno)
RP=Vector((PX,FY,1.98)); rel=empty(None,RP); rel.rotation_euler=(q90,0,0); box(.86,.5,.05,(0,0,.03),DK,rel,.015); box(.36,.34,.26,(.02,0,.18),BL,rel,.02); box(.14,.42,.16,(.34,0,.12),GR,rel,.01); box(.08,.34,.12,(-.37,0,.1),BK,rel,.01); text('RELAY',.09,(.02,0,.316),WH,rel)
BP=Vector((PX,FY,1.32)); bat=empty(None,BP); box(.92,.3,.44,(0,-.12,0),DK,bat,.05); box(.3,.31,.46,(-.29,-.12,0),ORG,bat,.05); text('BATTERY',.12,(.14,-.275,0),WH,bat,(q90,0,0))
TP=Vector((1.95,-1.95,0)); tank=empty(None,TP); cyl(.46,.74,(0,0,.38),BAR,tank,r2=.54,bev=.04); cyl(.57,.08,(0,0,.74),WH,tank,bev=.03); cyl(.49,.02,(0,0,.785),PUD,tank,bev=0)
pump=empty(None,TP+Vector((0,0,.9))); cyl(.21,.42,(0,0,.05),YEL,pump,bev=.05); cyl(.225,.1,(0,0,-.02),DK,pump,bev=.02); cyl(.1,.16,(0,0,.32),DK,pump,bev=.02,n=24)
hose=wire([TP+Vector((0,0,1.24)),TP+Vector((.12,.1,1.62)),(2.62,-1.5,1.75),(2.68,-.9,2.4),(2.68,-.6,3.3),(2.66,-.5,3.75),(2.5,-.45,3.95)],MINT,None,.075)
W1=[]
for i,M in enumerate((RE,BK,GR)):
    b=RP+Vector((-.37,-.12,.1-.1*i)); a=UP+Vector((-.2+.09*i,-.14,-.27)); W1.append(wire([a,a+Vector((-.02,-.1,-.12)),Vector((PX-.45-.04*i,FY-.2,2.36)),b+Vector((-.06,-.1,.05)),b],M,None,.02))
a=RP+Vector((.36,-.17,-.1)); W1.append(wire([a,a+Vector((.12,-.12,-.05)),Vector((2.47,-1.35,1.5)),TP+Vector((.3,.1,1.25)),TP+Vector((.08,-.02,1.17))],RE,None,.024))
a=RP+Vector((.36,-.17,.08)); b=BP+Vector((.38,-.14,.2)); W1.append(wire([a,a+Vector((.1,-.1,-.05)),(a+b)/2+Vector((.13,-.12,0)),b+Vector((.02,-.05,.08)),b],RE,None,.024))
a=BP+Vector((-.36,-.2,-.2)); W1.append(wire([a,a+Vector((-.05,-.14,-.08)),Vector((1.45,-1.6,1.12)),TP+Vector((-.2,-.05,1.22)),TP+Vector((-.08,-.02,1.17))],BK,None,.024))
# ---------- sensor on the left pillar ----------
SPt=Vector((-1.42,-1.08,.98)); sen=empty(None,SPt); sr=empty(sen); sr.rotation_euler=(0,0,q90-.42)
box(.86,.05,.4,(0,.05,0),BL,sr,.02)
for s in(-1,1): cyl(.165,.22,(s*.24,-.08,0),SI,sr,'y',.02); cyl(.125,.03,(s*.24,-.185,0),BK,sr,'y',.005)
text('HC-SR04',.08,(0,.02,.15),WH,sr,(q90,0,0)); box(.2,.3,.16,(-.12,.2,0),YEL,sen,.03)
W2=[]
for i,M in enumerate((RE,YE,GR,BK)):
    a=SPt+Vector((-.1+.045*i,-.0,-.2)); b=UP+Vector((-.1+.09*i,-.14,.31)); X=-1.78-.07*i
    W2.append(wire([a,a+Vector((-.12,-.12,-.1)),Vector((X,-1.0,1.1)),Vector((X,-.93,2.6)),Vector((X+.12,-1.0,3.3+.03*i)),Vector((-.9,-1.03,3.42+.03*i)),Vector((1.0,-1.03,3.42+.03*i)),b+Vector((-.03,-.08,.12)),b],M,None,.02))
rg=[ring(RING,.05) for _ in range(5)]
# ---------- water ----------
ico=bpy.data.meshes.new('i'); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); bm.to_mesh(ico); bm.free()
IV=np.array([v.co for v in ico.vertices]); IF=np.array([p.vertices for p in ico.polygons]); ND=1000; NS=200; NT=ND+NS
wm=bpy.data.meshes.new('water'); wm.from_pydata(np.zeros((NT*len(IV),3)).tolist(),[],(IF[None]+np.arange(NT)[:,None,None]*len(IV)).reshape(-1,3).tolist()); water=bpy.data.objects.new('water',wm); fin(water,WAT)
g_=np.random.default_rng(3); ni=g_.integers(0,len(NZ),ND); NA=np.array(NZ); P0=NA[ni,:3]; V0=NA[ni,3:]*np.where(ni<10,3.2,3.4)[:,None]+g_.normal(0,.42,(ND,3)); TT=g_.uniform(.62,.8,ND); PH=g_.uniform(0,1,ND); RD=g_.uniform(.017,.034,ND)
SX=g_.uniform(-1.15,1.15,NS); SY=g_.uniform(-1.2,.8,NS); SV=np.c_[g_.normal(0,.9,NS),g_.normal(-.3,.7,NS),g_.uniform(1.3,2.6,NS)]; ST=g_.uniform(.35,.5,NS); SPH=g_.uniform(0,1,NS)
ON=5.42; OFF=10.72; ON2=12.2
def isOn(t): return ((t>=ON)&(t<OFF))|(t>=ON2)
def setwater(t,cy_,dk):
    n=np.floor(t/TT+PH); tb=(n-PH)*TT; a=t-tb; G=np.array([0,0,-7.5]); P=P0+V0*a[:,None]+.5*G*a[:,None]**2; V=V0+G*a[:,None]; ok=isOn(tb)&(P[:,2]>.03)
    if cy_ is not None:
        ins=(abs(P[:,0])<.84)&(abs(P[:,1]-cy_)<1.34)&(P[:,2]<1.12)|(abs(P[:,0])<.68)&(abs(P[:,1]-cy_-.2)<.75)&(P[:,2]<1.76); ok&=~ins
    if dk is not None: ok&=~(((P-np.array([dk[0],dk[1],.45]))**2).sum(1)<.17)
    n=np.floor(t/ST+SPH); tb=(n-SPH)*ST; a=t-tb; z0=np.full(NS,.03)
    if cy_ is not None: z0=np.where((abs(SX)<.8)&(abs(SY-cy_)<1.3),np.where((abs(SX)<.6)&(abs(SY-cy_-.2)<.7),1.75,1.1),.03)
    Q=np.c_[SX,SY,z0]+SV*a[:,None]+.5*G*a[:,None]**2; oq=isOn(tb-.35)&(Q[:,2]>.02)
    P=np.r_[P,Q]; V=np.r_[V,SV+G*a[:,None]]; R=np.r_[RD,np.full(NS,.022)]*np.r_[ok,oq]; sp=np.linalg.norm(V,axis=1); D=V/sp[:,None]; st=1+np.minimum(sp*.45,2.6)
    X=IV[None]*R[:,None,None]; al=(X*D[:,None]).sum(2,keepdims=True); X=X+al*D[:,None]*(st[:,None,None]-1); wm.vertices.foreach_set('co',(X+P[:,None]).astype(np.float32).ravel()); wm.update(); water.hide_render=not(ok.any() or oq.any())
pud=cyl(1,.02,(0,-.35,.03),PUD,bev=0,n=64); pud2=cyl(1,.02,(.5,-1.3,.028),PUD,bev=0,n=64)
drip=ball(.06,(0,0,0),WAT); dst=[(ball(1,(0,0,0),DUST),r_.uniform(0,1),r_.choice((-1,1)),r_.uniform(-1.2,-.2),r_.uniform(.3,1.6)) for _ in range(16)]
# ---------- light ----------
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
KL=light((3,-9,9),(0,0,3),5,520,(1,.95,.88))
sl=bpy.data.lights.new('sun','SUN'); sl.angle=.05; so=bpy.data.objects.new('sun',sl); C.objects.link(so); sl.energy=3.0; sl.color=(1,.92,.78); so.rotation_euler=(-Vector((-.5,-.8,.75))).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; WN=wd.node_tree; tc=WN.nodes.new('ShaderNodeTexCoord'); sx=WN.nodes.new('ShaderNodeSeparateXYZ'); rp=WN.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements.new(.16)
for e,p,h in zip(rp.color_ramp.elements,(0,.16,.5),('#fff6cf','#ffdf8a','#ffb74f')): e.position=p; e.color=rgb(h)
WN.links.new(tc.outputs['Generated'],sx.inputs[0]); WN.links.new(sx.outputs[2],rp.inputs[0]); WN.links.new(rp.outputs[0],WN.nodes['Background'].inputs[0]); WN.nodes['Background'].inputs[1].default_value=.8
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
SA=[0]
for i in range(15*240): SA.append(SA[-1]+keys(i/240,[(0,1.5),(1.85,1.5),(2.05,9),(3.6,9),(3.85,0),(5.4,0),(5.55,9),(10.6,9),(10.95,0),(12.15,0),(12.35,9)],lin)/240)
def bump(t,a,d=8,f=24): return math.exp(-(t-a)*d)*math.sin((t-a)*f) if t>a else 0
def pose(t):
    L=[]; sp=SA[min(int(t*240+.5),len(SA)-1)]; two=t>10.9
    for g_,x_ in clouds: g_.location.x=x_+.15*t
    # brushes: side ones lean in, roller comes down on the car
    dn=u(t,1.95,2.2)*(1-u(t,3.7,3.95)) if t<4 else (u(t,5.45,5.75)*(1-u(t,6.7,6.95)) if t<10 else u(t,12.15,12.45)); 
    for e,g,s in bR: e.location.x=s*(1.24-.04*dn); g.rotation_euler=(0,0,s*sp)
    eT.location.z=mix(2.95,2.1,io(dn)); bT.rotation_euler=(0,0,-sp)
    # car
    dirty=1-u(t,5.75,6.75) if not two else 1-u(t,12.45,13.35); show=t<7.62 or t>=11.12; cx=cyy=hd_=0
    if two: cyy=mix(11,0,out(u(t,11.12,12.12)))
    elif t>6.92: q=u(t,6.92,7.72); q=q*q; cyy=-5.6*q; cx=-1.6*max(0,q-.25)**1.6*2.2; hd_=-.55*io(u(q,.2,1))
    vis(car,show); car.location=(cx,cyy,0); car.rotation_euler=(0,0,hd_)
    for w in WHS: w.rotation_euler=(-(cyy)/.33*-1,0,0)
    shake=(.02*math.sin(t*50) if 2.05<t<3.7 or 5.5<t<6.7 or t>12.4 else 0); cb.location=(shake,0,.03*math.sin(t*9)*(t<1.9)+.05*bump(t,12.12)+.05*bump(t,3.05)); cb.rotation_euler=(-.05*bump(t,12.05,6,18),shake*.6,0); 
    recol(BODY,'#ff5f8f' if not two else '#3fcf63','#97704f',.72*dirty)
    if show:
        for o,sc,r in MB: k=max(0,1-u(1-dirty,r*.6,r*.6+.4)); o.scale=[max(v*k,.001) for v in sc]; o.hide_render=k<.02
        for o,r in FM:
            k=(u(t,5.65+.4*r,5.95+.4*r)*(1-u(t,6.45+.35*r,6.65+.35*r))) if not two else u(t,12.4+.4*r,12.7+.4*r)*(1-u(t,13.1+.35*r,13.3+.35*r)); o.scale=(max(k*(1+.08*math.sin(t*9+r*30)),.001),)*3; o.hide_render=k<.02
    bl=1
    for q in(.9,4.6,8.3,11.7): bl*=1-max(0,1-abs(t-q)/.09)
    cl=1-dirty; sm=keys(t,[(0,-1.1),(2.0,-1.1),(2.2,-.5),(3.7,-1.2),(5.5,-1.0),(5.8,1.0),(6.4,1.4),(11,-1.1),(12.2,-.8),(12.5,1.1),(20,1.5)])
    op=keys(t,[(0,.75),(2.0,.75),(2.1,.15),(2.95,.15),(3.06,1.15),(5.4,.9),(5.55,.12),(6.35,.12),(6.6,1.1),(11,.75),(12.25,.8),(12.4,.12),(13.1,.12),(13.3,1.1),(20,1.1)]); lz=keys(t,[(0,.4),(3,.9),(3.7,.8),(6.6,.2),(11,.2),(20,.5)])
    setface(eC,mC,-1.31,.58,.17,sm,op*bl,.5*math.sin(t*1.7),lz,.22)
    for i,o in enumerate(fly): o.hide_render=not(t<1.9 or 11.3<t<12.3); a=t*(5+i)+i*1.7; o.location=(cx+1.0*math.cos(a),cyy-.8+.5*math.sin(a),1.75+.3*math.sin(a*1.6+i))
    # dust
    for o,ph,s,y,z in dst:
        a=(t*1.5+ph)%1; v=2.1<t<3.85 and t-a/1.5>2.0; o.hide_render=not v; k=.24*math.sin(math.pi*a); o.scale=(max(k,.001),)*3; o.location=(s*(.85+.6*a),y-.5*a-.4,z+.7*a)
    drip.hide_render=not 2.6<t<3.05; drip.scale=(1.2,1.2,1.7); drip.location=(.1,-.75,mix(3.25,1.12,u(t,2.72,3.03)**2))
    # gate
    sq=1-.05*bump(t,0,4,15)-.03*bump(t,4.05)-.03*bump(t,9.85)-.04*bump(t,ON,6,20); gate.scale=(1+(1-sq)*.5,1,sq)
    gs=keys(t,[(0,1.3),(1.9,1.2),(2.2,.6),(2.9,-.9),(3.8,-1.0),(4.3,.8),(5.4,1.2),(5.6,1.6),(8.6,1.6),(8.9,-1.1),(9.6,-.8),(10.0,.9),(11.4,1.0),(12.3,1.6),(20,1.6)])
    go=keys(t,[(0,1),(5.4,1),(5.55,1.1),(6.8,1.1),(7.0,1),(7.55,1),(7.65,.1),(8.5,.1),(8.68,1.25),(9.5,1.2),(9.9,1),(20,1)]); gx=keys(t,[(0,0),(1.9,0),(3.85,0),(4.1,.9),(5.2,.8),(5.5,0),(6.9,0),(7.4,-.7),(7.6,0),(9.5,0),(9.8,-.9),(10.9,-.8),(11.3,0),(20,0)]); gz=keys(t,[(0,-.8),(1.9,-.8),(2.6,-.9),(3.9,-.7),(5.5,-.6),(6.9,-.8),(9.5,-.9),(20,-.8)])
    setface(eG,mG,-.95,3.86,.3,gs,go*bl,gx,gz,.33)
    # parts
    k=snap(t,3.9,.36); vis(tank,t>=3.9); tank.location=TP+Vector((1.4*k,-1.5*k,2*k)); vis(pump,t>=4.1); k=snap(t,4.1,.36); jig=.012*math.sin(t*60)*isOn(t); pump.location=TP+Vector((1.2*k+jig,-1.0*k,.9+2*k)); pump.rotation_euler=(.4*k,.5*k,0)
    for o,P,a,rx in((rel,RP,4.36,q90),(unoH,UP,4.24,q90),(bat,BP,4.48,0)): k=snap(t,a,.34); vis(o,t>=a); o.location=P+Vector((1.3*k,-1.6*k,.9*k)); o.rotation_euler=(rx-.8*k,0,.6*k)
    led.hide_render=t<5.25; g=u(t,4.55,4.95); hose.data.bevel_factor_end=max(g,.001); hose.hide_render=g<.01; g=u(t,4.75,5.2)
    for o in W1: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<.01
    k=snap(t,9.65,.4); vis(sen,t>=9.65); sen.location=SPt+Vector((-.8*k,-1.8*k,1.2*k)); sen.rotation_euler=(0,.5*k,.8*k); g=u(t,10.0,10.55)
    for o in W2: o.data.bevel_factor_end=max(g,.001); o.hide_render=g<.01
    # sound rings across the lane; they come back when the car is there
    for i,o in enumerate(rg):
        v=t>10.6; q=((t-10.6)*1.7+i/5)%1; v=v and (t-10.6)*1.7+i/5>=1 or (v and i/5<=(t-10.6)*1.7); here=t>12.0 and cyy<.5
        d=mix(.25,2.6,q) if not here else .2+.35*(1-abs(2*q-1)); R=.12+.09*min(d,2); o.scale=(R,R,R); o.rotation_euler=(0,0,q90); o.location=(SPt.x+d,SPt.y,SPt.z); o.hide_render=not v or t>13.2 or d>2.45
    # duck
    dv=7.6<=t; vis(duck,dv); mD.hide_render=True; wet=u(t,8.2,8.5)*(1-u(t,11.0,11.2)); wd_=math.sin(t*14); f=0
    if t<8.35: q=u(t,7.6,8.35); dp=(0,mix(1.0,-1.0,q)); f=1
    elif t<11.12: dp=(0,-1.0)
    else: dp=(-1.9,-2.6)
    duck.location=(*dp,.05*abs(wd_)*f+.03+.16*abs(math.sin(t*9))*(t>12.6)); shk=.35*math.sin(t*45)*(u(t,10.8,10.85)*(1-u(t,11.1,11.2))); duck.rotation_euler=(0,.14*wd_*f,shk+(.0 if t<11.12 else .45)); duck.scale=(1.25*(1+.06*wet),1.25*(1+.06*wet),1.25*(1-.12*wet))
    ang=u(t,8.55,8.7)*(1-u(t,11.05,11.15)); hd.rotation_euler=(-.12*wet,.0,.10*math.sin(t*3)); 
    for o,s in zip(bw,(-1,1)): o.hide_render=not(dv and ang>.2); o.rotation_euler=(0,s*-.5,0) if False else (0,-s*.45,0)
    q=max(0,math.sin((t-8.6)*13)) if 8.6<t<9.3 else (.6*abs(math.sin(t*9)) if t>12.6 else 0); bk2.rotation_euler=(.6*q,0,0); bk2.location.z=-.075-.045*q
    dbl=1-max(0,1-abs(((t*.8)%2)-1)/.06); setface(eD,mD,-.17,-.3,.01,0,(.15 if 8.3<t<8.55 else 1-.3*ang)*dbl,0,.9*ang,.062)
    fl=ang*(.5+.4*math.sin(t*20)) if 8.6<t<9.4 else (.6+.4*math.sin(t*18) if t>12.6 else .05)
    for e,s in wg: e.rotation_euler=(0,-s*fl,0)
    setwater(t,cyy if show and abs(cx)<.4 else None,dp if dv else None)
    p=keys(t,[(0,0),(5.6,0),(7,1.0),(9.2,1.42),(20,1.5)]); pud.scale=(max(p,.001),max(p*.8,.001),1); pud.hide_render=p<.02; pud2.scale=(max(p*.55,.001),max(p*.35,.001),1); pud2.hide_render=p<.02
    # camera
    if t<1.88: q=t/1.88; look((-1.1+.4*q,-13.0+1.0*io(q),2.5),(0,0,3.35),50,(0,-1.2,1.5),14)
    elif t<3.82: q=(t-1.88)/1.94; look((.75-.3*q,-10.8+.6*io(q),2.2),(0,-.2,3.05),46,(0,-1.2,1.2),14)
    elif t<ON-.04: q=(t-3.82)/1.56; look((2.7-.3*q,-9.6+.2*q,2.7),(1.15,-1,3.35),46,(1.9,-1.2,2),13)
    elif t<7.62: q=(t-ON+.04)/2.24; look((-1.5+1.4*io(q),-12.6-.4*io(q),2.2),(0,0,3.3),50,(0,-1.2,1.5),14)
    elif t<9.42: q=(t-7.62)/1.8; look((-.5+.6*q,-11.4+.7*q,1.9),(0,0,3.0),50,(0,-1,.8),14)
    elif t<11.12: q=(t-9.42)/1.7; look((1.9-.3*q,-9.0-.2*q,2.2),(-.45,-.8,3.25),48,(-1.3,-1.1,1),12)
    else: q=u(t,11.12,14.2); look((.8-.7*io(q),-12.6-.4*io(q),2.4),(0,0,3.3),50,(0,-1.3,1.4),16)
    KL.location=cam.location+Vector((1.5,-.5,5)); KL.rotation_euler=(Vector((0,0,3))-KL.location).to_track_quat('-Z','Y').to_euler()
    if 4.3<t<ON-.04: L=[('PUMP',TP+Vector((-.1,-.2,.95)),(-1.6,-.1))]
    if 4.62<t<ON-.04: L+=[('RELAY (PIN 8)',RP+Vector((-.3,-.2,0)),(-2.0,.1)),('OWN BATTERY',BP+Vector((-.3,-.3,0)),(-2.0,-.05))]
    if 10.0<t<11.08: L=[('HC-SR04 (TRIG 7, ECHO 6)',SPt+Vector((0,-.1,-.15)),(.6,1.15))]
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
