"""二校门、大礼堂、日晷、清华学堂、科学馆、同方部。尺寸来源：OSM 轮廓 + 官网照片比例 + 大礼堂实测剖面（Liu 2014）"""
import sys,os;sys.path.insert(0,'scripts')
from hero import *
def urn(h,x,y,z,s=1,m=WHITE,plant=True):
    h.box(x-.3*s,x+.3*s,y-.3*s,y+.3*s,z,z+.14*s,m);h.rev(x,y,[(.2*s,z+.14*s),(.24*s,z+.2*s),(.12*s,z+.27*s),(.12*s,z+.36*s),(.3*s,z+.45*s),(.47*s,z+.62*s),(.5*s,z+.76*s),(.56*s,z+.8*s),(.56*s,z+.86*s),(.46*s,z+.86*s),(.44*s,z+.78*s),(0,z+.76*s)],m,20)
    if plant:
        for i in range(26):  # 花钵里的羽衣甘蓝（照片里是紫红色）
            t=i*2.4;r=.42*s*(i/26)**.5;h.rev(x+r*math.cos(t),y+r*math.sin(t),[(.02,z+.8*s),(.085*s,z+(.9-.1*(i/26))*s),(.05*s,z+(.97-.1*(i/26))*s),(0,z+(.95-.1*(i/26))*s)],mat('blank',(.2+.1*(i%3),.05+.05*(i%2),.12+.05*(i%4)),False),7)
