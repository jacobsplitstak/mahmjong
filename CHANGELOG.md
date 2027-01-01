# What's new in MahmJong

This file is the only place changes are written down. The build turns it into the "What's new" list
at the bottom of the app, which shows the newest 5 versions.

How to add a release:
1. Raise the version in package.json (for example 1.3.0 to 1.4.0).
2. Add a section at the top with that version and today's date, exactly like the ones below.
3. Write one short line per change, starting with "- ". Plain words a beginner's parent would understand. No em dashes.
4. Run `npm run build`. It stops with a message if the top version doesn't match package.json.

## 1.13.14 (2027-01-01)

- Play together: after “Undo last game” twice, when the game on top of the “Removed” box was typed in by hand, the game you add next is that game again. Before, it took another game’s place and the old one could be counted twice. The same goes when the second Undo takes off a game the table cancelled: the game you type next is the one you took off first.
- One shared phone: when a player whose hand died during the set-up hands the phone on, the next player still gets “Nobody has thrown a tile yet”, so East is not told to pick a tile.
- Wording: a reminder that names two games says to tap that game’s button, and the “Is this another game?” question no longer gives the last game a number, which could clash with the game number in a reminder.

## 1.13.13 (2027-01-01)
- Play together: a "Mahjong" that was taken back and said again is treated as a win, not as a cancelled game. A saved "Nobody won" that the table then ended with a win can be mended and goes back in its own place.
- Play together: while you are mending a game you took off, the reminders for other games wait, so a game can't be saved in another game's place. They come back afterwards, in game order. A reminder that names two games has an OK button for each game.
- Playing alone: the question "Is this another game?" now names the last game on the scoreboard, so nobody takes the wrong game off.
- One shared phone: after a hand dies during set-up, that player is not asked to throw the first tile. The app shows the "out" screen once the trading is done.

## 1.13.12 (2027-01-01)
- Play together: a game the table cancelled, or one nobody won, is never asked for again after you take it off with "Undo last game". Answers you had picked before that Undo are emptied, so they can't be saved as the wrong game. A "Mahjong" that is taken back and then said again keeps its warning.
- Play together: when you take two games off and the table moves on, the reminder now names both games, and it is still there after the page is closed and opened again.
- Play together: if someone left for good and the table went on with fewer players, that smaller game is no longer filled in on your old scoreboard when you leave. The one-time question after "Undo last game" now says exactly what matches.
- One shared phone: a wrong "Mahjong" during the trading, with the tiles shown, goes back to the trading step for the other players.

## 1.13.11 (2027-01-01)

- Play together: the app no longer guesses which game you are adding after “Undo last game.” If the answers look like the “Mahjong” on the table now, it asks once.
- A party game you took off and did not add again now goes on the reminder list, so it is never forgotten without a word. If you took off two games, the second one stays in the “Removed” box.
- “See who pays” on the Play tab always brings the table’s win back to the top of the Score tab.
- If a player left and the table is smaller, “Undo last game” asks first when that game could not be added again with everyone in it.
- The note after a wrong “Mahjong” during set-up shows once and then goes. A claim on a thrown tile, or a player who is out, no longer goes back to set-up.

## 1.13.10 (2027-01-01)

- Play together: fixing an older game with “Undo last game” is simpler and safer. The app now remembers which game the answers at the top belong to, so a win can no longer be saved in the wrong game’s place or added twice.
- If someone says “Mahjong” before the removed game is added again, the table’s win takes over the top and a note says the removed game is not back yet.
- “Put it back as it was” after such an Undo also brings the table’s win back, so the top is never left empty.
- After leaving a party, “Undo last game” on a game with a warning empties the answers at the top, so two games can’t be mixed. The warning also stays if another question stops the next game from being added.
- A “Mahjong” found in the hand finder during the trading that turns out wrong now goes back to the trading step, not into the middle of a turn.

## 1.13.9 (2027-01-01)
- Party, fixing an older game late: when you undo a game the table changed while the next game’s “Mahjong” is already on screen, the game you add again keeps its own place, and the new win is filled in again after it. Before, the fixed game could be counted as the new one.
- A game with a warning can’t be buried without a word: adding another game after it asks first. The Play tab points to the warning on every step.
- When a party ends on a game your phone already saved, the Play tab goes on to “East moves,” so both tabs and every phone name the same East.
- A win found in the hand finder while the table is still being set up now goes through the Play tab, so the Play tab does not fall a game behind.
- Simpler notes: one fixed line under the Jokers question says why it can be open. “Back one step” from “The tiles ran out” no longer puts old answers back.

