// Contact sheet of characters in any pose: node test/poses.mjs cells.json out.png [columns] [width] [height]
import { chromium } from 'playwright-core'; import { createServer } from 'vite'; import { readFileSync } from 'node:fs';
const [, , cells, out, cols = 6, w = 300, h = 420] = process.argv, server = await createServer({ server: { port: 5191, host: '127.0.0.1', hmr: false }, logLevel: 'error' }); await server.listen();
const b = await chromium.launch({ executablePath: process.env.CHROME ?? '/usr/bin/google-chrome', args: ['--no-sandbox', '--disable-dev-shm-usage', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const page = await b.newPage({ viewport: { width: cols * w, height: 900 } }); page.on('pageerror', (e) => console.log('ERR', e.stack)); await page.goto('http://127.0.0.1:5191/test/poses.html'); await page.waitForFunction(() => window.ready, null, { timeout: 60000 });
await page.evaluate(([c, a, x, y]) => window.sheet(c, a, x, y), [JSON.parse(readFileSync(cells)), +cols, +w, +h]); await page.locator('canvas').screenshot({ path: out }); await b.close(); await server.close(); process.exit(0);
