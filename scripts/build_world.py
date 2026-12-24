import os
"""data/campus.json → assets/world.json(建筑/路/地标参数) + assets/world.bin(地面网格、树、碰撞) + data/cache/hf.npz(供光照烘焙)
所有坐标 x=东 y=北（米）；三维里 (x, 高, -y)。"""
import json,math,re,random,struct,zlib,numpy as np
from collections import defaultdict
import mapbox_earcut as earcut
from shapely.geometry import Polygon,LineString,Point,MultiPolygon,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
from shapely import affinity,prepare,contains_xy
from PIL import Image,ImageDraw
D=json.load(open('data/campus.json'));rnd=random.Random(7)
P=lambda q:Polygon(q['outer'],q['holes']).buffer(0)
polys=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.4]
U=unary_union
CAMPUS=P(D['boundary'][0])
# ---------- 建筑 ----------
CUSTOM={'老馆','西体育馆','大礼堂','清华学堂','科学馆','同方部','工字厅','古月堂','中央主楼','新清华学堂','清华大学艺术博物馆','清华天文台','综合体育馆'}
OLD='第一教学楼 第二教学楼 新水利馆 旧水利馆 旧土木馆 机械工程馆 生物学馆 化学馆 西体育馆 明斋 善斋 平斋 新斋 静斋 强斋 文西楼 文南楼 文北楼 第三教学楼 第四教学楼 第五教学楼 老馆 动振小楼 西阶梯教室 泥沙实验室 电机馆 航空馆 工物馆 焊接馆 汽车研究所 档案馆 十四宿舍 十五宿舍 十六宿舍 十七宿舍 十八宿舍 19宿舍 20宿舍 21宿舍 22宿舍 23宿舍 本科招生 研究生招生 机北楼 旧经管'.split()
MOD_RED='逸夫馆 李文正馆 第六教学楼 蒙民伟 人文 校史馆 生命科学馆 理科楼 熊知行 何善衡 土木馆 环境 建筑馆 熙春园 荷园 听涛园 丁香园 观畴园 清芬园 桃李园 紫荆园 闻馨园 芝兰园 玉树园 服务楼 C楼 郑裕彤'.split()
GLASS='刘卿楼 英士楼 伟清楼 李兆基 新土木馆 双清 环境节能 生物医学馆 医学科学楼 北体育馆 游泳馆 经济管理学院 法律图书馆 编教 百川 电子工程馆 吕大龙'.split()
FH={0:3.9,1:3.3,2:3.9,3:4.0,4:4.0,5:3.2,6:2.9}
def hsh(s):return zlib.crc32(s.encode())
def style(b,g):
    n=b['name'];a=g.area;c=g.centroid
    if re.search(r'紫荆学生公寓|双清公寓|红杉',n) or (b['kind']=='dormitory' and '宿舍' not in n):return 5
    if any(k in n for k in OLD):return 0
    if any(k in n for k in GLASS):return 4
    if any(k in n for k in MOD_RED):return 2
    if re.search(r'^(南|西|东|中|高)\d+楼|^西(南|北)\d+|\d公寓',n) or b['kind'] in('residential','apartments','house'):return 6 if a>230 else 1
    if b['kind'] in('bungalow','hut','guardhouse','toilets') or a<230:return 1
    if c.x>330 and c.y<60:return 3
    if c.x>560:return [2,3,4,0][hsh(b['id'])%4]
    return [0,2,2,0,3][hsh(b['id'])%5]
def rects(g):
    """近似直角的多边形 → 旋转角 + 覆盖它的极大矩形（重叠的四坡顶取并集就是 L/U 形屋顶）"""
    m=g.minimum_rotated_rectangle.exterior.coords;e=max(((m[i],m[i+1]) for i in range(4)),key=lambda s:math.dist(*s))
    an=math.degrees(math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]));r=affinity.rotate(g.simplify(.6),-an,origin=(0,0))
    def uniq(v):
        o=[]
        for q in sorted(v):
            if not o or q-o[-1]>1.2:o.append(q)
        return o
    xs=uniq([p[0] for p in r.exterior.coords]+[p[0] for h in r.interiors for p in h.coords]);ys=uniq([p[1] for p in r.exterior.coords]+[p[1] for h in r.interiors for p in h.coords])
    nx,ny=len(xs)-1,len(ys)-1
    if nx<1 or ny<1 or nx*ny>900:return None
    C=np.zeros((nx,ny),bool)
    for i in range(nx):
        for j in range(ny):
            q=box(xs[i],ys[j],xs[i+1],ys[j+1]);C[i,j]=r.intersection(q).area>.6*q.area
    S=C.cumsum(0).cumsum(1);S=np.pad(S,((1,0),(1,0)));cand=[]
    for i in range(nx):
        for k in range(i+1,nx+1):
            for j in range(ny):
                for l in range(j+1,ny+1):
                    if S[k,l]-S[i,l]-S[k,j]+S[i,j]==(k-i)*(l-j):cand.append(((xs[k]-xs[i])*(ys[l]-ys[j]),i,k,j,l))
    cand.sort(reverse=True);cov=np.zeros_like(C);out=[]
    for A,i,k,j,l in cand:
        n=C[i:k,j:l]&~cov[i:k,j:l]
        if n.sum()==0 or min(xs[k]-xs[i],ys[l]-ys[j])<3:continue
        new=sum((xs[u+1]-xs[u])*(ys[v+1]-ys[v]) for u in range(i,k) for v in range(j,l) if not cov[u,v])
        if new<.12*A:continue
        cov[i:k,j:l]=True;out.append([round(v,2) for v in(xs[i],ys[j],xs[k],ys[l])])
        if len(out)>14:break
    ok=U([box(*o) for o in out]) if out else Polygon()
    if not out or ok.symmetric_difference(r).area>.14*r.area:return None
    return {'a':round(math.radians(an),5),'r':out}
