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
POTM=mat('pot','#14a3b5',.38,coat=.5); SOIL=mat('soil','#9a6b45',.95); WET=mat('wet','#3a2416',.55,coat=.3); LEAF=mat('leaf','#3fae4a',.45,coat=.2); STEM=mat('stem','#3f9a45',.5); PET=mat('pet','#ffc21a',.45,coat=.15); CORE=mat('core','#5b3217',.85)
GL=mat('glass','#dff4fb',.05,coat=1,a=.16); RIMG=mat('rimg','#eefaff',.08,coat=1,a=.55); WAT=mat('water','#35b4ee',.08,coat=1,a=.5); STR=mat('str','#4cc3f7',.08,coat=1,e=.25); TUB=mat('tub','#f4fbff',.15,coat=1,a=.34)
SILL=mat('sill','#f7f1e6',.4,coat=.2); FR=mat('fr','#ffffff',.45); WALL=mat('wal','#f6a98c',.9); CUR=mat('cur','#ffe3a8',.8); CACT=mat('cact','#58b368',.6)
P=Vector((-.75,1.0,0)); SZ=1.5
# pot with a face
pot=empty(None,P)
cyl(.78,1.35,(0,0,.675),POTM,pot,bev=.06,n=72,r2=1.03); cyl(1.14,.34,(0,0,1.45),POTM,pot,bev=.06,n=72); SO=cyl(1.02,.06,(0,0,1.62),SOIL,pot,n=64,bev=.01); wet=cyl(1,.05,(.62,-.12,1.632),WET,pot,n=48,bev=.01)
SZ=1.65
random_=__import__('random'); random_.seed(7)
for i in range(46):
    a=random_.uniform(0,6.28); r=random_.uniform(.15,.95); ball(random_.uniform(.03,.065),(r*math.cos(a),r*math.sin(a),SZ),SOIL,pot)
def surf(x,z): 
    R=.78+.25*z/1.35+.015; return (x,-math.sqrt(R*R-x*x),z)
eyes=[]
for x in(-.33,.33):
    e=empty(pot,surf(x,.86)); e.rotation_euler=(-.18,0,x*1.0); q=ball(.125,(0,0,0),BK,e); q.scale=(.85,.45,1.15); h=ball(.04,(-.035,-.05,.055),FR,e); eyes.append(e)
mouth=wire([surf(-.2+.1*i,.55) for i in range(5)],BK,pot,.028)
for x in(-.56,.56): c=ball(.1,surf(x,.62),mat('ch','#ff8f8f',.7),pot); c.scale=(1,.3,.62); c.rotation_euler=(0,0,x*1.1)
# plant
N=26; stemo=wire([(0,0,SZ+i*.1) for i in range(N)],STEM,pot,.062)
def leafmesh(M,n=12,m=6):
    me=bpy.data.meshes.new('l'); me.from_pydata([(i*.1,j*.1,0) for i in range(n+1) for j in range(m+1)],[],[(i*(m+1)+j,(i+1)*(m+1)+j,(i+1)*(m+1)+j+1,i*(m+1)+j+1) for i in range(n) for j in range(m)])
    o=bpy.data.objects.new('l',me); fin(o,M,pot); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.022; return o
def setleaf(o,p,az,e0,curl,L,W,n=12,m=6):
    p=Vector(p); d=Vector((math.cos(az),math.sin(az),0)); sd=Vector((-math.sin(az),math.cos(az),0)); V=[]; el=e0
    for i in range(n+1):
        s=i/n; wd=W*(math.sin(math.pi*min(1,s**.75))**.85 if 0<s<1 else .04)
        t=d*math.cos(el)+Vector((0,0,math.sin(el))); up=d*-math.sin(el)+Vector((0,0,math.cos(el)))
        for j in range(m+1):
            q=j/m*2-1; v=p+sd*q*wd+up*(abs(q)**1.4*wd*.35); V+=v[:]
        p=p+t*L/n; el+=curl/n
    o.data.vertices.foreach_set('co',V); o.data.update()
