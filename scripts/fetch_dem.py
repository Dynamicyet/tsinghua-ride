"""真实高程 → data/terrain_dem.npy（12 m 网格的估计地面海拔，米）。来源 Copernicus DEM GLO-30（含树冠和屋顶的表面高程）：取约 200 m 邻域的低分位再平滑，近似地面"""
import os,json,numpy as np,urllib.request as U,tifffile
from scipy.ndimage import map_coordinates,gaussian_filter,percentile_filter
R='data/cache/dem/';os.makedirs(R,exist_ok=True);A=[]
for n in('N40','N39'):
    k=f'Copernicus_DSM_COG_10_{n}_00_E116_00_DEM';f=R+k+'.tif'
    if not os.path.exists(f):open(f,'wb').write(U.urlopen(f'https://copernicus-dem-30m.s3.amazonaws.com/{k}/{k}.tif',timeout=170).read())
    A.append(tifffile.imread(f))
A=np.concatenate(A,0);D=json.load(open('data/campus.json'))['origin'];pad=20
X,Y=np.meshgrid(-800+12.*np.arange(-pad,161+pad),-960+12.*np.arange(-pad,201+pad));lon=D['lon']+X/D['m_per_deg_lon'];lat=D['lat']+Y/D['m_per_deg_lat']
Z=map_coordinates(A,[(41-lat)*3600,(lon-116)*3600],order=1);g=gaussian_filter(percentile_filter(Z,12,size=(17,17)),5.5)[pad:-pad,pad:-pad]
np.save('data/terrain_dem.npy',g.astype(np.float32));print(g.shape,'海拔',g.min().round(1),'~',g.max().round(1))
