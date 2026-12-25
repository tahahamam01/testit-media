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
import numpy as np
NAVY=mat('navy','#2747d9',.28,coat=.7); DECK=mat('deck','#fbf6ea',.4,coat=.3); TUB=mat('tub','#ffffff',.16,coat=.8); FOAM=mat('foam','#ffffff',.5); DUCK=mat('duck','#ffc917',.3,coat=.6); BEAK=mat('beak','#ff6f1f',.35,coat=.4); CELL=mat('cell','#27b36a',.3,coat=.6); GLASS=mat('disc','#ffffff',.3,a=.2); AIR=mat('air','#ffffff',.5,e=1.6,a=.8); DRV=mat('drv','#d8323c',.4,coat=.4); BR=mat('br','#6b3f24',.5)
WAT=mat('wat','#1fc3dc',.07,coat=.6,a=.8)
TILE=mat('tile','#ff9fb2',.22,coat=.5); nt=TILE.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); ad=nt.nodes.new('ShaderNodeMath'); cb=nt.nodes.new('ShaderNodeCombineXYZ'); bk=nt.nodes.new('ShaderNodeTexBrick')
bk.offset=0; bk.inputs['Color1'].default_value=rgb('#ff9db1'); bk.inputs['Color2'].default_value=rgb('#ffadbd'); bk.inputs['Mortar'].default_value=rgb('#fff0f0'); bk.inputs['Scale'].default_value=1; bk.inputs['Mortar Size'].default_value=.035; bk.inputs['Brick Width'].default_value=1.5; bk.inputs['Row Height'].default_value=1.5
nt.links.new(tc.outputs['Object'],sx.inputs[0]); nt.links.new(sx.outputs[0],ad.inputs[0]); nt.links.new(sx.outputs[1],ad.inputs[1]); nt.links.new(ad.outputs[0],cb.inputs[0]); nt.links.new(sx.outputs[2],cb.inputs[1]); nt.links.new(cb.outputs[0],bk.inputs[0]); nt.links.new(bk.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color'])
# ---- boat (nose +x, up z, waterline z=0)
SC=.8; Z=.55; boat=empty(); boat.scale=(SC,)*3
def outl(k,front,z,n=72,x0=0):
    P=[]
    for i in range(n):
        a=2*math.pi*i/n; c,s=math.cos(a),math.sin(a); f=c>0; p=2.3 if f else 7; L=front if f else 2.55*k
        P.append((L*math.copysign(abs(c)**(2/p),c),1.12*k*math.copysign(abs(s)**(2/p),s),z))
    return P
def loft(R,M,p,cap=(1,1)):
    n=len(R[0]); V=[q for r in R for q in r]; F=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(R)-1) for i in range(n)]
    if cap[0]: F.append(list(range(n))[::-1])
    if cap[1]: F.append([(len(R)-1)*n+i for i in range(n)])
    m=bpy.data.meshes.new('l'); m.from_pydata(V,[],F); return fin(bpy.data.objects.new('l',m),M,p,0)
loft([outl(.8,1.6,-.35),outl(.93,2.1,-.1),outl(1,2.42,.3),outl(1,2.45,.5)],NAVY,boat)
o=loft([outl(.95,2.36,.4),outl(.95,2.36,Z)],DECK,boat)
for f in o.data.polygons: f.use_smooth=False
w=wire(outl(1.01,2.47,.5),ORG,boat,.075); w.data.splines[0].use_cyclic_u=True
eyes=[]
for y in(-.4,.4):
    e=empty(boat,(1.92,y,Z+.24)); ball(.31,(0,0,0),WH,e); q=ball(.17,(.2,0,.04),BK,e); eyes.append((e,q)); ball(.05,(.35,-.05,.12),WH,e)
ms=[]
def bow(a,z,r=1.03):
    c,s=math.cos(a),math.sin(a); return (2.42*r*abs(c)**(2/2.3),1.12*r*math.copysign(abs(s)**(2/2.3),s),z)
