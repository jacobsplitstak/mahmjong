# What the app does

One page with five tabs, chosen by the address hash: `#learn` (default), `#play`, `#hands`, `#tiles`, `#score`. An unknown hash shows Learn on load. All state is one object, `S`. A tap changes `S`, saves it, and redraws the current tab.

## Learn
- 9 short picture lessons (`L`), Back and Next, progress bar. The title banner shows only on lesson 1.
- A 12-question quiz (`Q`). Each answer is explained. The place in the quiz is saved.

## Play
- A chain of small prompts, object `P`. Each entry is `[label, heading, text, picture, buttons]`. Text, picture, and buttons may be functions of the number of players.
- 42 prompts are reachable with 4 players, 35 with 3, and 34 with 2.
- Covers: putting 14 tiles away the first time, building walls, East, the deal, the Charleston (4 players only), the turn, "can I take that discard?", Joker swaps, dead hands, winning, and moving East for the next game.
- "Back one step" follows history (last 60). "Start over" returns to the first prompt.
- If a goal hand is chosen, it shows at the bottom, with the tiles the player already entered.
- Starting a new game (`n2`) or first-time setup (`z1`) clears the entered tiles and the goal.

## Hands
Three sub-tabs.
- **Find my hand:** tap in up to 14 tiles (at most 4 of each, 8 Flowers, 8 Jokers). The picker shows one suit at a time (Dots, Bams, Craks, Other), 5 across, so each tile is a 44 px or bigger target at 320 px. The other suits are in the page with `hidden`. Count bubbles sit outside the tile's top right corner so they don't cover its label. "Mark face-up tiles" turns taps on your tiles into marks (saved in `up`). Marked tiles show in their own group. The button reads "I put a group face up", and the call step (`dy`) has "Show the app my face-up group" (target `#up`), which opens the finder already marking. The picker stays usable while marking. Marked tiles of one kind are one face-up group. `upSets()` turns the marks into groups `[{k,size,j}]`. With two or more groups a marked Joker could sit in any of them, so every way to share the Jokers out is tried and the best is kept. A group needs 3 or more tiles, or the marks are `bad` and the screen says so. `plan(h, hidden, groups)` and `planMine` take those groups as locked: each must fill a group of the same tile and the same size in the hand (never the pair), or the hand is out (`no`). `planUp` and `rankUp` use this for the list, the win check, and the goal hand on the Play tab, which warns when the face-up tiles no longer fit it. C hands are out once anything is marked. Face-up tiles are never listed as not needed. From 5 tiles on, shows the 3 closest hands: solid tiles are held, faint tiles are needed, "any" means the player chooses, plus the tiles that aren't needed. Ties go to the lower-value (easier) hand. At 14 tiles it recognizes a win and picks the **highest** value hand that matches. "See who pays" carries the value over to Score.
- **Starter hands:** the 10 built-in hands (`HANDS`), Easy, Medium, Hard. Each group must be a different tile.
- **My card:** hands typed in from the player's own card, up to 120. Fields: groups (ink color, how many, symbol), X or C, value, how numbers may change, optional name. Exactly 14 tiles to save. Edit, Duplicate, Delete (two taps), Back up (JSON text), Restore. Saving the first one switches the finder to "My card."

How My card hands work (`ways`, `planMine`): each ink color must be a different suit, and any suit can take any color. `D` is the dragon that goes with that color's suit (Dots and Soap, Bams and Green, Craks and Red). `0` is Soap. Numbers can stay fixed, slide by 1, slide by 2 (stay odd or even), or slide within 3, 6, 9. Every possible version is checked and the closest one is shown.

Not supported in My card: "any wind" as one entry, and hands with an "or." The workaround is to save the hand twice using Duplicate.

## Tiles
Tap any tile for its name, how many there are, and what it gets confused with. Also shows the 14 tiles that stay in the case.

## Score
- "Who pays the winner?" works out payments from value, how they won, Jokers, and number of players.
- Scoreboard: names in seat order, who won, who threw the tile, Nobody won, Undo, Clear (two taps). East is `games played % players`. The number of players locks once a game is saved, so totals always add up to zero.

## Saved data
`localStorage['mahj-buddy-2']`, one JSON object. The app also works with storage turned off.

