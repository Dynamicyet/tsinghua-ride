"""清华官网文章的配图和正文 → data/cache/thu（有版权，只在本机对照用，不提交）"""
import re,os,sys,html,urllib.request as U,urllib.parse as P
from concurrent.futures import ThreadPoolExecutor as T
H={'User-Agent':'Mozilla/5.0 (compatible; reference-reader/0.1)'};O='data/cache/thu/'
def g(u):
    try:return U.urlopen(U.Request(u,headers=H),timeout=25).read()
    except Exception as e:print('失败',u,e);return b''
def page(u):
    k=re.sub(r'\W+','_',u.split('//')[1])[-40:];s=g(u).decode('utf8','ignore')
    t=html.unescape(re.sub(r'<[^>]+>','',re.sub(r'(?s)<(script|style).*?</\1>','',s)));t=re.sub(r'\s*\n\s*','\n',t);open(O+k+'.txt','w').write(u+'\n'+t)
    n=0
    for i,m in enumerate(dict.fromkeys(re.findall(r'(?:src|orisrc|vurl)="([^"]+\.(?:jpe?g|png))',s,re.I))):
        b=g(P.urljoin(u,m))
        if len(b)>25000:open(f'{O}{k}_{i}.jpg','wb').write(b);n+=1
    return u,len(t),n
for r in T(4).map(page,sys.argv[1:]):print(r)