mouth=wire([bow(-.36+.18*i,.25) for i in range(5)],BK,boat,.035)
# fan
fan=empty(boat); box(.5,.6,.1,(-1.5,0,Z+.05),SI,fan,.02); box(.16,.2,1.0,(-1.5,0,Z+.5),WH,fan,.03)
FZ=1.68; cyl(.23,.55,(-1.5,0,FZ),SI,fan,'x',.03); cyl(.235,.12,(-1.3,0,FZ),BK,fan,'x',.02)
FX=-1.92; g=wire([(FX,.98*math.cos(i*math.pi/12),FZ+.98*math.sin(i*math.pi/12)) for i in range(24)],ORG,fan,.06); g.data.splines[0].use_cyclic_u=True
for a in(-2.1,-1.04): wire([(-1.5,.2*math.cos(a),Z+.1),(-1.75,.7*math.cos(a),FZ-.8),(FX,.98*math.cos(a),FZ+.98*math.sin(a))],ORG,fan,.035)
prop=empty(fan,(FX,0,FZ)); cyl(.13,.16,(0,0,0),YE,prop,'x',.04)
for i in range(3):
    h=empty(prop); h.rotation_euler=(i*2*math.pi/3,0,0); b=box(.04,.27,.76,(0,0,.46),YE,h,.018); b.rotation_euler=(0,0,.5)
disc=cyl(.88,.02,(FX,0,FZ),GLASS,fan,'x',0); disc.visible_shadow=False
# driver
drv=empty(boat,(-.86,0,Z)); box(.6,.95,.06,(0,0,.08),DRV,drv,.02); box(.24,.42,.34,(.02,0,.27),BK,drv,.02)
for i in range(4): box(.02,.4,.3,(-.07+.06*i,0,.31),MESH,drv,.005)
for y in(-.36,.36): box(.4,.16,.16,(0,y,.18),BL,drv,.015)
# uno
TOP=-.2; UL=Vector((-.5,0,Z)); uno=empty(boat,UL)
box(1.45,1.35,.07,(.85,0,TOP+.24),TE,uno,.03)
box(1.05,.11,.17,(.95,.58,TOP+.35),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.35),BK,uno,.012)
for i in range(11): box(.045,.045,.01,(.48+i*.092,.58,TOP+.437),MESH,uno,0)
box(.36,.34,.24,(.24,.28,TOP+.39),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.39),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.32),BK,uno,.012)
text('UNO',.27,(.98,.13,TOP+.285),WH,uno); led=ball(.045,(.62,.32,TOP+.3),LEDON,uno)
# battery
bat=empty(boat,(1.32,0,Z)); box(.6,1.2,.14,(0,0,.08),BK,bat,.03)
for x in(-.14,.14): cyl(.135,1.0,(x,0,.22),CELL,bat,'y',.02); cyl(.05,1.08,(x,0,.22),SI,bat,'y',.01)
# servo and rudder
RX=-2.2; srv=empty(boat,(RX,0,Z)); box(.52,.28,.4,(-.02,0,.2),BL,srv,.03); box(.7,.28,.06,(-.02,0,.3),BL,srv,.01); cyl(.1,.1,(0,0,.44),WH,srv,bev=.01)
rud=empty(srv,(0,0,.45)); cyl(.045,1.75,(0,0,.85),SI,rud,bev=.01,n=24); box(.62,.05,1.4,(-.33,0,.98),RE,rud,.02); box(.62,.055,.16,(-.33,0,1.25),WH,rud,.01); box(.3,.1,.05,(-.08,0,.03),WH,rud,.02)
# wires, boat local
hx=lambda i:UL.x+.625+i*.092; dx=lambda i:UL.x+.48+i*.092; HZ=Z+.24
W1=[wire(p,m,boat,.028) for p,m in[
 ([(-1.45,-.2,FZ),(-1.25,-.55,1.5),(-.95,-.62,1.0),(-.95,-.4,Z+.26)],RE),([(-1.45,-.2,FZ-.1),(-1.2,-.45,1.35),(-.78,-.58,.95),(-.8,-.4,Z+.26)],BK),
 ([(-.86,.36,Z+.26),(-.6,.6,1.05),(-.1,.8,1.0),(dx(3),.58,HZ)],YE),([(-.8,.36,Z+.26),(-.5,.62,1.12),(0,.84,1.05),(dx(4),.58,HZ)],GR),([(-.74,.36,Z+.26),(-.4,.64,1.2),(.1,.88,1.1),(dx(5),.58,HZ)],PU),
 ([(1.18,-.5,Z+.24),(1.05,-.8,Z+.4),(.9,-.8,Z+.45),(hx(5),-.58,HZ)],RE),([(1.46,-.5,Z+.24),(1.2,-.9,Z+.35),(.8,-.86,Z+.4),(hx(4),-.58,HZ)],BK),
 ([(1.18,-.52,Z+.2),(.6,-.92,Z+.08),(-.3,-.9,Z+.1),(-.7,-.42,Z+.2)],RE),([(1.46,-.52,Z+.2),(.6,-1.0,Z+.06),(-.35,-.98,Z+.08),(-.88,-.42,Z+.2)],BK),
 ([(hx(2),-.58,HZ),(.0,-.84,Z+.42),(-.45,-.6,Z+.4),(-.74,-.42,Z+.26)],ORG)]]
