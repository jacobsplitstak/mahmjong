// Checks the "Play together" room rules (worker/room.mjs) without any network. Run: node tests/party-room.test.js
const path = require('path'), url = require('url');
import(url.pathToFileURL(path.join(__dirname, '../worker/room.mjs')).href).then(({ hello, act, view }) => {
  let bad = 0, n = 0;
  const ok = (c, m) => { n++; if (!c) { bad++; console.log('FAIL', m) } };
  const K = ['aaaaaaaaaaaa', 'bbbbbbbbbbbb', 'cccccccccccc', 'dddddddddddd'], code = 'PLJM';
  // making and joining
  ok(hello(null, { code, key: 'short' }).err == 'bad', 'bad key');
  ok(hello(null, { code, key: K[1] }).err == 'none', 'no room yet');
  let r = hello(null, { code, key: K[0], make: 1, name: 'Mom\u202E' }).room;
  ok(r && r.seats[0].name == 'Mom', 'host is East, odd characters removed');
  ok(hello(r, { code, key: K[1], make: 1 }).err == 'taken', 'code taken');
  ok(hello(r, { code, key: K[0], make: 1 }).room == r, 'host comes back');
  ok(!act(r, K[1], { a: 'start', to: 'z1' }), 'stranger cannot start');
  ok(act(r, K[1], { a: 'sit', seat: 3, name: 'Bob' }), 'sit north');
  ok(!act(r, K[2], { a: 'sit', seat: 3, name: 'Al' }), 'seat taken');
  ok(!act(r, K[2], { a: 'sit', seat: 0, name: 'Al' }), 'East is the host');
  ok(act(r, K[2], { a: 'sit', seat: 1, name: 'Al' }), 'sit south');
  ok(act(r, K[2], { a: 'sit', seat: 2, name: 'Al' }) && !r.seats[1] && r.seats[2].name == 'Al', 'change seats in the lobby');
  ok(!act(r, K[1], { a: 'start', to: 'z1' }), 'only the host starts');
  ok(act(r, K[0], { a: 'start', to: 'z1' }), 'start');
  ok(r.n == 3 && r.seats[1].name == 'Al' && r.seats[2].name == 'Bob' && !r.seats[3], '3 players close the gap: East, South, West');
  ok(r.step == 'z1', 'first step');
  // everyone ready moves on, not before
  act(r, K[0], { a: 'ready', step: 'z1', to: 's1', on: 1 }); act(r, K[1], { a: 'ready', step: 'z1', to: 's1', on: 1 });
  ok(r.step == 'z1', 'waits for the last one');
  ok(!act(r, K[2], { a: 'ready', step: 's9', to: 's1', on: 1 }), 'old step ignored');
  act(r, K[1], { a: 'ready', step: 'z1', to: 's1', on: 0 }); act(r, K[2], { a: 'ready', step: 'z1', to: 's1', on: 1 });
  ok(r.step == 'z1', 'undo ready');
  act(r, K[1], { a: 'ready', step: 'z1', to: 's1', on: 1 });
  ok(r.step == 's1' && !r.ready.length, 'all ready');
  ok(act(r, K[1], { a: 'back', step: 's1' }) && r.step == 'z1', 'back');
  act(r, K[0], { a: 'go', step: 'z1', to: 'e1' });
  // turns: East discards, then turns go right. Dead hands are skipped
  ok(act(r, K[2], { a: 'pass', step: 'e1' }) && r.step == 'play' && r.turn == 1 && r.last == 0, 'East discarded, South next');
  ok(!act(r, K[0], { a: 'pass', step: 'play' }), 'not your turn');
  act(r, K[2], { a: 'pass', step: 'play' }); ok(r.turn == 2, 'West next');
  act(r, K[1], { a: 'pass', step: 'play' }); ok(r.turn == 0 && r.last == 2, 'around to East');
  ok(act(r, K[2], { a: 'call', step: 'play' }) && r.turn == 1 && r.called == 1 && r.last == 2, 'South calls West’s tile: now it is South’s turn');
  ok(!act(r, K[2], { a: 'call', step: 'play' }), 'calling twice does nothing');
  ok(act(r, K[2], { a: 'pass', step: 'play' }) && r.turn == 2 && r.called == -1 && r.last == 1, 'South discards, then West, and East missed a turn');
  // going back one step during play undoes one turn, not the whole game
  ok(act(r, K[0], { a: 'back', step: 'play' }) && r.step == 'play' && r.turn == 1 && r.called == 1, 'back undoes one turn');
  act(r, K[2], { a: 'pass', step: 'play' });
  act(r, K[0], { a: 'dead', step: 'play' }); act(r, K[1], { a: 'pass', step: 'play' });
  ok(r.turn == 1, 'dead East is skipped');
  ok(act(r, K[1], { a: 'turn', step: 'play', seat: 2 }) && r.turn == 2, 'fix whose turn');
  // winning, paying, and the next game
  act(r, K[1], { a: 'win', step: 'play', how: 'd', from: 1 });
  ok(r.step == 'won' && r.win.p == 2 && r.win.from == 1 && r.win.v == 0, 'win on a discard');
  // a claimed win that turns out wrong: that hand is dead and play goes on
  ok(act(r, K[2], { a: 'nowin', step: 'won' }) && r.step == 'play' && !r.win && r.dead[2] && r.turn != 2, 'not a win after all: that hand is dead');
  ok(act(r, K[0], { a: 'back', step: 'play' }) && r.step == 'won' && r.win && !r.dead[2], 'and that can be undone too');
  ok(act(r, K[0], { a: 'back', step: 'won' }) && r.step == 'play' && !r.win, 'undo the win itself');
  act(r, K[1], { a: 'win', step: 'play', how: 'd', from: 1, v: 50, j: 'n' });
  ok(r.win.v == 50 && r.win.j == 'n', 'the winner’s phone sends the points');
  ok(act(r, K[0], { a: 'back', step: 'won' }) && r.step == 'play', 'undo again');
  act(r, K[1], { a: 'win', step: 'play', how: 'd', from: 1, v: 9999, j: 'q' }); ok(r.win.v == 0 && r.win.j == '', 'bad points ignored');
  act(r, K[0], { a: 'back', step: 'won' });
  act(r, K[1], { a: 'win', step: 'play', how: 'd', from: 1 });
  ok(act(r, K[0], { a: 'back', step: 'won' }) && r.step == 'play' && !r.win, 'undo a mistaken win');
  act(r, K[1], { a: 'win', step: 'play', how: 'd', from: 2 }); ok(r.win.from == -1, 'you cannot throw your own winning tile');
  ok(act(r, K[0], { a: 'next', step: 'won' }) && r.step == 'n1' && r.east == 1 && !r.dead.length && !r.win && r.game == 2, 'East moves right');
  const v = view(r, [K[0]]);
  ok(v.seats[0].on && !v.seats[1].on && !JSON.stringify(v).includes(K[0]), 'view hides keys, shows who is here');
  // taking over a seat after a phone dies, only when that phone is away
  ok(!act(r, K[3], { a: 'sit', seat: 1, name: 'New' }, [K[0], K[1], K[2]]), 'cannot take a seat that is here');
  ok(act(r, K[3], { a: 'sit', seat: 1, name: '' }, [K[0], K[1]]) && r.seats[1].key == K[3] && r.seats[1].name == 'Al', 'take back an away seat');
  // voting: one no stops it
  r.step = 'c4';
  act(r, K[0], { a: 'vote', step: 'c4', v: 'y', yes: 'c5', no: 'c8' }); ok(r.step == 'c4', 'vote waits');
  act(r, K[3], { a: 'vote', step: 'c4', v: 'n', yes: 'c5', no: 'c8' }); ok(r.step == 'c8', 'anyone can say no');
  ok(!act(r, K[1], { a: 'end' }), 'only the host ends it');
  ok(act(r, K[0], { a: 'end' }) && r.step == 'over', 'end');
  ok(!act(r, K[0], { a: 'ready', step: 'over', to: 's1', on: 1 }), 'nothing after the end');
  // three dead hands end the game, and nobody gets paid
  const r3 = hello(null, { code, key: K[0], make: 1 }).room;
  [1, 2, 3].forEach(i => act(r3, K[i], { a: 'sit', seat: i })); act(r3, K[0], { a: 'start', to: 'e1' }); act(r3, K[0], { a: 'pass', step: 'e1' });
  [1, 2].forEach(i => act(r3, K[i], { a: 'dead', step: 'play' })); ok(r3.step == 'play', 'two dead hands play on');
  act(r3, K[3], { a: 'dead', step: 'play' }); ok(r3.step == 'o1', 'three dead hands end it');
  // junk never throws
  const junk = [null, 1, 'x', {}, { a: 5 }, { a: 'sit', seat: '1' }, { a: 'sit', seat: 99 }, { a: 'win', step: {} }, { a: 'ready', step: 'z1', to: '<b>' }, { a: '__proto__' }];
  const r2 = hello(null, { code, key: K[0], make: 1 }).room;
  for (const j of junk) try { act(r2, K[0], j); act(r2, 'x', j); n++ } catch (e) { bad++; console.log('FAIL junk', j, e.message) }
  console.log('party room checks', n, 'bad', bad);
  process.exit(bad ? 1 : 0);
});
