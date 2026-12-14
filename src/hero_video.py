# Regenerate the hero loop: run from repo root with `python3 src/hero_video.py`, then encode media/hero.webm with ffmpeg (libvpx-vp9 crf 40).
import subprocess, numpy as np
from PIL import Image, ImageEnhance
W,H,FPS=1280,720,24
SEG,FADE=2.6,0.9
# (file, focus box as fractions x0,y0,x1,y1) -> fit 16:9 around box
items=[
 ('eafc-25/cover',(0.25,0.28,1.0,1.0)),
 ('fifa-23/new-freekick',(0,0.05,1,0.95)),
 ('sky-link/shot-2',(0,0,1,1)),
 ('mages-and-taverns/play-3',(0,0.12,1,0.85)),
 ('nhl-21/conversation-1',(0.35,0,1,1)),
 ('the-sandbox/cover',(0,0.35,1,1.0)),
 ('eafc-24/cover',(0.15,0.25,0.85,1.0)),
 ('monster-console/screen',(0.05,0.12,0.95,0.62)),
 ('talks/eva',(0,0.1,1,0.9)),
 ('selfie-printer/hardware',(0.05,0,0.95,1)),
]
def prep(f,box):
    im=Image.open(f'images/{f}.jpg').convert('RGB')
    w,h=im.size; x0,y0,x1,y1=box[0]*w,box[1]*h,box[2]*w,box[3]*h
    bw,bh=x1-x0,y1-y0; cx,cy=(x0+x1)/2,(y0+y1)/2
    if bw/bh>16/9: bh=bw*9/16
    else: bw=bh*16/9
    bw=min(bw,w); bh=min(bh,h); bw=min(bw,bh*16/9); bh=bw*9/16
    cx=min(max(cx,bw/2),w-bw/2); cy=min(max(cy,bh/2),h-bh/2)
    c=im.crop((round(cx-bw/2),round(cy-bh/2),round(cx+bw/2),round(cy+bh/2))).resize((int(W*1.12),int(H*1.12)),Image.LANCZOS)
    c=ImageEnhance.Color(c).enhance(0.75)
    return c
imgs=[prep(f,b) for f,b in items]
n=len(imgs); T=n*SEG; N=round(T*FPS)
def frame_of(i,t):
    # motion window for image i: [i*SEG-FADE, (i+1)*SEG], wrapped
    start=i*SEG-FADE; L=SEG+FADE
    p=((t-start)%T)/L; p=min(max(p,0),1)
    im=imgs[i]; IW,IH=im.size
    z=1.0+0.08*p if i%2==0 else 1.08-0.08*p     # zoom in / out alternately
    cw,ch=IW/z/1.12*1.0, IH/z/1.12
    dx=(IW-cw)*(0.5+(0.18*(p-0.5) if i%3 else -0.18*(p-0.5)))
    dy=(IH-ch)*0.5
    return im.resize((W,H),Image.BILINEAR,box=(dx,dy,dx+cw,dy+ch))
cmd=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
     '-c:v','libx264','-preset','slow','-crf','30','-pix_fmt','yuv420p','-movflags','+faststart','-an','media/hero.mp4']
pr=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for k in range(N):
    t=k/FPS; i=int(t//SEG)%n; local=t-i*SEG
    a=np.asarray(frame_of(i,t),dtype=np.float32)
    if local>SEG-FADE:
        j=(i+1)%n; w=(local-(SEG-FADE))/FADE; w=w*w*(3-2*w)
        a=a*(1-w)+np.asarray(frame_of(j,t),dtype=np.float32)*w
    pr.stdin.write(a.astype(np.uint8).tobytes())
    if k==round(1.0*FPS): Image.fromarray(a.astype(np.uint8)).save('media/hero.jpg',quality=80)
pr.stdin.close(); pr.wait(); print('frames',N,'dur',T)
