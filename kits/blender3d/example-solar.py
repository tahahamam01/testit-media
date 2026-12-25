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
SAND=mat('sand','#f08a4b',.95); SAND2=mat('sand2','#d9683a',.95); ROCK=mat('rock','#b9482f',.95); CACT=mat('cact','#2f9e6e',.6); CEL=mat('cel','#10327e',.18,.2,coat=1); FRM=mat('frm','#e6ebef',.3,.7); POST=mat('post','#f4f1ea',.4,coat=.3); BOXM=mat('boxm','#7a5cf0',.35,coat=.5); OFF=mat('off','#2a2450',.5); BAR=[mat(f'bar{i}','#4dffa0',.4,e=0) for i in range(4)]
SUNM=mat('sunm','#ffc31a',.8,e=.75); RAY=mat('ray','#ff9d0a',.8,e=.6); DOT=mat('dot','#fff0a0',.5,e=5); WIN=mat('win','#ffd879',.4,e=0); DOME=mat('dome','#f5f3ee',.45,coat=.3); LDR=mat('ldr','#ff9d5c',.4,coat=.6)
TH=.62; HP=Vector((0,.7,2.35))
def n_of(a): return Vector((math.sin(a),-math.sin(TH)*math.cos(a),math.cos(TH)*math.cos(a)))
# stand
base=empty(); box(1.5,2.5,.16,(0,.55,.08),POST,base,.06)
mount=empty(None,HP); mount.rotation_euler=(TH,0,0)
def post(y,w=.2):
    p=HP+Vector((0,y*math.cos(TH),y*math.sin(TH))); box(w,w,p.z-.1,(0,p.y,(p.z-.1)/2+.08),POST,None,.04); return p
pB=post(.72); pF=post(-.82)
for y in(-.82,.72): o=cyl(.19,.24,(0,y,0),SI,mount,'y',.03)
cyl(.07,1.9,(0,-.05,0),SI,mount,'y',.01)
pan=empty(mount)
box(.5,.9,.16,(0,0,.14),MESH,pan,.03)
box(2.75,1.8,.11,(0,0,.28),FRM,pan,.035); box(2.6,1.65,.02,(0,0,.335),WH,pan,0)
for i in range(6):
    for j in range(4): box(.41,.385,.03,(-1.07+i*.428,-.61+j*.407,.35),CEL,pan,.035)
# sensor board on the top edge
sen=empty(pan,(0,1.12,.3)); SB=mat('sb','#14181f',.4,coat=.4)
box(1.25,.42,.06,(0,0,0),SB,sen,.02); box(.3,.3,.05,(0,-.28,-.04),SI,sen,.01)
box(.055,.4,.5,(0,0,.27),WH,sen,.015)
for x in(-.32,.32):
    cyl(.145,.09,(x,.03,.1),LDR,sen,n=40,bev=.02); wire([(x-.09,.10,.152),(x+.08,.10,.152),(x+.09,.05,.152),(x-.09,.03,.152),(x-.09,-.02,.152),(x+.08,-.04,.152)],RE,sen,.013)
    cyl(.04,.2,(x*1.55,.03,.07),mat('res','#e3c79a',.5) if x<0 else bpy.data.materials['res'],sen,'y',.012,20)
