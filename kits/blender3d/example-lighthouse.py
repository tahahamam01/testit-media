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
RED=mat('red','#e8323f',.35,coat=.5); CRE=mat('cre','#fff3e2',.4,coat=.3); ROCK=mat('rock','#6d6a8f',.9); ROCK2=mat('rock2','#575480',.95); GRASS=mat('grass','#4fb286',.9); WOOD=mat('wood','#c98b52',.7); WOOD2=mat('wood2','#a96f3c',.75); HUL=mat('hul','#ffc02e',.35,coat=.5); FOAM=mat('foam','#bfe9f2',.6); BOXM=mat('boxm','#ff7a3d',.35,coat=.5); OFF=mat('off','#2a2450',.5); DRV=mat('drv','#d3263a',.35,coat=.4)
BAR=[mat(f'bar{i}','#4dffa0',.4) for i in range(4)]; LAMP=mat('lamp','#ffe08a',.3,e=9); STAR=mat('star','#fff6d8',.5,e=2.5); MOON=mat('moon','#fff1c4',.7,e=1.0); SUNM=mat('sunm','#ffc31a',.8,e=1.0); CLD=mat('cld','#ffffff',.9,e=.1); LDR=mat('ldr','#ff9d5c',.4,coat=.6); BR=mat('br','#6b3f24',.5)
bs=lambda M:M.node_tree.nodes['Principled BSDF']
LC=Vector((0,1.2,5.12))   # lamp centre
# sea
def grid():
    m=bpy.data.meshes.new('sea'); m.from_pydata([(-60,-16,0),(60,-16,0),(60,39.8,0),(-60,39.8,0)],[],[(0,1,2,3)]); return bpy.data.objects.new('sea',m)
SEA=mat('sea','#0f3f8f',.16); nt=SEA.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,2.3,1); NZ=nt.nodes.new('ShaderNodeTexNoise'); NZ.noise_dimensions='4D'; NZ.inputs['Scale'].default_value=1.1; NZ.inputs['Detail'].default_value=1.5; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.25
nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],NZ.inputs['Vector']); nt.links.new(NZ.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],bs(SEA).inputs['Normal']); fin(grid(),SEA,smooth=False)
# rocks
def rock(r,loc,sc,M,seed=0,amp=.28):
    m=bpy.data.meshes.new('r'); b=bmesh.new(); bmesh.ops.create_icosphere(b,subdivisions=3,radius=r)
    for v in b.verts: v.co*=1+amp*noise.noise(v.co/r*1.5+Vector((seed*7.3,seed,0)))
    b.to_mesh(m); b.free(); o=bpy.data.objects.new('r',m); o.location=loc; o.scale=sc; return fin(o,M,smooth=False)
rock(2.15,(0,1.5,-.25),(1.05,.85,.5),ROCK,1); rock(.9,(-1.75,1.2,.1),(1,.9,.8),ROCK2,2); rock(.8,(1.75,1.5,.1),(1,.9,.9),ROCK2,3); rock(.5,(1.9,.5,.05),(1,1,.8),ROCK,4)
o=cyl(1.35,.3,(0,1.3,.62),GRASS,None,bev=.12,n=20)
SR=Vector((-.2,-3.5,0)); rock(.42,SR+Vector((0,0,.05)),(1,.9,1.0),ROCK2,6,.35); rock(.24,SR+Vector((.4,.12,0)),(1,1,.9),ROCK,7)
def foam(loc,rx,ry):
    n=70; V=[(0,0,0)]+[(rx*(1+.05*math.sin(5*a)+.04*math.sin(9*a+1))*math.cos(a),ry*(1+.05*math.sin(5*a)+.04*math.sin(7*a))*math.sin(a),0) for a in [2*math.pi*i/n for i in range(n)]]
    m=bpy.data.meshes.new('f'); m.from_pydata(V,[],[(0,i+1,(i+1)%n+1) for i in range(n)]); o=bpy.data.objects.new('f',m); o.location=loc; return fin(o,FOAM,smooth=False)
