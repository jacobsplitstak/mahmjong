// The shared table for "Play together". Plain logic with no network code, so the Cloudflare Worker
// (worker/index.js) and the local test server (tools/serve.js) behave exactly the same.
// A room knows the seat names and the current step. It is deleted 12 hours after the last tap.
//
// Seats are the 4 places at the table in turn order, starting with the host, who is the first East.
// The app decides what each step means. The room only keeps track of who is ready, whose turn it is,
// and who won, so everyone's phone shows the same thing.
export const LIFE = 12 * 3600e3;
export const LETTERS = 'BCDFGHJKLMNPQRSTVWXZ'; // no vowels, so a code never spells a word, and no I or O to mix up with 1 or 0
export const CODE = /^[A-Z]{4}$/;
const KEY = /^[a-z0-9]{12}$/, STEP = /^[a-z][a-z0-9]{0,5}$/;
// steps only the room itself may move to: a phone can't jump the table there with a plain "go"
const OWN = ['lobby', 'over', 'play', 'won', 'o1'], step = v => typeof v == 'string' && STEP.test(v) && !OWN.includes(v) ? v : '';
const nm = s => typeof s == 'string' ? s.replace(/[\u0000-\u001f\u007f\u00AD\u200B-\u200F\u2060\uFEFF\u202A-\u202E\u2066-\u2069]/g, '').trim().slice(0, 16) : '';

function make(code, key, name) {
  return { code, v: 1, sv: 1, tn: 0, at: Date.now(), seats: [{ key, name: nm(name) }, null, null, null], n: 0, step: 'lobby',
    east: 0, turn: -1, last: -1, called: -1, want: [], ready: [], votes: [], dead: [], win: null, hist: [], game: 1 };
}
// a player who left the party for good keeps their seat for this game, so the turn order stays the same, but nobody waits for them
const gone = (r, i) => !!(r.seats[i] && r.seats[i].gone);
// not playing this game: a dead hand, or a player who left
const isOut = (r, i) => !!(r.dead[i] || gone(r, i));
const wants = r => Array.isArray(r.want) ? r.want : [];
// two players with the same name can't be told apart on the other phones, so the second one gets a number
const uniq = (r, name, me, at = -1) => { if (!name) return name; const taken = v => r.seats.some((s, i) => s && i != me && i != at && !s.gone && s.name.toLowerCase() == v.toLowerCase());
  let v = name; for (let k = 2; k < 6 && taken(v); k++) v = name.slice(0, 14) + ' ' + k; return v };
// the turn can never rest on a player who is out, and nobody can call their own tile.
// last: -2 means there is no thrown tile on the table to call
function tidy(r) {
  if (r.step != 'play') return;
  if (r.turn >= 0 && isOut(r, r.turn)) { const had = r.called == r.turn || r.pk === r.tn || r.hold === r.tn; r.turn = nextSeat(r, r.turn); r.called = -1; r.tn++; if (had) r.last = -2 }
  if (r.last >= 0 && r.last == r.turn) r.last = -2;
}

// what every phone sees: everything but the keys
export function view(r, online) {
  return { code: r.code, v: r.v, sv: r.sv, tn: r.tn, n: r.n, step: r.step, east: r.east, turn: r.turn, last: r.last, called: r.called,
    // want: everyone who is deciding whether to call the tile just thrown. A phone that dropped out can't be deciding
    want: wants(r).filter(i => Number.isInteger(i) && i >= 0 && i < r.n && !isOut(r, i) && online.includes(r.seats[i].key)),
    hold: r.hold === r.tn ? 1 : 0, pk: r.pk === r.tn ? 1 : 0, shr: r.shr === r.game ? 1 : 0, cut: r.cut === r.game ? 1 : 0, ready: r.ready, votes: r.votes, dead: [...Array(r.n).keys()].map(i => isOut(r, i) ? 1 : 0), win: r.win, game: r.game, back: r.hist.length > 0,
    seats: r.seats.map(s => s && { name: s.name, on: !s.gone && online.includes(s.key), gone: s.gone ? 1 : 0 }) };
}

