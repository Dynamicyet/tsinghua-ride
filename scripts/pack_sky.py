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
    a=a*p.get('gain',1)
    if p.get('sunE'):S=np.array(p['sunE'],float)
    sel_=math.radians(p['raise'][1]) if p.get('raise') else sel+math.radians(p['tilt'])
    S=S*np.array(p.get('sun',(1,1,1)))
    # 输出像素：列=方位(正北顺时针 0..360)，行=自下而上
    az=(np.arange(W)+.5)/W*2*math.pi;e=np.radians(LO+(np.arange(H)+.5)/H*(90-LO));AZ,E=np.meshgrid(az,e)
    da=AZ-math.radians(p['az']);# 以太阳方位为 x 轴的局部坐标，绕水平轴反向倾斜
    x=np.cos(E)*np.cos(da);yy=np.cos(E)*np.sin(da);z=np.sin(E);t=math.radians(p['tilt']);x2=x*math.cos(t)+z*math.sin(t);z2=-x*math.sin(t)+z*math.cos(t)
    E2=np.arcsin(np.clip(z2,-1,1));A2=np.arctan2(yy,x2)*(-1 if p.get('flip') else 1)+saz
    if p.get('raise'):  # 只竖向拉伸低空，把太阳从 a° 抬到 b°，地平线保持水平
        A0,B0=p['raise'];d=np.degrees(E2);E2=np.radians(np.interp(d,[-90,0,B0,B0+14,90],[-90,0,A0,A0+12.6,90]))
    c=[(E2/math.pi+.5)*h-.5,(A2/(2*math.pi)%1)*w-.5];o=np.stack([map_coordinates(a[...,i],c,order=1,mode='grid-wrap') for i in range(3)],-1)
    if p.get('soft'):  # 低空：拉伸造成的竖条和灰脏云换成该方位的明亮底色，向地平线渐暖渐亮
        ed=np.degrees(E)[...,None];r=(e>math.radians(p['soft']))&(e<math.radians(p['soft']+14));Lq=np.array([.2126,.7152,.0722],np.float32);q=np.percentile(o[r]@Lq,65,axis=0);q=gaussian_filter(np.maximum(q,q.mean()*.8),220,mode='wrap')[None,:,None]
        cs=np.clip(np.cos(AZ-math.radians(p['az']))*.5+.5,0,1)[...,None];hz=np.clip(1-ed/p['soft'],0,1);cc=np.array([.80,.98,1.28],np.float32)*(1-hz)+(np.array([1.02,.99,.95],np.float32)*(1-cs**3)+np.array([1.30,.88,.44],np.float32)*cs**3)*hz
        bl=np.clip((p['soft']-ed)/(p['soft']*.35),0,1);bl=bl*bl*(3-2*bl);o=o*(1-bl)+q*cc*((1-.30*cs**3)*(1+.30*hz**1.5))*bl
    if p.get('vivid'):  # 蓝天略加饱和、云略提亮
        l0=(o@np.array([.2126,.7152,.0722],np.float32))[...,None];bl=np.clip((o[...,2:]-o[...,:1])/np.maximum(o[...,2:],1e-4)*1.6,0,1);o=np.maximum(l0+(o-l0)*(1+p['vivid']*bl),0)*(1+.35*(1-bl)*np.clip((np.degrees(E)[...,None]-6)/8,0,1))
    if p.get('crisp'):  # 云的边缘与层次锐化（立方根域）
        g=np.cbrt(np.maximum(o,0));k2=np.clip((np.degrees(E)-2)/6,0,1)[...,None]
        for sg_,am in((3,.7),(14,.55),(50,.3)):g=g+k2*am*p['crisp']*np.clip(g-np.stack([gaussian_filter(g[...,i],sg_,mode=('nearest','wrap')) for i in range(3)],-1),-.12*g,.12*g)
        o=np.maximum(g,0)**3
    if p.get('cloud'):  # 云提亮偏暖，蓝天加饱和
        cl_=np.clip(1-(o[...,2]-o[...,0])/np.maximum(o[...,2],1e-4)*1.9,0,1)[...,None];cl_=cl_*np.clip((np.degrees(E)-1)/5,0,1)[...,None];l0=(o@np.array([.2126,.7152,.0722],np.float32))[...,None];m0=np.percentile(l0[cl_>.6],70);lk=np.clip((m0/np.maximum(l0,1e-4))**.5,.6,3.0);sw_=np.clip(np.cos(E)*np.cos(AZ-math.radians(p['az']))*.5+.5,0,1)[...,None]**1.6;cg=np.array(p['cloud'],np.float32)*sw_+np.array(p.get('cloud2',p['cloud']),np.float32)*(1-sw_);o=o*(1-cl_+cl_*lk*cg);lu=(o@np.array([.2126,.7152,.0722],np.float32))[...,None];o=np.maximum(lu+(o-lu)*(1+.25*(1-cl_)),0)
    if p.get('cloud'):  # 比同高度晴空更暗的灰丝换回蓝天：每行取晴空像素的中位色
        sat=(o[...,2]-o[...,0])/np.maximum(o[...,2],1e-4);ref=np.zeros((H,3),np.float32);ok=np.zeros(H,bool)
        for r in range(H):
            q=o[r][sat[r]>np.percentile(sat[r],70)]
            if e[r]>math.radians(3):ref[r]=np.median(q,0);ok[r]=True
        i0=np.argmax(ok);ref[:i0]=ref[i0];ref=gaussian_filter(ref,(25,0),mode='nearest')[:,None];g=np.clip((np.degrees(E)-4)/8,0,1)[...,None];l0=(o@np.array([.2126,.7152,.0722],np.float32))[...,None];lr=(ref@np.array([.2126,.7152,.0722],np.float32))[...,None]
        k3=np.clip((1.55-l0/lr)/.5,0,1)*g;k3=k3*k3*(3-2*k3);o=o*(1-k3)+ref*np.maximum(l0/lr,.92)**.5*k3
    if p.get('warm'):  # 傍晚低空偏金色
        sd=np.array([math.sin(math.radians(p['az']))*math.cos(sel_),math.cos(math.radians(p['az']))*math.cos(sel_),math.sin(sel_)]);cs=np.sin(AZ)*np.cos(E)*sd[0]+np.cos(AZ)*np.cos(E)*sd[1]+np.sin(E)*sd[2]
        sw=np.clip(cs*.5+.5,0,1)[...,None]**2;w=np.array(p['warm'],np.float32)*sw+np.array(p['anti'],np.float32)*(1-sw);lu=(o@np.array([.2126,.7152,.0722],np.float32))[...,None];k1=np.exp(-np.maximum(np.sin(E),0)*7.0)[...,None]*(.42+.45*sw);o=o*(1-k1)+lu*w*k1
    if p.get('cirrus'):  # 薄卷云 + 低空暖色（HDRI 原片是晴空，云为程序生成）
        rng=np.random.default_rng(p.get('seed',4));th=np.maximum(np.sin(E),.02);R0=1/(th+.055);X=R0*np.cos(E)*np.cos(AZ-.6);Y=R0*np.cos(E)*np.sin(AZ-.6)
        def noise(u,v,n=512):
            g=getattr(noise,'g',None)
            if g is None:g=noise.g=gaussian_filter(rng.standard_normal((n,n)).astype(np.float32),1.0,mode='wrap');g/=g.std()
            return map_coordinates(noise.g,[v%n,u%n],order=1,mode='grid-wrap')
        wx=sum(noise(X*f*7+31*i,Y*f*7+17*i)/f for i,f in enumerate((1,2,4)))*.35;f1=sum(noise(X*fr*3.2+wx*3*fr**.5+i*53,Y*fr*15+wx*7*fr**.5+i*91)/fr**.85 for i,fr in enumerate((1,2.03,4.1,8.2,16.5,33)))
        big=sum(noise(X*fr*2.6+i*11+200,Y*fr*4.2+i*23+90)/fr for i,fr in enumerate((1,2,4)));dn=np.clip((big*.62+f1*.36-p['cirrus'][0])*.55,0,1)**1.25*np.clip((np.sin(E)-.015)/.16,0,1)*p['cirrus'][1]
        sd=np.array([math.sin(math.radians(p['az']))*math.cos(sel_),math.cos(math.radians(p['az']))*math.cos(sel_),math.sin(sel_)]);cs=np.sin(AZ)*np.cos(E)*sd[0]+np.cos(AZ)*np.cos(E)*sd[1]+np.sin(E)*sd[2]
        if p.get('low'):
          ed=np.degrees(E)[...,None];r8=int((9.5-LO)/(90-LO)*H);bl=np.clip((9.5-ed)/6,0,1);bl=bl*bl*(3-2*bl);o=o*(1-bl)+gaussian_filter(o[r8],(30,0),mode='wrap')[None]*(1+.10*np.clip(9.5-ed,0,10)/9.5)*bl  # 地平线附近用 9.5° 的亮度延伸，去掉倾斜造成的脏带
        L0=S/math.pi*.30;cc=L0*(.42+1.9*np.exp((cs-1)*9)+.6*np.clip(cs,0,1)**4)[...,None]+o*.55;a_=np.clip(dn,0,.9)[...,None];o=(o*(1-a_*.72)+cc*a_).astype(np.float32)
    mx=float(o.max());enc=np.clip(o/mx,0,1)**(1/3)
    Image.fromarray((enc[::-1]*255+.5).astype(np.uint8)).save(f'assets/sky/{k}.avif',quality=90,subsampling='4:4:4',speed=5)
    ev=e[:,None];d=np.cos(ev)*(math.radians(90-LO)/H)*(2*math.pi/W);up=ev[:,0]>0
    Ez=(o*(d*np.sin(ev))[...,None])[up].sum((0,1));z8=o[(e>math.radians(45))].mean((0,1));hz=o[(e>0)&(e<math.radians(20))].mean((0,1))
    se=math.radians(p['raise'][1]) if p.get('raise') else sel+t;sa=math.radians(p['az']);out[k]={**{q:v for q,v in out.get(k,{}).items() if q=='giScale'},'name':p['name'],'season':p['season'],'scale':mx,'lo':LO,'sunDir':[math.sin(sa)*math.cos(se),math.cos(sa)*math.cos(se),math.sin(se)],'sunE':[float(v) for v in S],'skyE':[float(v) for v in Ez],'Lz':[float(v) for v in z8],'Lh':[float(v) for v in hz],'elev':math.degrees(se)}
    print(k,'仰角%.1f'%math.degrees(se),'太阳',S.round(2),'天空',Ez.round(2),os.path.getsize(f'assets/sky/{k}.avif')>>10,'KB',flush=True)
json.dump(out,open('assets/presets.json','w'),ensure_ascii=False,indent=1)
