// ===== 解包：inflate + 数组还原 =====
function inflate(s,n){ const o=new Uint8Array(n); let p=0,bb=0,bl=0,q=0;
  const bits=k=>{ let v=bb; while(bl<k){ v|=s[p++]<<bl; bl+=8; } bb=v>>>k; bl-=k; return v&((1<<k)-1); };
  const mk=(l,m)=>{ const c=new Uint16Array(16),f=new Uint16Array(16),y=new Uint16Array(m); for(let i=0;i<m;i++) c[l[i]]++; c[0]=0; for(let i=1;i<15;i++) f[i+1]=f[i]+c[i]; for(let i=0;i<m;i++) if(l[i]) y[f[l[i]]++]=i; return {c,y}; };
  const dec=h=>{ let a=0,f=0,x=0; for(let l=1;l<16;l++){ a|=bits(1); const c=h.c[l]; if(a-c<f) return h.y[x+a-f]; x+=c; f=(f+c)<<1; a<<=1; } throw Error('数据损坏'); };
  const LB=[],LX=[],DB=[],DX=[]; for(let i=0,b=3;i<28;i++){ const e=i<8?0:(i>>2)-1; LB[i]=b; LX[i]=e; b+=1<<e; } LB[28]=258; LX[28]=0; for(let i=0,b=1;i<30;i++){ const e=i<4?0:(i>>1)-1; DB[i]=b; DX[i]=e; b+=1<<e; }
  const fl=new Uint8Array(320); fl.fill(8,0,144); fl.fill(9,144,256); fl.fill(7,256,280); fl.fill(8,280,288); const FL=mk(fl,288),FD=mk(new Uint8Array(30).fill(5),30);
  for(let last=0;!last;){ last=bits(1); const t=bits(2); if(t===0){ bb=0; bl=0; const n=s[p]|s[p+1]<<8; p+=4; o.set(s.subarray(p,p+n),q); p+=n; q+=n; continue; }
    let L=FL,D=FD; if(t===2){ const a=bits(5)+257,b=bits(5)+1,c=bits(4)+4,O=[16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15],l=new Uint8Array(320); for(let i=0;i<c;i++) l[O[i]]=bits(3); const H=mk(l,19); l.fill(0); for(let i=0;i<a+b;){ const v=dec(H); if(v<16) l[i++]=v; else { const pv=v===16?l[i-1]:0; let r=v===16?3+bits(2):v===17?3+bits(3):11+bits(7); while(r--) l[i++]=pv; } } L=mk(l.subarray(0,a),a); D=mk(l.subarray(a,a+b),b); }
    for(;;){ let v=dec(L); if(v<256) o[q++]=v; else if(v===256) break; else { v-=257; let n=LB[v]+bits(LX[v]); const d=dec(D); let r=q-(DB[d]+bits(DX[d])); while(n--) o[q++]=o[r++]; } } }
  return o; }