def scroll_poly(w,h1,h0):pass
def gate():
    h=H('ermen',-.0,-.0,178.3,res=1024);W=WHITE;B=tint(GBRICK,.92,.92,.95);JT=tint(GBRICK,.6,.6,.63);Z1=4.62
    def brickpier(x0,x1,y0,y1,z0,z1):
        z=z0;k=0  # 隔皮凹缝的灰砖
        n=max(1,round((z1-z0)/.36));dz=(z1-z0)/n
        for i in range(n):h.box(x0,x1,y0,y1,z,z+dz-.05,B,top=True);h.box(x0+.025,x1-.025,y0+.025,y1-.025,z+dz-.05,z+dz,JT,top=False);z+=dz
    d=.95;cw=1.52
    # 中央主体：白色拱面 + 两侧灰砖墩
    for sg,ya in((-1,-d),(1,d)):
        p0,p1=((-1.98,ya),(1.98,ya)) if sg<0 else((1.98,ya),(-1.98,ya));h.wall(p0,p1,0,Z1,[dict(k='arch',c=1.98,w=cw*2,z=0,h=4.12,d=d,open=1,rev=W)],W)
        A=arch(0,cw*2,0,2.6);O=arch(0,cw*2+.52,0,2.6);  # 拱券石线脚
        ring=Polygon(O).difference(Polygon([(x,z-(1 if z<=0 else 0)) for x,z in A]))
        for off,wd in((.07,0),):h.plane((0,ya+sg*off,0),(-sg,0,0),(0,0,1),[(x*-sg,z) for x,z in O],[],W) if False else None
        n=30;R=cw;zs=2.6;prof=[(0,0),(0,.09),(.14,.09),(.16,.055),(.3,.055),(.32,0)]
        path=[(-R,0),(-R,zs*.5),(-R,zs)]+[(-R*math.cos(math.pi*i/n),zs+R*math.sin(math.pi*i/n)) for i in range(1,n)]+[(R,zs),(R,zs*.5),(R,0)]
        for i in range(len(path)-1):
            a,b=np.array(path[i]),np.array(path[i+1])
            def nr(k):
                x,z=path[k];return np.array([math.copysign(1,x),0]) if z<=zs+1e-6 else np.array([x,z-zs])/R
            na,nb=nr(i),nr(i+1)
            for k in range(len(prof)-1):
                q=[a+na*prof[k][0],b+nb*prof[k][0],b+nb*prof[k+1][0],a+na*prof[k+1][0]];o=[prof[k][1],prof[k][1],prof[k+1][1],prof[k+1][1]];P=[(p[0],ya+sg*e,p[1]) for p,e in zip(q,o)]
                h.quad(*(P if sg>0 else P[::-1]),W)
        for x in(-cw-.16,cw+.16):h.box(x-.22,x+.22,ya+sg*.0-(.13 if sg<0 else 0),ya+(.13 if sg>0 else 0),2.42,2.6,W,True)  # 拱脚石
        k=[(-.17,3.95),(.17,3.95),(.27,4.56),(-.27,4.56)];y=ya+sg*.2;f=[(x,y,z) for x,z in k]  # 拱心石
        if sg<0:h.quad(*f,W)
        else:h.quad(f[1],f[0],f[3],f[2],W)
        for a,b in((0,3),(2,1),(1,0)):
            q=[(k[a][0],ya,k[a][1]),(k[a][0],y,k[a][1]),(k[b][0],y,k[b][1]),(k[b][0],ya,k[b][1])];h.quad(*(q if sg<0 else q[::-1]),W)
    for s in(-1,1):
        x0,x1=sorted((s*1.98,s*3.62));brickpier(x0,x1,-d-.02,d+.02,0,Z1);h.box(x0-.03,x1+.03,-d-.06,d+.06,0,.5,STONE)
        for sg in(-1,1):  # 花岗岩高座 + 成对圆柱
            ya,yb=sorted((sg*d,sg*(d+.78)));h.box(min(s*2.05,s*3.6),max(s*2.05,s*3.6),ya,yb,0,1.02,tint(GRAN,.95,.95,.95));h.box(min(s*2.0,s*3.65),max(s*2.0,s*3.65),min(ya,yb+.0)-(0 if sg>0 else .05),yb+(.05 if sg>0 else 0),1.02,1.12,W)
            for x in(2.42,3.2):
                cx,cy=s*x,sg*(d+.4);h.box(cx-.33,cx+.33,cy-.33,cy+.33,1.12,1.2,W);h.rev(cx,cy,[(.33,1.2),(.345,1.25),(.33,1.3),(.285,1.33),(.27,1.38),(.27,2.4),(.262,3.2),(.232,4.18),(.232,4.24),(.255,4.26),(.255,4.3),(.23,4.32),(.23,4.4),(.3,4.48)],W,28);h.box(cx-.32,cx+.32,cy-.32,cy+.32,4.48,4.6,W,True)
            h.box(min(s*2.02,s*3.62),max(s*2.02,s*3.62),min(sg*d,sg*(d+.72)),max(sg*d,sg*(d+.72)),4.6,4.86,W,True);brickpier(min(s*2.05,s*3.58),max(s*2.05,s*3.58),min(sg*d,sg*(d+.68)),max(sg*d,sg*(d+.68)),4.86,5.5)
        brickpier(x0,x1,-d,d,Z1,5.5)
    h.box(-1.98,1.98,-d+.02,d-.02,Z1,5.5,W,True)
    for sg in(-1,1):h.box(-1.8,1.8,min(sg*(d-.02),sg*(d+.07)),max(sg*(d-.02),sg*(d+.07)),4.78,5.42,W,True)
    y=-d-.075;K=tint(BLACK,.03,.03,.03);h.text('園華清',(-.98,y,5.1),(1,0,0),(0,0,1),.56,K,1.75,d=.012);h.text('宣統辛亥',(1.62,y,5.32),(1,0,0),(0,0,1),.115,K,1.05,True,d=.012);h.text('那桐',(-1.62,y,5.3),(1,0,0),(0,0,1),.12,K,1.05,True,d=.012);h.plane((-1.62,y-.012,5.04),(1,0,0),(0,0,1),[(-.05,-.05),(.05,-.05),(.05,.05),(-.05,.05)],[],mat('blank',(.5,.03,.02),False))
    # 檐口：平面在柱墩处外凸
    e=d+.74;pl=[(-3.66,-e),(-1.98,-e),(-1.98,-d-.05),(1.98,-d-.05),(1.98,-e),(3.66,-e),(3.66,e),(1.98,e),(1.98,d+.05),(-1.98,d+.05),(-1.98,e),(-3.66,e)]
    h.mould(pl,[(-.1,5.48),(.04,5.48),(.04,5.6),(.1,5.62),(.1,5.72),(.2,5.78),(.24,5.9),(.42,5.93),(.42,6.04),(.5,6.06),(.55,6.2),(.55,6.24),(-.02,6.34)],W);h.slab(ring_offset(pl,0),6.33,W)
    pa=ring_offset(pl,-.12);h.mould(pa,[(0,6.3),(0,6.62),(.05,6.65),(.05,6.72),(-.1,6.75)],W);h.slab(ring_offset(pa,-.08),6.745,W);h.box(-1.9,1.9,-d+.1,d-.1,6.7,7.12,W);h.box(-1.98,1.98,-d+.04,d-.04,7.12,7.2,W,True);h.box(-.7,.7,-d+.16,d-.16,7.2,7.36,W)
    for s in(-1,1):h.box(min(s*2.2,s*3.4),max(s*2.2,s*3.4),-e+.3,e-.3,6.72,7.18,W);h.box(min(s*2.14,s*3.46),max(s*2.14,s*3.46),-e+.24,e-.24,7.18,7.27,W,True);h.box(min(s*2.35,s*3.25),max(s*2.35,s*3.25),-e+.45,e-.45,7.27,7.42,W)
    # 两翼：小拱门 + 外侧砖墩 + 涡卷扶壁
    dw=.52
    for s in(-1,1):
        brickpier(min(s*5.2,s*5.95),max(s*5.2,s*5.95),-dw-.08,dw+.08,0,2.55)
        for sg in(-1,1):
            a,b=(3.62,5.2) if s>0 else(-5.2,-3.62);p0,p1=((a,sg*dw),(b,sg*dw)) if sg<0 else((b,sg*dw),(a,sg*dw));h.wall(p0,p1,0,2.55,[dict(k='arch',c=.79,w=1.1,z=0,h=2.12,d=dw,open=1,rev=W)],W)
            for i in range(9):  # 拱石放射块
                t=math.pi*(i+.5)/9;x=s*4.41+math.cos(t)*.72;z=1.57+math.sin(t)*.72;hw=.1;ux=np.array([-math.sin(t),0,math.cos(t)]);uz=np.array([math.cos(t),0,math.sin(t)]);n=np.array([0,sg*1.,0]);o=np.array([x,sg*(dw+.05),z]);u2=ux if np.cross(ux,uz)[1]*sg>0 else -ux;h.plane(o,u2,uz,[(-hw,-.15),(hw,-.15),(hw,.15),(-hw,.15)],[],W)
                c=[o+u2*a-(-uz)*b*1 for a,b in((-hw,-.15),(hw,-.15),(hw,.15),(-hw,.15))]
                for i0 in range(4):A,B_=c[i0],c[(i0+1)%4];h.quad(A-n*.05,B_-n*.05,B_,A,W)
            for k in range(4):zz=.15+k*.36;[h.box(x-.13,x+.13,min(sg*dw,sg*(dw+.05)),max(sg*dw,sg*(dw+.05)),zz,zz+.3,W,True) for x in(s*3.77,s*5.07)]
        wr=[(s*3.55,-dw),(s*6.0,-dw),(s*6.0,dw),(s*3.55,dw)];wr=wr if s>0 else wr[::-1];h.mould(wr,[(0,2.5),(.05,2.5),(.05,2.62),(.14,2.68),(.16,2.8),(-.05,2.86)],W);h.slab(wr,2.85,W)
        c=[(3.62,2.85),(5.95,2.85),(5.95,2.98)];cx,cz,r=5.42,3.36,.46  # 涡卷外形
        c+=[(cx+r*math.cos(t),cz+r*math.sin(t)) for t in np.linspace(-.75,1.75,14)];c+=[(5.05-.0+(3.62-5.05)*t,3.72+(5.15-3.72)*(t**1.9)) for t in np.linspace(.0,1,14)]
        for sg in(-1,1):
            Y=sg*(dw-.04)
            if sg*s<0:h.plane((0,Y,0),(s,0,0),(0,0,1),c,[],W) if s>0 else h.plane((0,Y,0),(-1,0,0),(0,0,1),[(x,z) for x,z in c],[],W)
            else:h.plane((0,Y,0),(-s if s>0 else 1,0,0),(0,0,1),[(-x,z) for x,z in c],[],W)
            sp=[(cx+(.4-.05*t)*math.cos(t*sgx+2.0),cz+(.4-.05*t)*math.sin(t*sgx+2.0)) for sgx in(-1,) for t in np.linspace(0,7.2,46)];w=.045  # 螺旋浮雕
            for i in range(len(sp)-1):
                a,b=np.array(sp[i]),np.array(sp[i+1]);dd=b-a;dd/=np.hypot(*dd);nn=np.array([-dd[1],dd[0]])*w*(1-.012*i);Yo=Y+sg*.05;q=[a-nn,b-nn,b+nn,a+nn];P=[(s*p[0],Yo,p[1]) for p in q];g=np.cross(np.subtract(P[1],P[0]),np.subtract(P[3],P[0]));P=P if g[1]*sg>0 else P[::-1];h.quad(*P,W)
                for e,f in((a-nn,b-nn),(a+nn,b+nn)):q=[(s*e[0],Y,e[1]),(s*f[0],Y,f[1]),(s*f[0],Yo,f[1]),(s*e[0],Yo,e[1])];h.quad(*q,W);h.quad(*q[::-1],W)
        for i in range(len(c)):
            a,b=c[i],c[(i+1)%len(c)];q=[(s*a[0],-dw+.04,a[1]),(s*a[0],dw-.04,a[1]),(s*b[0],dw-.04,b[1]),(s*b[0],-dw+.04,b[1])];h.quad(*(q[::-1] if s>0 else q),W)
    h.rev(0,2.1,[(.055,0),(.05,6),(.032,10.6),(0,10.62)],tint(DARK,.55,.55,.56),10);h.rev(0,2.1,[(0,10.6),(.07,10.66),(.07,10.72),(0,10.78)],GOLD,10);h.box(-.3,.3,1.8,2.4,0,.35,GRAN)
    for x in(-5.4,-3.3,3.3,5.4):urn(h,x,-3.1,0,1.0)
    # 斜坡外形之外的碰撞：四个墩
    for s in(-1,1):h.rect(*sorted((s*1.52,s*3.86)),-1.75,1.75);h.rect(*sorted((s*4.96,s*5.98)),-.62,.62)
    for x in(-5.4,-3.3,3.3,5.4):h.rect(x-.4,x+.4,-3.5,-2.7)
    return h
