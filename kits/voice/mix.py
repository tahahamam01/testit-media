"""Voice + music for a Reel.
  python3 mix.py lines vo.mp3                          -> prints each spoken chunk: index, start, end, length
  python3 mix.py mix vo.mp3 music.mp3 plan.json out.m4a
plan.json: {"dur": 15.0, "music_from": 13.7, "lines": [[start, end, at], ...]}
  start/end = seconds inside vo.mp3, at = second of the Reel where that line begins."""
import json, re, subprocess, sys
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True,check=True).stdout)
def chunks(f):
    e=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','silencedetect=noise=-38dB:d=0.22','-f','null','-'],capture_output=True,text=True,check=True).stderr
    D=dur(f); t=0; R=[]
    st=[float(x) for x in re.findall(r'silence_start: (-?[\d.]+)',e)]; en=[float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]
    for i,s in enumerate(st+[D]):
        if s-t>.12: R.append((max(0,round(t-.05,2)),min(D,round(s+.08,2))))
        t=en[i] if i<len(en) else D
    return R
def mix(vo,mu,plan,out):
    p=json.load(open(plan)); D=p['dur']; P=p['lines']; end=0
    for a,b,t in P:
        if b<=a: sys.exit(f'bad line {a}-{b}')
        if t<end-.12: sys.exit(f'line at {t}s starts before the previous one ends ({end:.2f}s)')
        end=t+b-a
    if end>D: sys.exit(f'voice ends at {end:.2f}s, after the Reel ({D}s)')
    F='aresample=44100,aformat=channel_layouts=stereo'; n=len(P)
    f=f'[0:a]aresample=44100,asplit={n}'+''.join(f'[s{i}]' for i in range(n))+';'
    for i,(a,b,t) in enumerate(P): f+=f'[s{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-.04:.3f}:d=0.04,adelay={int(t*1000)}:all=1[p{i}];'
    f+=''.join(f'[p{i}]' for i in range(n))+f'amix={n}:normalize=0:duration=longest,apad,atrim=0:{D},acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-15:TP=-2,{F},asplit[v][k];'
    f+=f'[1:a]atrim=0:{D},asetpts=PTS-STARTPTS,loudnorm=I=-22:TP=-4,{F}[m];[m][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=260[d];'
    f+=f'[v][d]amix=2:normalize=0,alimiter=limit=0.84,afade=t=in:d=0.03,afade=t=out:st={D-.8}:d=0.8[o]'
    subprocess.run(['ffmpeg','-v','error','-y','-i',vo,'-ss',str(p.get('music_from',0)),'-i',mu,'-filter_complex',f,'-map','[o]','-c:a','aac','-b:a','192k',out],check=True); print(out,round(dur(out),2),'s')
if sys.argv[1]=='lines':
    for i,(a,b) in enumerate(chunks(sys.argv[2])): print(i,a,b,round(b-a,2))
else: mix(*sys.argv[2:6])
