import cv2, numpy as np
from PIL import Image, ImageFilter
SRC='/home/claude/football-manager-live/docs/research/refs-fm/special-editions-ref.png'; OUT='/home/claude/agents/r14/cards/art/cards/'
im=np.array(Image.open(SRC).convert('RGB'))
X=[(108,286),(368,545),(622,805),(884,1063)]; Y=[(840+108,840+340),(840+380,840+612)]
names=[['gold','neon','prism','hero'],['rare','inform','chrome','mecha']]
for r,(y0,y1) in enumerate(Y):
  for c,(x0,x1) in enumerate(X):
    a=im[y0:y1,x0:x1].copy(); h,w=a.shape[:2]
    # 4x Lanczos, then unsharp
    big=np.array(Image.fromarray(a).resize((w*4,h*4),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=2,percent=80,threshold=2)))
    H,W=big.shape[:2]
    m=np.zeros((H,W),np.uint8)
    # the panel (photo, name, stats, badges): inside the frame
    cv2.rectangle(m,(int(W*.105),int(H*.088)),(int(W*.895),int(H*.885)),255,-1)
    pts=np.array([[int(W*.12),int(H*.88)],[int(W*.88),int(H*.88)],[int(W*.5),int(H*.95)]]); cv2.fillPoly(m,[pts],255)
    # fill: a smooth panel rebuilt from the panel's own colour just inside the frame (top corners and left/right edges), a little darker at the bottom
    def smp(fx,fy,r=10): x,y=int(W*fx),int(H*fy); return big[y-r:y+r,x-r:x+r].reshape(-1,3).astype(np.float32).mean(0)
    top=(smp(.13,.09)+smp(.87,.09))/2; mid=(smp(.12,.45)+smp(.88,.45))/2; bot=(smp(.12,.80)+smp(.88,.80))/2*.85
    yy=np.linspace(0,1,H)[:,None]; g=np.where(yy<.45,top+(mid-top)*(yy/.45)[...,None][:,0],mid+(bot-mid)*((yy-.45)/.55)[...,None][:,0])
    f=np.repeat(g[:,None,:],W,1)
    # a soft centre light, like the reference's studio glow
    xx=np.linspace(-1,1,W)[None,:]; yv=np.linspace(-1,1,H)[:,None]; L=np.exp(-((xx*1.3)**2+((yv+.35)*1.6)**2))[...,None]
    f=np.clip(f+L*28,0,255)
    mb=cv2.GaussianBlur(m,(0,0),10).astype(np.float32)[...,None]/255
    out=(big*(1-mb)+f*mb).astype(np.uint8)
    Image.fromarray(out).save(OUT+f'ref-{names[r][c]}.webp',quality=92); print(names[r][c],out.shape)
