// Checks the "Play together" room rules (worker/room.mjs) without any network. Run: node tests/party-room.test.js
const path = require('path'), url = require('url');
import(url.pathToFileURL(path.join(__dirname, '../worker/room.mjs')).href).then(({ hello, act, view }) => {
  let bad = 0, n = 0;
  const nmOf = v => { const q = hello(null, { code, key: K[0], make: 1, name: v }).room; return q.seats[0].name };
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
  ok(!act(r, K[2], { a: 'sit', seat: 0, name: 'Al' }, [K[0]]), 'East is the host');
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
  // a claimed win that turns out wrong: that hand is dead. East is dead already, so only one of the 3 hands is left and the game ends
  ok(act(r, K[2], { a: 'nowin', step: 'won' }) && r.step == 'o1' && !r.win && r.dead[2], 'not a win after all: that hand is dead');
  ok(act(r, K[0], { a: 'back', step: 'o1' }) && r.step == 'won' && r.win && !r.dead[2], 'and that can be undone too');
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
  // holes found by the random-tap test (tests/party-fuzz.test.js)
  { let q = hello(null, { code, key: K[0], make: 1, name: 'A' }).room; for (let i = 1; i < 4; i++) act(q, K[i], { a: 'sit', seat: i, name: 'P' + i });
    ok(!act(q, K[1], { a: 'go', step: 'lobby', to: 'z1' }) && !act(q, K[1], { a: 'ready', step: 'lobby', to: 'z1', on: 1 }), 'only Start leaves the lobby');
    act(q, K[0], { a: 'start', to: 'z1' }); ok(!view(q, []).back && !act(q, K[1], { a: 'back', step: 'z1' }) && q.step == 'z1', 'no going back into the lobby');
    for (const to of ['play', 'won', 'o1', 'over', 'lobby']) ok(!act(q, K[1], { a: 'go', step: 'z1', to }) && q.step == 'z1', 'a plain go can’t jump to ' + to);
    ok(!act(q, K[1], { a: 'vote', step: 'z1', v: 'n', yes: 'c5', no: 'won' }), 'nor a vote');
    act(q, K[0], { a: 'go', step: 'z1', to: 'e1' }); act(q, K[0], { a: 'pass', step: 'e1' });
    ok(act(q, K[0], { a: 'back', step: 'play' }) && q.step == 'e1' && q.last == -1, 'undoing East’s first discard clears who threw last');
    act(q, K[0], { a: 'pass', step: 'e1' });
    ok(!act(q, K[2], { a: 'ready', step: 'play', to: 's1', on: 1 }) && q.step == 'play', 'ready can’t leave the game');
    act(q, K[2], { a: 'dead', step: 'play' });
    ok(!act(q, K[2], { a: 'dead', step: 'play' }), 'dead twice does nothing');
    ok(!act(q, K[2], { a: 'win', step: 'play', how: 'p' }) && q.step == 'play', 'a dead hand can’t win');
    ok(!act(q, K[0], { a: 'turn', step: 'play', seat: 2 }), 'a dead hand can’t be given the turn');
    act(q, K[3], { a: 'call', step: 'play' }); act(q, K[3], { a: 'dead', step: 'play' });
    ok(q.called == -1 && q.turn == 0 && !q.dead[q.turn], 'a caller who goes dead gives up the turn');
    act(q, K[0], { a: 'win', step: 'play', how: 'p' }); act(q, K[1], { a: 'next', step: 'won' }); ok(q.game == 2 && q.east == 1, 'next game');
    ok(act(q, K[1], { a: 'back', step: 'n1' }) && q.game == 1 && q.east == 0 && q.step == 'won' && q.win, 'going back from the next game restores the game number');
    // a wrong win by the third hand left alive ends the game, and going back from there gives the win back, not a broken table
    act(q, K[0], { a: 'nowin', step: 'won' }); ok(q.step == 'o1' && !q.win, '3 dead ends the game');
    ok(act(q, K[1], { a: 'back', step: 'o1' }) && q.step == 'won' && q.win && !q.dead[0], 'and that can be undone') }
  // with 2 players, a house version, one dead hand leaves nobody to play against, so the game ends
  { let q = hello(null, { code, key: K[0], make: 1, name: 'A' }).room; act(q, K[1], { a: 'sit', seat: 1, name: 'B' }); act(q, K[0], { a: 'start', to: 'e1' }); act(q, K[0], { a: 'pass', step: 'e1' });
    act(q, K[0], { a: 'dead', step: 'play' }); ok(q.step == 'o1', '2 players, one dead: game over') }
  // with 3 players, 2 dead hands end the game, the same as 3 dead with 4 players (docs/RULES.md)
  { let q = hello(null, { code, key: K[0], make: 1, name: 'A' }).room; for (let i = 1; i < 3; i++) act(q, K[i], { a: 'sit', seat: i, name: 'P' + i }); act(q, K[0], { a: 'start', to: 'e1' }); act(q, K[0], { a: 'pass', step: 'e1' });
    act(q, K[0], { a: 'dead', step: 'play' }); ok(q.step == 'play', '3 players, one dead: play goes on');
    act(q, K[2], { a: 'dead', step: 'play' }); ok(q.step == 'o1', '3 players, two dead: game over') }
  // found by the 13 agent sweep
  { let q = hello(null, { code, key: K[0], make: 1, name: ' Mom ' }).room; ok(q.seats[0].name == 'Mom', 'names are trimmed');
    ok(!act(q, K[0], { a: 'name', name: 'Mom ' }), 'sending the same name again changes nothing, so phones don’t answer each other forever');
    ok(act(q, K[0], { a: 'name', name: 'Mum' }) && q.seats[0].name == 'Mum', 'a new name is taken');
    for (let i = 1; i < 4; i++) act(q, K[i], { a: 'sit', seat: i, name: 'P' + i });
    ok(!act(q, 'zzzzzzzzzzzz', { a: 'sit', seat: 0, name: 'X' }, [K[0]]), 'nobody takes East’s seat in the lobby while the host’s phone is here');
    act(q, K[0], { a: 'start', to: 'e1' });
    ok(!act(q, 'zzzzzzzzzzzz', { a: 'sit', seat: 0, name: 'X' }, [K[0], K[1]]), 'nor while East’s phone is here');
    ok(act(q, 'zzzzzzzzzzzz', { a: 'sit', seat: 0, name: '' }, [K[1]]) && q.seats[0].key == 'zzzzzzzzzzzz' && q.seats[0].name == 'Mum', 'East’s seat can be taken back when East’s phone is away');
    ok(act(q, 'zzzzzzzzzzzz', { a: 'pass', step: 'e1' }) && q.turn == 1, 'and the new phone plays East');
    const W = () => view(q, K).want.join();
    ok(W() == '' && act(q, K[3], { a: 'want', step: 'play', on: 1 }) && W() == '3' && q.turn == 1, 'a player can say they want the thrown tile, and nothing else moves');
    const sv = q.sv, tn = q.tn; ok(!act(q, K[3], { a: 'want', step: 'play', on: 1 }) && q.sv == sv && q.tn == tn, 'saying it twice changes nothing');
    ok(act(q, K[3], { a: 'want', step: 'play', on: 0 }) && W() == '', 'and can take it back');
    // two players can be deciding at once. One backing out must not hide the other (found in round 2)
    act(q, K[3], { a: 'want', step: 'play', on: 1 }); act(q, K[2], { a: 'want', step: 'play', on: 1 }); ok(W() == '3,2', 'two players can want it at once');
    act(q, K[2], { a: 'want', step: 'play', on: 0 }); ok(W() == '3', 'one backing out leaves the other');
    ok(view(q, [K[0], K[1], K[2]]).want.length == 0, 'a phone that dropped out is not shown as deciding');
    act(q, K[3], { a: 'want', step: 'play', on: 0 });
    act(q, K[3], { a: 'want', step: 'play', on: 1 }); act(q, K[1], { a: 'pass', step: 'play' }); ok(W() == '', 'the next discard clears it');
    act(q, K[3], { a: 'want', step: 'play', on: 1 }); act(q, K[3], { a: 'call', step: 'play' }); ok(W() == '' && q.called == 3, 'so does the call');
    const s2 = q.sv; ok(act(q, K[1], { a: 'back', step: 'play', sv: s2 }) && q.called == -1, 'back with the screen’s number works');
    ok(!view(q, []).hold, 'undoing a call does not say the player already picked');
    ok(!act(q, K[1], { a: 'back', step: 'play', sv: s2 }), 'a second back from the same old screen is refused, so a double tap undoes one step');
    const t0 = q.turn; act(q, K[t0], { a: 'pass', step: 'play' }); ok(q.last == t0 && q.turn != t0, 'a discard too early');
    ok(act(q, K[1], { a: 'back', step: 'play' }) && q.turn == t0 && view(q, []).hold == 1, 'going back gives the turn back and says the tile is already picked');
    act(q, K[3], { a: 'want', step: 'play', on: 1 }); ok(view(q, []).hold == 1, 'someone thinking about a call does not change that');
    act(q, K[t0], { a: 'pass', step: 'play' }); ok(!view(q, []).hold, 'the next discard clears it');
    act(q, K[q.turn], { a: 'pass', step: 'play' }); ok(q.last >= 0, 'last discard');
    { const other = (q.turn + 1) % 4, tn0 = q.tn; ok(!act(q, K[1], { a: 'turn', step: 'play', seat: q.turn }) && q.tn == tn0, 'tapping the name that already has the turn changes nothing');
      act(q, K[1], { a: 'turn', step: 'play', seat: other }); ok(q.turn == other && q.last == -1, 'fixing the turn forgets who threw last') }
    ok(act(q, K[3], { a: 'win', step: 'play', how: 'm', from: 2, v: 25, j: 'y' }) && q.win.how == 'm' && q.win.from == 2, 'a win on a tile named wrong records who named it') }
  // round 2 of the sweep
  const mk = (np, to = 'e1') => { const q = hello(null, { code, key: K[0], make: 1, name: 'A' }).room; for (let i = 1; i < np; i++) act(q, K[i], { a: 'sit', seat: i, name: 'P' + i }); act(q, K[0], { a: 'start', to }); if (to == 'e1') act(q, K[0], { a: 'pass', step: 'e1' }); return q };
  { // a wrong Mahjong where nobody saw the tiles: nothing happens, and a player who had picked is not told to pick again
    let q = mk(4); const hl = q.hist.length; act(q, K[1], { a: 'win', step: 'play', how: 'p', v: 25, j: 'y' });
    ok(act(q, K[2], { a: 'nowin', step: 'won', hid: 1 }) && q.step == 'play' && q.turn == 1 && !q.dead[1] && !q.win && view(q, K).hold == 1 && q.hist.length == hl, 'tiles stayed hidden: play goes on, nobody is dead, and the picker is not told to pick again');
    act(q, K[1], { a: 'pass', step: 'play' }); act(q, K[3], { a: 'win', step: 'play', how: 'd', from: 1, v: 25, j: 'y' });
    ok(act(q, K[0], { a: 'nowin', step: 'won', hid: 1 }) && q.turn == 2 && q.last == 1 && !view(q, K).hold && !q.dead[3], 'hidden, on a thrown tile: the tile stays and the turn is where it was');
    // tiles shown: dead, and going back twice lands where the claim was made, not a turn earlier
    act(q, K[2], { a: 'win', step: 'play', how: 'p', v: 25, j: 'y' }); act(q, K[0], { a: 'nowin', step: 'won' });
    ok(q.dead[2] && q.turn == 3 && q.last == -2, 'shown after a pick: dead, the turn moves on, and there is no thrown tile to call');
    act(q, K[0], { a: 'back', step: 'play' }); ok(q.step == 'won' && q.win && q.win.p == 2, 'one step back is the Mahjong screen');
    act(q, K[0], { a: 'back', step: 'won' }); ok(q.step == 'play' && q.turn == 2 && !q.dead[2] && q.last == 1 && view(q, K).hold == 1, 'two steps back is the claimant’s turn, tile already picked') }
  { // going back keeps "already picked" while the turn stays with the same player
    let q = mk(4); act(q, K[3], { a: 'dead', step: 'play' }); act(q, K[1], { a: 'pass', step: 'play' });
    act(q, K[0], { a: 'back', step: 'play' }); ok(q.turn == 1 && view(q, K).hold == 1, 'undo a discard: already picked');
    act(q, K[0], { a: 'back', step: 'play' }); ok(q.turn == 1 && !q.dead[3] && view(q, K).hold == 1, 'a second step back, same player’s turn: still already picked');
    ok(!act(q, K[0], { a: 'back', step: 'play', sv: q.sv, tn: q.tn - 1 }), 'a step back from a phone that has not seen the latest turn is refused') }
  { // a player who leaves for good: nobody waits for them, their turns are skipped, and the next game is dealt without them
    let q = mk(4, 'z1'); act(q, K[0], { a: 'ready', step: 'z1', to: 's1', on: 1 }); act(q, K[1], { a: 'ready', step: 'z1', to: 's1', on: 1 }); act(q, K[3], { a: 'ready', step: 'z1', to: 's1', on: 1 });
    ok(act(q, K[2], { a: 'leave', step: 'z1', to: 's1' }) && q.step == 's1' && view(q, K).seats[2].gone == 1 && view(q, K).seats[2].name == 'P2', 'leaving after the start: the seat is marked as left, and the step everyone else finished moves on');
    ok(!act(q, K[2], { a: 'ready', step: 's1', to: 's2', on: 1 }), 'the phone that left can’t tap any more');
    [0, 1, 3].forEach(i => act(q, K[i], { a: 'ready', step: 's1', to: 'c4', on: 1 })); ok(q.step == 'e1' && view(q, K).cut == 1, 'the others are not kept waiting, and with a player gone the trading is skipped');
    ok(act(q, K[0], { a: 'pass', step: 'e1' }) && q.step == 'play' && q.turn == 1, 'and East starts the game');
    act(q, K[0], { a: 'go', step: 'c5', to: 'e1' }); act(q, K[0], { a: 'pass', step: 'e1' }); act(q, K[1], { a: 'pass', step: 'play' });
    ok(q.turn == 3 && view(q, K).dead[2] == 1, 'their turn is skipped, and they show as out');
    ok(!act(q, K[0], { a: 'turn', step: 'play', seat: 2 }), 'the turn can’t be given to them');
    ok(act(q, K[3], { a: 'leave', step: 'play' }) && q.step == 'play' && q.turn == 0, 'leaving on your own turn passes it on');
    act(q, K[0], { a: 'draw', step: 'play' }); act(q, K[0], { a: 'next', step: 'o1' });
    ok(q.n == 2 && q.seats[0].name == 'A' && q.seats[1].name == 'P1' && !q.seats[2] && q.east == 1 && q.hist.length == 0, 'the next game closes up the seats: 2 players, and East moved on');
    ok(act(q, K[1], { a: 'leave', step: 'n1' }) && view(q, K).seats[1].gone, 'one more leaves'); act(q, K[0], { a: 'go', step: 'n1', to: 'e1' });
    let q2 = mk(3); act(q2, K[1], { a: 'leave', step: 'play' }); ok(q2.step == 'play' && q2.turn == 2, '3 players, one leaves: the other two play on');
    ok(act(q2, 'zzzzzzzzzzzz', { a: 'sit', seat: 1, name: 'New' }, [K[0], K[2]]) && !view(q2, K).seats[1].gone, 'someone can take the seat of a player who left');
    let q3 = mk(2); act(q3, K[1], { a: 'leave', step: 'play' }); ok(q3.step == 'o1', '2 players, one leaves: the game ends') }
  { // a host whose phone died before the start
    let q = hello(null, { code, key: K[0], make: 1, name: 'Host' }).room; act(q, K[1], { a: 'sit', seat: 1, name: 'Al' }, [K[0]]);
    ok(act(q, K[1], { a: 'sit', seat: 0, name: 'Al' }, [K[1]]) && q.seats[0].key == K[1] && !q.seats[1], 'in the lobby the host’s seat can be taken when the host’s phone is away');
    act(q, K[2], { a: 'sit', seat: 1, name: 'Bo' }); ok(act(q, K[1], { a: 'start', to: 'z1' }) && q.n == 2, 'and that phone can start the game') }
  // round 3 of the sweep
  { // calling: not your own tile, not a tile someone already called, not after the next player picked, not from an old screen
    let q = mk(4); // East threw. South's turn
    ok(!act(q, K[0], { a: 'call', step: 'play' }) && !act(q, K[0], { a: 'want', step: 'play', on: 1 }), 'nobody can call the tile they threw themselves');
    ok(!act(q, K[2], { a: 'call', step: 'play', tn: q.tn - 1 }), 'a call from a screen that is one turn old is refused');
    ok(act(q, K[2], { a: 'call', step: 'play', tn: q.tn }) && q.called == 2 && q.turn == 2, 'West calls it');
    ok(!act(q, K[3], { a: 'call', step: 'play' }) && q.called == 2 && q.turn == 2, 'a second call for the same tile is refused: the first caller keeps it');
    ok(!act(q, K[3], { a: 'want', step: 'play', on: 1 }), 'and nobody can start deciding on a tile that is taken');
    act(q, K[2], { a: 'pass', step: 'play' }); // West threw, North's turn
    act(q, K[0], { a: 'want', step: 'play', on: 1 }); ok(view(q, K).want.join() == '0', 'East thinks about West’s tile');
    ok(!act(q, K[1], { a: 'pick', step: 'play' }), 'only the player whose turn it is can say they picked');
    ok(act(q, K[3], { a: 'pick', step: 'play', tn: q.tn }) && view(q, K).pk == 1 && view(q, K).want.length == 0, 'North picks: the phones know, and nobody is waiting on a call any more');
    ok(!act(q, K[0], { a: 'call', step: 'play' }) && !act(q, K[0], { a: 'want', step: 'play', on: 1 }), 'after the next player picked, the earlier tile can’t be called');
    ok(!act(q, K[3], { a: 'pick', step: 'play' }), 'picking twice changes nothing');
    ok(!act(q, K[0], { a: 'win', step: 'play', how: 'd', from: 2, v: 25, j: 'y', tn: q.tn }), 'and it can’t be claimed for Mahjong either');
    ok(act(q, K[3], { a: 'win', step: 'play', how: 'p', v: 25, j: 'y', tn: q.tn }) && q.step == 'won', 'the player who picked can still win');
    act(q, K[1], { a: 'back', step: 'won' }); act(q, K[3], { a: 'pass', step: 'play' }); ok(view(q, K).pk == 0 && q.turn == 0, 'the next turn starts with nothing picked') }
  { // a hand that dies in the middle of its turn takes the chance to call with it
    let q = mk(4); act(q, K[1], { a: 'pick', step: 'play' }); act(q, K[1], { a: 'dead', step: 'play' });
    ok(q.turn == 2 && q.last == -2 && !act(q, K[3], { a: 'call', step: 'play' }), 'a hand dies after picking: the tile thrown before can’t be called any more');
    q = mk(4); act(q, K[2], { a: 'call', step: 'play' }); act(q, K[2], { a: 'dead', step: 'play' });
    ok(q.turn == 3 && q.last == -2, 'a caller’s hand dies: the tile is already in their group');
    q = mk(4); act(q, K[1], { a: 'dead', step: 'play' }); ok(q.turn == 2 && q.last == 0, 'a hand dies before picking: the thrown tile is still there');
    q = mk(3); act(q, K[1], { a: 'dead', step: 'play' }); act(q, K[2], { a: 'pass', step: 'play' }); act(q, K[0], { a: 'pass', step: 'play' });
    ok(q.turn == 2 && q.last == 0, '3 players, one dead: turns pass between the other two');
    act(q, K[2], { a: 'pick', step: 'play' }); act(q, K[2], { a: 'leave', step: 'play' }); ok(q.step == 'o1', 'and the game ends when one of them leaves') }
  { // a wrong Mahjong while someone leaves: the turn never rests on a player who left
    let q = mk(4); act(q, K[1], { a: 'win', step: 'play', how: 'p', v: 25, j: 'y' }); act(q, K[2], { a: 'leave', step: 'won' });
    ok(act(q, K[0], { a: 'nowin', step: 'won' }) && q.turn == 3 && q.last == -2 && view(q, K).dead.join() == '0,1,1,0', 'South dead, West gone: the turn goes on to North');
    q = mk(4); act(q, K[3], { a: 'win', step: 'play', how: 'd', from: 0, v: 25, j: 'y' }); act(q, K[1], { a: 'leave', step: 'won' });
    ok(act(q, K[0], { a: 'nowin', step: 'won' }) && q.turn == 2 && !isNaN(q.tn), 'the player whose turn it was left during the Mahjong screen, tiles shown: the turn moves on');
    // the tile was named wrong: not a dead hand, the game ends and the player who named it pays
    q = mk(4); act(q, K[3], { a: 'win', step: 'play', how: 'd', from: 0, v: 30, j: 'y' });
    ok(!act(q, K[1], { a: 'nowin', step: 'won', m: 1, from: 3 }) && !act(q, K[1], { a: 'nowin', step: 'won', m: 1, from: {} }), 'the winner can’t be the one who named it wrong');
    ok(act(q, K[1], { a: 'nowin', step: 'won', m: 1, from: 0 }) && q.step == 'won' && q.win.how == 'm' && q.win.from == 0 && q.win.v == 30 && !q.dead[3], 'a win is changed to “tile named wrong”: nobody is dead and the points stay');
    q = mk(2); act(q, K[1], { a: 'win', step: 'play', how: 'd', from: 0, v: 30, j: 'y' }); ok(act(q, K[0], { a: 'nowin', step: 'won', m: 1 }) && q.win.from == 0, '2 players: it can only have been the other player');
    q = mk(4); act(q, K[1], { a: 'win', step: 'play', how: 'p', v: 30, j: 'y' }); ok(!act(q, K[0], { a: 'nowin', step: 'won', m: 1, from: 0 }), 'a picked tile has no name to get wrong') }
  { // leaving, and being marked as left by someone else
    let q = mk(4); act(q, K[0], { a: 'next', step: 'o1' });
    q = mk(4, 'c4'); [0, 1, 2].forEach(i => act(q, K[i], { a: 'vote', step: 'c4', v: 'y', yes: 'c5', no: 'c8' }));
    ok(act(q, K[3], { a: 'leave', step: 'c4', yes: 'c5' }) && q.step == 'e1' && view(q, K).cut == 1 && q.hist.length == 0, 'a player leaves in the middle of the trading: it stops, since it is for 4 players');
    q = mk(4, 'c4'); [0, 1, 2].forEach(i => act(q, K[i], { a: 'vote', step: 'c4', v: 'y', yes: 'c5', no: 'c8' }));
    ok(!act(q, K[0], { a: 'drop', step: 'c4', seat: 3 }, K), 'a player whose phone is here can’t be marked as left');
    ok(!act(q, K[0], { a: 'drop', step: 'c4', seat: 0 }, K.slice(0, 3)) && !act(q, 'zzzzzzzzzzzz', { a: 'drop', step: 'c4', seat: 3 }, K.slice(0, 3)), 'not yourself, and not by a phone with no seat');
    ok(act(q, K[0], { a: 'drop', step: 'c4', seat: 3, yes: 'c5' }, K.slice(0, 3)) && view(q, K).seats[3].gone == 1 && q.step == 'e1', 'a player whose phone is away can be marked as left, and the trading stops');
    q = mk(4); const tn0 = q.tn; act(q, K[1], { a: 'pick', step: 'play' }); ok(act(q, K[0], { a: 'drop', step: 'play', seat: 1 }, [K[0], K[2], K[3]]) && q.turn == 2 && q.last == -2 && q.tn > tn0, 'dropped on their own turn after picking: the turn moves on with nothing to call');
    q = mk(4, 'e1'); q = hello(null, { code, key: K[0], make: 1, name: 'A' }).room; for (let i = 1; i < 4; i++) act(q, K[i], { a: 'sit', seat: i, name: 'P' + i }); act(q, K[0], { a: 'start', to: 'e1' });
    ok(act(q, K[0], { a: 'leave', step: 'e1' }) && q.step == 'play' && q.turn == 1 && q.last == -2, 'East leaves before the first throw: nothing to call');
    q = mk(2); act(q, K[1], { a: 'leave', step: 'play' }); ok(q.step == 'o1' && !act(q, K[0], { a: 'next', step: 'o1' }), 'one player left alone can’t start another game');
    q = mk(3); act(q, K[1], { a: 'leave', step: 'play' }); act(q, K[0], { a: 'draw', step: 'play' }); act(q, K[0], { a: 'next', step: 'o1' }); ok(q.n == 2 && view(q, K).shr == 1, 'the next game says the table got smaller') }
  { // two players with the same name, and a seat that is not a number
    let q = hello(null, { code, key: K[0], make: 1, name: 'Bob' }).room; act(q, K[1], { a: 'sit', seat: 1, name: 'bob' }); act(q, K[2], { a: 'sit', seat: 2, name: 'Bob' });
    ok(q.seats[1].name == 'bob 2' && q.seats[2].name == 'Bob 3', 'the same name twice gets a number ' + q.seats[1].name + ', ' + q.seats[2].name);
    act(q, K[2], { a: 'name', name: 'Bob' }); ok(q.seats[2].name == 'Bob 3', 'renaming to a taken name too');
    let bad = 0; for (const seat of [{ toString: 1 }, { valueOf: 1 }, [1], '1', 1.5, NaN, null]) { try { if (act(q, K[3], { a: 'sit', seat, name: 'X' })) bad++ } catch (e) { bad++ } }
    ok(!bad, 'a seat that is not a whole number is refused without a crash') }
  // round 4 of the sweep
  { // a step back never forgets that the turn player had picked
    let q = mk(4); act(q, K[1], { a: 'pick', step: 'play' }); act(q, K[3], { a: 'dead', step: 'play' }); act(q, K[0], { a: 'back', step: 'play' });
    ok(q.turn == 1 && view(q, K).pk == 1, 'someone’s dead hand is undone: the player who had picked is not told to pick again');
    act(q, K[0], { a: 'draw', step: 'play' }); act(q, K[0], { a: 'back', step: 'o1' }); ok(view(q, K).pk == 1, 'the same after “the tiles ran out” is undone');
    ok(act(q, K[1], { a: 'pick', step: 'play', off: 1 }) && view(q, K).pk == 0 && act(q, K[2], { a: 'call', step: 'play' }), 'a slip on “No, keep going” can be taken back, and the tile can be called again');
    q = mk(4); act(q, K[1], { a: 'pick', step: 'play' }); ok(!act(q, K[2], { a: 'pick', step: 'play', off: 1 }), 'only the player who picked can take it back');
    // a thrown tile can't be claimed for Mahjong after the next player picked, or when there is none
    ok(!act(q, K[3], { a: 'win', step: 'play', how: 'd', from: 0, v: 25 }) && !act(q, K[3], { a: 'win', step: 'play', how: 'm', from: 0, v: 25 }), 'no Mahjong on a thrown tile after the next player picked');
    q = mk(4, 'e1'); q = hello(null, { code, key: K[0], make: 1, name: 'A' }).room; for (let i = 1; i < 4; i++) act(q, K[i], { a: 'sit', seat: i, name: 'P' + i }); act(q, K[0], { a: 'start', to: 'e1' });
    ok(!act(q, K[2], { a: 'win', step: 'e1', how: 'd', from: 0, v: 25 }), 'before East’s first throw there is no thrown tile to win on');
    // East's wrong Mahjong on the dealt hand, tiles shown: East is out, and nobody is offered a tile East never threw
    act(q, K[0], { a: 'win', step: 'e1', how: 'p', v: 25 }); act(q, K[1], { a: 'nowin', step: 'won' });
    ok(q.step == 'play' && q.turn == 1 && q.last == -2 && q.dead[0] == 1, 'East’s wrong Mahjong on the dealt hand: no thrown tile is offered');
    q = hello(null, { code, key: K[0], make: 1, name: 'A' }).room; for (let i = 1; i < 4; i++) act(q, K[i], { a: 'sit', seat: i, name: 'P' + i }); act(q, K[0], { a: 'start', to: 'e1' });
    ok(!act(q, K[1], { a: 'dead', step: 'e1' }) && act(q, K[0], { a: 'dead', step: 'e1' }) && q.step == 'play' && q.turn == 1 && q.last == -2, 'East’s hand can die before the first throw: the next player starts');
    act(q, K[2], { a: 'back', step: 'play' }); ok(q.step == 'e1' && !q.dead[0], 'and one step back undoes it') }
  { // "named wrong", then "it doesn't win after all": back at the table, never a win for the first seat
    let q = mk(4); act(q, K[3], { a: 'win', step: 'play', how: 'd', from: 0, v: 30, j: 'y' }); act(q, K[1], { a: 'nowin', step: 'won', m: 1, from: 0 });
    ok(act(q, K[1], { a: 'nowin', step: 'won', hid: 1 }) && q.step == 'play' && q.win == null && q.turn == 1 && !q.dead[3], 'named wrong, then “tiles stayed hidden”: play goes on where it was');
    q = mk(4); act(q, K[3], { a: 'win', step: 'play', how: 'd', from: 0, v: 30, j: 'y' }); act(q, K[1], { a: 'nowin', step: 'won', m: 1, from: 0 });
    ok(act(q, K[1], { a: 'nowin', step: 'won' }) && q.step == 'play' && q.dead[3] == 1, 'named wrong, then “tiles were shown”: that hand is dead and play goes on');
    // the winner's phone can send the hand's points late
    q = mk(4); act(q, K[1], { a: 'win', step: 'play', how: 'p', v: 0 });
    ok(!act(q, K[0], { a: 'pts', step: 'won', v: 50, j: 'n' }) && act(q, K[1], { a: 'pts', step: 'won', v: 50, j: 'n' }) && q.win.v == 50 && q.win.j == 'n', 'only the winner can send the points late');
    ok(!act(q, K[1], { a: 'pts', step: 'won', v: 50, j: 'n' }) && !act(q, K[1], { a: 'pts', step: 'won', v: 9999 }) && !act(q, K[1], { a: 'pts', step: 'won', v: {} }), 'the same points twice, or junk, change nothing') }
  { // leaving
    let q = mk(4, 's1'); for (const i of [1, 2, 3]) act(q, K[i], { a: 'leave', step: 's1' });
    ok(q.step == 'o1', 'everyone else leaves during set-up: the game ends, nobody deals alone');
    q = mk(4, 's1'); act(q, K[0], { a: 'leave', step: 's1' }); [1, 2, 3].forEach(i => act(q, K[i], { a: 'ready', step: 's1', to: 'e1', on: 1 }));
    ok(q.step == 'play' && q.turn == 1 && q.last == -2, 'East left during set-up: the next player starts');
    ok(!act(q, K[2], { a: 'end' }) && act(q, K[1], { a: 'end' }) && q.step == 'over', 'the host left for good: the next player still here can end the party');
    // taking your own seat back on a new phone keeps your name
    q = mk(4); ok(act(q, 'nnnnnnnnnnnn', { a: 'sit', seat: 2, name: q.seats[2].name }, [K[0], K[1], K[3]]) && !/ 2$/.test(q.seats[2].name), 'taking your seat back does not rename you ' + q.seats[2].name);
    ok(nmOf('A\u200b\u200d\ufeff') == 'A', 'letters nobody can see are taken out of names') }
  // round 5 of the sweep
  { let q = mk(4); act(q, K[2], { a: 'call', step: 'play' });
    ok(act(q, K[2], { a: 'win', step: 'play', how: 'd', from: 0, v: 25 }) && q.step == 'won' && q.win.from == 0, 'the player who called a tile for a group can still say it finished the hand');
    q = mk(4); ok(!act(q, K[0], { a: 'win', step: 'play', how: 'd', from: 1, v: 25 }) && !act(q, K[0], { a: 'win', step: 'play', how: 'm', from: 1, v: 25 }), 'nobody wins on a tile they threw themselves');
    // two phones say "named wrong" at the same moment
    act(q, K[3], { a: 'win', step: 'play', how: 'd', from: 0, v: 25 }); act(q, K[1], { a: 'nowin', step: 'won', m: 1, from: 0 }); const hl = q.hist.length;
    ok(act(q, K[2], { a: 'nowin', step: 'won', m: 1, from: 1 }) && q.win.from == 1 && q.hist.length == hl && !act(q, K[2], { a: 'nowin', step: 'won', m: 1, from: 1 }), 'a second “named wrong” only corrects who said it');
    ok(act(q, K[1], { a: 'nowin', step: 'won', hid: 1 }) && q.step == 'play' && q.win == null, 'and “it doesn’t win” after that goes back to the table, with no winner');
    // a pick is kept when a step that came before it is undone
    q = mk(4); act(q, K[3], { a: 'dead', step: 'play' }); act(q, K[1], { a: 'pick', step: 'play' }); act(q, K[0], { a: 'back', step: 'play' });
    ok(!q.dead[3] && q.turn == 1 && view(q, K).pk == 1, 'a dead hand marked by mistake is undone after the turn player picked: they are not told to pick again');
    // a call by mistake, a discard, and two steps back: the caller holds 13 again and must pick
    q = mk(4); act(q, K[1], { a: 'call', step: 'play' }); act(q, K[1], { a: 'pass', step: 'play' }); act(q, K[0], { a: 'back', step: 'play' });
    ok(q.turn == 1 && q.hold === q.tn && q.called == 1, 'one step back: the caller has the turn and 14 tiles');
    act(q, K[0], { a: 'back', step: 'play' }); ok(q.turn == 1 && q.hold !== q.tn && q.called == -1 && view(q, K).pk == 0 && act(q, K[2], { a: 'call', step: 'play' }), 'two steps back: the call is undone, so they pick, and the tile can be called again') }

  // round 6 of the sweep
  { let q = mk(4); ok(!act(q, K[0], { a: 'win', step: 'play', how: 'd', from: 1, v: 25 }) && act(q, K[0], { a: 'win', step: 'play', how: 'd', from: 1, v: 25, x: 1 }) && q.step == 'won' && q.win.p == 0 && q.win.from == 1, 'a player after the thrower threw at the table without tapping: the thrower can still say Mahjong on it');
    // named wrong, it doesn't win (shown), one step back, it doesn't win (hidden): one step each time, never two
    q = mk(4); const h0 = q.hist.length; act(q, K[2], { a: 'win', step: 'play', how: 'd', from: 0, v: 25 }); act(q, K[1], { a: 'nowin', step: 'won', m: 1, from: 0 });
    act(q, K[1], { a: 'nowin', step: 'won' }); ok(q.step == 'play' && q.dead[2], 'named wrong, then it does not win and the tiles were shown: a dead hand');
    act(q, K[0], { a: 'back', step: 'play' }); ok(q.step == 'won' && q.win && q.win.how == 'm', 'one step back: the Mahjong screen again');
    act(q, K[1], { a: 'nowin', step: 'won', hid: 1 }); ok(q.step == 'play' && q.turn == 1 && q.last == 0 && q.hist.length == h0 && !q.dead[2], 'then nobody saw the tiles: play goes on from the same turn, not a whole turn earlier ' + q.step + q.turn + q.last + ' ' + q.hist.length + '/' + h0);
    // a step back over the discard of a player who has left: the next player keeps the tile they picked
    q = mk(4); act(q, K[1], { a: 'pick', step: 'play' }); act(q, K[1], { a: 'pass', step: 'play' }); act(q, K[2], { a: 'pick', step: 'play' }); act(q, K[1], { a: 'leave' }); act(q, K[0], { a: 'back', step: 'play' });
    ok(q.turn == 2 && (view(q, K).pk == 1 || view(q, K).hold == 1), 'the thrower left and their throw is undone: the next player is not told to pick twice ' + q.turn + view(q, K).pk + view(q, K).hold) }

  // round 7: someone else sits in the winner's seat while the Mahjong screen is up. The win stays with the player who made it
  { const q = mk(4); act(q, K[2], { a: 'win', step: 'play', how: 'd', from: 0, v: 25 }); const wn = q.seats[2].name; act(q, K[2], { a: 'leave' });
    ok(act(q, 'kkkkkkkkkkkkkkkkkkkkkkkk'.slice(0, K[0].length), { a: 'sit', seat: 2, name: 'Dan' }, K.filter((x, i) => i != 2)) && q.win.p == 2 && q.win.pn === wn, 'a newcomer in the winner’s seat does not become the winner ' + JSON.stringify(q.win));
    ok(!act(q, 'kkkkkkkkkkkkkkkkkkkkkkkk'.slice(0, K[0].length), { a: 'pts', step: 'won', v: 50, j: 'n' }), 'and can’t send points for that win') }

  // round 7: Bob threw without tapping, Ann (who threw before him) wrongly says Mahjong on his tile, then takes it back. Bob's turn is over
  { const q = mk(4), bob = q.turn;
    ok(q.last == 0 && bob == 1 && act(q, K[0], { a: 'win', step: 'play', how: 'd', from: bob, x: 1 }) && q.win.ux == 1, 'a win on an untapped throw is noted ' + JSON.stringify(q.win));
    act(q, K[bob], { a: 'nowin', step: 'won', hid: 1 });
    ok(q.step == 'play' && q.last == bob && q.turn == 2 && q.pk != q.tn, 'taken back: the untapped thrower is not asked to pick again ' + JSON.stringify([q.step, q.last, q.turn])) }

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
