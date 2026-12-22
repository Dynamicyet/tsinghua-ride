"""data/osm/campus_raw.json → data/campus.json（米制坐标）+ data/estimated.json（所有估算项）
坐标：原点=二校门中心；x=东(米)，y=北(米)，高度=米。放进 three.js 时用 (x, 高度, -y)。"""
import json,math,re
from collections import Counter,defaultdict
from shapely.geometry import Polygon,LineString,Point,MultiPolygon
from shapely.ops import polygonize,unary_union
from shapely.prepared import prep
raw=json.load(open('data/osm/campus_raw.json'))
M={}
for e in raw['elements']:           # 同一要素会输出两次（一次带标签），合并
    k=(e['type'],e['id']);M[k]={**M.get(k,{}),**e}
Nd={i:e for (t,i),e in M.items() if t=='node'};W={i:e for (t,i),e in M.items() if t=='way'};R={i:e for (t,i),e in M.items() if t=='relation'}
BOUNDARY=7469216;GATE=993282841
_g=Polygon([(Nd[i]['lon'],Nd[i]['lat']) for i in W[GATE]['nodes']]).centroid
LON0,LAT0=_g.x,_g.y
# WGS84 椭球在原点处每度的米数（2.5 km 范围内误差 < 0.5 m）
a,e2=6378137.0,0.00669437999014;s=math.sin(math.radians(LAT0));w=1-e2*s*s
KX=math.radians(1)*a/math.sqrt(w)*math.cos(math.radians(LAT0));KY=math.radians(1)*a*(1-e2)/w**1.5
def proj(lon,lat):return((lon-LON0)*KX,(lat-LAT0)*KY)
XY={i:proj(n['lon'],n['lat']) for i,n in Nd.items()}
pts=lambda way:[XY[i] for i in way['nodes'] if i in XY]
def rel_poly(r):
    def rings(role):
        ls=[LineString(pts(W[m['ref']])) for m in r['members'] if m['type']=='way' and m['ref'] in W and (m['role'] or 'outer')==role and len(W[m['ref']]['nodes'])>1]
        return unary_union(list(polygonize(unary_union(ls)))) if ls else Polygon()
    return rings('outer').difference(rings('inner'))
def way_poly(x):
    if len(x['nodes'])<4 or x['nodes'][0]!=x['nodes'][-1]:return None
    p=Polygon(pts(x));return p if p.is_valid else p.buffer(0)
CAMPUS=rel_poly(R[BOUNDARY]);PC=prep(CAMPUS);EDGE=CAMPUS.buffer(12)
polys=lambda g:[q for q in getattr(g,'geoms',[g]) if q.geom_type=='Polygon' and q.area>.5]
r2=lambda cs:[[round(x,2),round(y,2)] for x,y in cs]
ring=lambda q:{'outer':r2(q.exterior.coords[:-1]),'holes':[r2(h.coords[:-1]) for h in q.interiors]}
num=lambda v:float(m.group()) if v and (m:=re.match(r'\s*\d+(\.\d+)?',str(v))) else None
def feats(test):
    member=set()
    for r in R.values():
        t=r.get('tags',{})
        if t.get('type')=='multipolygon' and test(t):
            member|={m['ref'] for m in r['members'] if m['type']=='way'}
            yield f"r{r['id']}",t,rel_poly(r)
    for x in W.values():
        t=x.get('tags',{})
        if test(t) and (p:=way_poly(x)) is not None and x['id'] not in member:yield f"w{x['id']}",t,p
est={'说明':'下列数值不是 OSM 实测值。floor_height=每层层高假设；buildings 逐栋列出估算高度和依据；road_width 为按道路等级的假设宽度。',
 'floor_height':{'residential':2.9,'dormitory':3.2,'other':3.9},'road_width':{},'buildings':[]}
