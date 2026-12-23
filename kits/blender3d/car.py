"""Robot car film, rendered with Blender (bpy). usage: python car.py out_dir W H samples f0 f1 step | python car.py proj"""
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
# ---------- the car: forward is +x ----------
car=empty(); bob=empty(car)
box(3.7,1.9,.12,(0,0,.98),CY,bob,.05)
for x in(-1.6,1.6):
    for y in(-.75,.75): cyl(.07,.06,(x,y,1.06),SI,bob,bev=.015,n=20)
box(.5,.5,.3,(1.35,0,.77),BK,bob,.05); ball(.3,(1.35,0,.3),SI,bob); cyl(.33,.3,(1.35,0,.56),BK,bob,bev=.04)
motor=[];wheel=[];spin=[]
for sd in(-1,1):
    m=empty(bob); motor.append(m)
    box(1.05,.42,.42,(-.45,sd*.62,.7),YE,m,.06); cyl(.2,.62,(.32,sd*.62,.7),SI,m,'x',bev=.03); box(.2,.3,.3,(.62,sd*.62,.7),WH,m,.03); cyl(.07,.5,(-.8,sd*.98,.7),WH,m,'y',n=20)
    w=empty(bob,(-.8,sd*1.27,.7)); wheel.append(w); sp=empty(w); spin.append(sp)
    cyl(.7,.42,(0,0,0),RU,sp,'y',.09,64); cyl(.46,.45,(0,0,0),YE,sp,'y',.03,48); cyl(.13,.5,(0,0,0),WH,sp,'y',.02,24)
    for i in range(5):
        a=i*2*math.pi/5; cyl(.105,.465,(.29*math.cos(a),0,.29*math.sin(a)),BK,sp,'y',.01,20)
    for i in range(30):
        a=i*2*math.pi/30; box(.05,.4,.045,(.705*math.cos(a),0,.705*math.sin(a)),RU,sp,.01,(0,-a+math.pi/2,0))
TOP=1.04
bat=empty(bob); box(1.02,1.62,.16,(-1.25,0,TOP+.1),BK,bat,.04)
for i in range(4):
    x=-1.61+i*.24; s=1 if i%2 else -1
    cyl(.115,1.02,(x,-s*.18,TOP+.27),ORG,bat,'y',.02,32); cyl(.115,.32,(x,s*.5,TOP+.27),BK,bat,'y',.02,32); cyl(.045,.08,(x,s*.69,TOP+.27),SI,bat,'y',.01,16)
box(1.02,.06,.36,(-1.25,.8,TOP+.18),BK,bat,.02); box(1.02,.06,.36,(-1.25,-.8,TOP+.18),BK,bat,.02)
drv=empty(bob); box(.56,1.15,.07,(-.35,0,TOP+.12),RE,drv,.02); box(.27,.74,.17,(-.35,0,TOP+.25),BK,drv,.02); cyl(.035,.01,(-.35,-.3,TOP+.34),WH,drv,n=16,bev=0)
for i in range(8):
    for s in(-1,1): box(.09,.05,.09,(-.35+s*.17,-.31+i*.088,TOP+.19),SI,drv,.008)
for y in(-.48,.48): box(.42,.13,.17,(-.35,y,TOP+.22),GR,drv,.02)
uno=empty(bob); box(1.45,1.35,.07,(.85,0,TOP+.24),TE,uno,.03)
for x in(.25,1.45):
    for y in(-.58,.58): cyl(.05,.2,(x,y,TOP+.1),SI,uno,n=16,bev=0)