LV=[(.16,math.pi*1.08,1.15,.3),(.24,-.35,1.25,.32),(.4,math.pi*.86,1.05,.28),(.5,.3,1.05,.28),(.66,math.pi*1.15,.8,.22),(.74,-.3,.75,.2)]
leaves=[leafmesh(LEAF) for _ in LV]
head=empty(pot); cyl(.33,.14,(0,0,.03),CORE,head,bev=.05); 
for i in range(40):
    a=i*2.39996; r=.31*math.sqrt(i/40); ball(.03,(r*math.cos(a),r*math.sin(a),.1),mat('seed','#8a5324',.8) if i==0 else bpy.data.materials['seed'],head)
pm=bpy.data.meshes.new('p'); V=[];F=[]
for i in range(9):
    s=i/8; w=.125*math.sin(math.pi*(.12+.86*s))**.7
    for q in(-1,-.5,0,.5,1): V.append((.62*s,q*w,.03*abs(q)-.05*s*s))
for i in range(8):
    for j in range(4): F.append((i*5+j,i*5+5+j,i*5+6+j,i*5+1+j))
pm.from_pydata(V,[],F); petals=[]
for r in range(2):
    for i in range(15):
        o=bpy.data.objects.new('p',pm); C.objects.link(o); o.parent=head; petals.append((o,(i+.5*r)*2*math.pi/15,r)); 
        if not pm.materials: pm.materials.append(PET); [setattr(f,'use_smooth',True) for f in pm.polygons]
lost=bpy.data.objects.new('p',pm); C.objects.link(lost)
from mathutils import Matrix
def plant(w,sway,t):
    """w=1 drooping, 0 standing"""
    p=Vector((0,0,SZ-.05)); L=2.75; pts=[p.copy()]; T=[]
    for i in range(N-1):
        s=(i+.5)/(N-1); th=-(w*(2.75*s**1.9))+.10*math.sin(s*3)*(1-w)+sway*s
        d=Vector((math.sin(th),-.16*s*(.4+w),math.cos(th))).normalized(); T.append(d); p=p+d*L/(N-1); pts.append(p.copy())
    for b,q in zip(stemo.data.splines[0].bezier_points,pts): b.co=q
    for o,(s,az,Ln,W) in zip(leaves,LV):
        i=int(s*(N-1)); setleaf(o,pts[i],az,mix(.75,-.35,w)+sway,mix(-.75,-1.25,w),Ln*mix(1,.88,w),W*mix(1,.62,w))
    n=(Vector((0,-1,.28)).normalized()*mix(1,.62,w)+T[-1]*w*.9+Vector((sway*1.2,0,0))).normalized()
    head.matrix_basis=Matrix.Translation(pts[-1]+n*.05)@n.to_track_quat('Z','Y').to_matrix().to_4x4()
    pi=mix(-.12,.85,w)
    for o,a,r in petals: o.matrix_basis=Matrix.Rotation(a,4,'Z')@Matrix.Translation((.27,0,.02-.03*r))@Matrix.Rotation(-(pi+.13*(1-r)+.10*w*math.sin(a*5)),4,'Y')@Matrix.Scale(1.0+.08*r,4)
    recol(LEAF,'#36b04a','#b3a441',w*.85); recol(STEM,'#3f9a45','#a39a4a',w*.8); recol(PET,'#ffc414','#dfa03a',w*.8)
def face(sm,op,lx=0):
    for i,b in enumerate(mouth.data.splines[0].bezier_points):
        x=-.2+.1*i; q=(x/.2)**2; b.co=surf(x*(1+.15*max(0,sm)),.55-.02+.11*sm*(q-.4))
    for e,x in zip(eyes,(-.33,.33)): e.location=surf(x+lx,.86); e.scale=(1,1,max(.08,op))
