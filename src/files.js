const BASE = import.meta.env.BASE_URL + 'assets/';

/** Reads a game file. Some hosts refuse .glb and .bin files, so a build can store those as text (npm run build:text). */
export async function file(name, kind = 'json') {
  const text = import.meta.env.VITE_TEXT_ASSETS && kind === 'arrayBuffer';
  const r = await fetch(BASE + name + (text ? '.txt' : ''));
  if (!r.ok) throw new Error(`${name}: ${r.status}`);
  if (!text) return r[kind]();
  const s = atob(await r.text()), b = new Uint8Array(s.length);
  for (let i = 0; i < s.length; i++) b[i] = s.charCodeAt(i);
  return b.buffer;
}
