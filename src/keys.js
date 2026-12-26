/** Every action that can sit on a key. `slot1` to `slot10` are the ten slots of the bar; both rows share them. */
export const ACTIONS = [
  ['forward', 'Move forward', 'KeyW'], ['back', 'Move back', 'KeyS'], ['left', 'Move left', 'KeyA'], ['right', 'Move right', 'KeyD'],
  ['weapon', 'Draw or put away weapon', 'Tab'], ['jump', 'Jump', 'Space'], ['dash', 'Dash', 'ShiftLeft'], ['walk', 'Walk or run', 'KeyX'],
  ['talk', 'Talk, read, enter', 'KeyE'], ['loot', 'Pick up', 'KeyF'], ['chat', 'Chat', 'Enter'], ['cursor', 'Show or hide the cursor', 'ControlLeft'],
  ['inventory', 'Inventory', 'KeyI'], ['character', 'Character', 'KeyP'], ['skills', 'Skills', 'KeyK'], ['row', 'Switch slot row', 'Backquote'],
  ...Array.from({ length: 10 }, (_, i) => [`slot${i + 1}`, `Slot ${i + 1}`, `Digit${(i + 1) % 10}`]),
];
export const DEFAULTS = Object.fromEntries(ACTIONS.map(([id, , code]) => [id, code]));
const NAMES = { ShiftLeft: 'Shift', ShiftRight: 'Right Shift', ControlLeft: 'Ctrl', ControlRight: 'Right Ctrl', AltLeft: 'Alt', AltRight: 'Right Alt', Space: 'Space', Backquote: '~', Minus: '-', Equal: '=', BracketLeft: '[', BracketRight: ']', Semicolon: ';', Quote: "'", Comma: ',', Period: '.', Slash: '/', Backslash: '\\', ArrowUp: 'Up', ArrowDown: 'Down', ArrowLeft: 'Left', ArrowRight: 'Right' };
/** Keys the browser or the menu needs for itself. */
export const RESERVED = /^(Escape|F\d+|Meta.*|ContextMenu|PrintScreen|Power|)$/;
export const label = (code) => NAMES[code] ?? code.replace(/^(Key|Digit)/, '').replace(/^Numpad/, 'Num ');

export class Keys {
  constructor(saved = {}) { this.map = { ...DEFAULTS }; for (const id in DEFAULTS) if (typeof saved?.[id] === 'string' && !RESERVED.test(saved[id])) this.map[id] = saved[id]; if (saved?.talk === 'KeyF' && !saved.loot) this.map.talk = 'KeyE'; for (const id in this.map) for (const other in this.map) if (other !== id && this.map[other] === this.map[id] && this.map[id] !== DEFAULTS[id]) this.map[id] = DEFAULTS[id]; this.index(); }
  index() { this.by = new Map(Object.entries(this.map).map(([id, code]) => [code, id])); }
  /** What a key does. The spare Shift and Ctrl on the right work too until they get a job of their own. */
  action(code) { return this.by.get(code) ?? (/^(Shift|Control|Alt)Right$/.test(code) ? this.by.get(code.replace('Right', 'Left')) : undefined); }
  /** Give an action a new key. If another action already had it, the two trade places. Returns that other action. */
  set(id, code) { if (RESERVED.test(code)) return false; const other = this.by.get(code), old = this.map[id]; if (other === id) return null; this.map[id] = code; if (other) this.map[other] = old; this.index(); return other ?? null; }
  reset() { this.map = { ...DEFAULTS }; this.index(); }
  name(id) { return label(this.map[id]); }
}
