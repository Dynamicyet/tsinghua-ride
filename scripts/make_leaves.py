"""树叶/枝条图集 assets/tex/leaves.webp(RGBA, 4x2 格, 每格 512)。亮度归一，颜色由树种×季节在着色器里染。
格子：0银杏 1国槐 2杨 3桧柏 4雪松 5垂柳 6元宝枫 7落叶(单片混合)"""
import math,random,os,numpy as np
from PIL import Image,ImageDraw,ImageFilter
R='data/cache/raw/';S=1024;rnd=random.Random(3)
def cut(n):
    d=R+n+'/';c=Image.open(d+'color.jpg').convert('RGB');a=Image.open(d+'opacity.jpg').convert('L');A=np.asarray(a)>128
    from scipy.ndimage import label,find_objects
    l,k=label(A);o=[]
    for i,s in enumerate(find_objects(l)):
        if (l[s]==i+1).sum()<9000:continue
        m=(l[s]==i+1)*255;q=np.dstack([np.asarray(c)[s],m.astype(np.uint8)]);g=q[...,:3]@np.array([.3,.59,.11]);mm=g[m>0].mean()
        v=np.clip(g/mm*175,0,255);q=np.dstack([v,v,v*.96,m]).astype(np.uint8);o.append(Image.fromarray(q,'RGBA'))
    return o
def ginkgo(sz=150):
    im=Image.new('RGBA',(sz*4,sz*4));d=ImageDraw.Draw(im);c=(sz*2,sz*3.25);p=[c];n=40;sp=math.radians(rnd.uniform(62,82));notch=rnd.uniform(.05,.3)
    for i in range(n+1):
        t=i/n*2-1;r=sz*2.35*(1-.16*abs(t)**3)*(1-notch*math.exp(-(t/.07)**2))*(1+.025*math.sin(i*2.1)+.02*rnd.random());p.append((c[0]+math.sin(t*sp)*r,c[1]-math.cos(t*sp)*r))
    d.polygon(p,fill=(178,178,168,255))
    for i in range(60):
        t=(i/59*2-1)*sp*.97;k=rnd.randint(150,205);r=sz*2.2;d.line([c,(c[0]+math.sin(t)*r,c[1]-math.cos(t)*r)],fill=(k,k,int(k*.95),255),width=5)
    m=Image.new('L',im.size);ImageDraw.Draw(m).polygon(p,fill=255);ImageDraw.Draw(m).line([c,(c[0]+rnd.randint(-20,20),sz*4)],fill=255,width=11);d.line([c,(c[0],sz*4)],fill=(150,150,130,255),width=11);im.putalpha(m);return im.resize((sz,sz),Image.LANCZOS)
def slim(L,w,k=170):
    im=Image.new('RGBA',(int(w*4),int(L*4)));d=ImageDraw.Draw(im);p=[(w*2+math.sin(t/20*math.pi)**.8*w*1.9*s,L*4*t/20) for s in(1,-1) for t in(range(21) if s>0 else range(20,-1,-1))];d.polygon(p,fill=(k,k,int(k*.95),255));d.line([(w*2,0),(w*2,L*4)],fill=(k+30,k+30,k+20,255),width=int(w*.35)+1);return im.resize((max(2,int(w)),int(L)),Image.LANCZOS)
