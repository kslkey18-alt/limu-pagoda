// ===== 界面与手势 =====
const TS=TA.slice().sort(), count=t=>{ if(t>=1) return N; let a=0,b=N; while(a<b){ const m=a+b>>1; TS[m]<=t?a=m+1:b=m; } return a; }, fmt=n=>n.toLocaleString('en-US');
const BIN=240, stage=(()=>{ const c=Array.from({length:BIN},()=>new Map()); for(let i=0;i<N;i++){ const b=Math.min(BIN-1,TA[i]*BIN|0), k=lvn[D.lv[i]]+'|'+CATi[i], w=1/Math.sqrt(H.cnt[meshOf[i]]+20); c[b].set(k,(c[b].get(k)||0)+w); } const W_={G:'砌台基',F:'立柱架枋',D:'叠斗栱',B:'架梁',L:'铺楼板',R:'装栏杆',C:'布椽',W:'钉望板',P:'铺瓦',T:'铺瓦',S:'安塔刹'}; let last=''; return c.map(m=>{ let b='',v=0; for(const [k,x] of m) if(x>v){ v=x; b=k; } if(b){ const [l,ct]=b.split('|'); last=(+l?FLOOR[l]+' · ':'')+W_[CL[ct]]; } return last; }); })();
let mode='tau', play=null, dirty=1, idle=0, ref=-1, raf=0, last=0, spin=0, vAz=0, vEl=0, ins={b:0,to:0}; const tw=[];     // tw：补间
const anim=(o,k,to,ms,ez=x=>1-(1-x)**3,done)=>{ for(let i=tw.length;i--;) if(tw[i].o===o&&tw[i].k===k) tw.splice(i,1); tw.push({o,k,a:o[k],to,t:0,ms,ez,done}); wake(); };
// 选中的件太小时，用一个小圈标出位置
const mk=$('#mark'); function mark(){ let on=false; if(S.hiT&&S.sel>=0&&S.iso<0&&CAM.m&&S.tau>=1){ const p=now3(S.sel),m=CAM.m,w=m[3]*p[0]+m[7]*p[1]+m[11]*p[2]+m[15]; if(w>0){ const x=((m[0]*p[0]+m[4]*p[1]+m[8]*p[2]+m[12])/w*.5+.5)*VW, y=(.5-(m[1]*p[0]+m[5]*p[1]+m[9]*p[2]+m[13])/w*.5)*VH, r=BR[S.sel]*VH/(2*Math.tan(FOV/2)*w); on=r<17&&y<VH-insB+4&&y>0; if(on) mk.style.transform=`translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`; } } mk.classList.toggle('on',on); }
function wake(){ dirty=1; if(!raf) raf=requestAnimationFrame(tick); }
const SPD={tau:1/30,ex:1/5.5,cut:1/6};
let slow=0,fast=0,gov=0; const setGov=()=>{ scale=[1,1,.9,.85,.78,.7][gov]; pxMin=[0,.6,.9,1.2,1.6,2.1][gov]; shEvery=[2,3,3,4,5,6][gov]; };   // 掉帧时逐级让步：瓶颈在零件数，先少更新阴影、省掉看不清的碎件，清晰度最后才降
function tick(now){ raf=0; const dt0=now-last, dt=clamp(dt0/1000,.001,.05); last=now; let mv=dirty; dirty=0;
  for(let i=tw.length;i--;){ const w=tw[i]; w.t+=dt*1000; const x=Math.min(1,w.t/w.ms); w.o[w.k]=w.a+(w.to-w.a)*w.ez(x); mv=1; if(x>=1){ tw.splice(i,1); w.done&&w.done(); } }
  if(play){ const p=play; S[p.k]=clamp(S[p.k]+p.d*dt*SPD[p.k],0,1); if((p.d>0&&S[p.k]>=1)||(p.d<0&&S[p.k]<=0)){ play=null; p.done&&p.done(); } sync(); mv=1; }
  if(spin&&!PTR.size){ S.az+=spin*dt; mv=1; }
  if(!PTR.size&&(Math.abs(vAz)>1e-4||Math.abs(vEl)>1e-4)){ S.az+=vAz*dt; S.el=clamp(S.el+vEl*dt,-.12,1.5); const f=Math.exp(-dt*4.2); vAz*=f; vEl*=f; if(Math.hypot(vAz,vEl)<.012) vAz=vEl=0; mv=1; }
  if(Math.abs(S.hi-S.hiT)>.002){ S.hi+=(S.hiT-S.hi)*(1-Math.exp(-dt*11)); if(Math.abs(S.hi-S.hiT)<=.002) S.hi=S.hiT; mv=1; }
  if(Math.abs(ins.b-ins.to)>.5){ ins.b+=(ins.to-ins.b)*(1-Math.exp(-dt*9)); insB=ins.b; mv=1; } else if(ins.b!==ins.to){ ins.b=insB=ins.to; mv=1; }
  { const nr=S.zoom>1.45; if(nr!==tick.nr){ tick.nr=nr; document.body.classList.toggle('near',nr); } }
  if(mv){ still=false; idle=0; ref=-1; realtime(); mark(); if(dt0>4&&dt0<400){ if(dt0>30){ slow++; fast=0; } else { fast+=dt0<19?1:0; slow=Math.max(0,slow-.5); } if(slow>7&&gov<5){ gov++; slow=0; setGov(); } else if(fast>150&&gov>0){ gov--; fast=0; setGov(); } } }
  else if(++idle<3){ /* 等两帧，确认真的停下来了 */ }
  else if(idle===3){ still=true; realtime(); if(HDR) ref=0; else return; }
  else if(ref<NREF){ refine(ref++); if(ref>=NREF){ LM.done=1; return; } }
  else return;
  LM.done=0; raf=requestAnimationFrame(tick); }
