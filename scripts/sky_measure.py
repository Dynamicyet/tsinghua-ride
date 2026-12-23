import bpy,glob,numpy as np,math
for f in sorted(([f"data/cache/raw/{n}.hdr" for n in __import__("sys").argv[1:]] or glob.glob("data/cache/raw/*.hdr"))):
    i=bpy.data.images.load(f'{__import__("os").path.abspath(f)}');w,h=i.size;a=np.empty(w*h*4,np.float32);i.pixels.foreach_get(a);a=a.reshape(h,w,4)[...,:3]
    np.save(f[:-4]+'.npy',a.astype(np.float16) if a.max()<6e4 else a);y=a@np.array([.2126,.7152,.0722]);k=np.unravel_index(y.argmax(),y.shape);el=(k[0]+.5)/h*180-90
    th=np.radians((np.arange(h)+.5)/h*180-90);dw=(np.cos(th)*(math.pi/h)*(2*math.pi/w))[:,None];up=th>0
    v=np.sin(th)[:,None]*dw;med=np.percentile(y[up],99);cl=np.minimum(1,med*1.5/np.maximum(y,1e-6))[...,None];E=((a*cl)*v[...,None])[up].sum((0,1));S=((a*(1-cl))*dw[...,None])[up].sum((0,1))
    print(f[15:-4],'仰角%.1f 方位%.0f°'%(el,k[1]/w*360),'max%.0f'%y.max(),'天空照度',E.round(2),'太阳法向照度',S.round(1),flush=True);bpy.data.images.remove(i)
