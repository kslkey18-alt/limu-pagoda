// 小小的浏览器遥控器：起一个用真显卡的无头 Chromium，截图、点按、读日志
import { spawn } from 'node:child_process';
import fs from 'node:fs';
export async function launch({ w = 412, h = 860, dpr = 2, url, opt = {}, inject = '' } = {}) {
  const dir = fs.mkdtempSync(process.env.TMPDIR + '/crlimu-');
  // 默认走 gpu-run 的开源驱动；GRAIN_GL=vendor 时直接用手机自带的高通 GLES 驱动，和真机上打开网页时一样
  const vendor = process.env.GRAIN_GL === 'vendor', sys = process.env.TMPDIR + '/grain-sysgl', chrome = process.env.PREFIX + '/lib/chromium/chrome', env = { ...process.env, DBUS_SESSION_BUS_ADDRESS: 'disabled:' };
  if (vendor) { fs.mkdirSync(sys, { recursive: true }); for (const [n, t] of [['libEGL.so.1', 'libEGL'], ['libEGL.so', 'libEGL'], ['libGLESv2.so.2', 'libGLESv2'], ['libGLESv2.so', 'libGLESv2']]) try { fs.symlinkSync(`/system/lib64/${t}.so`, `${sys}/${n}`); } catch { /* 已经有了 */ } env.LD_LIBRARY_PATH = sys + (env.LD_LIBRARY_PATH ? ':' + env.LD_LIBRARY_PATH : ''); }
  const args = ['--headless', '--no-sandbox', '--no-first-run', '--disable-dev-shm-usage', '--ignore-gpu-blocklist', '--enable-gpu', '--use-gl=angle', ...(vendor ? ['--use-angle=gles-egl', '--disable-gpu-compositing'] : ['--use-angle=vulkan', '--enable-features=Vulkan']), '--in-process-gpu', '--remote-debugging-port=0', '--autoplay-policy=no-user-gesture-required', '--mute-audio', `--user-data-dir=${dir}`, `--window-size=${w},${h}`, 'about:blank'];
  const p = vendor ? spawn(chrome, args, { env, stdio: 'ignore', detached: true }) : spawn('gpu-run', [chrome, ...args], { env, stdio: 'ignore', detached: true });
  let port; for (let i = 0; i < 200 && !port; i++) { await new Promise((r) => setTimeout(r, 100)); try { port = fs.readFileSync(dir + '/DevToolsActivePort', 'utf8').split('\n')[0]; } catch { /* 还没起来 */ } } if (!port) throw new Error('浏览器没起来');
  const t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((x) => x.type === 'page'), ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => { ws.onopen = r; });
  let id = 0; const wait = new Map(), logs = []; ws.onmessage = (e) => { const m = JSON.parse(e.data); if (m.id) { const [a, b] = wait.get(m.id); wait.delete(m.id); m.error ? b(new Error(m.error.message)) : a(m.result); } else if (m.method === 'Runtime.consoleAPICalled') logs.push(m.params.type + ': ' + m.params.args.map((a) => a.value ?? a.description).join(' ')); else if (m.method === 'Runtime.exceptionThrown') logs.push('异常: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text)); else if (m.method === 'Log.entryAdded') logs.push('日志: ' + m.params.entry.level + ' ' + m.params.entry.text); };
  const send = (method, params = {}) => new Promise((a, b) => { wait.set(++id, [a, b]); ws.send(JSON.stringify({ id, method, params })); });
  await send('Runtime.enable'); await send('Page.enable'); await send('Log.enable'); await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: dpr, mobile: true }); await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  await send('Page.addScriptToEvaluateOnNewDocument', { source: `window.__OPT=${JSON.stringify(opt)};${inject}` });
  const ev = async (x) => { const r = await send('Runtime.evaluate', { expression: x, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  const B = { send, ev, logs, w, h, sleep: (ms) => new Promise((r) => setTimeout(r, ms)), async shot(f, clip) { const r = await send('Page.captureScreenshot', { format: 'png', ...(clip ? { clip: { ...clip, scale: 1 } } : {}) }); fs.writeFileSync(f, Buffer.from(r.data, 'base64')); return f; },
    async touch(type, pts) { await send('Input.dispatchTouchEvent', { type, touchPoints: pts.map(([x, y, i = 0]) => ({ x, y, id: i })) }); }, async tap(x, y) { await B.touch('touchStart', [[x, y]]); await B.sleep(40); await B.touch('touchEnd', []); },
    async until(x, ms = 15000) { const t0 = Date.now(); while (Date.now() - t0 < ms) { if (await ev(x)) return true; await B.sleep(60); } throw new Error('等不到：' + x); },
    async close() { try { await Promise.race([send('Browser.close'), new Promise((r) => setTimeout(r, 700))]); } catch { /* 已经关了 */ } try { process.kill(-p.pid); } catch { /* 已经退出 */ } await new Promise((r) => setTimeout(r, 300)); fs.rmSync(dir, { recursive: true, force: true }); } };
  if (url) { await send('Page.navigate', { url }); await B.sleep(300); } return B;
}