## 1.13.8 (2027-01-01)
- Party warnings: a warning about a game your phone saved before the table changed it now belongs to that game. It stays through a tab change, a reload, the next game and leaving the party, and it goes away when you undo that game.
- Party, wrong tile name: the step reached from “Is it really dead?” now says plainly that it records your own “Mahjong,” so the player who named the tile wrong can’t be paid by mistake.
- After a party ends, the Score tab names the right East, also when another player hosted or a game was undone and added again.
- Notes are shown only while they are true: the one about a step closed by a player leaving, the one about the open Jokers question, and the one about answers replaced by “Undo last game.”
- Small wording fixes on “East moves” and in the payment box for a wrong tile name.

## 1.13.7 (2027-01-01)
- Party scoring: “Undo last game” now follows one plain rule. It puts the game back the way the table has it and asks you to check each answer. An older game added after an Undo is no longer counted as the game still being played.
- Party warnings: if the table changes a win after your phone saved it, the Play tab now points to the warning on the Score tab, and the warning stays when you leave the party. After a party ends, both tabs name the same East.
- Dead hands and wrong tile names: “Is it really dead?” has a button for the one case that is not a dead hand. The list now says that case the right way round: the player needed the tile that was named.
- Playing alone: answers chosen before “The tiles ran out” are emptied, whichever way you open the Score tab.
- Clearer words for the Jokers question when it is left open, for the next East with 2 players, and for the reminder about a game that was not added.

## 1.13.6 (2027-01-01)
- Party scoring: a Joker that is only in a face-up group is no longer filled in as "with Jokers," because another player may have swapped it away. The scorekeeper answers that question. "Undo last game" keeps answers you changed on purpose, and never puts another winner’s points on this game.
- Party warnings: while the game being played is already on the scoreboard, no other game can be added after it. So a warning and "Undo last game" always mean the same game. A false warning with 2 players is gone.
- The dead-hand lesson and the "Is it really dead?" step now use one list. It is right for 2 players, gives the tile counts, and says what happens when "Mahjong" was said for a tile that was named wrong.
- Playing alone: no "not added" note after a game nobody won, and a player who is out is not offered a turn after a mistaken Mahjong.
- Clearer words: a dragon is not part of a suit, the Score tab’s wrong-name line matches the steps, and paragraphs in the steps no longer touch.

## 1.13.5 (2027-01-01)
- New lesson: "When a hand is dead," so new players can spot one. A wrong tile name is now explained as three cases wherever you throw a tile, the calling step says why to check the tile first, and the dragon lesson says what a suit’s matching dragon is.
- In a party, "Undo last game" keeps the points you picked since the save. Before, fixing a wrong save could quietly put the old points back.
- In a party, a phone is told whenever a game it saved and the table disagree about "the thrown tile was named wrong," in both directions, and when the table changes who named the tile wrong.
- The "You’re out until the next game" screens count as the middle of a game. Adding a win from there no longer asks a false question, and a win you chose is not emptied.
- The reminder about a party game that was not added now uses the same rule as saving for which game a save counts as. This fixes its advice after a reload with no connection, and on the "It doesn’t win after all" screen.
- Clearer words: the "Two of us want it" hint names a button only on the screen that has it, the message after the tiles run out is right when a win was added during that game, East winning with the dealt tiles is explained, and leaving a party says you can’t join it again.

## 1.13.4 (2026-12-31)
- The reminder about a party game that was not added now gives advice that fits the moment. While a "Mahjong" or "tiles ran out" screen is up, it says to add this game first and the older one after the next game starts. It says to use paper when the table has a different number of players, and it ends with "Already added? Tap OK."
- Fewer ways to count a game twice. In a party, typing in the very same game as the last one asks first. After you add a game by hand, the app points you to the OK button on the reminder.
- The Play tab note "The last game was not added to the score" now goes away as soon as the game is added. It also shows after a wrong tile name.
- In a party, a phone that already added a win is told when the table changes that win to "the thrown tile was named wrong," because the payments are different.
- A phone that was closed during a party and opened again in a later game gets its reminder on any tab, and old choices no longer stay picked. Reminders from an earlier party do not follow you into a new one.
- "Clear the scoreboard" also empties the answers at the top. A few small wording fixes.