foams=[foam((0,1.45,.012),2.75,2.1),foam(SR+Vector((.12,.03,.012)),.78,.55)]
# tower
T0,T1=.72,4.2; rad=lambda z:mix(.92,.6,(z-T0)/(T1-T0))
for i in range(5):
    a=T0+(T1-T0)*i/5; b=a+(T1-T0)/5; cyl(rad(a),b-a,(0,1.2,(a+b)/2),RED if i%2 else CRE,None,bev=.012,n=64,r2=rad(b))
cyl(.95,.14,(0,1.2,T0+.03),CRE,bev=.03,n=64)
cyl(.86,.13,(0,1.2,4.26),RED,bev=.03,n=64)
for i in range(16):
    a=2*math.pi*(i+.5)/16; cyl(.016,.3,(.8*math.cos(a),1.2+.8*math.sin(a),4.45),WH,n=10,bev=0)
q=2*math.pi/40; wire([(.8*math.cos(q*i),1.2+.8*math.sin(q*i),4.6) for i in range(41)],WH,None,.02)
BARS=[]
for i in range(6):
    a=2*math.pi*(i+.0)/6; BARS.append((.56*math.cos(a),.56*math.sin(a),-.61))
cyl(.6,.08,(0,1.2,4.35),CRE,n=48)
# door hole for the cables
DH=Vector((0,.3,1.12)); cyl(.19,.12,(0,.33,1.1),BK,None,'y',.02); cyl(.25,.09,(0,.36,1.1),RED,None,'y',.03)
# roof with lamp, hood, motor
roof=empty(None,(0,1.2,5.53)); cyl(.7,.1,(0,0,0),RED,roof,n=48); cyl(.66,.5,(0,0,.3),RED,roof,bev=.03,n=48,r2=.12); ball(.12,(0,0,.62),YE,roof); [cyl(.028,1.22,q,RED,roof,n=12,bev=0) for q in BARS]; cyl(.03,.3,(0,0,-.17),SI,roof,n=16)
bulb=ball(.13,(0,0,-.41),LAMP,roof); bulb.scale=(1,1,1.15); bulb.visible_shadow=False
hood=empty(None,LC)
def shell(r,h,a0,a1,M,p):
    n=40; V=[];F=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n
        for rr in(r,r-.03):
            for z in(-h/2,h/2): V.append((rr*math.cos(a),rr*math.sin(a),z))
    for i in range(n):
        k=4*i; F+=[(k,k+4,k+5,k+1),(k+2,k+3,k+7,k+6),(k+1,k+5,k+7,k+3),(k,k+2,k+6,k+4)]
    F+=[(0,1,3,2),(4*n,4*n+2,4*n+3,4*n+1)]; m=bpy.data.meshes.new('sh'); m.from_pydata(V,[],F); return fin(bpy.data.objects.new('sh',m),M,p)
