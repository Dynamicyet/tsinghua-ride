"""在 Wikimedia Commons 查找重点建筑的参考照片（只列清单，不下载）。结果写入 logs/commons.json"""
import json,time,urllib.request as U,urllib.parse as P
from concurrent.futures import ThreadPoolExecutor as T
Q=['Tsinghua Old Gate','清华大学二校门','Tsinghua University Auditorium','清华大学大礼堂','清华学堂','Tsinghua Xuetang','Tsinghua sundial','清华大学日晷','清华大学科学馆','清华大学图书馆','Tsinghua University library','工字厅 清华','水木清华','近春园','清华大学主楼','同方部','新清华学堂']
def f(q):
  time.sleep(6)
  u='https://commons.wikimedia.org/w/api.php?'+P.urlencode(dict(action='query',format='json',generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=15,prop='imageinfo',iiprop='url|size|extmetadata',iiurlwidth=1280))
  try:r=json.load(U.urlopen(U.Request(u,headers={'User-Agent':'campus-model-reference/0.1'}),timeout=25))
  except Exception as e:return q,str(e)
  o=[]
  for p in r.get('query',{}).get('pages',{}).values():
    i=p['imageinfo'][0];m=i['extmetadata'];o.append(dict(title=p['title'],lic=m.get('LicenseShortName',{}).get('value'),w=i['width'],h=i['height'],url=i.get('thumburl'),page=i['descriptionurl'],date=m.get('DateTimeOriginal',{}).get('value','')[:20]))
  return q,o
R=dict(T(1).map(f,Q));json.dump(R,open('logs/commons.json','w'),ensure_ascii=False,indent=1)
for q,o in R.items():
  print('##',q,o if isinstance(o,str) else len(o))
  if not isinstance(o,str):
    for x in o:print('  ',x['title'][5:80],'|',x['lic'],x['w'],x['h'])
