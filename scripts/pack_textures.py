"""data/cache/raw 的 CC0 材质 → assets/tex/*.avif。每层两张：颜色(sRGB)、NRM(R=法线x G=法线y B=粗糙度)。层号即 src/materials.ts 里的编号。"""
import os,sys,json,numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
R='data/cache/raw/';O='assets/tex/';os.makedirs(O,exist_ok=True);N=1024
def im(p,mode='RGB'):return np.asarray(Image.open(p).convert(mode).resize((N,N),Image.LANCZOS),np.float32)/255
def src(n):
    d=R+n+'/'
    if os.path.exists(d+'diff.img'):
        c=im(d+'diff.img');nr=im(d+'nor.img');a=im(d+'arm.img') if os.path.exists(d+'arm.img') else None
        return c,nr,(a[...,1] if a is not None else im(d+'rough.img','L')),(a[...,0] if a is not None else np.ones((N,N)))
    c=im(d+'color.jpg');nr=im(d+'normalgl.jpg');ao=im(d+'ambientocclusion.jpg','L') if os.path.exists(d+'ambientocclusion.jpg') else np.ones((N,N))
    return c,nr,im(d+'roughness.jpg','L'),ao
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4);srgb=lambda l:np.where(l<=.0031308,l*12.92,1.055*np.clip(l,1e-9,None)**(1/2.4)-.055)
def grade(c,target,sat=1,con=1):
    """线性空间里把平均色调整到 target（sRGB 0-255），保留纹理起伏；sat/con 控制色差与对比"""
    l=lin(c);y=(l*[.2126,.7152,.0722]).sum(-1,keepdims=True);l=y+(l-y)*sat;m=l.reshape(-1,3).mean(0);t=lin(np.array(target)/255.)
    g=np.clip(l/np.clip(m,1e-4,None),0.02,6)**con;g/=g.reshape(-1,3).mean(0);return srgb(np.clip(g*t,0,1))
# 名称: (来源, 目标平均色或 None, 饱和, 对比, 粗糙度偏移, 法线强度)
L=[('brick_red','red_brick',(136,82,66),.8,1,0,1),('brick_grey','red_brick',(104,106,110),.12,.75,0,.9),('brick_modern','brick_wall_09',(158,98,78),.9,1,0,1),
('stone','marble_01',(198,192,182),.35,.55,.1,.6),('plaster','white_plaster_02',(214,209,200),.5,.6,.05,.7),('concrete','concrete_wall_008',(168,165,158),.6,1,0,1),
('roof_grey','grey_roof_01',(104,97,90),.4,.8,0,1),('roof_red','clay_roof_tiles_03',(150,72,52),.8,.8,0,1),('roof_tube','grey_roof_tiles',(98,99,100),.12,.75,0,1.2),
('asphalt','asphalt_04',(92,91,90),.4,1.1,0,1.4),('paver','concrete_pavers_02',(142,137,130),.25,.9,0,1),('granite','granite_tile_03',(162,148,142),.6,.8,-.05,.8),
('paver_red','brick_pavement_02',(136,96,84),.5,1,0,1),('grass','Grass004',(92,104,48),.9,.9,0,1.2),('leaves_gold','ScatteredLeaves008',(196,150,44),.9,.95,0,1.2),
('leaves_mix','leaves_forest_ground',(128,98,62),.85,.9,0,1.2),('bark','bark_brown_02',(98,88,78),.3,.9,0,1.3),('snow','snow_02',(226,230,236),.4,.35,0,.8),
('rubber','clean_asphalt',(150,74,62),0,1,.05,1),('slab','large_grey_tiles',(150,147,141),.4,.8,0,1),('soil','withered_grass',(112,100,72),.8,1.1,.1,1),('blank','clean_asphalt',(236,236,236),0,.25,-.1,.35)]
def job(k):
    i,(n,s,t,sat,con,ro,ns)=k;c,nr,r,ao=src(s);c=srgb(np.clip(lin(c)*(.45+.55*ao[...,None]),0,1))
    if t:c=grade(c,t,sat,con)
    xy=(nr[...,:2]*2-1)*ns;q=np.clip(np.concatenate([xy*.5+.5,np.clip(r+ro,.05,1)[...,None]],-1),0,1)
    A=O+f'{i:02d}_{n}'
    Image.fromarray((c*255+.5).astype(np.uint8)).save(A+'_c.avif',quality=58,subsampling='4:2:0',speed=5)
    Image.fromarray((q*255+.5).astype(np.uint8)).save(A+'_n.avif',quality=52,subsampling='4:4:4',speed=5)
    return n,os.path.getsize(A+'_c.avif')>>10,os.path.getsize(A+'_n.avif')>>10
if __name__=='__main__':
    t=0
    with ProcessPoolExecutor(3) as ex:
        for r in ex.map(job,enumerate(L)):t+=r[1]+r[2];print(*r,flush=True)
    print('合计 KB',t)