box(1.05,.11,.17,(.95,.58,TOP+.35),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.35),BK,uno,.012)
for i in range(11): box(.045,.045,.01,(.48+i*.092,.58,TOP+.437),MESH,uno,0)
box(.36,.34,.24,(.24,.28,TOP+.39),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.39),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.32),BK,uno,.012)
text('UNO',.27,(.98,.13,TOP+.28),WH,uno,(0,0,math.pi/2*0)); led=ball(.045,(.62,.32,TOP+.3),LEDON,uno)
son=empty(bob); box(.08,1.42,.66,(1.9,0,TOP+.42),BL,son,.02); box(.16,.5,.12,(1.86,0,TOP+.08),BK,son,.02)
for y in(-.4,.4): cyl(.29,.34,(2.09,y,TOP+.43),SI,son,'x',.03); cyl(.235,.02,(2.262,y,TOP+.43),MESH,son,'x',.0); cyl(.12,.03,(2.27,y,TOP+.43),BK,son,'x',.01)
W={'bat':[wire([(-1.0,.84,TOP+.2),(-.75,1.0,TOP+.45),(-.38,.52,TOP+.33)],RE,bob),wire([(-1.1,-.84,TOP+.2),(-.75,-1.0,TOP+.45),(-.38,-.52,TOP+.33)],BK,bob)],
 'raw':[wire([(-1.0,.84,TOP+.2),(-.55,1.02,TOP+.35),(-.3,1.0,.95),(-.2,.84,.75)],RE,bob),wire([(-1.0,-.84,TOP+.2),(-.55,-1.02,TOP+.35),(-.3,-1.0,.95),(-.2,-.84,.75)],BK,bob)],
 'drv':[wire([(-.28,.52,TOP+.33),(.05,.85,TOP+.45),(.15,1.02,.95),(-.05,.84,.72)],YE,bob),wire([(-.28,-.52,TOP+.33),(.05,-.85,TOP+.45),(.15,-1.02,.95),(-.05,-.84,.72)],GR,bob)],
 'uno':[wire([(.62+i*.1,.58,TOP+.44),(.3+i*.06,.42+i*.04,TOP+.85+i*.05),(-.22,.1+i*.09,TOP+.27)],m,bob) for i,m in enumerate([CY,PU,YE])],
 'son':[wire([(1.84,-.3+i*.14,TOP+.2),(1.68,-.1+i*.14,TOP+.75+.04*i),(1.1+i*.1,.58,TOP+.44)],m,bob) for i,m in enumerate([RE,ORG,WH])]}
# ---------- the room ----------
def wood():
    M=mat('wood','#e8cfa8',.42,coat=.15); N=M.node_tree.nodes; L=M.node_tree.links
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.55,2.6,1); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=7
    rp=N.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].position=.32; rp.color_ramp.elements[0].color=rgb('#edc48c'); rp.color_ramp.elements[1].position=.7; rp.color_ramp.elements[1].color=rgb('#f7d9a8')
    L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],nz.inputs[0]); L.new(nz.outputs[0],rp.inputs[0]); L.new(rp.outputs[0],N['Principled BSDF'].inputs['Base Color']); return M
box(200,24,.4,(0,1,-.2),wood(),None,.05); box(260,.4,60,(0,13.2,8),mat('wall','#a9e2ef',.9),None,0)
box(26,2.6,.3,(2,11.6,5.4),WH,None,.05)
import random; random.seed(4); x=-10
while x<14:
    w=random.uniform(.5,1.1); h=random.uniform(1.8,3.2); M=random.choice([CY,YE,RE,PU,WH,GR,ORG,BL]); box(w,1.6,h,(x,11.4,5.55+h/2),M,None,.05); x+=w+random.choice([.06,.06,.08,1.9])
for x,M in((-8.5,YE),(-6,WH),(9,CY),(12,RE),(17,PU)):
    cyl(.85,1.9,(x,9,.95),M,None,bev=.08)
    for i in range(6): cyl(.09,2.6,(x+.4*math.cos(i),9+.4*math.sin(i*2),2.2+.2*(i%3)),random.choice([ORG,CY,GR,RE,YE,WH]),None,n=12,bev=0).rotation_euler=(.12*math.cos(i),.14*math.sin(i*1.7),0)
