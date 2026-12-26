import * as THREE from 'three';
import { Player } from './player.js';
import { Trail, Crescents, Particles, makeShadow } from './fx.js';
import { Dummy } from './dummy.js';
import { Character } from './character.js';
import { SKILLS } from './data.js';

/** Renders a scene in a corner of the game's canvas and copies it to a small one, before the game itself is drawn over it. */
function paint(renderer, scene, camera, box) {
  const w = box.clientWidth, h = box.clientHeight, k = renderer.getPixelRatio(), W = Math.round(w * k), H = Math.round(h * k), big = renderer.domElement; if (w < 4 || h < 4) return;
  if (box.width !== W || box.height !== H) { box.width = W; box.height = H; } camera.aspect = w / h; camera.updateProjectionMatrix();
  renderer.setScissorTest(true); renderer.setViewport(0, 0, w, h); renderer.setScissor(0, 0, w, h); renderer.render(scene, camera); box.getContext('2d').drawImage(big, 0, big.height - H, W, H, 0, 0, W, H);
  renderer.setScissorTest(false); renderer.setViewport(0, 0, innerWidth, innerHeight);
}

/** A small separate scene that shows the player's own character using a skill. It is drawn inside the skill window. */
export class Stage {
  held() { return false; }
  constructor(game) {
    this.main = game; this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#24413a'); this.scene.fog = new THREE.Fog('#24413a', 7, 16);
    this.scene.add(new THREE.HemisphereLight(new THREE.Color(0.55, 0.72, 0.92), new THREE.Color(0.3, 0.28, 0.19), 2.8)); const sun = new THREE.DirectionalLight(new THREE.Color(1, 0.84, 0.64), 5.6); sun.position.set(0.8, 0.9, 0.7); this.scene.add(sun);
    this.scene.add(new THREE.Mesh(new THREE.CircleGeometry(16, 40).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ color: '#587363' })));
    this.camera = new THREE.PerspectiveCamera(38, 1.6, 0.1, 40); this.time = 0; this.queue = []; this.keys = {}; this.controls = game.controls; this.hitstop = 0; this.calm = true;
    this.zone = { height: () => 0, collide: () => false, clearance: (a, b, d) => d };
    this.save = structuredClone(game.save); this.ui = { toast() {}, float() {}, fillBar() {} };
    this.trail = new Trail(this.scene); this.crescents = new Crescents(this.scene); this.particles = new Particles(this.scene, 160); this.particles.points.material.uniforms.scale.value = 300;
    this.dummies = [new Dummy(this.zone, 0, 1.75, { x: 0, z: 0 })]; this.scene.add(this.dummies[0].root); const sh = makeShadow(); sh.position.set(0, 0.02, 1.75); this.scene.add(sh);
    this.player = new Player(this, game.save.player.appearance); this.scene.add(this.player.group); this.reset();
  }
  reset() { const p = this.player; p.place(0, 0, 0); p.armed = true; p.body.draw(true); p.cam.yaw = Math.PI; p.cool = {}; p.refresh(true); this.next = 0.45; this.queue = []; this.hitstop = 0; this.trail.stop(); this.trail.points = []; this.crescents.clear(); this.particles.clear(); p.body.gone.forEach((q) => q.a.stop()); p.body.gone = []; p.body.play(p.body.stance('ready'), 0); }
  after(s, f) { this.queue.push({ at: this.time + s, f }); }
  emit() {}
  nearestTarget() { return this.dummies[0].pos; }
  strike(pos, dir, reach, half, damage, kind, struck) { const d = this.dummies[0]; if (d.pos.distanceTo(pos) > reach) return 0; d.hit(pos, kind === 'cleave' || kind === 'slam' ? 4.4 : 2.4); if (struck?.has(d)) return 0; struck?.add(d); const at = d.pos.clone(); at.y = 1.2; this.particles.burst(at, 10, { color: '#d9b96c', speed: 2.6, up: 2.4, size: 0.04 }); return 1; }
  /** Draw into the canvas `box`. */
  render(renderer, box, dt) {
    dt = Math.min(dt, 0.05);
    this.time += dt; const due = this.queue.filter((q) => q.at <= this.time); this.queue = this.queue.filter((q) => q.at > this.time); due.forEach((q) => q.f());
    if ((this.next -= dt) < 0 && !this.player.move && SKILLS[this.skill].type !== 'Passive') { this.next = 2.4; const p = this.player; p.pos.set(0, 0, 0); p.cool = {}; p.mp = p.stats.mp; this.save.player.skills[this.skill] ??= 1; p.skill(this.skill); }
    this.player.update(dt); for (const d of this.dummies) d.update(dt); this.crescents.update(dt); this.particles.update(dt);
    const a = Math.sin(this.time * 0.25) * 0.25 + 0.95; this.camera.position.set(Math.sin(a) * 5.2, 1.9, 0.6 + Math.cos(a) * 5.2 - 0.6); this.camera.lookAt(0, 0.95, 0.75);
    paint(renderer, this.scene, this.camera, box);
  }
}

/** The player's character standing in the character window. */
export class Portrait {
  constructor() {
    this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#1d2226'); this.scene.add(new THREE.HemisphereLight(new THREE.Color(0.55, 0.68, 0.92), new THREE.Color(0.3, 0.27, 0.2), 2.4)); const sun = new THREE.DirectionalLight(new THREE.Color(1, 0.84, 0.64), 5.8); sun.position.set(0.62, 0.8, 0.52); this.scene.add(sun);
    const back = new THREE.Mesh(new THREE.CircleGeometry(1.1, 40).rotateX(-Math.PI / 2), new THREE.MeshLambertMaterial({ color: '#4c5156' })); this.scene.add(back); this.camera = new THREE.PerspectiveCamera(26, 0.6, 0.1, 20); this.turn = 0.35;
  }
  look(look) { if (this.body?.look.body !== look.body) { this.body?.root.removeFromParent(); this.body = new Character(look); this.scene.add(this.body.root); } this.body.setLook({ ...look }); }
  render(renderer, box, dt) {
    if (!this.body) return; const f = this.body.look.body === 'f'; this.body.root.rotation.y = this.turn; this.body.update(dt); this.body.settle(dt); this.camera.position.set(0, 1.15, f ? 4.25 : 4.5); this.camera.lookAt(0, f ? 0.86 : 0.92, 0); paint(renderer, this.scene, this.camera, box);
  }
}