# electronics
TOP=-.2
UL=Vector((-1.2-.85,-1.55,0)); uno=empty(None,UL)
box(1.45,1.35,.07,(.85,0,TOP+.24),TE,uno,.03)
box(1.05,.11,.17,(.95,.58,TOP+.35),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.35),BK,uno,.012)
for i in range(11): box(.045,.045,.01,(.48+i*.092,.58,TOP+.437),MESH,uno,0)
box(.36,.34,.24,(.24,.28,TOP+.39),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.39),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.32),BK,uno,.012)
text('UNO',.27,(.98,.13,TOP+.285),WH,uno); led=ball(.045,(.62,.32,TOP+.3),LEDON,uno)
usb=wire([(.02,.28,TOP+.39),(-.5,.3,TOP+.4),(-1.2,.0,.06),(-3.4,-.7,.05)],BK,uno,.07); box(.3,.26,.18,(-.02,.28,TOP+.39),BK,uno,.03)
SL=Vector((.28,-.6,SZ)); sen=empty(pot,SL)
SB=mat('sb','#20252d',.4,coat=.4)
box(.44,.05,.55,(0,0,.62),SB,sen,.015)
for x in(-.13,.13): box(.15,.045,.75,(x,0,.05),SB,sen,.015); box(.08,.05,.62,(x,0,.06),GO,sen,.005)
box(.3,.14,.16,(0,-.06,.8),WH,sen,.02); box(.1,.05,.1,(-.08,-.045,.58),SI,sen,.01); box(.08,.05,.08,(.1,-.045,.58),CY,sen,.01)
drv=empty(None,(1.12+.35,-1.5,0))
TOP2=-.08
box(.56,1.15,.07,(-.35,0,TOP2+.12),RE,drv,.02); box(.27,.74,.17,(-.35,0,TOP2+.25),BK,drv,.02); cyl(.035,.01,(-.35,-.3,TOP2+.34),WH,drv,n=16,bev=0)
for i in range(8):
    for s in(-1,1): box(.09,.05,.09,(-.35+s*.17,-.31+i*.088,TOP2+.19),SI,drv,.008)
for y in(-.48,.48): box(.42,.13,.17,(-.35,y,TOP2+.22),GR,drv,.02)
bat=empty(None,(2.42+1.25,-1.5,0))
TOP2=-.02
box(1.02,1.62,.16,(-1.25,0,TOP2+.1),BK,bat,.04)
for i in range(4):
    x=-1.61+i*.24; s=1 if i%2 else -1
    cyl(.115,1.02,(x,-s*.18,TOP2+.27),ORG,bat,'y',.02,32); cyl(.115,.32,(x,s*.5,TOP2+.27),BK,bat,'y',.02,32); cyl(.045,.08,(x,s*.69,TOP2+.27),SI,bat,'y',.01,16)
box(1.02,.06,.36,(-1.25,.8,TOP2+.18),BK,bat,.02); box(1.02,.06,.36,(-1.25,-.8,TOP2+.18),BK,bat,.02)
GP=Vector((1.72,1.0,0)); glass=empty(None,GP)
def shell(r0,r1,z0,z1,M,p,n=72):
    m=bpy.data.meshes.new('g'); V=[];F=[]
    for i in range(n): a=2*math.pi*i/n; V+=[(r0*math.cos(a),r0*math.sin(a),z0),(r1*math.cos(a),r1*math.sin(a),z1)]
    for i in range(n): j=(i+1)%n; F.append((2*i,2*j,2*j+1,2*i+1))
    m.from_pydata(V,[],F); return fin(bpy.data.objects.new('g',m),M,p)
