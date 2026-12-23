"""重点建筑建模库：局部坐标 x=面向正立面时的右、y=进深(正立面朝 -y)、z=高。每个面记录 米制UV、AO展开、材质层、色调、立面参数。
finish() 在 Blender 里建网格 → Cycles 烘 AO → 导出 GLB。"""
import math,json,glob,sys,os,numpy as np,mapbox_earcut as earcut
from shapely.geometry import Polygon,MultiPolygon,LineString,Point,box as sbox
from shapely.ops import unary_union
LAY={n:i for i,n in enumerate('brick_red brick_grey brick_modern stone plaster concrete roof_grey roof_red roof_tube asphalt paver granite paver_red grass leaves_gold leaves_mix bark snow rubber slab soil blank'.split())}
F0=(0,1,0,-1);FW=(0,1,0,0);G0=(0,1,0,0)
def mat(l,t=(1,1,1),wall=True):return dict(l=LAY[l],t=t,F=FW if wall else F0,G=G0)
WHITE=mat('stone',(1.32,1.31,1.28));STONE=mat('stone',(1.1,1.07,1.0));GRAN=mat('granite',(1,.98,.96));GBRICK=mat('brick_grey',(1,1,1));RBRICK=mat('brick_red',(1,1,1));RED=mat('roof_red',(1,.95,.92),False);GREY=mat('roof_grey',(1.05,.95,.84),False);TUBE=mat('roof_tube',(.8,.82,.84),False);DARK=mat('blank',(.05,.05,.055),False);BRONZE=mat('blank',(.09,.075,.055),False);COPPER=mat('blank',(.27,.31,.27),False);WOODR=mat('blank',(.27,.045,.03),False);GOLD=mat('blank',(.62,.42,.1),False);BLACK=mat('blank',(.02,.02,.02),False)
def tint(m,*t):return {**m,'t':tuple(t)}
def pane(w,z0,h,style=7,seed=1,x0=0):return dict(l=LAY['blank'],t=(.5,.5,.5),F=(x0,w,1,z0),G=(1,h,style,seed))
def ring_offset(r,d,closed=True):
    r=np.asarray(r,float);n=len(r);o=[]
    for i in range(n):
        b=r[i];a=r[i-1] if closed or i>0 else 2*b-r[1];c=r[(i+1)%n] if closed or i<n-1 else 2*b-r[n-2]
        e=b-a;f=c-b;e=e/(np.hypot(*e) or 1);f=f/(np.hypot(*f) or 1);k=d/max(.3,1+e@f);o.append((b[0]+(e[1]+f[1])*k,b[1]-(e[0]+f[0])*k))
    return o
def arch(cx,w,z0,zs,rise=None,n=20):
    """拱形轮廓（逆时针，2D：x,z）；rise=矢高，默认半圆"""
    h=w/2;rise=h if rise is None else rise;R=(h*h+rise*rise)/(2*rise);a=math.asin(min(1,h/R))
    if rise>h+1e-6:a=math.pi-a
    p=[(cx-h,z0),(cx+h,z0)]
    for i in range(n+1):t=a-2*a*i/n;p.append((cx+R*math.sin(t),zs+rise-R+R*math.cos(t)))
    q=[p[0]]
    for v in p[1:]:
        if math.dist(v,q[-1])>1e-4:q.append(v)
    if math.dist(q[0],q[-1])<1e-4:q.pop()
    return q
