# 封面专用机位：同一套渲染器、同一座塔。view() 描述一张，shoot() 渲染，sheet() 拼小样
import sys; sys.path.insert(0,'/data/user/0/cc.codroid/files/home/workspace/limu/film')
from shots import *
C=ROOT+'cover/'
def view(t,az,r,z,tz,fov,off=0.,env=gold,post={},roll=0,ap=0.,focus=None,lamps=None,bell=.6,dyn=None):
    """off：塔往画面右边挪多少米（镜头整体平移，不歪）"""
    a=np.radians(az); R=np.array([-np.sin(a),np.cos(a),0]); s=-off*R
    return dict(t=t,pos=cyl(az,r,z)+s,tgt=np.array([0,0,tz])+s,fov=fov,env=env,post=post,roll=roll,ap=ap,focus=focus,lamps=lamps,bell=bell,dyn=dyn)
def shoot(vs,out,W=960,H=540,spp=16,sub=1,dn=4,ind=1,shut=.30,bounces=4,inst=None):
    J=Job(W,H,bounces=bounces)
    for v in vs:
        t=v['t']; g=lambda q: params(v['pos'],v['tgt'],v['fov'],{**v['env'],'wind':q},focus=v['focus'],ap=v['ap'],t=q,roll=v['roll'])
        J.frame(g(t),g(t),t,t+shut/24,spp=spp,sub=sub,lamps=v['lamps'],dyn=v['dyn'],bell=v['bell'],dn=dn,post={**dict(exposure=.48,bloom=.45),**v['post']},ind=ind,ex=extras(v['env']))
    run(inst or ROOT+'film/inst.bin',J,C+out+'_%02d.png',verbose=False)
def sheet(fs,out,cols=3,w=500,labels=None):
    from PIL import Image,ImageDraw
    im=[Image.open(C+f).convert('RGB') for f in fs]; h=round(w*im[0].height/im[0].width); n=len(im); S=Image.new('RGB',(cols*w,-(-n//cols)*h))
    for i,x in enumerate(im): S.paste(x.resize((w,h),3),(i%cols*w,i//cols*h)); ImageDraw.Draw(S).text((i%cols*w+8,i//cols*h+6),str(labels[i] if labels else i+1),fill=(255,255,0))
    S.save(C+out,quality=92)
G=lambda az,el,**k:{**gold,'sun':(az,el),'fogs':.0011,'fogh':26,**k}