function unb64(t){ const b=atob(t),n=b.length,a=new Uint8Array(n); for(let i=0;i<n;i++) a[i]=b.charCodeAt(i); return a; }
function unpack(txt,raw){
  const U=inflate(unb64(txt),raw), dv=new DataView(U.buffer), hl=dv.getUint32(0,true), H=JSON.parse(new TextDecoder().decode(U.subarray(12,12+hl))), N=H.n, K=H.k; let p=12+hl;
  const u16=(n=N)=>{ const a=new Uint16Array(n); for(let i=0;i<n;i++) a[i]=U[p+i]<<8|U[p+n+i]; p+=2*n; return a; }, u8=(n=N)=>{ const a=U.subarray(p,p+n); p+=n; return a; };
  const px=u16(),py=u16(),pz=u16(),qi=u8(),qs=[u16(),u16(),u16()],sx=u16(),sub=u8(),mat=u8(),lv=u8(),grp=u16(),kf=u8(),side=u8(),tq=u16(),ao=[]; for(let j=0;j<6;j++) ao.push(u8()); const msk=[]; for(let j=0;j<5;j++) msk.push(u8()); const gao=u8(160*160);
  const pos=new Float32Array(N*3),rot=new Float32Array(N*4),sc=new Float32Array(N*3),tau=new Float32Array(N),vis=new Uint8Array(N), l=[0,0,0,0], O=[[1,2,3],[0,2,3],[0,1,3],[0,1,2]], R2=Math.SQRT2*32767;
  for(let i=0;i<N;i++){ const a=side[i]*Math.PI/4,c=Math.cos(a),s=Math.sin(a),x=px[i]/65535*60-30,y=py[i]/65535*60-30; pos[i*3]=c*x-s*y; pos[i*3+1]=s*x+c*y; pos[i*3+2]=pz[i]/65535*70;
    const m=qi[i],o=O[m]; let w=1; for(let j=0;j<3;j++){ const v=(qs[j][i]<<16>>16)/R2; l[o[j]]=v; w-=v*v; } l[m]=Math.sqrt(Math.max(0,w)); const h=a/2,ch=Math.cos(h),sh=Math.sin(h);
    rot[i*4]=ch*l[0]-sh*l[1]; rot[i*4+1]=ch*l[1]+sh*l[0]; rot[i*4+2]=ch*l[2]+sh*l[3]; rot[i*4+3]=ch*l[3]-sh*l[2];
    const k=sx[i]*3; sc[i*3]=H.scale[k]; sc[i*3+1]=H.scale[k+1]; sc[i*3+2]=H.scale[k+2]; tau[i]=tq[i]/65535; vis[i]=kf[i]>>2&1; }
  // 三级网格 → 顶点表：每个三角形写三个角；同一类补齐到同样长度，就能一次画完
  const Q=H.mesh.length/8, M=[], CLS=[4,6,8,12,16,20,24,28,36,48,60,72,92,112,140,168,220,284,336,400,516,660,960,1680,2280,5640]; let tot=0; const K2=2*K; for(let i=0;i<Q;i++){ const o=i*8,nt=H.mesh[o+1],c=CLS.findIndex(x=>x>=nt),far=i>=K2; M.push({nv:H.mesh[o],nt,c:H.mesh.slice(o+2,o+5),h:H.mesh.slice(o+5,o+8),cls:c,first:tot,far}); tot+=far?H.mesh[o]:CLS[c]*3; } let ni=0; for(let i=K2;i<Q;i++){ M[i].io=ni; ni+=M[i].nt*3; } const IX=new Uint32Array(ni);
  const VH=Math.ceil(tot/2048), F=new Float32Array(2048*VH*4), Fu=new Uint32Array(F.buffer);
  for(const m of M){ const n=m.nv, X=[]; for(let j=0;j<3;j++){ const d=u16(n),x=new Float32Array(n); let a=0; for(let i=0;i<n;i++){ a=(a+d[i])&65535; x[i]=m.c[j]+(a<<16>>16)/32767*m.h[j]; } X.push(x); } const ox=u8(n),oy=u8(n),d=u16(m.nt*3), e=CLS[m.cls]*3; let a=0;
    if(m.far){ const mp=new Map(), f=new Uint32Array(n); let c=0; for(let i=0;i<n;i++){ const q=X[0][i]+'|'+X[1][i]+'|'+X[2][i]; let g=mp.get(q); if(g===undefined){ mp.set(q,g=c++); const k=(m.first+g)*4; F[k]=X[0][i]; F[k+1]=X[1][i]; F[k+2]=X[2][i]; Fu[k+3]=0xffffffff; } f[i]=m.first+g; } for(let i=0;i<d.length;i++){ a=(a+d[i])&65535; IX[m.io+i]=f[a]; } m.uv=c; continue; }   // 远级：位置相同的顶点只留一个，不存法线
    for(let i=0;i<e;i++){ if(i<d.length) a=(a+d[i])&65535; const k=(m.first+i)*4; F[k]=X[0][a]; F[k+1]=X[1][a]; F[k+2]=X[2][a]; Fu[k+3]=(Math.round((ox[a]<<24>>24)/127*32767)&65535)|(Math.round((oy[a]<<24>>24)/127*32767)&65535)<<16; } }
  if(p!==U.length) throw Error('长度对不上'); return {H,N,K,pos,rot,sc,tau,vis,sub,mat,lv,grp,side,ao,msk,gao,M,CLS,VH,Fu,IX}; }
