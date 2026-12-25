(() => {
/* 四个开场页共用：滚动进度、主循环、返回主页 */
const root = document.documentElement, $ = (q, e = document) => e.querySelector(q);
const clamp = (x, a = 0, b = 1) => x < a ? a : x > b ? b : x, ramp = (x, a, b) => clamp((x - a) / (b - a)), soft = x => x * x * (3 - 2 * x), mix = (a, b, t) => a + (b - a) * t, follow = (dt, k) => 1 - Math.exp(-dt * k);
const on = (e, v) => { if (e.classList.contains('on') !== !!v) e.classList.toggle('on'); };
/* 从主页的卡片点进来的：画面已经在位，文字淡入就行；返回时退回去，卡片会缩回原处 */
const FROM = (() => { try { const u = new URL(document.referrer); return u.origin === location.origin && u.pathname === '/'; } catch { return false; } })();
$('.back').addEventListener('click', e => { if (FROM && history.length > 1) { e.preventDefault(); history.back(); } });
for (const t of ['pageswap', 'pagereveal']) addEventListener(t, e => { for (const k of ['ready', 'finished', 'updateCallbackDone']) e.viewTransition?.[k].catch(() => {}); }); // 另一头不支持过渡时，安静地直接换页
if (!root.classList.contains('js')) return;
$('.top').addEventListener('click', e => { e.preventDefault(); scrollTo({ top: 0, behavior: 'smooth' }); });
const pin = $('.pin'), act = $('.act'), bar = $('.bar'), skip = $('.skip'), hint = $('.hint'), fine = matchMedia('(pointer:fine)').matches;
let L = 1, W = 1, H = 1, y = scrollY, s = 0, still = 0, last = performance.now(), size = () => {}, draw = () => {};
function measure() { L = pin.offsetHeight; W = root.clientWidth; H = innerHeight; size(); }
function tick(now) {
  requestAnimationFrame(tick); const gap = now - last; last = now; const dt = clamp(gap / 1000, 0, .05), d = scrollY - y; if (Math.abs(d) < .4) { y = scrollY; still += dt; } else { y += d * follow(dt, fine ? 13 : 26); still = 0; }
  s = y / L; bar.classList.toggle('off', scrollY > act.offsetHeight - L + 12); draw(dt, gap, now); // s：已经往下滑了几屏
}
const start = () => { measure(); addEventListener('resize', measure); addEventListener('load', measure); y = scrollY; s = y / L; requestAnimationFrame(tick); };

/* ---------- 立木：先散开，再由滚动一件件搭回去 ---------- */
const COUNT = /* 每一帧立起来的件数 */ [0,106,752,1973,3105,3900,3900,3900,3914,3936,3958,3978,3994,4047,4120,4243,4466,4719,4991,5257,5514,5799,6088,6421,6839,7373,8209,10711,16047,21423,28457,32591,35935,38453,40154,40540,41053,44617,50852,53960,54273,55623,56647,56891,58592,63846,67823,68333,69028,70008,70204,70876,74844,78880,79580,79968,80195,81103,81736,81925,82733,87256,93612,98161,98517,98530,98554,98557,98559,98561,99198,99922,99974], STAGE = /* 换工序的帧号 */ [[0,"一片空地"],[1,"砌台基"],[8,"底层 立柱架枋"],[15,"底层 叠斗栱"],[24,"底层 架梁"],[26,"底层 钉望板"],[27,"底层 铺瓦"],[30,"二层平座 叠斗栱"],[31,"二层平座 架梁"],[32,"二层 立柱架枋"],[33,"二层 叠斗栱"],[35,"二层屋檐 布椽"],[36,"二层屋檐 钉望板"],[37,"二层屋檐 铺瓦"],[39,"三层平座 装栏杆"],[40,"三层 叠斗栱"],[43,"三层屋檐 布椽"],[44,"三层屋檐 铺瓦"],[46,"四层平座 架梁"],[47,"四层 立柱架枋"],[48,"四层 叠斗栱"],[49,"四层 立柱架枋"],[50,"四层屋檐 布椽"],[51,"四层屋檐 铺瓦"],[54,"五层平座 铺楼板"],[55,"五层平座 装栏杆"],[56,"五层 叠斗栱"],[58,"五层 立柱架枋"],[59,"塔顶 架梁"],[60,"塔顶 钉望板"],[61,"塔顶 铺瓦"],[64,"塔刹 安塔刹"],[72,"立成了"]];
const box = $('.shot'), tc = $('canvas', box), tx = tc.getContext('2d'), done = $('.done', box), num = $('.count b'), step = $('.count span'), say = $('.say'), N = COUNT.length, END = 2.12, OPEN = 1.7;
const blobs = [], maps = new Map(), busy = new Set(), few = []; let shown = N - 1, drawn = '', age = 0, fall = scrollY > innerHeight * .06 ? 9 : -1; // fall：散开进行了几秒，-1 是还没开始
if (fall > 0) { shown = 0; done.classList.remove('on'); }
/* 先取隔得开的几帧，再补中间的；散开时用半尺寸的，正常滑动用原尺寸 */
(async () => {
  const name = (i, x) => `intro/t/${String(i).padStart(3, '0')}.${x}`, test = new Image(); test.src = name(0, 'avif');
  const avif = await test.decode().then(() => true, () => false), list = []; for (const g of [24, 12, 6, 3, 1]) for (let i = 0; i < N; i += g) if ((avif || i % 3 === 0) && !list.includes(i)) list.push(i);
  let k = 0; const lane = async () => { while (k < list.length) { const i = list[k++]; try { const get = async n => { const r = await fetch(name(i, avif ? 'avif' : 'webp')).catch(() => null); if (r?.ok) return r.blob(); if (n > 1 || r && r.status < 500) throw 0; await new Promise(f => setTimeout(f, 500 + n * 900)); return get(n + 1); }; blobs[i] = await get(0); if (i % 12 === 0) want(i); if (i % 3 === 0 && fall < OPEN) createImageBitmap(blobs[i], { resizeWidth: 540, resizeHeight: 675, resizeQuality: 'medium' }).then(b => { few[i] = b; drawn = ''; }, () => {}); } catch { /* 少一帧，用旁边的顶上 */ } } }; await Promise.all(Array.from({ length: 6 }, lane));
})();
function want(i) { if (!blobs[i] || maps.has(i) || busy.has(i)) return; busy.add(i); createImageBitmap(blobs[i]).then(b => { maps.set(i, b); drawn = ''; }, () => {}).finally(() => busy.delete(i)); }
function near(i) { for (let d = 0; d < N; d++) for (const k of [i - d, i + d]) if (maps.has(k) || few[k]) return k; return -1; }
const pic = i => maps.get(i) || few[i];
draw = dt => {
  age += dt; on(say, age > .2); const ready = few.filter(Boolean).length > 11, moved = s > .03;
  if (fall < 0 && !moved && ready && age > 1) fall = 0; if (fall < 0 && moved) { fall = 9; } if (fall >= 0) fall += dt; if (moved && fall < OPEN) fall = OPEN;
  let to = ramp(s, .04, END) * (N - 1); if (still > .15) to = Math.round(to);
  if (fall < 0) shown = N - 1; else if (fall < OPEN) shown = (N - 1) * (1 - soft(fall / OPEN) ** 1.25); else shown = Math.abs(to - shown) < .01 ? to : mix(shown, to, follow(dt, 13)); if (fall > OPEN + 1.5 && few.length) { for (const b of few) b?.close(); few.length = 0; }
  const a = Math.min(Math.floor(shown), N - 1), t = shown - a, b = Math.min(a + 1, N - 1), c = Math.round(shown), quick = fall < OPEN;
  if (!quick) { for (let d = 0; d < 6; d++) { want(c + d); want(c - d); } for (const [i, m] of maps) if (i % 12 && Math.abs(i - c) > 8) { m.close(); maps.delete(i); } }
  const A = near(a), B = quick ? near(Math.min(N - 1, A + 3)) : b, f = quick ? clamp((shown - A) / Math.max(1, B - A)) : A === a ? t : 0, key = A + '/' + f.toFixed(2) + (maps.has(A) ? 'x' : '');
  if (A >= 0 && key !== drawn) { drawn = key; tx.globalAlpha = 1; tx.drawImage(pic(A), 0, 0, 864, 1080); if (f > .01 && pic(B)) { tx.globalAlpha = f; tx.drawImage(pic(B), 0, 0, 864, 1080); } }
  const n = Math.round(mix(COUNT[a], COUNT[b], t)).toLocaleString('en-US'), w = fall < 0 ? '立成了' : quick ? '先拆成零件' : STAGE.findLast(e => e[0] <= c)[1]; if (num.textContent !== n) num.textContent = n; if (step.textContent !== w) step.textContent = w;
  on(done, A < 0 || shown > N - 1.02); pin.classList.toggle('up', !quick && shown > N - 1.5); on(hint, fall > OPEN + .25 && s < .05);
};
start();
})();
