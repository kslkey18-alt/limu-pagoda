// 看一眼：look.mjs 输出 选项JSON [宽 高 倍率] [页面里先执行的表达式]
import { launch } from './cdp.mjs'; const [,, out, o='{}', w=412, h=892, dpr=2, ex=''] = process.argv;
const B = await launch({ w:+w, h:+h, dpr:+dpr, url:'file:///data/user/0/cc.codroid/files/home/workspace/limu/web/index.html', opt:JSON.parse(o) });
try { await B.until('window.LM&&LM.N>0', 15000); if (ex) { await B.ev(ex); await B.sleep(80); } await B.until('LM.done===1', 9000);
  console.log(await B.ev(`JSON.stringify({开页毫秒:Math.round(LM.T),归类失败:LM.bad,画出件数:LM.LS.main.n,三角:LM.LS.main.tri,阴影三角:LM.LS.sun.tri,拆开高:LM.STR.at(-1).o1+'+'+LM.STR.at(-1).o2})`)); await B.shot(out); } catch (e) { console.log('出错', e.message); await B.shot(out); } console.log(B.logs.slice(0,8).join('\n')); await B.close(); process.exit(0);