| Field | Meaning |
|---|---|
| `les`, `q`, `ans`, `right` | Lesson, quiz question (-1 is not in the quiz), current answer, number right |
| `node`, `hist`, `np` | Play prompt, history, players (2 to 4) |
| `goal`, `rack`, `up`, `tab`, `use` | Goal hand id, entered tiles, which of them are face up (1 or 0, same order as `rack`, since 1.11.0), Hands sub-tab (`mine`, `all`, `card`), which list the finder uses (`starter`, `card`) |
| `mine`, `ed` | My card hands `{id,name,x,v,sh,g:[{s,n,c}]}`, and the unfinished one being edited |
| `tip` | 1 once the install popup has been closed, so it only shows on the first visit (v1.2.0) |
| `wake` | 1 when "Keep the screen from going dark" is on (v1.3.0). Asked for again each time the app comes back into view |
| `how` | Also `m` since v1.3.0: a misnamed tile was called for Mahjong. The misnamer (stored in `threw`) pays 4 times the value and nobody else pays. Jokers don't change it |
| `party`, `pkey`, `pname` | v1.4.0. `party` is `{code}` while this phone is in a party, so it rejoins after a reload. `pkey` is this phone's random 12 character key, which lets it take back its own seat. `pname` is the name it uses at the table |
| `tile` | Tile picked in the Tiles tab |
| `val`, `how`, `jok` | Hand value, `d` discard or `p` picked, Jokers `y` / `n` / `x` (can't use any) |
| `names`, `log`, `won`, `threw`, `sn` | Scoreboard. `log` is a list of `{d:[4 changes]}` that each add up to 0 |

Tile codes: `D1`-`D9` Dots, `B1`-`B9` Bams, `C1`-`C9` Craks, `N E W S` winds, `r g s` Red, Green, Soap, `F` Flower (`F1`-`F4` are drawings), `J` Joker. `V1`-`V4`, `U1`-`U4`, and `Z` are the spare Flowers and blanks.

## Title screen toy (v1.6.0, physics in v1.7.0)

The header (shown only on the first Learn screen) is a toy. Nothing is saved.

- **Look:** each tile is drawn from six flat pieces (`.tp` top edge, `.bt` bottom edge, two `.sd` sides, `.bk` bird back, `.fr` face), sized like a real tile (about 30 x 22 x 15). We see tiles from the front and a little above (`E`=0.12 in the script), so a standing tile shows a thin top edge and a lying tile shows its thick bottom edge plus a thin strip of its face. Each tile keeps which way it faces as a 3 by 3 turn (`O`, from the tile's own across, up and out directions to the box's right, up and toward you). The script works out where each corner shows and maps each piece onto its side with a CSS `matrix()`, hiding sides that face away. No CSS 3D, because WebKit drew it differently from Chrome.
- **Physics:** `src/toy.js` is a small 2D box engine in the style of Box2D Lite: contacts by the separating axis test and edge clipping, impulses with warm starting, friction, a small bounce. Each tile is a box the size of what we see from the front, worked out from `O`. Before a tip, a tile turned about a quarter on the screen is counted as the same box with width and height swapped (`norm`), so every tip turns about the box's level axis and goes toward or away from you however the tile lies. Tipping changes the box's size and keeps its lower edge in place, so stacks rise or settle on their own. The table top and two tall walls are boxes that never move. `tests/toy.test.js` checks it without a browser. Bounce is measured before a step's pushing, because measuring it during the step let a stack of 7 lying tiles bounce itself over.
- **Touch:** tap a standing tile and it tips over backwards (`.down`). Tap a lying tile and it hops and flips to its other side (`.flip` when face down). Drag (more than 8 px) and a soft spring pulls the grabbed point toward the finger, so tiles swing and can be tossed. The finger is kept above the table top and inside the walls.
- **Tilt:** `deviceorientation` while the header shows and the phone is upright. A change in `beta` of more than 35 degrees within half a second, then a 1.2 second pause. Top toward you (beta goes up) stands every tile up. Away (beta goes down) lays every standing tile on its back. Toward rolls each lying tile up toward you, so a face down tile comes up showing its bird back, and a tile lying along its length stands back on its side. Every tile changes in place and the physics sorts out stacks. Side to side (`gamma` changes by more than 35 degrees in half a second) turns every tile around in place, the way the phone turned (the tiles on that side go first). If any tile shows its face, they all turn to show their bird backs. If all show their backs, they all turn back to their faces. A standing tile spins like a door around its up and down line (`ry`, with its box width kept). A lying tile flips over with a little hop, like a tap. A `gamma` jump over 120 degrees is the phone passing straight up, not a flip. Front and back are checked first. A side tip counts only while `beta` has stayed within 15 degrees over the half second and under 75: tipping the phone forward or back swings `gamma` too, and near straight up it swings on its own, which used to flip lying tiles straight over (fixed in 1.12.0). iPhones need `DeviceOrientationEvent.requestPermission()`, called on the first tap of a tile or the bird. Newer Chrome has the same function and answers without asking.
- **The bird:** while any tile is down the bird gets `.panic` (wing flaps, body hops, "!" blinks). Tapping it plays a gust: every tile flies back to its place in the row standing (right to left), then turns halfway round to show its bird back and comes back with a random tile from `KINDS` plus Flowers and Joker. Taps and drags are ignored for the 2 seconds of the gust.
- **Battery:** the loop runs only while something moves and the header shows, and stops after a third of a second of stillness. A change in the header's size puts the tiles back in the row. With reduced motion, tips and the gust happen at once.

## My card, typed (v1.5.0)

The hand editor has a "type the line" box. Words are split on spaces, and a run of the same character is one group (2222 is a kong, 2026 is four singles), so it reads a line the way the card prints it. Each word with numbers or D gets a color button that cycles Blue, Green, Red, stored in `qc` by word position, so retyping keeps the colors. Groups over 6 are cut to 6 and anything past 14 tiles is left off, each with a note. Tapping groups in still works and rewrites the typed line (`qfor=null`).

## Play together (v1.4.0)

East taps Host a party on the Play start screen (only on the website, not the file). The phone makes a 4 letter code from consonants (no I or O) and opens a WebSocket to `/party/CODE`. Others tap Join a party, or open the `#join=CODE` link East sends, and pick a seat on a picture of the table. At the start, gaps close up so 3 players sit East, South, West and 2 players sit East, South.

- The room (`worker/room.mjs`) keeps seats in turn order from the first East, the shared step, who is ready, votes, whose turn it is, who discarded last, dead hands, and the win. It never decides what a step means: the app sends where to go next (`to`), and the room only checks the phone is on the current step, so a late tap from an old screen does nothing.
- `PK` in app.html says how each solo step works in a party: `all` (everyone taps Done), `east` (only East's phone moves it on), `vote` (the second Charleston: one no stops it). `PSKIP` skips steps a party doesn't need (picking East, how many are playing).
- Private steps (your own turn, calling, checking a win or a dead hand) run on your phone in `pc.pd` and come back to the shared step. When the shared step changes, private steps end. When your turn starts, your phone goes to "Pick a tile", which can also call the tile just thrown or say the tiles ran out. A call (`call`) makes it the caller's turn (`called` is their seat), so their phone skips picking and goes to the Joker swap step, then discards. Their `pass` sends play on to their right. Pass, call, dead and turn fixes each save a history step, so "Go back one step for everyone" undoes one turn. A win carries the hand's points (`v`) and Jokers choice (`j`) from the winner's phone, so every phone's Score tab matches. `nowin` takes back a wrong win: that hand is dead and play goes on.
- After a win, See who pays fills in the Score tab: names in seat order if the scoreboard is empty, the winner, how they won, and who threw the tile (the winner picks it).
- Phones send `ping` every 20 seconds and reconnect on their own. "Something wrong?" can skip waiting, fix whose turn it is, go back a step for everyone, leave, or (East) end the party. Leaving puts you at the same step playing alone.

## Code that looks odd but is there for a reason
- **350 ms tap guard** in the click handler: a double tap used to skip a step. It starts at `-1e9` so the first tap after loading isn't ignored.
- **`scroll-margin-top:5000px` on sections:** the tab ids match the hash, so the browser jumped past the title.
- **`own()` instead of `Object.hasOwn`, and plain color values instead of `light-dark()`:** older iPhones.
- **`clean()` checks every field:** damaged saved data must never leave a blank screen.
- **`window.claude?.hot` lines:** removed at v1.1.0 now that the app has its own home.
- **Install and offline (v1.1.0):** `src/pwa/manifest.webmanifest` and `src/pwa/sw.js` are copied into `dist/` by the build, with icons from `assets/`. The service worker keeps every file in a cache named from a hash of the files, so a new build replaces the old cache. The manifest and icon links are added by script only when the page is on http(s), so opening `dist/index.html` directly (as the tests do) makes no extra requests.
- **Install popup (v1.2.0):** On the first visit to the real website, a popup explains how to put the app on a home screen. It guesses iPhone, Android, or computer (and which computer browser) from the browser, and has buttons to switch. Where Chrome or Edge offers its own install prompt, it adds an "Install MahmJong" button. It never shows when the page is opened as a file (so the tests never see it) or when the app is already installed. "How to put this app on your phone or computer" at the bottom of the page opens it again.
- **Updates (v1.3.0):** The service worker caches only `./` for the page. Cloudflare answers `./index.html` with a 307 to `./`, and browsers refuse a cached redirect for a page load, so every navigation is answered with the cached `./`. The page checks for a new `sw.js` each time it comes back into view, and when a new one takes over it shows "MahmJong was updated. Tap here to load the new version." The build writes the icon list into `sw.js`, includes `sw.js` in the version hash, and stops if a listed file is missing.
- **Security headers (v1.3.0):** `src/pwa/_headers` is copied to `dist/_headers`, which Cloudflare reads (it is not served). The CSP allows inline script and style, data: fonts, and same-origin worker and fetches, which is all the app uses. `npm run serve` sends the same headers.
- **Two copies open (v1.3.0):** a `storage` listener reloads `S` through `clean()` when another tab or the home screen app saves, so one copy never overwrites the other with stale data.
- **Screen readers (v1.3.0):** screens are redrawn with innerHTML, which would rebuild any live region inside them. Parts marked `data-say` are copied into the one live region `#say` after each tap instead.
- **What's new (v1.3.0):** built from CHANGELOG.md into the footer by `tools/build.js` (see CLAUDE.md rule 9).
- **`meta name="description"`:** replaced the Claude-only `claude:search` tag at the MahmJong rename.
- **Fonts are inside the file:** so it makes no outside requests.

## Known limits
- Not yet tried on a physical iPhone. It passed on the WebKit engine.
- Phones don't sync with each other.
- The finder treats all marked tiles of one kind as one face-up group. A card hand with two separate groups of the same tile, both face up, would be read as one big group.
- Chinese characters and tiles match one specific tile set (YMI "Little Birdie," 166 tiles).