W2=[wire(p,m,boat,.028) for p,m in[
 ([(-2.1,.14,Z+.1),(-1.7,.78,Z+.12),(-.9,.82,Z+.3),(-.2,.86,1.2),(dx(8),.58,HZ)],WH),
 ([(-2.1,-.14,Z+.1),(-1.7,-.76,Z+.1),(-.9,-.8,Z+.1),(-.1,-.78,Z+.3),(hx(2)+.02,-.58,HZ)],RE),
 ([(-2.14,-.14,Z+.07),(-1.75,-.84,Z+.06),(-.9,-.88,Z+.06),(-.1,-.84,Z+.24),(hx(3),-.58,HZ)],BR)]]
air=[]
for i in range(18):
    o=cyl(.016,.55,(0,0,0),AIR,boat,'x',0,10); o.visible_shadow=False; air.append(o)
# ---- tub
def rr(hx_,hy,r,z,n=14):
    P=[]
    for q,(sx_,sy) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        for i in range(n+1):
            a=(q+i/n)*math.pi/2; P.append((sx_*(hx_-r)+r*math.cos(a),sy*(hy-r)+r*math.sin(a),z))
    return P
RZ=.72
loft([rr(5.2,2.6,1.2,-1.7),rr(5.7,3.1,1.5,-1.45),rr(5.95,3.35,1.6,-.7),rr(6.02,3.42,1.6,RZ-.25),rr(6.08,3.48,1.62,RZ-.07),rr(6.2,3.6,1.7,RZ),rr(6.75,4.15,2.0,RZ),rr(6.88,4.28,2.1,RZ-.07),rr(6.9,4.3,2.1,RZ-.25),rr(6.7,4.1,2,-1),rr(6.4,3.8,1.9,-3)],TUB,None,(1,0))
NX,NY=150,90; gx,gy=np.meshgrid(np.linspace(-6.0,6.0,NX),np.linspace(-3.4,3.4,NY))
rad=1.55; ax=np.abs(gx)-(6.0-rad); ay=np.abs(gy)-(3.4-rad); cr=(ax>0)&(ay>0); hh=np.hypot(ax,ay); kk=np.where(cr&(hh>rad),rad/np.maximum(hh,1e-6),1)
gx=np.where(cr&(hh>rad),np.sign(gx)*(6.0-rad+ax*kk),gx); gy=np.where(cr&(hh>rad),np.sign(gy)*(3.4-rad+ay*kk),gy)
wm=bpy.data.meshes.new('water'); wm.from_pydata([(float(a),float(b),0) for a,b in zip(gx.ravel(),gy.ravel())],[],[(j*NX+i,j*NX+i+1,(j+1)*NX+i+1,(j+1)*NX+i) for j in range(NY-1) for i in range(NX-1)]); fin(bpy.data.objects.new('water',wm),WAT)
# ---- room
box(44,.2,24,(-6,6.6,8),TILE,None,0); box(.2,40,24,(9.2,-10,8),TILE,None,0); box(60,60,.2,(0,0,-3.1),mat('floor','#fff3e4',.4),None,0)
# tap on the far wall
cyl(.36,.12,(9.05,0,2.7),SI,None,'x',.03); wire([(9.0,0,2.7),(7.9,0,2.8),(7.0,0,2.75),(6.7,0,2.2)],SI,None,.17)
for y,m in((-1.1,RE),(1.1,BL)): cyl(.3,.12,(9.05,y,2.7),SI,None,'x',.03); cyl(.2,.4,(8.8,y,2.7),SI,None,'x',.05); box(.14,.9,.16,(8.55,y,2.7),SI,None,.05); cyl(.08,.05,(8.46,y,2.7),m,None,'x',.01)
# shelf ledge behind the tub with bottles
box(18,2.1,.25,(-1,5.6,RZ-.1),TUB,None,.05)
def bottle(x,y,r,h,M,M2): cyl(r,h,(x,y,RZ+h/2),M,None,bev=.1); cyl(r*.45,.35,(x,y,RZ+h+.15),M2,None,bev=.04); cyl(r*1.01,h*.4,(x,y,RZ+h*.45),WH,None,bev=0)
bottle(-4.9,5.5,.48,1.9,GR,WH); bottle(-3.7,5.6,.4,1.4,YE,BK); bottle(1.1,5.6,.46,1.7,PU,WH); bottle(2.2,5.5,.38,1.2,ORG,WH); box(1.3,.8,.5,(4.2,5.4,RZ+.27),YE,None,.12)
# foam in two corners
random.seed(4)
for cx,cy,n in((-5.0,2.5,26),(5.2,2.7,18),(-5.45,-.6,12)):
    for i in range(n):
        a=random.random()*6.28; d=random.random()**.6*.85; ball(.16+.22*random.random()*(1.1-d*.7),(cx+d*math.cos(a)*1.0,cy+d*math.sin(a)*.6,.08+.3*(1-d)*random.random()),FOAM)