class H:
    def __init__(s,name,E,N,face,res=1024,ao=1.0):
        """face=正立面朝向(正北顺时针度数)"""
        s.name=name;s.o=(E,N);s.th=math.radians(180-face);s.P=[];s.N=[];s.U=[];s.A=[];s.L=[];s.T=[];s.F=[];s.G=[];s.I=[];s.n=0;s.charts=[];s.col=[];s.res=res;s.X=None  # X=(角度,ox,oy) 临时旋转
    def loc(s,E,N):
        x,y=E-s.o[0],N-s.o[1];c,q=math.cos(s.th),math.sin(s.th);return(x*c+y*q,-x*q+y*c)
    def chart(s,w,h):s.charts.append([w,h,0,0]);return len(s.charts)-1
    def add(s,p,n,uv,a2,ci,tri,m):
        """p Nx3，a2=图块内米坐标，ci=图块号"""
        k=len(p);p=np.array(p,np.float32).reshape(-1,3);n=np.array(np.broadcast_to(np.asarray(n,np.float32),(k,3)))
        if s.X:
            c,q=math.cos(s.X[0]),math.sin(s.X[0])
            for a,o in((p,s.X[1:]),(n,(0,0))):x,y=a[:,0].copy(),a[:,1].copy();a[:,0]=x*c-y*q+o[0];a[:,1]=x*q+y*c+o[1]
        s.P.append(p);s.N.append(n);s.U.append(np.asarray(uv,np.float32));s.A.append(np.c_[np.asarray(a2,np.float32),np.full(k,ci)])
        for q,v in((s.L,[m['l']]),(s.T,m['t']),(s.F,m['F']),(s.G,m['G'])):q.append(np.tile(np.asarray(v,np.float32),(k,1)))
        s.I.append(np.asarray(tri,np.int32).reshape(-1,3)+s.n);s.n+=k
    def plane(s,o,ux,uz,outer,holes,m,uv0=None,aoscale=1):
        """平面多边形：点 = o+ux*a+uz*b；法线 ux×uz"""
        o,ux,uz=map(lambda v:np.asarray(v,float),(o,ux,uz));n=np.cross(ux,uz);n/=np.linalg.norm(n) or 1
        pts=np.array([q for r in[outer,*holes] for q in r],float);e=np.cumsum([len(outer)]+[len(h) for h in holes]).astype(np.uint32);t=earcut.triangulate_float64(pts,e).reshape(-1,3)
        if not len(t):return
        a,b,c=pts[t[:,0]],pts[t[:,1]],pts[t[:,2]];cr=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(b[:,1]-a[:,1])*(c[:,0]-a[:,0]);t=t.copy();t[cr<0]=t[cr<0][:,::-1];t=t[np.abs(cr)>1e-9]
        lo=pts.min(0);sz=pts.max(0)-lo;ci=s.chart(*(sz*aoscale));P=o+pts[:,:1]*ux+pts[:,1:]*uz
        uv=pts if uv0 is None else pts+np.asarray(uv0);s.add(P,n,uv,(pts-lo)*aoscale,ci,t,m)
    def quad(s,a,b,c,d,m,uv=None):
        a,b,c,d=map(lambda v:np.asarray(v,float),(a,b,c,d));w=np.linalg.norm(b-a);h=np.linalg.norm(d-a);n=np.cross(b-a,d-a)
        if np.linalg.norm(n)<1e-9:n=np.cross(b-a,c-a)
        L=np.linalg.norm(n)
        if L<1e-10:return
        w2=max(w,np.linalg.norm(c-d));ux=(b-a)/(w or 1);loc=[(float((q-a)@ux),h if i>1 else 0) for i,q in enumerate((a,b,c,d))];x0=min(q[0] for q in loc);W=max(q[0] for q in loc)-x0
        if uv is None:
            k=a[0]*.9+a[1]*1.1;uv=[(k+q[0],a[2]+q[1]) for q in loc]
        s.add([a,b,c,d],n/L,uv,[(q[0]-x0,q[1]) for q in loc],s.chart(W,h),[0,1,2,0,2,3],m)
    def box(s,x0,x1,y0,y1,z0,z1,m,bottom=False,top=True):
        P=lambda x,y,z:(x,y,z);s.quad(P(x0,y0,z0),P(x1,y0,z0),P(x1,y0,z1),P(x0,y0,z1),m);s.quad(P(x1,y0,z0),P(x1,y1,z0),P(x1,y1,z1),P(x1,y0,z1),m);s.quad(P(x1,y1,z0),P(x0,y1,z0),P(x0,y1,z1),P(x1,y1,z1),m);s.quad(P(x0,y1,z0),P(x0,y0,z0),P(x0,y0,z1),P(x0,y1,z1),m)
        if top:s.quad(P(x0,y0,z1),P(x1,y0,z1),P(x1,y1,z1),P(x0,y1,z1),m)
        if bottom:s.quad(P(x0,y1,z0),P(x1,y1,z0),P(x1,y0,z0),P(x0,y0,z0),m)
    def slab(s,ring,z,m,holes=(),up=True):
        if up:s.plane((0,0,z),(1,0,0),(0,1,0),ring,holes,m)
        else:s.plane((0,0,z),(1,0,0),(0,-1,0),[(x,-y) for x,y in ring],[[(x,-y) for x,y in h] for h in holes],m)
    def mould(s,ring,prof,m,closed=True,caps=True):
        """沿环(逆时针)扫掠线脚；prof=[(外挑,z)...] 自下而上"""
        R=[ring_offset(ring,d,closed) for d,_ in prof];n=len(ring)
        for i in range(n if closed else n-1):
            j=(i+1)%n
            for k in range(len(prof)-1):s.quad((*R[k][i],prof[k][1]),(*R[k][j],prof[k][1]),(*R[k+1][j],prof[k+1][1]),(*R[k+1][i],prof[k+1][1]),m)
        if not closed and caps:
            for i,sg in((0,1),(n-1,-1)):
                pts=[(R[k][i],prof[k][1]) for k in range(len(prof))]
                for k in range(1,len(prof)-1):
                    q=[(*pts[t][0],pts[t][1]) for t in((0,k+1,k) if sg>0 else(0,k,k+1))];s.quad(q[0],q[1],q[2],q[2],m)
    def rev(s,cx,cy,prof,m,n=24,a0=0,a1=2*math.pi,flat=None,aos=1):
        """回转体 prof=[(r,z)...] 自下而上；法线按轮廓平滑，折角>40°处断开"""
        prof=[p for i,p in enumerate(prof) if i==0 or math.dist(p,prof[i-1])>1e-5];seg=[]
        cur=[0]
        for i in range(1,len(prof)):
            cur.append(i)
            if i<len(prof)-1:
                a=math.atan2(prof[i][1]-prof[i-1][1],prof[i][0]-prof[i-1][0]);b=math.atan2(prof[i+1][1]-prof[i][1],prof[i+1][0]-prof[i][0]);d=abs((b-a+math.pi)%(2*math.pi)-math.pi)
                if d>.62:seg.append(cur);cur=[i]
        seg.append(cur)
        for sg in seg:
            q=[prof[i] for i in sg];k=len(q);L=np.r_[0,np.cumsum([math.dist(q[i],q[i+1]) for i in range(k-1)])];nn=[]
            for i in range(k):
                a,b=q[max(0,i-1)],q[min(k-1,i+1)];dr,dz=b[0]-a[0],b[1]-a[1];l=math.hypot(dr,dz) or 1;nn.append((dz/l,-dr/l))
            rm=max(p[0] for p in q);W=(a1-a0)*rm;P=[];N=[];U=[];A=[];T=[]
            for i in range(k):
                for j in range(n+1):
                    t=a0+(a1-a0)*j/n;c,z=math.cos(t),math.sin(t);P.append((cx+q[i][0]*c,cy+q[i][0]*z,q[i][1]));N.append((nn[i][0]*c,nn[i][0]*z,nn[i][1]));U.append((W*j/n,q[0][1]+L[i]));A.append((W*j/n*aos,L[i]*aos))
            for i in range(k-1):
                for j in range(n):a=i*(n+1)+j;b=a+n+1;T+=[a,a+1,b+1,a,b+1,b]
            s.add(P,np.array(N),U,A,s.chart(W*aos,L[-1]*aos),T,m)
    def wall(s,p0,p1,z0,z1,ops,m,uvo=0,back=False):
        """直墙，ops=[dict(k='rect|arch',c中心,w,z,h总高,d洞深,fill=None|材质|('pane',样式),rev=洞侧材质,rise)]"""
        p0,p1=np.asarray(p0,float),np.asarray(p1,float);L=np.linalg.norm(p1-p0);ux=np.r_[(p1-p0)/L,0];nn=np.array([ux[1],-ux[0],0]);H_=[]
        for i,o in enumerate(ops):
            c,w,z,h=o['c'],o['w'],o['z'],o['h'];ri=o.get('rise',w/2);r=[(c+a,z+b) for a,b in o['pts']] if o.get('k')=='poly' else [(c-w/2,z),(c+w/2,z),(c+w/2,z+h),(c-w/2,z+h)] if o.get('k','rect')=='rect' else arch(c,w,z,z+h-ri,ri);H_.append(r);d=o.get('d',.25);rm=o.get('rev',m);O=np.r_[p0,0]
            for j in range(len(r)):
                a,b=r[j],r[(j+1)%len(r)]
                if d>0 and not(j==0 and o.get('open')):A=lambda q,k:O+ux*q[0]+np.array([0,0,q[1]])-nn*k;s.quad(A(a,0),A(b,0),A(b,d),A(a,d),{**rm,'F':FW if rm['F'][2]==0 else rm['F']})
            f=o.get('fill')
            if f is not None:
                if isinstance(f,tuple):f=pane(w,z,h,f[1],i+uvo*.37+len(s.P)%89,uvo+c-w/2)
                s.plane(O-nn*d,ux,(0,0,1),r,[],f,(uvo,0))
        hs=[h for h,o in zip(H_,ops)];outer=[(0,z0),(L,z0),(L,z1),(0,z1)];g=Polygon(outer)
        for h in hs:g=g.difference(Polygon(h))
        for q in getattr(g,'geoms',[g]):
            if q.area>1e-4:s.plane((*p0,0),ux,(0,0,1),list(q.exterior.coords)[:-1],[list(r.coords)[:-1] for r in q.interiors],m,(uvo,0))
    def fwall(s,p0,p1,z0,z1,m,bay,style,fl,fh,zb,seed=1,uvo=0,margin=.8,n=None):
        """参数化立面墙（着色器画窗）"""
        L=math.dist(p0,p1);n=n if n is not None else max(0,int(round((L-2*margin)/bay)));bw=(L-2*margin)/n if n else 1
        s.quad((*p0,z0),(*p1,z0),(*p1,z1),(*p0,z1),{**m,'F':(uvo+margin,bw,n,zb),'G':(fl,fh,style,seed)} if n else m,[(uvo,z0),(uvo+L,z0),(uvo+L,z1),(uvo,z1)])
    def roof(s,ring,z,sl,m,dmax=99,step=1.2,holes=(),curve=None,top=None):
        """任意轮廓四坡顶：逐圈内缩。curve(d)->高 可做凹曲屋面；dmax 截平(曼萨尔)"""
        g=Polygon(ring,holes);d=0;f=curve or(lambda d:d*sl);rings=[]
        lim=dmax
        while d<lim-1e-6:
            e=min(d+step,lim);a=g.buffer(-d,join_style=2,mitre_limit=8) if d else g;b=g.buffer(-e,join_style=2,mitre_limit=8)
            if a.is_empty:break
            if b.is_empty or b.area<.02:
                lo,hi=d,e
                for _ in range(14):
                    mm=(lo+hi)/2
                    if g.buffer(-mm,join_style=2,mitre_limit=8).area>.03:lo=mm
                    else:hi=mm
                b=g.buffer(-lo,join_style=2,mitre_limit=8);e=lo
                if e<=d+1e-3:break
                lim=0
            S=a.difference(b)
            for q in getattr(S,'geoms',[S]):
                if q.geom_type!='Polygon' or q.area<1e-3:continue
                pts=np.array([c for r in[q.exterior,*q.interiors] for c in list(r.coords)[:-1]]);en=np.cumsum([len(r.coords)-1 for r in[q.exterior,*q.interiors]]).astype(np.uint32);t=earcut.triangulate_float64(pts,en).reshape(-1,3);from_b=np.array([a.boundary.distance(Point(p)) for p in pts]);zz=np.where(from_b<(e-d)*.5,f(d),f(e))
                for k in t:
                    P=np.c_[pts[k],z+zz[k]];n=np.cross(P[1]-P[0],P[2]-P[0]);l=np.linalg.norm(n)
                    if l<1e-7:continue
                    if n[2]<0:P=P[::-1];n=-n
                    n/=l
                    if n[2]>.999:continue
                    hz=np.array([-n[1],n[0],0]);hz/=np.linalg.norm(hz);upv=np.cross(n,hz);uv=np.c_[P@hz,P@upv];A=uv-uv.min(0);s.add(P,n,uv,A,s.chart(*A.max(0)),[0,1,2],m)
            d=e
        if dmax<99 and top is not None:
            b=g.buffer(-dmax,join_style=2,mitre_limit=8)
            for q in getattr(b,'geoms',[b]):
                if q.area>.05:s.slab(list(q.exterior.coords)[:-1],z+f(dmax),top,[list(r.coords)[:-1] for r in q.interiors])
    def gable(s,x0,x1,y0,y1,z,h,m,over=.35,axis='y',wallm=None,curve=0,seg=1,thick=.18,rake=None):
        """双坡顶；axis=屋脊方向。curve>0 屋面下凹(中式)"""
        P=(lambda u,v,w:(u,v,w)) if axis=='y' else (lambda u,v,w:(v,u,w));a0,a1,b0,b1=(x0,x1,y0,y1) if axis=='y' else(y0,y1,x0,x1);mid=(a0+a1)/2;hw=(a1-a0)/2;f=lambda t:h*(t-curve*4*t*(1-t)*.25);E=hw+over
        for sg in(-1,1):
            q=[(mid+sg*E*(1-i/seg),z+(f(i/seg)*(E/hw)-h*(E/hw-1))) for i in range(seg+1)]
            for i in range(seg):
                A,B=q[i],q[i+1];v0,v1=b0-over,b1+over;u0=math.dist(q[0],A);u1=u0+math.dist(A,B);f4=[P(A[0],v0,A[1]),P(A[0],v1,A[1]),P(B[0],v1,B[1]),P(B[0],v0,B[1])];uv=[(v0,u0),(v1,u0),(v1,u1),(v0,u1)]
                fl=(sg>0)!=(axis=='x')
                if not fl:f4=[f4[1],f4[0],f4[3],f4[2]];uv=[(-v1,u0),(-v0,u0),(-v0,u1),(-v1,u1)]
                s.quad(*f4,m,uv);dn=[(p[0],p[1],p[2]-thick) for p in f4];s.quad(dn[1],dn[0],dn[3],dn[2],rake or m)
                for e,(i0,i1) in enumerate(((0,3),(1,2))):
                    a,b=f4[i0],f4[i1];a_,b_=dn[i0],dn[i1];s.quad(*((a_,b_,b,a)[::1] if (e==0)==(True) else (b_,a_,a,b)),rake or m) if True else None
                if i==0:s.quad(dn[0],dn[1],f4[1],f4[0],rake or m)
        if wallm:
            for v,sg in((b0,-1),(b1,1)):
                pr=[(mid-hw,z)]+[(mid-hw+hw*i/seg,z+f(i/seg)-thick*.5) for i in range(1,seg+1)]+[(mid+hw-hw*i/seg,z+f(i/seg)-thick*.5) for i in range(seg-1,-1,-1)]
                if axis=='y':(s.plane((0,v,0),(1,0,0),(0,0,1),[(a,b) for a,b in pr][::-1],[],wallm) if sg<0 else s.plane((0,v,0),(-1,0,0),(0,0,1),[(-a,b) for a,b in pr],[],wallm))
                else:(s.plane((v,0,0),(0,-1,0),(0,0,1),[(-a,b) for a,b in pr],[],wallm) if sg<0 else s.plane((v,0,0),(0,1,0),(0,0,1),[(a,b) for a,b in pr][::-1],[],wallm))
    def text(s,txt,o,ux,uz,size,m,gap=1.1,vert=False,d=.02,font='yuji-boku'):
        """书法字，凸起 d。o=第一个字中心"""
        o,ux,uz=map(lambda v:np.asarray(v,float),(o,ux,uz));n=np.cross(ux,uz)
        for i,ch in enumerate(txt):
            c=o+(-uz if vert else ux)*size*gap*i
            for q in glyph(ch,font):
                f=lambda r:[(x*size,y*size) for x,y in list(r.coords)[:-1]];s.plane(c+n*d,ux,uz,f(q.exterior),[f(r) for r in q.interiors],m,aoscale=.3)
    def solid(s,pts):
        if s.X:c,q=math.cos(s.X[0]),math.sin(s.X[0]);pts=[(x*c-y*q+s.X[1],x*q+y*c+s.X[2]) for x,y in pts]
        s.col.append([list(map(float,s.world(*p))) for p in pts])
    def rect(s,x0,x1,y0,y1):s.solid([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])
    def world(s,x,y):c,q=math.cos(s.th),math.sin(s.th);return(s.o[0]+x*c-y*q,s.o[1]+x*q+y*c)
    def finish(s,samples=36,bake=True):
        import bpy
        P,N,U,A,L,T,F,G=map(np.concatenate,(s.P,s.N,s.U,s.A,s.L,s.T,s.F,s.G));I=np.concatenate(s.I);C=np.array(s.charts,float);R=s.res;pad=2
        def pack(k):
            W=np.maximum(2,np.ceil(C[:,0]*k))+pad*2;Hh=np.maximum(2,np.ceil(C[:,1]*k))+pad*2;rot=Hh>W;w=np.where(rot,Hh,W);h=np.where(rot,W,Hh)
            if (w*h).sum()>R*R or w.max()>R:return None
            wl,hl=w.tolist(),h.tolist();x=y=rh=0.;out=[None]*len(wl)
            for i in np.argsort(-h,kind='stable').tolist():
                a=wl[i];b=hl[i]
                if x+a>R:x=0.;y+=rh;rh=0.
                if y+b>R:return None
                out[i]=(x,y);x+=a
                if b>rh:rh=b
            return np.array(out),rot
        lo,hi=.2,90.
        for _ in range(12):
            m=(lo*hi)**.5
            if pack(m):lo=m
            else:hi=m
        r=pack(lo);assert r,(s.name,'AO 图放不下',len(C));out,rot=r;ci=A[:,2].astype(int);q=A[:,:2]*lo;q=np.where(rot[ci][:,None],q[:,::-1],q);sz=np.ceil(C[:,:2]*lo);uv2=(out[ci]+pad+.5+q*1.0)/R
        c,t=math.cos(s.th),math.sin(s.th);M=np.array([[c,-t,0],[t,c,0],[0,0,1]]);P=P@M.T+np.array([*s.o,0]);N=N@M.T
        bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(s.name);me.vertices.add(len(P));me.vertices.foreach_set('co',P.astype(np.float32).ravel());me.loops.add(len(I)*3);me.loops.foreach_set('vertex_index',I.ravel());me.polygons.add(len(I));me.polygons.foreach_set('loop_start',np.arange(len(I))*3);me.update(calc_edges=True)
        nn=N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9);me.normals_split_custom_set_from_vertices(nn.tolist())
        for n,d in(('UVMap',U),('UVAO',uv2)):l=me.uv_layers.new(name=n);l.data.foreach_set('uv',d[I.ravel()].astype(np.float32).ravel())
        for n,d,ty in(('_L',L,'FLOAT'),('_T',T,'FLOAT_VECTOR'),('_F',F,'FLOAT_COLOR'),('_G',G,'FLOAT_COLOR')):a=me.attributes.new(n,ty,'POINT');a.data.foreach_set({'FLOAT':'value','FLOAT_VECTOR':'vector'}.get(ty,'color'),d.astype(np.float32).ravel())
        ob=bpy.data.objects.new(s.name,me);bpy.context.scene.collection.objects.link(ob);os.makedirs('assets/hero',exist_ok=True)
        if bake:
            img=bpy.data.images.new('ao',R,R,float_buffer=False);img.colorspace_settings.name='Non-Color';mt=bpy.data.materials.new('m');mt.use_nodes=True;nt=mt.node_tree;tn=nt.nodes.new('ShaderNodeTexImage');tn.image=img;nt.nodes.active=tn;me.materials.append(mt);me.uv_layers.active=me.uv_layers['UVAO'];me.uv_layers['UVAO'].active_render=True
            b=P.min(0)-30;e=P.max(0)+30;gm=bpy.data.meshes.new('g');gm.from_pydata([(b[0],b[1],-.02),(e[0],b[1],-.02),(e[0],e[1],-.02),(b[0],e[1],-.02)],[],[(0,1,2,3)]);go=bpy.data.objects.new('g',gm);bpy.context.scene.collection.objects.link(go)
            sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=samples;sc.world=bpy.data.worlds.new('w');sc.world.light_settings.distance=3.5;sc.render.bake.margin=2;sc.render.bake.margin_type='EXTEND';sc.render.threads_mode='FIXED';sc.render.threads=int(os.environ.get('TH','4'));bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.bake(type='AO');a=np.empty(R*R*4,np.float32);img.pixels.foreach_get(a);a=a.reshape(R,R,4)[...,0]
            from PIL import Image;from scipy.ndimage import gaussian_filter;Image.fromarray((np.clip(a[::-1],0,1)*255).astype(np.uint8)).save(f'assets/hero/{s.name}.avif',quality=62,speed=5);me.materials.clear();bpy.data.objects.remove(go)
        me.uv_layers.active=me.uv_layers['UVMap'];me.uv_layers['UVMap'].active_render=True
        for o in bpy.data.objects:o.select_set(o==ob)
        os.makedirs('data/cache/glb',exist_ok=True);bpy.ops.export_scene.gltf(filepath=f'data/cache/glb/{s.name}.glb',use_selection=True,export_attributes=True,export_yup=True,export_materials='NONE',export_animations=False,export_skins=False,export_morph=False)
        json.dump({'name':s.name,'col':s.col},open(f'assets/hero/{s.name}.json','w'));print(s.name,'三角形',len(I),'图块',len(C),'AO %.1f px/m'%lo,os.path.getsize(f'data/cache/glb/{s.name}.glb')>>10,'KB',flush=True)
