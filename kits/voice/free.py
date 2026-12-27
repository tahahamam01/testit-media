"""FREE BACKUP VOICE, no credits: Kokoro (open source, Apache 2.0, runs on this machine in about a minute).
Use it whenever aitopia has no credits or refuses, or today's recording is missing.
  python3 free.py today/day.json      -> writes vo.mp3 and the exact times next to day.json (no cut, no align needed)
Installs itself the first time (pip + 350 MB from GitHub releases) into /tmp/kokoro."""
import os,subprocess,sys
W='/tmp/kokoro'; PY=W+'/venv/bin/python'
if not os.path.exists(W+'/ok'):
    os.makedirs(W,exist_ok=True)
    subprocess.run([sys.executable,'-m','venv',W+'/venv'],check=True)
    subprocess.run([PY,'-m','pip','-q','install','kokoro-onnx','soundfile'],check=True)
    for f in ('kokoro-v1.0.onnx','voices-v1.0.bin'): subprocess.run(['curl','-fsSL','-o',W+'/'+f,'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/'+f],check=True)
    open(W+'/ok','w').close()
if sys.prefix!=W+'/venv': sys.exit(subprocess.call([PY]+sys.argv))
import json,tempfile,numpy as np,soundfile as sf
from kokoro_onnx import Kokoro
S=W; F=os.path.abspath(sys.argv[1]); D=json.load(open(F)); out=os.path.dirname(F); voice='am_michael'; raw=tempfile.mktemp('.wav')
k=Kokoro(S+'/kokoro-v1.0.onnx',S+'/voices-v1.0.bin'); SR=24000; T=0; parts=[]
def fix(t): return t.replace('Test It','Test it').replace("3 a.m!","three A M!")
def say(t,sp=1.0):
    a,_=k.create(fix(t),voice=voice,speed=sp,lang='en-us'); i=np.where(abs(a)>.012)[0]; a=a[max(0,i[0]-600):i[-1]+1800]; return a/max(abs(a).max(),1e-6)*.85
def put(a):
    global T; st=T; parts.append(a); T+=len(a)/SR; g=np.zeros(int(.6*SR),'float32'); parts.append(g); e=T; T+=.6; return [round(st,2),round(e,2)]
O=sorted(D['slots'],key=int)
for s in O: D['slots'][s]['cut']=[put(say(t))+[t] for t in D['slots'][s]['lines']]
t="comment test it, I'll send you the guide."; c=put(say('Comment, test it. I\'ll send you the guide.'))+[t]
for s in O: D['slots'][s]['cut'].append(c)
sf.write(raw,np.concatenate(parts),SR)
subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-ar','44100','-ac','1','-b:a','160k',out+'/vo.mp3'],check=True)
json.dump(D,open(F,'w'),indent=1,ensure_ascii=False); print(voice,round(T,1),'s',[ [x[2],round(x[1]-x[0],2)] for s in O[:3] for x in D['slots'][s]['cut']])