# duck
DP=Vector((-1.35,0,0)); duck=empty(None,DP); duck.scale=(.95,)*3
o=ball(.62,(0,0,.2),DUCK,duck); o.scale=(1.12,.88,.72); o=ball(.22,(-.62,0,.5),DUCK,duck); o.scale=(1,.8,.8)
for y in(-.5,.5): o=ball(.32,(-.08,y,.32),DUCK,duck); o.scale=(1.15,.45,.65)
head=empty(duck,(.28,0,.92)); ball(.42,(0,0,0),DUCK,head); o=ball(.2,(.44,0,-.06),BEAK,head); o.scale=(1,1.1,.42)
for y in(-.2,.2): ball(.075,(.33,y,.13),BK,head); ball(.026,(.39,y*.93,.16),WH,head)
foam=[ball(.13,(0,0,-5),FOAM) for _ in range(44)]
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
light((-6,-8,11),(0,0,0),6,1150,(1,.95,.9)); light((3,-3,12),(0,0,0),7,700,(.92,.97,1))
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(1,.96,.95,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.55
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
io=lambda x:x*x*(3-2*x); out=lambda x:1-(1-x)**3
def snap(t,a,d=.42):
    k=u(t,a,a+d)-1; return max(0,-(k*k*(2.5*k+1.5)))
def vis(o,v):
    for q in [o]+list(o.children_recursive): q.hide_render=not v
END=13.6; ZOOM=.76
def look(loc,to,lens,f=None,fst=4):
    cam.location=loc; d=Vector(to)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens*ZOOM; cam.data.dof.focus_distance=(Vector(f or to)-Vector(loc)).length; cam.data.dof.aperture_fstop=fst/8
def keys(t,K):
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b: return mix(x,y,io(u(t,a,b)))
    return K[-1][1]
# path of the last scene: arcs of radius R
Rr=1.9; X0=2.55; HIT=4.0
SEG=[('l',.25),('a',Rr),('l',X0+.25+1.35),('a',Rr),('l',4)]
def path(s):
    x,y,h=X0,-Rr,0.
    for k,v in SEG:
        L=v if k=='l' else math.pi*v; q=min(s,L)
        if k=='l': x+=q*math.cos(h); y+=q*math.sin(h); c=0
        else: h2=h+q/v; x+=v*(math.sin(h2)-math.sin(h)); y+=-v*(math.cos(h2)-math.cos(h)); h=h2; c=1
        s-=q
        if s<=0: break
    return x,y,h,c
GO=9.8
def dist(t):
    q=max(0,t-GO); V=4.75; r=.6; return V*q*q/(2*r) if q<r else V*(q-r/2)
def turn(t): return sum(path(dist(t+d))[3] for d in(-.05,.0,.05,.1,.15,.2))/6 if t>GO-.2 else 0
def st(t):
    if t<5.15: return keys(t,[(0,-2.7),(5.15,-2.5)]),-Rr+.12*math.sin(t*1.1),keys(t,[(0,-.30),(2.9,.12),(5.0,0)])
    if t<6.4: k=(t-5.15)/1.25; return mix(-2.5,HIT,k**1.9),-Rr+.12*math.sin(5.15*1.1)*(1-k),0
    if t<8.0:
        x=HIT
        for a,b,d in((6.4,7.1,.75),(7.1,7.6,.4),(7.6,7.95,.18)):
            if a<=t<b: q=(t-a)/(b-a); x=HIT-d*4*q*(1-q)
        return x,-Rr,.05*math.sin((t-6.4)*13)*math.exp(-(t-6.4)*1.5)
    if t<GO: return mix(HIT,X0,io(u(t,8.0,9.6))),-Rr,0
    return path(dist(t))[:3]
def spd(t):
    a,b=st(t-.03),st(t+.03); return math.hypot(b[0]-a[0],b[1]-a[1])/.06
def hgt(x,y,t):
    h=.016*np.sin(x*2.1+t*2.0)+.013*np.sin(y*3.1-x*1.3+t*2.7)+.009*np.sin(x*5.3+y*4.1-t*3.4)
    for i in range(1,19):
        a=i*.075; q=st(max(0,t-a)); v=min(5,spd(max(.05,t-a)))
        if v<.35: continue
        d=np.hypot(x-q[0],y-q[1])-1.0-1.7*a; h=h+.011*v*np.cos(7*d)*np.exp(-(d/.32)**2)*math.exp(-1.5*a)
    if t>6.4:
        a=t-6.4; d=np.hypot(x-5.8,y+Rr)-3.2*a; h=h+.12*np.cos(6*d)*np.exp(-(d/.4)**2)*math.exp(-1.6*a)
    return h
def on(t): return 5.0<=t<8.1 or t>=9.5
def pose(t):
    L=[]; x,y,h=st(t); v=spd(t); run=on(t)
    gz=hgt(gx,gy,t); co=np.stack([gx,gy,gz],-1).astype(np.float32).ravel(); wm.vertices.foreach_set('co',co); wm.update()
    tr=turn(t); ac=(spd(t+.08)-spd(t-.08))/.16 if not 6.2<t<8.1 else 0
    boat.location=(x,y,.05+.035*math.sin(t*2.3)+.012*min(v,5)); 
    hit=sum(math.exp(-(t-a)*6)*k for a,k in((6.4,1),(7.1,.5),(7.6,.25)) if t>=a)
    boat.rotation_euler=(.045*math.sin(t*1.9)+.10*tr,.03*math.sin(t*1.5+1)-max(-.05,min(.13,ac*.012))+.16*hit,h)
    fv,dv,bv,uv,sv=t>=3.3,t>=3.75,t>=3.95,t>=4.15,t>=8.3
    vis(fan,fv); vis(drv,dv); vis(bat,bv); vis(uno,uv); vis(srv,sv)
    k=snap(t,3.3); fan.location=(-.4*k,.3*k,3*k); fan.rotation_euler=(.2*k,.3*k,0)
    k=snap(t,3.75); drv.location=(-.86,.3*k,Z+3*k); k=snap(t,3.95); bat.location=(1.32+.4*k,0,Z+3*k)
    k=snap(t,4.15); uno.location=UL+Vector((0,-.3*k,3*k)); uno.rotation_euler=(-.3*k,.3*k,0)
    k=snap(t,8.3,.45); srv.location=(RX-1.2*k,0,Z+2.6*k); srv.rotation_euler=(.4*k,.3*k,.7*k)
    led.hide_render=not(t>4.95 and (t*2.5)%1<.6)
    for i,w in enumerate(W1): g=u(t,4.5+.02*i,4.8+.02*i); w.data.bevel_factor_end=max(g,.001); w.hide_render=g<=.01
    for i,w in enumerate(W2): g=u(t,8.75+.05*i,9.05+.05*i); w.data.bevel_factor_end=max(g,.001); w.hide_render=g<=.01
    fr=round(t*24); prop.rotation_euler=((fr*1.17 if run else .4),0,0); disc.hide_render=not run
    ra=keys(t,[(0,0),(9.1,0),(9.25,.6),(9.45,-.6),(9.6,0)]) if t<9.62 else .62*tr
    rud.rotation_euler=(0,0,-ra)
    for i,o in enumerate(air):
        q=(t*2.6+i*.618)%1; o.hide_render=not run or q>.93; a=i*2.4; r=.25+.6*((i*.377)%1); X=q*2.6; bend=ra if sv else 0; past=max(0,X-.45)
        o.location=(FX-.15-X,r*math.cos(a)+past*math.tan(bend),FZ+r*math.sin(a)); o.rotation_euler=(0,math.pi/2,-bend if past>0 else 0); o.scale=(1,1,.5+.6*math.sin(math.pi*q))
    # foam trail
    n0=int(t/.045)
    for i in range(44):
        n=n0-i; te=n*.045; a=t-te; o=foam[n%44]; sp=spd(te) if te>.05 else 0
        if a>1.9 or sp<1: o.hide_render=True; continue
        rnd=random.Random(n); X,Y,H=st(te); c,s=math.cos(H),math.sin(H); lx=-1.9; ly=(rnd.random()-.5)*1.5*(1+a*.5)
        px,py=X+lx*c-ly*s,Y+lx*s+ly*c; k=min(1,a/.12)*max(0,1-a/1.9)*(.6+.8*rnd.random()); o.hide_render=k<.05 or abs(px)>5.8; o.location=(px,py,float(hgt(np.array(px),np.array(py),t))); o.scale=(1.2*k,1.2*k,.5*k)
    # duck: watches the boat
    push=.25*math.exp(-abs(t-12.6)*2); dh=float(hgt(np.array(DP.x),np.array(DP.y),t)); duck.location=(DP.x+.05*math.sin(t),DP.y+.06*math.cos(t*.8),dh*1.3); duck.rotation_euler=(.07*math.sin(t*2.1),.06*math.cos(t*1.7),-.9+.15*math.sin(t*.6))
    A=math.atan2(y-DP.y,x-DP.x)-duck.rotation_euler.z; A=(A+math.pi)%(2*math.pi)-math.pi
    if t<GO: A=max(-1.6,min(1.6,A))
    else: 
        A=math.atan2(y,x-DP.x)
        if A<-1.7: A+=2*math.pi
        A-=0; duck.rotation_euler.z=mix(-.9,A*.75,u(t,GO,GO+.5)); A=A-duck.rotation_euler.z
    head.rotation_euler=(0,.1*math.sin(t*3),A)
    # face
    sm=keys(t,[(0,1),(1.0,1),(1.6,-.8),(3.2,-.8),(3.6,.6),(5,1),(6.35,1),(6.45,-1),(8.3,-1),(8.7,.8),(10,1.2)]); op=1
    for q in(.6,2.6,4.7,9.2,11.0,12.7): op*=1-max(0,1-abs(t-q)/.09)
    if 6.4<=t<6.75: op=.18
    for i,b in enumerate(mouth.data.splines[0].bezier_points): z=(i-2)/2; b.co=bow(.36*z,.23+.07*sm*(z*z-.4))
    for i,(e,q) in enumerate(eyes):
        e.scale=(1,1,max(.15,op)); dz=6.75<t<8.0; w=t*13+i*2; up=.5 if 3.3<t<4.6 or 8.3<t<8.9 else 0; yy=keys(t,[(0,0),(1.2,-.5),(2.2,.5),(3,0)])
        yy=.45*tr if t>9.7 else yy
        d=Vector((1,yy+(.4*math.cos(w) if dz else 0),.15+up+(.4*math.sin(w) if dz else 0))).normalized(); q.location=d*.2
    bpy.context.view_layer.update(); M=boat.matrix_world
    # cameras
    if t<3.25: q=t; look((.3-.2*q,-9.6,9.6),(-2.3,-.75,.75),56,(x,y,.5))
    elif t<5.1: q=t-3.25; look((-.3-.2*q,-8.5+.1*q,8.3),(-2.45,-1.05,1.3),52,(x,y,1))
    elif t<8.2:
        q=u(t,5.1,5.35); cx=keys(t,[(5.1,-2.4),(5.45,-1.9),(6.4,3.2),(6.7,3.45),(8.2,3.3)]); cx=min(3.5,max(-2.4,x-.35)) if t<6.4 else mix(3.5,3.3,u(t,6.4,8))
        sh=.12*hit*math.sin(t*70) if t<7 else 0; look((cx-3.0,-9.3,9.3+sh),(cx+.1,-.75,.85+sh),53,(x,y,.8))
    elif t<9.72: q=t-8.2; look((-1.9+.15*q,-6.9,6.3),(1.75-.15*q,-1.65,1.25),46,M@Vector((-1.9,0,1.3)),5)
    else: k=io(u(t,9.72,13.6)); look((mix(-12.2,-11.4,k),mix(-1.6,-1.0,k),mix(9.4,8.6,k)),(mix(.9,-.2,k),mix(-.1,0,k),mix(.9,.75,k)),46,(x,y,.6),6)
    if 3.5<t<3.98: L=[('FAN + MOTOR',M@Vector((-1.5,-.1,FZ+.2)),(1,1))]
    if 4.0<t<4.42: L=[('MOTOR DRIVER',M@Vector((-.86,-.2,Z+.4)),(1,1.5))]
    if 4.45<t<5.05: L=[('ARDUINO UNO',M@Vector((.5,-.1,Z+.2)),(1,1.5))]
    if 8.6<t<9.65: L=[('SERVO',M@Vector((RX,-.14,Z+.25)),(-1,-1))]
    return L

S.render.engine='CYCLES'; cy=S.cycles; cy.device='CPU'; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.max_bounces=5; cy.diffuse_bounces=2; cy.glossy_bounces=2; cy.transmission_bounces=0; cy.volume_bounces=0; cy.caustics_reflective=False; cy.caustics_refractive=False; cy.use_adaptive_sampling=True; cy.adaptive_threshold=.05; cy.sample_clamp_indirect=4
S.render.use_persistent_data=True; S.view_settings.view_transform='Khronos PBR Neutral'; S.view_settings.exposure=.28
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
S.render.resolution_percentage=100; cy.denoising_quality='BALANCED'; cy.denoising_prefilter='FAST'; S.render.threads_mode='FIXED'; S.render.threads=2
if sys.argv[1]=='proj':
    from bpy_extras.object_utils import world_to_camera_view as wc
    S.render.resolution_x,S.render.resolution_y=1080,1920; R={}
    for f in range(int(END*FPS)):
        L=pose(f/FPS); bpy.context.view_layer.update()
        if L: R[f]=[(n,*(lambda c:(c.x*1080,(1-c.y)*1920))(wc(S,cam,Vector(p))),d) for n,p,d in L]
    json.dump(R,open('labels.json','w'))
else:
    o,Wd,H,sp,a,b,stp=sys.argv[1],*map(int,sys.argv[2:8]); S.render.resolution_x,S.render.resolution_y=Wd,H; cy.samples=sp; os.makedirs(o,exist_ok=True)
    fr=[int(v) for v in sys.argv[8].split(',')] if len(sys.argv)>8 else range(a,b,stp)
    for f in fr:
        p=f'{o}/{f:04d}.jpg'
        if os.path.exists(p): continue
        pose(f/FPS); S.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