def ionic(h,x,y,z0,z1,r,m=WHITE,n=28,flutes=True):
    h.box(x-r*1.4,x+r*1.4,y-r*1.4,y+r*1.4,z0,z0+r*.28,m);z=z0+r*.28;h.rev(x,y,[(r*1.36,z),(r*1.42,z+r*.13),(r*1.36,z+r*.27),(r*1.17,z+r*.32),(r*1.14,z+r*.46),(r*1.26,z+r*.52),(r*1.28,z+r*.62),(r*1.18,z+r*.72),(r*1.05,z+r*.76),(r,z+r*.95)],m,n)
    a,b=z+r*.95,z1-r*1.0;F=20 if flutes else 0
    if F:
        N_=F*6
        for k,(za,zb,ra,rb) in enumerate(((a,a+(b-a)*.35,r,r*.985),(a+(b-a)*.35,b,r*.985,r*.85))):
            P=[];Nn=[];U=[];T=[]
            for i in range(N_+1):
                t=2*math.pi*i/N_;q=(i%6)/6;f=1-.062*max(0,math.sin(math.pi*q*1.2-.1*math.pi))**.6 if q else 1;dn=.55*math.cos(math.pi*q) if 0<q else 0
                for z_,R in((za,ra),(zb,rb)):P.append((x+math.cos(t)*R*f,y+math.sin(t)*R*f,z_));Nn.append((math.cos(t+dn),math.sin(t+dn),0));U.append((t*r,z_))
            for i in range(N_):j=2*i;T+=[j,j+2,j+3,j,j+3,j+1]
            h.add(P,np.array(Nn),U,[(u,v-za) for u,v in U],h.chart(2*math.pi*r,zb-za),T,m)
    else:h.rev(x,y,[(r,a),(r*.985,a+(b-a)*.35),(r*.85,b)],m,n)
    h.rev(x,y,[(r*.87,b),(r*.94,b+r*.06),(r*.87,b+r*.12),(r*.86,b+r*.25),(r*1.05,b+r*.5)],m,n);zc=b+r*.42;h.box(x-r*.98,x+r*.98,y-r*.86,y+r*.86,b+r*.42,b+r*.72,m,True);h.box(x-r*1.18,x+r*1.18,y-r*1.12,y+r*1.12,b+r*.76,z1,m,True)
    for sx in(-1,1):  # 涡卷
        cx=x+sx*r*1.05;R=r*.42;n2=18
        for sy in(-1,1):
            Y=y+sy*r*.98;pts=[(cx+R*math.cos(t),zc+R*math.sin(t)-R*.15) for t in np.linspace(0,2*math.pi,n2,endpoint=False)];h.plane((0,Y,0),(-sy,0,0),(0,0,1),[(-sy*u,v) for u,v in pts],[],m);e=.35*R;pts=[(cx+e*math.cos(t),zc+e*math.sin(t)-R*.15) for t in np.linspace(0,2*math.pi,10,endpoint=False)];h.plane((0,Y+sy*r*.07,0),(-sy,0,0),(0,0,1),[(-sy*u,v) for u,v in pts],[],m)
            sp=[(cx-sx*(R*.95-.042*R*t)*math.cos(t),zc-R*.15+(R*.95-.105*R*t)*math.sin(t)) for t in np.linspace(math.pi/2,math.pi/2+7,26)]
            for i in range(25):a_,b_=sp[i],sp[i+1];q=[(a_[0],Y,a_[1]),(b_[0],Y,b_[1]),(b_[0],Y+sy*r*.06,b_[1]),(a_[0],Y+sy*r*.06,a_[1])];h.quad(*q,m);h.quad(*q[::-1],m)
        q=[(R*math.cos(t),R*math.sin(t)-R*.15) for t in np.linspace(0,2*math.pi,n2+1)]
        for i in range(n2):h.quad((cx+q[i][0],y+r*.98,zc+q[i][1]),(cx+q[i][0],y-r*.98,zc+q[i][1]),(cx+q[i+1][0],y-r*.98,zc+q[i+1][1]),(cx+q[i+1][0],y+r*.98,zc+q[i+1][1]),m)