# servo at the low end of the axle
SVL=Vector((0,-1.2,0)); srv=empty(mount,SVL)
box(.34,.5,.62,(0,-.1,-.12),BL,srv,.03); box(.34,.09,.92,(0,.06,-.12),BL,srv,.015); cyl(.13,.1,(0,.19,0),BL,srv,'y',.01); 
horn=empty(srv,(0,.27,0)); box(.13,.06,.62,(0,0,0),WH,horn,.03); cyl(.1,.09,(0,0,0),WH,horn,'y',.01)
# uno
TOP=-.2; UL=Vector((-2.35,-1.75,0)); uno=empty(None,UL)
box(1.45,1.35,.07,(.85,0,TOP+.24),TE,uno,.03)
box(1.05,.11,.17,(.95,.58,TOP+.35),BK,uno,.012); box(.85,.11,.17,(1.02,-.58,TOP+.35),BK,uno,.012)
for i in range(11): box(.045,.045,.01,(.48+i*.092,.58,TOP+.437),MESH,uno,0)
box(.36,.34,.24,(.24,.28,TOP+.39),SI,uno,.02); box(.4,.27,.24,(.26,-.32,TOP+.39),BK,uno,.03); box(.78,.2,.1,(1.02,-.26,TOP+.32),BK,uno,.012)
text('UNO',.27,(.98,.13,TOP+.285),WH,uno); led=ball(.045,(.62,.32,TOP+.3),LEDON,uno)
hx=lambda i:UL.x+.625+i*.061; dx=lambda i:UL.x+.455+i*.058
# battery with a face
BP=Vector((1.62,-1.15,0)); bat=empty(None,BP); bat.rotation_euler=(0,0,-.12)
box(1.45,.95,1.35,(0,0,.72),BOXM,bat,.14); cyl(.12,.14,(-.38,0,1.45),RE,bat,bev=.02); cyl(.12,.14,(.38,0,1.45),BK,bat,bev=.02)
eyes=[]
for x in(-.27,.27):
    e=empty(bat,(x,-.485,1.03)); q=ball(.115,(0,0,0),WH,e); q.scale=(.9,.4,1.15); q=ball(.07,(.0,-.035,0),BK,e); q.scale=(.9,.5,1.1); eyes.append((e,q))
mouth=wire([(-.16+.08*i,-.49,.78) for i in range(5)],BK,bat,.024)
box(1.12,.05,.34,(0,-.47,.42),OFF,bat,.04)
for i in range(4): box(.21,.04,.22,(-.39+.26*i,-.5,.42),BAR[i],bat,.02)
# dynamic wires
def seg(M,r=.03,n=5): return wire([(i*.1,0,0) for i in range(n)],M,None,r)
def setw(w,pts,g=1):
    for b,q in zip(w.data.splines[0].bezier_points,pts): b.co=q
    w.data.bevel_factor_end=max(g,.001); w.hide_render=g<=.01
BR=mat('br','#6b3f24',.5)
wS=[seg(m) for m in(RE,BR,YE)]; wL=[seg(m) for m in(ORG,BK,GR,WH)]; wP=[seg(m,.035) for m in(RE,BK)]
# sun
sunb=empty(); q=ball(.5,(0,0,0),SUNM,sunb); rays=empty(sunb)
for i in range(12):
    a=i*math.pi/6; o=cyl(.075,.3,(.78*math.cos(a),0,.78*math.sin(a)),RAY,rays,bev=.02,n=20,r2=.02); o.rotation_euler=(0,math.pi/2-a,0)
dots=[ball(.055,(0,0,0),DOT) for _ in range(14)]; cdots=[ball(.06,(0,0,0),LEDON) for _ in range(5)]
for o in [sunb]+list(sunb.children_recursive)+dots+cdots: o.visible_shadow=False
# desert
def ground():
    n=130; m=bpy.data.meshes.new('gr'); V=[];F=[]
    for j in range(n):
        for i in range(n):
            x=-34+68*i/(n-1); y=-9+48*j/(n-1); d=max(0,min(1,(math.hypot(x*.9,y-.0)-4.6)/7)); V.append((x,y,d*(.55*math.sin(x*.33+y*.21)+.4*math.sin(y*.5-x*.17))+.012*math.sin(y*7+math.sin(x*1.3)*1.4)-.012+max(0,y-14)*.03))
    for j in range(n-1):
        for i in range(n-1): k=j*n+i; F.append((k,k+1,k+n+1,k+n))
    m.from_pydata(V,[],F); fin(bpy.data.objects.new('gr',m),SAND)