# ---- 建筑 ----
def height(i,t,area):
    b=t['building'];name=t.get('name','')
    fh=2.9 if b in('residential','apartments','house') or re.search(r'公寓|南\d|西\d|东\d+楼|西南\d|西北\d|[中高]\d楼',name) else 3.2 if b=='dormitory' or '宿舍' in name else 3.9
    if h:=num(t.get('height')):return h,'osm_height',None
    if l:=num(t.get('building:levels')):return round(l*fh+.8,1),'osm_levels',f'OSM {l:g} 层 × 假设层高 {fh} m + 0.8 m 女儿墙'
    if b in('bungalow','service','greenhouse','shed','garage','garages','kiosk','roof','hut','toilets','guardhouse'):l,why=1,f'building={b}，按 1 层'
    elif b=='dormitory' or '宿舍' in name:l,why=6,'宿舍，按 6 层'
    elif fh==2.9:l,why=(5,'住宅，按 5 层') if area>220 else (2,'小型住宅，按 2 层')
    elif area<60:l,why=1,'占地 <60 ㎡，按 1 层'
    elif area<300:l,why=2,'占地 60–300 ㎡，按 2 层'
    elif re.search(r'餐厅|食堂|体育|球馆|游泳|射击|库|商店|超市',name):l,why=3,'餐饮/体育/仓储，按 3 层'
    else:l,why=4,'教学科研或未注明类型，按 4 层'
    return round(l*fh+.8,1),'estimated',f'{why} × {fh} m + 0.8 m'
B=[];skip=Counter()
for i,t,g in feats(lambda t:'building' in t and t['building']!='no'):
    if g.is_empty or not PC.contains(g.representative_point()):continue
    if t.get('location')=='underground' or (num(t.get('layer')) is None and str(t.get('layer','')).startswith('-')):skip['地下']+=1;continue
    if t['building'] in('construction','demolished'):skip['施工/拆除']+=1;continue
    h,src,why=height(i,t,g.area)
    for k,q in enumerate(polys(g)):
        B.append({'id':i if k==0 else f'{i}_{k}','name':t.get('name',''),'kind':t['building'],'h':h,'hsrc':src,**({'min_h':num(t['min_height'])} if num(t.get('min_height')) else {}),**({'roof':t['roof:shape']} if 'roof:shape' in t else {}),**ring(q)})
    if why:est['buildings'].append({'id':i,'name':t.get('name',''),'h':h,'依据':why})
# ---- 道路 ----
RW={'primary':14,'secondary':12,'tertiary':9,'unclassified':7,'residential':7,'living_street':6,'service':4.5,'pedestrian':5,'cycleway':3,'track':3,'footway':2,'path':1.5,'steps':2}
roads=[];wsrc=Counter();node_use=defaultdict(set)
for x in W.values():
    t=x.get('tags',{});c=t.get('highway','').replace('_link','')
    if c not in RW or len(x['nodes'])<2 or t.get('area')=='yes':continue
    if t.get('tunnel') in('yes','building_passage') and str(t.get('layer','0')).startswith('-'):continue
    ln=LineString(pts(x))
    if not ln.intersects(EDGE):continue
    wd=num(t.get('width'));wsrc['osm' if wd else 'estimated']+=1
    for q in getattr(c2:=ln.intersection(EDGE),'geoms',[c2]):
        if q.geom_type=='LineString' and q.length>.5:
            roads.append({'id':f"w{x['id']}",'name':t.get('name',''),'cls':c,'w':wd or RW[c],'wsrc':'osm' if wd else 'estimated','surface':t.get('surface',''),'bridge':t.get('bridge','no')!='no','pts':r2(q.coords)})
            for n in x['nodes']:
                if n in XY:node_use[n].add(x['id'])
est['road_width']={'每级默认宽度(米)':RW,'使用默认宽度的路段数':wsrc['estimated'],'有OSM宽度的路段数':wsrc['osm']}
# ---- 面状要素 ----
def areas(test,key):
    o=[]
    for i,t,g in feats(test):
        for q in polys(g.intersection(CAMPUS)):o.append({'id':i,'name':t.get('name',''),'kind':key(t),**ring(q)})
    return o
water=areas(lambda t:t.get('natural')=='water' or t.get('waterway')=='riverbank',lambda t:t.get('water','water'))
green=areas(lambda t:t.get('landuse') in('grass','forest','meadow','orchard') or t.get('natural') in('wood','scrub','grassland') or t.get('leisure') in('garden','park'),lambda t:t.get('landuse') or t.get('natural') or t.get('leisure'))
sport=areas(lambda t:t.get('leisure') in('pitch','track','playground'),lambda t:t.get('sport',t['leisure']))
paved=areas(lambda t:t.get('amenity') in('parking','bicycle_parking') or (t.get('highway') in('pedestrian','footway') and t.get('area')=='yes') or t.get('place')=='square',lambda t:t.get('amenity') or 'plaza')
def lines(test,key):
    o=[]
    for x in W.values():
        t=x.get('tags',{})
        if test(t) and len(x['nodes'])>1:
            c2=LineString(pts(x)).intersection(CAMPUS)
            o+=[{'id':f"w{x['id']}",'name':t.get('name',''),'kind':key(t),'pts':r2(q.coords)} for q in getattr(c2,'geoms',[c2]) if q.geom_type=='LineString' and q.length>.5]
    return o
