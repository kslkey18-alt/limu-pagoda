// 环境光烘焙：从 160 个方向各拍一张整塔深度图，统计每个零件六个朝向各能见到多少天光/地光，以及它从外面看不看得见
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <mutex>
#include <cstring>
#include <cstdint>
#include <algorithm>
using namespace std; typedef float F; struct V3{F x,y,z;};
static V3 operator+(V3 a,V3 b){return{a.x+b.x,a.y+b.y,a.z+b.z};} static V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static V3 operator*(V3 a,F s){return{a.x*s,a.y*s,a.z*s};} static F dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static V3 norm(V3 a){return a*(1/sqrtf(dot(a,a)+1e-20f));}
int main(int c,char**v){ bool MK=c>4; int ND=c>1?atoi(v[1]):160,RS=c>2?atoi(v[2]):2560,NT=c>3?atoi(v[3]):6; FILE*f=fopen("bake.in","rb"); uint32_t h[4]; if(fread(h,4,4,f)!=4) return 1; uint32_t N=h[0],K=h[1]; vector<F> M(N*12); vector<uint32_t> id(N),vo(K+1),to(K+1),T(h[3]*3); vector<V3> P(h[2]),Nn(h[2]);
  size_t r=fread(M.data(),4,N*12,f)+fread(id.data(),4,N,f)+fread(vo.data(),4,K+1,f)+fread(to.data(),4,K+1,f)+fread(P.data(),12,h[2],f)+fread(Nn.data(),12,h[2],f)+fread(T.data(),12,h[3],f); (void)r; fclose(f);
  // 世界坐标三角形
  size_t nt=0; for(uint32_t i=0;i<N;i++) nt+=to[id[i]+1]-to[id[i]]; vector<V3> W(nt*3); vector<uint32_t> own(nt); vector<V3> S,SN; vector<uint32_t> so(N+1); size_t q=0; uint32_t rs=1; auto rf=[&]{rs=rs*747796405u+2891336453u; uint32_t w=((rs>>((rs>>28)+4))^rs)*277803737u; return ((w>>22)^w)*(1.f/4294967296.f);};
  for(uint32_t i=0;i<N;i++){ F*m=&M[i*12]; uint32_t k=id[i]; auto X=[&](V3 a){return V3{m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3],m[4]*a.x+m[5]*a.y+m[6]*a.z+m[7],m[8]*a.x+m[9]*a.y+m[10]*a.z+m[11]};}; F s2[3]; for(int j=0;j<3;j++) s2[j]=m[j]*m[j]+m[4+j]*m[4+j]+m[8+j]*m[8+j]; auto XN=[&](V3 a){return norm(V3{m[0]*a.x/s2[0]+m[1]*a.y/s2[1]+m[2]*a.z/s2[2],m[4]*a.x/s2[0]+m[5]*a.y/s2[1]+m[6]*a.z/s2[2],m[8]*a.x/s2[0]+m[9]*a.y/s2[1]+m[10]*a.z/s2[2]});};
    uint32_t t0=to[k],n=to[k+1]-t0; so[i]=S.size(); vector<F> cum(n); F A=0; size_t q0=q; for(uint32_t t=0;t<n;t++,q++){ for(int j=0;j<3;j++) W[q*3+j]=X(P[vo[k]+T[(t0+t)*3+j]]); own[q]=i; V3 g=cross(W[q*3+1]-W[q*3],W[q*3+2]-W[q*3]); A+=powf(sqrtf(dot(g,g)),.75f); cum[t]=A; }
    int ns=24; for(int s=0;s<ns;s++){ F u=(s+rf())/ns*A; uint32_t t=lower_bound(cum.begin(),cum.end(),u)-cum.begin(); if(t>=n) t=n-1; F a=rf(),b=rf(); if(a+b>1){a=1-a;b=1-b;} V3*w=&W[(q0+t)*3]; V3 n0=Nn[vo[k]+T[(t0+t)*3]]; V3 nn=XN(n0); S.push_back(w[0]+(w[1]-w[0])*a+(w[2]-w[0])*b+nn*.012f); SN.push_back(nn); } } so[N]=S.size();
  fprintf(stderr,"三角 %.2f M  采样点 %zu\n",nt/1e6,S.size()); int GR=160; F GH=64; vector<vector<float>> nu(NT),de(NT); vector<vector<uint32_t>> vis(NT); vector<vector<double>> gn(NT); vector<double> gd(NT,0); atomic<int> nx{0}; vector<thread> th; V3 C{0,0,33.4f}; F RR=46;
  for(int t=0;t<NT;t++) th.emplace_back([&,t]{ nu[t].assign(S.size(),0); de[t].assign(S.size(),0); vis[t].assign(N*5,0); gn[t].assign(GR*GR,0); vector<F> Z((size_t)RS*RS); vector<uint32_t> I((size_t)RS*RS); int d;
    while((d=nx++)<ND){ F z=1-(2*d+1.f)/ND, ph=d*2.39996323f, rr=sqrtf(1-z*z); V3 w{rr*cosf(ph),rr*sinf(ph),z}; int band=0; if(MK){ band=d%5; static const float E0[5]={-.21f,.03f,.19f,.35f,.66f},E1[5]={.07f,.23f,.39f,.70f,1.32f}; float u=fmodf(.5f+.7548777f*(d+1),1.f),q2=fmodf(.5f+.5698403f*(d+1),1.f), az=-1.5707963f+(u*2-1)*.54f, el=E0[band]+q2*(E1[band]-E0[band]); w=V3{cosf(el)*cosf(az),cosf(el)*sinf(az),sinf(el)}; } V3 ux=norm(cross(fabsf(w.z)<.9f?V3{0,0,1}:V3{1,0,0},w)),uy=cross(w,ux); F k=RS/(2*RR); fill(Z.begin(),Z.end(),-1e9f); fill(I.begin(),I.end(),~0u);
      for(size_t q=0;q<nt;q++){ F x[3],y[3],zz[3]; for(int j=0;j<3;j++){ V3 p=W[q*3+j]-C; x[j]=(dot(p,ux)+RR)*k-.5f; y[j]=(dot(p,uy)+RR)*k-.5f; zz[j]=dot(p,w); }
        F ar=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]); if(fabsf(ar)<1e-7f) continue; int x0=max(0,(int)ceilf(min(x[0],min(x[1],x[2])))),x1=min(RS-1,(int)floorf(max(x[0],max(x[1],x[2])))),y0=max(0,(int)ceilf(min(y[0],min(y[1],y[2])))),y1=min(RS-1,(int)floorf(max(y[0],max(y[1],y[2])))); if(x0>x1||y0>y1) continue; F ia=1/ar; F a1=(y[2]-y[0])*ia,b1=-(x[2]-x[0])*ia,a2=-(y[1]-y[0])*ia,b2=(x[1]-x[0])*ia;
        for(int j=y0;j<=y1;j++){ F u=(x0-x[0])*a1+(j-y[0])*b1,vv=(x0-x[0])*a2+(j-y[0])*b2; size_t o=(size_t)j*RS+x0; for(int i=x0;i<=x1;i++,o++,u+=a1,vv+=a2) if(u>=0&&vv>=0&&u+vv<=1){ F e=zz[0]+u*(zz[1]-zz[0])+vv*(zz[2]-zz[0]); if(e>Z[o]){ Z[o]=e; I[o]=own[q]; } } } }
      if(MK){ for(uint32_t i:I) if(i!=~0u) vis[t][i*5+band]++; continue; } if(z>-.12f) for(uint32_t i:I) if(i!=~0u) vis[t][i]++;
      auto look=[&](V3 p){ p=p-C; int x=(int)lrintf((dot(p,ux)+RR)*k-.5f),y=(int)lrintf((dot(p,uy)+RR)*k-.5f); if(x<0||y<0||x>=RS||y>=RS) return 1.f; return Z[(size_t)y*RS+x]>dot(p,w)+.035f?0.f:1.f; };
      for(uint32_t i=0;i<N;i++) for(uint32_t s=so[i];s<so[i+1];s++){ V3 n=SN[s]; F cs=dot(n,w); if(cs<=0.02f) continue; nu[t][s]+=cs*look(S[s]); de[t][s]+=cs; }
      if(z>0){ gd[t]+=z; for(int j=0;j<GR;j++) for(int i=0;i<GR;i++) gn[t][j*GR+i]+=z*look(V3{((i+.5f)/GR*2-1)*GH,((j+.5f)/GR*2-1)*GH,.02f}); } } });
  for(auto&x:th) x.join(); if(MK){ for(int t=1;t<NT;t++) for(size_t i=0;i<N*5;i++) vis[0][i]+=vis[t][i]; f=fopen("mask.out","wb"); fwrite(vis[0].data(),4,N*5,f); fclose(f); return 0; } for(int t=1;t<NT;t++){ for(size_t i=0;i<S.size();i++){ nu[0][i]+=nu[t][i]; de[0][i]+=de[t][i]; } for(uint32_t i=0;i<N;i++) vis[0][i]+=vis[t][i]; for(int i=0;i<GR*GR;i++) gn[0][i]+=gn[t][i]; gd[0]+=gd[t]; }
  f=fopen("bake.out","wb"); vector<uint8_t> A(N*6); for(uint32_t i=0;i<N;i++){ double x[6]={0},y[6]={0},p=0,q=0; for(uint32_t s=so[i];s<so[i+1];s++){ double r=de[0][s]>0?nu[0][s]/de[0][s]:0, w=r>.006?1:.04; V3 n=SN[s]; F a[6]={n.x,-n.x,n.y,-n.y,n.z,-n.z}; for(int j=0;j<6;j++) if(a[j]>0){ double k=a[j]*a[j]*w; x[j]+=k*r; y[j]+=k; } p+=w*r; q+=w; } for(int j=0;j<6;j++){ double r=(x[j]+.15*p/q)/(y[j]+.15); A[i*6+j]=(uint8_t)min(255.,max(0.,r*255+.5)); } } fwrite(A.data(),1,A.size(),f); fwrite(vis[0].data(),4,N,f); vector<uint8_t> G(GR*GR); for(int i=0;i<GR*GR;i++) G[i]=(uint8_t)min(255.,gn[0][i]/gd[0]*255+.5); fwrite(G.data(),1,G.size(),f); fclose(f); }