shell(.62,.76,.04,2.0,GL,glass); cyl(.62,.08,(0,0,.04),RIMG,glass,n=72)
bpy.ops.mesh.primitive_torus_add(major_radius=.755,minor_radius=.022,major_segments=72); rg=bpy.context.object; rg.data.materials.append(RIMG); rg.parent=glass; rg.location=(0,0,2.0)
for f in rg.data.polygons: f.use_smooth=True
water=empty(glass,(0,0,.09)); cyl(.605,1.45,(0,0,.725),WAT,water,n=72,bev=.01,r2=.70)
pump=empty(glass,(0,0,.1)); PM=mat('pm','#f0f3f5',.35,coat=.4)
cyl(.27,.5,(0,0,.3),PM,pump,bev=.05); cyl(.29,.12,(0,0,.08),BL,pump,bev=.03); cyl(.09,.24,(0,0,.62),BL,pump,bev=.01,n=24)
Q=[(1.72,1.0,.8),(1.7,1.0,1.7),(1.42,.98,2.65),(.75,.95,2.95),(.12,.9,2.72),(-.1,.89,2.32)]
tube=wire(Q,TUB,None,.085); flow=wire(Q,STR,None,.05)
stream=wire([(-.1,.89,2.34),(-.12,.885,2.1),(-.13,.88,1.85),(-.13,.88,1.62)],STR,None,.05); drops=[ball(.035,(0,0,0),STR) for _ in range(12)]
hx=lambda i:UL.x+.625+i*.061; dx=lambda i:UL.x+.455+i*.058
S0=P+SL
W={'sen':[wire([(S0.x-.08+.08*i,S0.y-.14,S0.z+.8),(.12+.09*i,-.12,2.15+.03*i),(.42+.09*i,-1.0,1.0),(.12+.07*i,-2.05,.42),(hx([4,5,8][i]),UL.y-.58,.17)],m,None,.03) for i,m in enumerate([RE,BK,YE])],
 'drv':[wire([(dx([3,9,10][i]),UL.y+.58,.17),(-.35+.12*i,UL.y+.72-.1*i,.62),(.45,-1.2-.13*i,.42),(.97,-1.38-.12*i,.0-.0+.06)],m,None,.03) for i,m in enumerate([BK,GR,PU])],
 'bat':[wire([(1.96,-1.5+s*.62,.1),(1.72,-2.25+(.2 if s>0 else 0),.3),(1.14+.0*s+(.09 if s>0 else -.09),-2.0,.22),(1.12+(.09 if s>0 else -.09),-1.98,.05)],m,None,.035) for s,m in((1,RE),(-1,BK))],
 'pump':[wire([(1.05+.13*i,-1.0,.05),(1.0+.16*i,-.5,.4),(.98+.1*i,.2,1.7),(1.22+.1*i,.62,2.35),(1.48+.09*i,.8,1.7),(1.62+.09*i,.95,.65)],m,None,.03) for i,m in enumerate([ORG,WH])]}
# window and room
box(30,6.4,.5,(0,.6,-.25),SILL,None,.08); box(30,.5,12,(0,-2.4,-6.6),SILL,None,.05)
SKY=mat('sky','#8fd6ff',1,e=1.0); nt=SKY.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-10; mr.inputs[2].default_value=16
rp.color_ramp.elements[0].color=rgb('#d9f3ff'); rp.color_ramp.elements[1].color=rgb('#4fb4f2'); nt.links.new(tc.outputs['Object'],sx.inputs[0]); nt.links.new(sx.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],nt.nodes['Principled BSDF'].inputs['Emission Color']); nt.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
box(120,.2,60,(0,40,0),SKY,None,0)
CL=mat('cl','#ffffff',1,e=.75); H1=mat('h1','#7ccf6a',1,e=.25); H2=mat('h2','#a5df7e',1,e=.25)
for x,z,s in((-5.5,9,1.3),(6.5,12,1.6)):
    for i in range(4): ball(s*(1-.18*abs(i-1.4)),(x+i*s*.95,34,z+(.4*s if i in(1,2) else 0)),CL)
