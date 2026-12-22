"""data/campus.json → screenshots/阶段0/*.png 俯视图。用法：plot_map.py [全图|核心|高度|对照]"""
import json,sys,math,os,io,urllib.request
import matplotlib;matplotlib.use('Agg')
import matplotlib.pyplot as plt,matplotlib.patheffects as pe
from matplotlib.path import Path
from matplotlib.collections import PathCollection,LineCollection
import matplotlib.font_manager as fm
fm.fontManager.addfont('/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc');plt.rcParams['font.family']='WenQuanYi Zen Hei';plt.rcParams['axes.unicode_minus']=False
D=json.load(open('data/campus.json'));O='screenshots/阶段0/';os.makedirs(O,exist_ok=True)
def path(q):
    v,c=[],[]
    for r in [q['outer'],*q['holes']]:v+=r+[r[0]];c+=[1]+[2]*(len(r)-1)+[79]
    return Path(v,c)
halo=[pe.withStroke(linewidth=3,foreground='white')]
def base(ax,color=None,alpha=1):
    pc=lambda L,fc,z,**k:ax.add_collection(PathCollection([path(q) for q in L],facecolor=fc,transform=ax.transData,zorder=z,**{'edgecolor':'none',**k}))
    pc(D['boundary'],'#f4f1ea',0,edgecolor='#a33',linewidth=1.6);pc(D['green'],'#cfe3bd',1);pc(D['sport'],'#dcc9a8',2);pc(D['paved'],'#e4e0d8',2);pc(D['water'],'#8fbfe0',3)
    ax.add_collection(LineCollection([l['pts'] for l in D['waterlines']],colors='#8fbfe0',linewidths=3,zorder=3))
    for lo,hi,lw,c in((0,3.1,.6,'#b9b2a6'),(3.1,6.9,1.3,'#a9a296'),(6.9,99,2.4,'#8f887c')):
        ax.add_collection(LineCollection([r['pts'] for r in D['roads'] if lo<=r['w']<hi],colors=c,linewidths=lw,zorder=4))
    named={l['building'] for l in D['landmarks']}
    pc(D['buildings'],color or ['#c4533a' if b['id'] in named else '#8d99a6' for b in D['buildings']],5,edgecolor='#444',linewidth=.3)
def deco(ax,ext,step,bar):
    x0,x1,y0,y1=ext;ax.set_xlim(x0,x1);ax.set_ylim(y0,y1);ax.set_aspect('equal')
    ax.set_xticks(range(math.ceil(x0/step)*step,int(x1)+1,step));ax.set_yticks(range(math.ceil(y0/step)*step,int(y1)+1,step))
    ax.grid(color='#000',alpha=.10,lw=.5);ax.set_xlabel('东 →（米，二校门为 0）');ax.set_ylabel('北 ↑（米，二校门为 0）')
    ax.annotate('北',xy=(.965,.985),xytext=(.965,.93),textcoords='axes fraction',xycoords='axes fraction',ha='center',fontsize=18,arrowprops=dict(arrowstyle='-|>',lw=2.5,color='k'),zorder=20)
    bx,by=x0+(x1-x0)*.04,y0+(y1-y0)*.025;ax.plot([bx,bx+bar],[by,by],'k-',lw=5,zorder=20,solid_capstyle='butt');ax.text(bx+bar/2,by+(y1-y0)*.008,f'{bar} 米',ha='center',fontsize=13,path_effects=halo,zorder=20)
def label(ax,x,y,s,c='#7a1c0c',fs=12,dx=0,dy=0,dot=True):
    if dot:ax.plot(x,y,'o',color=c,ms=5,mec='w',zorder=11)
    ax.annotate(s,(x,y),xytext=(dx,dy or 8),textcoords='offset points',ha='center' if dx==0 else('left' if dx>0 else 'right'),fontsize=fs,color=c,path_effects=halo,zorder=12,arrowprops=dict(arrowstyle='-',color=c,lw=.8) if abs(dx)+abs(dy)>14 else None)