wlines=lines(lambda t:t.get('waterway') in('river','canal','stream','ditch','drain') and t.get('tunnel') in(None,'no'),lambda t:t['waterway'])
trows=lines(lambda t:t.get('natural')=='tree_row',lambda t:t.get('species',t.get('genus','')))
walls=lines(lambda t:t.get('barrier') in('wall','fence','hedge'),lambda t:t['barrier'])
trees=[[round(v,2) for v in XY[i]] for i,n in Nd.items() if n.get('tags',{}).get('natural')=='tree' and PC.contains(Point(XY[i]))]
gates=[{'name':n['tags']['name'],'x':round(XY[i][0],1),'y':round(XY[i][1],1)} for i,n in Nd.items() if n.get('tags',{}).get('barrier') in('gate','lift_gate','border_control','entrance') and n['tags'].get('name') and CAMPUS.boundary.distance(Point(XY[i]))<25]
# ---- 地标 ----
LM=[('二校门','w993282841'),('大草坪','w80716156'),('日晷','n12369323670'),('大礼堂','w33457842'),('清华学堂','w83805067'),('科学馆','w79701310'),('同方部','w226633636'),('图书馆老馆','w852646109'),('图书馆逸夫馆','w80319114'),('图书馆李文正馆','w852646108'),('工字厅','w659826161'),('古月堂','w856849934'),('水木清华池','w659826163'),('近春园（荷塘岛）','w84273822'),('主楼','w79699845'),('新清华学堂','w158112141'),('艺术博物馆','w451335313'),('综合体育馆','w83799756'),('西体育馆','w226623363'),('第六教学楼','w79701106'),('闻亭','?'),('紫荆学生公寓区','w1382339978')]
lms=[]
for n,i in LM:
    if i=='?':
        c=[k for k,v in M.items() if n in v.get('tags',{}).get('name','')];i=(c[0][0][0]+str(c[0][1])) if c else None
        if not i:print('未找到地标',n);continue
    if i[0]=='n':p=Point(XY[int(i[1:])])
    else:p=way_poly(W[int(i[1:])]).centroid
    bid=next((b['id'] for b in B if b['name']=={'图书馆老馆':'老馆','图书馆逸夫馆':'逸夫馆'}.get(n,'-')),i)
    lms.append({'name':n,'osm':i,'building':bid,'osm_name':(Nd if i[0]=='n' else W)[int(i[1:])].get('tags',{}).get('name',''),'x':round(p.x,1),'y':round(p.y,1)})
out={'origin':{'lon':LON0,'lat':LAT0,'m_per_deg_lon':KX,'m_per_deg_lat':KY},'osm_timestamp':raw['osm3s']['timestamp_osm_base'],'axes':'x=东 y=北 单位=米；three.js 用 (x,h,-y)',
 'boundary':[ring(q) for q in polys(CAMPUS)],'buildings':B,'roads':roads,'water':water,'waterlines':wlines,'green':green,'sport':sport,'paved':paved,'tree_rows':trows,'trees':trees,'walls':walls,'gates':gates,'landmarks':lms}
json.dump(out,open('data/campus.json','w'),ensure_ascii=False,separators=(',',':'));json.dump(est,open('data/estimated.json','w'),ensure_ascii=False,indent=1)
# ---- 检查 ----
print({k:len(v) for k,v in out.items() if isinstance(v,list)});print('高度来源',Counter(b['hsrc'] for b in B),'道路宽度',wsrc,'跳过',skip)
par={}
def f(u):
    while par.setdefault(u,u)!=u:par[u]=par[par[u]];u=par[u]
    return u
for ws in node_use.values():
    ws=list(ws)
    for v in ws[1:]:par[f(ws[0])]=f(v)
L=Counter()
for r in roads:L[f(int(r['id'][1:]))]+=LineString(r['pts']).length
print('道路总长 %.1f km，最大连通部分 %.1f%%'%(sum(L.values())/1000,100*max(L.values())/sum(L.values())))
print('水面 %d ㎡'%unary_union([Polygon(q['outer'],q['holes']).buffer(0) for q in water]).area,'水名',[w['name'] for w in water]);print('校门',[(g['name'],g['x'],g['y']) for g in gates])
for l in lms:print(l)
