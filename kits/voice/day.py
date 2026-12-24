"""One recording for the whole day.
  python3 day.py text  day.json            -> prints the text to generate (and its length)
  python3 day.py cut   day.json raw.mp3    -> finds every line, writes vo.mp3 (ending added) and the times into day.json
  python3 day.py plan  day.json SLOT       -> prints the lines of one Reel with their times in vo.mp3
day.json: {"date": "2026-12-25", "slots": {"1": {"type": "", "idea": "", "hook": "", "lines": ["short line.", ...]}, ...}}"""
import json, os, re, subprocess, sys
H=os.path.dirname(os.path.abspath(__file__)); sys.argv, A = [sys.argv[0],'none'], sys.argv
src=open(os.path.join(H,'mix.py')).read().split("if sys.argv[1]=='lines'")[0]; exec(src)
cmd,f=A[1],A[2]; J=json.load(open(f)); S=J['slots']; order=sorted(S,key=int)
L=[(s,i,t) for s in order for i,t in enumerate(S[s]['lines'])]
if cmd=='text':
    T='[casual] '+' [long pause] '.join(' [pause] '.join(S[s]['lines']) for s in order); print(T); print(len(T),'characters',len(L),'lines',file=sys.stderr)
elif cmd=='cut':
    raw=A[3]; C=chunks(raw); n,m=len(C),len(L)
    if n<m: sys.exit(f'only {n} chunks for {m} lines: two lines run together, cut by hand')
    w=lambda t:max(2,len(re.sub(r'\[.*?\]','',t)))
    k=sum(b-a for a,b in C)/sum(w(t)+4 for *_,t in L); INF=1e9
    best=[[INF]*(m+1) for _ in range(n+1)]; back={}; best[0][0]=0
    for j in range(1,m+1):
        e=(w(L[j-1][2])+4)*k
        for i in range(j,n+1):
            for q in range(max(j-1,i-6),i):
                if best[q][j-1]>=INF: continue
                d=sum(b-a for a,b in C[q:i]); inner=sum(max(0,C[x+1][0]-C[x][1]-.35) for x in range(q,i-1))
                gap=max(0,.9-(C[q][0]-C[q-1][1])) if q else 0
                v=best[q][j-1]+((d-e)/(.3+.3*e))**2+3*inner+1.5*gap
                if v<best[i][j]: best[i][j]=v; back[i,j]=q
    i,T=n,[]
    for j in range(m,0,-1): q=back[i,j]; T.append((C[q][0],C[i-1][1])); i=q
    T.reverse(); D=dur(raw); d=os.path.dirname(os.path.abspath(f)); cta=os.path.join(H,'cta.mp3')
    subprocess.run(['ffmpeg','-v','error','-y','-i',raw,'-i',cta,'-filter_complex','[0:a]aresample=44100,aformat=channel_layouts=mono[a];[1:a]aresample=44100,aformat=channel_layouts=mono[b];[a][b]concat=n=2:v=0:a=1','-b:a','128k',os.path.join(d,'vo.mp3')],check=True)
    for s in order: S[s]['cut']=[]
    for (s,_,t),(a,b) in zip(L,T): S[s]['cut'].append([round(a,2),round(b,2),t])
    c=chunks(cta)
    for s in order: S[s]['cut'].append([round(D+c[0][0],2),round(D+c[-1][1],2),"comment test it, I'll send you the guide."])
    json.dump(J,open(f,'w'),indent=1,ensure_ascii=False)
if cmd in('cut','plan'):
    for s in order if cmd=='cut' else [A[3]]:
        print('slot',s,S[s].get('type',''),'|',S[s].get('idea',''))
        for a,b,t in S[s]['cut']: print(f'  {a:7.2f} {b:7.2f} {b-a:5.2f}s  {t}')
