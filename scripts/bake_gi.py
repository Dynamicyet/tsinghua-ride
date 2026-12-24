"""光照探针烘焙：data/cache/hf.npz + assets/presets.json → assets/gi/*.avif。用法：bake_gi.py [时段...]"""
import ctypes,json,os,subprocess,sys,time,numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter
so='data/cache/gi.so'
if not os.path.exists(so) or os.path.getmtime(so)<os.path.getmtime('scripts/gi.c'):subprocess.check_call(['gcc','-O3','-march=native','-ffast-math','-shared','-fPIC','-o',so,'scripts/gi.c','-lm','-lpthread'])
lib=ctypes.CDLL(os.path.abspath(so));Z=np.load('data/cache/hf.npz');hf=Z['hf'];H,W=hf.shape;ox,oy=Z['origin'];tr=Z['trees'];PR=json.load(open('assets/presets.json'))
DIM={0:(13.5,2.7,4.0),1:(11.5,2.9,5.4),2:(20,4.2,3.6),3:(8.5,.3,1.6),4:(15,.7,4.6),5:(10.5,1.5,4.9),6:(6.8,1.7,3.2)}
LEAF={'autumn':(.50,.36,.10),'green':(.20,.26,.07),'snow':(.3,.29,.28)}
def canopy(season):
    cb=np.full((H,W),99,np.float32);ct=np.zeros((H,W),np.float32);cd=np.zeros((H,W),np.float32)
    for x,y,sp,sc,_ in tr:
        h,b,r=DIM[int(sp)];h*=sc;b*=sc;r*=sc;X,Y=x-ox,y-oy;R=int(r)+2;i0,j0=int(X)-R,int(Y)-R;i0=max(0,i0);j0=max(0,j0)
        yy,xx=np.mgrid[j0:min(H,j0+2*R+1),i0:min(W,i0+2*R+1)];q=1-((xx+.5-X)**2+(yy+.5-Y)**2)/(r*r);m=q>0;q=np.sqrt(np.clip(q,0,1));mid=(h+b)/2;hh=(h-b)/2
        if int(sp) in(3,4):top=b+(h-b)*q;bot=np.full_like(q,b)
        else:top=mid+hh*q;bot=mid-hh*q
        s=(slice(yy[0,0],yy[-1,0]+1),slice(xx[0,0],xx[0,-1]+1));de=.32 if sp not in(3,4) else .8
        if season=='snow' and sp not in(3,4):de=.05
        ct[s]=np.where(m,np.maximum(ct[s],top),ct[s]);cb[s]=np.where(m,np.minimum(cb[s],bot),cb[s]);cd[s]=np.where(m,np.maximum(cd[s],de),cd[s])
    return cb,ct,cd
WALL=np.array([(136,82,66),(120,118,116),(158,104,86),(190,184,174),(120,130,138),(200,196,188),(186,176,160)],np.float32)
lin=lambda c:(np.asarray(c)/255.)**2.2*255
hz=np.array([1.5*(2**(.5+.9*i)-1) for i in range(6)],np.float32);CELL=4;nx,ny,nz=W//CELL,H//CELL,6;RAYS=int(os.environ.get('RAYS',160))
def fill(a,bad):
    for _ in range(14):
        if not bad.any():break
        w=uniform_filter((~bad).astype(np.float32),(1,3,3),mode='nearest');v=np.stack([uniform_filter(np.where(bad,0,a[...,c]),(1,3,3),mode='nearest') for c in range(a.shape[-1])],-1)
        n=bad&(w>.05);a[n]=v[n]/w[n][:,None];bad=bad&~n
    return a
def tile(a):return np.concatenate([np.concatenate([a[r*3+c][::-1] for c in range(3)],1) for r in range(2)],0)
def save(n,a):Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f'assets/gi/{n}.avif',quality=82,subsampling='4:4:4',speed=6);return os.path.getsize(f'assets/gi/{n}.avif')>>10
for k in sys.argv[1:] or PR:
    p=PR[k];t0=time.time();cb,ct,cd=canopy(p['season']);snow=p['season']=='snow'
    g=np.zeros((H,W,3),np.float32);g[:]=lin((140,136,128));g[Z['asph']]=lin((92,91,90));g[Z['grass']]=lin((104,104,52) if p['season']=='autumn' else (84,104,46));g[Z['water']]=lin((40,48,46))
    if snow:g[:]=205;g[Z['asph']]=110;g[Z['water']]=60
    st=np.concatenate([[0],Z['style']])[Z['bid']];wl=lin(WALL)[st];roof=wl
    vis=np.zeros((nz,ny,nx,4),np.float32);bL=np.zeros((nz,ny,nx,3),np.float32);bD=np.zeros_like(bL)
    par=np.array([*p['sunDir'],*p['sunE'],*p['Lz'],*p['Lh'],*LEAF[p['season']]],np.float32);f=lambda a:a.ctypes.data_as(ctypes.c_void_p)
    ga=np.ascontiguousarray(g.astype(np.uint8));wa=np.ascontiguousarray(wl.astype(np.uint8))
    lib.bake(W,H,nx,ny,nz,ctypes.c_float(CELL),RAYS,4,f(hf),f(cb),f(ct),f(cd),f(ga),f(wa),f(hz),f(par),f(vis),f(bL),f(bD))
    bad=vis[...,0]<0;vis=fill(vis,bad.copy());bL=fill(bL,bad.copy());bD=fill(bD,bad.copy())
    mx=float(np.percentile(bL,99.9));p['giScale']=mx;n=0
    n+=save(k+'_v',tile(vis[...,1:]/3+.5));n+=save(k+'_a',tile(np.repeat(vis[...,:1]*2,3,-1)));n+=save(k+'_l',tile(np.sqrt(np.clip(bL/mx,0,1))));n+=save(k+'_d',tile(np.clip(bD,-2,2)/4+.5))
    print(k,'%.0fs'%(time.time()-t0),'反弹上限%.2f'%mx,'地面层平均天空可见度%.2f'%(vis[0][~bad[0]][:,0].mean()*2),'反弹均值',bL[0].mean((0,1)).round(3),n,'KB',flush=True)
q=json.load(open('assets/presets.json'))
for k in PR:
    if 'giScale' in PR[k]:q[k]['giScale']=PR[k]['giScale']
json.dump(q,open('assets/presets.json','w'),ensure_ascii=False,indent=1)
