# Known issues that were set aside

These were found in 21 rounds of testing (up to v1.13.14, 2027-01-01). Each one is rare and needs an unusual order of taps. On 2027-01-01 the owner chose to retire them: they stay written down here, and nobody needs to work on them unless a real player runs into one.

No test round found a wrong payment sum in ordinary play. The items below are about a game missing from one phone's scoreboard, the wrong East named, or a note that is missing or unclear.

If you do pick one up: "Games taken off with Undo in a party" was changed in every round from 16 to 21, and each fix caused a slip next to it. Simplify that part or add an automated check first. Do not add another special case.

## Who is East (the money is always right)

- After "Start over" with games on the scoreboard, the app cannot know who rolled East, so the Score tab can name the wrong East.
- A game where the tiles ran out and "Nobody won" was never tapped: if a win is added later while the Play tab shows "East moves", East does not move on.
- A scoreboard kept from an earlier party, then Undo during the next game, then the party ends before the game is back.
- A phone that left a party, or the lobby of a later party, can show a different East than the table.

## A player leaves a party for good and the others play on

- The scoreboard keeps the old player list. Nothing tells the scorekeeper to tap the new player count.
- "Clear the scoreboard" lists the first names of the old list, not the players still there.
- A game picked by hand can be accepted on the bigger scoreboard, so the absent player is charged.
- If a phone's page was closed while the smaller party ended, the answers at the top stay lit and one tap adds them.
- What to do at a real table: clear the scoreboard while still in the party, or keep those games on paper.

## Games taken off with "Undo last game" in a party

- Undo a game, then leave the party (or the party ends) before adding it again: nothing reminds you it is still off.
- Undo, then tap "Nobody won" on the Play tab for the next game: "Saved. Nobody paid." hides the Removed box. The reminder only comes when the next game starts.
- Three Undos in a row (a win, a "Nobody won", a win): the Removed box and the turn at the top can name different games.
- A game typed in by hand has no party key. If it is left in the Removed box until the next win is added, it is dropped without a note.
- Two Undos and then a reload: the top line does not say which game it is for.
- After two Undos with the next win waiting, the "Saved" note is replaced at once by the note for the waiting win.
- After Undo and then the next win, two notes on one screen give different advice. Both roads give right totals.
- A phone with an empty scoreboard that misses game 1 gets no reminder for it.
- Undo within half a second of saving is ignored.

## Playing alone

- A win removed with Undo and not added again is forgotten after the next Play step or a reload. There is no reminder when playing alone.
- After two Undos alone, only one Removed box is kept.
- Answers picked before Undo stay lit.
- A win picked on the Score tab during set-up, "Add" tapped once, and the question never answered: the answers are emptied without a note.
- The next game's win picked, then Undo, then "Add" at once: that win is saved in the removed game's place.

## One shared phone: a hand that dies during set-up

- The rule books do not say who throws first when East's hand dies before the first throw (see docs/RULES.md). The app shows the "out" screen and says nothing on it. If another player answers "Are you East?" with "No", the screen still says East throws.
- The note does not say whether the dead player still passes tiles in the trading, and it is lost on reload.
- A player who is out during the trading, then "3 players" tapped on the Score tab: the Play tab jumps to "Are you East?".
- After a wrong "Mahjong" on a thrown tile with tiles shown, nothing says what happens to that tile.
- A dead player who taps "The game is over. Next game" is not told to tap "Nobody won".

## Party, small things

- Leaving a party in the middle of your own turn after picking a tile: "It's my turn" starts again at "Pick a tile".
- The winner's phone sends the points while another phone is typing them in again.
- A phone that is offline cannot warn the others.
- Anyone with the party code can take the host's seat while the host is away.
- Nobody can join from the second game on, once the seats are closed.
- Renaming a player in the middle of a party, or two copies of the app open at once, can show old names.
- A leaver who never opened the Score tab sees "Player 1, 2, 3" as names.
- After the host ends a smaller party, an old "Ask ... which hand" note can stay.

## Layout

- At double text size on a 320 px wide phone, the payment table on the Score tab, the Hands tab and the party lobby are wider than the screen.

## Other

- "My card": two hands with the same tiles are shown as one match.
- "Back" from "The tiles ran out" does not bring the Score answers back. That is on purpose.
- A wrong tile name found late does not fill in the points.

## Not tested by the automated checks

Real phones, the real Cloudflare room server with many rooms, and a screen reader. The owner does this testing.