shell(.3,.5,RADA:=math.radians(62),2*math.pi-RADA,SI,hood); cyl(.3,.04,(0,0,-.26),SI,hood,n=40,bev=.01)
stand=cyl(.05,.5,(0,1.2,4.61),MESH,n=16)
mot=empty(None,(0,1.2,4.56)); cyl(.21,.3,(0,0,-.0),YE,mot,bev=.03); cyl(.215,.07,(0,0,-.07),SI,mot,bev=.01); cyl(.1,.05,(0,0,.17),SI,mot); cyl(.035,.16,(0,0,.24),SI,mot,n=16); 
for x,M in((-.06,RE),(.06,BK)): wire([(x,-.2,-.08),(x*1.5,-.33,-.1),(x*1.5,-.36,-.22)],M,mot,.018)
# beam
def beam():
    n=48; V=[];F=[]; L=11
    for i in range(n):
        a=2*math.pi*i/n; c,s=math.cos(a),math.sin(a); V+=[(.2,.17*c,.17*s),(L,1.35*c,1.35*s)]
    for i in range(n): j=(i+1)%n; F.append((2*i,2*j,2*j+1,2*i+1))
    m=bpy.data.meshes.new('bm'); m.from_pydata(V,[],F); o=bpy.data.objects.new('bm',m)
    M=bpy.data.materials.new('beam'); M.use_nodes=True; nt=M.node_tree; nt.nodes.clear(); N=nt.nodes.new
    out=N('ShaderNodeOutputMaterial'); ad=N('ShaderNodeAddShader'); tr=N('ShaderNodeBsdfTransparent'); em=N('ShaderNodeEmission'); em.inputs[0].default_value=rgb('#ffdf86')
    tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.2; mr.inputs[2].default_value=8; mr.inputs[3].default_value=1; mr.inputs[4].default_value=0
    pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.7; lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; iv=N('ShaderNodeMath'); iv.operation='SUBTRACT'; iv.inputs[0].default_value=1
    m1=N('ShaderNodeMath'); m1.operation='MULTIPLY'; m2=N('ShaderNodeMath'); m2.operation='MULTIPLY'; m2.inputs[1].default_value=1; m2.name='gain'
    l=nt.links.new; l(tc.outputs['Object'],sx.inputs[0]); l(sx.outputs[0],mr.inputs[0]); l(mr.outputs[0],pw.inputs[0]); l(lw.outputs['Facing'],iv.inputs[1]); l(pw.outputs[0],m1.inputs[0]); l(iv.outputs[0],m1.inputs[1]); l(m1.outputs[0],m2.inputs[0]); l(m2.outputs[0],em.inputs[1]); l(tr.outputs[0],ad.inputs[0]); l(em.outputs[0],ad.inputs[1]); l(ad.outputs[0],out.inputs[0])
    fin(o,M); o.visible_shadow=False; o.visible_diffuse=False; return o,m2.inputs[1]
bm,GAIN=beam(); bm.location=LC; bm.rotation_mode='ZYX'
# face of the lighthouse
def face(p,xs,y,z,r,mz,mw,th):
    E=[]
    for x in xs:
        e=empty(p,(x,y,z)); q=ball(r,(0,0,0),WH,e); q.scale=(.9,.42,1.15); q=ball(r*.6,(0,-r*.32,0),BK,e); q.scale=(.9,.5,1.1); E.append((e,q))
    return E,wire([(-mw+mw/2*i,y,mz) for i in range(5)],BK,p,th)
zf=3.18; eL,mL=face(None,(-.25,.25),1.2-rad(zf)+.0,zf,.17,2.78,.17,.032)
def setface(E,m,y,mz,mw,sm,op,lx,lz,r):
    for i,b in enumerate(m.data.splines[0].bezier_points): x=-mw+mw/2*i; b.co=(x*(1+.12*max(0,sm)),y,mz+mw*.55*sm*((x/mw)**2-.5))
    for e,q in E: e.scale=(1,1,max(.08,op)); q.location=(lx*r*.38,-r*.32,lz*r*.4)
# deck
DZ=.66
for i in range(11): box(.375,1.62,.09,(-1.95+i*.39,-1.0,DZ-.05),WOOD if i%2 else WOOD2,None,.02)
for x in(-1.95,0,1.95): cyl(.09,1.2,(x,-1.65,.05),WOOD2,n=20)
box(4.2,.1,.12,(0,-1.7,DZ-.14),WOOD2,None,.02)
# uno
UL=Vector((-1.72,-.98,DZ)); uno=empty(None,UL); 
def mkuno(uno,TOP=-.24):
    box(1.45,1.35,.07,(.85,0,TOP+.27),TE,uno,.03)
    box(1.05,.11,.17,(.95,.58,TOP+.38),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.38),BK,uno,.012)
    box(.36,.34,.24,(.24,.28,TOP+.42),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.42),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.35),BK,uno,.012)
    text('UNO',.27,(.98,.13,TOP+.312),WH,uno)
