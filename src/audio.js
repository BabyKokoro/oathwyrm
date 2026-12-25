/** All sounds are made in code, so there are no audio files or licences to track. */
let ctx, master, noise;
export const sound = { volume: 0.6 };

export function startAudio() {
  if (ctx) { ctx.resume?.(); return; }
  try {
    ctx = new AudioContext();
    master = ctx.createGain(); master.gain.value = sound.volume; master.connect(ctx.destination);
    noise = ctx.createBuffer(1, ctx.sampleRate * 2, ctx.sampleRate);
    const d = noise.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    ambience();
  } catch { ctx = null; }
}
export function setVolume(v) { sound.volume = v; if (master) master.gain.value = v; }

function hiss(freq0, freq1, time, gain, q = 1.2, type = 'bandpass', delay = 0) {
  if (!ctx) return;
  const t = ctx.currentTime + delay, s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain();
  s.buffer = noise; s.loop = true; f.type = type; f.Q.value = q;
  f.frequency.setValueAtTime(freq0, t); f.frequency.exponentialRampToValueAtTime(freq1, t + time);
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + time * 0.3); g.gain.exponentialRampToValueAtTime(0.0001, t + time);
  s.connect(f).connect(g).connect(master); s.start(t, Math.random()); s.stop(t + time + 0.05);
}
function tone(freq, time, gain, type = 'sine', to = freq, delay = 0) {
  if (!ctx) return;
  const t = ctx.currentTime + delay, o = ctx.createOscillator(), g = ctx.createGain();
  o.type = type; o.frequency.setValueAtTime(freq, t); o.frequency.exponentialRampToValueAtTime(Math.max(20, to), t + time);
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(gain, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0001, t + time);
  o.connect(g).connect(master); o.start(t); o.stop(t + time + 0.05);
}
export const sfx = {
  swing: (heavy = 0) => hiss(500 - heavy * 150, 1700 - heavy * 600, 0.24 + heavy * 0.08, 0.34),
  cleave: () => { hiss(260, 2400, 0.42, 0.5, 0.8); tone(210, 0.5, 0.12, 'triangle', 620); },
  hit: () => { tone(170, 0.13, 0.5, 'triangle', 70); hiss(1500, 400, 0.09, 0.4, 0.7); },
  step: () => hiss(240 + Math.random() * 90, 130, 0.075, 0.085, 0.8, 'lowpass'),
  draw: (on) => { hiss(on ? 900 : 1500, on ? 2600 : 700, 0.2, 0.16, 2.4); tone(on ? 240 : 190, 0.09, 0.12, 'triangle', on ? 330 : 120, 0.14); },
  jump: () => hiss(260, 700, 0.18, 0.13, 0.8),
  land: () => { tone(110, 0.1, 0.22, 'sine', 55); hiss(420, 140, 0.1, 0.13, 0.8, 'lowpass'); },
  drink: () => { [330, 392, 494].forEach((f, i) => tone(f, 0.16, 0.08, 'sine', f * 1.2, i * 0.07)); },
  portal: () => { hiss(180, 1500, 1.1, 0.3, 0.8); tone(196, 1.2, 0.1, 'sine', 588); },
  dodge: () => hiss(300, 900, 0.26, 0.24, 0.7),
  click: () => tone(620, 0.07, 0.10, 'triangle', 480),
  talk: () => tone(330 + Math.random() * 60, 0.08, 0.07, 'triangle', 280),
  quest: () => [392, 523, 659].forEach((f, i) => tone(f, 0.5, 0.11, 'triangle', f, i * 0.09)),
  level: () => [392, 494, 587, 784].forEach((f, i) => tone(f, 0.9, 0.13, 'triangle', f, i * 0.11)),
};
function ambience() {
  const s = ctx.createBufferSource(), f = ctx.createBiquadFilter(), g = ctx.createGain(), l = ctx.createOscillator(), lg = ctx.createGain();
  s.buffer = noise; s.loop = true; f.type = 'lowpass'; f.frequency.value = 420; g.gain.value = 0.028; l.frequency.value = 0.09; lg.gain.value = 0.014;
  l.connect(lg).connect(g.gain); s.connect(f).connect(g).connect(master); s.start(); l.start();
  const bird = () => {
    const base = 2300 + Math.random() * 1500, n = 2 + Math.floor(Math.random() * 4);
    for (let i = 0; i < n; i++) tone(base * (1 + Math.random() * 0.12), 0.09, 0.012, 'sine', base * (0.8 + Math.random() * 0.5), i * 0.13);
    setTimeout(bird, 3500 + Math.random() * 9000);
  };
  setTimeout(bird, 2500);
}