box(3.4,.9,2.6,(3.5,9.4,1.3),WH,None,.15); box(2.9,.1,1.9,(3.5,8.93,1.45),BK,None,.05)
for i in range(4): box(1.2+.4*(i%3),.05,.12,(3.0+.1*(i%2),8.86,2.0-.36*i),[CY,YE,GR,RE][i],None,0)
# blocks: the wall it meets
BS=1.05; blocks=[box(BS,BS,BS,(0,0,0),m,None,.09) for m in(RE,YE,PU,GR,ORG,CY)]
HOME=[(0,-1.08,0),(0,0,0),(0,1.08,0),(0,-.54,1),(0,.54,1),(0,0,2)]
rings=[]
for i in range(4):
    m=bpy.data.meshes.new('r'); V=[];F=[];n=64
    for k in range(n):
        a=2*math.pi*k/n
        for rr,zz in((1,-.02),(1.07,-.02),(1.07,.02),(1,.02)): V.append((zz,rr*math.cos(a),rr*math.sin(a)))
    for k in range(n):
        for q in range(4): F.append((4*k+q,4*k+(q+1)%4,4*((k+1)%n)+(q+1)%4,4*((k+1)%n)+q))
    m.from_pydata(V,[],F); rings.append(fin(bpy.data.objects.new('r',m),RING))
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
key=light((-6,-7,11),(0,0,0),6,1500,(1,.95,.87)); rim=light((8,7,9),(0,0,1),5,900,(.8,.94,1)); light((4,8,14),(2,13,5),7,900)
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
END=27.6; ZOOM=.76
def look(loc,to,lens,f=None,fst=2.4):
    cam.location=loc; d=Vector(to)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens*ZOOM; cam.data.dof.focus_distance=(Vector(f or to)-Vector(loc)).length; cam.data.dof.aperture_fstop=fst/10
