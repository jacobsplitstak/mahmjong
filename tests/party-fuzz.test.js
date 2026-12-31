// Random and garbage taps on the "Play together" room (worker/room.mjs), thousands of games' worth, checking after every tap
// that the room still makes sense. Run: node tests/party-fuzz.test.js
const path = require('path'), url = require('url');
import(url.pathToFileURL(path.join(__dirname, '../worker/room.mjs')).href).then(({ hello, act, view }) => {
  let seed = 11; const rnd = n => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return Math.floor(seed / 0x7fffffff * n) }, pick = a => a[rnd(a.length)];
  const K = ['aaaaaaaaaaaa', 'bbbbbbbbbbbb', 'cccccccccccc', 'dddddddddddd', 'eeeeeeeeeeee'], bad = {}, seen = {};
  const fail = (m, r, a) => { bad[m] = (bad[m] || 0) + 1; if (bad[m] < 3) console.log('FAIL', m, JSON.stringify(a), JSON.stringify(r).slice(0, 400)) };
  const junk = () => pick([undefined, null, -1, 0, 1, 2, 3, 4, 99, 1.5, '1', 'play', '', {}, [], true, 'x'.repeat(50), '__proto__', NaN]);
  const STEPS = ['z1', 's1', 's6', 'c1', 'c4', 'e1', 'play', 'won', 'o1', 'n1', 'lobby', 'over'];
  const ACTS = ['pts', 'pick', 'pick', 'drop', 'sit', 'name', 'leave', 'start', 'ready', 'vote', 'go', 'pass', 'call', 'win', 'draw', 'dead', 'turn', 'nowin', 'next', 'back', 'pass', 'pass', 'pass', 'call', 'ready', 'ready', 'want', 'want', 'zzz'];
  const check = (r, a, before, changed) => {
    const n = r.n, S = r.step, int = (v, lo, hi) => Number.isInteger(v) && v >= lo && v < hi;
    if (!changed && JSON.stringify(r) != before) fail('a refused tap still changed the room', r, a);
    if (S == 'won' && !(r.win && int(r.win.p, 0, n) && r.seats[r.win.p])) fail('the Mahjong screen has no real winner', r, a);
    if (S != 'won' && S != 'n1' && S != 'n2' && r.win) fail('a winner is left over away from the Mahjong screen', r, a);
    if (typeof S != 'string' || !/^[a-z][a-z0-9]{0,5}$/.test(S)) fail('step is not a step name', r, a);
    if (view(r, []).want === undefined) fail('view has no want', r, a);
    if (S == 'lobby' || S == 'over') return;
    if (!int(n, 2, 5)) fail('player count', r, a);
    if (!int(r.east, 0, n)) fail('East is not a seat', r, a);
    if (!int(r.turn, -1, n) || !int(r.last, -2, n) || !int(r.called, -1, n)) fail('turn, last or called is not a seat', r, a);
    if (r.seats.slice(0, n).some(s => !s) || r.seats.slice(n).some(Boolean)) fail('seats have a gap', r, a);
    if (r.seats.some(s => s && s.gone && s.key)) fail('a player who left still has a key', r, a);
    if (r.hist.length > 40) fail('history too long', r, a);
    if ((S == 'won') != !!r.win) fail('win and step disagree', r, a);
    if (r.win && (!int(r.win.p, 0, n) || !int(r.win.from, -1, n) || r.win.from == r.win.p || !['d', 'p', 'm'].includes(r.win.how) || !int(r.win.v, 0, 501) || !['', 'y', 'n', 'x'].includes(r.win.j))) fail('win record', r, a);
    if (r.win && r.dead[r.win.p]) fail('a dead hand won', r, a);
    // out of this game: a dead hand, or a player who left the party
    const D = view(r, K).dead, dead = D.filter(Boolean).length;
    if (D.length != n) fail('the view’s dead list is not one per seat', r, a);
    if (r.dead.length > n || r.ready.length > n || r.votes.length > n) fail('a list is longer than the table', r, a);
    if (S == 'play') {
      if (!int(r.turn, 0, n)) fail('nobody’s turn during play', r, a);
      else if (D[r.turn]) fail('a dead hand has the turn', r, a);
      if (r.called != -1 && r.called != r.turn) fail('the caller does not have the turn', r, a);
      if (r.last >= 0 && r.last == r.turn) fail('a player is offered their own thrown tile', r, a);
      if (r.called >= 0 && r.pk === r.tn) fail('a tile was called after the next player picked', r, a);
      if (n - dead < 2) fail('play goes on with one hand left, or none', r, a);
      if (!Array.isArray(r.want) || r.want.some(w => !int(w, 0, n) || D[w]) || new Set(r.want).size != r.want.length) fail('want is not a list of live seats', r, a);
    }
    const v = JSON.stringify(view(r, [K[0]]));
    if (K.some(k => v.includes(k))) fail('a key leaked', r, a);
    if (v.length > 4000 || JSON.stringify(r).length > 20000) fail('room grew too big', r, a);
  };
  let taps = 0, games = 0;
  for (let g = 0; g < 4000; g++) {
    let r = hello(null, { code: 'PLJM', key: K[0], make: 1, name: 'A' }).room; const n = 2 + rnd(3), wild = g % 4 == 0;
    for (let i = 1; i < n; i++) act(r, K[i], { a: 'sit', seat: i, name: 'P' + i });
    if (rnd(8)) act(r, K[0], { a: 'start', to: 'z1' });
    if (rnd(4) && r.n) r.step = pick(['e1', 'c4', 's1']);
    for (let t = 0; t < 120; t++) {
      const key = wild && !rnd(6) ? pick([...K, 'short', '', null]) : K[rnd(n)], cur = r.step;
      const a = { a: pick(ACTS), step: wild && !rnd(5) ? pick(STEPS) : cur, to: wild && !rnd(4) ? junk() : pick(['s1', 'c1', 'e1', 'z1', 'n2', 'c5']) };
      if (a.a == 'ready' || a.a == 'want') a.on = rnd(4) ? 1 : 0;
      if (a.a == 'nowin' && rnd(2)) a.hid = 1; else if (a.a == 'nowin' && !rnd(3)) { a.m = 1; a.from = wild ? junk() : rnd(n) }
      if (a.a == 'pick' && !rnd(4)) a.off = 1;
      if (a.a == 'pts') { a.v = wild ? junk() : pick([25, 30, 50]); a.j = wild ? junk() : pick(['y', 'n', 'x']) }
      if (a.a == 'drop') a.seat = wild && !rnd(3) ? junk() : rnd(4);
      if (['call', 'win', 'pick'].includes(a.a) && rnd(3)) a.tn = rnd(6) ? r.tn : junk();
      if (a.a == 'leave' && rnd(8)) a.a = 'pass'; // leaving for good is rare
      if (a.a == 'vote') { a.v = wild && !rnd(4) ? junk() : pick(['y', 'y', 'y', 'n']); a.yes = 'c5'; a.no = 'c8' }
      if (a.a == 'win') { a.how = pick(['d', 'p', 'm', junk()]); a.from = wild ? junk() : rnd(n); a.v = wild ? junk() : pick([25, 30, 50, 0, 501]); a.j = pick(['y', 'n', 'x', junk()]) }
      if (a.a == 'turn' || a.a == 'sit') { a.seat = wild && !rnd(3) ? junk() : rnd(4); a.name = pick(['Zed', junk()]) }
      if (a.a == 'name') a.name = junk();
      if (wild && !rnd(60)) a.seat = pick([{ toString: 1 }, { valueOf: 1 }, [1], '1', 1e99, -0]);
      const before = JSON.stringify(r); let ch = 0;
      try { ch = act(r, key, wild && !rnd(40) ? junk() : a, rnd(2) ? K.slice(0, n) : []) } catch (e) { fail('crash: ' + e.message, r, a) }
      taps++; seen[r.step] = (seen[r.step] || 0) + 1; check(r, a, before, ch);
      if (r.step == 'over') break;
      // going back one step right after a tap that changed the table puts everything back as it was
      if (ch && !rnd(6) && ['pass', 'call', 'dead', 'turn', 'win', 'draw', 'next', 'go'].includes(a.a) && !(a.a == 'dead' && r.step == 'o1')) {
        const was = JSON.parse(before), b4 = JSON.stringify(r); let ok2 = 0; try { ok2 = act(r, K[0], rnd(2) ? { a: 'back', step: r.step } : { a: 'back', step: r.step, sv: r.sv, tn: r.tn }) } catch (e) { fail('crash going back: ' + e.message, r, a) }
        if (ok2) for (const f of ['step', 'turn', 'last', 'called', 'east', 'game']) if (JSON.stringify(r[f]) != JSON.stringify(was[f])) fail('going back did not restore ' + f + ' after ' + a.a, r, a);
        if (ok2 && JSON.stringify(Array.from({ length: 4 }, (_, i) => r.dead[i] ? 1 : 0)) != JSON.stringify(Array.from({ length: 4 }, (_, i) => was.dead[i] ? 1 : 0))) fail('going back did not restore dead hands after ' + a.a, r, a);
        check(r, { a: 'back' }, b4, ok2);
      }
    }
    games++;
  }
  const nb = Object.values(bad).reduce((a, b) => a + b, 0);
  console.log('party fuzz: rooms', games, 'taps', taps, 'steps seen', Object.keys(seen).join(' '), 'kinds of problem', Object.keys(bad).length, 'bad', nb);
  for (const k in bad) console.log('  ', bad[k], k);
  process.exit(nb ? 1 : 0);
});
