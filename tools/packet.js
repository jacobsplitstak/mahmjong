/* Builds the printable packet: extras/packet.html, which is then printed to
   "extras/American Mahjong 2026 Table Cards.pdf" (see "npm run packet" in package.json).
   The tiles come from src/tiles.js and the ten starter hands from src/solver.js, so the packet can't drift from the app.
   Rules text: docs/RULES.md. Check it there before changing a rule here (CLAUDE.md rule 2). No League card hands (rule 1). */
const fs=require('fs'),path=require('path'),root=path.join(__dirname,'..');
const {tileSvg}=require(path.join(root,'src','tiles.js'));
const solver=fs.readFileSync(path.join(root,'src','solver.js'),'utf8');
const HANDS=[...solver.matchAll(/name:'([^']*)',lv:'([^']*)',v:(\d+),x:'(\w)',d:'([^']*)',ex:'([^']*)'/g)].map(m=>({name:m[1],lv:m[2],v:+m[3],x:m[4],d:m[5],ex:m[6]}));
if(HANDS.length!=10)throw new Error('expected the 10 starter hands in src/solver.js, found '+HANDS.length);
const ver=require(path.join(root,'package.json')).version;
const T=(c,w=24)=>tileSvg(c,w),row=(cs,w)=>`<span class="tiles">${cs.map(c=>T(c,w)).join('')}</span>`;
const ex=s=>s.split(' ').flatMap(t=>{const m=/^(.+?)(?:x(\d))?$/.exec(t);return Array(+(m[2]||1)).fill(m[1])});
const nine=s=>[1,2,3,4,5,6,7,8,9].map(n=>s+n);
const card=(n,title,body)=>`<section class="card"><h2><b>${n}</b>${title}<i>2026</i></h2>${body}</section>`;
const you=(lab,dir)=>`<div class="pass"><div class="seat ${dir}"><u></u><u></u><u></u><em>YOU</em></div><span>${lab}</span></div>`;
const steps=a=>`<ol class="steps">${a.map(x=>`<li>${x}</li>`).join('')}</ol>`;
const yes=a=>`<ul class="yes">${a.map(x=>`<li>${x}</li>`).join('')}</ul>`,no=a=>`<ul class="no">${a.map(x=>`<li>${x}</li>`).join('')}</ul>`;
const wall=(cls,gold)=>`<div class="wall ${cls}">${Array.from({length:19},(_,i)=>`<u class="${gold&&gold.includes(i)?'gold':''}${gold&&i>gold[gold.length-1]?' kept':''}"></u>`).join('')}</div>`;

const c1=card(1,'Know your tiles',`
<p><b>Dots</b> (1 to 9, with 4 tiles of each number)</p>${row(nine('D'),25)}
<p><b>Bams</b> (1 to 9, with 4 tiles of each number)</p>${row(nine('B'),25)}
<p><b>Craks</b> (1 to 9, with 4 tiles of each number)</p>${row(nine('C'),25)}
<div class="two"><div><p><b>Winds: 16 tiles</b><br>4 kinds, 4 tiles of each</p>${row(['N','E','W','S'],27)}</div>
<div><p><b>Dragons: 12 tiles</b><br>3 kinds, 4 tiles of each</p>${row(['r','g','s'],27)}</div></div>
<div class="two"><div class="side">${T('F1',24)}<p><b>Flowers: 8 tiles</b><br>Ignore the numbers. They all match.</p></div>
<div class="side">${T('J',24)}<p><b>Jokers: 8 tiles</b><br>Wild, with limits. See card 6.</p></div></div>
<p class="small">The blue bird is the <b>1 Bam</b>. The blue frame is <b>Soap</b>, the White Dragon.</p>`);

