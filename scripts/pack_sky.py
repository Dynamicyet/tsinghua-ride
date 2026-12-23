"""HDRI → assets/sky/*.avif（4096 宽、俯仰 -8°~90°、伽马 1/3 编码、去掉太阳本体）+ assets/presets.json（太阳方向/照度、天空均值）"""
import json,math,sys,os,numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates,gaussian_filter
from presets import PRESETS
W,H=4096,1115;LO=-8.0;out=json.load(open('assets/presets.json')) if os.path.exists('assets/presets.json') else {}
for k,p in PRESETS.items():
    if sys.argv[1:] and k not in sys.argv[1:]:continue
    a=np.load(f"data/cache/raw/{p['hdr']}.npy").astype(np.float32);h,w,_=a.shape;y=a@np.array([.2126,.7152,.0722],np.float32)
    el=np.radians((np.arange(h)+.5)/h*180-90);dw=(np.cos(el)*(math.pi/h)*(2*math.pi/w))[:,None]
    m=np.unravel_index(gaussian_filter(y,3,mode='wrap').argmax(),y.shape);sel=el[m[0]];saz=(m[1]+.5)/w*2*math.pi
    lim=np.percentile(y[h//2:],99)*1.5;cl=np.minimum(1,lim/np.maximum(y,1e-6))[...,None];S=((a*(1-cl))*dw[...,None])[h//2:].sum((0,1));a=a*cl
    if S.sum()<1:S=np.zeros(3)
    # 输出像素：列=方位(正北顺时针 0..360)，行=自下而上
    az=(np.arange(W)+.5)/W*2*math.pi;e=np.radians(LO+(np.arange(H)+.5)/H*(90-LO));AZ,E=np.meshgrid(az,e)
    da=AZ-math.radians(p['az']);# 以太阳方位为 x 轴的局部坐标，绕水平轴反向倾斜
    x=np.cos(E)*np.cos(da);yy=np.cos(E)*np.sin(da);z=np.sin(E);t=math.radians(p['tilt']);x2=x*math.cos(t)+z*math.sin(t);z2=-x*math.sin(t)+z*math.cos(t)
    E2=np.arcsin(np.clip(z2,-1,1));A2=np.arctan2(yy,x2)+saz
    c=[(E2/math.pi+.5)*h-.5,(A2/(2*math.pi)%1)*w-.5];o=np.stack([map_coordinates(a[...,i],c,order=1,mode='grid-wrap') for i in range(3)],-1)
    mx=float(o.max());enc=np.clip(o/mx,0,1)**(1/3)
    Image.fromarray((enc[::-1]*255+.5).astype(np.uint8)).save(f'assets/sky/{k}.avif',quality=72,subsampling='4:4:4',speed=5)
    ev=e[:,None];d=np.cos(ev)*(math.radians(90-LO)/H)*(2*math.pi/W);up=ev[:,0]>0
    Ez=(o*(d*np.sin(ev))[...,None])[up].sum((0,1));z8=o[(e>math.radians(45))].mean((0,1));hz=o[(e>0)&(e<math.radians(20))].mean((0,1))
    se=sel+t;sa=math.radians(p['az']);out[k]={'name':p['name'],'season':p['season'],'scale':mx,'lo':LO,'sunDir':[math.sin(sa)*math.cos(se),math.cos(sa)*math.cos(se),math.sin(se)],'sunE':[float(v) for v in S],'skyE':[float(v) for v in Ez],'Lz':[float(v) for v in z8],'Lh':[float(v) for v in hz],'elev':math.degrees(se)}
    print(k,'仰角%.1f'%math.degrees(se),'太阳',S.round(2),'天空',Ez.round(2),os.path.getsize(f'assets/sky/{k}.avif')>>10,'KB',flush=True)
json.dump(out,open('assets/presets.json','w'),ensure_ascii=False,indent=1)