ground()
SKY=mat('sky','#8fd6ff',1,e=1.0); nt=SKY.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-29; mr.inputs[2].default_value=-6
rp.color_ramp.elements[0].color=rgb('#ffe3b0'); rp.color_ramp.elements[1].color=rgb('#1f9fa8'); e_=rp.color_ramp.elements.new(.45); e_.color=rgb('#86d3c4')
nt.links.new(tc.outputs['Object'],sx.inputs[0]); nt.links.new(sx.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],rp.inputs[0]); nt.links.new(rp.outputs[0],nt.nodes['Principled BSDF'].inputs['Emission Color']); nt.nodes['Principled BSDF'].inputs['Base Color'].default_value=(0,0,0,1)
box(140,.2,60,(0,40,30),SKY,None,0)
for x,y,r,h in((-10,30,3.6,6.2),(-5.6,33,2.2,3.8),(9.5,31,4.2,5.0),(15,28,2.6,7.5)):
    cyl(r,h*.7,(x,y,h*.35),ROCK,None,bev=.2,n=11,r2=r*.82); cyl(r*.8,h*.35,(x,y,h*.85),SAND2,None,bev=.2,n=11,r2=r*.7)
def cactus(x,y,s):
    for q,a,b in((.26,(0,0,0),(0,0,2.1)),(.17,(-.62,0,.95),(-.62,0,1.55)),(.17,(.58,0,1.2),(.58,0,1.85))): 
        wire([Vector((x,y,0))+Vector(a)*s,Vector((x,y,0))+(Vector(a)+Vector(b))*s/2,Vector((x,y,0))+Vector(b)*s],CACT,None,q*s); ball(q*s,Vector((x,y,0))+Vector(b)*s,CACT); ball(q*s,Vector((x,y,0))+Vector(a)*s,CACT)
    for a,b,z in((-.62,0,.95),(0,.58,1.2)): wire([Vector((x,y,0))+Vector((a,0,z))*s,Vector((x,y,0))+Vector((b,0,z))*s],CACT,None,.17*s)
    ball(.12*s,(x,y-.1,2.36*s),mat('pk','#ff5f9a',.6) if 'pk' not in bpy.data.materials else bpy.data.materials['pk'])
cactus(-3.6,5.2,1.25); cactus(5.6,8.5,1.2)
D=Vector((3.1,5.6,0)); o=ball(1.75,D,DOME); o.scale=(1,1,.95); cyl(1.85,.22,D+Vector((0,0,.1)),RE,None,bev=.04,n=64); cyl(.42,.2,D+Vector((-.75,-1.45,1.0)),FRM,None,'y',.03); cyl(.33,.24,D+Vector((-.75,-1.47,1.0)),WIN,None,'y',.02); box(.7,.5,1.15,D+Vector((.35,-1.62,.55)),CY,None,.08); cyl(.03,1.0,D+Vector((.5,0,2.1)),SI); ball(.1,D+Vector((.5,0,2.62)),RE)
for x,y,r in((-3.0,.9,.28),(-2.6,1.3,.17),(3.0,1.2,.24),(2.5,-2.3,.13),(-3.1,-.6,.12)): o=ball(r,(x,y,r*.35),ROCK); o.scale=(1.3,1,.75)
def light(loc,to,size,e,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.size=size; l.energy=e; l.color=col; o=bpy.data.objects.new('l',l); C.objects.link(o); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
light((-5,-9,7),(0,0,1.5),6,620,(1,.93,.86)); light((6,-8,5),(0,0,1),7,330,(.85,.95,1))
sl=bpy.data.lights.new('sun','SUN'); sl.energy=3.4; sl.angle=.03; sl.color=(1,.9,.7); so=bpy.data.objects.new('sun',sl); C.objects.link(so)
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.8,.93,1,1); wd.node_tree.nodes['Background'].inputs[1].default_value=.5
cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C.objects.link(cam); S.camera=cam; cam.data.sensor_fit='VERTICAL'; cam.data.sensor_height=36; cam.data.dof.use_dof=True
io=lambda x:x*x*(3-2*x); out=lambda x:1-(1-x)**3
def snap(t,a,d=.42):
    k=u(t,a,a+d)-1; return -(k*k*(2.5*k+1.5))
def vis(o,v):
    for q in [o]+list(o.children_recursive): q.hide_render=not v