const c2=card(2,'Read your card',`
<p>Each line is one winning hand of <b>14 tiles</b>.</p>
<div class="two"><p><b>N E W S</b> Winds<br><b>1 to 9</b> Numbers</p><p><b>F</b> Flower<br><b>D</b> Dragon</p></div>
<p><b>0</b> is Soap (the White Dragon) used as a zero.</p>
<div class="box"><p><b>Ink color shows how many suits</b></p><p><b class="blue">111</b> <b class="green">222</b> <b class="red">333</b> &nbsp;<span class="small">Example: 3 colors, 3 suits</span></p><p class="small">You choose the suits. Blue ink does <b>not</b> mean Dots.</p></div>
<p><b>D in the same ink as numbers? They must match:</b></p>
<div class="three"><div>${row(['D5','s'],26)}<b>Dots + Soap</b></div><div>${row(['B5','g'],26)}<b>Bams + Green</b></div><div>${row(['C5','r'],26)}<b>Craks + Red</b></div></div>
<div class="two"><div class="box"><b>X</b> Exposed. You may call thrown tiles for groups. Those groups go face up.</div><div class="box"><b>C</b> Concealed. Keep it all hidden. Call only the tile that wins.</div></div>
<p class="small">Last number on the line = what the hand is worth. You never say which hand you are going for, and you may switch at any time.</p>`);

const c3=card(3,'The Charleston',`
<p>Trade tiles before play starts. 4 players only. Pass <b>3 tiles</b> each time. <b class="red">Never pass a Joker.</b></p>
<p><b>First Charleston: everyone must do it</b></p><div class="three">${you('1. Right','r')}${you('2. Across','a')}${you('3. Left ★','l')}</div>
<p><b>Second Charleston: only if all 4 agree</b></p><div class="three">${you('1. Left','l')}${you('2. Across','a')}${you('3. Right ★','r')}</div>
<p><b>Courtesy pass (optional):</b> trade 0 to 3 tiles with the player across. If you differ, use the lower number.</p>
<p class="small">★ <b>Blind pass:</b> on these two passes you may send along 1 to 3 of the tiles just handed to you, without looking. Still pass 3 in all.</p>
<p class="small">With 3 or 2 players, skip the Charleston.</p>`);

const c4=card(4,'Your turn',`
<p><b>East starts</b> by throwing away 1 tile without picking. Then turns go to the <b>right</b>.</p>
<div class="flow"><div><b>1</b><p><strong>Get a tile</strong><br>Pick the next tile from the wall, or call the tile just thrown (card 5).</p></div>
<div><b>2</b><p><strong>Swap for a Joker</strong><br>Optional. Only after step 1 (card 6).</p></div>
<div><b>3</b><p><strong>Discard 1 tile</strong><br>Place it face up in the middle and say its name. Say its name right.</p></div></div>
<div class="box"><b>Count your tiles, face-up ones too</b><br><b>13</b> while you wait, <b>14</b> before you discard.</div>
<p class="small">Winning hand? Say “Mahjong!” and don’t discard.</p>`);

const c5=card(5,'Call a thrown tile',`
<p class="ok">Any player can call the <b>last</b> tile thrown to finish a matching group:</p>
<div class="two"><p><b>Pung</b> 3 of the same<br><b>Kong</b> 4 of the same</p><p><b>Quint</b> 5 of the same<br><b>Sextet</b> 6 of the same</p></div>
<p class="bad">Not for a single, a pair, NEWS, or 2026, <b>unless that tile wins the game.</b></p>
${steps(['<b>Say “Call”</b> before the next player slides a new tile into their rack or discards.','<b>Put that tile on top of your rack,</b> not in with your hidden tiles.','<b>Put your matching tiles face up</b> beside it. Until you discard, you may still add to that group or take from it. After that it is fixed for the game.','<b>Discard.</b> Play moves to your right, so players in between miss a turn.'])}
<div class="box"><b>Two players want it?</b><br><span class="small">Mahjong beats a group. Same reason? Whoever’s turn comes sooner gets it, unless the other already put it on top of their rack or showed tiles.</span></div>
<p class="small">A tile can’t be called until it is named right. Groups you finish by picking stay hidden.</p>`);

const c6=card(6,'Jokers',`
<div class="two"><div class="box good"><b class="green">✓ Yes</b><br>${row(['B6','B6','J'],26)}<br>Groups of 3 or more matching tiles. Use as many as you like.</div>
<div class="box stop"><b class="red">✕ No</b><br>${row(['B6','J'],26)}<br>Singles, pairs, NEWS, or 2026. Not even to win.</div></div>
<p><b>Swap for a face-up Joker</b><br>On your turn, <b>after</b> you pick or call. Example: a Joker is standing in for a 6 Bam.</p>
<div class="swap"><div>${T('B6',26)}<span>You give the 6 Bam</span></div><b>⇄</b><div>${T('J',26)}<span>You get the Joker</span></div></div>
<ul><li>Any rack, even yours. More than one is OK.</li><li>The Joker goes in with your hidden tiles.</li><li>Face-up groups of a dead hand count too.</li></ul>
<p><b class="red">A thrown Joker is gone.</b> Nobody can call it. Name it “Joker,” “same,” or the name of the tile before it.</p>`);

