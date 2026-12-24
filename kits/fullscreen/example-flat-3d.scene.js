import * as T from 'three';
const R=new T.WebGLRenderer({canvas:document.getElementById('c'),antialias:true,preserveDrawingBuffer:true});
R.setSize(1080,1920,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;
const S=new T.Scene(),cam=new T.PerspectiveCamera(22,1080/1920,10,200);S.background=new T.Color();S.fog=new T.Fog(0,38,75);
const hemi=new T.HemisphereLight('#ffffff','#dfe8ee',2.1);S.add(hemi);
const sun=new T.DirectionalLight('#fff',2.2);sun.position.set(-7,14,5);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);sun.shadow.radius=7;sun.shadow.bias=-.0006;sun.shadow.normalBias=.03;
Object.assign(sun.shadow.camera,{left:-10,right:10,top:10,bottom:-10,near:1,far:40});S.add(sun);
const M=(c,o={})=>new T.MeshStandardMaterial({color:c,roughness:.55,...o});
const cv=(w,h,f)=>{const c=document.createElement('canvas');c.width=w;c.height=h;f(c.getContext('2d'));const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t};
// floor: colour + dots + shadow
const dotT=cv(128,128,x=>{x.fillStyle='#fff';x.beginPath();x.arc(64,64,8,0,7);x.fill()});dotT.wrapS=dotT.wrapT=T.RepeatWrapping;dotT.repeat.set(160,160);
const dotM=new T.MeshBasicMaterial({map:dotT,transparent:true,depthWrite:false});
const pl=(m,y,r)=>{const p=new T.Mesh(new T.PlaneGeometry(160,160),m);p.rotation.x=-Math.PI/2;p.position.y=y;p.renderOrder=r;S.add(p);return p};
pl(dotM,-.03,-2);const shM=new T.ShadowMaterial({opacity:.2,color:'#0b3040',depthWrite:false});pl(shM,-.02,-1).receiveShadow=true;
const W=new T.Group();S.add(W);
const add=(geo,m,x,y,z,p=W)=>{const o=new T.Mesh(geo,m);o.position.set(x,y,z);o.castShadow=o.receiveShadow=true;p.add(o);return o};
const rr=(w,d,r)=>{const s=new T.Shape(),a=w/2,b=d/2;s.moveTo(-a+r,-b);s.lineTo(a-r,-b);s.quadraticCurveTo(a,-b,a,-b+r);s.lineTo(a,b-r);s.quadraticCurveTo(a,b,a-r,b);s.lineTo(-a+r,b);s.quadraticCurveTo(-a,b,-a,b-r);s.lineTo(-a,-b+r);s.quadraticCurveTo(-a,-b,-a+r,-b);return s};
const box=(w,h,d,m,x,y,z,r=.06,p=W)=>{const g=new T.ExtrudeGeometry(rr(w,d,r),{depth:h,bevelEnabled:false,curveSegments:8});g.rotateX(-Math.PI/2);return add(g,m,x,y,z,p)};
const cyl=(r,h,m,x,y,z,p=W,r2=r)=>add(new T.CylinderGeometry(r2,r,h,40),m,x,y+h/2,z,p);
const lab=(txt,w,h,x,y,z,col,size,p=W)=>{const t=cv(w*120,h*120,c=>{c.fillStyle=col;c.font=`800 ${size*120}px I`;c.textAlign='center';c.textBaseline='middle';c.fillText(txt,w*60,h*60)});const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:t,transparent:true,depthWrite:false,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-8}));m.rotation.x=-Math.PI/2;m.position.set(x,y,z);m.renderOrder=3;p.add(m);return m};
const INK='#1b2026',G='#c3ccd4';
// ---- Uno. real mm positions: px(mm), pz(mm)
const UZ=2.55,px=m=>(m-34.3)/10,pz=m=>UZ+(26.65-m)/10;
box(6.86,.16,5.33,M('#0aa0c0'),0,.25,UZ,.2);
for(const[a,b]of[[14,50.8],[15.2,2.5],[66,17.8],[66,45.7]]){cyl(.17,.26,M('#e8edf1'),px(a),0,pz(b))}
box(1.6,1.05,1.2,M(G,{metalness:.3,roughness:.35}),px(2),.41,pz(38),.06);
box(1.4,1.05,.9,M(INK),px(4),.41,pz(7.5),.08);
const hd=(a,b,y)=>box((b-a)/10+.26,.82,.27,M(INK),px((a+b)/2),.41,pz(y),.03);
hd(18.8,41.66,50.8);hd(45.72,63.5,50.8);hd(27.94,45.72,2.54);hd(50.8,63.5,2.54);
const hole=(x,y)=>add(new T.BoxGeometry(.11,.01,.11),M('#6c7681'),px(x),1.235,pz(y));
const D=n=>n<8?63.5-2.54*n:41.66-2.54*(n-8);
for(let n=0;n<18;n++)hole(D(n),50.8);for(let i=0;i<8;i++)hole(27.94+2.54*i,2.54);for(let i=0;i<6;i++)hole(50.8+2.54*i,2.54);
box(3.5,.36,.75,M(INK),px(46),.41,pz(17),.04);for(let i=0;i<14;i++)for(const s of[-1,1])add(new T.BoxGeometry(.09,.2,.08),M(G),px(46)-1.63+i*.25,.5,pz(17)+s*.42);
cyl(.22,.35,M(G,{metalness:.3}),px(19),.41,pz(19));cyl(.22,.35,M(G,{metalness:.3}),px(19),.41,pz(27));
lab('UNO',1.7,.8,px(45),.43,pz(30),'#fff',.62);
const pl2=(t,x,y)=>lab(t,.9,.4,px(x),.43,pz(y),'#fff',.27);
pl2('13',D(13),46.6);pl2('GND',D(14)-3.6,46.6);pl2('9',D(9),46.6);pl2('5V',37.4,6.8);pl2('GND',43.3,6.8);
// ---- breadboard
const p=.36,BX=-1.75,BZ=-2.95,cx=i=>BX+(i-4.5)*p,rz=j=>BZ+(j<4?(j-4.1):(j-2.9))*p; // rows 0-3 upper, 4-7 lower
box(4,.6,3.5,M('#fbfcfd'),BX,0,BZ,.14);box(4,.01,.2,M('#d5dde4'),BX,.6,BZ,.02);
const hg=new T.BoxGeometry(.13,.01,.13),hm=M('#5b6570');for(let i=0;i<10;i++)for(let j=0;j<8;j++)add(hg,hm,cx(i),.605,rz(j));
// LED anode col 6, cathode col 7, row 4. resistor col 2 -> col 6, row 5. wires row 7
const leg=(x,z)=>cyl(.035,.75,M(G,{metalness:.4}),x,.55,z);
leg(cx(6),rz(4));leg(cx(7),rz(4));
const LX=(cx(6)+cx(7))/2,LZ=rz(4),ledM=new T.MeshStandardMaterial({color:'#ff3140',roughness:.25,emissive:'#ff1020',emissiveIntensity:0});
cyl(.5,.12,ledM,LX,1.2,LZ);cyl(.42,.55,ledM,LX,1.3,LZ);const dm=add(new T.SphereGeometry(.42,40,20,0,7,0,Math.PI/2),ledM,LX,1.85,LZ);
const gl=new T.Sprite(new T.SpriteMaterial({map:cv(256,256,x=>{const q=x.createRadialGradient(128,128,0,128,128,128);q.addColorStop(0,'rgba(255,50,60,.75)');q.addColorStop(.4,'rgba(255,50,60,.25)');q.addColorStop(1,'rgba(255,50,60,0)');x.fillStyle=q;x.fillRect(0,0,256,256)}),transparent:true,depthWrite:false,depthTest:false}));gl.position.set(LX,1.7,LZ);gl.renderOrder=5;W.add(gl);
const lp=new T.PointLight('#ff3040',0,7,1.6);lp.position.set(LX,2.7,LZ);S.add(lp);
const tube=(pts,r,c,ten=.5)=>add(new T.TubeGeometry(new T.CatmullRomCurve3(pts.map(q=>new T.Vector3(...q)),false,'catmullrom',ten),120,r,12),typeof c=='string'?M(c):c,0,0,0);
const RZ=rz(5)+.08;tube([[cx(2),.55,RZ],[cx(2)+.02,.95,RZ],[cx(2)+.3,1,RZ],[cx(6)-.3,1,RZ],[cx(6)-.02,.95,RZ],[cx(6),.55,RZ]],.035,M(G,{metalness:.4}),.2);
const rb=add(new T.CapsuleGeometry(.15,.62,8,24),M('#e6c48c'),(cx(2)+cx(6))/2,1,RZ);rb.rotation.z=Math.PI/2;
[['#d5202c',-.27],['#d5202c',-.12],['#7a4420',.03],['#d9a520',.27]].forEach(([c,x])=>{const q=add(new T.CylinderGeometry(.156,.156,.075,24),M(c),(cx(2)+cx(6))/2+x,1,RZ);q.rotation.z=Math.PI/2});
lab('LED',1.2,.5,cx(8)+.12,.62,rz(2)-.18,'#1b2026',.4);lab('220 Ω',1.4,.5,cx(3),.62,rz(1)+.18,'#1b2026',.34);
// jumper wires with end plugs
const plug=(x,y,z)=>cyl(.09,.5,M(INK),x,y,z);
const HY=1.2;
const wire=(pts,c)=>tube(pts,.085,c,.45);
plug(cx(2),.6,rz(7));plug(px(D(13)),HY,pz(50.8));
wire([[cx(2),1.05,rz(7)],[cx(2),1.7,rz(7)+.25],[(cx(2)+px(D(13)))/2,2.3,-.95],[px(D(13)),2.1,pz(50.8)-.25],[px(D(13)),1.65,pz(50.8)]],'#ff9d1e');
plug(cx(7),.6,rz(7));plug(px(D(14)),HY,pz(50.8));
wire([[cx(7),1.05,rz(7)],[cx(7),1.6,rz(7)+.22],[(cx(7)+px(D(14)))/2,2.0,-.95],[px(D(14)),1.95,pz(50.8)-.25],[px(D(14)),1.65,pz(50.8)]],'#2a3038');
// ---- servo
const SX=2.45,SZ=-2.9,blue=M('#2f6bff',{roughness:.4});
box(1.55,2.3,2.9,blue,SX,0,SZ,.1);box(1.55,.25,4,blue,SX,1.55,SZ,.1);
for(const s of[-1,1])add(new T.CylinderGeometry(.14,.14,.01,20),M('#fff'),SX,1.81,SZ+s*1.72);
cyl(.72,.42,blue,SX,2.3,SZ-.65);cyl(.3,.42,blue,SX,2.3,SZ+.25);cyl(.24,.25,M('#fff'),SX,2.72,SZ-.65);
lab('servo',1.4,.6,SX,2.32,SZ+.95,'#fff',.44);
const horn=new T.Group();horn.position.set(SX,2.9,SZ-.65);W.add(horn);
{const s=new T.Shape();s.absarc(0,0,.4,-Math.PI/2,Math.PI/2,true);s.lineTo(-0.02,.4);s.moveTo(0,.4);}
box(2,.2,.44,M('#ffffff'),.85,0,0,.21,horn);cyl(.42,.24,M('#ffffff'),0,0,0,horn);cyl(.12,.05,M(INK),0,.24,0,horn);for(let i=0;i<4;i++)cyl(.06,.012,M('#8a949e'),.75+i*.32,.2,0,horn);
box(.5,.24,.44,M('#ff2bd6'),1.75,.02,0,.2,horn);
const SE=SZ+1.4,y0=.5; // cable end: signal, 5V, gnd
plug(px(D(9)),HY,pz(50.8));
wire([[SX-.2,y0,SE],[SX-.2,.55,SE+.5],[SX-.75,1.5,-.95],[px(D(9))+.35,2.1,-.55],[px(D(9)),2.1,pz(50.8)-.25],[px(D(9)),1.65,pz(50.8)]],'#ff9d1e');
const X1=3.85,X2=4.2,Z1=5.75,Z2=6.05;
plug(px(38.1),HY,pz(2.54));plug(px(40.64),HY,pz(2.54));
wire([[SX,y0,SE],[SX,.4,SE+.35],[SX+.4,.2,SE+.7],[X1-.3,.12,SE+.85],[X1,.12,SE+1.3],[X1,.12,2],[X1,.12,Z1-.5],[X1-.4,.12,Z1],[2,.12,Z1],[px(38.1)+.45,.5,Z1],[px(38.1),1.6,Z1-.3],[px(38.1),2,pz(2.54)+.15],[px(38.1),1.65,pz(2.54)]],'#e5303f');
wire([[SX+.2,y0,SE],[SX+.2,.4,SE+.2],[SX+.6,.2,SE+.42],[X2-.35,.12,SE+.5],[X2,.12,SE+.95],[X2,.12,2],[X2,.12,Z2-.5],[X2-.4,.12,Z2],[2.4,.12,Z2],[px(40.64)+.55,.5,Z2],[px(40.64)+.04,1.5,Z2-.35],[px(40.64),2,pz(2.54)+.2],[px(40.64),1.65,pz(2.54)]],'#2a3038');
// st: el,az (deg), d, tx,tz,ty, oy (screen offset px), k extrude, bg, dot, led, ang
window.render3=st=>{const e=st.el*Math.PI/180,a=st.az*Math.PI/180,k=Math.max(.03,st.k);W.scale.y=k;
 const t=new T.Vector3(st.tx,st.ty,st.tz);cam.position.set(t.x+st.d*Math.cos(e)*Math.sin(a),t.y+st.d*Math.sin(e),t.z+st.d*Math.cos(e)*Math.cos(a));
 cam.up.set(-Math.sin(e)*Math.sin(a),Math.cos(e),-Math.sin(e)*Math.cos(a));cam.lookAt(t);cam.setViewOffset(1080,1920,0,-st.oy,1080,1920);
 S.background.set(st.bg);S.fog.color.set(st.bg);dotM.color.set(st.dot);S.fog.near=st.d+4;S.fog.far=st.d+42;
 sun.intensity=2.0;shM.opacity=.24*Math.min(1,k*2);
 ledM.emissiveIntensity=st.led*1.5;gl.material.opacity=st.led;gl.scale.set(5,5/ k**0,1);gl.scale.setScalar(4.6);gl.position.y=1.7;gl.scale.y=4.6/k>1e3?4.6:4.6; lp.intensity=st.led*26*k;lp.position.y=2.7*k+.3;
 horn.rotation.y=st.ang*Math.PI/180;R.render(S,cam)};