def hall():
    """大礼堂。室内地面 +1.97；实测标高全部 +1.97"""
    h=H('auditorium',.12,303.3,177.0,res=2048);G=1.97;B=tint(RBRICK,.96,.9,.88);W=WHITE;ST=STONE;ex,ey=15.0,10.35;nx,ny=10.05,14.4;pw=10.6;yf=-22.15;eav=13.5+G;rdg=17.25+G
    cross=[(-nx,-ny),(nx,-ny),(nx,-ey),(ex,-ey),(ex,ey),(nx,ey),(nx,ny),(-nx,ny),(-nx,ey),(-ex,ey),(-ex,-ey),(-nx,-ey)];M=[(-.02,eav-.75),(.1,eav-.75),(.1,eav-.5),(.2,eav-.44),(.24,eav-.28),(.42,eav-.22),(.44,eav-.06),(.5,eav),(.0,eav+.03)]
    # 东西两臂：大拱窗 + 下排方窗
    def armwall(p0,p1,big):
        L=math.dist(p0,p1);c=L/2
        if big:
            ops=[dict(k='arch',c=c,w=8.6,z=G+4.9,h=8.0,d=.45,fill=('pane',8),rev=ST)]+[dict(c=c+x,w=1.5,z=G+1.2,h=2.3,d=.3,fill=('pane',8),rev=ST) for x in(-6.6,-3.3,0,3.3,6.6)]+[dict(k='arch',c=c+x,w=1.25,z=G+5.6,h=3.0,d=.3,fill=('pane',8),rev=ST) for x in(-7.2,7.2)]
        else:ops=[dict(c=c+x,w=1.2,z=G+z,h=2.2,d=.28,fill=('pane',8),rev=ST) for x in([0] if L<7 else(-L/4,L/4)) for z in(1.2,6.2)]
        h.wall(p0,p1,G,eav-.7,ops,B);d=np.subtract(p1,p0)/L;n=np.array([d[1],-d[0]]);T=lambda u,o:(p0[0]+d[0]*u+n[0]*o,p0[1]+d[1]*u+n[1]*o)
        def bar(u0,u1,z0,z1,o,m=W):a,b=T(u0,o),T(u1,o);a0,b0=T(u0,0),T(u1,0);h.quad((*a,z0),(*b,z0),(*b,z1),(*a,z1),m);h.quad((*a,z1),(*b,z1),(*b0,z1),(*a0,z1),m);h.quad((*a0,z0),(*b0,z0),(*b,z0),(*a,z0),m);h.quad((*a0,z0),(*a,z0),(*a,z1),(*a0,z1),m);h.quad((*b,z0),(*b0,z0),(*b0,z1),(*b,z1),m)
        for o in ops:
            bar(o['c']-o['w']/2-.18,o['c']+o['w']/2+.18,o['z']-.2,o['z'],.14)
            if o.get('k')!='arch':bar(o['c']-o['w']/2-.12,o['c']+o['w']/2+.12,o['z']+o['h'],o['z']+o['h']+.24,.06)
        if big:
            zs=G+4.9+8.0-4.3
            for x in(-1.5,1.5):bar(c+x-.17,c+x+.17,G+4.9,G+12.4,-.2,W) # 竖梃
            for i in range(19):  # 拱券放射砖石
                t=math.pi*i/18;o=(math.cos(t),math.sin(t));k=i==9;a=.13 if not k else .2;r0,r1=4.3,4.95+(.2 if k else 0);q=[(c-r*math.cos(t+s2*a/r*1.0),zs+r*math.sin(t+s2*a/r)) for r,s2 in((r0,1),(r0,-1),(r1,-1),(r1,1))] if k or i in(0,18) else None
                if q:P=[(*T(u,.12),z) for u,z in q];P=P if np.cross(np.subtract(P[1],P[0]),np.subtract(P[3],P[0]))[:2]@n>0 else P[::-1];h.quad(*P,W)
        h.quad((*T(0,.12),0),(*T(L,.12),0),(*T(L,.12),G),(*T(0,.12),G),tint(GRAN,.95,.94,.92));h.quad((*T(0,.12),G),(*T(L,.12),G),(*T(L,0),G+.12),(*T(0,0),G+.12),W)
    for a,b,big in((3,4,1),(9,10,1),(2,3,0),(4,5,0),(8,9,0),(10,11,0),(5,6,0),(1,2,0),(7,8,0),(11,0,0)):armwall(cross[a],cross[b],big)
    h.wall(cross[6],cross[7],G,eav-.7,[],B);h.wall(cross[0],cross[1],G,eav-.7,[],B);h.mould(cross,M,W)
    # 山花（四面）与坡顶：红陶瓦
    s0=(rdg-eav)/ (ey+.0);T_=tint(RED,1.02,.96,.9);tr=.55
    for ax,s in(('x',-1),('x',1),('y',-1),('y',1)):
        hw=ey if ax=='x' else nx;en=ex if ax=='x' else ny;P=(lambda u,o:(s*o,u*s)) if ax=='x' else (lambda u,o:(-u*s,s*o));h_=rdg-eav
        o=np.array([*P(0,en),0]);ux=np.array([*np.subtract(P(1,en),P(0,en)),0]);h.plane(o,ux,(0,0,1),[(-hw,eav),(hw,eav),(0,rdg)],[],B);R=1.15;cz=eav+h_*.42
        # 白石斜檐：上皮、外皮、底皮
        for g in(-1,1):
            for (o0,z0),(o1,z1) in(((0,-.1),(.38,-.1)),((.38,-.1),(.38,.18)),((.38,.18),(.5,.28)),((.5,.28),(.5,.42)),((.5,.42),(-.55,.42)),((-.55,.42),(-.55,-.05))):
                q=[(*P(g*(hw+.5),en+o0),eav+z0),(*P(0,en+o0),rdg+.5*h_/hw*0+z0+.18),(*P(0,en+o1),rdg+z1+.18),(*P(g*(hw+.5),en+o1),eav+z1)];q=q if g<0 else [q[1],q[0],q[3],q[2]];h.quad(*q,W)
        for g in(-1,1):  # 屋面
            q=[(*P(g*(hw+.45),en-.5),eav+.02),(*P(g*(hw+.45),0),eav+.02),(*P(0,0),rdg+.2),(*P(0,en-.5),rdg+.2)];uv=[(0,0),(en-.5,0),(en-.5,hw*1.08),(0,hw*1.08)];h.quad(*(q if g>0 else q[::-1]),T_,uv if g>0 else uv[::-1])
        n2=26;pts=[(R*math.cos(t),cz+R*math.sin(t)) for t in np.linspace(0,2*math.pi,n2,endpoint=False)]  # 圆窗
        oo=o+np.array([*np.subtract(P(0,en+.05),P(0,en)),0]);h.plane(oo,ux,(0,0,1),pts,[],pane(2*R,cz-R,2*R,8,3,-R));
        for i in range(n2):
            a,b=pts[i],pts[(i+1)%n2];k=1.2;q=[(a[0]*k,(a[1]-cz)*k+cz),(b[0]*k,(b[1]-cz)*k+cz),b,a];o2=o+np.array([*np.subtract(P(0,en+.14),P(0,en)),0]);h.quad(*[o2+ux*u+np.array([0,0,v]) for u,v in q],W)
    # 八角鼓座
    ap=10.15;Rr=ap/math.cos(math.pi/8);oc=[(Rr*math.cos(math.pi/8+i*math.pi/4),Rr*math.sin(math.pi/8+i*math.pi/4)) for i in range(8)];zb,zt=eav+.2,21.35+G
    for i in range(8):h.wall(oc[i],oc[(i+1)%8],zb,zt,[],B,uvo=i*3.1);
    h.mould(oc,[(0,zt-1.0),(.1,zt-1.0),(.1,zt-.75),(0,zt-.75),(0,zt-.45),(.14,zt-.42),(.18,zt-.2),(.4,zt-.14),(.42,zt+.04),(.48,zt+.1),(-.3,zt+.16)],W);h.slab(ring_offset(oc,-.2),zt+.15,tint(COPPER,.95,.95,.95))
    zz=zt+.15;C=COPPER;r=9.75  # 三级环阶
    for i in range(3):h.rev(0,0,[(r,zz),(r,zz+.42),(r-.06,zz+.47),(r-.42,zz+.5)],C,72);zz+=.5;r-=.42
    top=27.49+G;a=r-.1;ri=top-zz;R=(a*a+ri*ri)/(2*ri);n=16;th=math.asin(min(1,a/R));pr=[(R*math.sin(th*(1-i/n)),top-R+R*math.cos(th*(1-i/n))) for i in range(n+1)];pr[-1]=(0,top);h.rev(0,0,pr,C,72)
    for k in range(36):  # 竖肋
        t=2*math.pi*k/36;c,s=math.cos(t),math.sin(t);w=.045
        for i in range(n-1):
            (r0,z0),(r1,z1)=pr[i],pr[i+1];o=.07;A=lambda r_,z_,q:(r_*c-q*s,r_*s+q*c,z_);h.quad(A(r0+o*.7,z0+o*.7,-w),A(r0+o*.7,z0+o*.7,w),A(r1+o*.6,z1+o*.8,w),A(r1+o*.6,z1+o*.8,-w),tint(C,.24,.28,.245));h.quad(A(r0,z0,w),A(r1,z1,w),A(r1+o*.6,z1+o*.8,w),A(r0+o*.7,z0+o*.7,w),C);h.quad(A(r1,z1,-w),A(r0,z0,-w),A(r0+o*.7,z0+o*.7,-w),A(r1+o*.6,z1+o*.8,-w),C)
    h.rev(0,0,[(1.5,top-.12),(1.5,top+.12),(1.3,top+.2),(0,top+.32)],C,32)
    # 后台：平顶砖楼
    bk=[(9.9,ny),(9.9,22.1),(-9.9,22.1),(-9.9,ny)];hb=11.9+G
    for i in range(3):L=math.dist(bk[i],bk[i+1]);h.wall(bk[i],bk[i+1],0,hb,[dict(c=L*(k+.5)/m_,w=1.3,z=z,h=2.1,d=.28,fill=('pane',8),rev=ST) for m_ in((3 if L<9 else 6),) for k in range(m_) for z in(G+1,G+4.8,G+8.3)],B,uvo=i*9)
    h.mould(bk,[(0,hb-.5),(.12,hb-.45),(.3,hb-.2),(.3,hb),(-.4,hb+.05)],W,closed=False);h.slab(bk[::1],hb-.02,mat('concrete',(.7,.7,.7),False))
    # 门廊体量
    ph=12.57+G;fl=yf+2.9;wx=6.55  # 列柱间凹廊
    h.wall((-pw,-ny),(-pw,yf),0,ph-1.9,[dict(c=3.9,w=1.4,z=G+1.2,h=2.6,d=.3,fill=('pane',8),rev=ST),dict(c=3.9,w=1.4,z=G+6.0,h=2.4,d=.3,fill=('pane',8),rev=ST)],B);h.wall((pw,yf),(pw,-ny),0,ph-1.9,[dict(c=3.9,w=1.4,z=G+1.2,h=2.6,d=.3,fill=('pane',8),rev=ST),dict(c=3.9,w=1.4,z=G+6.0,h=2.4,d=.3,fill=('pane',8),rev=ST)],B)
    for s in(-1,1):a,b=sorted((s*wx,s*pw));h.wall((a,yf),(b,yf),0,ph-1.9,[dict(c=2.0,w=1.25,z=G+1.6,h=2.5,d=.3,fill=('pane',8),rev=ST),dict(c=2.0,w=1.25,z=G+6.0,h=2.2,d=.3,fill=('pane',8),rev=ST)],B);h.wall(*(((s*wx,fl),(s*wx,yf)) if s>0 else((s*wx,yf),(s*wx,fl))),G,G+8.75,[],W)
    h.wall((-wx,fl),(wx,fl),G,G+8.75,[dict(k='arch',c=wx+x,w=2.1,z=G,h=4.3,d=.5,fill=BRONZE,rev=W) for x in(-4.1,0,4.1)]+[dict(c=wx+x,w=1.7,z=G+5.5,h=2.3,d=.35,fill=('pane',7),rev=W) for x in(-4.1,0,4.1)],W);h.slab([(-wx,yf-.6),(wx,yf-.6),(wx,fl),(-wx,fl)],G,GRAN);h.slab([(-wx,yf),(wx,yf),(wx,fl),(-wx,fl)],G+8.75,W,up=False)
    for x in(-4.1,0,4.1):  # 铜门分格与拱券线脚
        for sx in(-1,1):
            for z in(.3,1.5):h.box(x+sx*.5-.38,x+sx*.5+.38,fl+.42,fl+.46,G+z,G+z+1.0,tint(BRONZE,.14,.115,.08),True)
        h.box(x-.03,x+.03,fl+.4,fl+.47,G,G+3.2,DARK);h.box(x-1.05,x+1.05,fl+.36,fl+.46,G+2.85,G+3.05,W,True);h.box(x-1.3,x+1.3,fl-.14,fl,G+4.65,G+4.85,W,True)
        for i in range(6):t=math.pi*(i+.5)/6;h.quad(*[(x+r_*math.cos(t+e),fl+.47,G+3.25+r_*math.sin(t+e)) for r_,e in((.15,0),(.98,-.02),(.98,.02),(.15,.05))][::1],tint(BRONZE,.3,.25,.15))
    for x in(-5.55,-1.95,1.95,5.55):ionic(h,x,yf+.35,G,G+8.75,.52)
    for x in(-5.55,-1.95,1.95,5.55):h.box(x-.55,x+.55,fl-.18,fl,G,G+8.75,W)
    pr_=[(-pw,-ny),(-pw,yf),(pw,yf),(pw,-ny)];z=ph-1.95;h.mould(pr_,[(0,z-1.0),(.1,z-1.0),(.1,z-.7),(.15,z-.68),(.15,z-.4),(.05,z-.38),(.05,z+.15),(.16,z+.2),(.2,z+.36),(.48,z+.42),(.5,z+.6),(.6,z+.75),(0,z+.8),(0,z+.85)],W,closed=False);h.mould(pr_,[(-.05,z+.8),(-.05,z+1.75),(.06,z+1.8),(.06,z+1.95),(-.45,z+1.98),(-.45,z+.4)],W,closed=False);h.slab(pr_,z+.42,mat('concrete',(.72,.72,.72),False))
    h.box(-6.2,6.2,yf-.12,yf+.4,z+.82,z+2.35,W);h.box(-6.35,6.35,yf-.22,yf+.5,z+2.35,z+2.55,W,True)
    h.box(-pw-.12,-wx,yf-.12,-ny,0,.9,GRAN);h.box(wx,pw+.12,yf-.12,-ny,0,.9,GRAN)
    ns=11  # 台阶
    for i in range(ns):h.box(-8.3,8.3,yf-.6-(ns-1-i)*.36,yf+.1,G*i/ns,G*(i+1)/ns,tint(GRAN,1.05,1.03,1.0))
    for s in(-1,1):a,b=sorted((s*8.3,s*9.4));h.box(a,b,yf-3.4,yf+.1,0,G*.72,GRAN);h.box(a-.08,b+.08,yf-3.5,yf+.1,G*.72,G*.72+.18,W,True);h.rev(s*8.85,yf-2.8,[(.12,G*.72+.18),(.1,2.0),(.06,2.3),(.05,3.9),(.09,3.95)],BRONZE,10);h.rev(s*8.85,yf-2.8,[(0,3.95),(.2,4.05),(.26,4.25),(.2,4.45),(0,4.5)],mat('blank',(.9,.86,.75),False),16)
    h.solid([(-9.5,yf-3.6),(9.5,yf-3.6),(9.5,yf),(pw,yf),(pw,-ey),(ex,-ey),(ex,ey),(9.9,ey),(9.9,22.2),(-9.9,22.2),(-9.9,ey),(-ex,ey),(-ex,-ey),(-pw,-ey),(-pw,yf),(-9.5,yf)]);return h
