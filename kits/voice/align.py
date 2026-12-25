"""Finds every line by its words, not by its length, and corrects the times that day.py cut wrote.
  pip install pocketsphinx (its speech model is inside the package)
  python3 align.py today/day.json raw.mp3      (after: day.py cut)
Prints CHANGED for every line that cut had wrong. An unknown word stops it: add its sounds to P."""
import json, re, subprocess, sys
from pocketsphinx import Decoder
P={'servos':'S ER V OW Z','servo':'S ER V OW','millis':'M IH L IY S','ew':'IY UW'}
f,raw=sys.argv[1:3]; J=json.load(open(f)); S=J['slots']
L=[c for s in sorted(S,key=int) for c in S[s]['cut'][:-1]]
words=lambda l:re.sub(r"[^a-z' ]",' ',re.sub(r'\[.*?\]',' ',l.lower())).split()
d=Decoder(samprate=16000,bestpath=False,beam=1e-80,wbeam=1e-60,pbeam=1e-80,loglevel='FATAL')
miss={w for c in L for w in words(c[2]) if d.lookup_word(w) is None}
if miss-set(P): sys.exit(f'add the sounds of these words to P: {miss-set(P)}')
for w in miss: d.add_word(w,P[w],True)
b=subprocess.run(['ffmpeg','-v','error','-i',raw,'-ac','1','-ar','16000','-f','s16le','-'],capture_output=True,check=True).stdout
d.set_align_text(' '.join(w for c in L for w in words(c[2])))
d.start_utt(); d.process_raw(b,full_utt=True); d.end_utt()
if not d.hyp(): sys.exit('the recording does not match the text: listen to it, do not use it')
G=[(s.start_frame/100,s.end_frame/100) for s in d.seg() if not s.word.startswith(('<','[','++'))]
if len(G)!=sum(len(words(c[2])) for c in L): sys.exit('some words were not found: do not use it')
i=0; T=[]
for c in L: n=len(words(c[2])); T.append((G[i][0],G[i+n-1][1])); i+=n
bad=0
for k,(c,(a,e)) in enumerate(zip(L,T)):
    lo=(T[k-1][1]+a)/2 if k else 0; hi=(e+T[k+1][0])/2 if k+1<len(T) else e+.1
    a,e=round(max(lo,a-.08),2),round(min(hi,e+.1),2)
    if abs(a-c[0])>.25 or abs(e-c[1])>.25: bad+=1; print('CHANGED',c[:2],'->',[a,e],c[2])
    c[0],c[1]=a,e
json.dump(J,open(f,'w'),indent=1,ensure_ascii=False); print(len(L),'lines,',bad,'changed')