mkuno(uno); led=ball(.045,(.62,.32,.09),LEDON,uno)
hx=lambda i:UL.x+.625+i*.061; dx=lambda i:UL.x+.455+i*.058; HZ=DZ+.22; FY=UL.y-.58; BY=UL.y+.58
# driver
DL=Vector((.5,-.98,DZ)); drv=empty(None,DL); box(.95,.95,.07,(0,0,.04),DRV,drv,.03); box(.34,.5,.13,(0,-.02,.13),BK,drv,.015)
for i in range(7):
    for x in(-.2,.2): box(.06,.035,.05,(x,-.23+i*.07,.1),SI,drv,0)
box(.5,.16,.17,(0,.36,.15),BL,drv,.015); box(.5,.16,.17,(0,-.38,.15),BL,drv,.015); box(.1,.42,.15,(-.39,0,.14),BK,drv,.01)
# battery with bars
BP=Vector((1.55,-1.02,DZ)); bat=empty(None,BP); box(.82,.62,.82,(0,0,.42),BOXM,bat,.08); cyl(.075,.1,(-.2,0,.86),RE,bat); cyl(.075,.1,(.2,0,.86),BK,bat)
box(.68,.04,.36,(0,-.305,.45),OFF,bat,.03)
for i in range(4): box(.13,.03,.25,(-.237+.158*i,-.325,.45),BAR[i],bat,.015)
# sensor on a post, front left of the deck
SP=Vector((-1.35,-2.12,DZ)); 
box(1.0,.7,.09,(-1.35,-2.05,DZ-.05),WOOD,None,.02); cyl(.08,1.2,(-1.35,-2.3,.05),WOOD2,n=20)
sen=empty(None,SP); SB=mat('sb','#14181f',.4,coat=.4); box(.62,.42,.06,(0,0,.04),SB,sen,.02); cyl(.17,.12,(-.1,0,.13),LDR,sen,n=40,bev=.02)
wire([(-.2,.08,.195),(0,.08,.195),(.01,.03,.195),(-.21,.01,.195),(-.21,-.05,.195),(0,-.08,.195)],RE,sen,.013)
cyl(.035,.2,(.2,0,.1),mat('res','#e3c79a',.5),sen,'y',.01,20)
# wires
def W(pts,M,r=.026): return wire(pts,M,None,r)
def P(*a): return [Vector(p) for p in a]
bt=lambda s:BP+Vector((s*.2,0,.9))
hole=lambda i:DH+Vector((-.09+.036*i,-.02,.0+.03*math.sin(i*2)))
w0=[W(P(bt(-1),bt(-1)+Vector((-.25,.25,.25)),(.5,-.3,1.0),hole(1)),RE),W(P(bt(1),bt(1)+Vector((-.25,.4,.3)),(.65,-.2,1.15),hole(4)),BK)]
wM=[W(P(DL+Vector((x,.36,.22)),DL+Vector((x*.8,.55,.42)),hole(4+i)),m) for i,(x,m) in enumerate(((-.1,RE),(.1,BK)))]
wLp=[W(P((dx(4),BY,HZ),(dx(4)+.1,BY+.12,HZ+.25),hole(1)),YE),W(P((dx(2),BY,HZ),(dx(2)+.1,BY+.2,HZ+.35),hole(0)),MESH)]
wD=[W(P((dx(12+i),BY,HZ),(dx(14+i)+.05,BY+.05,HZ+.22-.04*i),(DL.x-.5,DL.y+.3-.12*i,DZ+.42),(DL.x-.39,DL.y+.12-.12*i,DZ+.21)),m) for i,m in enumerate((GR,WH,PU))]
wD.append(W(P((hx(5),FY,HZ),(hx(5)+.1,FY-.22,DZ+.18),(DL.x-.35,DL.y-.6,DZ+.1),(DL.x-.12,DL.y-.38,DZ+.22)),BK))
wB=[W(P(bt(-1),bt(-1)+Vector((-.2,-.05,.22)),(DL.x+.42,DL.y-.4,DZ+.5),(DL.x+.12,DL.y-.38,DZ+.22)),RE),W(P(bt(1),bt(1)+Vector((-.2,-.28,.2)),(DL.x+.5,DL.y-.62,DZ+.4),(DL.x-.02,DL.y-.38,DZ+.22)),BK),W(P(bt(-1),bt(-1)+Vector((-.3,.15,.3)),(DL.x+.1,DL.y-.1,DZ+.55),(hx(8),FY-.2,DZ+.4),(hx(7),FY,HZ)),ORG)]
sv=lambda i:SP+Vector((-.1+.1*i,.17,.07))
wS=[W(P(sv(0),sv(0)+Vector((0,.12,.2)),(hx(4)-.12,FY-.25,DZ+.22),(hx(4),FY,HZ)),RE),W(P(sv(1),sv(1)+Vector((.03,.12,.16)),(hx(6)+.02,FY-.25,DZ+.2),(hx(6),FY,HZ)),BK),W(P(sv(2),sv(2)+Vector((.1,.12,.14)),(hx(10),FY-.25,DZ+.2),(hx(10),FY,HZ)),GR)]
def grow(ws,g):
    for w in ws: w.data.bevel_factor_end=max(g,.001); w.hide_render=g<=.01
