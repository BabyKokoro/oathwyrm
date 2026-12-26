// Writes dist/sw.js: every game file is stored on the device, so the game also starts without internet.
// A new version waits until the game is closed, so files never change in the middle of play.
// Every file is fetched from the server, not from the browser's own store, and must match its fingerprint. One wrong file and the old version simply stays.
import { readdirSync, readFileSync, writeFileSync, statSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { join } from 'node:path';

const root = new URL('../dist/', import.meta.url).pathname, files = [], prints = {}, hash = createHash('sha256');
(function walk(dir) { for (const f of readdirSync(join(root, dir)).sort()) { const p = join(dir, f); if (statSync(join(root, p)).isDirectory()) walk(p); else if (f !== 'sw.js' && !f.endsWith('.woff')) { const data = readFileSync(join(root, p)); files.push(p); prints['./' + p] = createHash('sha256').update(data).digest('hex'); hash.update(p).update(data); } } })('');
const version = hash.digest('hex').slice(0, 12), size = files.reduce((n, f) => n + statSync(join(root, f)).size, 0);
writeFileSync(join(root, 'sw.js'), `const CACHE = 'oathwyrm-${version}';
const FILES = ${JSON.stringify({ './': prints['./index.html'], ...prints })};
const store = async (c, f) => { const r = await fetch(new Request(f, { cache: 'reload' })), d = await crypto.subtle.digest('SHA-256', await r.clone().arrayBuffer()); if (!r.ok || [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, '0')).join('') !== FILES[f]) throw new Error('not the expected file: ' + f); await c.put(f, r); };
self.addEventListener('install', (e) => e.waitUntil(caches.open(CACHE).then((c) => Promise.all(Object.keys(FILES).map((f) => store(c, f))))));
self.addEventListener('activate', (e) => e.waitUntil(caches.keys().then((k) => Promise.all(k.filter((n) => n.startsWith('oathwyrm-') && n !== CACHE).map((n) => caches.delete(n)))).then(() => self.clients.claim())));
self.addEventListener('message', (e) => { if (e.data === 'refill') e.waitUntil(caches.open(CACHE).then(async (c) => { for (const f of Object.keys(FILES)) if (!(await c.match(f, { ignoreVary: true }))) await store(c, f).catch(() => {}); })); });
self.addEventListener('fetch', (e) => {
  if (e.request.method !== 'GET' || new URL(e.request.url).origin !== location.origin) return;
  e.respondWith(caches.open(CACHE).then((c) => c.match(e.request, { ignoreSearch: true, ignoreVary: true })).then((hit) => hit ?? fetch(e.request)));
});
`);
console.log(`sw.js: ${files.length} files, ${(size / 1048576).toFixed(1)} MB, version ${version}`);