const c7=card(7,'Mahjong!',`
<p><b>Check first.</b> Then say it and show your tiles.</p>
${yes(['14 tiles, face-up ones included','Matches one line on the 2026 card exactly','Suits follow the ink colors','Jokers only in groups of 3 or more','Concealed (C) hand: nothing face up before the win'])}
<p><b>Who pays the winner</b></p>
<table><tr><th>How they won</th><th>Usual</th><th>No Jokers used,<br>though allowed</th></tr>
<tr><td><b>On a thrown tile</b></td><td>Thrower <b>2×</b><br>Others <b>1×</b></td><td>Thrower <b>4×</b><br>Others <b>2×</b></td></tr>
<tr><td><b>Picked it</b> from the wall, or won by a Joker swap</td><td>Everyone <b>2×</b></td><td>Everyone <b>4×</b></td></tr></table>
<p class="small">× means times the value of the hand. Singles and Pairs hands always use the Usual column. A dead hand still pays. If the tiles run out, nobody pays. East dealt a winning hand is paid like a picked tile.</p>`);

const c8=card(8,'Oops! Dead hands',`
<p>A hand is <b>dead</b> if it:</p>
${no(['Has too many or too few tiles','Has a group face up that fits no hand it could still make','Said “Mahjong” by mistake and showed tiles'])}
<div class="box"><b>What happens then</b><br>Stop picking and discarding until the next game. Keep hidden tiles hidden. You still pay the winner. When only one hand is left alive, the game ends and nobody pays.</div>
<p class="small"><b>Said “Mahjong” by mistake, no tiles shown?</b> No harm done. Play goes on.</p>
<p class="small"><b>Be fair:</b> judge only by tiles everyone can see. A face-up group is fine as long as it fits some X hand.</p>
<div class="box"><b>Said the wrong tile name?</b><br>Spotted in time: say the right name and play goes on.<br>Someone calls it for Mahjong: the game ends. You pay them <b>4×</b> the hand. Nobody else pays.<br>Someone puts a group face up with it: that player’s hand is dead.</div>`);

const set=`<section class="page"><h1>Know your set</h1><p class="lead">Your bird set has 166 tiles, but the game uses 152. You only have to sort it once.</p><hr>
<div class="box stop big"><h3>Leave these 14 in the case</h3><div class="three wide case"><div>${row(['V1','V2','V3','V4','U1','U2','U3','U4'],30)}<b>8 Flowers with a Chinese word at the top</b></div><div>${row(['J','J'],30)}<b>2 Jokers</b></div><div>${row(['Z','Z','Z','Z'],30)}<b>4 blanks</b></div></div></div>
<div class="box good big"><h3>Play with these 152</h3><div class="three wide"><div>${row(['D1','D2','D3'],30)}<b>Dots: 36</b></div><div>${row(['B1','B2','B3'],30)}<b>Bams: 36</b></div><div>${row(['C1','C2','C3'],30)}<b>Craks: 36</b></div>
<div>${row(['N','E','W','S'],30)}<b>Winds: 16</b></div><div>${row(['r','g','s'],30)}<b>Dragons: 12</b></div><div>${row(['F1','F2','F3','F4'],30)}<b>Flowers: 8</b></div></div>
<div class="side">${T('J',30)}<p><b>Jokers: 8.</b> The Flowers you keep say SPR, SUM, AUT, or WIN.</p></div></div>
<h3>Easy to mix up</h3><div class="mix"><div class="side">${row(['B1','F1'],34)}<p><b>Bird or Flower?</b><br>The blue bird is the 1 Bam. Flowers have a plant and a season.</p></div>
<div class="side">${row(['D1','J'],34)}<p><b>1 Dot or Joker?</b><br>The Joker has a blue ring and says JOKER.</p></div>
<div class="side">${row(['F2','F4'],34)}<p><b>Do they match?</b><br>Yes. Ignore the number and season on Flowers.</p></div>
<div class="side">${row(['s','Z'],34)}<p><b>Soap or blank?</b><br>Soap has a blue frame. Blanks stay in the case.</p></div></div>
<div class="box"><b>What else is in the case:</b> 4 wooden racks with clear pushers to slide your wall forward, dice (use 2), scoring coins, and a round wooden marker that shows who is East. Agree on what each coin color is worth before you start.</div></section>`;