def save(f,n):f.savefig(O+n,dpi=110,bbox_inches='tight');plt.close(f);print(O+n)
def roadnames(ax,ext,fs):
    best={}
    for r in D['roads']:
        p=r['pts'];L=sum(math.dist(p[i],p[i+1]) for i in range(len(p)-1));m=p[len(p)//2]
        if r['name'] and ext[0]<m[0]<ext[1] and ext[2]<m[1]<ext[3] and L>best.get(r['name'],(0,))[0]:best[r['name']]=(L,r)
    for n,(L,r) in best.items():
        p=r['pts'];k=max(range(len(p)-1),key=lambda i:math.dist(p[i],p[i+1]));a,b=p[k],p[k+1];an=math.degrees(math.atan2(b[1]-a[1],b[0]-a[0]));an=(an+90)%180-90
        ax.text((a[0]+b[0])/2,(a[1]+b[1])/2,n,rotation=an,fontsize=fs,color='#2d5a8a',ha='center',va='center',path_effects=halo,zorder=10,clip_on=True)
FULL=(-860,1160,-1000,1440);CORE=(-480,260,-70,560)
OFF={'二校门':(0,-20),'日晷':(26,-6),'大草坪':(-30,-4),'科学馆':(-26,8),'同方部':(26,20),'清华学堂':(26,-8),'闻亭':(-24,6),'图书馆逸夫馆':(-26,-8),'图书馆老馆':(26,8),'图书馆李文正馆':(-20,18),'水木清华池':(-24,16),'工字厅':(-20,-18),'古月堂':(-22,-16),'近春园（荷塘岛）':(0,-22),'主楼':(0,10),'新清华学堂':(0,-22),'第六教学楼':(20,16)}
def full():
    f,ax=plt.subplots(figsize=(17,20));base(ax);deco(ax,FULL,200,200);roadnames(ax,FULL,8.5)
    for l in D['landmarks']:label(ax,l['x'],l['y'],l['name'],dx=OFF.get(l['name'],(0,0))[0],dy=OFF.get(l['name'],(0,0))[1])
    seen=set()
    for g in D['gates']:
        if g['name'] in seen:continue
        seen.add(g['name'])
        if '停车' not in g['name'] and '通道' not in g['name']:label(ax,g['x'],g['y'],g['name'],'#1d6b3a',11)
    ax.set_title(f"清华大学校园俯视图（全图）  数据 © OpenStreetMap 贡献者，{D['osm_timestamp'][:10]}",fontsize=16);save(f,'01_全校园俯视图.png')
def core():
    OFF.update({'二校门':(30,-46),'工字厅':(-70,40),'同方部':(-8,52),'科学馆':(-60,-70),'图书馆逸夫馆':(-26,-30),'古月堂':(-30,-30)})
    f,ax=plt.subplots(figsize=(18,16));base(ax);deco(ax,CORE,50,50);roadnames(ax,CORE,10)
    names={l['building'] for l in D['landmarks']}|{b['id'] for b in D['buildings'] if b['name'] in('动振小楼','文西楼（新闻与传播学院）','西阶梯教室')}
    for l in D['landmarks']:
        if CORE[0]<l['x']<CORE[1] and CORE[2]<l['y']<CORE[3]:label(ax,l['x'],l['y'],f"{l['name']}\n(东{l['x']:.0f}, 北{l['y']:.0f})",fs=13,dx=OFF.get(l['name'],(0,0))[0],dy=OFF.get(l['name'],(0,0))[1])
    for b in D['buildings']:
        if b['name'] and b['id'] not in names:
            x=sum(p[0] for p in b['outer'])/len(b['outer']);y=sum(p[1] for p in b['outer'])/len(b['outer'])
            if CORE[0]<x<CORE[1] and CORE[2]<y<CORE[3]:label(ax,x,y,b['name'][:10],'#333',8.5,dy=-3,dot=False)
    ax.set_title('核心区放大：二校门 — 大草坪 — 大礼堂 — 图书馆 — 荷塘',fontsize=16);save(f,'02_核心区俯视图.png')
def heights():
    f,ax=plt.subplots(figsize=(17,20));cm=plt.get_cmap('YlOrRd');base(ax,[cm(min(b['h'],45)/45) for b in D['buildings']]);deco(ax,FULL,200,200)
    src=[b for b in D['buildings'] if b['hsrc']!='estimated'];ax.add_collection(PathCollection([path(b) for b in src],facecolor='none',edgecolor='#0047ab',linewidth=1.6,transform=ax.transData,zorder=6))
    c=f.colorbar(plt.cm.ScalarMappable(plt.Normalize(0,45),cm),ax=ax,shrink=.5,pad=.01);c.set_label('楼高（米）',fontsize=13)
    n=sum(b['hsrc']=='estimated' for b in D['buildings']);ax.set_title(f'楼高核对图：蓝色粗边 = OSM 有层数（{len(src)} 栋），其余 {n} 栋为估算',fontsize=16);save(f,'03_楼高来源图.png')
def compare():
    """与 OSM 官方渲染瓦片（网络墨卡托，独立投影）叠加，检查镜像/偏移"""
    from PIL import Image
    from concurrent.futures import ThreadPoolExecutor
    z=16;n=2**z;o=D['origin'];C='data/cache/tiles/';os.makedirs(C,exist_ok=True)
    ll=lambda x,y:(o['lon']+x/o['m_per_deg_lon'],o['lat']+y/o['m_per_deg_lat'])
    def t(x,y):
        lo,la=ll(x,y);la=math.radians(la);return((lo+180)/360*n,(1-math.asinh(math.tan(la))/math.pi)/2*n)
    (ax0,ay0),(ax1,ay1)=t(FULL[0],FULL[3]),t(FULL[1],FULL[2]);X=range(int(ax0),int(ax1)+1);Y=range(int(ay0),int(ay1)+1)
    def get(k):
        p=C+f'{z}_{k[0]}_{k[1]}.png'
        if not os.path.exists(p):open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(f'https://tile.openstreetmap.org/{z}/{k[0]}/{k[1]}.png',headers={'User-Agent':'campus-map-check/0.1'}),timeout=20).read())
        return k,Image.open(p).convert('RGB')
    im=Image.new('RGB',(256*len(X),256*len(Y)))
    for (i,j),g in ThreadPoolExecutor(2).map(get,[(i,j) for i in X for j in Y]):im.paste(g,((i-X[0])*256,(j-Y[0])*256))
    f,axs=plt.subplots(1,2,figsize=(24,14.5));tp=lambda p:[((a-X[0])*256,(b-Y[0])*256) for a,b in (t(*q) for q in p)]
    for k,ax in enumerate(axs):
        ax.imshow(im)
        if k:
            ax.add_collection(LineCollection([tp(b['outer']+[b['outer'][0]]) for b in D['buildings']],colors='#d0006f',linewidths=.9));ax.add_collection(LineCollection([tp(b['outer']+[b['outer'][0]]) for b in D['boundary']],colors='red',linewidths=2))
        a,b=tp([(FULL[0],FULL[3]),(FULL[1],FULL[2])]);ax.set_xlim(a[0],b[0]);ax.set_ylim(b[1],a[1]);ax.axis('off');ax.set_title(['OSM 官方底图','叠加本项目坐标（粉线=楼，红线=校界）'][k],fontsize=16)
    save(f,'04_与OSM官方底图对照.png')
for k in sys.argv[1:]:{'全图':full,'核心':core,'高度':heights,'对照':compare}[k]()
