"""下载 CC0 素材原件到 data/cache/raw（不提交）。清单见 LIST；已有的跳过。用法：fetch_assets.py [名字...]"""
import json,os,sys,io,zipfile,urllib.request as U
from concurrent.futures import ThreadPoolExecutor as T
R='data/cache/raw/';H={'User-Agent':'cc0-asset-fetch/0.1'}
def get(u):
    for k in range(3):
        try:return U.urlopen(U.Request(u,headers=H),timeout=60).read()
        except Exception as e:x=e
    raise x
def ph(n):   # Poly Haven 贴图 1K：颜色/法线/ARM
    d=R+n;os.makedirs(d,exist_ok=True)
    if os.path.exists(d+'/info.json'):return n+' 已有'
    f=json.loads(get('https://api.polyhaven.com/files/'+n));i=json.loads(get('https://api.polyhaven.com/info/'+n))
    for k,o in(('Diffuse','diff'),('nor_gl','nor'),('arm','arm'),('Rough','rough')):
        if k in f and not(k=='Rough' and 'arm' in f):
            a=f[k]['1k'];a=a.get('jpg') or a.get('png');open(f'{d}/{o}.img','wb').write(get(a['url']))
    json.dump({'dim':i.get('dimensions'),'authors':i.get('authors')},open(d+'/info.json','w'));return f"{n} {i.get('dimensions')}"
def hdr(n,res='4k'):
    p=R+n+'.hdr'
    if os.path.exists(p):return n+' 已有'
    b=get(json.loads(get('https://api.polyhaven.com/files/'+n))['hdri'][res]['hdr']['url']);open(p,'wb').write(b);return f'{n} {len(b)>>20}MB'
def acg(n):
    d=R+n
    if os.path.isdir(d):return n+' 已有'
    z=zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={n}_1K-JPG.zip')));os.makedirs(d)
    for m in z.namelist():
        if m.lower().endswith(('.jpg','.png')):open(d+'/'+os.path.basename(m).split('_')[-1].lower(),'wb').write(z.read(m))
    return n
LIST=json.load(open('scripts/assets.json'))
def job(a):
    k,n=a
    try:return {'ph':ph,'hdr':hdr,'acg':acg}[k](n)
    except Exception as e:return f'失败 {n} {e}'
if __name__=='__main__':
    J=[(k,n) for k in LIST for n in LIST[k] if not sys.argv[1:] or n in sys.argv[1:]]
    for r in T(8).map(job,J):print(r,flush=True)