def sundial():
    h=H('sundial',14.4,118.7,177.0,res=512);M=tint(WHITE,1.22,1.17,1.05);P=tint(GRAN,1.15,1.0,.93)
    h.box(-3.4,3.4,-3.4,3.4,0,.16,P);sq=lambda a:[(-a,-a),(a,-a),(a,a),(-a,a)]
    h.mould(sq(.98),[(0,.16),(0,.34),(.03,.36),(.03,.42),(-.04,.5),(-.05,.56),(-.02,.6),(-.02,.66),(-.1,.68),(-.1,.86),(-.02,.92),(0,1.0),(0,1.04),(-.98,1.04)],M);h.mould(sq(.76),[(0,1.04),(0,1.2),(.02,1.22),(.02,1.28),(-.04,1.32),(-.76,1.32)],M)
    for k in range(4):  # 莲瓣/齿饰
        a=k*math.pi/2;c,s=math.cos(a),math.sin(a)
        for i in range(12):
            x=-.9+i*1.8/11;o=lambda u,v,z:(u*c-v*s,u*s+v*c,z);h.quad(o(x-.055,-1.0,.5),o(x+.055,-1.0,.5),o(x+.055,-.97,.6),o(x-.055,-.97,.6),M)
    f=lambda t:.66-.36*t**.8+.05*math.sin(t*5.5);n=14;rows=[(f(i/n),1.32+1.36*i/n) for i in range(n+1)]
    for i in range(n):
        a,za=rows[i];b,zb=rows[i+1]
        A,B_=sq(a),sq(b)
        for k in range(4):j=(k+1)%4;h.quad((*A[k],za),(*A[j],za),(*B_[j],zb),(*B_[k],zb),M)
    for sx in(-1,1):  # 四角大涡卷
        for sy in(-1,1):
            for (z,r,o) in((1.52,.2,.62),(2.5,.13,.33)):
                x,y=sx*o,sy*o;d=np.array([sx,sy])/2**.5;t=np.array([-d[1],d[0]]);m_=18;w=.1
                ci=[(r*math.cos(q),r*math.sin(q)) for q in np.linspace(0,2*math.pi,m_,endpoint=False)]
                for e in(-1,1):h.plane((x+t[0]*w*e,y+t[1]*w*e,z),(e*d[0]*(1 if True else 1),e*d[1],0),(0,0,1),[(e*u,v) for u,v in ci],[],M) if e<0 else h.plane((x+t[0]*w,y+t[1]*w,z),(-d[0],-d[1],0),(0,0,1),ci,[],M)
                for i in range(m_):
                    a,b=ci[i],ci[(i+1)%m_];p=lambda q,e:(x+d[0]*q[0]+t[0]*w*e,y+d[1]*q[0]+t[1]*w*e,z+q[1]);h.quad(p(a,1),p(a,-1),p(b,-1),p(b,1),M)
    # 正面椭圆牌：行勝於言
    for k in range(4):
        a=k*math.pi/2;c,s=math.cos(a),math.sin(a);o=lambda u,v,z:np.array((u*c-v*s,u*s+v*c,z));up=o(0,.2,.92)-0;up=np.array(up);up/=np.linalg.norm(up);ux=np.array((c,s,0));q=[(.31*math.cos(t),.44*math.sin(t)) for t in np.linspace(0,2*math.pi,30,endpoint=False)];ctr=o(0,-.60,1.98);nn=np.cross(ux,up);h.plane(ctr,ux,up,q,[],M)
        for i in range(30):A,B2=q[i],q[(i+1)%30];pa,pb=ctr+ux*A[0]+up*A[1],ctr+ux*B2[0]+up*B2[1];h.quad(pa-nn*.2,pb-nn*.2,pb,pa,M);k1=1.1;h.quad(pa*1.0+nn*.0,pb,ctr+ux*B2[0]*k1+up*B2[1]*k1-nn*.03,ctr+ux*A[0]*k1+up*A[1]*k1-nn*.03,M)
        if k==0:h.text('行勝',ctr+ux*.13+up*.14,ux,up,.23,GOLD,1.15,True,d=.008);h.text('於言',ctr-ux*.13+up*.14,ux,up,.23,GOLD,1.15,True,d=.008)
    h.mould(sq(.33),[(0,2.66),(.05,2.68),(.07,2.76),(.07,2.82),(-.02,2.86),(-.33,2.87)],M);h.box(-.12,.12,-.1,.1,2.87,3.0,M)
    al=math.radians(40);nv=np.array([0,-math.cos(al),math.sin(al)])*-1;nv=np.array([0,-math.sin(math.radians(50)),math.cos(math.radians(50))]);ux=np.array([1.,0,0]);uz=np.cross(nv,ux);C_=np.array([0,0,3.24]);ci=[(.36*math.cos(t),.36*math.sin(t)) for t in np.linspace(0,2*math.pi,36,endpoint=False)];h.plane(C_+nv*.07,ux,uz,ci,[],M);h.plane(C_-nv*.07,-ux,uz,ci,[],M)
    for i in range(36):a,b=ci[i],ci[(i+1)%36];p=lambda q,e:C_+ux*q[0]+uz*q[1]+nv*.07*e;h.quad(p(a,-1),p(b,-1),p(b,1),p(a,1),M)
    g=C_+nv*.3
    for i in range(6):a,b=[(.012*math.cos(t),.012*math.sin(t)) for t in(i*math.pi/3,(i+1)*math.pi/3)];h.quad(C_+ux*a[0]+uz*a[1],C_+ux*b[0]+uz*b[1],g+ux*b[0]+uz*b[1],g+ux*a[0]+uz*a[1],BRONZE)
    for i in range(12):t=i*math.pi/6;d=ux*math.cos(t)+uz*math.sin(t);e=np.cross(nv,d);o=C_+nv*.0705;h.quad(o+d*.27-e*.006,o+d*.34-e*.006,o+d*.34+e*.006,o+d*.27+e*.006,tint(DARK,.2,.18,.15))
    h.rect(-1.1,1.1,-1.1,1.1);return h
