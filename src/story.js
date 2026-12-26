import { addItem, takeItem } from './save.js';

/** Tutorial and first quests. All text the player reads for progress lives here. */
const WEAPON = { longsword: 'longsword', axe: 'great axe', hammer: 'great hammer' };

export class Tutorial {
  constructor(game) {
    this.game = game; this.i = -1; const g = game, P = g.zone.info.poi, T = g.villagers.trainer; let n = 0;
    const dummy = () => g.marker.show(g.dummies[1].pos.x, g.dummies[1].pos.y, g.dummies[1].pos.z, 2.5);
    this.steps = [
      { keys: ['mouse'], title: 'Look around', text: 'Click the game once, then move the mouse. Scroll to zoom.', start: () => { g.player.looked = 0; }, tick: () => g.player.looked > 420 },
      { keys: ['W', 'A', 'S', 'D'], title: 'Walk to Corvane', text: 'The golden arrow at your feet shows the way.', start: () => g.marker.show(P.centre[0], g.zone.height(...P.centre), P.centre[1]), tick: () => Math.hypot(g.player.pos.x - P.centre[0], g.player.pos.z - P.centre[1]) < 1.6 },
      { keys: ['@talk'], title: 'Talk to Corvane', text: 'Stand close to someone and press @talk.', start: () => this.markPerson(T), on: { talked: (id) => id === 'trainer' } },
      { keys: ['@weapon'], title: 'Turn on combat mode', text: '@weapon takes your weapon in hand. Press it again to put it away.', start: () => { g.marker.hide(); if (g.player.armed) this.next(); }, on: { weapon: (on) => on } },
      { keys: ['click'], title: 'Strike the middle dummy', text: 'Keep clicking to link your attacks. You can walk while you do it.', goal: 6, start: () => { n = 0; dummy(); }, on: { hit: () => ++n >= 6 }, count: () => n },
      { keys: ['@dash'], title: 'Dash', text: 'Hold any direction and press @dash, or tap that direction twice.', goal: 2, start: () => { n = 0; g.marker.hide(); g.ui.bubble(T, 'Now move your feet! Roll!'); }, on: { dodge: () => ++n >= 2 }, count: () => n },
      { keys: ['@jump'], title: 'Jump', text: 'Try it standing still and while running.', goal: 2, start: () => { n = 0; }, on: { jump: () => ++n >= 2 }, count: () => n },
      { keys: ['1'], title: 'Use Cleave on the dummy', text: 'Skills cost MP, only work in combat mode, and are sealed inside towns.', start: () => { dummy(); g.ui.bubble(T, 'Put your whole back into it. Cleave!'); }, on: { cleave: () => true } },
      { keys: ['@loot'], title: 'Pick up what fell', text: 'Step close to the glow and press @loot.', start: () => { const d = g.dummies[1], q = d.pos.clone(); q.y += 1.1; const o = g.dropItem('item.red_potion', d.pos.x + 0.9, d.pos.z + 1.2, q); g.marker.show(o.pos.x, o.pos.y, o.pos.z, 1.5); g.ui.bubble(T, 'Ha! So that is where my potion went. Keep it.'); }, on: { loot: () => true } },
      { keys: ['@row'], title: 'Switch your slot row', text: '@row swaps between two rows of slots. Press it twice.', goal: 2, start: () => { n = 0; g.marker.hide(); }, on: { row: () => ++n >= 2 }, count: () => n },
      { keys: ['@talk'], title: 'Report to Corvane', text: 'Tell him you are ready.', start: () => this.markPerson(T), on: { talked: (id) => id === 'trainer' } },
      { keys: ['@talk'], title: 'Step through the portal', text: 'Follow the stones to the glowing arch and press @talk.', start: () => { g.exitOpen = true; g.marker.show(P.exit[0], g.zone.height(...P.exit), P.exit[1]); } },
    ];
  }
  markPerson(p) { this.game.marker.show(p.pos.x, p.pos.y, p.pos.z, 2.75); }
  get step() { return this.steps[this.i]; }
  next() { this.i++; const s = this.step; if (!s) return; s.start?.(); this.show(); }
  show() { const s = this.step; this.game.ui.setGuide(s && { ...s, count: s.goal ? `${Math.min(s.goal, s.count())} / ${s.goal}` : null }); }
  pass() { this.game.sound('quest'); this.next(); }
  tick() { if (this.step?.tick?.()) this.pass(); }
  event(name, data) { const f = this.step?.on?.[name]; if (!f) return; if (f(data)) this.pass(); else this.show(); }
  static async after(g) { const T = g.villagers.trainer; await g.ui.talk(T, ['Back for more? Good. The dummies missed you.']); g.ui.endTalk(); }
  async talkTrainer() {
    const g = this.game, T = g.villagers.trainer, w = WEAPON[g.save.player.appearance.weapon], name = g.save.player.name;
    if (this.i === 2) {
      await g.ui.talk(T, [`So you are ${name}. A wooden ${w}, borrowed gloves and sandals. I have seen worse. Not often.`, 'Nobody will hold your hand on that road, so we make sure yours can hold a weapon.', 'Show me what you can do. Three strikes, one after the other. Do not rush the third.']);
      g.ui.endTalk(); g.emit('talked', 'trainer');
    } else if (this.step?.title === 'Report to Corvane') {
      const c = await g.ui.talk(T, ['Your grip is honest and your feet are quick enough. The rest comes with years.', 'Go to Hearthmere. Find Serane, the Oathkeeper, beside the old stone. Tell her Corvane sent you.'], ['I will not let you down.', 'Do I go alone?']);
      if (c === 1) await g.ui.talk(T, ['For now. Hearthmere is full of people looking for a good partner. Give them a reason to pick you.']);
      g.ui.endTalk(); g.give(100); g.emit('talked', 'trainer');
    } else { await g.ui.talk(T, [this.i < 2 ? 'Get your bearings first.' : this.i > 10 ? 'The portal is that way. Past the signpost.' : 'Less talking. More training.']); g.ui.endTalk(); }
  }
}

