# 字幕层：在成片画面上直接合成。所有数字都来自时间表和模型，不是写死的
from shots import *
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from functools import lru_cache
W,H=1920,1080; TOTAL=108.0
CJK='/system/fonts/NotoSerifCJK-Regular.ttc'; LAT='/system/fonts/NotoSerif-Regular.ttf'
@lru_cache(None)
def font(sz,lat=False): return ImageFont.truetype(LAT,sz) if lat else ImageFont.truetype(CJK,sz,index=2)
@lru_cache(4096)
def mask(txt,sz,sp=0,vert=False,lat=False,sh=1.0):
    """文字的亮层与阴影层（浮点 0..1），带边距"""
    f=font(sz,lat); pad=int(sz*.9)+14; asc,des=f.getmetrics()
    if vert: w=sz; h=sum(sz+sp for _ in txt)-sp; im=Image.new('L',(w+2*pad,h+2*pad)); d=ImageDraw.Draw(im); y=pad
    else: ws=[f.getlength(c) for c in txt]; w=int(sum(ws)+sp*(len(txt)-1)); h=asc+des; im=Image.new('L',(w+2*pad,h+2*pad)); d=ImageDraw.Draw(im); x=pad
    for c in txt:
        if vert: d.text((pad+(sz-f.getlength(c))/2,y+(sz-asc-des)/2),c,font=f,fill=255); y+=sz+sp
        else: d.text((x,pad),c,font=f,fill=255); x+=f.getlength(c)+sp
    a=np.asarray(im,np.float32)/255; b=np.asarray(im.filter(ImageFilter.GaussianBlur(max(3,sz*.16))),np.float32)/255; c=np.asarray(im.filter(ImageFilter.GaussianBlur(max(1.5,sz*.035))),np.float32)/255
    return a,np.clip(b*1.15+c*.5,0,1)*sh,pad,w,h
def blend(im,x,y,a,s,k,col=(1.,.985,.95),shade=.50):
    x,y=int(round(x)),int(round(y)); h,w=a.shape; x0,y0,x1,y1=max(0,x),max(0,y),min(W,x+w),min(H,y+h)
    if x1<=x0 or y1<=y0 or k<=.003: return
    A=a[y0-y:y1-y,x0-x:x1-x,None]*k; S=s[y0-y:y1-y,x0-x:x1-x,None]*k*shade; r=im[y0:y1,x0:x1]; r*=1-S; r+=(np.array(col,np.float32)*255-r)*A
def text(im,x,y,txt,sz,k,sp=0,anchor='l',vert=False,lat=False,col=(1.,.985,.95),shade=.5):
    a,s,p,w,h=mask(txt,sz,sp,vert,lat); ox={'l':0,'c':-w/2,'r':-w}[anchor]; blend(im,x+ox-p,y-p,a,s,k,col,shade); return w,h
def fade(t,a,b,i=.5,o=.5): return float(ease((t-a)/i)*(1-ease((t-(b-o))/o))) if a<t<b else 0.
def line(im,x0,y0,x1,y1,k,wd=1.5,col=(1.,.985,.95)):
    n=int(max(abs(x1-x0),abs(y1-y0))*2)+1; xs=np.linspace(x0,x1,n); ys=np.linspace(y0,y1,n); buf={}
    bx0,by0,bx1,by1=int(min(x0,x1))-3,int(min(y0,y1))-3,int(max(x0,x1))+4,int(max(y0,y1))+4; bx0,by0=max(bx0,0),max(by0,0); bx1,by1=min(bx1,W),min(by1,H)
    if bx1<=bx0 or by1<=by0: return
    yy,xx=np.mgrid[by0:by1,bx0:bx1]; dx,dy=x1-x0,y1-y0; L2=dx*dx+dy*dy+1e-6; u=np.clip(((xx-x0)*dx+(yy-y0)*dy)/L2,0,1); d=np.hypot(xx-x0-u*dx,yy-y0-u*dy); a=np.clip(wd/2+.5-d,0,1).astype(np.float32); s=np.exp(-(d/4.)**2).astype(np.float32); r=im[by0:by1,bx0:bx1]; r*=1-s[...,None]*k*.35; r+=(np.array(col,np.float32)*255-r)*(a*k*.85)[...,None]
