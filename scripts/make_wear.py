"""旧化贴图 assets/tex/wear.avif（1024，可平铺）：R=流痕三条带(檐下长流痕/窗台下流痕/墙根返潮) G=斑渍 B=裂纹。来源 ambientCG（CC0），裂纹为程序生成"""
import numpy as np,os
from PIL import Image
from scipy.ndimage import gaussian_filter as G,map_coordinates
from scipy.spatial import cKDTree
R='data/cache/raw/';N=1024
ld=lambda n:np.asarray(Image.open(f'{R}{n}/opacity.jpg').convert('L'),np.float32)/255
fit=lambda a,h:np.asarray(Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).resize((N,h),Image.LANCZOS),np.float32)/255
r=np.zeros((N,N),np.float32);r[:384]=fit(ld('Leaking001')**.85*1.1,384);r[384:768]=fit(ld('Leaking003'),384);r[768:]=fit(ld('Leaking008')*1.5,256)
g=ld('SurfaceImperfections001');g=np.clip((g-np.percentile(g,2))/(np.percentile(g,99)-np.percentile(g,2)),0,1)
rng=np.random.default_rng(8);ns=lambda s:(lambda a:(a-a.min())/(a.max()-a.min()))(G(rng.standard_normal((N,N)).astype(np.float32),s,mode='wrap'))
y,x=np.mgrid[0:N,0:N].astype(np.float32);wx=(ns(26)-.5)*150+(ns(7)-.5)*34;wy=(ns(26)-.5)*150+(ns(7)-.5)*34
def cr(n,w):
    p=rng.random((n,2))*N;P=np.concatenate([p+[i*N,j*N] for i in(-1,0,1) for j in(-1,0,1)]);d,_=cKDTree(P).query(np.c_[((x+wx)%N).ravel(),((y+wy)%N).ravel()],k=2,workers=4);e=(d[:,1]-d[:,0]).reshape(N,N);return np.clip(1-e/w,0,1)
b=np.maximum(cr(9,2.6)*np.clip((ns(60)-.42)*7,0,1),cr(60,2.2)*np.clip((ns(50)-.66)*9,0,1)*.8)
Image.fromarray((np.stack([r,g,b],-1)*255).clip(0,255).astype(np.uint8)).save('assets/tex/wear.avif',quality=78,subsampling='4:4:4',speed=5);print(os.path.getsize('assets/tex/wear.avif')>>10,'KB',r.mean(),g.mean(),b.mean())
