"""从 Wikimedia Commons 慢速下载参考照片到 refs/（自由许可，只用于对照，不打包）。可续跑。"""
import json,time,os,sys,urllib.request as U,urllib.parse as P,re
H={'User-Agent':'campus-model-reference/0.1'}
def get(u,b=False):
    for w in(0,20,45):
        time.sleep(w)
        try:
            r=U.urlopen(U.Request(u,headers=H),timeout=40).read();return r if b else json.loads(r)
        except Exception as e:err=e;print('  重试',str(e)[:60],flush=True)
    print('失败',u[:120],err,flush=True)
A='https://commons.wikimedia.org/w/api.php?'
def cat(c):
    r=get(A+P.urlencode(dict(action='query',format='json',generator='categorymembers',gcmtitle='Category:'+c,gcmtype='file|subcat',gcmlimit=200,prop='imageinfo',iiprop='url|size|extmetadata',iiextmetadatafilter='LicenseShortName|Artist',iiurlwidth=1280)))
    return list((r or {}).get('query',{}).get('pages',{}).values())
os.makedirs('refs/commons',exist_ok=True);idx=json.load(open('refs/commons/index.json')) if os.path.exists('refs/commons/index.json') else {}
seen=set();todo=['Tsinghua University'];files={}
while todo and len(seen)<30:
    c=todo.pop(0)
    if c in seen:continue
    seen.add(c);time.sleep(3)
    for p in cat(c):
        if p['ns']==14:
            t=p['title'].split(':',1)[1]
            if not re.search(r'people|alumni|faculty|logo|press|journal|hospital|Hsinchu|Taiwan|student|event',t,re.I):todo.append(t)
        elif 'imageinfo' in p:files[p['title'][5:]]=(c,p['imageinfo'][0])
    print(c,len(files),flush=True)
json.dump({k:dict(cat=c,page=i['descriptionurl'],url=i.get('thumburl'),w=i['width'],h=i['height'],lic=i['extmetadata'].get('LicenseShortName',{}).get('value')) for k,(c,i) in files.items()},open('refs/commons/all.json','w'),ensure_ascii=False,indent=1)