B=[];BP=[]
for b in D['buildings']:
    g=P(b);g=g.simplify(.25)
    if g.geom_type!='Polygon' or g.area<6:continue
    if b['kind'] in('roof',) and g.area<400:continue
    n=b['name'];s=style(b,g);h=b['h'];fh=FH[s]
    if b['hsrc']=='estimated' and s==5 and g.area>500:h=6*fh+.8
    if n in('第二教学楼','文西楼（新闻与传播学院）','文南楼','文北楼'):h=3*3.9+.8
    if '同方部'==n:h=6
    if b['id'] in('w937833951','w937833952'):s,fh,h=1,FH[1],FH[1]+.8   # 二校门两侧的招生办：照片里是低矮的老平房
    elif b['hsrc']=='estimated' and s==0 and (g.area<(900 if not n else 420)):h=2*fh+.8   # 无名小楼按 2 层估
    fl=max(1,round((h-.8)/fh))
    sl=s in(0,1) or (s==5) or (s==6 and hsh(b['id'])%3>0)
    if re.search('体育|游泳|餐厅|食堂',n) and s!=0:sl=False
    rr=rects(g) if sl else None
    o={'id':b['id'],'n':n,'s':s,'h':round(fl*fh+(.9 if rr is None else .35),2),'fl':fl,'fh':fh,'o':[[round(x,2),round(y,2)] for x,y in Polygon(g.exterior).exterior.coords[:-1]],'i':[[[round(x,2),round(y,2)] for x,y in r.coords[:-1]] for r in g.interiors],'seed':hsh(b['id'])%1000}
    if Polygon(o['o']).exterior.is_ccw is False:o['o'].reverse()
    for r in o['i']:
        if Polygon(r).exterior.is_ccw:r.reverse()
    if rr:o['roof']=rr
    if b['id'][:9]=='w10591651' and 52<=int(b['id'][-2:])<=67:o['n']='工字厅';o['custom']=1;n='工字厅'   # 工字厅院落（OSM 未注名的 16 座）
    if n in CUSTOM:o['custom']=1
    B.append(o);BP.append(g)
BU=U(BP);print('建筑',len(B),'坡顶',sum('roof' in b for b in B),'风格',{s:sum(b['s']==s for b in B) for s in range(7)})
# 工字厅院落：与工字厅同一片的无名小房子都按中式做
for b,g in zip(B,BP):
    c=g.centroid
    if -215<c.x<-70 and 145<c.y<252 and not b['n'] or b['n'] in('工字厅','古月堂'):b['cn']=1
# ---------- 道路 ----------
SIDE={'primary','secondary','tertiary','unclassified','residential','living_street'}
ASPH=SIDE|{'service'}
roads=[r for r in D['roads']]
def buf(rs,ex=0):return U([LineString(r['pts']).buffer(r['w']/2+ex,cap_style=2 if r['bridge'] else 1,join_style=1,quad_segs=4) for r in rs]) if rs else Polygon()
A=[r for r in roads if r['cls'] in ASPH];F=[r for r in roads if r['cls'] not in ASPH and r['cls']!='steps']
water0=U([P(q) for q in D['water']]+[LineString(l['pts']).buffer(2.2 if l['kind']=='river' else 1.3) for l in D['waterlines']]).buffer(.6).buffer(-.6)
asph=buf(A).buffer(3.2).buffer(-3.2).difference(BU.buffer(.3))
foot=buf(F,.35).difference(BU.buffer(.3))
walk=buf([r for r in A if r['cls'] in SIDE],2.3).difference(BU.buffer(.3))
# 二校门前后：柱间通道用铺装，不压沥青
GATE=box(-14,-5.5,14,7);asph=asph.difference(GATE);foot=foot.union(GATE)
bridge=U([asph,foot,walk.intersection(asph.buffer(2.4))]).intersection(water0)
water=water0.difference(bridge.buffer(.2)).difference(BU).intersection(CAMPUS.buffer(15))
def cat(names):return U([P(q) for q in names]) if names else Polygon()
lawn=P(next(q for q in D['green'] if q['name']=='大草坪'))
park=cat([q for q in D['paved'] if q['kind']=='parking']).difference(BU);plaza=cat([q for q in D['paved'] if q['kind']!='parking']).difference(BU)
track=cat([q for q in D['sport'] if q['kind'] in('athletics','running','track')]);pitch=cat([q for q in D['sport'] if q['kind'] in('soccer','football','multi','rugby')])
court=cat([q for q in D['sport']]).difference(U([track,pitch]))
GY=U([g for b,g in zip(B,BP) if b['n']=='工字厅' and b['id']!='w1059165152']).buffer(4).buffer(-2.5);foot=foot.union(U([q for q in polys(GY.convex_hull)]).intersection(box(-200,140,-60,247))).difference(U([asph,BU.buffer(.3)]))  # 院内铺青砖
# 大礼堂门前与草坪南端铺地
plaza=U([plaza,box(-24,262,28,283),box(-22,105,46,118.5)]).difference(U([asph,BU]))
apron=U([g.buffer(1.8 if b['s']!=6 else 1.2,join_style=2) for b,g in zip(B,BP)])
total=CAMPUS.buffer(14);left=total.difference(water)
layers={}
def take(name,g):
    global left
    q=left.intersection(g).buffer(-.02).buffer(.02);layers[name]=q;left=left.difference(g)