const table=`<section class="page"><h1>Set up the table</h1><p class="lead">American Mahjong, 2026. Made for 4 players. First time? Put 14 tiles away first (see “Know your set”).</p><hr>
<div class="setup"><div class="tbl"><div class="lab n">WEST<br><small>3rd</small></div><div class="lab w">NORTH<br><small>4th</small></div><div class="lab e">SOUTH<br><small>2nd</small></div><div class="lab s">EAST<br><small>1st</small></div>${wall('top')}${wall('left')}${wall('right')}${wall('bottom',[10,11])}<div class="mid">Turns go<br>to the right ⟳</div></div>
<ol class="steps big">
<li><b>Mix the 152 tiles</b> bird side up.</li>
<li><b>Build the walls.</b> Each player makes a wall 19 stacks long and 2 tiles high, bird side up.</li>
<li><b>Roll for East.</b> Highest roll of 2 dice is East. Put the round wooden marker there.</li>
<li><b>Break the wall.</b> East rolls again and counts that many stacks from the <b>right</b> end of East’s wall. Those stacks stay put and get used last. (The picture shows a 7.)</li>
<li><b>Deal by fours.</b> East takes the 2 stacks left of the break (gold in the picture). Then South, West, North. Go around 3 times, 12 tiles each. When a wall runs out, go on with the wall to its left.</li>
<li><b>Last tiles.</b> East takes the top tiles of the next 1st and 3rd stacks. South takes the bottom of the 1st, West the top of the 2nd, North the bottom of the 2nd.</li>
<li><b>Count.</b> East has <b>14</b>. The rest have <b>13</b>.</li>
<li><b>Do the Charleston</b> (card 3). Then East discards first.</li></ol></div>
<div class="two"><div class="box"><h3>During and after</h3><p>Every pick takes the next tile in line from where the deal stopped. A top tile goes before the tile under it.</p><p>After each game, East moves one seat to the <b>right</b>, no matter who won.</p><p>If the tiles run out, nobody wins or pays.</p><p><b>Only 3 players?</b> Leave North empty and skip the Charleston. The game ends when 2 hands are dead.</p><p><b>Only 2?</b> A house version for practice: East and South, no Charleston, the winner is always paid double, and one dead hand ends the game.</p></div>
<div class="box"><h3>Sections on the 2026 card</h3><p class="tags"><span>2026</span><span>2468</span><span>Any Like Numbers</span><span>Quints</span><span>Consecutive Run</span><span>13579</span><span>Winds-Dragons</span><span>369</span><span>Singles and Pairs</span></p><p><b>New to the game?</b> Save Singles and Pairs for later. They can’t use Jokers.</p><p><b>Which rule wins?</b> The printed card decides. If the card does not say, the League’s official rules decide. If neither does, the table decides before play.</p></div></div>
<p><b>Agree before you start:</b> what the points are worth (or just play for fun) and any house rules. A “hot wall” is a house rule, not an official one.</p>
<p class="foot">Unofficial player aid that goes with MahmJong (mahmjong.app), version ${ver}. Rules checked in January 2027 against the National Mah Jongg League’s 2026 bulletin, a printed 2026 card’s rule pages, and current rules guides. No League card? Use the “Ten starter hands” page. The 2026 card is good until the 2027 card arrives in spring.</p></section>`;

const hands=`<section class="page"><h1>Ten starter hands</h1><p class="lead">Use this list instead of the League’s card. These are house hands for learning, so everyone at the table should agree to play them.</p><hr>
<p class="small">The tiles shown are examples. Each group must be a different tile. Jokers can fill in any group of 3 or more. <b>X</b> means you may call thrown tiles for groups. <b>C</b> means keep it hidden and call only the winning tile. The number is what the hand is worth.</p>
${HANDS.map(h=>`<div class="hand"><div><b>${h.name}</b> (${h.lv})<br><span>${h.d}</span></div>${row(ex(h.ex),25)}<b class="val">${h.x} ${h.v}</b></div>`).join('')}
<p class="foot">Where the cards say “2026 card,” use this list. If your group has the official National Mah Jongg League card, play the hands on it instead. These ten hands are the same ones the MahmJong app finds with “Find my best hand.”</p></section>`;