END=14.4; ZOOM=.76
def look(loc,to,lens,f=None,fst=4):
    cam.location=loc; d=Vector(to)-Vector(loc); cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.data.lens=lens*ZOOM; cam.data.dof.focus_distance=(Vector(f or to)-Vector(loc)).length; cam.data.dof.aperture_fstop=fst/10
def keys(t,K):
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<b: return mix(x,y,io(u(t,a,b)))
    return K[-1][1]
RD=math.radians
sunA=lambda t:keys(t,[(0,-42),(2.05,-40),(3.7,40),(12.25,40),(14.15,-34)])
def panA(t):
    if t<12.25: 
        a=keys(t,[(0,-42),(5.75,-42),(6.35,-8),(6.8,-14),(7.0,-14),(7.55,-52),(8.1,4),(8.55,-34),(8.95,-12),(11.05,-12),(11.75,43),(12.0,40)])
        return a
    return sunA(t-.09)
def pose(t):
    L=[]; sa,pa=sunA(t),panA(t); a=RD(pa); pan.rotation_euler=(0,a,0); horn.rotation_euler=(0,a,0)
    n=n_of(RD(sa)); sunb.location=HP+n*3.2+Vector((0,0,.05*math.sin(t*2))); rays.rotation_euler=(0,t*.5,0); so.rotation_euler=(-n).to_track_quat('-Z','Y').to_euler()
    vis(srv,t>=4.3); vis(uno,t>=4.85); vis(sen,t>=9.0)
    k=snap(t,4.3,.42); srv.location=SVL+Vector((0,-2.6*k,.9*k)); srv.rotation_euler=(0,0,.8*k)
    k=max(0,snap(t,4.85,.42)); uno.location=UL+Vector((0,-.3*k,3*k)); uno.rotation_euler=(-.3*k,.3*k,0)
    k=snap(t,9.0,.45); sen.location=Vector((0,1.12,.3))+Vector((.3*k,.4*k,2.4*k)); sen.rotation_euler=(.4*k,0,.7*k)
    led.hide_render=not(t>5.6 and (t*2.5)%1<.6)
    bpy.context.view_layer.update()
    g=u(t,5.25,5.65); sp=mount.matrix_world@(SVL+Vector((0,-.36,-.3)))
    for i,w in enumerate(wS):
        o=(i-1)*.075; e=[(hx(4),UL.y-.58,.16),(hx(5),UL.y-.58,.16),(dx(8),UL.y+.58,.16)][i]
        if i<2: P=[sp+Vector((o,0,0)),(-.05+o,sp.y-.35,.5),(-.45+.1*i,-2.55-.1*i,.1),(e[0]+.1,-2.75-.1*i,.12),e]
        else: P=[sp+Vector((o,0,0)),(-.1,sp.y-.25,.7),(-.45,-.75,.3),(e[0]+.25,-.85,.42),e]
        setw(w,P,g)
    g=u(t,9.5,9.95); M=pan.matrix_world
    for i,w in enumerate(wL):
        x=-.5+.09*i; e=[(hx(3),UL.y-.58,.16),(hx(6),UL.y-.58,.16),(hx(8),UL.y-.58,.16),(hx(9),UL.y-.58,.16)][i]
        s=M@Vector((x-.02,1.22,.24)); q=M@Vector((-1.55,.75+.07*i,.1)); lx=min(-1.75,q.x-.1)
        setw(w,[s,q,(lx-.55-.07*i,-.4,1.3),(-2.62-.09*i,-2.2,.25),e],g)
        if i==0: pass
    for i,w in enumerate(wP):
        s=M@Vector((.5+.1*i,-.3,.18)); setw(w,[s,(.75+.1*i,.1,1.35),(.85+.12*i,-.15,.6),(1.0+.5*i,-.45,1.35),BP+Vector((-.37+.75*i,.05*(1-i)+.0,1.5))])
    # charge
    c=keys(t,[(0,1),(2.4,1),(3.7,.12),(11.6,.12),(13.4,1)])
    for i,b in enumerate(BAR):
        v=u(c*4,i+.05,i+.4) ; low=c<.3; bs=b.node_tree.nodes['Principled BSDF']; col=rgb('#ff5a4a' if low else '#4dffa0'); bs.inputs['Emission Color'].default_value=col; bs.inputs['Emission Strength'].default_value=2.2*v*((.45+.55*((t*2)%1<.6)) if low else 1); bs.inputs['Base Color'].default_value=[mix(rgb('#2a2450')[q],col[q],v) for q in range(4)]
    WIN.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=4*u(c,.2,.6); recol(WIN,'#35506a','#ffd879',u(c,.2,.6))
    good=t<2.35 or t>11.8
    for i,o in enumerate(dots):
        q=(t*1.15+i/14)%1; o.hide_render=not(good and abs(sa-pa)<9)
        tgt=M@Vector((-1.0+2.0*((i*.618)%1),-.6+1.2*((i*.377)%1),.4)); st=sunb.location; o.location=st+(tgt-st)*mix(.17,1,q); o.scale=[1.15-.4*q]*3
    pb=[Vector(b.co) for b in wP[0].data.splines[0].bezier_points]
    for i,o in enumerate(cdots):
        o.hide_render=True
    # face
    sm=keys(t,[(0,1),(2.6,1),(3.3,-1),(11.7,-1),(12.2,1.25)]); op=keys(t,[(0,1),(3.0,1),(3.9,.5),(6.9,.5),(7.1,1),(9.4,1),(11.6,1)])
    for q in(1.1,5.2,10.4,13.1): op*=1-max(0,1-abs(t-q)/.09)
    for i,b in enumerate(mouth.data.splines[0].bezier_points): x=-.16+.08*i; b.co=(x*(1+.12*max(0,sm)),-.49,.77+.09*sm*((x/.16)**2-.5))
    sx_=(sunb.location.x-BP.x)*.012
    dz=.035 if 7<t<9 else 0
    for e,q in eyes: e.scale=(1,1,max(.08,op)); q.location=(max(-.04,min(.04,sx_))+dz*math.cos(t*14),-.035,.03+dz*math.sin(t*14))
    bat.location=BP+Vector((0,0,.22*abs(math.sin(math.pi*u(t,12.3,12.7)*1))+.16*math.sin(math.pi*u(t,13.0,13.35))))
    bat.rotation_euler=(0,.04*math.sin(t*9)*(u(t,12.3,12.5)-u(t,13.6,14)),-.12)
    # cameras
    if t<4.25: q=t; look((-.75+.24*q,-12.4+.12*q,4.3),(.1,.4,2.35),54,(0,.2,2.2))
    elif t<5.75-.02: q=t-4.3; look((-2.5+.2*q,-9.2,4.2),(-.55,-.6,1.35),50,(-.3,-.6,1.2))
    elif t<9: q=t-5.75; look((.4-.1*q,-12.9+.1*q,4.5),(.05,.4,2.3),54,(0,.2,2.2))
    elif t<11.0: 
        q=t-9; c0=M@Vector((0,1.0,.5)); look((-.9+.2*q,-5.8+.1*q,5.9),(-.12,.75,2.95),46,(-.05,1.2,3.1),5)
    elif t<12.2: q=t-11; look((-.7+.25*q,-9.5-.3*q,5.6),(.1,.5,2.75),46,(0,.8,2.9))
    else: k=io(u(t,12.2,14.0)); look((mix(-.3,.7,k),mix(-11.8,-13.0,k),mix(4.7,4.1,k)),(.1,.4,2.35),mix(50,54,k),(0,.2,2.2))
    if t<1.9: L=[]
    if 4.45<t<5.05: L=[('SERVO',mount.matrix_world@(SVL+Vector((0,-.36,-.1))),(1,-1))]
    if 5.2<t<5.73: L=[('ARDUINO UNO',(UL.x+.95,UL.y-.1,.15),(1,1))]
    if 9.55<t<12.0:
        d=sa-pa; v0=int(640-6.1*d); v1=int(640+4.3*d)
        L=[(f'A0: {v0}',M@Vector((-.32,1.15,.42)),(-1,1)),(f'A1: {v1}',M@Vector((.32,1.15,.42)),(1,1))]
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
