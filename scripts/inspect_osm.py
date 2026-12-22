"""快速查看 OSM 原始数据的内容（只读）。"""
import json,collections as C
d=json.load(open('data/osm/campus_raw.json'));print({k:v for k,v in d.items() if k!='elements'})
e=d['elements'];print(C.Counter(x['type'] for x in e))
t=[x for x in e if x.get('tags')]
for k in('building','highway','water','waterway','landuse','leisure','natural','barrier','amenity'):print(k,C.Counter(x['tags'][k] for x in t if k in x['tags'] and x['type']!='node').most_common(12))
b=[x for x in t if 'building' in x['tags']]
print('bld',len(b),*[(k,sum(k in x['tags'] for x in b)) for k in('building:levels','height','name')])
KW=('清华大学','二校门','大礼堂','清华学堂','科学馆','同方部','图书馆','工字厅','水木清华','近春园','荷塘','主楼','紫荆','日晷','草坪','校河','万泉河','西门','东门','南门','北门')
for x in t:
  g=x['tags'];n=g.get('name','')
  if len(n)<16 and any(k in n for k in KW) and 'public_transport' not in g:
    print(x['type'],x['id'],n,(x.get('lat'),x.get('lon')) if x['type']=='node' else '',{k:v for k,v in g.items() if k in('building','amenity','leisure','natural','height','building:levels','highway','type','landuse','waterway','barrier','tourism','historic')})
