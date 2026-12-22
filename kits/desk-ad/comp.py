import cv2,numpy as np,subprocess,sys
cv2.setNumThreads(1)
A0,A1=int(sys.argv[1]),int(sys.argv[2])
Q=np.load('quad.npy'); W,H=1080,1920; N=355; rng=np.random.default_rng(1)
cap=cv2.VideoCapture('desk.mp4'); C=[cv2.imread(f'c{i}.png',-1).astype(np.float32) for i in(1,2)]
src=np.float32([[0,0],[1280,0],[1280,720],[0,720]])
ff=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 1080x1920 -r 30 -i - -c:v libx264 -crf 16 -preset veryfast -threads 1 -pix_fmt yuv420p seg{A0:03d}.mp4'.split(),stdin=subprocess.PIPE)
gr=[rng.normal(0,1.6,(H,W,1)).astype(np.float32) for _ in range(6)]
bk=30*.3948
for n in range(N):
    f=cap.read()[1]
    if n<A0: continue
    if n>=A1: break
    q=Q[n]; z=n/N; z=z*z*(3-2*z); s=1.9+.13*z
    cx=q[:,0].mean()+8; oy=H-720*s*1.0+0; 
    M=np.float32([[s,0,W/2-cx*s],[0,s,oy]])
    # neutralise green in bezel spill, then warp
    b=cv2.warpAffine(f,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(np.float32)
    g=b[...,1]; lim=np.maximum(b[...,0],b[...,2])+4; b[...,1]=np.minimum(g,lim)
    t=int(oy)+6; row=cv2.GaussianBlur(b[t:t+24].mean(0,keepdims=True),(0,0),30)
    k=np.linspace(.86,1,t)[:,None,None]; ext=row*k
    a=np.clip((np.arange(t+60)-t)/60,0,1)[:,None,None]; top=np.concatenate([ext,np.repeat(row,60,0)]); b[:t+60]=top*(1-a)+b[:t+60]*a
    scr=cv2.imread(f'fr/{n:04d}.jpg')
    p=(q-q.mean(0))*[1.006,1.008]+q.mean(0); d=np.float32(p*s+[M[0,2],oy])
    PM=cv2.getPerspectiveTransform(src,d)
    sc=cv2.GaussianBlur(cv2.warpPerspective(scr,PM,(W,H),flags=cv2.INTER_AREA),(0,0),.6).astype(np.float32)
    m=cv2.GaussianBlur(cv2.warpPerspective(np.full((720,1280),255,np.uint8),PM,(W,H),flags=cv2.INTER_LINEAR),(0,0),.9)[...,None]/255.
    # room light from the screen
    mean=scr.reshape(-1,3).mean(0)/255.; sm=cv2.resize(m[...,0],(135,240)); gl=cv2.resize(cv2.GaussianBlur(sm,(0,0),22),(W,H))[...,None]
    b*=(.93+gl*mean*.38)
    o=b*(1-m)+(sc*.95+5)*m
    beat=(n/30)/.3948
    for ci,(a0,a1) in enumerate(((-1,18.2),(20,99))):
        al=np.clip((beat-a0)/.5,0,1)*np.clip((a1-beat)/.5,0,1)
        if al>0:
            y0=430; A=C[ci][...,3:]/255*al; o[y0:y0+400]=o[y0:y0+400]*(1-A)+C[ci][...,:3]*A
    o+=gr[n%6]
    ff.stdin.write(np.clip(o,0,255).astype(np.uint8).tobytes())
ff.stdin.close(); ff.wait()