for x,r,M in((-9,13,H1),(7,15,H2)): o=ball(r,(x,32,-r-.6+2.2),M); o.scale=(1.5,.3,1)
ball(1.7,(-7.5,36,15.5),mat('sun','#ffe27a',1,e=2.5))
for x in(-4.1,.95,6.0): box(.3,.35,14,(x,3.9,7),FR,None,.05)
box(30,.35,.35,(0,3.86,.17),FR,None,.05); box(30,.3,.22,(0,3.87,6.2),FR,None,.05)
box(20,.4,40,(-14.2,4.0,5),WALL,None,0); box(20,.4,40,(16.1,4.0,5),WALL,None,0)
def curtain(x0,x1):
    n=90; m=bpy.data.meshes.new('cu'); V=[];F=[]
    for i in range(n): x=mix(x0,x1,i/(n-1)); y=3.2+.17*math.sin(i*.62); V+=[(x,y,.15),(x,y,16)]
    for i in range(n-1): F.append((2*i,2*i+2,2*i+3,2*i+1))
    m.from_pydata(V,[],F); fin(bpy.data.objects.new('cu',m),CUR)
# small props
cyl(.5,.8,(-3.3,2.3,.4),WH,None,bev=.06,r2=.6); o=ball(.52,(-3.3,2.3,1.25),CACT); o.scale=(1,1,1.4); ball(.22,(-2.85,2.2,1.5),CACT); ball(.12,(-3.3,2.1,2.0),mat('pk','#ff6fa0',.6))
for i,(M,w) in enumerate(((RE,1.9),(CY,1.7),(YE,1.8))): box(w,1.2,.26,(3.9,2.2,.14+.27*i),M,None,.03,(0,0,.08*i))
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
light((-6,-7,9),(0,0,1.5),5,1250,(1,.95,.88)); light((7,-6,6),(0,0,1),7,380,(.85,.95,1))
sl=bpy.data.lights.new('sun','SUN'); sl.energy=3.2; sl.angle=.03; sl.color=(1,.88,.66); so=bpy.data.objects.new('sun',sl); C.objects.link(so); so.rotation_euler=Vector((.62,-.75,-.95)).to_track_quat('-Z','Y').to_euler()
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.86,.94,1,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.55
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
# ---------- timing ----------
u=lambda t,a,b:max(0,min(1,(t-a)/(b-a))); mix=lambda a,b,k:a+(b-a)*k
io=lambda x:x*x*(3-2*x); out=lambda x:1-(1-x)**3; inn=lambda x:x**3
def snap(t,a,d=.42):  # 1 = away, 0 = in place, small overshoot
    k=u(t,a,a+d)-1; return -(k*k*(2.5*k+1.5))
def bump(t,a,d=.35): return math.sin(math.pi*u(t,a,a+d))*(1-u(t,a,a+d))
def vis(o,v):
    for q in [o]+list(o.children_recursive): q.hide_render=not v
curtain(-4.9,-3.6) if False else None
END=13.8; ZOOM=.76
def look(loc,to,lens,f=None,fst=2.8):
    cam.location=loc; d=Vector(to)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens*ZOOM; cam.data.dof.focus_distance=(Vector(f or to)-Vector(loc)).length; cam.data.dof.aperture_fstop=fst/10