// a phone says hello. make: 1 when East is starting a new party with this code
export function hello(r, m) {
  if (!m || typeof m.code != 'string' || !CODE.test(m.code) || typeof m.key != 'string' || !KEY.test(m.key)) return { err: 'bad' };
  const alive = r && r.step != 'over' && Date.now() - r.at < LIFE;
  if (m.make) {
    if (alive) return r.seats[0] && r.seats[0].key == m.key ? { room: r } : { err: 'taken' };
    return { room: make(m.code, m.key, m.name), changed: 1 };
  }
  return alive ? { room: r } : { err: 'none' };
}

const nextSeat = (r, p) => { for (let k = 1; k <= r.n; k++) { const q = (p + k) % r.n; if (!isOut(r, q)) return q } return (p + 1) % r.n };
// remember how things were, so "Go back one step for everyone" can undo a step or a turn
function snap(r) {
  r.hist.push({ step: r.step, turn: r.turn, last: r.last, called: r.called, east: r.east, win: r.win, dead: r.dead, game: r.game, pkd: r.pk === r.tn ? 1 : 0 });
  if (r.hist.length > 40) r.hist.shift();
  r.want = []; // whatever happens next, nobody is still making up their mind about the last thrown tile
}
function go(r, to, turn) {
  snap(r);
  // the trading (Charleston) is for 4 players. If someone has left, it is skipped, or stops where it is
  if (/^c\d$/.test(to) && [...Array(r.n).keys()].some(i => gone(r, i))) { to = 'e1'; r.cut = r.game }
  // East left before the first turn: the next player starts, and there is no thrown tile yet
  if (to == 'e1' && gone(r, r.east)) { to = 'play'; turn = nextSeat(r, r.east); r.last = -2 }
  if ((to == 'e1' || to == 'play') && [...Array(r.n).keys()].filter(i => !isOut(r, i)).length < 2) { to = 'o1'; turn = undefined } // one player can't play alone
  r.step = to; r.ready = []; r.votes = []; r.sv++;
  if (turn !== undefined) { r.turn = turn; r.called = -1; r.tn++ }
}