def xuetang():
    O=[(48.2,145.2),(61.2,136.1),(149.1,143.7),(156.9,154.4),(154.0,187.8),(141.2,186.7),(142.9,167.1),(133.9,155.3),(72.1,150.0),(59.0,160.1),(57.2,180.9),(45.2,179.9)];h=H('xuetang',54.7,140.65,215.0,res=2048);R=[h.loc(*p) for p in O];B=tint(GBRICK,.86,.86,.9);W=WHITE;z0,fh=1.15,4.45;eav=10.5
    n=len(R)
    for i in range(n):
        a,b=R[i],R[(i+1)%n];L=math.dist(a,b);d=np.subtract(b,a)/L;nn=np.array([d[1],-d[0]]);T=lambda u,o,z:(a[0]+d[0]*u+nn[0]*o,a[1]+d[1]*u+nn[1]*o,z)
        if i==0:continue
        nb=max(1,round((L-1.6)/3.35));bw=(L-1.6)/nb;h.quad(T(0,.09,0),T(L,.09,0),T(L,.09,z0),T(0,.09,z0),tint(GRAN,.86,.86,.86));h.quad(T(0,.09,z0),T(L,.09,z0),T(L,0,z0+.1),T(0,0,z0+.1),W);h.fwall(a,b,z0,eav-.5,B,bw,9,2,fh,z0,i,uvo=i*7.3,margin=.8,n=nb)
        for k in range(nb):  # 窗套、窗台、拱心石
            c=.8+bw*(k+.5);w=1.35/2
            for f in(0,1):
                zb=z0+f*fh+.8;ht=2.6
                for x0,x1,y0,y1,o in((-w-.2,w+.2,zb-.2,zb,.16),(-w-.16,-w,zb,zb+ht,.05),(w,w+.16,zb,zb+ht,.05),(-w-.2,w+.2,zb+ht,zb+ht+.28,.07),(-.13,.13,zb+ht-.0,zb+ht+.4,.13)):
                    q=[T(c+x0,o,y0),T(c+x1,o,y0),T(c+x1,o,y1),T(c+x0,o,y1)];b0=[T(c+x0,0,y0),T(c+x1,0,y0),T(c+x1,0,y1),T(c+x0,0,y1)];h.quad(*q,W)
                    for e in range(4):h.quad(b0[e],b0[(e+1)%4],q[(e+1)%4],q[e],W)
        for u in(0.02,L-.02):  # 转角白石隅
            for k in range(12):
                w_=.62 if k%2 else .42;u0,u1=(0,w_) if u<1 else(L-w_,L);zz=z0+.2+k*.72;q=[T(u0,.05,zz),T(u1,.05,zz),T(u1,.05,zz+.62),T(u0,.05,zz+.62)];h.quad(*q,W);b0=[T(u0,0,zz),T(u1,0,zz),T(u1,0,zz+.62),T(u0,0,zz+.62)];[h.quad(b0[e],b0[(e+1)%4],q[(e+1)%4],q[e],W) for e in range(4)]
    h.mould(R,[(0,z0+fh-.1),(.1,z0+fh-.06),(.13,z0+fh+.12),(0,z0+fh+.2)],W);h.mould(R,[(0,eav-.95),(.08,eav-.92),(.08,eav-.6),(.16,eav-.55),(.2,eav-.36),(.55,eav-.3),(.58,eav-.1),(.68,eav),(.2,eav+.06)],W);RT=tint(RED,.66,.52,.50);h.roof(ring_offset(R,.5),eav,.68,RT,step=1.1)
    # 山形小塔楼（两端）
    def tower(cx,cy,ang,s,zt):
        c,q=math.cos(ang),math.sin(ang);r=[(cx+x*c-y*q,cy+x*q+y*c) for x,y in((-s,-s),(s,-s),(s,s),(-s,s))]
        h.mould(r,[(0,eav-1),(0,zt-.5),(.1,zt-.48),(.4,zt-.2),(.45,zt),(.2,zt+.03)],W);h.roof(ring_offset(r,.25),zt,1.5,RT,dmax=1.5,step=.75,curve=lambda d:2.6*(d/1.5)**.75,top=tint(RT,.85,.75,.74))
    for a,b in((4,5),(10,11)):p=(np.add(R[a],R[b])/2);d=np.subtract(R[b],R[a]);L=np.hypot(*d);e=np.array([-d[1],d[0]])/L*4.6;tower(*(p+e),math.atan2(d[1],d[0]),L/2-.15,eav+1.0)
    # 转角主入口：白石面
    a,b=R[0],R[1];L=math.dist(a,b);yf=-1.1;xs=5.2;zc=eav+1.35
    h.quad((a[0],a[1],0),(b[0],b[1],0),(b[0],b[1],eav-.5),(a[0],a[1],eav-.5),B)
    for s in(-1,1):x=s*(L/2-1.3);h.wall((x-1.0,-.06),(x+1.0,-.06),z0,eav-.9,[dict(c=1.0,w=.9,z=z0+.8,h=2.5,d=.25,fill=('pane',7)),dict(c=1.0,w=.9,z=z0+fh+.8,h=2.5,d=.25,fill=('pane',7))],W)
    wq=3.6;GP=tint(GBRICK,.80,.80,.85)  # 照片：白石中段两侧各一条灰砖墩
    h.wall((-wq,yf),(wq,yf),0,5.45,[dict(k='arch',c=wq,w=2.3,z=.45,h=3.7,d=.7,fill=tint(BRONZE,.1,.045,.03),rev=W,rise=1.0)]+[dict(c=wq+s*2.35,w=.8,z=1.9,h=2.0,d=.25,fill=('pane',7)) for s in(-1,1)],W)
    for s in(-1,1):
        a_,b_=sorted((s*wq,s*xs));h.wall((a_,yf+.16),(b_,yf+.16),0,zc-1.3,[],GP);h.wall(*(((s*wq,yf+.16),(s*wq,yf)) if s>0 else((s*wq,yf),(s*wq,yf+.16))),0,zc-1.3,[],W)
        h.box(s*2.35-.55,s*2.35+.55,yf-.07,yf+.02,1.72,1.9,W,True);h.box(s*2.35-.52,s*2.35+.52,yf-.06,yf+.02,3.9,4.12,W,True);h.box(s*1.55-.1,s*1.55+.1,yf-.32,yf-.02,3.25,3.75,tint(DARK,.1,.1,.1),True)
        for z in(5.3,zc-1.55):h.box(a_-.06,b_+.06,yf+.04,yf+.2,z,z+.3,W,True)
    h.wall((-xs,1),(-xs,yf+.16),0,zc,[],GP);h.wall((xs,yf+.16),(xs,1),0,zc,[],GP);h.box(-xs-.06,xs+.06,yf+.06,0,0,.75,GRAN);h.box(-wq-.06,wq+.06,yf-.1,0,0,.75,GRAN)
    for x in(-.58,.58):[h.box(x-.42,x+.42,yf+.62,yf+.68,z,z+dz,tint(BRONZE,.14,.06,.035),True) for z,dz in((.75,.9),(1.85,1.5))]
    h.mould([(-wq,.2),(-wq,yf),(wq,yf),(wq,.2)],[(0,5.25),(.12,5.3),(.18,5.5),(.32,5.56),(.34,5.72),(0,5.78)],W,closed=False)
    zl=5.75;ry=yf+2.0;lw=3.0  # 二层凹廊
    for s in(-1,1):a_,b_=sorted((s*lw,s*wq));h.wall((a_,yf),(b_,yf),zl,zc-1.3,[],W);h.wall(*(((s*lw,ry),(s*lw,yf)) if s>0 else((s*lw,yf),(s*lw,ry))),zl,zc-1.3,[],W)
    h.wall((-lw,ry),(lw,ry),zl,zc-1.3,[dict(k='arch',c=lw+x,w=1.7,z=zl+.1,h=3.6,d=.3,fill=('pane',7),rise=.5) for x in(-1.35,1.35)],W);h.slab([(-lw,yf),(lw,yf),(lw,ry),(-lw,ry)],zl,W);h.slab([(-lw,yf),(lw,yf),(lw,ry),(-lw,ry)],zc-1.35,W,up=False)
    for x in(-2.7,-2.1,2.1,2.7):h.box(x-.24,x+.24,yf-.1,yf+.4,zl,zl+1.0,W);h.rev(x,yf+.15,[(.22,zl+1),(.24,zl+1.06),(.19,zl+1.12),(.185,zl+2.2),(.16,zc-1.75),(.16,zc-1.7),(.24,zc-1.55)],W,18);h.box(x-.24,x+.24,yf-.09,yf+.39,zc-1.55,zc-1.35,W,True)
    h.box(-1.9,1.9,yf-.02,yf+.22,zl+.85,zl+1.0,W,True);h.box(-1.9,1.9,yf-.02,yf+.22,zl,zl+.14,W)
    for i in range(12):h.rev(-1.75+i*3.5/11,yf+.1,[(.05,zl+.14),(.05,zl+.2),(.085,zl+.36),(.04,zl+.62),(.05,zl+.8),(.06,zl+.85)],W,10)
    h.box(-xs,xs,yf,0,zc-1.35,zc,W);h.mould([(-xs,.6),(-xs,yf),(xs,yf),(xs,.6)],[(0,zc-.42),(.1,zc-.38),(.14,zc-.2),(.45,zc-.14),(.47,zc+.02),(.55,zc+.12),(0,zc+.2)],W,closed=False);h.text('堂學華清',(-1.62,yf-.005,zc-.86),(1,0,0),(0,0,1),.52,tint(BLACK,.03,.03,.03),2.08,d=.015)
    h.box(-xs+.1,xs-.1,yf+.15,5,zc+.1,zc+1.0,W);h.box(-xs,xs,yf+.05,5.1,zc+1.0,zc+1.15,W,True);m=[(-xs+.5,yf+.6),(xs-.5,yf+.6),(xs-.5,7),(-xs+.5,7)];h.roof(m,zc+1.1,1,RT,dmax=1.9,step=.32,curve=lambda d:3.1*(d/1.9)**.62,top=tint(RT,.8,.7,.7));h.rev(0,2.6,[(.05,zc+4.1),(.035,zc+9.5),(0,zc+9.52)],tint(DARK,.2,.2,.2),8)
    c0=arch(0,2.0,zc+1.15,zc+2.0);h.plane((0,yf+.5,0),(1,0,0),(0,0,1),c0,[],W);h.plane((0,yf+.48,0),(1,0,0),(0,0,1),[(x*.6,(z-zc-1.7)*.6+zc+1.9) for x,z in c0],[],pane(1.4,zc+1.3,1.5,7,5,-.7));[h.quad((c0[i][0],yf+.5,c0[i][1]),(c0[i][0],yf+2,c0[i][1]),(c0[(i+1)%len(c0)][0],yf+2,c0[(i+1)%len(c0)][1]),(c0[(i+1)%len(c0)][0],yf+.5,c0[(i+1)%len(c0)][1]),RT) for i in range(1,len(c0))]
    for i in range(3):h.box(-2.2-.35*(2-i),2.2+.35*(2-i),yf-.5-.36*(2-i),yf,0,.15*(i+1),GRAN)
    # 屋顶弧形老虎窗
    for i,k in((1,7),(8,5),(2,1),(3,2),(11,2),(9,1),(6,1)):
        a,b=R[i],R[(i+1)%n];L=math.dist(a,b);d=np.subtract(b,a)/L;nn=np.array([d[1],-d[0]])
        for j in range(k):
            u=L*(j+.5)/k;p=np.add(a,d*u)-nn*2.2;zr=eav+.68*2.6;w=.75
            pr=[(w*math.cos(t),.62*math.sin(t)) for t in np.linspace(0,math.pi,9)];o=(*(p+nn*.35),zr-.25);h.plane(o,(*d,0),(0,0,1),[(x,z+.35) for x,z in pr]+[(-w,0),(w,0)][:2],[],W);h.plane((*(p+nn*.37),zr-.25),(*d,0),(0,0,1),[(x*.6,z*.65+.4) for x,z in pr],[],DARK)
            for e in range(8):(x0,y0),(x1,y1)=pr[e],pr[e+1];A=lambda x,z,o_:(*(p+d*x*1.12+nn*(.45-o_)),zr+.12+z*1.12);h.quad(A(x0,y0,0),A(x0,y0,2.1),A(x1,y1,2.1),A(x1,y1,0),RT)
    h.solid(R);h.rect(-xs-.1,xs+.1,yf-1.3,1);return h
