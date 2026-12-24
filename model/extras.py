# 塔以外的东西：地面、雨燕、人、灯笼、松树、雪片
import numpy as np, kit
from kit import Soup, lathe, cbox, extrude, surface
def ground():
    s=Soup(); R=6000.; n=[-R,-300,-80,80,300,R]
    for i in range(5):
        for j in range(5): s.quad((n[i],n[j],0),(n[i+1],n[j],0),(n[i+1],n[j+1],0),(n[i],n[j+1],0),np.array([0,0,1.]))
    return s
def bird_body():
    s=Soup(); s.add(lathe([(.0001,-.085),(.012,-.07),(.021,-.03),(.024,.01),(.019,.05),(.0001,.075)],10,60,axis='x',caps=False)); s.add(extrude([(-.07,-.006),(-.15,-.028),(-.115,0),(-.15,.028),(-.07,.006)],.004,0),np.array([[1,0,0],[0,0,1],[0,1,0.]])); return s
def bird_wing():   # 镰刀形长翼（雨燕）
    f=lambda u,v:(.030*(1-u)**.6*(.9)-.06*u**1.8+(v-.5)*.055*(1-u**1.5)+.012*np.sin(np.pi*u), .015+.205*u, .010*np.sin(np.pi*u))
    return surface(f,10,2,.0018)
def person():
    s=Soup(); s.add(lathe([(.30,0),(.27,.10),(.225,.55),(.185,.92),(.20,1.15),(.205,1.30),(.15,1.42),(.07,1.47)],24,50),np.diag([1,.78,1])); 
    for sy in(-1,1): s.add(lathe([(.10,0),(.085,.18),(.06,.45),(.055,.58)],12,50),np.array([[.95,0,.32],[0,1,0.12*sy],[-.32,0,.95]]),t=(.10,sy*.20,.80))
    return s
def head():
    s=Soup(); s.add(lathe([(.0001,-.13),(.06,-.11),(.085,-.04),(.09,.03),(.075,.09),(.04,.12),(.0001,.125)],16,60,caps=False)); s.add(lathe([(.035,-.18),(.04,-.09)],10,caps=False)); return s
def hat(): return lathe([(.30,-.02),(.305,-.012),(.17,.075),(.05,.15),(.0001,.17)],28,40)
def lantern():
    s=Soup(); s.add(lathe([(.07,-.16),(.12,-.13),(.145,-.05),(.148,.03),(.125,.11),(.07,.15)],20,60)); return s
def lantern_cap():
    s=Soup(); s.add(lathe([(.075,.15),(.08,.17),(.03,.19),(.006,.2),(.006,.42)],12,40)); s.add(lathe([(.075,-.19),(.08,-.16)],12)); return s
def pine(seed):
    r=np.random.default_rng(seed); s=Soup(); H=1.0
    n=26; 
    for i in range(n):
        t=i/(n-1); z=.16+.80*t; R=(.27*(1-t)**.85+.015)*(1+.15*r.normal()); k=int(9-4*t)
        for j in range(k):
            a=2*np.pi*(j+r.random()*.8)/k+i*2.4; L=R*(.75+.4*r.random()); d=np.array([np.cos(a),np.sin(a),0]); q=np.array([-np.sin(a),np.cos(a),0]); dr=-.35-.25*(1-t)+.15*r.random(); w=L*.30
            p0=np.array([0,0,z]); 
            for m in range(3):
                b=p0+d*L*(.12+.27*m)+np.array([0,0,dr*L*(.1+.27*m)]); c=p0+d*L*(.50+.27*m)+np.array([0,0,dr*L*(.42+.30*m)]); ww=w*(1-.22*m); up=np.array([0,0,.05*L])
                s.tri(b+up,c+q*ww-up*1.4,c+d*L*.13+up*.3); s.tri(b+up,c+d*L*.13+up*.3,c-q*ww-up*1.4); s.tri(b-up*.6,c+q*ww-up*1.8,c-q*ww-up*1.8)
    s.add(lathe([(.017,0),(.011,.5),(.002,.97)],7)); return s
def trunk(): return lathe([(.017,0),(.011,.5),(.002,.97)],7)
def flake(): return cbox(1,1,1,0)
ALL=[('地面',ground),('燕身',bird_body),('燕翼',bird_wing),('人',person),('头',head),('斗笠',hat),('灯笼',lantern),('灯笼盖',lantern_cap),('松0',lambda:pine(1)),('松1',lambda:pine(2)),('松2',lambda:pine(3)),('雪片',flake)]
