import subprocess
P=[(.05,1.72,.05),(2.17,3.4,1.74),(4.43,4.87,3.08),(5.2,6.2,3.6),(7.08,8.35,4.8),(9.25,10.2,6.7),(11.18,12.45,8.02),(13.03,14.4,9.42),(15.07,16.0,11.5),(16.24,16.95,12.44),(17.26,17.88,13.12),(18.62,20.08,13.76),(20.79,22.1,15.24),(22.68,23.9,17.4),(24.84,25.74,19.72),(25.99,27.15,20.8),(27.67,29.2,22.85),(29.44,30.42,24.62),(31.17,32.45,26.12),(32.9,35.32,28.0),(35.93,38.26,30.65)]
D=33.4; f=f'[0:a]aresample=44100,asplit={len(P)}'+''.join(f'[s{i}]' for i in range(len(P)))+';'
for i,(a,b,t) in enumerate(P): f+=f'[s{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,afade=t=out:st={b-a-.04:.3f}:d=0.04,adelay={int(t*1000)}:all=1[p{i}];'
f+=''.join(f'[p{i}]' for i in range(len(P)))+f'amix={len(P)}:normalize=0:duration=longest,apad,atrim=0:{D},acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-15:TP=-2,aresample=44100,aformat=channel_layouts=stereo,asplit[v][k];'
f+=f'[1:a]atrim=0:{D},asetpts=PTS-STARTPTS,loudnorm=I=-23:TP=-4,aresample=44100,aformat=channel_layouts=stereo[m];[m][k]sidechaincompress=threshold=0.03:ratio=5:attack=15:release=260[d];[v][d]amix=2:normalize=0,alimiter=limit=0.84,afade=t=in:d=0.03,afade=t=out:st={D-.8}:d=0.8[o]'
subprocess.run(['ffmpeg','-v','error','-y','-i','vo.mp3','-ss','13.71','-i','../mg/t262.mp3','-filter_complex',f,'-map','[o]','-c:a','aac','-b:a','192k','aud.m4a'],check=True)