def science():
    O=[(-36.0,236.5),(-57.6,235.0),(-53.3,174.1),(-31.8,175.6)];h=H('science',-33.9,206.05,94.0,res=2048);R=[h.loc(*p) for p in(O[0],O[1],O[2],O[3])];x0,x1=min(p[0] for p in R),max(p[0] for p in R);y1=max(p[1] for p in R);B=tint(RBRICK,.98,.86,.8);S=tint(STONE,1.0,.95,.88);zb,fh,ev=1.1,3.85,13.0;R=[(x0,0),(x1,0),(x1,y1),(x0,y1)]
    for i in range(4):
        a,b=R[i],R[(i+1)%4];L=math.dist(a,b);nb=round((L-2)/3.8)
        if i==0:
            m=(x0+x1)/2;w=4.6
            for p,q,s in((x0,m-w,1),(m+w,x1,5)):h.fwall((p,0),(q,0),zb,ev-.6,B,3.7,10,3,fh,zb,s,uvo=p,n=round((q-p-1.6)/3.7))
        else:h.fwall(a,b,zb,ev-.6,B,3.8,10,3,fh,zb,i,uvo=i*11,n=nb)
    h.mould(R,[(.12,0),(.12,zb-.1),(0,zb)],tint(GRAN,.95,.93,.9));h.mould(R,[(0,zb+fh-.05),(.07,zb+fh),(.07,zb+fh+.18),(0,zb+fh+.24)],S);h.mould(R,[(0,ev-.65),(.08,ev-.62),(.1,ev-.4),(.3,ev-.34),(.75,ev-.28),(.78,ev-.05),(.8,ev),(0,ev+.02)],tint(S,.8,.75,.68));G_=tint(GREY,1.15,.98,.8);h.roof(ring_offset(R,.95),ev-.05,.56,G_,step=1.6)
    m=(x0+x1)/2;w=4.6;yf=-.95;zt=ev+1.6  # 中部凸出：弧形山墙、拱门
    h.wall((m-w,yf),(m+w,yf),0,ev,[dict(k='arch',c=w,w=3.0,z=.6,h=4.6,d=1.1,fill=('pane',7),rev=S)]+[dict(k='arch',c=w+x,w=1.15,z=1.6,h=2.7,d=.3,fill=('pane',7),rev=S) for x in(-3.1,3.1)]+[dict(c=w+x,w=1.5,z=zb+fh*f+1.0,h=2.0,d=.28,fill=('pane',7),rev=S) for f in(1,2) for x in(-2.9,0,2.9) if not(f==1 and x==0)],B);h.wall((m-w,0),(m-w,yf),0,ev,[],B);h.wall((m+w,yf),(m+w,0),0,ev,[],B)
    pd=[(-w,ev),(w,ev),(w,ev+.3),(3.2,ev+.55)]+[(2.4*math.cos(t),ev+.7+1.5*math.sin(t)) for t in np.linspace(0,math.pi,14)]+[(-3.2,ev+.55),(-w,ev+.3)];h.plane((m,yf,0),(1,0,0),(0,0,1),pd,[],B)
    for i in range(1,len(pd)-0):
        a,b=pd[i],pd[(i+1)%len(pd)]
        if i==len(pd)-1:break
        for q0,q1 in(((yf-.18,0),(yf+.5,0)),):h.quad((m+a[0],yf-.18,a[1]),(m+a[0],yf+3.2,a[1]),(m+b[0],yf+3.2,b[1]),(m+b[0],yf-.18,b[1]),S);h.quad((m+b[0],yf-.18,b[1]),(m+b[0],yf-.18,b[1]-.28),(m+a[0],yf-.18,a[1]-.28),(m+a[0],yf-.18,a[1]),S);h.quad((m+a[0],yf,a[1]-.28),(m+a[0],yf-.18,a[1]-.28),(m+b[0],yf-.18,b[1]-.28),(m+b[0],yf,b[1]-.28),S)
    ci=[(.62*math.cos(t),ev+.75+.62*math.sin(t)) for t in np.linspace(0,2*math.pi,24,endpoint=False)];h.plane((m,yf-.06,0),(1,0,0),(0,0,1),ci,[],S);h.box(m-2.1,m+2.1,yf-.14,yf,5.45,6.05,S,True);h.text('SCIENCE',(m-1.5,yf-.15,5.75),(1,0,0),(0,0,1),.3,tint(BLACK,.05,.04,.03),.6,d=.01,font='lxgw-wenkai-tc');h.text('BVILDING',(m+.12,yf-.15,5.75),(1,0,0),(0,0,1),.3,tint(BLACK,.05,.04,.03),.58,d=.01,font='lxgw-wenkai-tc');h.text('館學科',(m-.62,yf-.02,ev-.75),(1,0,0),(0,0,1),.5,tint(BLACK,.05,.04,.03),1.25,d=.02)
    for i in range(4):h.box(m-2.6-.3*(3-i),m+2.6+.3*(3-i),yf-.4-.34*(3-i),yf+1,0,.15*(i+1),GRAN)
    ym=y1/2
    for s in(-1,1):  # 长天窗
        xa,xb=sorted((m+s*7,m+s*17));y=4.4;z=ev+.56*(y+.95);h.box(xa,xb,y,y+3.2,z-.5,z+1.15,tint(G_,.9,.85,.75),top=False);h.quad((xa+.2,y-.02,z+.1),(xb-.2,y-.02,z+.1),(xb-.2,y-.02,z+.95),(xa+.2,y-.02,z+.95),dict(l=LAY['blank'],t=(.6,.6,.58),F=(0,(xb-xa-.4)/6,6,z+.1),G=(1,.85,8,3)),[(0,z+.1),(xb-xa-.4,z+.1),(xb-xa-.4,z+.95),(0,z+.95)]);h.quad((xa-.25,y-.35,z+1.1),(xb+.25,y-.35,z+1.1),(xb+.25,y+3.9,z+2.25),(xa-.25,y+3.9,z+2.25),G_)
    h.solid(R);h.rect(m-w-.2,m+w+.2,yf-1.6,.2);return h