const css=`@page{size:letter;margin:0}*{box-sizing:border-box}html{-webkit-print-color-adjust:exact;print-color-adjust:exact}
body{margin:0;font:12.6px/1.36 "Segoe UI",Arial,sans-serif;color:#17211d}
.page,.cards{width:8.5in;height:11in;page-break-after:always;break-after:page;overflow:hidden}.page{padding:.55in .6in;font-size:13.4px}
.cards{display:grid;grid-template:1fr 1fr/1fr 1fr}.card{padding:.34in .4in;overflow:hidden;border:0 dashed #9aa5a0}.card:nth-child(odd){border-right-width:1px}.card:nth-child(-n+2){border-bottom-width:1px}
h1{font-size:30px;margin:0;letter-spacing:-.5px}.lead{margin:2px 0 8px;font-size:12.5px}hr{border:0;border-top:4px solid #0f6b46;margin:0 0 12px}
h2{display:flex;align-items:center;gap:9px;font-size:19px;margin:0 0 8px;padding-bottom:6px;border-bottom:3px solid #0f6b46;letter-spacing:-.3px}
h2 b{background:#0f6b46;color:#fff;border-radius:6px;width:25px;height:25px;display:grid;place-items:center;font-size:15px}h2 i{margin-left:auto;font:700 10px "Segoe UI",Arial;color:#0f6b46}
h3{font-size:15px;margin:0 0 6px}p{margin:0 0 6px}.small{font-size:10.8px;color:#2d3a35}.foot{font-size:10.4px;color:#3b4843;margin-top:10px}
.tiles{display:inline-flex;gap:2px;vertical-align:middle;flex:none;margin:1px 0 5px}.tiles svg{display:block}
.two{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 0 6px}.three{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin:0 0 7px;text-align:center}.three b{display:block;font-size:11px}.three.wide{gap:12px 8px}.three.case{grid-template-columns:2.3fr 1fr 1.2fr}.three.wide b{font-size:11.5px;margin-top:3px}
.side{display:flex;gap:8px;align-items:center}.side p{margin:0}.mix{display:grid;grid-template-columns:1fr 1fr;gap:14px 22px;margin:0 0 14px}
.box{border:1.3px solid #17211d;border-radius:9px;padding:7px 9px;margin:0 0 7px}.box.good{border-color:#0f6b46;border-width:1.8px}.box.stop{border-color:#c0202a;border-width:1.8px}.box.big{padding:14px 18px;margin-bottom:14px}
.red{color:#c0202a}.green{color:#0f6b46}.blue{color:#1f45a8}.ok:before{content:"✓ ";color:#0f6b46;font-weight:700}.bad:before{content:"✕ ";color:#c0202a;font-weight:700}
ul{margin:0 0 6px;padding-left:16px}.yes,.no{list-style:none;padding:0}.yes li:before{content:"✓";color:#0f6b46;font-weight:700;margin-right:8px}.no li:before{content:"✕";color:#c0202a;font-weight:700;margin-right:8px}
.steps{list-style:none;counter-reset:s;margin:0 0 7px;padding:0}.steps li{counter-increment:s;position:relative;padding-left:26px;margin-bottom:4px}.steps li:before{content:counter(s);position:absolute;left:0;top:0;width:18px;height:18px;border:1.5px solid #0f6b46;border-radius:50%;display:grid;place-items:center;font-weight:700;font-size:10px;color:#0f6b46}
.steps.big{font-size:12.6px}.steps.big li{padding-left:32px;margin-bottom:8px;min-height:24px;padding-top:2px}.steps.big li:before{background:#0f6b46;color:#fff;border-radius:5px;width:22px;height:22px;font-size:12px}
.flow>div{display:flex;gap:10px;align-items:center;border:1.8px solid #0f6b46;border-radius:9px;padding:6px 10px;margin-bottom:9px}.flow>div>b{font-size:22px;color:#0f6b46}.flow p{margin:0}.flow strong{font-size:13px}
table{border-collapse:collapse;width:100%;margin:0 0 6px;font-size:11.4px}th:first-child{width:40%}th{text-align:left;border-bottom:2px solid #17211d;padding:3px 4px;vertical-align:bottom}td{border-bottom:1px solid #9aa5a0;padding:4px}
.swap{display:flex;align-items:center;justify-content:center;gap:22px;margin:0 0 6px;text-align:center}.swap span{display:block;font-size:9.5px}.swap>b{font-size:22px;color:#0f6b46}.swap svg{margin:0 auto}
.pass{font-weight:700;font-size:11.5px}.seat{position:relative;width:70px;height:46px;margin:0 auto 2px}.seat u{position:absolute;width:11px;height:11px;border:1.5px solid #17211d;border-radius:50%}.seat u:nth-child(1){left:2px;top:14px}.seat u:nth-child(2){left:29px;top:0}.seat u:nth-child(3){right:2px;top:14px}
.seat.r u:nth-child(3),.seat.a u:nth-child(2),.seat.l u:nth-child(1){background:#0f6b46;border-color:#0f6b46}.seat em{position:absolute;left:19px;bottom:0;background:#17211d;color:#fff;font:700 8px Arial;border-radius:4px;padding:2px 6px}
.setup{display:grid;grid-template-columns:3.1in 1fr;gap:22px;margin-bottom:10px}.tbl{position:relative;width:3.1in;height:3.1in}.wall{position:absolute;display:flex;gap:1.5px}.wall u{width:8px;height:12px;border:1px solid #17211d;border-radius:2px;background:#d8ecdf}.wall u.gold{background:#f0b429}.wall u.kept{background:#fff}
.wall.top{top:34px;left:50px}.wall.bottom{bottom:34px;left:50px}.wall.left,.wall.right{flex-direction:column;top:50px}.wall.left u,.wall.right u{width:12px;height:8px}.wall.left{left:34px}.wall.right{right:34px}
.lab{position:absolute;font-weight:800;font-size:12px;text-align:center;line-height:1.1}.lab small{font-weight:400}.lab.n{top:0;left:0;right:0}.lab.s{bottom:0;left:0;right:0}.lab.w{left:-14px;top:46%;transform:rotate(-90deg)}.lab.e{right:-14px;top:46%;transform:rotate(90deg)}
.mid{position:absolute;inset:0;margin:auto;width:92px;height:92px;border:3px solid #0f6b46;border-radius:50%;display:grid;place-items:center;text-align:center;font-weight:700;font-size:10.5px}
.tags span{display:inline-block;border:1.2px solid #0f6b46;border-radius:6px;padding:1px 7px;margin:0 4px 5px 0;font-weight:700}
.hand{display:grid;grid-template-columns:2.35in 1fr .55in;gap:10px;align-items:center;border-top:1px solid #9aa5a0;padding:9px 0;font-size:12px}.hand:last-of-type{border-bottom:1px solid #9aa5a0}.hand>div b{font-size:14px}.hand .val{font-size:15px;text-align:right}`;

