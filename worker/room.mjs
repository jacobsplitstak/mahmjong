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
const nm = s => typeof s == 'string' ? s.replace(/[\u0000-\u001f\u007f\u202A-\u202E\u2066-\u2069]/g, '').trim().slice(0, 16) : '';

function make(code, key, name) {
  return { code, v: 1, sv: 1, tn: 0, at: Date.now(), seats: [{ key, name: nm(name) }, null, null, null], n: 0, step: 'lobby',
    east: 0, turn: -1, last: -1, called: -1, ready: [], votes: [], dead: [], win: null, hist: [], game: 1 };
}

// what every phone sees: everything but the keys
export function view(r, online) {
  return { code: r.code, v: r.v, sv: r.sv, tn: r.tn, n: r.n, step: r.step, east: r.east, turn: r.turn, last: r.last, called: r.called,
    ready: r.ready, votes: r.votes, dead: r.dead, win: r.win, game: r.game, back: r.hist.length > 0,
    seats: r.seats.map(s => s && { name: s.name, on: online.includes(s.key) }) };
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

const nextSeat = (r, p) => { for (let k = 1; k <= r.n; k++) { const q = (p + k) % r.n; if (!r.dead[q]) return q } return (p + 1) % r.n };
// remember how things were, so "Go back one step for everyone" can undo a step or a turn
function snap(r) {
  r.hist.push({ step: r.step, turn: r.turn, last: r.last, called: r.called, east: r.east, win: r.win, dead: r.dead });
  if (r.hist.length > 40) r.hist.shift();
}
function go(r, to, turn) {
  snap(r);
  r.step = to; r.ready = []; r.votes = []; r.sv++;
  if (turn !== undefined) { r.turn = turn; r.called = -1; r.tn++ }
}

// one tap from a phone. Returns 1 if the room changed. key: that phone's secret, online: keys of phones connected now
export function act(r, key, m, online = []) {
  if (!r || !m || typeof m.a != 'string' || r.step == 'over') return 0;
  const a = m.a, me = r.seats.findIndex(s => s && s.key == key), n = r.n;
  const here = typeof m.step == 'string' && m.step == r.step, to = typeof m.to == 'string' && STEP.test(m.to) ? m.to : '';
  if (a == 'sit') {
    const p = m.seat, s = Number.isInteger(p) ? r.seats[p] : undefined, name = nm(m.name);
    if (p < 1 || p > 3 || s === undefined) return 0;
    if (r.step == 'lobby') {
      if (s || me == 0) return 0;
      if (me > 0) r.seats[me] = null;
      r.seats[p] = { key, name };
      return 1;
    }
    // after the start, a phone can only take back a seat whose phone is away, like after a dead battery
    if (!s || p >= n || online.includes(s.key) || me >= 0) return 0;
    r.seats[p] = { key, name: name || s.name };
    return 1;
  }
  if (me < 0) return 0;
  if (a == 'name') { r.seats[me].name = nm(m.name); return 1 }
  if (a == 'leave') {
    if (r.step == 'lobby' && me > 0) { r.seats[me] = null; return 1 }
    return 0;
  }
  if (a == 'end') { if (me != 0) return 0; r.step = 'over'; return 1 }
  if (a == 'start') {
    if (me != 0 || r.step != 'lobby' || !to) return 0;
    const sat = r.seats.filter(Boolean);
    if (sat.length < 2) return 0;
    // close any gaps, so 3 players sit East, South, and West, and 2 players sit East and South
    r.seats = [0, 1, 2, 3].map(i => sat[i] || null); r.n = sat.length; r.east = 0;
    go(r, to);
    return 1;
  }
  if (!n || !here) return 0;
  const s = r.step;
  if (a == 'ready') {
    if (!to) return 0;
    r.ready[me] = m.on ? 1 : 0;
    if ([...Array(n).keys()].every(i => r.ready[i])) go(r, to);
    return 1;
  }
  if (a == 'vote') {
    const yes = typeof m.yes == 'string' && STEP.test(m.yes) ? m.yes : '', no = typeof m.no == 'string' && STEP.test(m.no) ? m.no : '';
    if (!yes || !no || !['y', 'n'].includes(m.v)) return 0;
    r.votes[me] = m.v;
    if (m.v == 'n') go(r, no);
    else if ([...Array(n).keys()].every(i => r.votes[i] == 'y')) go(r, yes);
    return 1;
  }
  if (a == 'go') { if (!to || s == 'play' || s == 'won' || s == 'o1') return 0; go(r, to); return 1 }
  if (a == 'pass') {
    if (s == 'e1') { r.last = r.east; go(r, 'play', nextSeat(r, r.east)); return 1 }
    if (s != 'play' || r.turn != me) return 0;
    snap(r); r.last = me; r.turn = nextSeat(r, me); r.called = -1; r.tn++;
    return 1;
  }
  if (a == 'call') {
    if (s != 'play' || r.dead[me] || r.called == me) return 0;
    // the caller's turn starts now: they put their group face up, skip picking, and discard.
    // Then their "pass" sends play on to their right, so anyone in between misses a turn
    snap(r); r.turn = me; r.called = me; r.tn++;
    return 1;
  }
  if (a == 'win') {
    if (s != 'play' && s != 'e1') return 0;
    const how = m.how == 'd' ? 'd' : 'p', f = m.from, v = Number.isInteger(m.v) && m.v > 0 && m.v <= 500 ? m.v : 0;
    go(r, 'won');
    // v: the hand's points from the winner's phone, so every phone shows the same payments. j: were Jokers used
    r.win = { p: me, how, from: how == 'd' && Number.isInteger(f) && f >= 0 && f < n && f != me ? f : -1, v, j: ['y', 'n', 'x'].includes(m.j) ? m.j : '' };
    return 1;
  }
  if (a == 'draw') { if (s != 'play' && s != 'e1') return 0; go(r, 'o1'); return 1 }
  if (a == 'dead') {
    if (s != 'play') return 0;
    snap(r); r.dead = r.dead.slice(); r.dead[me] = 1;
    // with 3 dead hands the game ends and nobody gets paid
    if (r.dead.filter(Boolean).length >= 3) { go(r, 'o1'); return 1 }
    if (r.turn == me) { r.turn = nextSeat(r, me); r.tn++ }
    return 1;
  }
  if (a == 'turn') {
    const p = m.seat;
    if (s != 'play' || !Number.isInteger(p) || p < 0 || p >= n) return 0;
    snap(r); r.turn = p; r.called = -1; r.tn++;
    return 1;
  }
  if (a == 'nowin') {
    // the claimed win was wrong. Everyone saw the tiles, so that hand is dead and the game goes on
    if (s != 'won' || !r.win) return 0;
    const p = r.win.p, h = r.hist.pop();
    if (!h) return 0;
    const now = { step: r.step, turn: r.turn, last: r.last, called: r.called, east: r.east, win: r.win, dead: r.dead };
    Object.assign(r, h); r.hist.push(now); r.ready = []; r.votes = []; r.sv++; r.tn++; r.win = null;
    r.dead = r.dead.slice(); r.dead[p] = 1;
    if (r.dead.filter(Boolean).length >= 3) { go(r, 'o1'); return 1 }
    if (r.step == 'e1') { r.last = r.east; r.step = 'play'; r.turn = nextSeat(r, r.east); r.called = -1 }
    else if (r.turn == p || r.called == p) { r.turn = nextSeat(r, p); r.called = -1 }
    return 1;
  }
  if (a == 'next') {
    if (s != 'won' && s != 'o1') return 0;
    // after each game East moves one seat to the right, no matter who won
    go(r, 'n1', -1);
    r.east = (r.east + 1) % n; r.dead = []; r.win = null; r.last = -1; r.game++;
    return 1;
  }
  if (a == 'back') {
    const h = r.hist.pop();
    if (!h) return 0;
    Object.assign(r, h); r.ready = []; r.votes = []; r.sv++; r.tn++;
    if (r.step == 'n1' || h.step != 'won') r.win = h.win;
    return 1;
  }
  return 0;
}