def tongfang():
    O=[(59.5,176.9),(87.0,179.2),(85.7,195.0),(58.1,192.7)];h=H('tongfangbu',73.2,178.05,175.2,res=1024);x=13.8;y1=15.85;B=tint(GBRICK,1.02,.94,.86);S=STONE;R=[(-x,0),(x,0),(x,y1),(-x,y1)];ev=5.2;BL=('pane',11)
    h.wall(R[0],R[1],0,ev,[dict(c=x+k*3.9,w=1.5,z=1.15,h=2.7,d=.22,fill=BL,rev=S) for k in(-3,-2,-1,1,2,3)]+[dict(k='arch',c=x,w=2.1,z=.5,h=3.4,d=.4,fill=tint(BRONZE,.13,.17,.2),rev=S,rise=.7)],B)
    for i in(1,2,3):a,b=R[i],R[(i+1)%4];L=math.dist(a,b);n=round((L-2)/3.9);h.wall(a,b,0,ev,[dict(c=1+(L-2)*(k+.5)/n,w=1.4,z=1.15,h=2.7,d=.22,fill=BL,rev=S) for k in range(n)],B,uvo=i*8)
    for k in(-3,-2,-1,1,2,3):h.box(k*3.9-.95,k*3.9+.95,-.12,0,1.0,1.15,WHITE,True);h.box(k*3.9-.9,k*3.9+.9,-.05,0,3.85,4.1,WHITE,True)
    h.mould(R,[(.08,0),(.08,.75),(0,.82)],GRAN);h.mould(R,[(0,ev-.4),(.1,ev-.36),(.16,ev-.12),(.4,ev-.06),(.42,ev+.06),(0,ev+.08)],WHITE);RT=tint(RED,.95,.86,.82);h.roof(ring_offset(R,.7),ev,.62,RT,step=1.3)
    # 门廊
    for s in(-1,1):h.box(s*2.2-.24,s*2.2+.24,-2.5,-2.02,0,3.75,B);h.box(s*2.2-.3,s*2.2+.3,-2.56,-1.96,3.75,3.95,WHITE,True)
    h.box(-2.7,2.7,-2.6,0,3.95,4.35,WHITE,True);h.gable(-2.7,2.7,-2.6,1.8,4.35,1.5,RT,over=.35,axis='y',wallm=B);h.box(-1.25,1.25,-2.66,-2.6,3.86,4.42,WHITE,True);h.text('部方同',(-.72,-2.665,4.14),(1,0,0),(0,0,1),.42,tint(BLACK,.03,.03,.03),1.7,d=.01)
    for i in range(3):h.box(-2.9,2.9,-2.7-.33*(2-i),0,0,.16*(i+1),GRAN)
    h.solid(R);h.rect(-3,3,-3.3,.2);return h
B={'gate':gate,'hall':hall,'sundial':sundial,'xuetang':xuetang,'science':science,'tongfang':tongfang}
if __name__=='__main__':
    for n in sys.argv[1:] or B:B[n]().finish()