_g={}
def glyph(ch,font='yuji-boku'):
    if (ch,font) in _g:return _g[ch,font]
    from fontTools.ttLib import TTFont;from fontTools.pens.recordingPen import DecomposingRecordingPen
    if font not in _g:_g[font]=[TTFont(f,lazy=True) for f in sorted(glob.glob(f'data/cache/font/fontsource-{font}-*/package/files/*400-normal.woff2'))]
    for f in _g[font]:
        c=f.getBestCmap()
        if ord(ch) in c:break
    gs=f.getGlyphSet();p=DecomposingRecordingPen(gs);gs[c[ord(ch)]].draw(p);R=[];cur=[]
    for op,a in p.value:
        if op=='moveTo':cur=[a[0]]
        elif op=='lineTo':cur.append(a[0])
        elif op=='qCurveTo':
            a=list(a);pt=cur[-1]
            for i in range(len(a)-1):
                c1=a[i];e=a[i+1] if i==len(a)-2 else((a[i][0]+a[i+1][0])/2,(a[i][1]+a[i+1][1])/2)
                for t in(.33,.67,1):cur.append(((1-t)**2*pt[0]+2*t*(1-t)*c1[0]+t*t*e[0],(1-t)**2*pt[1]+2*t*(1-t)*c1[1]+t*t*e[1]))
                pt=e
        elif op=='curveTo':
            pt=cur[-1];b,c2,e=a
            for t in(.25,.5,.75,1):u=1-t;cur.append(tuple(u**3*pt[k]+3*u*u*t*b[k]+3*u*t*t*c2[k]+t**3*e[k] for k in(0,1)))
        elif op in('closePath','endPath') and len(cur)>2:R.append(cur)
    g=Polygon();up=f['head'].unitsPerEm
    for r in R:q=Polygon(r).buffer(0);g=g.symmetric_difference(q)
    from shapely.affinity import affine_transform;g=affine_transform(g,[1/up,0,0,1/up,-.5,-.38]).simplify(.004);r=[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>1e-5];_g[ch,font]=r;return r
