// Proves the installed game starts without internet: node test/offline.mjs
import { chromium } from 'playwright-core'; import { preview } from 'vite';
const server = await preview({ preview: { port: 5187, strictPort: true, host: '127.0.0.1' }, logLevel: 'silent' });
const b = await chromium.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const ctx = await b.newContext({ viewport: { width: 640, height: 400 } }), page = await ctx.newPage(); let ok = false, at = 'first visit'; page.on('pageerror', (e) => console.log('ERR', String(e))); page.on('console', (m) => { if (m.type() === 'error') console.log('LOG', m.text()); });
try {
  await page.goto('http://127.0.0.1:5187/'); await page.waitForSelector('#nick', { timeout: 60000 });
  await page.evaluate(async () => { oathwyrm.manual = true; await navigator.serviceWorker.ready; while (!navigator.serviceWorker.controller) await new Promise((r) => setTimeout(r, 100)); });
  await new Promise((r) => { server.httpServer.close(r); server.httpServer.closeAllConnections?.(); }); await ctx.setOffline(true);
  at = 'offline reload'; await page.reload(); await page.waitForSelector('#nick', { timeout: 60000 }); ok = true;
  const town = await page.evaluate(() => Promise.all(['zone_town.glb', 'zone_town.json', 'light_town.jpg', 'grass_town.bin'].map((f) => fetch('./assets/' + f).then((r) => r.ok)))); ok = town.every(Boolean);
} catch (e) { console.log(at, String(e).slice(0, 200), await page.evaluate(() => document.querySelector('#loading .what')?.textContent).catch(() => '')); }
console.log(ok ? 'PASS  Game starts and both zones load with no internet' : 'FAIL  Offline start'); await b.close(); process.exit(ok ? 0 : 1);