def proj(p,t):
    S=state(t)[1]; c=np.asarray(S['pos'],float); F=unit(np.asarray(S['tgt'],float)-c); R=unit(np.cross(F,[0,0,1.])); U=np.cross(R,F); d=np.asarray(p,float)-c; z=d@F; f=H/2/np.tan(np.radians(S['fov'])/2); return W/2+d@R/z*f,H/2-d@U/z*f
PY={'栌斗':'lú dǒu','泥道栱':'ní dào gǒng','华栱':'huá gǒng','交互斗':'jiāo hù dǒu','散斗':'sàn dǒu','慢栱':'màn gǒng','瓜子栱':'guā zǐ gǒng','下昂':'xià áng','令栱':'lìng gǒng','耍头':'shuǎ tóu','替木':'tì mù'}
from anchors import LAB
AN=np.load(ROOT+'film/anchors.npy')     # 锚点由 anchors.py 算出并做过遮挡检测
cnt=np.sort(SC.land); 
def count(t): return int(np.searchsorted(cnt,t,'right'))
CNT_IN,CNT_OUT=27.4,71.0
# 年份计数微调（最多 0.2 秒）：三件大事的字幕出现时，计数正好走到那一年
_tt=np.linspace(76.25,88.25,24001); YD=PchipInterpolator([70,76.25]+[q for q,_ in((QK[0],1305),(QK[1],1626),(WAR,1926))]+[88.25,95],[0,0]+[q-float(np.interp(y,YR(_tt),_tt)) for q,y in((QK[0],1305),(QK[1],1626),(WAR,1926))]+[0,0])
CR=[('立　木',72,18),('',22,0),('九万九千九百七十四个构件，逐件立起',34,8),('参照应县佛宫寺释迦塔，艺术复原，非测绘',28,6),('',16,0),('建模、渲染、配乐，全部由代码在一部手机上完成',28,6)]
def overlay(im,t):
    k=fade(t,3.7,6.9,.9,.7)
    if k: text(im,150,860,'一块木头。',58,k,14)
    for (name,_,a,b,(lx,ly),ax),p0 in zip(LAB,AN):
        k=fade(t,a,b,.3,.35)
        if k:
            x,y=proj(p0,t); g=float(ease5((t-a)/.45)); w=66*len(name)+20; ex=lx if ax=='l' else lx; far=lx+w if ax=='l' else lx-w; near=lx-10 if ax=='l' else lx+10
            if abs(far-x)<abs(near-x): near,far=far,near      # 引线从靠近零件的那一头出去，不穿过文字
            line(im,x,y,x+(near-x)*g,y+(ly-y)*g,k*.9,1.8); line(im,near,ly,near+(far-near)*g,ly,k*g*.9,1.8); q=np.hypot(*(np.mgrid[-6:7,-6:7])); xi,yi=int(round(x)),int(round(y))
            if 8<xi<W-8 and 8<yi<H-8: A=(np.clip(4.2-q,0,1)*k)[...,None].astype(np.float32); r=im[yi-6:yi+7,xi-6:xi+7]; r+=(np.array([255,250,242],np.float32)-r)*A
            text(im,lx,ly-70,name,50,k*g,10,ax); text(im,lx,ly+10,PY[name],27,k*g*.9,1,ax,lat=True)
    k=fade(t,22.5,24.95,.5,.3)
    if k: text(im,150,800,'一组斗栱。',54,k,14)
    k=fade(t,26.7,30.2,.7,.7)
    if k: text(im,150,890,'这样的，还有五百九十九组。',54,k,12,shade=.62)
    k=fade(t,CNT_IN,CNT_OUT,.8,.8)
    if k:
        n=f'{count(t):,}'; w,_=text(im,W-104,944,'件',30,k*.95,0,'r',shade=.65); text(im,W-104-w-14,924,n,54,k,2,'r',lat=True,shade=.65); text(im,W-104,880,'已落位',26,k*.9,8,'r',shade=.65)
    # 片名：竖排，落在左侧天空里
    k=fade(t,71.9,76.0,.9,.6)
    if k:
        d=6*(1-ease5((t-71.9)/2.2)); text(im,330,250-d,'立木',150,k,46,'l',True); k2=fade(t,72.8,76.0,.8,.6); text(im,280,272,'辽清宁二年　一〇五六',28,k2*.95,10,'l',True)
        s=ease((t-73.5)/.35)*k
        if s>0: seal(im,345,640,s)
    # 年份
    k=fade(t,76.45,88.6,.4,.7)
    if k:
        y=int(round(YR(t-YD(t)))); yy_,xx_=np.mgrid[0:560,0:900]; q=(k*.30*np.exp(-(((xx_-330)/360.)**2+((yy_-215)/185.)**2))*ease((900-xx_)/380.)*ease((560-yy_)/200.)).astype(np.float32)[...,None]; im[0:560,0:900]*=1-q
        text(im,140,96,str(y),132,k,4,'l',lat=True,shade=.6)
        for q,yy,l1,l2,e in((QK[0],1305,'怀仁地震','6.5 级，震中约三十公里外',2.35),(QK[1],1626,'灵丘地震','7 级',2.25),(WAR,1926,'炮击','中弹二百余发',2.4)):
            k3=fade(t,q-.02,q+e,.12,.5)
            if k3: text(im,150,290,f'{yy}　{l1}',50,k3,8,'l',shade=.65); text(im,150,366,l2,32,k3*.95,5,'l',shade=.65)
    k=fade(t,91.0,94.6,.9,.9)
    if k: text(im,150,880,'木头会老。',56,k,14)
    k=fade(t,96.3,101.4,1.1,1.0)
    if k: text(im,150,880,'它还站着。',56,k,14)
    k=fade(t,104.15,107.75,.5,.9)
    if k:
        hs=[h*1.5 for _,h,_ in CR]; y=H/2-sum(hs)/2
        for (s,z,sp),h in zip(CR,hs):
            if s: text(im,W/2,y,s,z,k*(1 if z>50 else .82),sp,'c')
            y+=h