def pose(t):
    """Everything about one moment: parts, car, blocks, camera. Returns label anchors."""
    L=[]; has=dict(bat=t>=4.7,drv=t>=9.3,uno=t>=15.1,son=t>=20.7)
    for o,k in((bat,'bat'),(drv,'drv'),(uno,'uno'),(son,'son')): vis(o,has[k]); o.location=(0,0,0); o.rotation_euler=(0,0,0)
    led.hide_render=not(t>=16.2)
    for i in(0,1): motor[i].location=(0,0,0); wheel[i].location=(-.8,(-1,1)[i]*1.27,.7); wheel[i].rotation_euler=(0,0,0)
    grow=dict(raw=u(t,5.3,5.9) if t<9.6 else 0,bat=u(t,9.9,10.3),drv=u(t,10.1,10.6),uno=u(t,15.7,16.3),son=u(t,21.3,21.8))
    for k,ws in W.items():
        for w in ws: w.data.bevel_factor_end=max(grow[k],.001); w.hide_render=grow[k]<=.01
    for r in rings: r.hide_render=True
    x=y=h=roll=0; hop=0; tilt=0; bx,by,bh=60,0,0; fall=0
    if t<3:
        # parts fly in; motors first, then wheels
        for i,s in((0,-1),(1,1)):
            k=snap(t,.45+.18*i); motor[i].location=(-.5*k,s*1.0*k,-.0+1.5*k*(1 if i else .55)); 
            k=snap(t,1.0+.18*i); wheel[i].location=(-.8-1.0*k,s*(1.27+1.35*k),.7+(.75 if i==0 else 2.1)*k); wheel[i].rotation_euler=(0,0,s*.5*k)
        hop=.12*bump(t,.9)+.16*bump(t,1.5)+.35*math.sin(math.pi*u(t,1.75,2.15))
        a=.02*t; look((-5.2+a*9,-10.2,5.2),(-.15,0,.98),50)
        if t<1.45: L=[('MOTOR',(-.45+motor[0].location.x,-.85+motor[0].location.y,.75+motor[0].location.z),(-1,1)),('WHEEL',(wheel[0].location.x,wheel[0].location.y-.2,wheel[0].location.z),(-1,-1)),('WHEEL',(wheel[1].location.x,wheel[1].location.y-.2,wheel[1].location.z+.3),(1,-1))]
    elif t<4.7:
        k=io(u(t,3,4.7)); tilt=.03*math.sin(t*30)*bump(t,3.7,.5); look((5.2-.6*k,-6.6+.5*k,2.6),(-.1,0,.8),42)
    elif t<6.5:
        k=snap(t,4.75,.5); bat.location=(0,0,3.4*k); bat.rotation_euler=(.25*k,0,.35*k); hop=-.09*bump(t,5.2,.3)
        look((-6.4+.35*(t-4.7),-6.6,5.0),(-.6,0,1.05),46)
        if t>5.2: L=[('BATTERY',(-1.25,-.2,TOP+.35),(-1,-1))]
    elif t<9.3:
        q=t-6.5; x=-5+ (min(q,1.55)**1.7)*2.5; stop=1.62-0; x=min(x,.05); roll=q*7 if q>0 else 0; bx=3.05
        fall=max(0,t-8.03); 
        if fall: hop=.05*abs(math.sin(t*26)); tilt=.025*math.sin(t*31)
        k=io(u(t,7.0,8.1)); look((mix(-1.7,1.6,k),-12.6,4.0),(mix(-3.2,1.2,k),0,1.15),44,(x,0,1),3.2)
    elif t<11.5:
        k=snap(t,9.45,.5); drv.location=(0,0,3.0*k); drv.rotation_euler=(0,.3*k,.5*k); hop=-.07*bump(t,9.9,.3)
        look((-3.4+.25*(t-9.3),-5.6,5.6),(-.35,0,1.1),52)
        if t>9.95: L=[('MOTOR DRIVER',(-.35,-.1,TOP+.36),(1,-1))]
    elif t<13.7:
        q=t-11.5; bx=3.4; 
        k=io(u(q,0,.95)); x=mix(.6,-2.2,k); roll=x/.7; h=1.15*io(u(q,1.0,1.8)); d=1.4*io(u(q,1.75,2.3)); x+=d*math.cos(h); y=d*math.sin(h)
        look((-4.9,-11.6,7.0),(-.75,.5,.9),44,(x,0,1),3.2); fall=3
    elif t<15.1:
        k=io(u(t,13.7,15.1)); h=.12*math.sin((t-13.7)*7)*(1-k); look((6.3-.5*k,-4.6,2.3),(0,0,1.0),42)
    elif t<17.3:
        k=snap(t,15.2,.5); uno.location=(0,0,3.2*k); uno.rotation_euler=(-.3*k,.2*k,-.4*k); hop=-.09*bump(t,15.65,.3)
        look((4.9-.3*(t-15.1),-5.4,5.7),(.45,0,1.1),46)
        if t>15.75: L=[('ARDUINO UNO',(1.0,-.3,TOP+.4),(1,-1))]
    elif t<19.2:
        q=(t-17.3)/1.9; a=mix(-2.5,.35,io(q)*.75+q*.25); R=2.5; x=R*math.cos(a)-.7; y=R*math.sin(a)+.6; h=a+math.pi/2; roll=a*R/.7
        look((-1.2,-11.6,8.4),(0,.2,.6),46,(x,y,1),3.2)
    elif t<20.7:
        q=t-19.2; x=mix(-1.6,-.02,inn(u(q,0,.55))); roll=x/.7; x-=.45*out(u(q,.55,.95)); hop=.12*bump(q,.55,.35); bx=2.45
        look((-.6+.3*q,-8.4,3.0),(.45,0,1.15),39,(x+1.6,0,1))
        fall=-1 if q>.55 else 0; bh=q-.55
    elif t<22.7:
        k=snap(t,20.8,.45); son.location=(2.6*k,0,.8*k); son.rotation_euler=(0,-.3*k,.4*k); hop=-.05*bump(t,21.2,.3); tilt=.05*bump(t,21.2,.4)
        look((7.3-.35*(t-20.7),-3.5,2.8),(1.0,-.15,1.2),45,(2.1,-.2,1.5))
        if t>21.4: L=[('ULTRASONIC SENSOR',(2.2,-.4,TOP+.6),(1,1))]
    elif t<26:
        q=t-22.7; k=out(u(q,0,1.15)); x0=mix(-4.6,-1.6,k); bx=3.3; h=2.35*io(u(q,1.75,2.5)); d=3.2*inn(u(q,2.45,3.3))+0; x=x0+d*math.cos(h); y=d*math.sin(h); roll=(x0+d)/.7; tilt=.05*bump(q,1.0,.4)
        for i,r in enumerate(rings):
            p=(q-.5-i*.22)/.75
            if 0<p<1: r.hide_render=False; r.location=(mix(x+2.4,bx-.6,p),0,TOP+.43); r.scale=(1,mix(.3,1.0,p),mix(.3,1.0,p))
        look((-4.2+.5*io(u(q,1.5,3.3)),-10.9,5.4),(.35,.2,1.0),42,(x+1,y,1),3)
    else:
        q=t-26; k=out(u(q,0,.9)); x=mix(-3.6,0,k); roll=x/.7; h=.0; hop=.3*math.sin(math.pi*u(q,.95,1.25)); tilt=-.06*bump(q,.8,.4)
        look((8.0-.35*q,-3.7,2.5),(.2,0,1.1),42,(x+2,0,1.4))
    car.location=(x,y,0); car.rotation_euler=(0,0,h); bob.location=(0,0,hop); bob.rotation_euler=(0,tilt,0)
    for i in(0,1): spin[i].rotation_euler=(0,roll*(1 if not(11.5<=t<13.7) or t<12.5 else (-1,1)[i]*1.2+0),0)
    for i,b in enumerate(blocks):
        hx,hy,hz=HOME[i]; b.hide_render=bx>50; b.rotation_euler=(0,0,0); X=bx+hx; Y=hy; Z=BS/2+hz*BS
        if fall>0:
            f=fall-(0,0,0,.03,.02,.05)[i]; 
            if hz>0:
                T=math.sqrt(hz*BS/4.9/2.2)+.16*hz; k=u(f,0,T); X+=(1.5,1.9,2.7)[i-3]*out(min(1,k*.9+.1*u(f,T,T+.5))) if f>0 else 0; Y+=(-1.5,1.0,-.5)[i-3]*out(k); Z=mix(Z,BS/2,k*k)+.35*bump(f,T,.3)
                b.rotation_euler=((-1,1,0)[i-3]*math.pi/2*k,math.pi/2*(1,1,2)[i-3]*k,.3*(i-4)*k)
            else: X+=(.35,.75,.3)[i]*out(u(f,0,.3)); b.rotation_euler=(0,0,(-.25,.08,.3)[i]*out(u(f,0,.3)))
        elif fall<0: a=.07*math.exp(-bh*3)*math.sin(bh*22); X+=a*(1+hz)*1.2; b.rotation_euler=(0,a,0)
        b.location=(X,Y,Z)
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
        if L: R[f]=[(n,*(lambda c:(c.x*1080,(1-c.y)*1920))(wc(S,cam,car.matrix_world@Vector(p))),d) for n,p,d in L]
    json.dump(R,open('labels.json','w'))
else:
    o,Wd,H,sp,a,b,st=sys.argv[1],*map(int,sys.argv[2:8]); S.render.resolution_x,S.render.resolution_y=Wd,H; cy.samples=sp; os.makedirs(o,exist_ok=True)
    fr=[int(v) for v in sys.argv[8].split(',')] if len(sys.argv)>8 else range(a,b,st)
    for f in fr:
        p=f'{o}/{f:04d}.jpg'
        if os.path.exists(p): continue
        pose(f/FPS); S.render.filepath=os.path.abspath(p); bpy.ops.render.render(write_still=True)