# ship (nose = +x)
ship=empty(); 
def hull(z0,z1,s0,s1,M):
    pr=[(-.72,-.3),(-.6,-.36),(.1,-.36),(.45,-.25),(.8,0),(.45,.25),(.1,.36),(-.6,.36),(-.72,.3)]; n=len(pr)
    V=[(x*s0,y*s0,z0) for x,y in pr]+[(x*s1,y*s1,z1+.12*max(0,x)**2) for x,y in pr]
    m=bpy.data.meshes.new('h'); m.from_pydata(V,[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]); return fin(bpy.data.objects.new('h',m),M,ship,.03)
hull(-.15,.12,.78,.93,RED); hull(.12,.4,.93,1.05,HUL); hull(.4,.44,.98,.98,WOOD)
box(.72,.5,.5,(-.12,0,.68),CRE,ship,.06); box(.84,.6,.08,(-.12,0,.96),RED,ship,.03); cyl(.11,.32,(-.3,0,1.12),HUL,ship,bev=.02); cyl(.115,.09,(-.3,0,1.24),BK,ship,bev=.01)
eS,mS=face(ship,(-.27,.03),-.255,.77,.105,.565,.09,.02)
# sky
SKY=mat('sky','#000000',1,e=1.0); nt=SKY.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-30; mr.inputs[2].default_value=-6; rp.color_ramp.elements.new(.4)
nt.links.new(tc.outputs['Object'],sx.inputs[0]); nt.links.new(sx.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],bs(SKY).inputs['Emission Color'])
NIGHT=['#ff8f7a','#8a4fa8','#2b2a72']; DAY=['#fff0c9','#8fdcf2','#35a9e6']
box(160,.2,60,(0,40,30),SKY,None,0)
stars=[]; random.seed(4)
for i in range(60): stars.append(ball(random.choice((.05,.07,.1)),(random.uniform(-13,13),38,random.uniform(8,28)),STAR))
moon=ball(1.35,(-6.2,37,15),MOON); sun=ball(1.7,(6,37,-3),SUNM)
clouds=[]
for x,z,s in((-6.5,9,1),(7,6.5,.9),(-3,19.5,.8)):
    g=empty(None,(x,36,z)); g.scale=(s,s,s); clouds.append(g)
    for a,b,r in((-1.4,0,.8),(-.4,.35,1.15),(.8,.15,.95),(1.7,-.05,.6)): q=ball(r,(a,0,b),CLD,g); q.scale=(1,.6,.8)