## 1.13.3 (2026-12-31)
- Party wins that were not added: the box that could add them for you is gone. It kept finding new ways to pay the wrong person. Now a plain reminder names the games that were not added, and you add them by hand. Nothing in the reminder can save a score.
- Leftover answers: stepping back out of the Mahjong screen, or starting a new game any way at all, empties the points, the Jokers answer and how they won. Phones updated from any older version also start with no points chosen.
- Points are never guessed: in a party, a win whose 14 tiles are not in “Find my hand” no longer sends the points of the hand you were aiming for. On a shared phone, the fill-in note says to pick the points yourself if the tiles in the finder are not the winner’s.
- A win you chose and never added: when the next game starts, a note at the top of the Play tab says so.
- Asking before a game is counted twice: the question now compares only what decides the payments, typing your own points resets it, and two games in a row where the tiles ran out no longer ask.
- Wording: a Joker got by a swap can finish a hand too, “named wrong” is not offered after a win on a tile you picked, and a wrong tile name no longer talks about the hand you won with.

## 1.13.2 (2026-12-31)
- Points for your own win: when your tiles fit more than one hand, “See who pays” now fills in the hand worth the most. Before, it could fill in Big Family at 25 for a hand worth 30 to 40.
- Score tab answers really start empty now: no points are chosen on a brand new phone or after a reset, and “How did they win?” no longer stays lit from a win that was looked at and never added.
- Party wins that were not saved: the waiting box is now built from how the game really ended at the table. A win that still needs its points gets a “Fill it in” button, and a win typed in by hand is never counted as a different waiting win.
- Fewer ways to count a game twice: the app asks again if you change a choice after its “Is this another game?” question, it asks whenever a result is the same as the last one, and it tells you to use “Undo last game” to fix a game. A score added late is filed under the right game.
- A wrong “Mahjong”: “The thrown tile was named wrong” is now the first choice, with a line saying it is not a dead hand.
- Hand finder: a Joker marked face up by mistake and taken off no longer marks a later Joker.

## 1.13.1 (2026-12-31)
- An eighth round of testing by 13 testers, and fixes for what they found. Nothing broke a game. Most of it was in the Score tab.
- Score tab: "How did they win?" and the points now start with no answer, the same as the Jokers question. After each saved game all three are empty again, so "Picked it" can never carry over to the next win.
- Score tab: if you add the very same result twice, or add a game while the Play tab is still setting up the next one, the app asks you to tap again. Fixing a game with "Undo last game" no longer asks that question by mistake.
- Score tab: "Put it back as it was" only works while the same players are at the table. The "Removed" box goes away when you move on.
- Play together: every win you did not save now waits in its own box, not just the last one, and the box shows what the winner gets. Typing a waiting win in by hand saves it as that game, so it can't be counted twice.
- Play together: "See who pays" no longer mixes up this game's win with the one before. Points picked for one winner are not given to another. Notes from the last game are cleared when a new game starts. "Nobody won" can only be saved when the tiles ran out.
- Find my hand: putting a Joker back after taking it off by mistake no longer marks a later tile face up.

## 1.13.0 (2026-12-31)
- A big round of testing. Teams of 13 testers played the whole app 7 times over: every step, every tab, 2, 3 and 4 players, alone and in a party. This version fixes what they found. The app does the same jobs as before.
- Score tab: "Were there Jokers in the hand?" now starts with no answer and must be answered, so a win is never paid at the wrong rate by mistake. The app asks for the points of the hand that won. It no longer keeps last game's points or fills in your own.
- Score tab: one game can't be saved twice by a slip. If you save again from the same spot, the app asks you to tap again. "Undo last game" takes the game off and offers "Put it back as it was."
- Play together, the game: turns, calls and picks stay in step on every phone, also when someone throws without tapping, taps twice, reloads, or loses the connection. A late call or a late "Mahjong!" is stopped with the reason.
- Play together, people: a player can leave for good, or be marked as gone if their phone dies. Their turns are skipped and the next game is dealt without them. The host's seat can be taken back. Two players with the same name get a number.
- Play together, scores: the Score tab follows the table. It shows the right winner, points, names and "East now" on every phone. A win you did not save waits in its own box in the next game, with "Add it" and "Drop it."
- Mahjong by mistake, dead hands and wrong tile names: new steps for all three, alone and in a party. The app asks if tiles were shown and whose hand it was. It no longer tells the wrong person they are out. With 2 or 3 players the game ends when only one hand is left.
- Find my hand: it lists every tile that would finish your hand, sees Joker swaps in your own face-up group, and shows how a winning hand groups. Undo steps back one tap at a time. A dead hand is not offered Mahjong.
- Sharing one phone: the goal hand can be hidden, a dead hand is remembered until the next game, and handing the phone over no longer marks the next player as out.
- Clearer words in many steps, a second tap before "Start over" and "Start the next game", easier to read warnings in dark mode, and steadier tilting for the title screen tiles.

