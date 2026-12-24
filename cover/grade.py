# 调色：压住远山的黄绿、天空往青蓝推、塔身提亮一点，再轻微锐化
import numpy as np,sys
from PIL import Image,ImageFilter
def grade(src,dst,lift=1.06):
    a=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)/255; r,g,b=a[...,0],a[...,1],a[...,2]
    w=np.clip((g-b)/.10,0,1)*np.clip(1-(r-g)/.10,0,1); g=g*(1-.085*w); r=r*(1+.06*w)                     # 黄绿 → 暖金
    s=np.clip((b-r)/.12,0,1); r=r*(1-.16*s); g=g*(1+.045*s); b=b*(1+.05*s)                                # 蓝里去紫
    a=np.stack([r,g,b],2); l=a@np.array([.30,.59,.11],np.float32); k=np.clip((a[...,0]-a[...,2])/.25,0,1)*np.clip((l-.12)/.3,0,1); a=a*(1+(lift-1+.07*k)[...,None])  # 暖色高光再亮一点
    a=np.clip(a,0,1.15); x=np.clip(a,0,1); a=x+.10*(x-.5)*4*x*(1-x)*1.2; im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)); im.filter(ImageFilter.UnsharpMask(1.2,45,2)).save(dst)
if __name__=='__main__':
    for n in('16x9','4x3'): grade('F%s_01.png'%n,'G%s.png'%n)