@lru_cache(1)
def seal_img():
    n=92; r=np.random.default_rng(4); im=Image.new('L',(n+40,n+40)); d=ImageDraw.Draw(im); d.rounded_rectangle((20,20,20+n,20+n),7,fill=255); f=font(40)
    for i,c in enumerate('木塔'): d.text((20+(n-f.getlength(c))/2,20+3+i*40-9),c,font=f,fill=0)
    a=np.asarray(im,np.float32)/255; g=np.asarray(Image.fromarray((r.random((34,34))*255).astype(np.uint8)).resize((n+40,n+40),Image.BICUBIC),np.float32)/255; g2=r.random(a.shape); a=a*np.clip(1.25-.9*(g>.80)*(.5+g2),0,1); return np.clip(a,0,1)
def seal(im,x,y,k): a=seal_img(); blend(im,x,y,a,a*0,k*.92,(.74,.13,.09),0)
if __name__=='__main__':
    # 样张：titles.py 时刻...（底图用低采样渲染）
    ts=[float(x) for x in sys.argv[1:]]; J=Job(1920,1080,bounces=2)
    for t in ts: pack(min(t,103.9),min(t,103.9)+.01,J,8,1,3,1)
    run(ROOT+'film/inst.bin',J,ROOT+'test/ov_%02d.png'); 
    for i,t in enumerate(ts):
        p=ROOT+'test/ov_%02d.png'%(i+1); im=np.asarray(Image.open(p).convert('RGB'),np.float32).copy()
        if t>=104: im[:]=0
        overlay(im,t); Image.fromarray(np.clip(im,0,255).astype(np.uint8)).save(ROOT+'test/ov_%.2f.png'%t); os.remove(p)