for x,y,r,s in((-13,34,4,.5),(-7,36,3,.45),(12,35,5,.5)): o=rock(r,(x,y,-.3),(1.5,.6,s),ROCK2,int(r*3))
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return l
K1=light((-6,-9,9),(0,0,2),5,900); K2=light((7,-7,5),(0,0,1.5),7,300)
sl=bpy.data.lights.new('sun','SUN'); sl.angle=.05; so=bpy.data.objects.new('sun',sl); C.objects.link(so); so.rotation_euler=(-Vector((-.55,-.75,.9))).to_track_quat('-Z','Y').to_euler()
sp=bpy.data.lights.new('sp','SPOT'); sp.spot_size=math.radians(64); sp.spot_blend=.8; sp.color=(1,.82,.45); sp.shadow_soft_size=.1; spo=bpy.data.objects.new('sp',sp); C.objects.link(spo)
gl=bpy.data.lights.new('gl','POINT'); gl.color=(1,.8,.45); gl.shadow_soft_size=.15; glo=bpy.data.objects.new('gl',gl); C.objects.link(glo); glo.location=LC
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; WB=wd.node_tree.nodes['Background']
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
io=lambda x:x*x*(3-2*x); out=lambda x:1-(1-x)**3
def snap(t,a,d=.42):
    k=u(t,a,a+d)-1; return -(k*k*(2.5*k+1.5))
def vis(o,v):
    for q in [o]+list(o.children_recursive): q.hide_render=not v
END=14.6; ZOOM=.76
def look(loc,to,lens,f=None,fst=5):
    cam.location=loc; d=Vector(to)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens*ZOOM; cam.data.dof.focus_distance=(Vector(f or to)-Vector(loc)).length; cam.data.dof.aperture_fstop=fst/10
def keys(t,K):
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b: return mix(x,y,io(u(t,a,b)))
    return K[-1][1]
day=lambda t:keys(t,[(0,0),(7.5,0),(8.5,1),(11.9,1),(12.7,0)])
A0=lambda t:int(80+750*day(t)+4*math.sin(t*9))
on=lambda t: 1.0 if t<10.5 else (0.0 if day(t)>.3 else 1.0)
spd=lambda t: (keys(t,[(5.7,0),(6.3,1),(20,1)]) if t<10.5 else keys(t,[(10.5,1),(10.9,0),(12.35,0),(12.75,1)]))
ANG=[-.10]
for i in range(1200): ANG.append(ANG[-1]-spd(i/60)*3.3/60)
ang=lambda t:ANG[max(0,min(1199,int(round(t*60))))]
def cat(t,K):   # catmull-rom through (time,x,y)
    for i in range(len(K)-1):
        if t<K[i+1][0] or i==len(K)-2:
            k=u(t,K[i][0],K[i+1][0]); p=[Vector(K[max(0,min(len(K)-1,j))][1:]) for j in(i-1,i,i+1,i+2)]
            return .5*((2*p[1])+(p[2]-p[0])*k+(2*p[0]-5*p[1]+4*p[2]-p[3])*k*k+(3*p[1]-p[0]-3*p[2]+p[3])*k**3)
def shipP(t):
    if t<2.75: k=u(t,0,2.75); return Vector((mix(-2.0,-1.32,k**1.5),-3.6)),0
    if t<11.05: k=1-(1-u(t,2.75,3.5))**2; return Vector((-1.32-.38*k,-3.6+.03*math.sin(t))),0
    K=[(12.2,-1.75,-3.55),(12.75,-1.4,-3.95),(13.25,-.75,-4.45),(13.75,.35,-4.4),(14.3,1.25,-3.75),(15,1.35,-3.65)]
    a,b=cat(max(t,12.2),K),cat(max(t,12.2)+.06,K); return a,max(-.5,min(.5,.8*math.atan2((b-a).y,max(.02,(b-a).x))*u(14.45,t,t+.4)))