const html=`<!doctype html><html lang="en"><head><meta charset="utf-8"><title>American Mahjong 2026 Table Cards</title><style>${css}</style></head><body>
<div class="cards">${c1}${c2}${c3}${c4}</div><div class="cards">${c5}${c6}${c7}${c8}</div>${set}${table}${hands}</body></html>`;
const out=path.join(root,'extras','packet.html'),pdf=path.join(root,'extras','American Mahjong 2026 Table Cards.pdf');
fs.writeFileSync(out,html);
/* print it to PDF with Edge or Chrome, whichever is on this computer */
const exe=['C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe','C:/Program Files/Microsoft/Edge/Application/msedge.exe','C:/Program Files/Google/Chrome/Application/chrome.exe','/usr/bin/chromium','/usr/bin/google-chrome'].find(p=>fs.existsSync(p));
if(!exe){console.log('Wrote extras/packet.html. No Edge or Chrome found: open that file in a browser and print it to PDF (no margins, no headers).');process.exit(0)}
require('child_process').execFileSync(exe,['--headless','--disable-gpu','--no-pdf-header-footer','--print-to-pdf='+pdf,'file:///'+out.replace(/\\/g,'/')],{stdio:'ignore'});
console.log('Wrote extras/packet.html and printed '+path.basename(pdf));
