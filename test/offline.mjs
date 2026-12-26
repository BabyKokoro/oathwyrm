// Proves the installed game starts without internet: node test/offline.mjs
import { readFileSync, writeFileSync } from 'node:fs'; import { chromium } from 'playwright-core'; import { preview } from 'vite';
const server = await preview({ preview: { port: 5187, strictPort: true, host: '127.0.0.1' }, logLevel: 'silent' });
const b = await chromium.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const ctx = await b.newContext({ viewport: { width: 640, height: 400 } }), page = await ctx.newPage(); let ok = false, at = 'first visit'; page.on('pageerror', (e) => console.log('ERR', String(e))); page.on('console', (m) => { if (m.type() === 'error') console.log('LOG', m.text()); });
try {
  await page.goto('http://127.0.0.1:5187/'); await page.waitForSelector('#nick', { timeout: 60000 });
  await page.evaluate(async () => { oathwyrm.manual = true; await navigator.serviceWorker.ready; while (!navigator.serviceWorker.controller) await new Promise((r) => setTimeout(r, 100)); });
  at = 'identity'; const cdp = await ctx.newCDPSession(page), { appId } = await cdp.send('Page.getAppId'); if (!appId?.endsWith('/oathwyrm/')) throw new Error('app identity is ' + appId); console.log('PASS  The app has its own identity');
  at = 'refill'; await page.evaluate(async () => { for (const k of await caches.keys()) await caches.delete(k); }); await page.reload(); await page.waitForSelector('#nick', { timeout: 60000 });
  await page.evaluate(async () => { oathwyrm.manual = true; const files = 56; for (let i = 0; i < 200; i++) { const k = await caches.keys(); if (k.length && (await (await caches.open(k[0])).keys()).length >= files) return; await new Promise((f) => setTimeout(f, 100)); } throw new Error('files not stored again'); }); console.log('PASS  Deleted files are stored again');
  at = 'patch'; const sw = new URL('../dist/sw.js', import.meta.url), old = readFileSync(sw, 'utf8');
  try {
    writeFileSync(sw, old.replace(/oathwyrm-\w+/, 'oathwyrm-patch')); await page.evaluate(async () => { const r = await navigator.serviceWorker.getRegistration(); await r.update(); while (!r.waiting) await new Promise((f) => setTimeout(f, 100)); });
    const during = await page.evaluate(() => caches.keys()); if (during.length !== 2) throw new Error('old files left during play: ' + during);
    await page.goto('about:blank'); await page.waitForTimeout(1500); await page.goto('http://127.0.0.1:5187/'); await page.waitForSelector('#nick', { timeout: 60000 });
    const after = await page.evaluate(async () => { oathwyrm.manual = true; for (let i = 0; i < 50 && (await caches.keys()).length > 1; i++) await new Promise((f) => setTimeout(f, 100)); return caches.keys(); }); if (after.join() !== 'oathwyrm-patch') throw new Error('patch not used: ' + after);
    console.log('PASS  A patch waits until the game is closed, then is used');
  } finally { writeFileSync(sw, old); }
  at = 'fingerprint'; const now = readFileSync(sw, 'utf8'); try { writeFileSync(sw, now.replace(/oathwyrm-\w+/, 'oathwyrm-broken').replace(/(char_m\.glb":")\w{4}/, '$10000')); const r = await page.evaluate(async () => { const g = await navigator.serviceWorker.getRegistration(); await g.update(); const w = g.installing; if (w) await new Promise((f) => { w.onstatechange = () => { if (w.state !== 'installing') f(); }; }); return [w?.state, !!g.waiting]; }); if (r[0] !== 'redundant' || r[1]) throw new Error('a wrong file was accepted: ' + r); console.log('PASS  A patch with a wrong file is refused'); } finally { writeFileSync(sw, now); }
  await new Promise((r) => { server.httpServer.close(r); server.httpServer.closeAllConnections?.(); }); await ctx.setOffline(true);
  at = 'offline reload'; await page.reload(); await page.waitForSelector('#nick', { timeout: 60000 }); ok = true;
  const town = await page.evaluate(() => Promise.all(['zone_town.glb', 'zone_town.json', 'light_town.jpg', 'grass_town.bin'].map((f) => fetch('./assets/' + f).then((r) => r.ok)))); ok = town.every(Boolean);
} catch (e) { console.log(at, String(e).slice(0, 200), await page.evaluate(() => document.querySelector('#loading .what')?.textContent).catch(() => '')); }
if (ok) {
  const blind = await chromium.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-3d-apis'] }), s = await preview({ preview: { port: 5188, strictPort: true, host: '127.0.0.1' }, logLevel: 'silent' }), p = await blind.newPage();
  await p.goto('http://127.0.0.1:5188/'); ok = await p.waitForFunction(() => document.querySelector('#loading .tip').textContent.includes('no 3D support'), null, { timeout: 15000 }).then(() => true, () => false);
  console.log(ok ? 'PASS  Without 3D support the game says why' : 'FAIL  Without 3D support'); await blind.close(); s.httpServer.closeAllConnections?.(); s.httpServer.close();
}
console.log(ok ? 'PASS  Game starts and both zones load with no internet' : 'FAIL  Offline start'); await b.close(); process.exit(ok ? 0 : 1);
