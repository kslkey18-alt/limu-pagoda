// 露馅检查：从高处各方向拍整塔，数每个零件“朝天的面”露出多少像素。望板、椽子朝天的面本该全被瓦盖住
#include <cstdio>
#include <cstdlib>
#include <cmath>
#include <vector>
#include <thread>
#include <atomic>
#include <cstdint>
#include <mutex>
#include <algorithm>
using namespace std; typedef float F; struct V3{F x,y,z;};
static V3 operator-(V3 a,V3 b){return{a.x-b.x,a.y-b.y,a.z-b.z};} static V3 operator*(V3 a,F s){return{a.x*s,a.y*s,a.z*s};} static F dot(V3 a,V3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} static V3 cross(V3 a,V3 b){return{a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};} static V3 norm(V3 a){return a*(1/sqrtf(dot(a,a)+1e-20f));}
int main(int c,char**v){ int RS=atoi(v[2]),NT=atoi(v[3]); FILE*f=fopen(v[1],"rb"); uint32_t h[4]; if(fread(h,4,4,f)!=4) return 1; uint32_t N=h[0],K=h[1]; vector<F> M(N*12); vector<uint32_t> id(N),vo(K+1),to(K+1),T(h[3]*3); vector<V3> P(h[2]),Nn(h[2]);
  size_t r=fread(M.data(),4,N*12,f)+fread(id.data(),4,N,f)+fread(vo.data(),4,K+1,f)+fread(to.data(),4,K+1,f)+fread(P.data(),12,h[2],f)+fread(Nn.data(),12,h[2],f)+fread(T.data(),12,h[3],f); (void)r; fclose(f);
  size_t nt=0; for(uint32_t i=0;i<N;i++) nt+=to[id[i]+1]-to[id[i]]; vector<V3> W(nt*3); vector<uint32_t> own(nt); vector<uint8_t> up(nt); size_t q=0;
  for(uint32_t i=0;i<N;i++){ F*m=&M[i*12]; uint32_t k=id[i]; auto X=[&](V3 a){return V3{m[0]*a.x+m[1]*a.y+m[2]*a.z+m[3],m[4]*a.x+m[5]*a.y+m[6]*a.z+m[7],m[8]*a.x+m[9]*a.y+m[10]*a.z+m[11]};}; for(uint32_t t=to[k];t<to[k+1];t++,q++){ for(int j=0;j<3;j++) W[q*3+j]=X(P[vo[k]+T[t*3+j]]); own[q]=i; V3 g=norm(cross(W[q*3+1]-W[q*3],W[q*3+2]-W[q*3])); up[q]=g.z>.45f; } }
  vector<uint8_t> mark; mutex mu; FILE*df=0; if(c>6){ mark.resize(N); FILE*g=fopen(v[5],"rb"); if(fread(mark.data(),1,N,g)!=N) return 2; fclose(g); df=fopen(v[6],"wb"); } vector<pair<F,F>> D; for(F e:{28.f,42.f,56.f,72.f}) for(int a=0;a<5;a++) D.push_back({(-90-22.5f+9*a+e*.13f)*.0174533f,e*.0174533f}); vector<vector<uint32_t>> cn(NT); atomic<int> nx{0}; vector<thread> th; V3 C{0,0,33.4f}; F RR=40;
  for(int t=0;t<NT;t++) th.emplace_back([&,t]{ cn[t].assign(N*2,0); vector<F> Z((size_t)RS*RS); vector<uint32_t> I((size_t)RS*RS); int d;
    while((d=nx++)<(int)D.size()){ F az=D[d].first,el=D[d].second; V3 w{cosf(el)*cosf(az),cosf(el)*sinf(az),sinf(el)}; V3 ux=norm(cross(V3{0,0,1},w)),uy=cross(w,ux); F k=RS/(2*RR); fill(Z.begin(),Z.end(),-1e9f); fill(I.begin(),I.end(),~0u);
      for(size_t q=0;q<nt;q++){ F x[3],y[3],zz[3]; for(int j=0;j<3;j++){ V3 p=W[q*3+j]-C; x[j]=(dot(p,ux)+RR)*k-.5f; y[j]=(dot(p,uy)+RR)*k-.5f; zz[j]=dot(p,w); }
        F ar=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0]); if(fabsf(ar)<1e-7f) continue; int x0=max(0,(int)ceilf(min(x[0],min(x[1],x[2])))),x1=min(RS-1,(int)floorf(max(x[0],max(x[1],x[2])))),y0=max(0,(int)ceilf(min(y[0],min(y[1],y[2])))),y1=min(RS-1,(int)floorf(max(y[0],max(y[1],y[2])))); if(x0>x1||y0>y1) continue; F ia=1/ar; F a1=(y[2]-y[0])*ia,b1=-(x[2]-x[0])*ia,a2=-(y[1]-y[0])*ia,b2=(x[1]-x[0])*ia;
        for(int j=y0;j<=y1;j++){ F u=(x0-x[0])*a1+(j-y[0])*b1,vv=(x0-x[0])*a2+(j-y[0])*b2; size_t o=(size_t)j*RS+x0; for(int i=x0;i<=x1;i++,o++,u+=a1,vv+=a2) if(u>=0&&vv>=0&&u+vv<=1){ F e=zz[0]+u*(zz[1]-zz[0])+vv*(zz[2]-zz[0]); if(e>Z[o]){ Z[o]=e; I[o]=q; } } } }
      for(size_t o=0;o<I.size();o++){ uint32_t i=I[o]; if(i==~0u) continue; cn[t][own[i]*2+(up[i]?0:1)]++; if(up[i]&&mark.size()&&mark[own[i]]){ F X=((o%RS)+.5f)/k-RR,Y=((o/RS)+.5f)/k-RR; V3 p{C.x+ux.x*X+uy.x*Y+w.x*Z[o],C.y+ux.y*X+uy.y*Y+w.y*Z[o],C.z+ux.z*X+uy.z*Y+w.z*Z[o]}; lock_guard<mutex> g(mu); F rec[5]={(F)own[i],p.x,p.y,p.z,(F)d}; fwrite(rec,4,5,df); } } } });
  for(auto&x:th) x.join(); for(int t=1;t<NT;t++) for(size_t i=0;i<N*2;i++) cn[0][i]+=cn[t][i]; f=fopen(v[4],"wb"); fwrite(cn[0].data(),4,N*2,f); fclose(f);  if(df) fclose(df); }