## 1.12.0 (2026-12-30)
- Find my hand now knows a face-up group can't change. Three tiles face up can't turn into four later, so it no longer says "That's Mahjong" when it isn't.
- With tiles marked face up, the list only shows hands that use each face-up group just as it is. It never tells you to throw a face-up tile away.
- The goal hand on the Play tab warns you when your face-up tiles no longer fit it.
- The "Yes, call it!" step has a new button, "Show the app my face-up group," and says to make the group the right size before you throw.
- Marking is easier: the button now reads "I put a group face up," it says why, and you can still add tiles while you mark.
- New answers in the lessons and the Hands tab: you can switch hands any time without telling anyone, groups you finish by picking stay hidden, and a face-up group rules out C hands.
- Tipping the phone forward or back no longer flips lying title screen tiles straight over. They stand up first, like before.

## 1.11.1 (2026-12-30)
- Tipping your phone to one side now spins the title screen tiles around in place to show their bird backs. Tip it again and they turn back to their faces. They turn the same way the phone turned.

## 1.11.0 (2026-12-30)
- Tip your phone to one side and the title screen tiles all roll over onto their sides that way.
- Find my hand can now mark the tiles you put face up. Then it leaves out C hands and any hand those tiles don't fit.
- Find my hand shows one suit at a time, so the tiles are bigger and easier to tap.
- The little numbers that count your tiles no longer cover the tile's label.

## 1.10.0 (2026-12-30)
- We had 10 pretend beginners play full games, alone and together. These fixes come from what confused them.
- After you call a tile, the app now walks you through your turn: no pick, swap for a Joker if you can, then throw one away. It says play goes on to your right, so anyone in between misses a turn.
- Playing together, the player whose turn is next can now call the tile just thrown, and the caller's phone goes on to their discard.
- Playing together, every phone now shows the same payments, using the points from the winner's phone.
- A win that turns out wrong can be taken back. That hand is dead and play goes on.
- "Go back one step for everyone" now undoes one turn, not the whole game.
- Your turn now says to pick the next tile in line, never any other, and has buttons for calling the tile just thrown and for running out of tiles.
- "Oops, not quite" now asks if anyone saw your tiles, and takes you back to your turn.
- Take the last tiles now says exactly which tile each player takes, with a picture.
- Two players who both want a tile to win are told who gets it.
- The wrong tile name rule now has an example, and says what to do if someone just spots the mistake.
- The Score tab remembers if the winner picked the tile, fills in the hand's points, and says "Both other players" with 3.
- Clearer words: face up, the wall, X and C, bird side up, the blind pass, no Jokers in a pass, the Joker bonus, and no trading with 2 or 3 players.
- Smaller fixes: your own seat says "Your turn," a party phone opens to Play, and the last game's hand doesn't carry over.

## 1.9.0 (2026-12-30)
- New pictures in the steps: who takes which stacks in the deal, East's last 2 tiles, tiles passed face down, how a blind pass works, and where X or C sits on a card line.
- Calling a tile now shows what face up means: the group sits on top of your rack for everyone to see, and your other tiles stay hidden.
- The Joker swap steps now say any matching tile on your rack can swap, not just the one you picked, and you may swap more than one.
- Discard steps now say to name the tile right, and what happens if you don't.
- Game over now says who pays and when they pay double.
- The Score tab now explains what paying means, and what happens when someone wins because of a wrong tile name.

## 1.8.0 (2026-12-30)
- Deal by fours now says everyone takes from the same spot in the wall, moving left, and stands their tiles facing themselves.
- Take the last tiles now says the rest of the wall stays put, and play picks up where the deal stopped.
- The Charleston steps now say tiles are passed face down, and that you look at what you get before the next pass.
- The blind pass is explained step by step: pass on 1 to 3 of the tiles just handed to you, before you look, plus enough of your own to make 3.
- One more trade now says plainly that you both trade the smaller number, so nobody gives more than they want.
- The X or C step now says where to find the letter and what each one means.
- New lesson, Winning and paying, and the lessons now cover thrown Jokers, Joker swaps, and X or C hands, so every quiz question is taught first.
- Title screen tiles now tip the way they really face. A tile on its side lies down along its length, and a face down tile stands up showing its bird back.

