/** Everything the townspeople can say. {name}, {foe}, {other}, {weapon}, {level} are filled in from what really happened. */
export const EXCHANGES = [
  [['a', 'Did you hear the bell by the lake last night?'], ['b', 'Twice. The Oathkeeper says it was only the wind.'], ['a', 'There was no wind.'], ['b', 'I know. That is what worries me.']],
  [['a', 'Your {weapon} needs oil, {other}.'], ['b', 'My {weapon} needs a nap. So do I.']],
  [['a', 'Three nights on the north road and not one hot meal.'], ['b', 'Hobb kept some stew. Say please and he may even warm it.']],
  [['a', 'Race you to the lake?'], ['b', 'In sandals? You would trip before the stone.'], ['a', 'So that is a yes.']],
  [['a', 'I think I am ready for a bigger hunt.'], ['b', 'You said that before the {foe}.'], ['a', 'And I was right. Mostly.']],
  [['a', 'Do you ever feel the stone hum?'], ['b', 'Only at dawn. Put your hand on it and wait.']],
  [['a', 'Wrenna wants moonroot again. She pays in potions.'], ['b', 'She pays in potions that taste like boots.'], ['a', 'Strong boots, though.']],
  [['a', 'Someone new came through the gate.'], ['b', 'Good. We could use another pair of hands.']],
  [['a', 'What will you choose when you reach fifteen?'], ['b', 'Whatever keeps me standing. You?'], ['a', 'Whatever looks best on a banner.']],
  [['a', 'I counted eleven {foe}s past the bridge.'], ['b', 'Eleven? Last week it was four.'], ['a', 'Last week I counted slower.']],
];
export const FOES = ['bog hound', 'thorn imp', 'cave stalker', 'reed serpent', 'gate raider', 'moss golem'];
export const PLACES = ['the old bridge', 'Reedmarsh', 'the north road', 'Hollow Quarry', 'the drowned mill'];
export const DEPART = ['Off to {place}. Someone has to deal with that {foe}.', 'The board says {foe}. I say easy coin.', 'If I am not back by dusk, {place} won.'];
export const RETURN_WIN = ['Back from {place}. The {foe} will not bother anyone now.', 'One {foe} fewer. My arms feel twice as long.', '{place} is quiet again. You are welcome, everyone.'];
export const RETURN_LOSS = ['The {foe} at {place} was bigger than the poster said.', 'I ran. It was a very brave kind of running.'];
export const GRATS = ['Well earned, {other}!', 'Look at {other} go!', 'Level {level} already? I should train more.', 'Drinks on {other} tonight!'];
export const SOLO = ['Fresh bread. I can smell it from here.', 'Quiet morning.', 'I should write home.', 'The lake looks like glass today.', 'Now where did I leave my whetstone...', 'One more lap around the square.'];
export const SHOP = ['How much for the red ones?', 'That is a fair price. Almost.', 'I will take two. No, three.'];
export const GREET = {
  first: ['New face! I am {self}. Welcome to Hearthmere.', 'You must be the new one. {self}, at your service.', 'Hail! Name is {self}. Yours is {name}, right? Word travels.'],
  again: ['Hey, {name}!', 'Good to see you again, {name}.', 'Still carrying that {weapon}, {name}? I like it.', '{name}! How is level {level} treating you?'],
  friend: ['There is my favourite newcomer!', '{name}, sit with us by the lake later.', 'I told everyone about you, {name}. Good things.'],
};
export const NICE = ['Whoa, mind the flowers!', 'Good form, {name}!', 'That swing has weight. Keep at it.', 'Show-off.'];
export const COMPANION = {
  Brannoc: { walk: ['Watch your footing. Wet stone.', 'My hammer is heavier than yesterday. Or I am older.', 'If trouble comes, stay behind me.', 'My mother sold bread on a street like this.'], town: ['So this is Hearthmere. Smaller than the songs say.', 'Good walls. Good people. I like it here.'], level: ['Well done, {name}. Steady steps win long roads.'] },
  Ysolde: { walk: ['Are we there yet? I mean the danger, not the town.', 'I bet I can beat that dummy blindfolded.', 'Keep up, Brannoc!', 'One day they will put my name on that stone.'], town: ['A lake! Nobody told me there was a lake!', 'First one to the square pays nothing. Go!'], level: ['Ha! {name} is catching up to me. Almost.'] },
};
/** Typed chat: the first matching line wins. Answers may use the speaker's real state. */
export const INTENTS = [
  [/\b(hi|hey|hello|hail|good (morning|day|evening))\b/, (s) => `Hello, ${s.player}.`],
  [/\b(who are you|your name)\b/, (s) => `${s.self}. Level ${s.level}, and I carry a ${s.weapon}.`],
  [/\b(how are you|you ok|you okay|how('s| is) it going)\b/, (s) => s.mood > 0.6 ? 'Never better. Good road, good company.' : s.mood > 0.35 ? 'Tired, but standing.' : 'Rough day. Do not ask about the ' + s.foe + '.'],
  [/\b(level|strong)\b/, (s) => `I am level ${s.level}. You are level ${s.playerLevel}. ${s.level > s.playerLevel ? 'Give it time.' : 'I need to catch up!'}`],
  [/\b(quest|work|job|mission)\b/, (s) => s.last ?? 'The board in the square always has something.'],
  [/\b(guild)\b/, (s) => s.guild ? `I ride with ${s.guild}. We meet by the lake.` : 'No guild yet. I am waiting for the right banner.'],
  [/\b(party|join|come with|follow|invite)\b/, (s) => s.companion ? 'I am already with you. Lead on.' : 'Your party looks full to me. Ask me again on another road.'],
  [/\b(where|smith|alchemist|inn|board|oathkeeper|stone)\b/, () => 'Oathkeeper by the stone. Smith and inn on the west side, alchemist on the east.'],
  [/\b(thank|thanks|ty)\b/, () => 'Any time.'],
  [/\b(joke|funny)\b/, (s) => `Why did the ${s.foe} cross the road? Because I was chasing it.`],
  [/\b(bye|goodbye|see you|later)\b/, () => 'Safe roads.'],
  [/\b(dragon|wyrm)\b/, () => 'Keep your voice down. The old ones say it still sleeps under the lake.'],
];
export const UNSURE = ['Hm. I will have to think about that.', 'You ask strange questions. I like it.', 'Ask the Oathkeeper. She knows things like that.', 'Say that again after supper?'];