def pose(t):
    L=[]; d=day(t); lit=on(t); a=ang(t)
    NZ.inputs['W'].default_value=t*.42; mp.inputs['Location'].default_value=(t*.12,0,0)
    for e,n,y in zip(rp.color_ramp.elements,NIGHT,DAY): A,B=rgb(n),rgb(y); e.color=[mix(A[i],B[i],d) for i in range(4)]
    recol(SEA,'#123a86','#1597c4',d)
    K1.energy=mix(760,650,d); K1.color=[mix(p,q,d) for p,q in zip((.62,.68,1),(1,.95,.88))]; K2.energy=mix(420,260,d); K2.color=[mix(p,q,d) for p,q in zip((1,.55,.6),(.9,.96,1))]; sl.energy=2.6*d; sl.color=(1,.93,.8)
    WB.inputs[0].default_value=[mix(p,q,d) for p,q in zip((.42,.38,.85,1),(.8,.93,1,1))]; WB.inputs[1].default_value=mix(.4,.6,d)
    for i,s in enumerate(stars): s.hide_render=d>.55; s.scale=[(1-d)*(1+.3*math.sin(t*4+i*2))]*3
    moon.location.z=15+12*d; moon.hide_render=d>.95; sun.location.z=mix(-3,12.5,d); sun.hide_render=d<.02
    recol(CLD,'#a878c8','#ffffff',d); bs(CLD).inputs['Emission Strength'].default_value=mix(.02,.3,d)
    for i,c in enumerate(clouds): c.location.x=(-6.5,7,-3)[i]+t*.12
    for i,f in enumerate(foams): f.scale=[1+.025*math.sin(t*2.2+i)]*2+[1]
    # lamp
    bs(LAMP).inputs['Emission Strength'].default_value=mix(.15,9,lit); az=Vector((math.cos(a),math.sin(a),0)); 
    toC=az.dot((cam.location-LC).to_2d().to_3d().normalized()) if t>0 else 0
    hood.rotation_euler=(0,0,a); bm.rotation_euler=(0,math.radians(7),a); bm.hide_render=not lit
    spo.location=LC+az*.35; spo.rotation_euler=(az+Vector((0,0,-.62))).to_track_quat('-Z','Y').to_euler(); sp.energy=lit*mix(1900,250,d); gl.energy=lit*mix(28,8,d)
    # roof hop, motor
    vis(mot,t>=4.35); stand.hide_render=t>=4.45
    hop=.62*math.sin(math.pi*u(t,4.3,4.85)); roof.location.z=5.53+hop; hood.location.z=LC.z+hop*.8; bm.location.z=LC.z+hop*.8; roof.rotation_euler=(.12*math.sin(math.pi*2*u(t,4.3,4.85)),0,0)
    k=max(0,snap(t,4.38,.42)); mot.location=(0,1.2-2.6*k,4.56+.75*k); mot.rotation_euler=(.9*k,0,.6*k)
    # deck parts
    vis(uno,t>=5.3); vis(drv,t>=5.5); vis(sen,t>=9.95)
    k=max(0,snap(t,5.3,.36)); uno.location=UL+Vector((0,-.3*k,2.4*k)); uno.rotation_euler=(-.3*k,.3*k,0)
    k=max(0,snap(t,5.5,.36)); drv.location=DL+Vector((0,-.3*k,2.4*k)); drv.rotation_euler=(-.3*k,-.3*k,0)
    k=max(0,snap(t,9.95,.42)); sen.location=SP+Vector((-.3*k,-.4*k,2.2*k)); sen.rotation_euler=(.4*k,0,.7*k)
    grow(w0,1 if t<5.3 else 0); g=u(t,5.8,6.1); grow(wM,g); grow(wLp,g); grow(wD,g); grow(wB,g); grow(wS,u(t,10.3,10.65)); led.hide_render=not(t>5.95)
    c=keys(t,[(0,1),(7.9,1),(9.75,.27),(20,.27)])
    for i,b in enumerate(BAR):
        v=u(c*4,i+.02,i+.3); low=c<.3; q=bs(b); col=rgb('#ff5a4a' if low else '#4dffa0'); q.inputs['Emission Color'].default_value=col; q.inputs['Emission Strength'].default_value=2.0*v*((.45+.55*((t*2)%1<.6)) if low and t<11 else 1); q.inputs['Base Color'].default_value=[mix(rgb('#2a2450')[j],col[j],v) for j in range(4)]
    # ship
    p,h=shipP(t); hit=max(0,1-u(t,2.75,3.7))*(t>=2.75); ship.location=(p.x,p.y,.05+.035*math.sin(t*2.6)); ship.rotation_euler=(.05*math.sin(t*2.1),-.05*math.sin(t*2.6+1)+.22*hit*math.cos((t-2.75)*13),h-.25*u(t,2.75,3.6)*(t<11.1))
    bl=1
    for q in(1.2,3.9,6.9,8.6,11.6,13.6): bl*=1-max(0,1-abs(t-q)/.09)
    sm=keys(t,[(0,-.3),(2.7,-.3),(2.85,-1.2),(6.2,-1),(6.7,1.1),(20,1.2)]); dz=1 if 2.75<t<4.2 else 0
    setface(eS,mS,-.262,.565,.09,sm,bl*(1.1 if t<7 else 1),.9 if not dz else math.cos(t*12),(.0 if not dz else math.sin(t*12)),.105)
    sm=keys(t,[(0,.9),(2.0,.9),(2.8,-1.1),(6.0,-1.1),(6.5,1.2),(7.9,1.2),(8.7,-1),(10.4,-1),(11.2,1),(20,1.3)]); op=keys(t,[(0,1),(8.0,1),(8.9,.5),(10.6,.5),(11.1,.12),(12.3,.12),(12.5,1.1)])
    lx=max(-1,min(1,(p.x-0)/1.6)); setface(eL,mL,1.2-rad(2.78)-.005,2.78,.17,sm,op*(bl if t<11 or t>12.5 else 1),lx if t<8 or t>12.4 else .75,-.7 if t<8 or t>12.4 else -.8,.17)
    # cameras
    if t<1.98: look((-.45+.12*t,-13.3+.22*t,4.5),(0,.3,2.75),54,(0,.2,3))
    elif t<4.28: q=t-2; look((-1.0+.12*q,-11.6+.12*q,4.1),(-.3,.1,2.65),54,(-.3,-1.5,2))
    elif 0: look((-.45+.12*t,-13.3+.14*t,4.5),(0,.3,2.75),54,(0,.2,3))
    elif t<5.25: q=t-4.3; look((-1.25+.25*q,-4.6,6.0),(.05,1.2,5.0),52,(0,.9,4.8),7)
    elif t<6.2: q=t-5.25; look((-.35+.15*q,-7.4,4.3),(-.12,-.6,1.25),54,(0,-1.1,.8),7)
    elif t<9.9: q=t-6.2; look((.5-.1*q,-13.2+.1*q,4.4),(0,.3,2.75),54,(0,.2,3))
    elif t<11.05: q=t-9.9; look((-1.0+.2*q,-7.0+.1*q,3.9),(-.3,-1.1,1.1),57,(-.9,-1.8,.8),7)
    else: q=t-11.05; look((-.3+.12*q,-12.9-.1*q,4.5),(0,.3,2.75),54,(0,.2,3))
    f=(Vector((cam.location.x,cam.location.y,0))-Vector((0,1.2,0))).normalized().dot(az); GAIN.default_value=lit*mix(1.5,.55,d)*(1-.75*u(f,.6,1))
    if 4.55<t<5.25: L=[('MOTOR',(.0,1.0,4.56),(-1,-1))]
    if 5.5<t<6.2: L=[('ARDUINO UNO',(UL.x+.9,UL.y,DZ+.15),(-1,-1.2)),('MOTOR DRIVER',(DL.x,DL.y,DZ+.2),(1,-1.2))]
    if 10.3<t<11.05: L=[(f'A0: {A0(t)}',(SP.x-.1,SP.y,DZ+.2),(-.4,-1.1))]
    if 11.1<t<14.6: L=[(f'A0: {A0(t)} = '+('lamp off' if not lit else 'lamp on'),(SP.x-.1,SP.y,DZ+.2),(0,2.1))]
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