left=left.difference(BU.buffer(-.4))
for n,g in(('asphalt',asph.union(bridge)),('plaza',plaza),('foot',foot),('walk',walk),('parking',park),('pitch',pitch),('track',track),('court',court.buffer(1.5)),('lawn',lawn),('apron',apron)):take(n,g)
layers['grass']=left
print({k:round(v.area) for k,v in layers.items()},'水面',round(water.area))
MATID={'asphalt':0,'plaza':1,'foot':2,'walk':3,'parking':4,'pitch':5,'track':6,'court':7,'lawn':8,'apron':9,'grass':10}
# ---------- 地形：12 m 网格，真实高程（南高北低约 8 m），水边归零，重点建筑与球场整平，草地加微地形 ----------
import shapely
TX,TY,TS,TNX,TNY=-800.,-960.,12.,161,201
nx_,ny_=np.meshgrid(TX+TS*np.arange(TNX),TY+TS*np.arange(TNY));NP=shapely.points(nx_.ravel(),ny_.ravel());ss=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1))
dst=lambda g:shapely.distance(NP,g).reshape(TNY,TNX)
HG=np.maximum(np.load('data/terrain_dem.npy')-44.2,-1.3)*ss(9,120,dst(water0))
nr=np.random.default_rng(21);pw=nr.uniform(0,6.28,(7,2));mic=sum(np.sin(nx_*f*np.cos(t)+ny_*f*np.sin(t)+u)*a for (f,a),(t,u) in zip(((.055,.5),(.08,.45),(.11,.35),(.15,.3),(.19,.25),(.23,.2),(.06,.4)),pw))
open_=ss(5,15,dst(U([asph,foot,plaza,park,BU,track,pitch,court,lawn])))*ss(6,20,dst(water0));HG+=open_*(.30+.38*np.clip(mic,-1.2,1.6))
HG+=.22*ss(0,34,dst(lawn.boundary))*(dst(lawn)<=0)   # 大草坪中间微微拱起
MOUND=[(-50.3,310.5,2.3,14)]   # 闻亭所在土丘（高度为估计）
for mx_,my_,h_,r_ in MOUND:HG+=h_*np.exp(-((nx_-mx_)**2+(ny_-my_)**2)/(2*(r_*.62)**2))
def level(g,m):
    q=dst(g)<=m
    if q.any():HG[q]=HG[q].mean()
for q in polys(U([track,pitch]).buffer(3)):level(q,8)
level(Point(14.4,118.7).buffer(4),15)
for k_ in polys(U([g.buffer(9) for b,g in zip(B,BP) if b.get('custom')])):level(k_,9)
print('地形 相对高度',HG.min().round(2),'~',HG.max().round(2),'m')
def Hf(x,y):
    x=np.clip((np.asarray(x,float)-TX)/TS,0,TNX-1.0001);y=np.clip((np.asarray(y,float)-TY)/TS,0,TNY-1.0001);i=x.astype(int);j=y.astype(int);u,v=x-i,y-j;a,b_,c,d=HG[j,i],HG[j,i+1],HG[j+1,i],HG[j+1,i+1]
    return np.where(u>v,a+(b_-a)*u+(d-b_)*v,a+(d-c)*u+(c-a)*v)