// one tap from a phone. Returns 1 if the room changed. key: that phone's secret, online: keys of phones connected now
export function act(r, key, m, online = []) {
  if (!r || !m || typeof m.a != 'string' || r.step == 'over') return 0;
  const a = m.a, me = r.seats.findIndex(s => s && s.key && s.key == key), n = r.n;
  if (!Array.isArray(r.want)) r.want = []; // rooms made before 1.13.0 kept one seat number here
  const here = typeof m.step == 'string' && m.step == r.step, to = step(m.to);
  if (a == 'sit') {
    const p = m.seat; if (!Number.isInteger(p) || p < 0 || p > 3) return 0;
    const s = r.seats[p], name = uniq(r, nm(m.name), me, p);
    if (s === undefined) return 0;
    if (r.step == 'lobby') {
      // the host's own seat can only be taken when the host's phone is away, or a host whose phone died before the start would leave everyone stuck
      if (p == 0 ? !s || me == 0 || online.includes(s.key) : s || me == 0) return 0;
      if (me > 0) r.seats[me] = null;
      r.seats[p] = { key, name: name || (s ? s.name : '') };
      return 1;
    }
    // after the start, a phone can only take back a seat whose phone is away, like after a dead battery.
    // That goes for East's seat too, or a host whose phone died could never come back and nobody could end the party
    if (!s || p >= n || online.includes(s.key) || me >= 0) return 0;
    // someone else sits down in the winner's (or the thrower's) seat while the Mahjong screen is up: the win stays with the player who made it.
    // pn, fn: their names, so no phone shows the newcomer as the winner or the one who pays
    if (r.step == 'won' && r.win && s.key != key && name && name.trim().toLowerCase() != String(s.name || '').trim().toLowerCase()) { if (r.win.p == p && r.win.pn === undefined) r.win = { ...r.win, pn: s.name }; if (r.win.from == p && r.win.fn === undefined) r.win = { ...r.win, fn: s.name } }
    r.seats[p] = { key, name: name || s.name };
    return 1;
  }
  if (me < 0) return 0;
  if (a == 'name') { const v = uniq(r, nm(m.name), me); if (v == r.seats[me].name) return 0; r.seats[me].name = v; return 1 }
  // drop: a player whose phone is gone (dead battery, went home without tapping Leave) is marked as left by someone still at the table.
  // Only for a phone that is not connected right now
  if (a == 'drop' && (r.step == 'lobby' || !Number.isInteger(m.seat) || m.seat < 0 || m.seat >= n || m.seat == me || !r.seats[m.seat] || gone(r, m.seat) || online.includes(r.seats[m.seat].key))) return 0;
  if (a == 'leave' || a == 'drop') {
    const me0 = me; { const me = a == 'drop' ? m.seat : me0;
    if (r.step == 'lobby') { if (me > 0) { r.seats[me] = null; return 1 } return 0 }
    // after the start: this player has gone home. The seat stays, marked as left, so the turn order doesn't change.
    // Their hand is out of this game, nobody waits for their taps, and the next game is dealt without them
    if (!n || me >= n) return 0;
    const s0 = r.step, alive = () => [...Array(n).keys()].filter(i => !isOut(r, i)).length;
    r.seats[me] = { key: '', name: r.seats[me].name, gone: 1 };
    r.ready[me] = 0; r.votes[me] = ''; r.want = [];
    r.sv++;
    // one player can't play alone, whatever step the table is on
    if (s0 != 'won' && s0 != 'o1' && alive() < 2) { r.step = 'o1'; r.ready = []; r.votes = []; r.called = -1; return 1 }
    if (/^c\d$/.test(s0)) { r.hist = []; go(r, 'e1'); r.hist = []; r.cut = r.game; return 1 } // the trading stops: it is for 4 players
    if (s0 == 'play' || s0 == 'e1') {
      // East left before throwing the first tile: nothing has been thrown, so there is nothing to call
      if (s0 == 'e1' && r.east == me) { go(r, 'play', nextSeat(r, me)); r.last = -2 }
      else tidy(r);
    } else if (s0 != 'won' && s0 != 'o1' && typeof m.step == 'string' && m.step == s0 && alive() > 0) {
      const all = f => [...Array(n).keys()].every(i => f(i) || gone(r, i));
      if (step(m.to) && all(i => r.ready[i])) go(r, step(m.to)); // everyone else was already done
      else if (step(m.yes) && r.votes.some(v => v == 'y') && all(i => r.votes[i] == 'y')) go(r, step(m.yes)); // or had already said yes
    }
    return 1; }
  }
  // the host ends the party. If the host has left for good, the next player still here is the host
  if (a == 'end') { if (me != (r.step == 'lobby' ? 0 : [...Array(n).keys()].find(i => !gone(r, i)))) return 0; r.step = 'over'; return 1 }
  if (a == 'start') {
    if (me != 0 || r.step != 'lobby' || !to) return 0;
    const sat = r.seats.filter(Boolean);
    if (sat.length < 2) return 0;
    // close any gaps, so 3 players sit East, South, and West, and 2 players sit East and South
    r.seats = [0, 1, 2, 3].map(i => sat[i] || null); r.n = sat.length; r.east = 0;
    // a fresh table. Nothing to go back to: once the game starts, the seats are set
    r.step = to; r.turn = r.last = r.called = -1; r.want = []; r.ready = []; r.votes = []; r.dead = []; r.win = null; r.hist = []; r.sv++;
    return 1;
  }
  if (!n || !here || r.step == 'lobby') return 0;
  // when only one hand is still alive the game ends and nobody gets paid: 3 dead with 4 players, 2 dead with 3 (docs/RULES.md).
  // With 2 players, a house version, one dead hand ends it the same way
  const out = () => [...Array(n).keys()].filter(i => !isOut(r, i)).length < 2;
  const end = () => { r.step = 'o1'; r.ready = []; r.votes = []; r.sv++; r.called = -1 };
  const s = r.step;
  if (a == 'ready') {
    if (!to || s == 'play' || s == 'won' || s == 'o1') return 0;
    r.ready[me] = m.on ? 1 : 0;
    if ([...Array(n).keys()].every(i => r.ready[i] || gone(r, i))) go(r, to);
    return 1;
  }
  if (a == 'vote') {
    const yes = step(m.yes), no = step(m.no);
    if (!yes || !no || !['y', 'n'].includes(m.v) || s == 'play' || s == 'won' || s == 'o1') return 0;
    r.votes[me] = m.v;
    if (m.v == 'n') go(r, no);
    else if ([...Array(n).keys()].every(i => r.votes[i] == 'y' || gone(r, i))) go(r, yes);
    return 1;
  }
  if (a == 'go') { if (!to || s == 'play' || s == 'won' || s == 'o1') return 0; go(r, to); return 1 }
  if (a == 'pass') {
    if (s == 'e1') { go(r, 'play', nextSeat(r, r.east)); r.last = r.east; if (out()) end(); return 1 } // everyone else has left
    if (s != 'play' || r.turn != me) return 0;
    snap(r); r.last = me; r.turn = nextSeat(r, me); r.called = -1; r.tn++;
    return 1;
  }
  // the player whose turn it is took their tile from the wall. From now on the tile thrown before can't be called (docs/RULES.md, Calling),
  // and nobody is waiting on a call any more
  if (a == 'pick') {
    if (m.tn !== undefined && m.tn !== r.tn) return 0;
    // off: they stepped back to "Pick a tile": the tap was a slip and they have not picked after all
    if (m.off) { if (s != 'play' || r.turn != me || r.pk !== r.tn) return 0; r.pk = -1; return 1 }
    if (s != 'play' || r.turn != me || r.called == me || r.pk === r.tn || r.hold === r.tn) return 0;
    r.pk = r.tn; r.want = [];
    return 1;
  }
  // a player is deciding whether to call the tile just thrown, so every phone can say "wait" instead of "pick".
  // It is not a step: nothing else changes, and any real step clears it
  if (a == 'want') {
    if (s != 'play' || r.dead[me]) return 0;
    // nothing to decide once the tile can't be called: it was their own, it is already taken, or the next player has picked
    if (m.on && (r.last == me && !m.x || r.last == -2 || r.called >= 0 || r.pk === r.tn || r.hold === r.tn)) return 0;
    // more than one player can be deciding at once, so each seat is kept on its own
    if (!!m.on == r.want.includes(me)) return 0;
    r.want = m.on ? [...r.want, me] : r.want.filter(i => i != me);
    return 1;
  }
  if (a == 'call') {
    if (s != 'play' || r.dead[me] || r.called == me) return 0;
    // not your own tile, not a tile someone already called, and not after the next player picked. tn: the turn the phone was looking at,
    // so a call screen left open can't take a later tile
    // x: the phone showed that the app thinks this player threw last, and they said someone threw after them (a turn nobody tapped)
    if (r.last == me && !m.x || r.last == -2 || r.called >= 0 || r.pk === r.tn || r.hold === r.tn) return 0;
    if (m.tn !== undefined && m.tn !== r.tn) return 0;
    // the caller's turn starts now: they put their group face up, skip picking, and discard.
    // Then their "pass" sends play on to their right, so anyone in between misses a turn
    snap(r); r.turn = me; r.called = me; r.tn++;
    return 1;
  }
  if (a == 'win') {
    if ((s != 'play' && s != 'e1') || r.dead[me]) return 0;
    if (m.tn !== undefined && m.tn !== r.tn) return 0; // the table moved on since that phone last looked
    // how: d = on a thrown tile, p = picked it, m = called a tile that was named wrong, so only the player who misnamed it (from) pays
    const how = m.how == 'd' ? 'd' : m.how == 'm' ? 'm' : 'p';
    // a thrown tile can't be claimed once the next player has picked, or when there is none (docs/RULES.md, Calling)
    // The one player who may still claim it is the one who already called it for a group, when that group finishes the hand
    if (how != 'p' && s == 'play' && r.called != me && (r.pk === r.tn || r.hold === r.tn || r.last == -2 || r.called >= 0)) return 0;
    // nobody wins on a tile they threw themselves. x: a player after them threw one at the table and has not tapped yet, as for a call
    if (how != 'p' && s == 'play' && r.last == me && !m.x) return 0;
    if (how != 'p' && s == 'e1') return 0; // nobody has thrown a tile yet
    const f = m.from, v = Number.isInteger(m.v) && m.v > 0 && m.v <= 500 ? m.v : 0;
    go(r, 'won');
    // v: the hand's points from the winner's phone, so every phone shows the same payments. j: were Jokers used
    // ux: the tile was thrown by a later player who had not tapped (x), so the table is really one throw ahead of the room
    const ux = how != 'p' && s == 'play' && Number.isInteger(f) && r.hist.length && r.hist[r.hist.length - 1].turn === f && r.hist[r.hist.length - 1].last !== f ? 1 : 0;
    r.win = { p: me, how, from: how != 'p' && Number.isInteger(f) && f >= 0 && f < n && f != me ? f : -1, v, j: ['y', 'n', 'x'].includes(m.j) ? m.j : '' };
    if (ux) r.win.ux = 1;
    return 1;
  }
  // the winner's phone worked out the hand's points after saying Mahjong (the tiles went into the hand finder late)
  if (a == 'pts') {
    if (s != 'won' || !r.win || r.win.p != me || r.win.pn !== undefined) return 0;
    const v = Number.isInteger(m.v) && m.v > 0 && m.v <= 500 ? m.v : 0, j = ['y', 'n', 'x'].includes(m.j) ? m.j : '';
    if (!v || v == r.win.v && j == r.win.j) return 0;
    r.win = { ...r.win, v, j }; return 1;
  }
  if (a == 'draw') { if (s != 'play' && s != 'e1') return 0; go(r, 'o1'); return 1 }
  if (a == 'dead') {
    if (s != 'play' && !(s == 'e1' && me == r.east)) return 0;
    if (r.dead[me]) return 0;
    snap(r); r.dead = r.dead.slice(); r.dead[me] = 1;
    if (out()) { end(); return 1 }
    // East's hand died before the first throw: the next player starts, with no thrown tile on the table
    if (s == 'e1') { r.step = 'play'; r.turn = nextSeat(r, me); r.called = -1; r.last = -2; r.sv++; r.tn++; r.ready = []; r.votes = []; return 1 }
    tidy(r); // if they had picked or called, the tile thrown before their turn can't be called any more
    return 1;
  }
  if (a == 'turn') {
    const p = m.seat;
    // tapping the name that already has the turn changes nothing. It must not send that player back to "Pick a tile"
    if (s != 'play' || !Number.isInteger(p) || p < 0 || p >= n || isOut(r, p) || p == r.turn) return 0;
    // the table fixed whose turn it is, so the room no longer knows who threw last
    snap(r); r.turn = p; r.called = -1; r.last = -1; r.tn++; r.want = [];
    return 1;
  }
  if (a == 'nowin') {
    // the claimed win was wrong
    if (s != 'won' || !r.win) return 0;
    // it was called on a tile that was named wrong: not a dead hand. The game ends, and the player who misnamed it pays (docs/RULES.md)
    if (m.m) { const f = n == 2 ? 1 - r.win.p : m.from; if (r.win.how == 'p' || !Number.isInteger(f) || f < 0 || f >= n || f == r.win.p) return 0;
      // two phones said it at the same moment: the second one only corrects who misnamed it, and adds no step to undo
      if (r.win.how == 'm') { if (r.win.from === f) return 0; r.win = { ...r.win, from: f }; r.sv++; return 1 }
      snap(r); r.win = { ...r.win, how: 'm', from: f, cv: 1 }; r.sv++; return 1 }
    const w = r.win, p = w.p;
    if (w.cv) r.hist.pop(); // it was first a plain win, then changed to "named wrong": that extra step goes too
    const h = r.hist.pop();
    if (!h) return 0;
    // cv is dropped here: the extra step it stands for is gone now, so a step back to this screen and a second "no" must not take two
    const now = { step: r.step, turn: r.turn, last: r.last, called: r.called, east: r.east, win: w.cv ? { ...w, cv: 0 } : w, dead: r.dead, game: r.game };
    Object.assign(r, h); r.ready = []; r.votes = []; r.sv++; r.tn++; r.win = null; r.want = [];
    r.pk = h.pkd ? r.tn : -1; // the turn player had already picked when the claim came
    // the claimed tile came from a player who threw without tapping: that throw did happen, so their turn is over.
    // Without this they would be told to pick again, and everyone else would read the wrong name as the last thrower
    if (w.ux && w.from >= 0 && w.from == r.turn && !isOut(r, w.from)) { r.last = w.from; r.turn = nextSeat(r, w.from); r.called = -1; r.pk = -1; r.hold = -1 }
    if (m.hid) {
      // nobody saw the tiles (docs/RULES.md, Mahjong by mistake): nothing happens, and play goes on from where it was.
      // A player who had picked before saying it still has that tile, so their phone must say "throw one away", never "pick"
      r.hold = w.how == 'p' && r.step == 'play' && r.turn == p ? r.tn : -1;
      if (out()) end(); else tidy(r);
      return 1;
    }
    // everyone saw the tiles, so that hand is dead and the game goes on.
    // Both the table before the win and the Mahjong screen stay in the history, so going back twice lands where the claim was made
    r.hist.push(h, now); if (r.hist.length > 40) r.hist.shift();
    r.dead = r.dead.slice(); r.dead[p] = 1;
    if (out()) { end(); return 1 }
    // East's own claim on the dealt hand: East threw nothing, so there is nothing to call
    if (r.step == 'e1') { r.last = -2; r.step = 'play'; r.turn = nextSeat(r, r.east); r.called = -1; r.pk = -1 }
    else if (r.turn == p || r.called == p) {
      const had = w.how == 'p' || r.called == p || r.pk === r.tn;
      r.turn = nextSeat(r, p); r.called = -1; r.pk = -1;
      // they had picked or called, so the tile thrown before their turn can't be called any more: -2 = nothing on the table to call
      if (had) r.last = -2;
    }
    tidy(r); // someone may have left while the Mahjong screen was up
    return 1;
  }
  if (a == 'next') {
    if (s != 'won' && s != 'o1') return 0;
    if ([...Array(n).keys()].filter(i => !gone(r, i)).length < 2) return 0; // one player can't play a game
    // after each game East moves one seat to the right, no matter who won
    go(r, 'n1', -1);
    r.east = (r.east + 1) % n; r.dead = []; r.win = null; r.last = -1; r.game++;
    // players who went home are taken out of the seats now, so nobody deals to an empty chair or waits for their taps.
    // The seats close up in turn order. Nothing to go back to: the table has changed
    const stay = [...Array(n).keys()].filter(i => !gone(r, i));
    if (stay.length < n && stay.length >= 2) {
      let e = r.east; while (gone(r, e)) e = (e + 1) % n;
      r.east = stay.indexOf(e); r.seats = [0, 1, 2, 3].map(i => i < stay.length ? r.seats[stay[i]] : null); r.n = stay.length; r.hist = [];
      r.shr = r.game; // the phones say so, and say how to sit, since the pictures show the empty chairs of a smaller table
    }
    return 1;
  }
  if (a == 'back') {
    // sv: the screen the tap came from. A second tap from a slow phone, sent before it saw the first one land, must not undo two steps
    // tn: the same for a turn. A discard does not change sv, so without it a late tap could undo a discard that phone never saw
    if (m.sv !== undefined && m.sv !== r.sv) return 0;
    if (m.tn !== undefined && m.tn !== r.tn) return 0;
    const h = r.hist.pop();
    if (!h) return 0;
    // the step undone was this player's own call: the called tile goes back, so they hold 13 again and nothing is "held"
    const uncall = r.called >= 0 && r.called == r.turn && h.called != r.called;
    const threw = r.last, wasPlay = r.step == 'play', w = r.step == 'won' ? r.win : null, held = r.hold === r.tn && !uncall ? r.turn : -1;
    const pkWas = wasPlay && r.pk === r.tn ? r.turn : -1; // a pick is not a step of its own, so it is not in the step being restored
    Object.assign(r, h); r.ready = []; r.votes = []; r.sv++; r.tn++; r.want = [];
    r.pk = h.pkd || r.step == 'play' && pkWas >= 0 && pkWas == r.turn ? r.tn : -1; // a step back to a turn where the player had picked: they still have that tile
    // the step undone was this player's discard, so they have their turn back with the tile they picked still on their rack.
    // Their phone must say "throw one away", never "pick a tile" again
    // The same goes for a win they claimed after picking, and for a second step back that leaves the turn with the same player
    r.hold = r.step == 'play' && (wasPlay && threw >= 0 && threw == r.turn || w && w.how == 'p' && w.p == r.turn || held >= 0 && held == r.turn) ? r.tn : -1;
    if (r.step == 'n1' || h.step != 'won') r.win = h.win;
    if (r.step == 'play' && out()) { r.win = null; end() } // someone left since then, and only one hand is still in
    // the turn moved past a player who has left, to one who had already picked or was holding 14 tiles: they still have that tile
    else { const t0 = r.turn; tidy(r); if (r.turn != t0) { r.hold = held >= 0 && held == r.turn ? r.tn : -1; if (r.hold < 0 && pkWas >= 0 && pkWas == r.turn) r.pk = r.tn } }
    return 1;
  }
  return 0;
}
