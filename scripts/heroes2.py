"""中央主楼、新清华学堂、艺术博物馆、综合体育馆、天文台、工字厅(含水木清华)、古月堂、亭子。轮廓来自 OSM，高度与细部按照片比例估算"""
import sys;sys.path.insert(0,'scripts')
from hero import *
from heroes1 import urn
from shapely.geometry import Polygon
def loclist(h,O):return[h.loc(*p) for p in O]
def mainb():
    O=[(745.8,70.3),(744.8,107.1),(726.1,106.5),(726.4,96.9),(710.5,96.3),(709.5,137.0),(705.0,143.4),(699.3,146.9),(692.2,148.5),(685.6,147.8),(679.4,145.2),(675.0,141.6),(670.5,136.2),(671.6,95.5),(655.2,95.0),(654.9,105.1),(636.2,104.6),(637.3,67.2)]
    h=H('mainbuilding',691.5,68.75,178.4,res=2048);C=mat('plaster',(1.02,.93,.8));S=tint(STONE,1.12,1.08,1.0);fh=3.75;zb=1.2
    def block(x0,x1,y0,y1,z0,fl,bay,z1=None,sides=(1,1,1,1),pil=True):
        z1=z1 or z0+fl*fh+1.0;R=[(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
        for i in range(4):
            if not sides[i]:continue
            a,b=R[i],R[(i+1)%4];L=math.dist(a,b);n=max(1,round((L-1.6)/bay));bw=(L-1.6)/n;h.fwall(a,b,z0,z1,C,bay,3,fl,fh,z0,i+x0*.1,uvo=i*13.7+x0,margin=.8,n=n)
            if pil:
                d=np.subtract(b,a)/L;nn=np.array([d[1],-d[0]])
                for k in range(n+1):
                    c=.8+bw*k;A=lambda u,o:(a[0]+d[0]*u+nn[0]*o,a[1]+d[1]*u+nn[1]*o);w=.38;q=[A(c-w,0),A(c-w,.32),A(c+w,.32),A(c+w,0)];zt=z1-1.2
                    for e in range(3):h.quad((*q[e],z0+fh),(*q[e+1],z0+fh),(*q[e+1],zt),(*q[e],zt),C)
        h.mould(R,[(0,z1-1.25),(.4,z1-1.2),(.4,z1-.95),(.12,z1-.9),(.12,z1-.3),(.7,z1-.2),(.75,z1+.05),(.0,z1+.1),(0,z1+.9),(.08,z1+.92),(.08,z1+1.05),(-.35,z1+1.06),(-.35,z1)],S);h.slab(ring_offset(R,-.2),z1,mat('concrete',(.75,.75,.74),False));h.mould(R,[(.15,0),(.15,zb-.05),(0,zb)],GRAN) if z0<2 else None;h.mould(R,[(0,z0+fh-.1),(.1,z0+fh-.05),(.12,z0+fh+.25),(0,z0+fh+.32)],S);return z1
    block(-36.3,36.3,1.2,28,zb,10,4.0);block(-24,24,3.5,25,zb+10*fh+1,1,4.0,pil=False);block(-9,9,6,20,zb+11*fh+3,1,3.6,pil=False)
    for s in(-1,1):a,b=sorted((s*36.0,s*54.2));block(a,b,-.8,37.0,zb,7,4.0)
    r=[(-20.5,28),(-20.5,68)]+[(-20.5*math.cos(t),68+10.8*math.sin(t)) for t in np.linspace(.15,math.pi-.15,12)]+[(20.5,68),(20.5,28)];r=r[::-1]
    for i in range(len(r)-1):L=math.dist(r[i],r[i+1]);h.fwall(r[i],r[i+1],0,15,C,4,3,3,4.4,zb,i,uvo=i*5,margin=.5)
    h.mould(r,[(0,14),(.4,14.1),(.5,15),(0,15.1),(0,15.8),(-.4,15.8),(-.4,14.9)],S,closed=False);h.slab(r,15,mat('concrete',(.75,.75,.74),False))
    # 门廊：三层高方柱、宽台阶
    for k in range(8):x=-17.5+k*5;h.box(x-.75,x+.75,-7.6,-6.1,2.0,13.0,S);h.box(x-.95,x+.95,-7.8,-5.9,2.0,2.6,S);h.box(x-.95,x+.95,-7.8,-5.9,12.5,13.0,S,True)
    p=[(-19.5,1.2),(-19.5,-8.2),(19.5,-8.2),(19.5,1.2)];h.mould(p,[(-.3,13),(0,13),(0,14.1),(.12,14.15),(.12,14.5),(.8,14.7),(.85,15.1),(0,15.15),(0,16.0),(-.4,16.0),(-.4,15.2)],S,closed=False);h.slab(p,13.0,S,up=False);h.slab(p,15.2,S);h.wall((-18,1.1),(18,1.1),2,13,[dict(c=18+x,w=3.2,z=2.0,h=4.2,d=.4,fill=('pane',7),rev=S) for x in(-15,-10,-5,0,5,10,15)]+[dict(c=18+x,w=3.2,z=7.2,h=4.6,d=.4,fill=('pane',7),rev=S) for x in(-15,-10,-5,0,5,10,15)],S)
    h.box(-21,21,-9,1.2,0,2.0,GRAN);n=13
    for i in range(n):h.box(-19,19,-9-(n-1-i)*.38-.38,-8.9,2.0*i/n,2.0*(i+1)/n,tint(GRAN,1.05,1.04,1.02))
    for s in(-1,1):a,b=sorted((s*19,s*21));h.box(a,b,-14.5,-8.9,0,1.5,GRAN)
    h.solid([(-54.4,-1),(-36.3,-1),(-36.3,1.2),(-21,1.2),(-21,-14.5),(21,-14.5),(21,1.2),(36.3,1.2),(36.3,-1),(54.4,-1),(54.4,37),(36,37),(36,28),(20.5,28),(20.5,68),(12,77),(0,79),(-12,77),(-20.5,68),(-20.5,28),(-36,28),(-36,37),(-54.4,37)]);return h
def newhall():
    h=H('newhall',428.6,68.0,272.5,res=2048);B=mat('brick_modern',(1.55,.92,.62));B2=tint(B,1.4,.82,.55);GD=mat('blank',(.55,.36,.12),False);R0,R1=32.4,34.2;n=44;top=20.5
    P=lambda r,i:(r*math.sin(2*math.pi*i/n),-r*math.cos(2*math.pi*i/n))
    for i in range(n):
        a,b=P(R0,i),P(R0,i+1);L=math.dist(a,b);ent=i in(n-3,n-2,n-1,0,1,2);h.wall(a,b,0,6.2,[dict(c=L/2,w=L*.9,z=2.2,h=3.4,d=.6,fill=('pane',7),rev=GD)] if ent else [],B,uvo=i*L)
        a,b=P(R1,i),P(R1,i+1);L=math.dist(a,b);c=L/2
        op=[dict(k='poly',c=c,w=1.7,z=11.4,h=5.6,d=.45,pts=[(0,0),(.55,1.2),(.85,2.8),(.55,4.4),(0,5.6),(-.55,4.4),(-.85,2.8),(-.55,1.2)],fill=('pane',7),rev=B2),dict(k='poly',c=c,w=1.0,z=7.0,h=1.5,d=.35,pts=[(-.28,0),(.28,0),(.5,1.5),(-.5,1.5)],fill=('pane',7),rev=B2)];h.wall(a,b,6.2,top,op,B,uvo=i*L);h.quad((*P(R0,i),6.2),(*P(R1,i),6.2),(*P(R1,i+1),6.2),(*P(R0,i+1),6.2),B2)
        # 菱形窗之间的折面砖肋
        d=np.subtract(b,a)/L;nn=np.array([d[1],-d[0]]);A=lambda u,o,z:(a[0]+d[0]*u+nn[0]*o,a[1]+d[1]*u+nn[1]*o,z)
        for u0,sg in((0,1),(L,-1)):
            t=[A(u0,.55,14.2),A(u0,.0,18.2),A(u0,0,10.2),A(c-sg*.9,0,14.2)];f=[(t[0],t[1],t[3]),(t[2],t[0],t[3])]
            for q in f:q=q if sg<0 else(q[1],q[0],q[2]);h.quad(q[0],q[1],q[2],q[2],B)
        if ent:h.quad((*P(R1+3.4,i),6.0),(*P(R1+3.4,i+1),6.0),(*P(R1,i+1),6.6),(*P(R1,i),6.6),GD);h.quad((*P(R1,i),5.9),(*P(R1,i+1),5.9),(*P(R1+3.4,i+1),5.4),(*P(R1+3.4,i),5.4),GD);h.quad((*P(R1+3.4,i),5.4),(*P(R1+3.4,i+1),5.4),(*P(R1+3.4,i+1),6.0),(*P(R1+3.4,i),6.0),GD)
    rg=[P(R1,i) for i in range(n)];h.mould(rg,[(0,top-.1),(.12,top-.05),(.12,top+.5),(-.6,top+.5),(-.6,top-.4)],B2);h.slab(ring_offset(rg,-.4),top-.3,mat('concrete',(.7,.68,.66),False))
    rg2=[(x*.72,y*.72) for x,y in rg];h.mould(rg2,[(0,top-.3),(0,top+4.5),(-.4,top+4.5)],B);h.slab(rg2,top+4.4,mat('concrete',(.7,.68,.66),False))
    q=loclist(h,[(436.1,29.8),(470.6,31.6),(470.0,44.2),(481.0,44.6),(478.0,109.8),(432.4,106.9)]);q=q if Polygon(q).exterior.is_ccw else q[::-1]
    for i in range(6):a,b=q[i],q[(i+1)%6];L=math.dist(a,b);h.fwall(a,b,0,15.5,B,4.2,2,3,4.6,.8,i,uvo=i*17,margin=1)
    h.mould(q,[(0,15),(.15,15.05),(.15,16.2),(-.4,16.2),(-.4,15.2)],B2);h.slab(q,15.4,mat('concrete',(.7,.68,.66),False));bx=ring_offset(q,-9);h.mould(bx,[(0,15),(0,24),(-.4,24)],B);h.slab(bx,23.9,mat('concrete',(.7,.68,.66),False))
    ns=14  # 扇形大台阶（朝西）
    for i in range(ns):
        r=R1+3.5+(ns-i)*.42;z0,z1=2.2*i/ns,2.2*(i+1)/ns;K=20;an=np.linspace(-.62,.62,K+1);f=lambda r,t:(r*math.sin(t),-r*math.cos(t))
        for k in range(K):a,b=f(r,an[k]),f(r,an[k+1]);c,d=f(R0-.2,an[k+1]),f(R0-.2,an[k]);h.quad((*a,z0),(*b,z0),(*b,z1),(*a,z1),tint(GRAN,1.05,.95,.88));rr=r-.42 if i<ns-1 else R0-.7;c,d=f(rr,an[k+1]),f(rr,an[k]);h.quad((*a,z1),(*b,z1),(*c,z1),(*d,z1),tint(GRAN,1.1,1.0,.92))
    for s in(-1,1):t=s*.63;a,b=(R0*math.sin(t),-R0*math.cos(t)),((R1+9.5)*math.sin(t),-(R1+9.5)*math.cos(t));L=math.dist(a,b);a,b=(a,b) if s<0 else(b,a);h.wall(a,b,0,2.4,[],B);h.wall(b,a,0,2.4,[],B)
    for k in range(6):  # 红砖灯柱 + 黑色格构灯笼
        t=-.78+k*.312;x,y=52*math.sin(t),-52*math.cos(t);h.box(x-.75,x+.75,y-.75,y+.75,0,6.6,B);F=tint(DARK,.03,.03,.03)
        for sx in(-1,1):
            for sy in(-1,1):h.quad(*[(x+sx*(.55+e*.35)+w*.05,y+sy*(.55+e*.35),6.6+e*2.2) for e,w in((0,-1),(0,1),(1,1),(1,-1))],F);h.quad(*[(x+sx*(.55+e*.35),y+sy*(.55+e*.35)+w*.05,6.6+e*2.2) for e,w in((0,-1),(0,1),(1,1),(1,-1))],F)
        for z,r in((7.3,.68),(8.0,.78),(8.8,.92)):h.mould([(x-r,y-r),(x+r,y-r),(x+r,y+r),(x-r,y+r)],[(0,z),(0,z+.1),(-.1,z+.1),(-.1,z),(0,z)],F)
        h.box(x-.42,x+.42,y-.42,y+.42,6.7,8.6,mat('blank',(.85,.7,.45),False));h.rect(x-.8,x+.8,y-.8,y+.8)
    st=[(43.7*math.sin(t),-43.7*math.cos(t)) for t in np.linspace(-.63,.63,9)];h.solid([(34.2*math.sin(t),-34.2*math.cos(t)) for t in np.linspace(.63,2*math.pi-.63,30)]+st);h.solid(q);return h
def museum():
    h=H('museum',957.5,67.4,178.2,res=2048);c=['#'];A=mat('brick_modern',(1.35,1.08,.92));x0,x1=-77.5,77.5;D=58.3
    def banded(R,z0,z1,m1=mat('stone',(1.0,.76,.64)),m2=mat('stone',(.84,.6,.5)),st=.75):
        z=z0;k=0
        while z<z1-1e-3:zz=min(z1,z+st);h.mould(R,[(0,z),(0,zz-.04),(-.05,zz-.03),(-.05,zz),(0,zz)],m1 if k%3 else m2);z=zz;k+=1
    R=[(x0,0),(x1,0),(x1,27.2),(31,27.2),(31,36),(x1,36),(x1,D),(x0,D)];zb,zt=8.2,20.5;banded(R,zb+0,14.0);banded(R,17.0,zt)
    for i in range(8):
        a,b=R[i],R[(i+1)%8];L=math.dist(a,b);d=np.subtract(b,a)/L;nn=np.array([d[1],-d[0]]);n=max(1,int(L/6.5));g=.45;p=lambda u,o:(a[0]+d[0]*u-nn[0]*o,a[1]+d[1]*u-nn[1]*o)
        h.quad((*p(0,g),14),(*p(L,g),14),(*p(L,g),17),(*p(0,g),17),{**pane(L/n,14,3,4,i,0),'F':(0,L/n,n,14)},[(0,14),(L,14),(L,17),(0,17)])
        for k in range(n):u=L*(k+.5)/n;w=L/n*.23;q=[p(u-w,0),p(u+w,0)];h.quad((*q[0],14),(*q[1],14),(*q[1],17),(*q[0],17),mat('stone',(1.0,.76,.64)));h.quad((*p(u-w,g),14),(*q[0],14),(*q[0],17),(*p(u-w,g),17),mat('stone',(.9,.68,.58)));h.quad((*q[1],14),(*p(u+w,g),14),(*p(u+w,g),17),(*q[1],17),mat('stone',(.9,.68,.58)))
    h.slab(R,zb,mat('concrete',(.8,.76,.72),False),up=False);h.slab(R,zt-.4,mat('concrete',(.75,.74,.72),False));h.mould(R,[(0,zt),(0,zt+.3),(-.5,zt+.3),(-.5,zt-.5)],mat('stone',(.9,.68,.58)))
    I=[(x0+6,8),(x1-14,8),(x1-14,22),(28,22),(28,42),(x1-10,42),(x1-10,D-4),(x0+6,D-4)]
    for i in range(8):a,b=I[i],I[(i+1)%8];L=math.dist(a,b);n=max(1,round(L/4));h.quad((*a,0),(*b,0),(*b,zb),(*a,zb),{**pane(L/n,.1,3.9,4,i,0),'F':(0,L/n,n,.1),'G':(2,4,4,i)},[(0,0),(L,0),(L,zb),(0,zb)])
    for x in np.arange(x0+4,x1-2,8.2):
        for y in(2.6,):h.rev(x,y,[(.85,0)]+[(.85-.03*(k%2),zb*k/12) for k in range(1,12)]+[(.85,zb)],mat('stone',(.95,.72,.6)),22);h.rect(x-.8,x+.8,y-.8,y+.8)
    for y in(10,18,40,50):h.rev(x1-3,y,[(.85,0),(.85,zb)],mat('stone',(.95,.72,.6)),22);h.rect(x1-3.8,x1-2.2,y-.8,y+.8)
    for x in(-60,-20):h.box(x-7,x+7,3.8,9,0,zb,mat('stone',(.92,.7,.58)))
    h.solid(I);return h
def gym():
    h=H('gym',683.9,375.9,178,res=2048);W=mat('plaster',(1.05,1.06,1.08));M=mat('roof_tube',(1.25,1.25,1.25),False);S=tint(GRAN,1.05,.98,.92);X,Y=50.2,46.3
    R=[(-X,-Y),(X,-Y),(X,Y),(-X,Y)]
    for i in range(4):a,b=R[i],R[(i+1)%4];L=math.dist(a,b);h.fwall(a,b,0,5,S,6,4,1,4.2,.2,i,uvo=i*9,margin=6)
    h.mould(R,[(0,4.6),(.5,4.7),(.5,5.1),(-7,6.6)],W);h.slab(ring_offset(R,-6.9),6.5,mat('concrete',(.9,.9,.9),False));n=56;ex,ey=41,37;E=[(ex*math.cos(t),ey*math.sin(t)) for t in np.linspace(0,2*math.pi,n,endpoint=False)]
    f=lambda x,y:10.5+15.5*(1-(x/46)**2)*(1-.18*(y/40)**2)-1.2*(abs(y)/37)**3
    for i in range(n):
        a,b=E[i],E[(i+1)%n];L=math.dist(a,b);h.quad((*a,6.4),(*b,6.4),(*b,11.0),(*a,11.0),{**pane(L/2,6.6,4.2,4,i,0),'F':(0,L/2,2,6.6),'G':(2,2.1,4,i)},[(0,6.4),(L,6.4),(L,11),(0,11)])
        za,zb_=f(*a),f(*b);h.quad((*a,11),(*b,11),(*b,max(11.2,zb_)),(*a,max(11.2,za)),{**pane(L/2,11,20,4,i,0),'F':(0,L/2,2,11),'G':(7,2.3,4,i)},[(0,11),(L,11),(L,max(11.2,zb_)),(0,max(11.2,za))])
        o=[(p[0]*k,p[1]*k) for k in(1.0,1.09) for p in(a,b)]
        for z0,z1 in((10.2,10.6),):h.quad((*o[0],z1),(*o[2],z1),(*o[3],z1),(*o[1],z1),W);h.quad((*o[2],z0),(*o[3],z0),(*o[3],z1),(*o[2],z1),W);h.quad((*o[1],z0),(*o[3],z0),(*o[2],z0),(*o[0],z0),W)
    k=26;gx=np.linspace(-1,1,k+1)
    P=[];U=[];T=[];N=[]
    for i in range(k+1):
        for j in range(k+1):
            u,v=gx[i],gx[j];x=ex*1.05*u*math.sqrt(1-v*v/2);y=ey*1.05*v*math.sqrt(1-u*u/2);z=f(x,y)+.3;P.append((x,y,z));U.append((y,x*1.05));e=.1;N.append(np.array([-(f(x+e,y)-f(x-e,y))/(2*e),-(f(x,y+e)-f(x,y-e))/(2*e),1]))
    for i in range(k):
        for j in range(k):a=i*(k+1)+j;b=a+k+1;T+=[a,b,b+1,a,b+1,a+1]
    N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True);h.add(P,N,U,[(p[0]+44,p[1]+40) for p in P],h.chart(88,80),T,M)
    for sy in(-1,1):  # 两道白色大拱
        y=sy*24;m=40;g=lambda x:29.5*(1-(x/58)**2)-.0;w,d=1.3,2.2
        for i in range(m):
            xa,xb=-55+110*i/m,-55+110*(i+1)/m;za,zb_=max(0,g(xa)),max(0,g(xb))
            for q in(((xa,y-w,za),(xb,y-w,zb_),(xb,y-w,zb_+d),(xa,y-w,za+d)),((xb,y+w,zb_),(xa,y+w,za),(xa,y+w,za+d),(xb,y+w,zb_+d)),((xa,y-w,za+d),(xb,y-w,zb_+d),(xb,y+w,zb_+d),(xa,y+w,za+d)),((xa,y+w,za),(xb,y+w,zb_),(xb,y-w,zb_),(xa,y-w,za))):h.quad(*q,W)
    ns=20
    for s in(-1,1):
        a,b=sorted((s*9,s*24))
        for i in range(ns):h.box(a,b,-Y-(ns-i)*.42,-Y+3,5.0*i/ns,5.0*(i+1)/ns,S)
        h.rect(a,b,-Y-8.6,-Y)
    h.solid(R);return h
def observatory():
    h=H('observatory',-454.9,381.4,180,res=1024);C=mat('concrete',(1.12,1.1,1.05));M=mat('blank',(.5,.52,.54),False);z=9.5;o=[(4.3*math.cos(t),4.3*math.sin(t)) for t in np.linspace(-math.pi/2-math.pi/8,1.5*math.pi-math.pi/8,8,endpoint=False)]
    for i in range(8):a,b=o[i],o[(i+1)%8];L=math.dist(a,b);h.wall(a,b,0,z,[dict(c=L/2,w=1.1,z=q,h=1.7,d=.3,fill=('pane',7)) for q in((1.0,5.6) if i else(5.6,))]+([dict(c=L/2,w=1.4,z=.15,h=2.6,d=.4,fill=BRONZE)] if i==0 else []),C)
    h.mould(o,[(.12,0),(.12,.7),(0,.75)],GRAN);h.mould(o,[(0,z-.5),(.15,z-.45),(.35,z-.1),(.35,z+.1),(-1,z+.15)],C);h.slab(ring_offset(o,-.5),z+.12,C);h.rev(0,0,[(3.4,z),(3.4,z+1.6),(3.5,z+1.7),(4.5,z+2.6),(4.6,z+2.7),(4.6,z+2.95),(0,z+2.95)],C,40);zz=z+2.95
    for i in range(30):t=i*math.pi/15;h.box(4.45*math.cos(t)-.025,4.45*math.cos(t)+.025,4.45*math.sin(t)-.025,4.45*math.sin(t)+.025,zz,zz+1.0,DARK)
    for q in(.5,1.0):h.rev(0,0,[(4.42,zz+q-.03),(4.48,zz+q-.03),(4.48,zz+q+.03),(4.42,zz+q+.03)],DARK,40)
    r=3.75;h.rev(0,0,[(r,zz),(r,zz+.7)]+[(r*math.cos(t),zz+.7+r*math.sin(t)) for t in np.linspace(.02,math.pi/2,12)],M,48)
    for k in range(24):
        t=k*math.pi/12
        for i in range(9):
            a,b=i*math.pi/20,(i+1)*math.pi/20;w=.03;A=lambda e,s,o:((r+o)*math.cos(e)*math.cos(t)-s*math.sin(t),(r+o)*math.cos(e)*math.sin(t)+s*math.cos(t),zz+.7+(r+o)*math.sin(e));h.quad(A(a,-w,.05),A(a,w,.05),A(b,w,.05),A(b,-w,.05),tint(M,.4,.42,.44))
    h.solid(o);return h
RC=mat('blank',(.36,.04,.028),False)
def croof(h,x0,x1,y0,y1,z,rise,over=.95,seg=7,ridge=True,wall=None,m=TUBE,raft=True):
    """灰筒瓦双坡卷棚/硬山顶：曲面、瓦垄(几何)、檐口"""
    h.gable(x0,x1,y0,y1,z,rise,m,over=over,axis='x',curve=.75,seg=seg,wallm=wall,thick=.16,rake=tint(TUBE,.55,.57,.6));mid=(y0+y1)/2;hw=(y1-y0)/2;E=hw+over;f=lambda t:rise*(t-.75*4*t*(1-t)*.25);zf=lambda i:z+f(i/seg)*(E/hw)-rise*(E/hw-1);xa,xb=x0-over*.35-.35,x1+over*.35+.35
    n=int((x1-x0+2*over)/.3)
    for k in range(n+1):  # 筒瓦垄
        x=x0-over+.08+k*(x1-x0+2*over-.16)/n
        for sg in(-1,1):
            for i in range(seg):
                ya,yb=mid+sg*E*(1-i/seg),mid+sg*E*(1-(i+1)/seg);za,zb=zf(i)+.0,zf(i+1);w,q=.06,.075;t=tint(TUBE,.7,.72,.75);P=[(x-w,ya,za),(x,ya,za+q),(x+w,ya,za)];Q=[(x-w,yb,zb),(x,yb,zb+q),(x+w,yb,zb)]
                for a,b in((0,1),(1,2)):v=(P[a],P[b],Q[b],Q[a]);h.quad(*(v if sg<0 else v[::-1]),t)
            yb=mid+sg*(E+.01);h.quad(*[(x+c,yb,zf(0)+d) for c,d in((-.075,-.1),(.075,-.1),(.075,.08),(-.075,.08))][::(1 if sg<0 else -1)],tint(TUBE,.5,.52,.55))
    if ridge:h.box(x0-over,x1+over,mid-.16,mid+.16,zf(seg)-.1,zf(seg)+.3,tint(TUBE,.62,.64,.68));h.box(x0-over-.05,x1+over+.05,mid-.22,mid+.22,zf(seg)+.3,zf(seg)+.4,tint(TUBE,.5,.52,.56))
    for sg in(-1,1) if raft else():  # 椽头
        yb=mid+sg*(E-.12)
        for k in range(int((x1-x0+2*over)/.24)):x=x0-over+.15+k*.24;h.box(x-.045,x+.045,min(yb,yb-sg*.75),max(yb,yb-sg*.75),zf(0)-.27,zf(0)-.18,mat('blank',(.05,.16,.12),False),True)
def chall(h,x0,x1,y0,y1,front=(-1,),bays=5,z0=.45,eh=3.6,rise=2.5,plaque=None,gb=GBRICK,porch=1.4,over=.95,lite=False,openc=False):
    """中式厅堂：台基、山墙、檐柱、隔扇、彩画额枋、筒瓦顶。front=-1 朝 -y，1 朝 +y"""
    h.box(x0-.7,x1+.7,y0-.9,y1+.9,0,z0,tint(GRAN,.95,.95,.93));t=.45;h.box(x0,x0+t,y0,y1,z0,z0+eh,gb,top=False);h.box(x1-t,x1,y0,y1,z0,z0+eh,gb,top=False);bw=(x1-x0-.3)/bays;pat=[(.03,.09,.2),(.03,.17,.12),(.1,.17,.28)]
    for sg in(-1,1):
        yf=y0 if sg<0 else y1;X=lambda u:u if sg<0 else -u
        if sg not in front:h.wall((X(-x1) if 0 else(x1 if sg>0 else x0),yf),((x0 if sg>0 else x1),yf),z0,z0+eh,[],gb);continue
        yw=yf-sg*porch;P=lambda u,o,z:(u if sg<0 else x0+x1-u,yf+sg*o,z)
        for k in range(bays+1):cx=x0+.15+bw*k;h.rev(cx,yf-sg*.2,[(.24,z0),(.24,z0+.1),(.165,z0+.16),(.155,z0+eh-.1)],tint(GRAN,1.1,1.1,1.08),14) if 0 else None;h.rev(cx,yf-sg*.2,[(.25,z0),(.25,z0+.09),(.19,z0+.14)],tint(GRAN,1.1,1.1,1.08),16);h.rev(cx,yf-sg*.2,[(.16,z0+.12),(.15,z0+eh)],RC,16)
        ya,yb=sorted((yf-sg*.1,yf-sg*.3));h.box(x0,x1,ya,yb,z0+eh-.42,z0+eh,mat('blank',(.035,.1,.09),False),True);
        for k in range(bays):  # 彩画 + 楣子
            cx=x0+.15+bw*(k+.5);yo=yf-sg*.095
            for j,(w0,w1,col) in enumerate(((-.46,-.33,(.42,.27,.06)),(-.32,-.2,pat[0]),(-.19,.19,pat[2]),(.2,.32,pat[1]),(.33,.46,(.42,.27,.06)))):
                q=[(cx+w0*bw,yo,z0+eh-.37),(cx+w1*bw,yo,z0+eh-.37),(cx+w1*bw,yo,z0+eh-.05),(cx+w0*bw,yo,z0+eh-.05)];h.quad(*(q if sg<0 else q[::-1]),mat('blank',col,False))
            ql=[(cx-bw*.47,yf-sg*.2,z0+eh-.8),(cx+bw*.47,yf-sg*.2,z0+eh-.8),(cx+bw*.47,yf-sg*.2,z0+eh-.44),(cx-bw*.47,yf-sg*.2,z0+eh-.44)]
            for a in range(9):xx=cx-bw*.47+a*bw*.94/8;h.box(xx-.018,xx+.018,yf-sg*.2-.015,yf-sg*.2+.015,z0+eh-.8,z0+eh-.42,mat('blank',(.05,.2,.15),False))
            for zz in(-.8,-.62):h.box(cx-bw*.47,cx+bw*.47,yf-sg*.2-.02,yf-sg*.2+.02,z0+eh+zz,z0+eh+zz+.04,mat('blank',(.05,.2,.15),False),True)
            c0,c1=cx-bw*.47,cx+bw*.47;p0,p1=((c0,yw),(c1,yw)) if sg<0 else((c1,yw),(c0,yw));L=c1-c0;mid=k==bays//2
            if openc:continue
            if mid:h.wall(p0,p1,z0,z0+eh,[dict(c=L*(j+.5)/4,w=L/4-.1,z=z0+1.0,h=1.75,d=.04,fill=('pane',12)) for j in range(4)]+[dict(c=L*(j+.5)/3,w=L/3-.12,z=z0+2.95,h=.5,d=.04,fill=('pane',12)) for j in range(3)],WOODR)
            else:h.wall(p0,p1,z0,z0+.95,[],gb);h.wall(p0,p1,z0+.95,z0+eh,[dict(c=L*(j+.5)/3,w=L/3-.16,z=z0+1.08,h=1.65,d=.04,fill=('pane',12)) for j in range(3)]+[dict(c=L*(j+.5)/3,w=L/3-.16,z=z0+2.95,h=.5,d=.04,fill=('pane',12)) for j in range(3)],WOODR)
            if mid:
                for j in range(4):
                    u=(L*(j+.5)/4);q=p0[0]+(1 if sg<0 else -1)*u
                    for zz,r in((.45,.17),):
                        pts=[(q+(-1 if sg>0 else 1)*r*math.cos(t),z0+zz+r*.8*math.sin(t)) for t in np.linspace(0,2*math.pi,14,endpoint=False)];h.plane((0,yw+sg*.02,0),(1 if sg<0 else -1,0,0),(0,0,1),[(a if sg<0 else -a,b) for a,b in pts],[],GOLD)
        if not openc:
            for k in range(bays+1):cx=x0+.15+bw*k;h.box(cx-.13,cx+.13,yw-.14,yw+.14,z0,z0+eh,RC)
        if plaque and plaque[1]==sg:
            y=yf+sg*.34;c=(x0+x1)/2;s=1 if sg<0 else -1;n=len(plaque[0]);w=n*.33+.25;h.box(c-w,c+w,min(y,y-sg*.1),max(y,y-sg*.1),z0+eh-1.4,z0+eh-.46,mat('blank',(.72,.66,.5),False),True);h.mould([(c-w,min(y,y-sg*.1)),(c+w,min(y,y-sg*.1)),(c+w,max(y,y-sg*.1)),(c-w,max(y,y-sg*.1))],[(.05,z0+eh-1.46),(.05,z0+eh-1.4),(0,z0+eh-1.4)],WOODR);h.text(plaque[0],(c-s*(n-1)*.31,y,z0+eh-.93),(s,0,0),(0,0,1),.6,BLACK,1.03,d=.01)
    croof(h,x0,x1,y0,y1,z0+eh+.12,rise,over=over,wall=gb,seg=4 if lite else 7,raft=not lite)
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def lion_mesh(sgn):
    """蹲坐石狮：椭球/胶囊平滑融合成一整块石雕，再取等值面（形体按常见石狮估计，非实测）"""
    from skimage.measure import marching_cubes
    d=.028;gx,gy,gz=np.mgrid[-.5:.5:d,-.75:.65:d,-.03:1.55:d];P=np.stack([gx,gy,gz],-1).astype(np.float32);F=np.full(gx.shape,9.,np.float32)
    def el(c,r):q=(P-np.array(c,np.float32))/np.array(r,np.float32);n=np.linalg.norm(q,axis=-1);return(n-1)*min(r)
    def cap(a,b,r):a,b=np.array(a,np.float32),np.array(b,np.float32);t=np.clip(((P-a)@(b-a))/((b-a)@(b-a)),0,1)[...,None];return np.linalg.norm(P-a-t*(b-a),axis=-1)-r
    def U(D,k=.05):nonlocal F;h=np.clip(.5+.5*(F-D)/k,0,1);F=F*(1-h)+D*h-k*h*(1-h)
    U(el((0,.22,.32),(.30,.33,.32)));U(el((0,-.0,.62),(.25,.25,.42)),.1);U(el((0,-.2,.70),(.22,.17,.25)),.08);U(el((0,-.20,1.16),(.25,.25,.24)),.07)
    U(el((0,-.42,1.11),(.165,.15,.10)),.04);U(el((0,-.41,.985),(.13,.12,.05)),.03);U(el((0,-.565,1.165),(.06,.04,.038)),.02)
    for s in(-1,1):
        U(el((s*.105,-.40,1.275),(.085,.07,.045)),.02);U(el((s*.10,-.44,1.215),(.036,.03,.034)),.006);U(el((s*.235,-.13,1.27),(.045,.075,.095)),.02);U(el((s*.10,-.53,1.09),(.07,.05,.05)),.02)
        U(cap((s*.165,-.31,.08),(s*.17,-.20,.62),.082),.05);U(el((s*.165,-.39,.06),(.10,.13,.075)),.03);U(el((s*.255,.12,.25),(.13,.27,.25)),.04);U(el((s*.27,-.14,.055),(.085,.15,.06)),.03)
        for j in(-1,0,1):U(el((s*.165+j*.055,-.50,.045),(.033,.045,.04)),.012);U(el((s*.27+j*.048,-.28,.04),(.028,.04,.036)),.012)
    for r in range(5):  # 鬃毛螺髻
        z=1.36-r*.115;R=(.17,.245,.265,.26,.24)[r];n=(5,8,9,9,8)[r]
        for i in range(n):t=math.radians(-28+(236)*(i+.5*(r%2))/(n-.5));U(el((R*math.cos(t),-.13+R*.95*math.sin(t),z),(.062,.062,.058)),.008)
    U(el((0,-.395,.86),(.048,.045,.05)),.008);U(el((0,.50,.55),(.09,.08,.26)),.03)
    F=np.maximum(F,-el((0,-.50,1.037),(.13,.13,.02)));U(np.linalg.norm(P-np.array((sgn*.165,-.46,.10),np.float32),axis=-1)-.105,.01)
    v,t,n,_=marching_cubes(F,0,spacing=(d,)*3);v=v+np.array([-.5,-.75,-.03]);n=-n if ((v-v.mean(0))*n).sum()<0 else n
    e1=v[t[:,1]]-v[t[:,0]];e2=v[t[:,2]]-v[t[:,0]];fn=np.cross(e1,e2);fl=(fn*n[t[:,0]]).sum(1)<0;t=t.copy();t[fl]=t[fl][:,::-1];fn[fl]*=-1
    return v,n,t,fn
def lion(h,x,y,s=1):
    M=tint(GRAN,1.05,1.04,1.0);h.box(x-.62,x+.62,y-.85,y+.80,0,.22,M);h.box(x-.52,x+.52,y-.74,y+.70,.22,.82,M);h.box(x-.60,x+.60,y-.82,y+.78,.82,.95,M,True)
    v,n,t,fn=lion_mesh(s);v=v*1.08+np.array([x,y,.95]);ax=np.abs(fn).argmax(1)
    for a in range(3):
        for sg in(-1,1):
            q=t[(ax==a)&(np.sign(fn[np.arange(len(fn)),ax])==sg)]
            if not len(q):continue
            g=coo_matrix((np.ones(len(q)*2),(np.r_[q[:,0],q[:,1]],np.r_[q[:,1],q[:,2]])),shape=(len(v),len(v)));lb=connected_components(g,False)[1][q[:,0]]
            for L in np.unique(lb):
                u,inv=np.unique(q[lb==L],return_inverse=True);p=v[u];o=[i for i in range(3) if i!=a];a2=p[:,o]-p[:,o].min(0)+.02;c=h.chart(float(a2[:,0].max())+.02,float(a2[:,1].max())+.02);h.add(p,n[u],p[:,o],a2,c,inv.reshape(-1,3),M)
def gongzi():
    h=H('gongzi',-120.1,224.2,183.9,res=2048);h.wallh=0
    chall(h,-13.2,13.2,-15.4,-5.0,(-1,1),7,eh=3.7,rise=3.1);chall(h,-13.6,13.6,4.4,14.6,(-1,1),7,eh=3.7,rise=3.1,plaque=('華清木水',1));h.box(-3.4,3.4,-5.0,4.4,0,.45,GRAN);
    for s in(-1,1):a,b=((-2.8,4.0),(-2.8,-4.6)) if s<0 else((2.8,-4.6),(2.8,4.0));h.wall(a,b,.45,4.0,[dict(c=8.6*(j+.5)/4,w=1.7,z=1.5,h=1.9,d=.05,fill=('pane',12)) for j in range(4)],WOODR)
    h.gable(-2.9,2.9,-6,5.4,4.1,1.5,TUBE,over=.7,axis='y',curve=.75,seg=5)
    # 整组院落：全部按 OSM 轮廓。每条 = 中心x,中心y,长,进深,转角(度，-y 为正面),正面
    for cx,cy,L,D_,an,fr,nb in((-28.7,14.7,13.4,6.4,8.5,(-1,),3),(-53.5,16.0,31,6.0,8.5,(-1,),9),(-64.4,-2.6,20,5.6,98,(-1,),5),(-51,-14.6,27,7.2,8.5,(1,),7),(-25.2,-11.7,17.6,6.6,8.5,(-1,1),5),(-37.8,-25.1,13.6,9.0,98,(-1,1),3),
        (-22.2,-37.5,19.2,7.1,7,(-1,),5),(-20.7,-57.8,19,7.4,7.5,(-1,),5),(-40.9,-65.8,17.9,8.4,7.5,(-1,),5),(-43.3,-43.6,18.1,7.8,6.5,(-1,),5),(4.2,-38.1,23.6,7.8,8,(-1,1),7),(21.5,-53.0,18.5,6.3,-82.5,(-1,),5),(-5.0,-56.5,17.7,7.1,97.5,(-1,),5),
        (31.5,14.6,29.6,6.6,7.5,(-1,),7),(43,8,10.5,8.0,-82.5,(-1,),3),(33,-4.6,25,7.0,7.5,(-1,),7),(42.7,-13.5,16.5,6.6,-82.5,(-1,),5),(34,-28,24.5,7.6,7.5,(1,),7),
        (46.7,-41,17.5,6.8,-82,(-1,),5),(36,-49.3,15.4,6.6,7.5,(-1,1),5),(39.5,-65.8,26,6.4,7.5,(1,),7),(-83.5,-31,19.6,8.4,9,(-1,),5)):
        h.X=(math.radians(an),cx,cy);chall(h,-L/2,L/2,-D_/2,D_/2,fr,nb,z0=.3,eh=3.05,rise=D_*.29,porch=.9,over=.75,lite=True);h.rect(-L/2-.5,L/2+.5,-D_/2-.6,D_/2+.6)
    # 临路大门（照片）：中间三开间敞厅，两侧灰砖房和外撇的八字墙，门前石狮、红花盆
    an=7.4;h.X=(math.radians(an),9.45,-70.8);G2=tint(GBRICK,.92,.90,.90);chall(h,-5.9,5.9,-4.2,4.2,(-1,1),3,z0=.35,eh=3.6,rise=2.7,plaque=('園華清',-1),porch=1.6,gb=G2,openc=True)
    h.slab([(-5.9,-4.2),(5.9,-4.2),(5.9,4.2),(-5.9,4.2)],3.94,mat('blank',(.10,.035,.025),False),up=False)
    for s in(-1,1):
        a,b=sorted((s*2.05,s*5.4));h.box(a,b,.9,1.15,.35,3.2,G2,True);h.box(a+.25,b-.25,.82,.9,1.2,2.8,mat('blank',(.62,.60,.55),False),True);h.box(a+.17,b-.17,.84,.9,1.12,2.88,WOODR,True)
        for yy in(-1.4,1.7):h.rev(s*1.95,yy,[(.15,.35),(.15,3.95)],RC,14)
        x0,x1=sorted((s*6.3,s*15.4));chall(h,x0,x1,-3.4,4.2,(1,),3,z0=.3,eh=3.0,rise=2.2,porch=.9,over=.6,gb=G2,lite=True)
        for k in range(3):  # 倒座后檐墙上的方框线脚
            c=x0+(x1-x0)*(k+.5)/3;w_=(x1-x0)/3-.7
            for q0,q1,z0_,z1_ in((c-w_/2,c+w_/2,.9,1.0),(c-w_/2,c+w_/2,2.6,2.7),(c-w_/2,c-w_/2+.1,.9,2.7),(c+w_/2-.1,c+w_/2,.9,2.7)):h.box(q0,q1,-3.46,-3.38,z0_,z1_,tint(G2,.8,.8,.8),True)
        A,B_=np.array((s*6.1,-4.4)),np.array((s*11.6,-9.4));d=(B_-A)/np.hypot(*(B_-A));nn=np.array((d[1],-d[0]));t_=.24;q=[A-nn*t_,B_-nn*t_,B_+nn*t_,A+nn*t_];q=q if Polygon(q).exterior.is_ccw else q[::-1]
        for i_ in range(4):h.wall(q[i_],q[(i_+1)%4],0,3.0,[],G2)
        h.mould(q,[(.06,0),(.06,.55),(0,.6)],GRAN);h.mould(q,[(0,2.72),(.07,2.76),(.07,2.86),(.16,2.92),(.16,3.02)],tint(G2,.85,.85,.85))
        o=[q_ for q_ in ring_offset(q,.34)];h.roof(o,3.02,.62,TUBE,step=.6);h.solid(q)
        x,y=s*2.6,-4.75;h.rev(x,y,[(0,.35),(.20,.35),(.25,.5),(.33,.82),(.36,.86),(.36,.92),(.30,.92),(0,.88)],mat('blank',(.42,.035,.03),False),18)
        h.rev(x,y,[(0,.86),(.22,.98),(.40,1.22),(.44,1.45),(.34,1.68),(.14,1.80),(0,1.82)],mat('grass',(.62,.95,.55),False),16)
    for s in(-1,1):lion(h,s*4.0,-7.6,s);h.rect(s*4.0-.55,s*4.0+.55,-8.4,-6.8)
    for s in(-1,1):a,b=sorted((s*6.0,s*15.9));h.rect(a,b,-4.2,4.9);a,b=sorted((s*2.0,s*5.5));h.rect(a,b,.8,1.2)
    h.X=None
    h.rect(-14,14,-16.3,-4.1);h.rect(-3.4,3.4,-5,5);h.rect(-14.3,14.3,3.5,15.5);return h
def guyue():
    h=H('guyue',-207.4,166.7,184,res=1024);chall(h,-8.5,8.5,-13.5,-6.8,(-1,1),5,eh=3.2,rise=2.1,plaque=('堂月古',-1),porch=1.1);chall(h,-9,9,5.8,13.6,(-1,),5,eh=3.4,rise=2.4)
    for s in(-1,1):
        x0,x1=sorted((s*17.5,s*24.5));h.box(x0-.4,x1+.4,-13.6,13.6,0,.3,GRAN)
        for a,b in(((x0,-13),(x1,-13)),((x1,-13),(x1,13)),((x1,13),(x0,13)),((x0,13),(x0,-13))):L=math.dist(a,b);n=round(L/3.4);h.wall(a,b,.3,3.5,[dict(c=L*(j+.5)/n,w=1.9,z=1.35,h=1.5,d=.12,fill=('pane',12)) for j in range(n)] if L>10 else [],GBRICK)
        h.gable(x0,x1,-13,13,3.5,2.0,TUBE,over=.7,axis='y',curve=.75,seg=5,wallm=GBRICK);h.rect(x0,x1,-13,13)
        for y in(-11,11):a,b=sorted((s*9.2,s*17.5));h.box(a,b,y-.2,y+.2,0,2.7,GBRICK);h.box(a,b,y-.4,y+.4,2.7,2.85,TUBE);h.rect(a,b,y-.2,y+.2)
    h.rect(-9.2,9.2,-14.4,-6);h.rect(-9.7,9.7,5,14.5);return h
def ting(h,cx,cy,n,R,eh=3.3,txt=None,bell=False,z0=.6):
    pt=lambda r,i:(cx+r*math.cos(2*math.pi*(i+.5)/n-math.pi/2),cy+r*math.sin(2*math.pi*(i+.5)/n-math.pi/2));base=[pt(R+.8,i) for i in range(n)];h.mould(base,[(.0,0),(0,z0-.12),(.08,z0-.1),(.08,z0),(-.5,z0)],tint(GRAN,1.05,1.05,1.02));h.slab(base,z0-.005,tint(GRAN,1,1,.98))
    zt=z0+eh
    for i in range(n):
        x,y=pt(R,i);h.rev(x,y,[(.24,z0),(.24,z0+.1),(.17,z0+.14)],GRAN,14);h.rev(x,y,[(.15,z0+.12),(.14,zt)],RC,14);a,b=np.array(pt(R,i)),np.array(pt(R,i+1));d=(b-a)/np.hypot(*(b-a));nn=np.array([d[1],-d[0]])
        def beam(z,dz,w,m):
            q=[a+nn*w,b+nn*w,b-nn*w,a-nn*w];h.quad((*q[0],z),(*q[1],z),(*q[1],z+dz),(*q[0],z+dz),m);h.quad((*q[2],z),(*q[3],z),(*q[3],z+dz),(*q[2],z+dz),m);h.quad((*q[0],z+dz),(*q[1],z+dz),(*q[2],z+dz),(*q[3],z+dz),m);h.quad((*q[3],z),(*q[2],z),(*q[1],z),(*q[0],z),m)
        beam(zt-.36,.34,.09,mat('blank',(.03,.13,.15),False));beam(zt-.62,.05,.03,mat('blank',(.05,.2,.15),False))
        L=np.hypot(*(b-a))
        for k in range(12):p=a+(b-a)*(k+.5)/12;h.box(p[0]-.015,p[0]+.015,p[1]-.015,p[1]+.015,zt-.6,zt-.36,mat('blank',(.05,.2,.15),False))
        if i!=0:beam(z0+.42,.06,.17,RC);[h.box((a+(b-a)*(k+.5)/10)[0]-.02,(a+(b-a)*(k+.5)/10)[0]+.02,(a+(b-a)*(k+.5)/10)[1]-.02,(a+(b-a)*(k+.5)/10)[1]+.02,z0,z0+.42,RC) for k in range(10)]
        seg=8;H_=2.5;Ro=R+1.15;f=lambda t:H_*(t**1.55)*.92+.05*t;lift=lambda u,t:.42*(abs(u)**3)*(1-t)**2
        for k in range(seg):  # 攒尖曲面，翼角起翘
            t0,t1=k/seg,(k+1)/seg;m=10
            for j in range(m):
                u0,u1=-1+2*j/m,-1+2*(j+1)/m
                def S(u,t):r=Ro*(1-t)+.12*t;A,B=np.array(pt(r,i)),np.array(pt(r,i+1));c=(A+B)/2;p=c+(B-A)/2*u*(1+.05*abs(u)**3*(1-t));return(p[0],p[1],zt-.12+f(t)+lift(u,t))
                q=(S(u0,t0),S(u1,t0),S(u1,t1),S(u0,t1));w=L*(1-t0)*.5;h.quad(*q,TUBE,[(u0*w,t0*4),(u1*w,t0*4),(u1*w,t1*4),(u0*w,t1*4)]);h.quad(*[(p[0],p[1],p[2]-.12) for p in q[::-1]],mat('blank',(.05,.14,.11),False))
                if k==0:h.quad((q[0][0],q[0][1],q[0][2]-.12),(q[1][0],q[1][1],q[1][2]-.12),q[1],q[0],tint(TUBE,.55,.57,.6))
        for k in range(seg):  # 戗脊
            t0,t1=k/seg,(k+1)/seg;p=[(*pt((Ro*(1-t)+.12*t)*(1+.05*(1-t)),i),zt-.12+f(t)+.42*(1-t)**2) for t in(t0,t1)];d2=np.subtract(p[1][:2],p[0][:2]);d2/=np.hypot(*d2);s2=np.array([-d2[1],d2[0]])*.07;tp=tint(TUBE,.55,.57,.6);A=[(p[e][0]+g*s2[0],p[e][1]+g*s2[1],p[e][2]+o) for e in(0,1) for g,o in((-1,0),(0,.17),(1,0))];h.quad(A[1],A[0],A[3],A[4],tp);h.quad(A[2],A[1],A[4],A[5],tp)
    z=zt-.12+2.35;h.rev(cx,cy,[(.3,z),(.3,z+.12),(.14,z+.2),(.14,z+.3),(.26,z+.45),(.28,z+.62),(.16,z+.8),(.05,z+.95),(0,z+1.1)],tint(TUBE,.6,.62,.66),16)
    if bell:h.box(cx-R*.8,cx+R*.8,cy-.1,cy+.1,zt-.3,zt-.1,RC,True);h.rev(cx,cy,[(.52,1.35),(.5,1.5),(.44,1.9),(.41,2.5),(.33,2.85),(.12,2.98),(0,3.0)],mat('blank',(.13,.13,.09),False),26);h.rev(cx,cy,[(.03,2.95),(.03,zt-.2)],DARK,8)
    if txt:
        a,b=np.array(pt(R,0)),np.array(pt(R,n-1));i=n-1 if False else 0
        A,B_=np.array(pt(R,n-1)),np.array(pt(R,0));d=(B_-A)/np.hypot(*(B_-A));nn=np.array([d[1],-d[0]]);c=(A+B_)/2+nn*.2;k=len(txt);w=k*.24+.12;q=[(*(c-d*w),zt-.45),(*(c+d*w),zt-.45),(*(c+d*w),zt+.1),(*(c-d*w),zt+.1)];h.quad(*q,mat('blank',(.02,.025,.03),False));h.text(txt,(*(c+nn*.01-d*(k-1)*.22),zt-.18),(*d,0),(0,0,1),.42,GOLD,1.05,d=.006)
    for i in range(n):x,y=pt(R,i);h.rect(x-.2,x+.2,y-.2,y+.2)
def tings():
    h=H('tings',-50.3,310.5,180,res=1024);ting(h,0,0,6,2.6,3.5,'亭聞',True);KX,KY=85394.,111035.;x,y=h.loc((116.3173131-116.3182677)*KX,(40.0021326-39.9997122)*KY);ting(h,x,y,4,1.9,3.0,'亭清自');return h
def library():
    """图书馆老馆：平面按 OSM；斜面主入口按图书馆官网正面照（三联拱窗、两侧八角墩、深出檐、石台阶、三球灯），高度按照片比例推算"""
    h=H('library',61.95,419.2,223.3,res=2048);h.wallh=0;O=[(71.5,377.4),(67.7,377.3),(66.6,394.3),(70.5,394.7),(69.8,411.8),(54.1,426.6),(34.2,425.4),(34.5,421.4),(16.7,420.3),(16.5,424.1),(-5.3,422.6),(-6.4,438.0),(15.6,439.9),(14.1,465.5),(-43.2,462.8),(-43.7,477.0),(29.8,482.3),(32.8,441.3),(65.0,444.0),(82.3,428.4),(108.9,429.2),(112.0,379.5),(87.3,378.6),(88.4,356.4),(73.2,355.7)]
    R=[h.loc(*p) for p in O]
    if Polygon(R).exterior.is_ccw is False:R=R[::-1]
    B=tint(RBRICK,1.0,1.27,1.2);W=tint(STONE,.80,.76,.69);RT=tint(GREY,.98,.93,.86);RR=tint(RED,.78,.62,.58);ev=9.3;n=len(R)
    for i in range(n):
        a,b=R[i],R[(i+1)%n];L=math.dist(a,b);m=np.add(a,b)/2
        if abs(m[0])<1.5 and abs(m[1])<1.5:continue  # 主入口另建
        d=np.subtract(b,a)/L;nn=np.array([d[1],-d[0]]);T=lambda u,o,z:(a[0]+d[0]*u+nn[0]*o,a[1]+d[1]*u+nn[1]*o,z)
        def bx(u0,u1,z0,z1,o,m):
            q=[T(u0,o,z0),T(u1,o,z0),T(u1,o,z1),T(u0,o,z1)];p=[T(u0,0,z0),T(u1,0,z0),T(u1,0,z1),T(u0,0,z1)];h.quad(*q,m)
            for e in range(4):h.quad(p[e],p[(e+1)%4],q[(e+1)%4],q[e],m)
        nb=0 if L<2.6 else max(1,round((L-1.2)/3.9));bw=(L-1.2)/max(nb,1);op=[]
        for k in range(nb):c=.6+bw*(k+.5);w=min(2.1,bw-1.2);op+=[dict(c=c,w=1.35,z=1.75,h=1.75,d=.28,fill=('pane',11),rev=B),dict(k='arch',c=c,w=w,z=4.75,h=3.3,d=.32,fill=('pane',11),rev=B)]
        h.wall(a,b,.0,ev-.2,op,B,uvo=i*5.3);h.quad(T(-.09,.09,0),T(L+.09,.09,0),T(L+.09,.09,1.0),T(-.09,.09,1.0),GRAN);h.quad(T(-.09,.09,1.0),T(L+.09,.09,1.0),T(L,0,1.06),T(0,0,1.06),W)
        for k in range(nb):
            c=.6+bw*(k+.5);w=min(2.1,bw-1.2)/2;bx(c-.8,c+.8,1.6,1.75,.08,W);bx(c-w-.12,c+w+.12,4.58,4.75,.1,W)
            r0,r1=w+.02,w+.42;zc=4.75+3.3-w;q=[(math.cos(t),math.sin(t)) for t in np.linspace(math.pi,0,13)]  # 砖拱券
            for e in range(12):
                p=lambda r,j,o:T(c+q[j][0]*r,o,zc+q[j][1]*r);h.quad(p(r0,e,.05),p(r0,e+1,.05),p(r1,e+1,.05),p(r1,e,.05),tint(B,.9,.86,.84));h.quad(p(r1,e,.05),p(r1,e+1,.05),p(r1,e+1,0),p(r1,e,0),B);h.quad(p(r0,e,0),p(r0,e+1,0),p(r0,e+1,.05),p(r0,e,.05),B)
        bx(0,L,4.05,4.25,.05,W)
        for k in range(int(L/1.5)):u=.75+k*1.5;bx(u-.09,u+.09,ev-.42,ev-.16,.55,tint(WOODR,.5,.6,.5))
    E=Polygon(ring_offset(R,.85)).difference(Polygon([(-10.1,-6),(10.1,-6),(10.1,6),(-10.1,6)]));E=list(E.exterior.coords)[:-1];k0=min(range(n),key=lambda i:math.hypot(*(np.add(R[i],R[(i+1)%n])/2)));C=[R[(k0+1+i)%n] for i in range(n)];h.mould(C,[(0,ev-.2),(.8,ev-.14),(.85,ev-.12),(.85,ev+.02),(.8,ev+.05)],tint(W,.9,.86,.8),closed=False);h.roof(E,ev+.04,.46,RT,step=1.6)
    # ---- 斜面主入口体块 ----
    zt=13.1;f=.3;K=[(-10.8,11),(-10.8,0),(-9.3,-1.5),(-7.3,-1.5),(-5.5,f),(5.5,f),(7.3,-1.5),(9.3,-1.5),(10.8,0),(10.8,11)];G=2.45
    for i in range(len(K)):
        a,b=K[i],K[(i+1)%len(K)];L=math.dist(a,b)
        if i==4:continue
        op=[dict(c=L/2,w=1.05,z=z,h=hh,d=.22,fill=('pane',11),rev=B) for z,hh in((1.9,2.3),(5.9,2.1),(9.5,1.8))] if i in(2,6) else [];h.wall(a,b,0,zt-.35,op,B,uvo=i*3.1)
        if op:
            for o in op:x=(a[0]+b[0])/2;h.box(x-.62,x+.62,a[1]-.07,a[1]+.1,o['z']-.14,o['z'],W,True)
            x=(a[0]+b[0])/2;h.plane((x,-1.52,zt-.95),(1,0,0),(0,0,1),[(0,-.26),(.26,0),(0,.26),(-.26,0)],[],mat('blank',(.05,.13,.09),False))
    h.mould(K,[(0,zt-.45),(.1,zt-.42),(.1,zt-.05),(.02,zt),(-.4,zt),(-.4,zt-.3)],W);h.slab(K,zt-.3,mat('concrete',(.6,.58,.55),False));h.mould(K,[(0,0),(.08,0),(.08,.9),(0,.96)],GRAN)
    P=[-3.1,0,3.1];o=[dict(c=5.5,w=1.95,z=G,h=2.9,d=.7,fill=mat('blank',(.03,.027,.025),False),rev=W)]+[dict(c=5.5+x,w=2.0,z=G+1.0,h=2.25,d=.4,fill=('pane',11),rev=W) for x in(-3.1,3.1)]+[dict(k='arch',c=5.5+x,w=1.95,z=7.35,h=1.95,d=.42,fill=('pane',11),rev=B) for x in P]+[dict(c=5.5+x*.92,w=1.05,z=11.15,h=1.55,d=.2,fill=('pane',11),rev=B) for x in P]
    h.wall((-5.5,f),(5.5,f),0,13.55,o,B,uvo=2.2)
    for x in P:  # 石裙板、门窗石套
        if x:h.box(x-1.18,x+1.18,f-.09,f+.02,G+.05,G+1.0,W,True)
        for s in(-1,1):h.box(x+s*1.09-.1,x+s*1.09+.1,f-.09,f+.02,G+(1.0 if x else 0),G+3.3,W)
        h.box(x-1.2,x+1.2,f-.1,f+.02,G+(3.25 if x else 2.9),G+3.55,W,True);h.box(x-1.17,x+1.17,f-.05,f+.02,G+3.55,7.15,W);h.box(x-.95,x+.95,f-.075,f-.03,G+3.75,6.95,tint(W,1.06,1.06,1.05),True);h.box(x-1.28,x+1.28,f-.14,f+.02,7.13,7.33,W,True)
        q=[(math.cos(t),math.sin(t)) for t in np.linspace(math.pi,0,17)];zc=7.35+1.95-.975
        for r0,r1,y in((.99,1.13,f-.05),(1.13,1.27,f-.10),(1.27,1.42,f-.15)):
            for e in range(16):p=lambda r,j,yy:(x+q[j][0]*r,yy,zc+q[j][1]*r);h.quad(p(r0,e,y),p(r0,e+1,y),p(r1,e+1,y),p(r1,e,y),tint(B,.95,.9,.88));h.quad(p(r1,e,y),p(r1,e+1,y),p(r1,e+1,f),p(r1,e,f),B);h.quad(p(r0,e,y+.05),p(r0,e+1,y+.05),p(r0,e+1,y),p(r0,e,y),B)
    for x in(-4.65,-1.55,1.55,4.65):  # 砖壁柱与雕花石柱头
        h.box(x-.33,x+.33,f-.15,f+.02,G+.4,7.35,B);h.box(x-.36,x+.36,f-.18,f+.02,7.35,7.9,W,True);h.box(x-.44,x+.44,f-.26,f+.02,7.9,8.12,W,True)
        for i in range(3):h.rev(x-.22+.22*i,f-.2,[(0,7.45),(.09,7.5),(.11,7.62),(.07,7.76),(0,7.8)],W,8)
    h.text('圖書館',(-.62,f-.08,G+4.02),(1,0,0),(0,0,1),.46,tint(DARK,.35,.24,.13),1.35,d=.02)
    h.box(-5.5,5.5,f-.07,f+.02,10.85,11.02,W,True)
    for i in range(24):  # 檐下彩砖
        x=-5.3+i*10.6/23;h.plane((x,f-.012,13.18),(1,0,0),(0,0,1),[(0,-.1),(.1,0),(0,.1),(-.1,0)],[],mat('blank',(.06,.17,.10) if i%2 else(.45,.2,.06),False))
    r=[(-8.6,-1.15),(8.6,-1.15),(8.6,12.5),(-8.6,12.5)];EC=tint(W,.95,.88,.76);h.slab(r[::-1] if False else r,13.55,tint(WOODR,.55,.45,.35),up=False);h.mould(r,[(0,13.55),(.03,13.55),(.03,13.78),(.1,13.86),(.1,13.96),(-.1,14.0)],EC);h.roof(ring_offset(r,.1),13.96,.27,RR,step=1.5)
    for i in range(20):x=-8.2+i*16.4/19;h.box(x-.075,x+.075,-1.08,f if abs(x)<5.5 else -.5,13.3,13.55,EC,True);h.box(x-.075,x+.075,f-.55 if abs(x)<5.5 else -.9,f if abs(x)<5.5 else -.5,13.1,13.3,EC,True)
    for s in(-1,1):h.rev(s*5.42,f-.1,[(.055,.3),(.055,13.2)],mat('blank',(.22,.24,.21),False),8);h.rev(s*5.42,f-.1,[(.055,8.4),(.16,8.62),(.16,8.8),(.055,8.85)],mat('blank',(.4,.42,.38),False),8)
    # ---- 台阶：正面石墙，左右两跑 ----
    y0,y1=-4.6,-1.7;ST=tint(GRAN,.60,.575,.53)
    h.slab([(-3.6,y0),(3.6,y0),(3.6,f),(-3.6,f)],G,ST);ns=16
    for s in(-1,1):
        for i in range(ns):x0=3.6+i*.34;a,b=sorted((s*x0,s*(x0+.34)));h.box(a,b,y0,y1,0,G*(1-(i+1)/ns)+.001,ST)
        q=[(3.6,G+.55),(3.6+ns*.34,.62),(3.6+ns*.34+.7,.62),(3.6+ns*.34+.7,0),(3.6,0)]
        for y,sg in((y0-.35,-1),(y0,1),(y1,-1),(y1+.3,1)):
            pts=[(s*u,z) for u,z in q];up=(1,0,0) if sg<0 else(-1,0,0);pts=pts if sg<0 else[(-u,z) for u,z in pts];ar=sum(pts[k][0]*pts[(k+1)%5][1]-pts[(k+1)%5][0]*pts[k][1] for k in range(5));h.plane((0,y,0),up,(0,0,1),pts if ar>0 else pts[::-1],[],ST)
        for ya,yb in((y0-.42,y0+.07),(y1-.07,y1+.37)):
            for (u0,za),(u1,zb) in zip(q[:3],q[1:4]):
                A,B_,C,D=(s*u0,ya),(s*u1,ya),(s*u1,yb),(s*u0,yb);v=[(*A,za+.12),(*B_,zb+.12),(*C,zb+.12),(*D,za+.12)];h.quad(*(v if s>0 else v[::-1]),W)
                for yy,o in((ya,1),(yb,-1)):e=[(s*u0,yy,za-.02),(s*u1,yy,zb-.02),(s*u1,yy,zb+.12),(s*u0,yy,za+.12)];h.quad(*(e if s*o>0 else e[::-1]),W)
        X=s*3.05;M=mat('blank',(.20,.25,.27),False)  # 三球灯
        h.box(X-.34,X+.34,y0-.5,y0+.15,G+.6,G+.72,M,True);h.rev(X,y0-.17,[(.3,G+.72),(.24,G+.95),(.13,G+1.1),(.11,G+1.2),(.10,G+2.25),(.16,G+2.35),(.2,G+2.55),(.1,G+2.7),(.05,G+3.0)],M,12);GL=mat('blank',(1.5,1.4,1.2),False)
        for t in range(3):c,q_=math.cos(t*2.094+.52),math.sin(t*2.094+.52);h.rev(X+c*.3,y0-.17+q_*.3,[(.05,G+2.45),(.09,G+2.66),(.1,G+2.74)],M,8);h.rev(X+c*.3,y0-.17+q_*.3,[(0,G+2.72),(.13,G+2.77),(.185,G+2.91),(.13,G+3.05),(0,G+3.1)],GL,14)
        h.rev(X,y0-.17,[(0,G+3.0),(.15,G+3.06),(.215,G+3.22),(.15,G+3.38),(0,G+3.44)],GL,14)
    h.box(-3.6,3.6,y0-.35,y0,0,G+.55,ST);h.box(-3.65,3.65,y0-.42,y0+.07,G+.53,G+.67,W,True)
    h.solid(R);h.solid(K);h.rect(-9.8,9.8,y0-.4,f);return h
def westgym():
    """西体育馆：平面 OSM；东立面按官网正面照（中部三联山墙与弧窗、石柱廊平台、两翼四坡顶、天窗），高度按照片比例推算"""
    h=H('westgym',-233.65,451.05,85.6,res=2048);O=[(-316.6,463.2),(-313.9,427.9),(-308.1,428.3),(-307.7,423.1),(-253.8,427.3),(-252.7,412.9),(-235.3,414.2),(-237.0,435.6),(-232.5,436.0),(-234.8,466.1),(-238.9,465.8),(-240.3,484.7),(-258.0,483.3),(-257.2,472.2),(-282.4,470.3),(-282.0,465.9)];R=[h.loc(*p) for p in O]
    if not Polygon(R).exterior.is_ccw:R=R[::-1]
    B=tint(RBRICK,.98,1.12,1.08);S=tint(STONE,.78,.76,.72);G_=tint(GREY,1.02,.94,.84);ev=7.6;n=len(R);cx=15.1
    front=lambda a,b:abs(a[1])<.6 and abs(b[1])<.6 and abs(a[0]-b[0])>20
    body=Polygon(R).difference(Polygon([(-cx,-2),(cx,-2),(cx,4.2),(-cx,4.2)])).buffer(0)
    P=list(body.exterior.coords)[:-1];P=P if body.exterior.is_ccw else P[::-1];n=len(P)
    for i in range(n):
        a,b=P[i],P[(i+1)%n];L=math.dist(a,b);m=np.add(a,b)/2
        if abs(m[1]-4.2)<.4 and abs(m[0])<4:continue
        nb=0 if L<3.2 else max(1,round((L-1)/3.6));bw=(L-1)/max(nb,1);op=[]
        for k in range(nb):
            c=.5+bw*(k+.5)
            for z,hh in((1.3,2.0),(4.7,1.9)):op+=[dict(c=c+e*.52,w=.86,z=z,h=hh,d=.24,fill=('pane',10),rev=B) for e in(-1,1)]
        h.wall(a,b,-1.4,ev-.1,op,B,uvo=i*4.7);d=np.subtract(b,a)/L;nn=np.array([d[1],-d[0]]);T=lambda u,o,z:(a[0]+d[0]*u+nn[0]*o,a[1]+d[1]*u+nn[1]*o,z)
        def bx(u0,u1,z0,z1,o,m_):
            q=[T(u0,o,z0),T(u1,o,z0),T(u1,o,z1),T(u0,o,z1)];p=[T(u0,0,z0),T(u1,0,z0),T(u1,0,z1),T(u0,0,z1)];h.quad(*q,m_)
            for e in range(4):h.quad(p[e],p[(e+1)%4],q[(e+1)%4],q[e],m_)
        for k in range(nb):
            c=.5+bw*(k+.5)
            for z in(1.18,4.58):bx(c-1.05,c+1.05,z,z+.13,.09,S)
            for z in(3.3,6.6):bx(c-1.0,c+1.0,z,z+.24,.03,tint(B,.82,.8,.8))
        bx(-.05,L+.05,-1.4,.75,.07,GRAN);bx(0,L,3.95,4.12,.05,S);bx(0,L,ev-.75,ev-.6,.05,S)
        for k in range(int(L/.9)):u=.45+k*.9;bx(u-.07,u+.07,ev-.36,ev-.14,.55,tint(WOODR,.5,.62,.5))
    E=body.buffer(.8,join_style=2);E=E.difference(Polygon([(-cx,-3),(cx,-3),(cx,4.1),(-cx,4.1)]));e=list(max(getattr(E,'geoms',[E]),key=lambda q:q.area).exterior.coords)[:-1]
    h.mould(P,[(0,ev-.16),(.74,ev-.12),(.8,ev-.1),(.8,ev+.04),(.74,ev+.06)],tint(S,.8,.74,.66));h.roof(e,ev+.05,.46,G_,step=1.7)
    # 中部体块
    yf=4.2;zt=9.9;pk=11.9;W3=2*cx/3;op=[]
    for k in range(3):c=cx+(k-1)*W3;op+=[dict(k='arch',c=c,w=5.6,z=6.5,h=2.8,d=.45,fill=('pane',10),rev=B)]
    for k in range(9):op+=[dict(c=2*cx*(k+.5)/9,w=2.0,z=.9,h=2.6,d=.3,fill=('pane',10),rev=B)]
    h.wall((-cx,yf),(cx,yf),-1.4,zt-.6,op,B)
    for k in range(3):  # 三联折线山墙 + 砖券
        c=(k-1)*W3;w=W3/2;pr=[(c-w,zt-.6),(c+w,zt-.6),(c+w,zt),(c+w*.55,zt+.25),(c,pk),(c-w*.55,zt+.25),(c-w,zt)];h.plane((0,yf,0),(1,0,0),(0,0,1),pr,[],B)
        for a,b in zip(pr[2:6],pr[3:7]):
            for y0,y1 in((yf-.16,yf+.9),):h.quad((a[0],y0,a[1]),(a[0],y1,a[1]),(b[0],y1,b[1]),(b[0],y0,b[1]),S);h.quad((b[0],y0,b[1]),(b[0],y0,b[1]-.26),(a[0],y0,a[1]-.26),(a[0],y0,a[1]),S);h.quad((a[0],yf,a[1]-.26),(a[0],y0,a[1]-.26),(b[0],y0,b[1]-.26),(b[0],yf,b[1]-.26),S)
        q=[(math.cos(t),math.sin(t)) for t in np.linspace(math.pi,0,21)]
        for r0,r1,y in((2.84,3.1,yf-.06),(3.1,3.34,yf-.12)):
            for i in range(20):p=lambda r,j,yy:(c+q[j][0]*r,yy,6.5+q[j][1]*r);h.quad(p(r0,i,y),p(r0,i+1,y),p(r1,i+1,y),p(r1,i,y),tint(B,.86,.82,.8));h.quad(p(r1,i,y),p(r1,i+1,y),p(r1,i+1,yf),p(r1,i,yf),B)
        h.box(c-2.95,c+2.95,yf-.12,yf+.02,6.36,6.5,S,True)
    # 体块屋顶：双坡（屋脊沿 x），东坡带大天窗，两端出山墙
    y1=27.;ym=(yf+y1)/2;zr=15.4;z0=zt-.3
    h.quad((-cx,yf+.3,z0),(cx,yf+.3,z0),(cx,ym,zr),(-cx,ym,zr),G_,[(0,0),(2*cx,0),(2*cx,12.9),(0,12.9)]);h.quad((cx,y1,z0-.5),(-cx,y1,z0-.5),(-cx,ym,zr),(cx,ym,zr),G_,[(0,0),(2*cx,0),(2*cx,12.9),(0,12.9)])
    sl=(zr-z0)/(ym-yf-.3)
    for (ya,yb,o,m_) in((ym-5.4,ym-1.2,.28,mat('blank',(.10,.22,.22),False)),):
        q=lambda x,y,dz:(x,y,z0+sl*(y-yf-.3)+dz);h.quad(q(-11.5,ya,o),q(11.5,ya,o),q(11.5,yb,o),q(-11.5,yb,o),m_);h.quad(q(-11.5,ya,0),q(11.5,ya,0),q(11.5,ya,o),q(-11.5,ya,o),DARK);h.quad(q(11.5,ya,0),q(11.5,yb,0),q(11.5,yb,o),q(11.5,ya,o),DARK);h.quad(q(-11.5,yb,0),q(-11.5,ya,0),q(-11.5,ya,o),q(-11.5,yb,o),DARK)
        for i in range(24):x=-11.5+i*23/23;h.quad(q(x-.04,ya,o+.05),q(x+.04,ya,o+.05),q(x+.04,yb,o+.05),q(x-.04,yb,o+.05),tint(DARK,.35,.42,.42))
    h.box(-cx-.1,cx+.1,ym-.8,ym+.8,zr-.35,zr+.25,G_)
    for s in(-1,1):
        x=s*cx;pr=[(yf,0),(y1,0),(y1,z0+.5),(ym+1.6,zr+.9),(ym-1.6,zr+.9),(yf,z0+.7)];pp=[(y,z) for y,z in pr]
        for xx,sg in((x+s*.25,s),(x-s*.25,-s)):h.plane((xx,0,0),(0,sg,0),(0,0,1),[(sg*y,z) for y,z in(pp if sg>0 else pp[::-1])],[],B)
        for a,b in zip(pr[2:],pr[3:]+pr[:0]):h.quad((x-.32,a[0],a[1]),(x-.32,b[0],b[1]),(x+.32,b[0],b[1]),(x+.32,a[0],a[1]),S);h.quad((x+.32,a[0],a[1]-.2),(x+.32,a[0],a[1]),(x+.32,b[0],b[1]),(x+.32,b[0],b[1]-.2),S);h.quad((x-.32,b[0],b[1]-.2),(x-.32,b[0],b[1]),(x-.32,a[0],a[1]),(x-.32,a[0],a[1]-.2),S)
        h.quad(*(((x-.25,yf,-1.4),(x+.25,yf,-1.4),(x+.25,yf,z0+.7),(x-.25,yf,z0+.7))),B)
    # 石柱廊与平台栏杆
    zp=4.15;h.box(-cx-.2,cx+.2,-.1,yf,-1.4,.36,GRAN);h.slab([(-cx,0),(cx,0),(cx,yf),(-cx,yf)],zp,tint(S,.9,.88,.84),up=False);h.box(-cx-.1,cx+.1,-.15,yf,zp,zp+.42,S,True);h.mould([(-cx-.1,yf),(-cx-.1,-.15),(cx+.1,-.15),(cx+.1,yf)],[(0,zp+.2),(.12,zp+.26),(.14,zp+.42),(0,zp+.46)],S,closed=False)
    for i in range(11):
        x=-cx+.45+i*(2*cx-.9)/10
        for e in((-.28,.28) if 0<i<10 else(0,)):h.box(x+e-.17,x+e+.17,.12,.46,.36,.62,S);h.rev(x+e,.29,[(.155,.62),(.17,.66),(.145,.7),(.125,3.7),(.13,3.74),(.17,3.8)],S,12);h.box(x+e-.19,x+e+.19,.1,.48,3.8,zp,S,True)
        h.box(x-.2,x+.2,-.08,.3,zp+.46,zp+1.42,S,True);h.box(x-.25,x+.25,-.13,.35,zp+1.42,zp+1.54,S,True)
        if i<10:
            x2=-cx+.45+(i+1)*(2*cx-.9)/10;h.box(x+.2,x2-.2,0,.2,zp+1.24,zp+1.38,S,True);h.box(x+.2,x2-.2,0,.2,zp+.46,zp+.58,S)
            for k in range(8):h.rev(x+.38+k*(x2-x-.76)/7,.1,[(.05,zp+.58),(.075,zp+.78),(.04,zp+1.02),(.055,zp+1.24)],S,8)
    h.box(-3.2,3.2,-1.4,0,-1.4,.12,GRAN);h.box(-3.2,3.2,-.9,0,.12,.24,GRAN);h.rev(0,yf+.4,[(.06,pk-.2),(.045,pk+7.5),(0,pk+7.52)],tint(DARK,.3,.3,.3),8)
    h.solid(P);h.rect(-cx-.2,cx+.2,-.2,yf);h.rect(-cx,cx,yf,y1);return h
B={'mainb':mainb,'newhall':newhall,'museum':museum,'gym':gym,'observatory':observatory,'gongzi':gongzi,'guyue':guyue,'tings':tings,'library':library,'westgym':westgym}
if __name__=='__main__':
    for n in sys.argv[1:] or B:B[n]().finish()