verts=[];idx=[];mats=[];nv=0;ni=0
def tri(g,m):
    global nv,ni
    for q in polys(g):
        if q.area<.02 or q.geom_type!='Polygon':continue
        rs=[list(q.exterior.coords[:-1])]+[list(r.coords[:-1]) for r in q.interiors if Polygon(r).area>.05]
        v=np.array([p for r in rs for p in r],np.float64);e=np.cumsum([len(r) for r in rs]).astype(np.uint32)
        t=earcut.triangulate_float64(v,e).reshape(-1,3)
        if not len(t):continue
        a,b_,c=v[t[:,0]],v[t[:,1]],v[t[:,2]];cr=(b_[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b_[:,1]-a[:,1])*(c[:,0]-a[:,0]);t[cr<0]=t[cr<0][:,::-1]
        verts.append(v);mats.append(np.full(len(v),m,np.uint8));idx.append(t+nv);nv+=len(v);ni+=len(t)
def cells(x0,y0,n):
    """块内全部网格三角形（与 Hf 同一种对角线切法）"""
    o=[]
    for i in range(n):
        for j in range(n):
            a=x0+i*TS;b_=y0+j*TS;o+=[[(a,b_),(a+TS,b_),(a+TS,b_+TS)],[(a,b_),(a+TS,b_+TS),(a,b_+TS)]]
    return shapely.polygons(np.array(o)),np.array(o)
def clip(g,T,Tv,m):
    """面沿网格三角形裁开：整块三角形直接合并成大片，零碎的逐个三角化"""
    if g.is_empty:return
    shapely.prepare(g);ct=shapely.contains_properly(g,T);hit=shapely.intersects(g,T)&~ct
    global nv,ni
    if ct.any():
        v=Tv[ct].reshape(-1,2);u,inv=np.unique(v.round(3),axis=0,return_inverse=True);verts.append(u);mats.append(np.full(len(u),m,np.uint8));idx.append(inv.reshape(-1,3)+nv);nv+=len(u);ni+=int(ct.sum())
    for q in shapely.intersection(g,T[hit]):tri(q,m)
tiles=[];bx=total.bounds;S0=240
for ix in range(int((bx[0]-TX)//S0),int((bx[2]-TX)//S0)+1):
    for iy in range(int((bx[1]-TY)//S0),int((bx[3]-TY)//S0)+1):
        x0_,y0_=TX+ix*S0,TY+iy*S0;cell=box(x0_,y0_,x0_+S0,y0_+S0);i0=ni;T_,Tv=cells(x0_,y0_,int(S0/TS))
        for n,g in layers.items():clip(g.intersection(cell),T_,Tv,MATID[n])
        if ni>i0:tiles.append([x0_,y0_,i0*3,(ni-i0)*3])
GV=np.concatenate(verts).astype(np.float32);GM=np.concatenate(mats);GI=np.concatenate(idx).astype(np.uint32)
verts,idx,mats=[],[],[];nv=ni=0;tri(water.simplify(.04),0)
for q in []:pass
WV=np.concatenate(verts).astype(np.float32);WI=np.concatenate(idx).astype(np.uint32)
verts,idx,mats=[],[],[];nv=ni=0;und=box(TX,TY,TX+(TNX-1)*TS,TY+(TNY-1)*TS).difference(water.buffer(.12)).simplify(.03)
for ix in range(8):
    for iy in range(10):x0_,y0_=TX+ix*S0,TY+iy*S0;T_,Tv=cells(x0_,y0_,20);clip(und.intersection(box(x0_,y0_,x0_+S0,y0_+S0)),T_,Tv,0)
UV_=np.concatenate(verts).astype(np.float32);UI_=np.concatenate(idx).astype(np.uint32)  # 垫底面：校外地面 + 沥青边缘下面，遮住拼缝
print('垫底',len(UI_));print('地面三角形',len(GI),'水面',len(WI),'块',len(tiles))
def rings(g,mn=1):return [list(r.coords) for q in polys(g) for r in [q.exterior,*q.interiors] if r.length>mn]
kerb=[LineString(r) for r in rings(layers['asphalt'],3)];flush=[]
no=U([layers['parking'].buffer(.15),water.buffer(.3),GATE.buffer(.2),bridge.buffer(1)]);kl=[]
for k in kerb:
    e_=k.intersection(no);flush+=[list(q.coords) for q in getattr(e_,'geoms',[e_]) if q.geom_type=='LineString' and q.length>.4]
    d=k.difference(no);kl+=[[p for p in q.simplify(.05).coords] for q in getattr(d,'geoms',[d]) if q.geom_type=='LineString' and q.length>1]
bank=[[p for p in LineString(r).simplify(.08).coords] for r in rings(water,4)]
# 桥栏杆：桥面边缘落在水面里的部分
rail=[]
for q in polys(bridge.buffer(.1)):
    if q.area<14:continue
    e=q.exterior.intersection(water0.buffer(-.5));rail+=[[p for p in s.simplify(.1).coords] for s in getattr(e,'geoms',[e]) if s.geom_type=='LineString' and s.length>2 and s.distance(water)<.6 and asph.union(foot).buffer(.4).contains(s) ]
from shapely.ops import linemerge
rail=[]
for r in A+F:
    if not r['bridge'] and not LineString(r['pts']).intersects(water0):continue
    L=LineString(r['pts'])
    for sd in(-1,1):
        try:o=L.parallel_offset(r['w']/2+(.05 if r['cls'] in ASPH else .4),'left' if sd>0 else 'right')
        except Exception:continue
        e=o.intersection(water0.buffer(.8))
        rail+=[[p for p in s.simplify(.1).coords] for s in getattr(e,'geoms',[e]) if s.geom_type=='LineString' and s.length>2.5 and not asph.buffer(-.4).intersects(s)]
# ---------- 树 ----------
SP={'ginkgo':0,'sophora':1,'poplar':2,'cypress':3,'cedar':4,'willow':5,'maple':6}
trees=[];grid=defaultdict(list)
hard=U([asph.buffer(.7),BU.buffer(2.6),water.buffer(.8),foot.buffer(.45),track,pitch,court.buffer(1),park,plaza,lawn.buffer(1)]);prepare(hard)
hard2=U([asph.buffer(.35),BU.buffer(2.2),water.buffer(.4),track,pitch,court,GATE,lawn.buffer(.3)]);prepare(hard2);prepare(CAMPUS)
def fr(E0,N0,face,pts):  # 重点建筑局部坐标 → 校园坐标（与 hero.py 一致）
    t=math.radians(180-face);c,s_=math.cos(t),math.sin(t);return Polygon([(E0+x*c-y*s_,N0+x*s_+y*c) for x,y in pts])
CLEAR=U([fr(-233.65,451.05,85.6,[(-37,2),(-37,-7),(37,-7),(37,2)]),fr(61.95,419.2,223.3,[(-11,0),(-13,-20),(13,-20),(11,0)]),fr(54.7,140.65,215,[(-9,1),(-14,-26),(14,-26),(9,1)]),box(-11,238,13,282),box(-33,200,-13.5,212),fr(691.5,68.75,178.4,[(-23,0),(-23,-52),(23,-52),(23,0)]),fr(-120.1,224.2,183.9,[(-16,-16),(16,-16),(16,17),(-16,17)]),fr(-120.1,224.2,183.9,[(-4,-92),(20,-90),(18,-78),(-4,-80)]),fr(-207.4,166.7,184,[(-26,-15),(26,-15),(26,15),(-26,15)]),Point(428.6,68).buffer(46),Point(-50.3,310.5).buffer(7.5),Point((116.3173131-116.3182677)*85394.,(40.0021326-39.9997122)*111035.).buffer(6),fr(957.5,67.4,178.2,[(-82,-14),(82,-14),(82,62),(-82,62)]),fr(683.9,375.9,178,[(-26,-75),(26,-75),(26,-40),(-26,-40)]),Point(14.4,118.7).buffer(6)]);prepare(CLEAR)
def add(x,y,sp,scale,mind,H=hard):
    if contains_xy(CLEAR,x,y):return False
    if not contains_xy(CAMPUS,x,y) or contains_xy(H,x,y):return False
    gx,gy=int(x//8),int(y//8)
    for i in(-1,0,1):
        for j in(-1,0,1):
            for t in grid[gx+i,gy+j]:
                if (t[0]-x)**2+(t[1]-y)**2<((mind+t[4])/2)**2:return False
    t=(x,y,sp,scale,mind);trees.append(t);grid[gx,gy].append(t);return True
MAN=[(-17,277,4,1.2),(18.5,277,4,1.25),(-24.5,284,4,1.05),(27,285,4,1.1),(-24,269,3,1.3),(27,269,3,1.25)]
gb_=U([BU.buffer(1.3),asph.buffer(.6),GATE.buffer(-1.2),box(-7.4,-6,7.4,60)]);prepare(gb_);cr_=random.Random(4)
for s in(-1,1):  # 二校门两侧的老柏：照片里高出门楼一截、浓密成墙；在房子之间的空地里从近到远种
    c_=sorted([(x_,y_) for x_ in np.arange(8.2,36,1.1) for y_ in np.arange(-4,34,1.1) if not contains_xy(gb_,s*x_,y_)],key=lambda q:q[0]*.8+abs(q[1]-6)*.55+cr_.random()*2.5);got=[]
    for x_,y_ in c_:
        if len(got)<15 and all(math.dist((x_,y_),g_)>2.7 for g_ in got):got.append((x_,y_));MAN.append((s*x_,y_,3,cr_.uniform(1.45,1.9)))
for x,y,sp,sc in MAN:add(x,y,sp,sc,2.4,H=U([BU.buffer(1.2),asph.buffer(.3)]))
for x,y,sp,sc in((-118,199,1,.85),(-99,221,1,.7),(-150,226,6,.95),(-136,178,0,.8),(-155,175,6,.9),(-112,176,6,.8),(-101,196,0,.75),(-140,200,1,.7)):add(x,y,sp,sc,3,H=U([BU.buffer(1.6)]))  # 工字厅院内（位置为估计）
# 草坪两侧各一排（照片：东西两侧路旁各一排国槐）
c=list(lawn.minimum_rotated_rectangle.exterior.coords);es=sorted([(c[i],c[i+1]) for i in range(4)],key=lambda e:-math.dist(*e))[:2]
for a,b_ in es:
    L=math.dist(a,b_);mx=(a[0]+b_[0])/2;out=-1 if mx<lawn.centroid.x else 1
    k=4
    while k<L-2:
        x=a[0]+(b_[0]-a[0])*k/L+out*1.7;y=a[1]+(b_[1]-a[1])*k/L;add(x,y,1,rnd.uniform(.72,.95),5,H=U([BU,asph.buffer(-1)]));k+=rnd.uniform(7.5,9.5)
for t in D['trees']:add(*t,rnd.choice([0,1,1,2,6]),rnd.uniform(.8,1.1),3,hard2)
def along(pts,off,step,sp,mind,H,hs=1.):
    L=LineString(pts);k=rnd.uniform(1,step);n=0
    while k<L.length:
        p=L.interpolate(k);q=L.interpolate(min(k+.5,L.length));o=L.interpolate(max(0,k-.5));dx,dy=q.x-o.x,q.y-o.y;d=math.hypot(dx,dy) or 1
        s=sp() if callable(sp) else sp
        n+=add(p.x-dy/d*off+rnd.uniform(-.25,.25),p.y+dx/d*off+rnd.uniform(-.25,.25),s,hs*rnd.uniform(.86,1.16),mind,H);k+=step*rnd.uniform(.92,1.1)
    return n
for r in D['tree_rows']:along(r['pts'],0,5.5,rnd.choice([0,1,2]),4,hard2)
RS={'清华路':0,'学堂路':2,'新民路':1,'至善路':2,'明德路':0,'紫荆路':1,'熙春路':1,'近春路':0,'光华路':0,'日新路':1}
# 学堂路：京张铁路旧路基，1970 年代成路，两侧是高大的白杨（维基百科）；新民路的树明显矮（用户提供），具体米数为估计
RH={'学堂路':1.36,'新民路':.62,'清华路':1.08,'至善路':1.02,'明德路':.78,'紫荆路':.80,'日新路':.74,'光华路':.74,'近春路':.95,'熙春路':1.0}
for r in sorted(A,key=lambda r:r['name']!='清华路'):
    if r['cls'] in SIDE:
        sp=RS.get(r['name'],[1,1,2,0,1][hsh(r['name'] or r['id'])%5])
        for s in(-1,1):along(r['pts'],s*(r['w']/2+1.15),6.2 if sp!=2 else 5.6,sp,4.6,hard2,RH.get(r['name'],[.75,.9,1.05,1.2][hsh(r['name'] or r['id'])//5%4]))
    elif r['cls']=='service' and LineString(r['pts']).length>35:
        sp=[1,0,1,6,2][hsh(r['id'])%5]
        for s in(-1,1):along(r['pts'],s*(r['w']/2+1.3),7.5,sp,5,hard,[.7,.85,1.,1.15][hsh(r['id'])//5%4])
gr=[(P(q),q['kind']) for q in D['green'] if q['name']!='大草坪'];gt=STRtree([g for g,_ in gr]);pond=U([P(q) for q in D['water']]);
big=U([P(q) for q in D['water'] if P(q).area>1500]);prepare(big);near=big.buffer(9);prepare(near)
x0,y0,x1,y1=CAMPUS.bounds
for _ in range(60000):
    x,y=rnd.uniform(x0,x1),rnd.uniform(y0,y1)
    if contains_xy(hard,x,y):continue
    p=Point(x,y);k=[gr[i][1] for i in gt.query(p) if gr[i][0].contains(p)]
    if contains_xy(near,x,y) and rnd.random()<.5:add(x,y,5,rnd.uniform(.85,1.15),8);continue
    wood='forest' in k or 'wood' in k;pr=1 if wood else .5 if k else .3
    if rnd.random()>pr:continue
    sp=rnd.choices([0,1,2,3,4,6],[2,5,3,3 if wood else 2,1,1.2] if not k else [2,5,2.5,3.5,1.6,1.6])[0]
    add(x,y,sp,rnd.triangular(.55,1.45,.95),{0:5.5,1:6.5,2:5,3:4,4:7.5,6:5}[sp]*(1 if wood else 1.5))
print('树',len(trees),[sum(t[2]==i for t in trees) for i in range(7)])
T=np.array([(x,y,sp,sc,rnd.random()) for x,y,sp,sc,_ in trees],np.float32)
# ---------- 路灯、长椅、停放的自行车 ----------
lamps=[];benches=[];bikes=[]
free=U([asph.buffer(.15),BU.buffer(.6),water.buffer(.4),lawn,track,pitch,court,GATE]);prepare(free)
def ok(x,y):return contains_xy(CAMPUS,x,y) and not contains_xy(free,x,y)
def farfrom(L,x,y,d):return all((a[0]-x)**2+(a[1]-y)**2>d*d for a in L)
for r in A+F:
    L=LineString(r['pts'])
    if r['cls'] in SIDE or (r['cls'] in('footway','pedestrian','service') and L.length>40 and r['name']!='x'):
        big_=r['cls'] in SIDE;k=6
        while k<L.length:
            p=L.interpolate(k);q=L.interpolate(min(k+.5,L.length));an=math.atan2(q.y-p.y,q.x-p.x);s=1 if int(k/27)%2 else -1;o=r['w']/2+.55
            x,y=p.x-math.sin(an)*o*s,p.y+math.cos(an)*o*s
            if ok(x,y) and farfrom(lamps,x,y,20 if big_ else 17) and farfrom([t for i in(-1,0,1) for j in(-1,0,1) for t in grid[int(x//8)+i,int(y//8)+j]],x,y,1.1):lamps.append((x,y,an-math.pi/2*s,1 if big_ else 0))
            k+=27
        if r['cls'] in('footway','pedestrian') and rnd.random()<.5:
            k=rnd.uniform(8,30)
            while k<L.length:
                p=L.interpolate(k);q=L.interpolate(min(k+.5,L.length));an=math.atan2(q.y-p.y,q.x-p.x);s=rnd.choice([-1,1]);o=r['w']/2+1.0;x,y=p.x-math.sin(an)*o*s,p.y+math.cos(an)*o*s
                if ok(x,y) and farfrom(benches,x,y,14):benches.append((x,y,an+(math.pi if s>0 else 0),0))
                k+=rnd.uniform(28,60)
bikezone=U([asph.buffer(.1),BU.buffer(.5),water,foot.buffer(-.4),GATE,lawn,track,pitch]);prepare(bikezone)
def bikerow(x,y,an,n,face):
    for i in range(n):
        px,py=x+math.cos(an)*i*.62,y+math.sin(an)*i*.62
        if rnd.random()<.82 and contains_xy(CAMPUS,px,py) and not contains_xy(bikezone,px,py):bikes.append((px,py,face+rnd.gauss(0,.09),rnd.random()))
for q in D['paved']:
    if q['kind']=='bicycle_parking':
        m=P(q).minimum_rotated_rectangle.exterior.coords;e=max(((m[i],m[i+1]) for i in range(4)),key=lambda s:math.dist(*s));L=math.dist(*e);an=math.atan2(e[1][1]-e[0][1],e[1][0]-e[0][0]);cx,cy=P(q).centroid.coords[0]
        bikerow(cx-math.cos(an)*L*.45,cy-math.sin(an)*L*.45,an,min(60,int(L*.9/.62)),an+math.pi/2)
for b,g in zip(B,BP):
    if g.area<500:continue
    o=b['o'];n=len(o);es=sorted(range(n),key=lambda i:-math.dist(o[i],o[(i+1)%n]))[:2]
    for i in es:
        a,c_=o[i],o[(i+1)%n];L=math.dist(a,c_)
        if L<18 or rnd.random()<.25:continue
        an=math.atan2(c_[1]-a[1],c_[0]-a[0]);k=rnd.uniform(3,L*.35);nx,ny=math.sin(an),-math.cos(an);bikerow(a[0]+math.cos(an)*k+nx*1.6,a[1]+math.sin(an)*k+ny*1.6,an,rnd.randint(7,24),an+math.pi/2)
# 清华学堂西侧整排自行车（照片）
bikerow(42.2,140,math.radians(95),55,math.radians(5))
# 绿篱：沿主路人行道内侧、重点建筑和老楼墙根，成段出现（位置为估计）
hedge=[];hr=np.random.default_rng(5);hz=layers['grass'].buffer(-.42);prepare(hz);hno=U([foot.buffer(.7),asph.buffer(.6)]);prepare(hno)
def hrow(a,b_,off):
    L=math.dist(a,b_)
    if L<4:return
    ux,uy=(b_[0]-a[0])/L,(b_[1]-a[1])/L;k=.6
    while k<L-.6:
        run=hr.uniform(9,34);on=hr.random()<.62;e=min(L-.6,k+run)
        while k<e:
            x,y=a[0]+ux*k-uy*off,a[1]+uy*k+ux*off
            if on and contains_xy(hz,x,y) and not contains_xy(hno,x,y) and all((t[0]-x)**2+(t[1]-y)**2>.55 for i in(-1,0,1) for j in(-1,0,1) for t in grid[int(x//8)+i,int(y//8)+j]):hedge.append((x,y,math.atan2(uy,ux),1.))
            k+=1.15
        k+=hr.uniform(1.5,5)
for r in A:
    if r['cls'] in SIDE:
        for p0,p1 in zip(r['pts'],r['pts'][1:]):
            for s in(-1,1):hrow(p0,p1,s*(r['w']/2+2.3+.75))
for b,g in zip(B,BP):
    if not(b.get('custom') or b['s'] in(0,3)) or b.get('cn'):continue
    o=list(Polygon(b['o']).buffer(2.55,join_style=2).exterior.coords)
    for p0,p1 in zip(o,o[1:]):hrow(p0,p1,0)
print('绿篱',len(hedge))
# 荷叶：荷花池大片、水木清华池局部；离岸 2.5 m 以上，按噪声成片（位置为估计）
lotus=[];lr=np.random.default_rng(77);lph=lr.uniform(0,6.28,(5,2))
for w in D['water']:
    g=Polygon(w['outer'],w.get('inner') or []).buffer(0);nm=w.get('name','')
    if nm not in('荷花池','水木清华池'):continue
    q=g.buffer(-2.5);x0,y0,x1,y1=q.bounds;st=1.55
    for x in np.arange(x0,x1,st):
        for y in np.arange(y0,y1,st):
            a_,b_=x+lr.uniform(-.8,.8),y+lr.uniform(-.8,.8);v=sum(math.sin(a_*f*math.cos(t)+b_*f*math.sin(t)+u) for f,(t,u) in zip((.09,.13,.19,.29,.43),lph))
            if v>(-.15 if nm=='荷花池' else .9) and contains_xy(q,a_,b_):lotus.append((a_,b_,lr.uniform(0,6.28),lr.uniform(.8,1.2)))
print('荷叶簇',len(lotus),'路灯',len(lamps),'长椅',len(benches),'自行车',len(bikes),'路缘',len(kl),'栏杆',len(rail))
# ---------- 虚线 ----------
dash=[r['pts'] for r in A if r['cls'] in SIDE and r['w']>=6 and LineString(r['pts']).length>25 and r['name'] in RS]
# ---------- 掩膜图：R=落叶密度(金) G=落叶密度(杂) B=草/沥青类别 ----------
mx0,my0,mw,mh=-800,-960,1920,2400   # 1 m/像素
def raster(gs,val=255,sc=1):
    im=Image.new('L',(mw*sc,mh*sc));d=ImageDraw.Draw(im)
    for q in sorted(polys(gs),key=lambda q:-q.area):
        f=lambda c:[((x-mx0)*sc,(y-my0)*sc) for x,y in c]
        d.polygon(f(q.exterior.coords),fill=val)
        for r in q.interiors:d.polygon(f(r.coords),fill=0)
    return np.array(im)
from scipy.ndimage import gaussian_filter
gold=np.zeros((mh,mw),np.float32);oth=np.zeros((mh,mw),np.float32)
R0={0:3.4,1:5,2:3.4,3:1.6,4:3.6,5:4.6,6:2.6}
for x,y,sp,sc,_ in trees:
    if sp in(3,4):continue
    i,j=int(x-mx0),int(y-my0)
    if 0<=i<mw and 0<=j<mh:(gold if sp==0 else oth)[j,i]+=sc*(1 if sp!=5 else .4)
gold=gaussian_filter(gold,3.2)*62;oth=gaussian_filter(oth,3.8)*70
gm=raster(U([layers['grass'],layers['lawn']]))
for n in('asphalt','plaza','foot','walk','parking','pitch','track','court','apron'):gm[raster(layers[n])>0]=0
Image.fromarray(np.stack([np.clip(gold*200,0,255),np.clip(oth*170,0,255),gm],-1).astype(np.uint8)).save('data/cache/mask.png')
# 掩膜二：R=到沥青边缘的有符号距离(±4 m，>0.5 在路面上) G=到建筑墙根距离(0..6 m) B=到草地边缘的有符号距离(±3 m)
from scipy.ndimage import distance_transform_edt as edt
def sd(m,r):return np.clip((edt(m)-edt(~m))/r*.5+.5,0,1)
am=raster(U([layers['asphalt'],layers['parking']]),sc=2)>0;g2=raster(U([layers['grass'],layers['lawn']]),sc=2)>0;bm=raster(BU,sc=2)>0
m2=np.stack([sd(am,8),np.clip(edt(~bm)/12,0,1),sd(g2,6)],-1).reshape(mh,2,mw,2,3).mean((1,3));Image.fromarray((m2*255+.5).astype(np.uint8)).save('assets/mask2.avif',quality=88,subsampling='4:4:4',speed=5);print('mask2',os.path.getsize('assets/mask2.avif')>>10,'KB') if 'os' in globals() else None
# ---------- 光照烘焙用的高度场 ----------
hf=np.zeros((mh,mw),np.float32);bid=np.zeros((mh,mw),np.int16)
for k,(b,g) in enumerate(zip(B,BP)):
    im=Image.new('L',(mw,mh));d=ImageDraw.Draw(im);d.polygon([(x-mx0,y-my0) for x,y in b['o']],fill=1)
    for r in b['i']:d.polygon([(x-mx0,y-my0) for x,y in r],fill=0)
    bb=[int(v) for v in(g.bounds[0]-mx0-2,g.bounds[1]-my0-2,g.bounds[2]-mx0+3,g.bounds[3]-my0+3)];bb=[max(0,v) for v in bb];sl=(slice(bb[1],bb[3]),slice(bb[0],bb[2]));m=np.array(im)[sl]>0
    hf[sl][m]=np.maximum(hf[sl][m],b['h']+(2.5 if 'roof' in b else 0));bid[sl][m]=k+1
wm=raster(water)>0
HERO={'老馆':10.5,'西体育馆':10,'大礼堂':17,'中央主楼':41,'科学馆':15,'综合体育馆':17,'清华学堂':12.5,'新清华学堂':21,'同方部':6.5,'清华大学艺术博物馆':21,'工字厅':5.5,'古月堂':4.5,'清华天文台':16}
for k,b in enumerate(B):
    if b.get('custom') and b['n'] in HERO:hf[bid==k+1]=HERO[b['n']]
np.savez_compressed('data/cache/hf.npz',hf=hf,bid=bid,style=np.array([b['s'] for b in B]),trees=T,water=wm,grass=gm>0,asph=raster(layers['asphalt'])>0,origin=np.array([mx0,my0]))
# ---------- 打包 ----------
def flat(ls):
    c=np.array([len(l) for l in ls],np.uint32);return c,(np.concatenate([np.array(l,np.float32).reshape(-1,2) for l in ls]) if ls else np.zeros((0,2),np.float32))
arr={'hg':np.round(HG*100).astype(np.float32),'gv':GV,'gm':GM,'gi':GI,'wv':WV,'wi':WI,'uv':UV_,'ui':UI_,'trees':T,'lamps':np.array(lamps,np.float32),'benches':np.array(benches,np.float32),'bikes':np.array(bikes,np.float32),'lotus':np.array(lotus,np.float32),'hedge':np.array(hedge,np.float32)}
for n,l in(('kerb',kl),('bank',bank),('rail',rail),('dash',dash),('flush',flush),('edge',[list(CAMPUS.exterior.coords)])):arr[n+'c'],arr[n]=flat(l)
off=0;man={};blob=b''
for k,a in arr.items():
    b_=a.tobytes();man[k]=[a.dtype.name,off,int(a.size)];b_+=b'\0'*(-len(b_)%4);blob+=b_;off+=len(b_)
names=[]
for r in roads:
    if r['name'] and r['cls'] in ASPH|{'pedestrian','footway'}:names.append({'n':r['name'],'p':r['pts']})
W={'arrays':man,'tiles':tiles,'buildings':B,'roadnames':names,'landmarks':D['landmarks'],'gates':D['gates'],'mask':[mx0,my0,mw,mh],'terrain':[TX,TY,TS,TNX,TNY],
 'map':{'roads':[[r['w'],r['pts']] for r in A+F],'water':[q for q in D['water']],'wl':[l['pts'] for l in D['waterlines']],'green':[{'outer':q['outer'],'holes':q['holes']} for q in D['green']],'sport':[{'outer':q['outer']} for q in D['sport']],'boundary':D['boundary'][0]['outer']}}
import os;os.makedirs('assets',exist_ok=True)
j=json.dumps(W,ensure_ascii=False,separators=(',',':')).encode()
c=zlib.compressobj(9,zlib.DEFLATED,-15);open('assets/world.bin','wb').write(c.compress(struct.pack('<I',len(j))+j+b'\0'*(-len(j)%4)+blob)+c.flush())
print('world.bin',os.path.getsize('assets/world.bin')//1024,'KB')
Image.open('data/cache/mask.png').save('assets/mask.avif',quality=80,subsampling='4:4:4',speed=5)