## 1.7.0 (2026-12-30)
- The title screen tiles now have weight. Drag them around, stack them standing or lying down, and toss them. They never go below the table top.
- Tap a lying tile and it flips over to its other side.
- Tip the top of your phone toward you and every tile stands up. Tip it away and they all lie down, stacks included. An iPhone asks once if MahmJong may use motion.
- The bird's gust still puts every tile back in a row with new faces.

## 1.6.2 (2026-12-30)
- The title screen tiles now stand up straight. You see them from the front, with only a thin top edge, so they no longer look tipped forward.
- The backs of the tiles show the bird on a branch, like the real tiles.
- When the bird's gust deals new tiles, each one turns halfway round to show its bird back, then turns back with a new face.

## 1.6.1 (2026-12-30)
- The tiles on the title screen are now solid blocks shaped like real tiles, with an ivory face on a gold back.
- A tile you knock over now lies on its back in its own spot instead of sliding over the tile next to it.

## 1.6.0 (2026-12-30)
- A little game on the title screen. Tap a tile at the top and it falls over backwards, and the bird flaps in a panic.
- Tap the bird and a gust of wind stands every tile back up, with a new set of tiles each time.

## 1.5.1 (2026-12-30)
- My card has a new "How to read your card" guide: which parts of a line to type, what the ink colors and dragons mean, and how to answer the questions from the note in ( ).

## 1.5.0 (2026-12-30)
- Adding a hand in My card is much faster. Type the line the way your card prints it, like 222 555 777 EEE 99, then tap each group to set its ink color.
- Tapping groups in one at a time still works, and the typed line keeps up with it.

## 1.4.0 (2026-12-30)
- New: Play together. East taps Host a party on the Play tab, and everyone else joins with a 4 letter code or a link sent in a text.
- In a party, every phone shows the same step. Steps everyone does have a Done button, and the game moves on when the last person taps it.
- Every phone shows whose turn it is, with a picture of the table from your own seat. Your phone takes you through your own turn.
- Calling a tile, a dead hand, a win, or the tiles running out all show up on every phone. After a win, See who pays fills in the Score tab.
- If a phone drops off, it joins back in on its own. A new phone can take over a seat whose phone is away. "Something wrong?" can fix whose turn it is or go back a step.
- Playing on your own works just like before, with or without internet.
- Checked the app against the rule pages of the 2026 card: a group put face up with a misnamed tile makes a hand dead, 3 dead hands end the game with nobody paid, and how to name a Joker you throw away.

## 1.3.1 (2026-12-30)
- The website now counts visits with Cloudflare Web Analytics. It uses no cookies, and it never sees the names, hands, or scores you type in.

## 1.3.0 (2026-12-30)
- New: a button on the Play tab keeps your phone's screen from going dark while you play.
- New: the Score tab lists every game so far, with who won and what each person got.
- New: you can score a misnamed tile. Whoever said the wrong name pays 4 times the hand, and nobody else pays.
- New: this "What's new" list.
- When a new version is ready, the app tells you, and one tap loads it.
- Fixed: a quick double tap on "Reset this app" could erase everything without asking twice.
- Fixed: with the app open in two places, like the home screen app and a browser tab, one could undo the other's changes.
- Fixed: after saving the app for use offline, an old bookmark to the page could show an error instead of the app.
- Fixed: restoring a big backup of My card hands could quietly skip a few.
- Fixed: the hand finder now lists a spare Joker under "You don't need these."
- Fixed: a leftover winner choice could give points to a seat that wasn't playing.
- A wrong quiz answer now tells you the right one.
- Clearer words in a few places, easier to see button edges, and a stronger outline when you move around with a keyboard.
- Install steps for Samsung Internet on Android.

## 1.2.0 (2026-12-30)
- The first time you open the website, a popup shows how to put MahmJong on your iPhone, Android phone, or computer.

## 1.1.0 (2026-12-30)
- New name: MahmJong. Your saved games and hands carry over.
- You can put it on your home screen, and it works without internet.

## 1.0.0 (2026-12-30)
- The original app, called Mahjong table buddy: picture lessons, a quiz, a tile guide, help for each turn, a hand finder, My card, and a score keeper.