// ---------- 手势 ----------
const PTR=new Map(); let g0=null, moved=0, downT=0, lastTap=0, tapX=0, tapY=0, tapI=-1;   // 双击认第一下点中的零件：名牌升起时塔身会让位，第二下未必还在原处
const gest=()=>{ const p=[...PTR.values()]; if(p.length<2) return null; const [a,b]=p; return {x:(a.x+b.x)/2,y:(a.y+b.y)/2,d:Math.hypot(a.x-b.x,a.y-b.y)}; };
const pan=(dx,dy)=>{ const k=CAM.d/CAM.k*(FB.mh*(still?1:scale))/VH, c=Math.cos(S.az),s=Math.sin(S.az),se=Math.sin(S.el),ce=Math.cos(S.el),h=sceneH(),R=sceneR(); S.tx-=(-s*dx)*k*1.0+(-c*se)*(-dy)*k; S.ty-=(c*dx)*k+(-s*se)*(-dy)*k; S.tz=clamp(S.tz+dy*k*ce/h,-.02,1.05); const r=Math.hypot(S.tx,S.ty); if(r>R){ S.tx*=R/r; S.ty*=R/r; } };
cv.addEventListener('pointerdown',e=>{ try{ cv.setPointerCapture(e.pointerId); }catch{} PTR.set(e.pointerId,{x:e.clientX,y:e.clientY,t:e.timeStamp}); vAz=vEl=0; if(PTR.size===1){ moved=0; downT=e.timeStamp; if(spin) setSpin(0); } else moved=99; g0=gest(); hint(0); wake(); });
cv.addEventListener('pointermove',e=>{ const p=PTR.get(e.pointerId); if(!p) return; const dx=e.clientX-p.x,dy=e.clientY-p.y,dt=Math.max(1,e.timeStamp-p.t); if(PTR.size===1){ moved+=Math.hypot(dx,dy); if(e.buttons&2||e.shiftKey){ pan(dx,dy); } else if(moved>5){ const k=3.4/Math.min(VW,VH); S.az-=dx*k; S.el=clamp(S.el+dy*k*.8,-.12,1.5); const a=Math.min(1,dt/40); vAz=vAz*(1-a)-dx*k/dt*1000*a; vEl=vEl*(1-a)+dy*k*.8/dt*1000*a; } } p.x=e.clientX; p.y=e.clientY; p.t=e.timeStamp; if(PTR.size>=2){ const g=gest(); if(g0){ S.zoom=clamp(S.zoom*g.d/Math.max(g0.d,1),.55,120); pan(g.x-g0.x,g.y-g0.y); } g0=g; } wake(); });
const up=e=>{ const p=PTR.get(e.pointerId); if(!p) return; PTR.delete(e.pointerId); g0=gest(); if(e.timeStamp-p.t>70) vAz=vEl=0; if(!PTR.size&&moved<7&&e.timeStamp-downT<450&&e.type==='pointerup'){ const x=e.clientX,y=e.clientY; if(e.timeStamp-lastTap<330&&Math.hypot(x-tapX,y-tapY)<30){ lastTap=0; if(tapI>=0){ select(tapI); focus(tapI); } else home(); } else { lastTap=e.timeStamp; tapX=x; tapY=y; tapI=pick(x,y); select(tapI); } } if(PTR.size) moved=99; wake(); };
cv.addEventListener('pointerup',up); cv.addEventListener('pointercancel',up); cv.addEventListener('contextmenu',e=>e.preventDefault()); cv.addEventListener('wheel',e=>{ e.preventDefault(); S.zoom=clamp(S.zoom*Math.exp(-e.deltaY*.0012),.55,120); wake(); },{passive:false}); for(const t of ['touchstart','touchmove','gesturestart']) cv.addEventListener(t,e=>e.preventDefault(),{passive:false});
// ---------- 选中与名录 ----------
const now3=i=>{ const a=e1(),b=e2(),q=i*3; return [BX[i]+D1[q]*a+D2[q]*b,BY[i]+D1[q+1]*a+D2[q+1]*b,BZ[i]+D1[q+2]*a+D2[q+2]*b]; };
function focus(i,k=.42){ const p=now3(i),h=sceneH(),r=Math.max(.22,BR[i]),fr=clamp(1-(insT+insB)/VH,.35,1),th=Math.tan(FOV/2),d=Math.max(1.1,r/(th*Math.min(VW/VH,fr)*k)); anim(S,'zoom',clamp(baseDist()/d,.55,120),1100,x=>x*x*(3-2*x)); anim(S,'tx',p[0],800); anim(S,'ty',p[1],800); anim(S,'tz',p[2]/h,800); }
function home(){ vAz=vEl=0; anim(S,'zoom',1,900); anim(S,'tx',0,900); anim(S,'ty',0,900); anim(S,'tz',.47,900); anim(S,'el',.16,900); }
const dim=i=>{ const b=M[meshOf[i]],q=i*3,v=[0,1,2].map(j=>b.h[j]*2*D.sc[q+j]).sort((a,b)=>b-a); return v.map(x=>x>=1?x.toFixed(2)+' 米':x>=.1?Math.round(x*100)+' 厘米':(x*100).toFixed(1)+' 厘米').join(' × '); };
function select(i){ if(i<0){ S.hiT=0; if(S.iso<0){ card(-1); } else card(S.iso,-1); return wake(); } S.sel=i; S.hiT=1; card(D.sub[i],i); wake(); }
const cntSub=new Uint32Array(H.sub.length); for(let i=0;i<N;i++) cntSub[D.sub[i]]++;
function card(s,i=-1){ const c=$('#card'); if(s<0){ c.classList.remove('on'); document.body.classList.remove('carded'); layout(); return; } const n=H.sub[s],[py,tx]=WORDS[n]||['','']; $('#cn').textContent=n; $('#cp').textContent=py; $('#ct').textContent=tx; $('#cm').innerHTML=(i>=0?`<i>${FLOOR[lvn[D.lv[i]]]}</i><i>${dim(i)}</i>`:'')+`<i>全塔 ${fmt(cntSub[s])} 件</i>`; const b=$('#bIso'); b.textContent=S.iso===s?'看全塔':'只看它'; b.onclick=()=>isolate(S.iso===s?-1:s); $('#bGo').style.display=i>=0?'':'none'; $('#bGo').onclick=()=>focus(i); if(!c.classList.contains('on')){ c.style.pointerEvents='none'; setTimeout(()=>c.style.pointerEvents='',350); } c.classList.add('on'); document.body.classList.add('carded'); layout(); }   // 刚出现时不拦触摸，免得把双击的第二下接走
function isolate(s){ S.iso=s; for(let i=0;i<hid.length;i++) hid[i]=s>=0&&i!==s?1:0; S.hiT=0; if(s>=0) card(s,-1); else card(-1); document.querySelectorAll('#list button').forEach(b=>b.classList.toggle('on',+b.dataset.s===s)); wake(); }
$('#bX').onclick=()=>{ S.hiT=0; if(S.iso>=0) isolate(-1); card(-1); wake(); };
{ let h=''; for(const [g,l] of GROUPS){ h+=`<h3>${g}</h3><div>`; for(const n of l.split(' ')){ const s=H.sub.indexOf(n); if(s>=0) h+=`<button data-s="${s}">${n}<small>${fmt(cntSub[s])}</small></button>`; } h+='</div>'; } $('#lb').innerHTML=h; $('#lb').onclick=e=>{ const b=e.target.closest('button'); if(!b) return; $('#list').classList.remove('on'); S.sel=-1; isolate(+b.dataset.s); home(); }; }
$('#bList').onclick=()=>{ $('#list').classList.toggle('on'); }; $('#lx').onclick=()=>$('#list').classList.remove('on');
// ---------- 底栏 ----------
const sl=$('#sl'), TXT={tau:()=>[S.tau>=1?'立成了':S.tau<=0?'一片空地':stage[Math.min(BIN-1,S.tau*BIN|0)],fmt(count(S.tau))+' 件已落位'],ex:()=>[S.ex<=0?'严丝合缝':S.ex<.45?'一层层抬起':S.ex<1?'每一件都松开':'全部拆开',S.ex<=0?'一颗钉子也看不见':'散开后高 '+Math.round(sceneH())+' 米'],cut:()=>[S.cut<=0?'完整的塔':S.cut>=1?'正中剖开':'切面往里走',S.cut<=0?'往右推，把它切开':'红色是木头的断面']};
function sync(){ const v=S[mode]; sl.value=v*1000; sl.style.setProperty('--p',v*100+'%'); const [a,b]=TXT[mode](); if($('#sa').textContent!==a) $('#sa').textContent=a; if($('#sb').textContent!==b) $('#sb').textContent=b; $('#bPlay').className=play&&play.k===mode?'pause':S[mode]>=1?(mode==='tau'?'again':'back'):''; }
function setMode(m){ mode=m; document.querySelectorAll('#tabs button').forEach(b=>b.classList.toggle('on',b.dataset.m===m)); if(m==='cut'&&S.cut<=0){ S.cutAz=Math.round(S.az/(PI/4)+.0)*(PI/4); } sync(); wake(); }
sl.oninput=()=>{ play=null; S[mode]=sl.value/1000; if(mode==='tau'&&spin) setSpin(0); sync(); hint(0); wake(); };
$('#tabs').onclick=e=>{ const b=e.target.closest('button'); if(b) setMode(b.dataset.m); };
$('#bPlay').onclick=()=>{ hint(0); if(play&&play.k===mode){ play=null; } else if(mode==='tau'){ if(S.tau>=1) S.tau=0; play={k:'tau',d:1}; } else play={k:mode,d:S[mode]>=1?-1:1}; if(mode==='cut'&&S.cut<=0) S.cutAz=Math.round(S.az/(PI/4))*(PI/4); sync(); wake(); };
function setSpin(v){ spin=v; $('#bSpin').classList.toggle('on',!!v); wake(); }
$('#bSpin').onclick=()=>setSpin(spin?0:.22); $('#bHome').onclick=()=>{ S.az=((S.az+PI)%(2*PI)+2*PI)%(2*PI)-PI; anim(S,'az',-PI/2+.42,900); home(); if(S.iso>=0||S.hiT){ S.hiT=0; isolate(-1); } play=null; if(S.tau<1) anim(S,'tau',1,900,undefined,sync); if(S.ex>0) anim(S,'ex',0,900,undefined,sync); if(S.cut>0) anim(S,'cut',0,900,undefined,sync); sync(); };
function layout(){ const wide=document.body.classList.contains('wide'), p=$('#panel').getBoundingClientRect(), c=$('#card'); let t=p.top; if(!wide&&c.classList.contains('on')) t=Math.min(t,VH-(VH-p.top)-c.offsetHeight-2); ins.to=wide?84:VH-t+(c.classList.contains('on')?6:22); if(!ins.b){ ins.b=insB=ins.to; } wake(); }
let ht=0; function hint(on){ clearTimeout(ht); $('#hint').classList.toggle('on',!!on); if(on) ht=setTimeout(()=>hint(0),6500); }
addEventListener('resize',()=>{ resize(); ins.b=0; layout(); }); // 切到别的应用时系统可能收走显存：记下当前状态，回来自动接上
const KEEP='limu-keep', loadEl=$('#load'); cv.addEventListener('webglcontextlost',e=>{ e.preventDefault(); play=null; cancelAnimationFrame(raf); raf=1; try{ const {tau,ex,cut,az,el,zoom,tx,ty,tz,cutAz}=S; sessionStorage.setItem(KEEP,JSON.stringify({mode,S:{tau,ex,cut,az,el,zoom,tx,ty,tz,cutAz}})); }catch{} if(!loadEl.isConnected) document.body.append(loadEl); loadEl.className=''; loadEl.innerHTML='<b>稍等</b><span>画面被系统收走了，点一下接着看</span>'; loadEl.onclick=()=>location.reload(); }); cv.addEventListener('webglcontextrestored',()=>location.reload());
{ let k=null; try{ k=JSON.parse(sessionStorage.getItem(KEEP)); sessionStorage.removeItem(KEEP); }catch{} if(k&&OPT.tau===undefined){ OPT.tau=k.S.tau; OPT.S=k.S; OPT.mode=k.mode; } }
// ---------- 开场 ----------
Object.defineProperties(LM,Object.getOwnPropertyDescriptors({S,D,H,N,LS,CAM,FB,LV,LT,PAP,STR,pick,select,isolate,focus,home,setMode,setSpin,wake,realtime,refine,cull,sync,count,stage,done:0,get ref(){return ref;},get scale(){return scale;},set scale(v){scale=v;},bad,HDR,get gov(){return gov;},set gov(v){gov=v;setGov();},stop(){ cancelAnimationFrame(raf); raf=1; },get play(){return play;},T:0}));
resize(); layout(); S.tau=OPT.tau??0; Object.assign(S,OPT.S||{}); setMode(OPT.mode||'tau'); realtime(); LM.T=performance.now()-T0; $('#load').classList.add('off'); setTimeout(()=>$('#load').remove(),900);
if(OPT.tau===undefined){ setSpin(.13); play={k:'tau',d:1,done(){ setSpin(0); hint(1); }}; sync(); } wake();