def pose(t):
    L=[]
    for o,a in((sen,3.3),(uno,4.25),(glass,6.1),(pump,7.6),(drv,8.95),(bat,9.15)): vis(o,t>=a)
    k=snap(t,3.35,.45); sen.location=SL+Vector((.2*k,-.3*k,2.6*k)); sen.rotation_euler=(-.25,0,.5*k)
    k=max(0,snap(t,4.25,.45)); uno.location=UL+Vector((0,-.4*max(0,k),2.8*k)); k=max(0,k); uno.rotation_euler=(-.3*k,.2*k,0)
    if t>=6.1: k=snap(t,6.12,.55); glass.location=GP+Vector((3.6*k,0,0)); glass.rotation_euler=(0,-.12*bump(t,6.45,.45),0)
    k=snap(t,7.65,.5); pump.location=(0,0,.1+3.4*max(0,k)); pump.rotation_euler=(.2*k,.3*k,k)
    k=snap(t,8.95,.4); drv.location=(1.47,-1.5,2.8*max(0,k)); k=max(0,k); drv.rotation_euler=(0,.3*k,.4*k)
    k=snap(t,9.15,.4); bat.location=(3.67,-1.5,3.0*max(0,k)); k=max(0,k); bat.rotation_euler=(0,-.15*k,0)
    grow=dict(sen=u(t,4.65,5.15),drv=u(t,9.35,9.75),bat=u(t,9.5,9.8),pump=u(t,9.55,9.95))
    for a,ws in W.items():
        for w in ws: w.data.bevel_factor_end=max(grow[a],.001); w.hide_render=grow[a]<=.01
    k=io(u(t,8.2,8.75)); tube.data.bevel_factor_end=max(k,.001); tube.hide_render=k<=.01
    k=io(u(t,10.15,10.7)); flow.data.bevel_factor_end=max(k,.001); flow.hide_render=k<=.01
    on=10.7<=t; s=u(t,10.68,10.85); stream.hide_render=not on; stream.data.bevel_factor_end=max(s,.001)
    for i,b in enumerate(stream.data.splines[0].bezier_points): b.radius=1+.16*math.sin(t*38+i*2.1)-.1*i/3
    for i,o in enumerate(drops):
        q=(t*2.6+i/12)%1; a=i*2.4; o.hide_render=not(t>10.95); r=.32*q; o.location=(-.13+r*math.cos(a),.88+r*math.sin(a)*.8,1.68+.9*q*(1-q)*(.7+.3*(i%3))); o.scale=[1-.5*q]*3
    # pump splash
    if 7.88<t<8.4:
        for i,o in enumerate(drops): q=(t-7.88)/.5; a=i*.524; o.hide_render=False; o.location=(1.72+(.25+.5*q)*math.cos(a),1+(.25+.5*q)*math.sin(a),1.6+3.2*q*(1-q)*(.7+.3*(i%3))-.3*q); o.scale=[1.1-.4*q]*3
    k=out(u(t,10.85,12.6)); wet.hide_render=k<=.01; wr=.12+1.45*k; wet.scale=(max(.01,.36*wr/.36*.0+min(.38,wr)),max(.01,min(.38,wr)),1); recol(SOIL,'#a8784e','#3f2819',io(u(t,11.0,12.5)))
    water.scale=(1,1,mix(1,.72,u(t,10.2,13.8)))
    w=mix(.93,1,io(u(t,0,1.1)))
    if t>11.15:
        q=t-11.15; e=1-math.exp(-2.9*q)*math.cos(3.3*q); w=mix(1,0,1-(1-min(1,q/.25)*e)) if False else 1-e*io(min(1,q/1.15)); 
    w=max(-.06,w); sw=.035*math.sin(t*1.9)+(.05*math.sin((t-11.6)*4.2)*u(t,12.0,12.6) if t>12 else 0)
    if 6.1<t<7.6: sw+=.05*math.sin(t*9)*u(t,6.5,6.8)*(1-u(t,7.2,7.5))
    plant(w,sw,t)
    bl=1-max(0,1-abs(t-1.2)/.09)-max(0,1-abs(t-2.75)/.09)-max(0,1-abs(t-5.7)/.09)-max(0,1-abs(t-12.95)/.09)
    sm=-1 if t<11.3 else mix(-1,1.25,io(u(t,11.4,12.0)))
    lx=.07*io(u(t,6.3,6.6)) if 6<t<10.2 else 0
    face(sm,(mix(.72,1,io(u(t,11.3,11.8))) if not 6.3<t<8 else 1)*bl,lx)
    # "can't tell you": shakes, "can't drink": leans at the glass
    pot.rotation_euler=(0,(.03*math.sin((t-1.95)*13)*(u(t,1.95,2.1)-u(t,2.6,2.95)))+(.10*io(u(t,6.6,6.9))*(1-io(u(t,7.15,7.45)))+.012*math.sin(t*30)*(u(t,6.8,6.9)-u(t,7.1,7.2)))+.03*math.sin((t-11.8)*8.4)*(u(t,11.8,12.1)-u(t,13.0,13.7)),0)
    pot.location=P+Vector((0,0,.16*math.sin(math.pi*u(t,12.15,12.45)))); 
    q=u(t,.35,1.55); lost.hide_render=not(.35<t<3.3); lost.location=(mix(-1.75,-2.2,q)+.22*math.sin(q*9),.35-.5*q,mix(2.35,.05,q)); lost.rotation_euler=(1.6*(1-q)*math.sin(q*8+1),1.1*(1-q)*math.cos(q*7),q*3)
    led.hide_render=not(t>5.15 and (t*2.5)%1<.6)
    if t<1.9: look((-1.2+.25*t,-9.6+.25*t,3.3),(-1.15,.8,1.55),57,(-1,.4,2.0))
    elif t<3.3: q=t-1.9; look((-.2-.1*q,-6.6+.5*q,1.9),(-.95,.9,1.3),46,(-.75,.1,.9))
    elif t<4.25: q=t-3.3; look((1.7-.2*q,-5.4,4.6),(-.55,.5,1.75),48,(-.45,.4,2)); 
    elif t<6.1: q=t-4.25; look((-.1+.22*q,-10.4,6.6),(-.8,-.1,.75),57,(-.8,-.6,.8),3.6)
    elif t<7.6: q=t-6.1; look((.9-.1*q,-10.6+.3*q,2.6),(.4,.8,1.15),49,(.2,.6,1.2),3.2)
    elif t<8.95: q=t-7.6; look((2.5-.35*q,-7.2,4.0),(1.0,.9,1.45),46,(1.5,.8,1.2))
    elif t<10.2: q=t-8.95; look((1.5-.25*q,-9.8,6.6),(.75,-.45,.35),46,(1.0,-1.2,.3),3.6)
    else: q=t-10.2; k=io(u(q,0,2.6)); look((mix(1.3,.35,k),mix(-9.6,-12.2,k),mix(4.6,3.9,k)),(mix(.45,.2,k),.4,mix(1.45,1.65,k)),mix(43,50,k),(-.3,.6,1.8),3.4)
    if 3.8<t<4.25 : L=[('SOIL SENSOR',(S0.x,S0.y-.1,S0.z+.65),(1,1))]
    if 4.75<t<6.1: L=[('ARDUINO UNO',(UL.x+.8,UL.y-.2,.2),(-1,-1)),('SOIL: DRY',(S0.x,S0.y-.1,S0.z+.7),(1,1))][0 if t<5.25 else 1:][:1]
    if 8.1<t<8.95: L=[('PUMP',(1.72,.72,.5),(1,-1))]
    if 9.35<t<10.2: L=[('DRIVER',(1.12,-1.5,.15),(-1,-1)) if t<9.95 else ('OWN BATTERY',(2.3,-1.7,.3),(-1,-1))]
    if 11.9<t: L=[('SOIL: WET',(S0.x,S0.y-.1,S0.z+.7),(1,-1))]
    return L

S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=0; cy.volume_bounces=0; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.sample_clamp_indirect=4
S.render.use_persistent_data=True; S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=.28
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
S.render.resolution_percentage=100
if sys.argv[1]=='proj':
    from bpy_extras.object_utils import world_to_camera_view as wc
    S.render.resolution_x,S.render.resolution_y=1080,1920; R={}
    for f in range(int(END*FPS)):
        L=pose(f/FPS); bpy.context.view_layer.update()
        if L: R[f]=[(n,*(lambda c:(c.x*1080,(1-c.y)*1920))(wc(S,cam,Vector(p))),d) for n,p,d in L]
    json.dump(R,open('labels.json','w'))
else:
    o,Wd,H,sp,a,b,st=sys.argv[1],*map(int,sys.argv[2:8]); S.render.resolution_x,S.render.resolution_y=Wd,H; cy.samples=sp; os.makedirs(o,exist_ok=True)
    fr=[int(v) for v in sys.argv[8].split(',')] if len(sys.argv)>8 else range(a,b,st)
    for f in fr:
        p=f'{o}/{f:04d}.jpg'
        if os.path.exists(p): continue
        pose(f/FPS); S.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
