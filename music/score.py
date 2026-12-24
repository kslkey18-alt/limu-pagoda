# 配乐：自己写的谱。D 羽调起，云海转 D 大调，收在大三和弦上。写成 MIDI，再用本机音色库分轨渲染
import struct,subprocess,sys,os
sys.path.insert(0,'/data/user/0/cc.codroid/files/home/workspace/limu/music')
from dsp import *
SF='/data/user/0/cc.codroid/files/usr/share/cccodroid/components/music/GeneralUser-GS.sf2'; OUT='/data/user/0/cc.codroid/files/home/workspace/limu/out/aud/'; os.makedirs(OUT,exist_ok=True)
PPQ=960; T=lambda t:int(round(t/.625*PPQ))                      # 秒 → 滴答（96 拍/分）
B=lambda bar,beat=1.0: bar*2.5+(beat-1)*.625
NN={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def n(s): a=NN[s[0]]; k=1; 
def n(s):
    a=NN[s[0]]; k=1
    while s[k] in '#b': a+=1 if s[k]=='#' else -1; k+=1
    return a+12*(int(s[k:])+1)
r=np.random.default_rng(970)
class Trk:
    def __init__(s,name,prog,bank=0): s.name,s.prog,s.bank=name,prog,bank; s.ev=[]
    def cc(s,t,c,v): s.ev.append((T(max(t,0)),1,bytes([0xB0,c,int(np.clip(v,0,127))])))
    def note(s,t,d,m,v=80,hum=.006): t=max(0,t+r.normal(0,hum)); m=n(m) if isinstance(m,str) else m; v=int(np.clip(v+r.normal(0,3),1,127)); s.ev+=[(T(t),2,bytes([0x90,m,v])),(T(t+d),0,bytes([0x80,m,0]))]
    def chord(s,t,d,ms,v=70,hum=.012):
        for m in ms.split() if isinstance(ms,str) else ms: s.note(t,d,m,v,hum)
    def swell(s,t0,t1,a,b,c=11,p=1.0,st=.05):
        for x in np.arange(t0,t1,st): s.cc(x,c,a+(b-a)*((x-t0)/(t1-t0))**p)
    def write(s,p):
        e=[(0,-1,bytes([0xB0,0,s.bank])),(0,-1,bytes([0xC0,s.prog])),(0,-1,bytes([0xB0,7,110])),(0,-1,bytes([0xB0,10,64])),(0,-1,bytes([0xB0,91,0])),(0,-1,bytes([0xB0,93,0]))]+s.ev; e.sort(key=lambda x:(x[0],x[1])); o=b'\x00\xff\x51\x03'+struct.pack('>I',625000)[1:]; last=0
        def vl(v):
            q=[v&127]; v>>=7
            while v: q.append(v&127|128); v>>=7
            return bytes(q[::-1])
        for t,_,b in e: o+=vl(t-last)+b; last=t
        o+=vl(T(END+2.4)-last if T(END+2.4)>last else 0)+b'\xff\x2f\x00'; open(p,'wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,PPQ)+b'MTrk'+struct.pack('>I',len(o))+o)
    def render(s):
        m=OUT+s.name+'.mid'; w=OUT+s.name+'.wav'; s.write(m); subprocess.run(['fluidsynth','-ni','-r',str(SR),'-g','0.7','-o','synth.reverb.active=0','-o','synth.chorus.active=0','-o','synth.polyphony=512','-F',w,SF,m],check=True,capture_output=True)
        from scipy.io import wavfile
        sr,x=wavfile.read(w); x=x.T.astype(np.float32)/32768; y=np.zeros((2,N),np.float32); k=min(N,x.shape[1]); y[:,:k]=x[:,:k]; np.save(OUT+s.name+'.npy',y); os.remove(w); return y
vl=Trk('violins',48); vl2=Trk('violins2',49); lo=Trk('lowstr',48); cb=Trk('bass',43); ce=Trk('cello',42); tr=Trk('trem',44); hn=Trk('horn',60); br=Trk('brass',61); ch=Trk('choir',52); sh=Trk('xiao',77); er=Trk('erhu',110); kt=Trk('koto',107); hp=Trk('harp',46); cl=Trk('celesta',8); pd=Trk('pad',89); tp=Trk('timp',47); sp=Trk('spicc',48); cy=Trk('cym',0,120)
ALL=[vl,vl2,lo,cb,ce,tr,hn,br,ch,sh,er,kt,hp,cl,pd,tp,sp]
# ---- 一、一块木头 ----
for k in(cb,lo,pd): k.cc(0,11,0)
cb.note(3.0,22.0,'D2',64); lo.chord(3.2,21.8,'D2 A2',50); pd.chord(2.6,22.4,'D3 A3',46)
cb.swell(3,14,8,62); lo.swell(3.2,16,0,52); pd.swell(2.6,12,0,60); cb.swell(14,25,62,80); lo.swell(16,25,52,96,p=1.6); pd.swell(12,25,60,74)
def solo(t,notes,bend=True,base=88):
    """一句旋律：(拍长, 音, 力度)，带揉弦和气息起伏"""
    for d,m,v in notes:
        if m: 
            base.note if False else None
        t+=d*.625
def line(k,t,notes,leg=1.04,vib=True,peak=112,lowv=62):
    for d,m,v in notes:
        L=d*.625
        if m:
            k.note(t,L*leg,m,v,.008); st=max(.03,L/14)
            for x in np.arange(0,L,st): u=x/L; k.cc(t+x,11,lowv+(peak-lowv)*np.sin(np.pi*min(1,.18+.82*u))**.7*(v/100)); 
            if vib and L>.5:
                for x in np.arange(0,L,.08): k.cc(t+x,1,0 if x<.28 else min(58,(x-.28)*85))
            else: k.cc(t,1,0)
        t+=L
    return t
line(sh,5.0,[(1.5,'A4',72),(.5,'C5',74),(2.0,'D5',84)],1.0)
line(sh,B(5,2.5),[(.5,'A4',70),(1.0,'G4',72),(1.0,'F4',70),(1.5,'D4',76)],1.0); line(sh,B(7,1),[(1,'F4',72),(1,'G4',78),(1.5,'A4',84),(.5,'C5',80),(2.5,'D5',92)],1.0)
for bar,beat,m,v in((3,2,'D3',58),(3,4,'A3',52),(4,2,'F3',56),(4,4.5,'D4',50),(5,3,'G3',60),(6,1,'D2',74),(6,1.02,'D3',66),(6,4,'Bb2',62),(7,1,'G2',68),(7,2.5,'D3',56),(7,4,'G3',56),(8,1,'A2',74),(8,2,'E3',58),(8,3,'A3',62),(8,4,'D4',62),(9,1,'A2',80),(9,1.5,'D3',62),(9,2,'E3',66),(9,2.5,'A3',68),(9,3,'D4',72),(9,3.5,'E4',74),(9,4,'A4',78),(9,4.25,'C5',78),(9,4.5,'D5',82),(9,4.75,'E5',84)): kt.note(B(bar,beat),1.8,m,v,.004)
tr.cc(0,11,0); tr.chord(B(8,2),B(10)-B(8,2)-.03,'A3 D4 E4',72); tr.swell(B(8,2),B(10),4,112,p=1.8)
for q in range(30): tp.note(B(9,1)+1.0+q*.05,.2,'A2',22+2.4*q,.002)
# ---- 二、破晓 ----
CH={10:'D2 A2 D3 A3 E4',11:'Bb1 F2 D3 Bb3 F4',12:'F2 C3 F3 A3 C4 G4',13:'C2 G2 E3 G3 C4 E4'}
for bar,c in CH.items():
    L=2.5 if bar<13 else 1.25; a=c.split(); lo.chord(B(bar),L*1.03,a[:3],92); vl2.chord(B(bar),L*1.03,a[2:],84); ch.chord(B(bar),L*1.02,a[-2:],62); cb.note(B(bar),L*1.02,a[0],96); k=(bar-10)
    for x,p0,p1 in((lo,74,112),(vl2,66,116),(ch,50,96),(cb,86,112)): x.swell(B(bar),B(bar)+L,p0+4*k,min(127,p1+2*k))
line(hn,B(10),[(2,'D4',92),(2,'A4',98),(1.5,'G4',96),(.5,'F4',90),(2,'G4',96),(2,'A4',98),(1,'C5',102),(1,'D5',104),(2,'E5',106)],1.02,False,122,86)
line(ce,B(10),[(2,'D3',84),(2,'A3',90),(1.5,'G3',88),(.5,'F3',84),(2,'G3',88),(2,'A3',90),(1,'C4',94),(1,'D4',96),(2,'E4',100)],1.03,True,120,80)
# ---- 三、层层 ----
def ost(a,b_,chs,v=74):
    pat=[0,0,2,0,1,0,2,1]
    t=a; i=0
    while t<b_-.01:
        bar=int(t/2.5+1e-6); c=[n(x) for x in chs[bar].split()]; k=int(round((t-bar*2.5)/.3125)); sp.note(t,.20,c[pat[k%8]],v+(22 if k in(0,3,6) else 0),.004); sp.note(t,.20,c[pat[k%8]]+12,v-14+(18 if k in(0,3,6) else 0),.006); t+=.3125
O1={13:'D2 F2 A2',14:'D2 F2 A2',15:'Bb1 D2 F2',16:'F2 A2 C3',17:'C2 E2 G2',18:'G1 Bb1 D2'}; O2={21:'Bb1 D2 F2',22:'A1 C2 F2',23:'G1 Bb1 D2',24:'D2 F2 A2',25:'A1 D2 E2'}
ost(B(13,3),B(19),O1,70); ost(B(21),B(26),O2,86)
C1={14:'D3 A3 D4 F4',15:'Bb2 F3 D4 F4',16:'F3 A3 C4 F4',17:'C3 G3 C4 E4',18:'G2 D3 Bb3 D4'}
for bar,c in C1.items(): a=c.split(); lo.chord(B(bar),2.52,a[:2],72); vl2.chord(B(bar),2.52,a[1:],66); cb.note(B(bar),2.5,n(a[0])-12,92); [x.swell(B(bar),B(bar)+2.5,72,98) for x in(lo,vl2,cb)]
ch.cc(B(13,3),11,70)
th=[(2,'D5',92),(2,'A5',100),(1.5,'G5',98),(.5,'F5',92),(2,'G5',98),(2,'A5',98),(1,'C6',104),(1,'D6',108),(3,'C6',106),(1,'A5',98),(1.5,'Bb5',98),(.5,'A5',94),(1,'G5',96),(1,'D5',92)]
line(vl,B(14),th,1.03,True,124,88); line(er,B(14),[(d,(m[:-1]+str(int(m[-1])-1)) if m else m,v) for d,m,v in th],1.02,True,120,84)
for bar,ms in((14,'D3 A3'),(15,'Bb2 F3'),(16,'F3 C4'),(17,'C3 G3'),(18,'G3 D4')): hn.chord(B(bar),1.1,ms,76); hn.chord(B(bar,3.5),.8,ms,66); hn.swell(B(bar),B(bar)+2.4,84,104)
# ---- 四、井道 ----
for bar,c in((19,'Bb2 F3 D4 A4'),(20,'C3 G3 D4 E4 A4')): a=c.split(); vl2.chord(B(bar),2.55,a[1:],50); pd.chord(B(bar),2.6,a,60); ch.chord(B(bar),2.5,a[2:],56); cb.note(B(bar),2.5,n(a[0])-12,60)
for x in(vl2,ch): x.swell(B(19),B(20,3),44,70); x.swell(B(20,3),B(21),70,118,p=1.4)
pd.cc(B(19),11,92); cb.swell(B(19),B(21),60,96)
ar={19:['Bb3','D4','F4','A4','C5','D5','F5','A5'],20:['C4','E4','G4','A4','D5','E5','G5','A5']}
for bar,a in ar.items():
    for q in range(16): m=a[q%8] if (q//8)%2==0 else a[7-q%8]; hp.note(B(bar)+q*.15625,1.4,m,56+1.2*q+(10 if q%4==0 else 0),.004); (q%2==0) and cl.note(B(bar)+q*.15625+.005,1.0,n(m)+12,42+q,.004)
line(sh,B(19,1.5),[(1.5,'D5',74),(1,'F5',80),(2,'A5',86),(1,'G5',80),(1.5,'E5',82)],1.0)
tr.chord(B(20,2),B(21)-B(20,2)-.03,'C4 G4 D5',76); tr.swell(B(20,2),B(21),6,120,p=1.7)
for q in range(20): tp.note(B(20,1)+1.25+q*.0625,.2,'C3',20+3.8*q,.002)
# ---- 五、封顶 ----
C2={21:'Bb2 F3 Bb3 D4 F4',22:'A2 F3 A3 C4 F4',23:'G2 D3 G3 Bb3 F4',24:'D3 A3 D4 F4 A4',25:'A2 E3 A3 D4 E4'}
for bar,c in C2.items(): a=c.split(); lo.chord(B(bar),2.52,a[:3],96); vl2.chord(B(bar),2.52,a[2:],92); cb.note(B(bar),2.5,n(a[0])-12,108); ch.chord(B(bar),2.5,a[2:],88); br.chord(B(bar),1.15,a[:4],82); br.chord(B(bar,3.5),.85,a[:4],74); [x.swell(B(bar),B(bar)+2.5,94,120) for x in(lo,vl2,cb,ch,br)]
c2=[(2,'D6',108),(1,'F6',112),(1,'D6',106),(1.5,'C6',108),(.5,'A5',102),(2,'C6',108),(1,'D6',108),(1,'F6',112),(1,'G6',116),(1,'F6',112),(3,'A6',120),(1,'F6',112),(2,'D6',112),(2,'E6',118)]
line(vl,B(21),c2,1.03,True,127,98); lower=lambda k:[(d,n(m)-12*k,v) for d,m,v in c2]; line(hn,B(21),lower(2),1.02,False,127,104); line(er,B(21),lower(1),1.02,True,124,92)
for q in range(26): tp.note(B(25,1)+1.25+q*.048,.2,'A2',30+3.4*q,.002)
tr.chord(B(25,1),2.45,'A4 D5 E5',88); tr.swell(B(25),B(26),40,125,p=1.6)
# ---- 六、塔刹：转 D 大调 ----
vl2.chord(B(26),5.0,'F#4 A4 D5',58); vl.chord(B(26),5.0,'A5 E6',44); pd.chord(B(26),5.2,'D3 A3 F#4',66); cb.note(B(26),5.0,'D2',70); lo.chord(B(26),5.0,'D2 A2',62)
for x,a,b_ in((vl2,40,74),(vl,28,66),(pd,74,100),(cb,56,80),(lo,44,76)): x.swell(B(26),B(27,3),a,b_); x.swell(B(27,3),B(28),b_,min(127,b_+44),p=1.5)
# ---- 七、落成：全奏 ----
C3={28:('D2 A2 D3 F#3','F#4 A4 D5 F#5',2.5),29:('G1 D2 G2 B2','D4 G4 B4 D5',2.5),30:('A1 E2 A2 D3','D4 E4 A4 D5',1.6)}
for bar,(a,c,L) in C3.items(): lo.chord(B(bar),L*1.02,a,100); vl2.chord(B(bar),L*1.02,c,96); ch.chord(B(bar),L*1.02,c,94); br.chord(B(bar),L*.98,a,86); cb.note(B(bar),L,a.split()[0],112); [x.swell(B(bar),B(bar)+L,122 if bar==28 else 104,104 if bar==28 else 116) for x in(lo,vl2,ch,br,cb)]
fin=[(2,'D5',112),(2,'A5',118),(1.5,'B5',114),(.5,'A5',108),(2,'G5',112),(1,'A5',112),(1.6,'D6',116)]
line(vl,B(28),fin,1.03,True,127,100); line(hn,B(28),[(d,n(m)-12,v) for d,m,v in fin],1.02,False,127,106); line(er,B(28),[(d,n(m)-12,v) for d,m,v in fin],1.02,True,122,92); vl.swell(B(30,2.2),B(30,3),118,40)
# ---- 八、九百七十年：流水一样的十六分音符 ----
S0=B(30,3); H=[('D','D4 F4 A4 D5 F5 A5'),('Bb','Bb3 D4 F4 Bb4 D5 F5'),('G','G3 Bb3 D4 G4 Bb4 D5'),('F','F3 A3 C4 F4 A4 C5'),('C','C4 E4 G4 C5 E5 G5')]; pt=[0,2,3,1,4,2,3,5,4,2,3,1,4,3,2,1]; bs=['D2','Bb1','G1','F1','C2']
for i,(_,c) in enumerate(H):
    a=c.split(); t0=S0+2.5*i
    for q in range(16): hit=any(0<=t0+q*.15625-z<.7 for z in(80.32,83.15)); (not hit) and kt.note(t0+q*.15625,.9,a[pt[q]],52+3*i+(14 if q%4==0 else 0),.003); (q%4==0) and hp.note(t0+q*.15625,1.6,n(a[pt[q]])+12,44+3*i,.004)
    vl2.chord(t0,2.55,a[1:4],46+4*i); cb.note(t0,2.5,bs[i],58+5*i); pd.chord(t0,2.6,a[:3],54); vl2.swell(t0,t0+2.5,44+5*i,66+6*i); cb.swell(t0,t0+2.5,62+4*i,76+5*i); pd.cc(t0,11,82)
line(ce,S0,[(4,'D3',62),(4,'F3',66),(3,'G3',70),(1,'A3',70),(4,'C4',76),(4,'E3',72)],1.03,True,104,62)
for z in(80.32,83.15): tr.chord(z-.05,1.7,'C#3 D3 Ab3',84); tr.swell(z-.05,z+.25,40,122); tr.swell(z+.25,z+1.7,122,6,p=.7)
# ---- 九、它还站着 ----
I0=B(35,3); E9=[('Bb2 F3','D4 F4 A4 C5','Bb1'),('A2 F3','C4 F4 A4','A1'),('G2 D3','Bb3 D4 F4 A4','G1'),('A2 E3','D4 E4 A4','A1'),('D2 A2 D3','F#4 A4 D5 E5','D2')]
for i,(a,c,b_) in enumerate(E9):
    t0=I0+2.5*i; L=2.6 if i<4 else 5.0; lo.chord(t0,L,a,50); vl2.chord(t0,L,c,50); pd.chord(t0,L,c.split()[:3],60); cb.note(t0,L,b_,58); ch.chord(t0,L,c.split()[-2:],44)
    for x,p,q in((lo,46,66),(vl2,46,70),(ch,38,60),(cb,58,72)):
        if i<4: x.swell(t0,t0+2.5,p+2*i,q+3*i)
        else: x.swell(t0,t0+1.2,q,q+6); x.swell(t0+1.2,t0+5.0,q+6,0,p=.8)
    pd.cc(t0,11,92)
pd.swell(I0+11.5,I0+15,92,0)
line(sh,I0+.05,[(2,'A4',80),(2,'D5',88),(1.5,'C5',86),(.5,'D5',82),(2,'F5',90),(1.5,'G5',90),(.5,'F5',84),(2,'D5',86),(1.5,'E5',86),(.5,'D5',80),(2,'A4',84),(4.5,'D5',86)],1.02,True,112,60)
line(er,I0+5.05,[(2,'Bb4',54),(2,'A4',56),(2,'A4',58),(2,'E4',56),(4.5,'F#4',62)],1.03,True,84,40)
for t,m in((91.2,'D5'),(92.74,'F5'),(93.48,'A5'),(94.11,'C6'),(94.7,'F6')): cl.note(t,2.5,m,62,.0); hp.note(t+.01,2.5,n(m)-12,58,.0)
for q,m in enumerate(('D4','A4','D5','F#5','A5','D6')): hp.note(I0+10.02+q*.16,3.5,m,52-2*q,.004)
if __name__=='__main__':
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(3) as ex:
        for k,y in zip(ALL,ex.map(lambda k:k.render(),ALL)): print('%-9s 峰值 %.2f  均方根 %.1f dB'%(k.name,np.abs(y).max(),db(y)))
