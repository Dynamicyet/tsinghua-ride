// 全校园光照探针：每个探针向四周发射光线，记录天空可见度(SH L1) 和 建筑/地面/树冠的一次反弹光(L0 RGB + 主方向)
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <pthread.h>
typedef struct{int W,H,nx,ny,nz,rays;float cell;const float*hf,*cb,*ct,*cd;const unsigned char*alb,*wall;float sun[3],Es[3],Lz[3],Lh[3],leaf[3];const float*hz;float*vis,*bL,*bD;float*sh,*st;int next;}G;
static G g;static float (*dirs)[3];static pthread_mutex_t mu=PTHREAD_MUTEX_INITIALIZER;
static inline int in(int x,int y){return x>=0&&y>=0&&x<g.W&&y<g.H;}
static void sky(const float*d,float*o){float t=powf(fmaxf(d[2],0),.45f);for(int i=0;i<3;i++)o[i]=g.Lh[i]+(g.Lz[i]-g.Lh[i])*t;}
static void*shadowT(void*a){ // 每格的阴影高度：低于它就晒不到太阳
  float hl=hypotf(g.sun[0],g.sun[1]);if(hl<1e-4||g.Es[0]+g.Es[1]<=0)return 0;float dx=g.sun[0]/hl,dy=g.sun[1]/hl,tn=g.sun[2]/hl;
  for(;;){pthread_mutex_lock(&mu);int y=g.next;g.next+=8;pthread_mutex_unlock(&mu);if(y>=g.H)break;
   for(int yy=y;yy<y+8&&yy<g.H;yy++)for(int x=0;x<g.W;x++){float m=0,t=0;for(float s=1;s<190;s+=1.f){int X=x+dx*s,Y=yy+dy*s;if(!in(X,Y))break;int k=Y*g.W+X;float v=g.hf[k]-s*tn;if(v>m)m=v;v=g.ct[k]*(g.cd[k]>0?1:0)-s*tn;if(v>t)t=v;if(s*tn>50)break;}
    g.sh[yy*g.W+x]=m;g.st[yy*g.W+x]=t;}}
  return 0;}
static float lit(int k,float z){if(g.Es[0]<=0)return 0;return z<g.sh[k]?0.f:(z<g.st[k]?.35f:1.f);}
static void*probeT(void*a){
 for(;;){pthread_mutex_lock(&mu);int j=g.next++;pthread_mutex_unlock(&mu);if(j>=g.ny)break;
  for(int i=0;i<g.nx;i++)for(int l=0;l<g.nz;l++){
   float px=(i+.5f)*g.cell,py=(j+.5f)*g.cell,pz=g.hz[l];int k0=(int)py*g.W+(int)px;long id=((long)l*g.ny+j)*g.nx+i;
   if(pz<g.hf[k0]){g.vis[id*4]=-1;continue;}
   float V[4]={0},L0[3]={0},D[3]={0};
   for(int r=0;r<g.rays;r++){const float*d=dirs[r];float T=1,rad[3]={0};float t=.4f+.6f*((r*37+i*13+j*7)%16)/16.f;float hl=hypotf(d[0],d[1])+1e-5f;int hit=0;
    while(t<150){float st=t<12?1.f:t<40?2.f:4.f;st/=fmaxf(hl,.35f);t+=st;float x=px+d[0]*t,y=py+d[1]*t,z=pz+d[2]*t;int X=x,Y=y;if(!in(X,Y)){if(d[2]<0)hit=3;break;}int k=Y*g.W+X;
     if(z>56&&d[2]>0)break;
     if(z<=0){ // 地面
      float s=lit(k,0.05f)*g.sun[2];for(int c=0;c<3;c++){float A=g.alb[k*3+c]/255.f;rad[c]+=T*A*(s*g.Es[c]/M_PI+.55f*(g.Lz[c]*.6f+g.Lh[c]*.4f));}T=0;hit=1;break;}
     if(z<g.hf[k]){ // 墙或屋顶
      float nl;if(z>g.hf[k]-st*fabsf(d[2])-.3f&&d[2]<0)nl=g.sun[2];else{float q=-(d[0]*g.sun[0]+d[1]*g.sun[1])/hl;nl=fmaxf(q,0);}
      int X0=px+d[0]*(t-st),Y0=py+d[1]*(t-st);float s=in(X0,Y0)?lit(Y0*g.W+X0,z)*nl:0;for(int c=0;c<3;c++){float A=g.wall[k*3+c]/255.f;rad[c]+=T*A*(s*g.Es[c]/M_PI+.4f*(g.Lz[c]*.5f+g.Lh[c]*.5f));}T=0;hit=1;break;}
     if(g.cd[k]>0&&z>g.cb[k]&&z<g.ct[k]){float o=1-expf(-g.cd[k]*st);float dep=(g.ct[k]-z)/(g.ct[k]-g.cb[k]+.1f);float s=(z<g.sh[k]?0:1)*(.75f-.5f*dep);float fw=.75f+.5f*fmaxf(d[0]*g.sun[0]+d[1]*g.sun[1]+d[2]*g.sun[2],0);
      for(int c=0;c<3;c++)rad[c]+=T*o*g.leaf[c]*(s*fw*g.Es[c]/M_PI*.6f+.45f*(g.Lz[c]*.6f+g.Lh[c]*.4f));T*=1-o;if(T<.03f){T=0;break;}}
    }
    if(hit!=3&&hit==0&&d[2]>0&&T>0){V[0]+=T;V[1]+=T*d[0];V[2]+=T*d[1];V[3]+=T*d[2];}
    float y=.2126f*rad[0]+.7152f*rad[1]+.0722f*rad[2];for(int c=0;c<3;c++){L0[c]+=rad[c];D[c]+=y*d[c];}
   }
   float n=1.f/g.rays;g.vis[id*4]=V[0]*n;for(int c=0;c<3;c++)g.vis[id*4+1+c]=V[c+1]*n*3;float y=.2126f*L0[0]+.7152f*L0[1]+.0722f*L0[2];
   for(int c=0;c<3;c++){g.bL[id*3+c]=L0[c]*n*1.18f;g.bD[id*3+c]=y>1e-6?D[c]/y*3:0;}
  }}
 return 0;}
void bake(int W,int H,int nx,int ny,int nz,float cell,int rays,int nt,const float*hf,const float*cb,const float*ct,const float*cd,const unsigned char*alb,const unsigned char*wall,const float*hz,const float*p,float*vis,float*bL,float*bD){
 g=(G){W,H,nx,ny,nz,rays,cell,hf,cb,ct,cd,alb,wall};memcpy(g.sun,p,12);memcpy(g.Es,p+3,12);memcpy(g.Lz,p+6,12);memcpy(g.Lh,p+9,12);memcpy(g.leaf,p+12,12);g.hz=hz;g.vis=vis;g.bL=bL;g.bD=bD;
 g.sh=calloc((long)W*H,4);g.st=calloc((long)W*H,4);dirs=malloc(rays*12);for(int i=0;i<rays;i++){float z=1-(2*i+1.f)/rays,r=sqrtf(1-z*z),f=i*2.3999632f;dirs[i][0]=r*cosf(f);dirs[i][1]=r*sinf(f);dirs[i][2]=z;}
 pthread_t t[16];g.next=0;for(int i=0;i<nt;i++)pthread_create(t+i,0,shadowT,0);for(int i=0;i<nt;i++)pthread_join(t[i],0);
 g.next=0;for(int i=0;i<nt;i++)pthread_create(t+i,0,probeT,0);for(int i=0;i<nt;i++)pthread_join(t[i],0);
 free(g.sh);free(g.st);free(dirs);}