export class Quests {
  constructor(game) { this.game = game; const s = game.save; s.side ??= 'none'; s.daily ??= { day: s.game_day, taken: false, hits: 0, done: false }; }
  refresh() {
    const g = this.game, s = g.save, V = g.villagers, list = [];
    if (s.quest === 'oathkeeper') list.push({ kind: 'main', title: 'Speak with the Oathkeeper', text: 'By the oath stone' });
    if (s.quest === 'meet') list.push({ kind: 'main', title: 'Know your town', text: `People met: ${s.met.length} of 3` });
    if (s.quest === 'return') list.push({ kind: 'main', title: 'Return to Serane', text: 'By the oath stone' });
    if (s.quest === 'done') list.push({ kind: 'main', title: 'The road ahead', text: 'Continues in a later build' });
    if (s.side === 'bread') list.push({ kind: 'side', title: 'Warm bread', text: 'Bring the loaf to Wrenna' });
    if (s.daily.taken && !s.daily.done) list.push({ kind: 'daily', title: 'Daily: Keep your edge', text: `Hits on the yard dummy: ${s.daily.hits} of 10` });
    if (!s.daily.taken && s.quest !== 'oathkeeper') list.push({ kind: 'daily', title: 'Daily quest', text: 'Read the notice board' });
    const first = list[0]; if (first && s.quest !== 'done') first.track = true; else { const b = list.find((q) => q.title === 'Warm bread'); if (b) b.track = true; }
    g.ui.setQuests(list);
    const target = s.quest === 'oathkeeper' || s.quest === 'return' ? V.oathkeeper : s.quest === 'meet' ? ['smith', 'alchemist', 'innkeeper'].filter((k) => !s.met.includes(k)).map((k) => V[k]).sort((a, b) => a.distance(g.player.pos) - b.distance(g.player.pos))[0] : s.side === 'bread' ? V.alchemist : null;
    if (target) g.marker.show(target.pos.x, target.pos.y, target.pos.z, 2.75); else g.marker.hide();
  }
  /** True for somebody a running quest wants the player to talk to. */
  needs(who) { const s = this.game.save, V = this.game.villagers; return (who === V.oathkeeper && ['oathkeeper', 'return'].includes(s.quest)) || (s.quest === 'meet' && ['smith', 'alchemist', 'innkeeper'].some((k) => who === V[k] && !s.met.includes(k))) || (s.side === 'bread' && who === V.alchemist); }
  hit() { const d = this.game.save.daily; if (!d.taken || d.done) return; if (++d.hits >= 10) { d.done = true; this.game.give(90, 'Daily complete: Keep your edge'); } this.refresh(); }
  meet(id) { const s = this.game.save; if (s.quest !== 'meet' || s.met.includes(id)) return; s.met.push(id); if (s.met.length === 3) { s.quest = 'return'; this.game.sound('quest'); } this.refresh(); this.game.persist(); }
  async board() {
    const g = this.game, d = g.save.daily, B = { name: 'Notice board', title: `Day ${g.save.game_day}` };
    const news = g.adventurers.filter((a) => a.away).map((a) => a.name).slice(0, 3), out = news.length ? `Out on the road right now: ${news.join(', ')}.` : 'Every adventurer is in town today.';
    if (d.done) await g.ui.talk(B, ['Today\'s work is done. New postings go up each morning.', out]);
    else if (d.taken) await g.ui.talk(B, [`Keep your edge: ${d.hits} of 10 hits on the yard dummy.`, out]);
    else if ((await g.ui.talk(B, [out, 'DAILY: Keep your edge. Land 10 hits on the training dummy in the yard. Reward: 90 XP.'], ['Take the job', 'Not now'])) === 0) { d.taken = true; g.sound('quest'); }
    g.ui.endTalk(); this.refresh(); g.persist();
  }
  async talk(id) {
    const g = this.game, s = g.save, who = g.villagers[id], name = s.player.name, say = (l, c) => g.ui.talk(who, l, c);
    if (id === 'oathkeeper') {
      if (s.quest === 'oathkeeper') {
        const c = await say([`Corvane's letter came before you did, ${name}. He called you stubborn. From him, that is praise.`, 'Everyone who fights for Hearthmere gives an oath to this stone. It never forgets one, kept or broken.', 'What do you swear?'], ['To stand in front of those who cannot.', 'To never leave a companion behind.', 'To become strong enough to end this.']);
        s.oath = ['shield', 'bond', 'strength'][c];
        await say([['Then may your shoulders be wide enough.', 'Then you will never walk alone, whatever it costs you.', 'Then be careful what you become on the way.'][c], 'It is done. The stone knows your name now.', 'Before you go looking for trouble, learn who lives here. Speak with Dunmar, Wrenna and Hobb.']);
        s.quest = 'meet'; g.ui.endTalk(); g.stoneFlash(); g.give(120, 'Main quest complete: The first oath');
      } else if (s.quest === 'return') {
        await say([`You have met them all. Good. A town is only a wall until you know the names behind it.`, 'Something has been stirring under the lake. When the portal opens, I will need you ready.', 'Until then, train, listen, and rest.']);
        s.quest = 'done'; g.ui.endTalk(); g.give(220, 'Main quest complete: Know your town');
        g.after(3.5, () => g.ui.banner('To be continued', 'You reached the end of this first build'));
      } else { await say([{ shield: 'You swore to stand in front. I will hold you to it.', bond: 'You swore to leave no one behind. Find people worth that promise.', strength: 'You swore to grow strong. Slowly is still forward.' }[s.oath] ?? 'The stone is listening.']); g.ui.endTalk(); }
    } else if (id === 'smith') {
      await say(s.met.includes('smith') ? ['Come back with ore and coin, in that order.', `That ${WEAPON[s.player.appearance.weapon]} will hold for now. Keep it dry.`] : [`Ha! Wood! Do not be ashamed, ${name}. I started with a spoon.`, 'I am Dunmar. When you can carry real steel, I will make it for you. Until then, hit things that hit back softly.']); g.ui.endTalk(); this.meet(id);
    } else if (id === 'alchemist') {
      if (s.side === 'bread') { await say(['Is that from Hobb? Still warm! That man worries too much.', 'I forgot to eat again, so he is right this time. Thank you.']); s.side = 'done'; takeItem(s, 'item.warm_loaf'); g.ui.endTalk(); g.give(80, 'Side quest complete: Warm bread'); }
      else { await say(s.met.includes('alchemist') ? ['Red heals, green wakes you up, and blue is still a question.'] : ['Wrenna. Potions, salves and honest warnings.', 'You will want something red for the road one day. Come back alive and I will sell it to you.']); g.ui.endTalk(); }
      this.meet(id);
    } else if (id === 'innkeeper') {
      const first = !s.met.includes('innkeeper'), lines = first ? [`Welcome to the Resting Heron, ${name}! I am Hobb. Beds are upstairs, stew is always.`] : ['Back again! Sit, eat, sleep, in any order.'];
      const offer = s.side === 'none', c = await say(lines, [...(offer ? ['You look worried.'] : []), 'I would like to rest until morning.', 'Just saying hello.']), k = offer ? c : c + 1;
      if (k === 0) { if ((await say(['Wrenna has not eaten since yesterday. She forgets everything when a potion bubbles.', 'Could you carry this loaf to her while it is warm?'], ['Of course.', 'Maybe later.'])) === 0) { s.side = 'bread'; addItem(s, 'item.warm_loaf'); g.sound('quest'); g.ui.toast('Warm loaf added to your inventory'); } }
      g.ui.endTalk(); this.meet(id); if (k === 1) await g.sleep();
    }
    this.refresh(); g.persist();
  }
  async adventurer(a) {
    const g = this.game; a.held = true; a.memory.met++; const p = g.save.player; let first = true;
    for (;;) {
      const mood = a.mood > 0.65 ? 'Life is good today.' : a.mood > 0.35 ? 'I could use a nap, but I am fine.' : 'It has been a rough day.';
      const c = await g.ui.talk(a, [first ? (a.memory.met <= 1 ? a.fill('We have not met properly. I am {self}.') : a.memory.met > 4 ? `${p.name}! I was hoping you would come by.` : `Good to see you, ${p.name}.`) : 'Anything else?'], ['How are you?', 'What have you been doing?', 'Any advice for me?', 'See you around.']); first = false;
      if (c === 0) await g.ui.talk(a, [mood]);
      else if (c === 1) await g.ui.talk(a, [a.last ?? 'Mostly walking around, eating Hobb\'s stew, and pretending to train.', `I am level ${a.level} now.${a.guild ? ` ${a.guild} expects me to keep climbing.` : ''}`]);
      else if (c === 2) await g.ui.talk(a, [a.level > p.level + 2 ? 'Do not rush. Learn when to stop swinging and dodge.' : 'You are nearly at my level. Maybe you should advise me.', a.brave > 0.7 ? 'And when you are afraid, step forward. Things look smaller up close.' : 'And always know where the exit is.']);
      else break;
    }
    a.held = false; a.wait = 2; g.ui.endTalk(); g.persist();
  }
}
