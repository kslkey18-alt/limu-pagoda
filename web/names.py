# 给每个零件归名：由零件形状名、类别、位置推出《营造法式》里的叫法
from prep import *
cats=meta['cats']; cat=Q[:,2].astype(int); lvl=np.round(Q[:,3],1); grp=Q[:,7].astype(int); kind=Q[:,5].astype(int); mat=Q[:,1].astype(int); P=M[:,:,3].astype(float); rad=np.hypot(P[:,0],P[:,1]); C={k:i for i,k in enumerate(cats)}; nm=np.array(names,dtype=object)[mid]
sub=np.full(len(M),'',dtype=object); is_=lambda c:cat==C[c]; pre=lambda s:np.array([n.startswith(s) for n in names])[mid]; eq=lambda s:nm==s
def put(w,n): w=w&(sub==''); sub[w]=n
put(pre('石板'),'铺地石板'); put(pre('象眼'),'象眼石'); put(is_('台基'),'台基石'); put(is_('柱础'),'柱础')
frac=np.abs(lvl-np.floor(lvl)-.5)<.05
put(eq('雷公柱'),'雷公柱'); put(is_('立柱')&frac,'平座柱'); put(is_('立柱')&(rad<6),'内柱'); put(is_('立柱')&(rad>14.5),'副阶柱'); put(is_('立柱'),'檐柱')
sz=np.array([np.ptp(m[0],axis=0) for m in L[0]])[mid]; put(is_('阑额')&(np.abs(sz[:,2]-.17)<.004)&(sz[:,1]>.3),'普拍枋'); put(is_('阑额')&(np.abs(sz[:,2]-.2)<.004),'地栿'); put(is_('阑额'),'阑额')
put(eq('角栌斗'),'角栌斗'); put(is_('栌斗'),'栌斗')
# 栱：长度（分°）与离柱缝远近
import re; ln=np.array([float(re.match(r'gong([\d.]+)',n).group(1)) if n.startswith('gong') else 0 for n in names])[mid]
ax={}; w=is_('栌斗'); ax=np.zeros((grp.max()+1,3)); ax[grp[w]]=P[w]; off=np.hypot(*(P-ax[grp])[:,:2].T)/.017
put(is_('横栱')&(ln==62)&(off<8),'泥道栱'); put(is_('横栱')&(ln==62),'瓜子栱'); put(is_('横栱')&(ln==92),'慢栱'); put(is_('横栱')&(ln==72),'令栱')
print('华栱长度',{x:int((is_('华栱')&(ln==x)).sum()) for x in np.unique(ln[is_('华栱')])})
put(is_('华栱')&np.isin(ln,[97.2,165]),'斜华栱'); put(is_('华栱')&np.isin(ln,[78,139,143,195]),'角华栱'); put(is_('华栱'),'华栱')
put(eq('散斗'),'散斗'); put(eq('交互斗'),'交互斗'); put(is_('下昂')&np.array(['k1.08' in n for n in names])[mid],'角昂'); put(is_('下昂'),'下昂'); put(is_('耍头'),'耍头')
put(eq('替木'),'替木'); put(is_('枋')&(mat==9),'雁翅板'); hx=np.stack([np.cos(np.arange(8)*np.pi/4),np.sin(np.arange(8)*np.pi/4)],1); ap=(P[:,:2]@hx.T).max(1)
wall=np.zeros(len(M),bool)
for a in (15.1,11.85,11.35,11.3,10.85,10.8,10.35,10.3,9.85,9.8,5.1): wall|=np.abs(ap-a)<.03
put(is_('枋')&wall,'柱头枋'); put(is_('枋'),'罗汉枋')
put(is_('梁')&frac,'楞木'); put(is_('梁')&(np.abs(M[:,2,0])>.9),'蜀柱'); put(is_('梁')&(ap<16)&np.isin(np.round(sz[:,1],2),[.24,.26])&np.isin(np.round(sz[:,2],2),[.36,.38,.40])&(rad>5),'乳栿'); put(is_('梁'),'草栿')
for k in '楼板 檐椽 飞椽 望板 铁链 斜撑 槫 墙'.split(): put(is_(k),k)
put(pre('大角梁'),'大角梁'); put(pre('子角梁'),'子角梁'); put(is_('角梁'),'续角梁'); put(eq('重唇板瓦'),'重唇板瓦'); put(is_('板瓦'),'板瓦'); put(eq('瓦当'),'勾头瓦'); put(is_('筒瓦'),'筒瓦')
put(eq('套兽'),'套兽'); put(eq('蹲兽'),'蹲兽'); put(is_('屋脊')&(np.abs(M[:,2,0])<.03),'围脊'); put(is_('屋脊'),'戗脊')
put(eq('望柱')|eq('角望柱'),'望柱'); put(pre('勾片'),'勾片栏板'); put(eq('瘿项'),'瘿项'); put(is_('勾栏')&(np.abs(sz[:,2]-.085)<.004),'寻杖'); put(is_('勾栏')&(np.abs(sz[:,2]-.07)<.004),'盆唇'); put(is_('勾栏'),'栏杆地栿')
put(pre('格子门'),'格子门'); put(pre('直棂窗'),'直棂窗'); put(eq('大门'),'大门'); put(eq('纸'),'窗纸'); put(is_('门窗'),'立颊')
put(pre('砖座'),'砖砌刹座'); put(pre('相轮'),'相轮'); put(eq('莲瓣'),'仰莲'); put(is_('塔刹'),'?') ; w=sub=='?'; sub[w]=nm[w]
put(eq('铃舌'),'铃舌'); put(is_('风铃'),'风铃')
assert (sub!='').all(); SUB=sorted(set(sub),key=lambda s:(cat[sub==s].min(),-(sub==s).sum())); sid=np.array([SUB.index(s) for s in sub])
if __name__=='__main__':
    print(len(SUB),'种叫法'); print('  '.join('%s%d'%(s,(sub==s).sum()) for s in SUB))