def paste(cv,lf,x,y,an,sc,br):
    q=lf.resize((max(2,int(lf.width*sc)),max(2,int(lf.height*sc))),Image.LANCZOS);a=np.asarray(q).astype(np.float32);a[...,:3]*=br;q=Image.fromarray(np.clip(a,0,255).astype(np.uint8),'RGBA')
    # 叶柄在底边中点：以它为锚旋转
    D=int(2*math.hypot(q.width,q.height))+4;t=Image.new('RGBA',(D,D));t.paste(q,(D//2-q.width//2,D//2-q.height));t=t.rotate(an,Image.BICUBIC);cv.alpha_composite(t,(int(x-D/2),int(y-D/2))) if 0<=x-D/2 and 0<=y-D/2 and x+D/2<=cv.width and y+D/2<=cv.height else cv.paste(t,(int(x-D/2),int(y-D/2)),t)
def twig(leaves,n,sc,branches=7,stem=(70,58,48,255),droop=0,size=(.5,.98),spread=50,pair=False):
    cv=Image.new('RGBA',(S,S));d=ImageDraw.Draw(cv);sp=[]
    main=[(S/2+math.sin(i/9*2)*18,S*.985-i/12*S*.86) for i in range(13)];d.line(main,fill=stem,width=9);sp+=[(p,0) for p in main[4:]]
    for b in range(branches):
        k=1+int(b/branches*10);x,y=main[k];sd=1 if b%2 else -1;an=math.radians(rnd.uniform(28,62))*sd;L=S*rnd.uniform(.26,.44)*(1-.045*k);pr=(x,y)
        for i in range(1,8):
            q=(x+math.sin(an)*L*i/7,y-math.cos(an)*L*i/7+droop*(i/7)**2*S*.1);d.line([pr,q],fill=stem,width=max(2,7-i));pr=q
            sp.append((q,math.degrees(-an)))
    for i in range(n):
        (x,y),a=rnd.choice(sp);t=i/n;l=rnd.choice(leaves);br=(.52+.55*t)*rnd.uniform(.88,1.1);paste(cv,l,x+rnd.gauss(0,15),y+rnd.gauss(0,15),a+rnd.uniform(-spread,spread)*1.5,sc*rnd.uniform(*size)*1.25,br)
    return cv
def spray(n,L,w,cedar=False):
    cv=Image.new('RGBA',(S,S));d=ImageDraw.Draw(cv);seg=[]
    def br(x,y,an,l,dp):
        st=9;pr=(x,y)
        for i in range(1,st+1):
            an+=rnd.gauss(0,.05);q=(pr[0]+math.sin(an)*l/st,pr[1]-math.cos(an)*l/st);d.line([pr,q],fill=(78,66,52,255),width=max(2,int(7-dp*2.2)));seg.append((q,an));pr=q
            if dp<2 and i>1:
                for s in(-1,1):
                    if rnd.random()<.85:br(q[0],q[1],an+s*rnd.uniform(.55,.95),l*rnd.uniform(.3,.42)*(1-.06*i),dp+1)
    br(S/2,S*.99,0,S*.86,0)
    for i in range(n):
        (x,y),a=rnd.choice(seg);t=i/n;k=int((95+95*t)*rnd.uniform(.85,1.1))
        if cedar:
            for j in range(9):
                an=a+rnd.uniform(-1.5,1.5);l=L*rnd.uniform(.7,1.1);d.line([(x,y),(x+math.sin(an)*l,y-math.cos(an)*l)],fill=(k,k,int(k*.96),255),width=w)
        else:
            an=a+rnd.uniform(-.7,.7);l=L*rnd.uniform(.6,1.2);d.line([(x,y),(x+math.sin(an)*l,y-math.cos(an)*l)],fill=(k,k,int(k*.95),255),width=w);d.ellipse([x+math.sin(an)*l-w/2,y-math.cos(an)*l-w/2,x+math.sin(an)*l+w/2,y-math.cos(an)*l+w/2],fill=(min(255,k+18),)*3+(255,))
    return cv
def willow():
    cv=Image.new('RGBA',(S,S));d=ImageDraw.Draw(cv);ls=[slim(120,15,k) for k in(140,165,185)]
    for s in range(9):
        x=S*(.1+.1*s)+rnd.uniform(-20,20);ph=rnd.random()*6;top=0;ln=rnd.uniform(.75,.99)*S;pr=(x,0)
        for y in range(0,int(ln),16):
            q=(x+math.sin(y/190+ph)*14,y);d.line([pr,q],fill=(110,104,70,255),width=3);pr=q
            for sd in(-1,1):
                if rnd.random()<.8:paste(cv,ls[rnd.randrange(3)],q[0],q[1],180+sd*rnd.uniform(14,42),rnd.uniform(.55,.95),rnd.uniform(.65,1.1))
    return cv
def cluster(leaves,n,sz,twigs=6,squash=(.5,1.),br=(.80,1.06)):
    """一小簇叶子：从中心向四周的短枝上成层排布，密而边缘参差；单片明暗差小，远看成团、近看见叶形"""
    cv=Image.new('RGBA',(S,S));d=ImageDraw.Draw(cv);C=(S/2,S/2);tips=[];stem=(70,58,46,255)
    for i in range(twigs):
        a=i/twigs*2*math.pi+rnd.uniform(-.3,.3);L=S*rnd.uniform(.30,.42);p=C;m=6
        for j in range(1,m+1):
            q=(C[0]+math.cos(a)*L*j/m+rnd.gauss(0,9),C[1]+math.sin(a)*L*j/m+rnd.gauss(0,9));d.line([p,q],fill=stem,width=max(2,6-j));tips.append((q,j/m));p=q
    pts=[]
    for i in range(9000):
        if len(pts)>=n:break
        (x,y),t=rnd.choice(tips);x+=rnd.gauss(0,S*.06);y+=rnd.gauss(0,S*.06);r=sz*.55
        if not(r<x<S-r and r<y<S-r) or any((x-u)**2+(y-v)**2<(sz*.40)**2 for u,v in pts):continue
        pts.append((x,y))
    pts.sort(key=lambda q:-math.hypot(q[0]-C[0],q[1]-C[1])+rnd.gauss(0,S*.12))
    for i,(x,y) in enumerate(pts):
        l=rnd.choice(leaves);k=sz/l.height;w,h=max(3,int(l.width*k*rnd.uniform(*squash))),max(3,int(sz*rnd.uniform(.75,1.05)));q=l.resize((w,h),Image.LANCZOS);t=i/len(pts)
        ang=math.degrees(math.atan2(C[0]-x,C[1]-y))+rnd.gauss(0,42);paste(cv,q,x+math.sin(math.radians(ang))*h*.45,y+math.cos(math.radians(ang))*h*.45,ang,1,(br[0]+(br[1]-br[0])*t)*rnd.uniform(.93,1.07))
    return cv
def flip(l):return [x.rotate(180) for x in l]
gk=[ginkgo() for _ in range(8)]
pl=[x.rotate(-90,expand=True) if x.width>x.height else x for x in cut('LeafSet024')+cut('LeafSet023')]
mp=[x for x in cut('LeafSet021')]
print('叶片',len(pl),[x.size for x in pl][:4],len(mp),[x.size for x in mp][:4])
soph=[]
for _ in range(5):  # 国槐：羽状复叶
    c=Image.new('RGBA',(190,320));d=ImageDraw.Draw(c);d.line([(95,320),(95,20)],fill=(130,130,100,255),width=3);lf=slim(78,30,176)
    for i in range(7):
        y=300-i*40
        for sd in(-1,1):paste(c,lf,95,y,-sd*rnd.uniform(55,72),rnd.uniform(.85,1.05),rnd.uniform(.8,1.12))
    paste(c,lf,95,35,0,.5,1);soph.append(c)
T=[cluster(gk,92,122,8),cluster(soph,26,300,9,(.6,1.)),cluster(pl,70,140,8),spray(5200,30,9),spray(2100,34,3,True),willow(),cluster([x.rotate(180,expand=True) if 0 else x for x in mp],66,150,8)]
lit=Image.new('RGBA',(S,S))  # 单片落叶 4x4
bank=[gk[i] for i in range(8)]+[pl[i%len(pl)] for i in range(4)]+[mp[i%len(mp)] for i in range(4)]
for i,l in enumerate(bank):
    q=l.copy();q.thumbnail((236,236));lit.alpha_composite(q,(i%4*256+128-q.width//2,i//4*256+128-q.height//2))
T.append(lit)
N=512;at=np.zeros((N*2,N*4,4),np.float32)
for i,t in enumerate(T):
    a=np.asarray(t).astype(np.float32);al=a[...,3:]/255;p=a[...,:3]*al
    f=lambda x:x.reshape(N,2,N,2,-1).mean((1,3))
    al2,p2=f(al),f(p);col=p2/np.maximum(al2,1e-3)
    if i<7:  # 边缘留 3px 透明，避免串格
        al2[:3]=al2[:, :3]=al2[:, -3:]=0
        if i==5:al2[:3]=0
    # 透明处用叶色填充，防止黑边
    from scipy.ndimage import gaussian_filter
    w=gaussian_filter(al2[...,0],12)[...,None];b=gaussian_filter(p2,(12,12,0))/np.maximum(w,1e-3);col=np.where(al2>.02,col,np.where(w>1e-3,b,120))
    at[i//4*N:(i//4+1)*N,i%4*N:(i%4+1)*N]=np.concatenate([np.clip(col,0,255),al2*255],-1);print(i,'覆盖率%.2f'%al2.mean(),'均值',round(float((col*al2).sum()/al2.sum()/3)))
im=Image.fromarray(at.astype(np.uint8),'RGBA');im.save('assets/tex/leaves.webp',quality=88,alpha_quality=90,method=5,exact=True);print(os.path.getsize('assets/tex/leaves.webp')>>10,'KB')
bg=Image.new('RGBA',im.size,(70,110,160,255));bg.alpha_composite(im);bg.convert('RGB').save('/tmp/claude-0/s/611641241939/scratchpad/leaves.png')
