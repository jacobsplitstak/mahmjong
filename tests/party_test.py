"""End-to-end test of "Play together": 4 phones play a party through the local server (tools/serve.js),
which runs the same room logic as the live site. Takes about a minute.
Run:    python tests/party_test.py            (Chromium)
        python tests/party_test.py webkit     (Safari's engine)
"""
import json,subprocess,sys,time,urllib.request
from pathlib import Path
from playwright.sync_api import sync_playwright
HERE=Path(__file__).resolve().parent;ROOT=HERE.parent
ENGINE=sys.argv[1] if len(sys.argv)>1 else 'chromium'
PORT=8131 if ENGINE=='chromium' else 8132;U=f'http://127.0.0.1:{PORT}/';K='mahj-buddy-2'
R=[]
def ok(c,m):
    R.append(bool(c))
    if not c: print('FAIL',m)
# MAHMJONG_URL=http://127.0.0.1:8787/ tests a server that is already running, like "npx wrangler dev"
import os
if os.environ.get('MAHMJONG_URL'): U=os.environ['MAHMJONG_URL'];srv=subprocess.Popen(['node','-e','setTimeout(()=>{},1e9)'])
else: srv=subprocess.Popen(['node',str(ROOT/'tools'/'serve.js'),'--port',str(PORT)],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
for _ in range(50):
    try: urllib.request.urlopen(U,timeout=1);break
    except Exception: time.sleep(.2)
try:
  with sync_playwright() as p:
    b=getattr(p,ENGINE).launch();err=[]
    def phone(w=390):
        cx=b.new_context(viewport={'width':w,'height':844},has_touch=True,service_workers='block');g=cx.new_page()
        g.on('pageerror',lambda e:err.append(str(e)));g.on('console',lambda m:m.type=='error' and err.append(m.text))
        # test-only: every phone keeps the room's last word and its socket, so a message from the room can be replayed with one thing changed
        cx.add_init_script("(()=>{const d=Object.getOwnPropertyDescriptor(WebSocket.prototype,'onmessage');Object.defineProperty(WebSocket.prototype,'onmessage',{configurable:true,get(){return d.get.call(this)},set(h){const w=this;window.$sock=w;window.$on=h;d.set.call(this,e=>{try{if(JSON.parse(e.data).t=='s')window.$last=e.data}catch(x){}h(e)})}})})()")
        g.goto(U+'#play');g.evaluate("k=>localStorage[k]=JSON.stringify({tip:1})",K);g.reload();return g
    st=lambda g:json.loads(g.evaluate(f"localStorage['{K}']||'null'") or 'null')
    h2=lambda g:g.inner_text('#play h2').strip()
    def wait(g,fn,what,t=4000):
        end=time.time()+t/1000
        while time.time()<end:
            try:
                if fn(): return True
            except Exception: pass
            g.wait_for_timeout(60)
        ok(False,what);return False
    def tap(g,sel): g.wait_for_timeout(380);g.locator('#play '+sel).first.click()
    wide=lambda g:g.evaluate("document.documentElement.scrollWidth-innerWidth")
    # four phones. The last one is a small 320 px phone
    E=phone();ok('Play together' in g.inner_text('#play') if (g:=E) else 0,'start screen offers a party')
    tap(E,'[data-pa=host]');ok(h2(E)=='Host a party','host screen');E.fill('#pnm','Mom');tap(E,'[data-pa=make]')
    wait(E,lambda:E.locator('.code b').count(),'party made');code=E.inner_text('.code b').strip();ok(len(code)==4,'4 letter code '+code)
    names=['Mom','Al','Cy','Bea'];P=[E]
    for i in (1,2,3):
        g=phone(320 if i==3 else 390)
        if i==1:  # by typing the code
            tap(g,'[data-pa=join]');g.fill('#pcode',code.lower())
        else:     # by the link East sends
            g.goto(U+'#join='+code);g.wait_for_selector('#pcode')
        ok(g.input_value('#pcode')==code,'code filled in, capital letters')
        g.fill('#pnm',names[i]);tap(g,'[data-pa=find]')
        wait(g,lambda:h2(g)=='Where are you sitting?','seat picker')
        tap(g,f'[data-pa=sit][data-v="{i}"]');wait(g,lambda:h2(g)=='You’re in!','seated '+names[i]);P.append(g)
    ok(wide(P[3])<=0,'lobby fits 320')
    wait(E,lambda:'4 of 4 seats taken' in E.inner_text('#play'),'host sees everyone')
    # a 5th phone in a full lobby is told it is full, not to tap a seat
    f5=phone();f5.goto(U+'#join='+code);f5.wait_for_selector('#pcode');f5.fill('#pnm','Eve');tap(f5,'[data-pa=find]');wait(f5,lambda:h2(f5)=='This party is full' and 'Tap your seat' not in f5.inner_text('#play'),'a full lobby says it is full');f5.context.close()
    bad=phone();bad.evaluate("()=>location.hash='#join=QQQQ'");bad.wait_for_timeout(200);tap(bad,'[data-pa=find]')
    wait(bad,lambda:'No party has that code' in bad.inner_text('#play'),'wrong code explained');bad.context.close()
    tap(E,'[data-pa=start]')
    for g in P: wait(g,lambda:h2(g)=='First time? Put 14 tiles away','game starts on every phone')
    # everyone steps: nobody moves on until the last phone says done
    def everyone(title,nxt,last_first=False):
        order=P[::-1] if last_first else P
        for j,g in enumerate(order):
            wait(g,lambda:h2(g)==title,f'{title} on {j}');tap(g,'[data-pa=ready]')
            if j<3: g.wait_for_timeout(150);ok(h2(P[0])==title,f'{title} waits')
        for j,g in enumerate(P): want=nxt[j] if isinstance(nxt,list) else nxt;wait(g,lambda:h2(g)==want,f'{title} -> {want}')
    tap(P[1],'[data-pa=ready]');wait(P[1],lambda:'Waiting for' in P[1].inner_text('#play'),'waiting list shown')
    ok('Mom' in P[1].inner_text('.status') and 'Al' not in P[1].inner_text('.status'),'waiting list names the others')
    tap(P[1],'[data-pa=ready]');wait(P[1],lambda:'Waiting for' not in P[1].inner_text('#play'),'undo ready')
    everyone('First time? Put 14 tiles away','Mix the tiles');everyone('Mix the tiles','Build 4 walls')
    everyone('Build 4 walls','Break the wall')
    # East's step: only East's phone can move it on
    ok(P[2].locator('#play > .opts button').count()==0 and 'Waiting for Mom (East)' in P[2].inner_text('#play'),'others wait for East')
    tap(E,'.opts [data-pa=go]')
    everyone('Deal by fours','Take the last tiles');everyone('Take the last tiles','Look at your tiles');everyone('Look at your tiles','Pass 3 tiles right')
    everyone('Pass 3 tiles right','Pass 3 tiles across');everyone('Pass 3 tiles across','Pass 3 tiles left');everyone('Pass 3 tiles left','Go around again?')
    for g in P[:3]: tap(g,'[data-pa=vote][data-v=y]')
    ok(h2(E)=='Go around again?','vote waits for the last one');tap(P[3],'[data-pa=vote][data-v=y]')
    for g in P: wait(g,lambda:h2(g)=='Pass 3 tiles left','everyone said yes')
    everyone('Pass 3 tiles left','Pass 3 tiles across');everyone('Pass 3 tiles across','Pass 3 tiles right');everyone('Pass 3 tiles right','One more trade?')
    everyone('One more trade?',['Discard one tile','East goes first','East goes first','East goes first'])
    ok(P[1].locator('#play > .opts button').count()==0,'only East discards first')
    tap(E,'.opts [data-pa=pass]')
    wait(P[1],lambda:h2(P[1])=='Pick a tile' and 'It’s your turn' in P[1].inner_text('#play'),'South picks next')
    for g in (E,P[2],P[3]): wait(g,lambda:h2(g)=='Al’s turn','everyone sees whose turn')
    ok(P[3].locator('.chip.now').inner_text().startswith('SOUTH'),'turn shows on the table picture')
    ok(wide(P[3])<=0,'turn screen fits 320')
    tap(P[1],'[data-pd=m2]');tap(P[1],'[data-pd=m3]');ok(h2(P[1])=='Discard one tile','own turn steps');tap(P[1],'[data-pa=pass]')
    wait(P[2],lambda:h2(P[2])=='Pick a tile','West is next');wait(E,lambda:'Al just discarded' in E.inner_text('#play'),'who just discarded')
    # North calls South's tile while West is picking: the turn jumps past North
    tap(P[3],'[data-pd=d1]');tap(P[3],'[data-pd=d2]');tap(P[3],'[data-pd=dy]');ok(h2(P[3])=='Yes, call it!','call steps');tap(P[3],'[data-pa=call]')
    wait(P[3],lambda:h2(P[3])=='See a Joker you can swap for?' and 'You called the tile' in P[3].inner_text('#play'),'the caller goes on to swap and discard');wait(P[2],lambda:h2(P[2])=='Bea’s turn','West stops picking')
    ok('Bea called your tile' in P[1].inner_text('#play') and 'Bea called Al’s tile' in E.inner_text('#play') and 'throws one away' in E.inner_text('#play'),'everyone hears about the call')
    ok(P[3].locator('.chip.me').inner_text().find('Your turn')>=0,'your own seat says your turn')
    tap(P[3],'[data-pd=m3]');tap(P[3],'[data-pa=pass]')
    wait(E,lambda:h2(E)=='Pick a tile','after North, East goes, and West missed a turn')
    ok('I want the tile just thrown' in E.inner_text('#play .opts'),'the next player can still call the tile just thrown')
    # two players think about the same thrown tile: both are named, and one backing out does not hide the other (round 2)
    tap(P[1],'[data-pd=d1]');tap(P[2],'[data-pd=d1]');wait(E,lambda:'Al and Cy may want' in E.inner_text('#play'),'two players deciding on a call are both named')
    tap(P[1],'[data-pd=dn1]');tap(P[1],'[data-pd=""]');wait(E,lambda:'Cy may want' in E.inner_text('#play') and 'Al' not in E.inner_text('#play .status'),'one backs out, the other is still named')
    tap(P[2],'[data-pd=dn1]');tap(P[2],'[data-pd=""]');wait(E,lambda:'wait a moment' not in E.inner_text('#play'),'both backed out')
    # round 3: the same seat open twice (two tabs) must not make the copies argue about who is deciding on a call
    tap(P[1],'[data-pd=d1]');wait(E,lambda:'Al may want' in E.inner_text('#play'),'Al is deciding again')
    dup=P[1].context.new_page();dup.goto(U+'#play');dup.wait_for_timeout(2000)
    seen=[];[(seen.append('Al may want' in E.inner_text('#play')),E.wait_for_timeout(150)) for _ in range(8)];ok(all(seen),'a second copy of the app on the same seat does not undo it, or flicker '+str(seen))
    dup.close();tap(P[1],'[data-pd=dn1]');tap(P[1],'[data-pd=""]');wait(E,lambda:'wait a moment' not in E.inner_text('#play'),'and Al can still back out')
    # a dead hand is skipped
    tap(P[2],'[data-pd=x1]');tap(P[2],'[data-pd=x2]');tap(P[2],'[data-pa=dead]')
    wait(P[2],lambda:'You’re out until the next game' in P[2].inner_text('#play'),'dead hand screen')
    tap(E,'[data-pd=m2]');tap(E,'[data-pd=m3]');tap(E,'[data-pa=pass]');wait(P[1],lambda:h2(P[1])=='Pick a tile','South next')
    tap(P[1],'[data-pd=m2]');tap(P[1],'[data-pd=m3]');tap(P[1],'[data-pa=pass]');wait(P[3],lambda:h2(P[3])=='Pick a tile','dead West skipped')
    # a wrong “Mahjong” on a picked tile, tiles shown: that hand is dead, and the next player has no thrown tile to call (round 2)
    tap(P[3],'[data-pd=w1]');tap(P[3],'[data-pa=win]');wait(P[1],lambda:h2(P[1])=='Mahjong! Bea won','Bea claims a win on a picked tile')
    tap(P[1],'[data-pa=nowin]');ok('Did Bea show any tiles?' in P[1].inner_text('#play'),'the table is asked if the tiles were shown');tap(P[1],'[data-pa=nowin][data-v=s]')
    wait(E,lambda:h2(E)=='Pick a tile' and 'Nobody threw a tile just now' in E.inner_text('#play') and 'I want the tile just thrown' not in E.inner_text('#play .opts'),'after a dead hand that had picked, the next player has nothing to call')
    wait(P[3],lambda:'stand them back up' in P[3].inner_text('#play'),'the dead hand is told to stand shown tiles back up')
    P[1].click('.fix summary');tap(P[1],'[data-pa=back]');wait(P[1],lambda:h2(P[1])=='Mahjong! Bea won','one step back is the Mahjong screen')
    P[1].wait_for_timeout(400);P[1].evaluate("document.querySelector('#play .fix').open=true");tap(P[1],'[data-pa=back]');wait(P[3],lambda:'already picked' in P[3].inner_text('#play') and 'out until' not in P[3].inner_text('#play'),'two steps back: Bea has her turn, with the tile already picked')
    wait(P[1],lambda:'Bea already picked, and throws one away next' in P[1].inner_text('#play'),'the waiting phones say she already picked')
    # round 3: once the next player has picked, the tile thrown before can't be called any more
    ok(E.locator('#play [data-pd=d1]').count()==0,'after the next player picked, nobody is offered the earlier tile')
    # Bea throws, and Mom (East, next: Cy is out) wins on that tile
    tap(P[3],'[data-pa=pass]');wait(E,lambda:h2(E)=='Pick a tile','Bea threw, East is next')
    tap(E,'[data-pd=d1]');tap(E,'[data-pd=w0]');ok('check it really is the tile that was named' in E.inner_text('#play'),'the win-on-a-thrown-tile step says to check the tile');tap(E,'[data-pd=w1]')
    # round 13: someone leaving (the room's seat version goes up, nothing else changes) does not throw a player out of their own win check
    hb=h2(E);E.evaluate("()=>{const m=JSON.parse(window.$last);m.r.sv++;window.$on.call(window.$sock,{data:JSON.stringify(m)})}");E.wait_for_timeout(400);ok(h2(E)==hb and E.locator('#play [data-pa=win]').count()>=1,'a player leaving does not close another player’s win check: '+hb+' / '+h2(E));E.evaluate("()=>window.$on.call(window.$sock,{data:window.$last})");E.wait_for_timeout(300)
    tap(E,'[data-pa=win]')
    wait(E,lambda:h2(E)=='Who threw the winning tile?','winner says who threw it')
    ok(E.locator('#play .opts .go').inner_text().startswith('Bea'),'last discarder suggested first');tap(E,'[data-pa=win][data-v="3"]')
    for g in P: wait(g,lambda:h2(g).startswith('Mahjong!'),'everyone sees the win')
    ok(h2(E)=='Mahjong! You won' and h2(P[1])=='Mahjong! Mom won','win heading');ok('Bea threw the winning tile' in P[2].inner_text('#play'),'who threw')
    # round 11: a phone that already added the win hears it when the table changes the win to "named wrong" (the payments differ)
    P[3].evaluate("location.hash='#score'");wait(P[3],lambda:st(P[3]).get('pf'),'Bea’s Score tab has the win');P[3].wait_for_timeout(600)
    P[3].click('[data-k=val][data-v="25"]');P[3].wait_for_timeout(200);P[3].click('[data-k=jok][data-v="y"]');P[3].wait_for_timeout(500);P[3].click('#addWin');P[3].wait_for_timeout(500)
    ok(len(st(P[3])['log'])==1 and 'named wrong' not in P[3].inner_text('#note'),'Bea adds the plain win '+P[3].inner_text('#note')[:80])
    # round 14: party Undo has one plain rule. Nothing picked before Undo is kept: the game comes back as the table has it (with the saved points when the table doesn't know them), and the note says to check each answer
    P[3].click('[data-k=val][data-v="30"]');P[3].wait_for_timeout(500);P[3].click('#addWin');P[3].wait_for_timeout(500);ok('already on the scoreboard' in P[3].inner_text('#note') and len(st(P[3])['log'])==1,'a saved party game is not added again: it says to undo first')
    P[3].click('#undo');P[3].wait_for_timeout(600);s3=st(P[3]);nt=P[3].inner_text('#note');ok(len(s3['log'])==0 and s3['val']!=30 and s3['val']>0 and s3['won']==0 and 'Check each answer' in nt and 'were replaced' in nt,'Undo fills the game in again as it was and says the picked points were replaced '+json.dumps({k:s3.get(k) for k in('val','jok','how','won')})+nt[:160])
    P[3].click('[data-k=val][data-v="30"]');P[3].wait_for_timeout(400)
    if s3['jok']=='u': P[3].click('[data-k=jok][data-v="y"]');P[3].wait_for_timeout(300)
    P[3].wait_for_timeout(300);P[3].click('#addWin');P[3].wait_for_timeout(500);s3=st(P[3]);ok(len(s3['log'])==1 and '30' in s3['log'][0].get('c','') and sum(s3['log'][0]['d'])==0,'and the game is added again with the new points '+str(s3['log']))
    # round 13: points picked for ANOTHER winner are not kept by Undo (they would have been put on this game's winner): the saved game comes back as it was
    P[3].wait_for_timeout(500);P[3].click('[data-k=won][data-v="1"]');P[3].wait_for_timeout(300);P[3].click('[data-k=val][data-v="50"]');P[3].wait_for_timeout(500);P[3].click('#addWin');P[3].wait_for_timeout(500);ok('already on the scoreboard' in P[3].inner_text('#note') and len(st(P[3])['log'])==1,'another winner picked on a saved party game: it says to undo first')
    P[3].click('#undo');P[3].wait_for_timeout(600);s3=st(P[3]);ok(len(s3['log'])==0 and s3['val']==30 and s3['won']==0,'Undo does not put another winner’s points on this game’s winner '+json.dumps({k:s3.get(k) for k in('val','jok','how','won')}))
    if s3['jok']=='u': P[3].click('[data-k=jok][data-v="y"]');P[3].wait_for_timeout(300)
    P[3].wait_for_timeout(300);P[3].click('#addWin');P[3].wait_for_timeout(500);s3=st(P[3]);ok(len(s3['log'])==1 and '30' in s3['log'][0].get('c','') and sum(s3['log'][0]['d'])==0,'and it is added again as it was '+str(s3['log']))
    # the same for the Jokers answer and for “How did they win?”: what was picked before Undo is replaced, and the note says so
    P[3].wait_for_timeout(500);P[3].click('[data-k=jok][data-v="n"]');P[3].wait_for_timeout(300);P[3].click('[data-k=how][data-v="p"]');P[3].wait_for_timeout(500)
    P[3].click('#undo');P[3].wait_for_timeout(600);s3=st(P[3]);nt=P[3].inner_text('#note');ok(len(s3['log'])==0 and s3['how']=='d' and s3['val']==30 and s3['won']==0 and 'were replaced' in nt,'Undo does not keep a Jokers answer or a “How did they win?” picked before it '+json.dumps({k:s3.get(k) for k in('val','jok','how','won','threw')})+nt[:160])
    if st(P[3])['jok']=='u': P[3].click('[data-k=jok][data-v="y"]');P[3].wait_for_timeout(300)
    if st(P[3])['threw']<0: P[3].click('[data-k=threw][data-v="3"]');P[3].wait_for_timeout(300)
    P[3].wait_for_timeout(300);P[3].click('#addWin');P[3].wait_for_timeout(500);s3=st(P[3]);ok(len(s3['log'])==1 and sum(s3['log'][0]['d'])==0,'and the game is added again '+str(s3['log'])+P[3].inner_text('#note')[:100])
    # round 3: “It doesn’t win after all” can also mean the thrown tile was named wrong. One step back makes it a plain win again
    tap(P[1],'[data-pa=nowin]');tap(P[1],'[data-pa=nowin][data-v=m]');ok(h2(P[1])=='Who said the wrong tile name?','the table is asked who named it wrong');tap(P[1],'[data-pa=nowin][data-f="3"]')
    wait(E,lambda:h2(E)=='The tile was named wrong' and 'Bea said the wrong tile name' in E.inner_text('#play') and 'Bea pays you 4 times' in E.inner_text('#play'),'a win can be turned into “tile named wrong” for everyone')
    wait(P[3],lambda:'saved as an ordinary win' in P[3].inner_text('#note'),'a phone that saved the plain win is told the table now says the tile was named wrong');
    P[1].wait_for_timeout(400);P[1].evaluate("document.querySelector('#play .fix').open=true");tap(P[1],'[data-pa=back]');wait(E,lambda:h2(E)=='Mahjong! You won','and one step back makes it a plain win again')
    wait(P[3],lambda:'named wrong' not in P[3].inner_text('#note'),'and the warning goes when it is a plain win again');
    # round 12: the other direction. Saved as "named wrong" while the table said so, then the table goes back to a plain win: the phone is told
    P[1].wait_for_timeout(400);tap(P[1],'[data-pa=nowin]');tap(P[1],'[data-pa=nowin][data-v=m]');tap(P[1],'[data-pa=nowin][data-f="3"]');wait(P[3],lambda:'saved as an ordinary win' in P[3].inner_text('#note'),'named wrong again on the table')
    P[3].wait_for_timeout(500);P[3].click('#undo');P[3].wait_for_timeout(700);s3=st(P[3]);ok(s3['how']=='m' and len(s3['log'])==0,'after Undo the Score tab is set for the wrong name '+json.dumps({k:s3.get(k) for k in('how','val','won','threw')}))
    if s3['val']==0: P[3].click('[data-k=val][data-v="30"]');P[3].wait_for_timeout(300)
    P[3].wait_for_timeout(300);P[3].click('#addWin');P[3].wait_for_timeout(600);ok(len(st(P[3])['log'])==1 and 'named wrong' not in P[3].inner_text('#note') and 'ordinary win' not in P[3].inner_text('#note'),'saved as named wrong while the table says so: no warning '+P[3].inner_text('#note')[:90])
    P[1].wait_for_timeout(400);P[1].evaluate("document.querySelector('#play .fix').open=true");tap(P[1],'[data-pa=back]');wait(E,lambda:h2(E)=='Mahjong! You won','a plain win again')
    wait(P[3],lambda:'but the table shows an ordinary win' in P[3].inner_text('#note'),'a phone that saved “named wrong” is told when the table goes back to an ordinary win');P[3].evaluate("location.hash='#play'");P[3].wait_for_timeout(300)
    P[2].wait_for_timeout(400)
    # an undo for everyone, then win again
    P[2].click('.fix summary');tap(P[2],'[data-pa=back]');wait(E,lambda:h2(E)=='Pick a tile','back undoes the win')
    # round 13: Bea's phone has this game on its scoreboard and the Mahjong was taken back. Until she undoes it, no other game can be added after it
    # (an older game added by hand landed after it, the warning went away, and "Undo last game" then took off the wrong game)
    P[3].evaluate("location.hash='#score'");wait(P[3],lambda:'Undo last game' in P[3].inner_text('#note') and 'taken back' in P[3].inner_text('#note'),'a phone that saved the Mahjong is told it was taken back');P[3].wait_for_timeout(500)
    for q in ('[data-k=val][data-v="25"]','[data-k=how][data-v="p"]','[data-k=jok][data-v="y"]','[data-k=won][data-v="1"]'): P[3].click(q);P[3].wait_for_timeout(250)
    P[3].wait_for_timeout(300);P[3].click('#addWin');P[3].wait_for_timeout(500);P[3].click('#addWin');P[3].wait_for_timeout(500)
    ok(len(st(P[3])['log'])==1 and 'wait until the next game starts' in P[3].inner_text('#note') and 'taken back' in P[3].inner_text('#note'),'no other game is added after a game that must be undone first '+P[3].inner_text('#note')[:200].replace('\n',' | '))
    # round 14: she undoes it as told and then adds an older game by hand. It is not filed as the game the table is still playing (that gave a false "taken back" warning and later took the older game off)
    P[3].click('#undo');P[3].wait_for_timeout(600)
    for f,v in (('val',25),('how','p'),('jok','y'),('won',1)):
        if st(P[3])[f]!=v: P[3].click('[data-k=%s][data-v="%s"]'%(f,v));P[3].wait_for_timeout(250)
    P[3].wait_for_timeout(300);P[3].click('#addWin');P[3].wait_for_timeout(600);P[3].click('#addWin');P[3].wait_for_timeout(600);s3=st(P[3]);nt=P[3].inner_text('#note')
    ok(len(s3['log'])==1 and 'k' not in s3['log'][0] and 'taken back' not in nt,'an older game added after Undo is not filed as the game still being played '+str(s3['log'])+nt[:160].replace('\n',' | '))
    P[3].wait_for_timeout(500);P[3].click('#undo');P[3].wait_for_timeout(500)
    P[3].evaluate("location.hash='#play'");P[3].wait_for_timeout(300)
    P[2].evaluate("location.hash='#score'");P[2].wait_for_timeout(300)
    tap(E,'[data-pd=d1]');tap(E,'[data-pd=w0]');tap(E,'[data-pd=w1]');tap(E,'[data-pa=win]');tap(E,'[data-pa=win][data-v="3"]')
    wait(P[1],lambda:h2(P[1])=='Mahjong! Mom won','won again')
    wait(P[2],lambda:st(P[2])['won']==0 and st(P[2])['threw']==3 and st(P[2])['pf'].startswith(code),'a Score tab that was already open fills in the moment the win arrives');P[2].evaluate("location.hash='#play'");P[2].wait_for_timeout(300)
    tap(P[1],'[data-pa=pay]');P[1].wait_for_timeout(300)
    s=st(P[1]);ok(P[1].url.endswith('#score') and s['won']==0 and s['threw']==3 and s['how']=='d' and s['names'][:4]==names and s['np']==4,'Score tab filled in '+json.dumps({k:s.get(k) for k in('won','threw','how','names','np')}))
    P[1].goto(U+'#play');P[1].wait_for_timeout(300)
    P[3].evaluate("location.hash='#score'");wait(P[3],lambda:st(P[3])['won']==0 and st(P[3])['how']=='d','the win that is said again fills in on her phone')
    if st(P[3])['val']==0: P[3].click('[data-k=val][data-v="30"]');P[3].wait_for_timeout(300)
    if st(P[3])['jok']=='u': P[3].click('[data-k=jok][data-v="y"]');P[3].wait_for_timeout(300)
    P[3].wait_for_timeout(300);P[3].click('#addWin');P[3].wait_for_timeout(600);s3=st(P[3]);ok(len(s3['log'])==1 and s3['log'][0].get('k','').endswith(':1'),'and the real win goes under its own game '+str(s3['log']));P[3].evaluate("location.hash='#play'");P[3].wait_for_timeout(300)
    # the next game: East moves to the right
    tap(P[3],'[data-pa=next]');ok('Tap again to start the next game' in P[3].inner_text('#play'),'starting the next game asks for a second tap, so one slip can not wipe the win');tap(P[3],'[data-pa=next]')
    for g in P: wait(g,lambda:h2(g)=='East moves','next game')
    ok('You are East' in P[1].inner_text('.pty'),'South is the new East '+P[1].inner_text('.pty')+' | '+E.inner_text('.pty'));ok('Game 2' in E.inner_text('.pty'),'game count')
    # a phone that reloads comes back to its seat
    P[2].reload();wait(P[2],lambda:h2(P[2])=='East moves' and 'You are South' in P[2].inner_text('.pty'),'reload keeps the seat')
    everyone('East moves','Mix and build');everyone('Mix and build','Break the wall')
    ok(P[1].locator('#play > .opts [data-pa=go]').count()==1 and E.locator('#play > .opts button').count()==0,'new East breaks the wall')
    # a new phone can take over a seat only while that phone is away
    n=phone();n.goto(U+'#join='+code);n.wait_for_selector('#pcode');n.fill('#pnm','Newphone');tap(n,'[data-pa=find]')
    wait(n,lambda:h2(n)=='This party already started','late phone told');ok(n.locator('[data-pa=sit]').count()==0,'no seat while everyone is here')
    P[3].context.close();n.wait_for_timeout(1500);n.reload();wait(n,lambda:n.locator('[data-pa=sit]').count()==1,'away seat offered',15000)
    wait(E,lambda:E.locator('#play .fix [data-pa=away]').count()==1 and 'can’t go on' in E.inner_html('#play .fix'),'a player whose phone is away can be marked as gone home by the others',8000);ok(E.locator('#play .fix #pnm').count()==1,'and your own name can be fixed during the game');
    tap(n,'[data-pa=sit]');wait(n,lambda:h2(n)=='Break the wall' and 'You are' in n.inner_text('.pty'),'took the seat back');P[3]=n
    # a player goes home for good: their seat says so, and nobody is left waiting for them (round 2)
    P[2].click('.fix summary');tap(P[2],'[data-pa=leave]');ok('Tap again to leave the party' in P[2].inner_text('#play'),'leaving asks twice');tap(P[2],'[data-pa=leave]')
    wait(E,lambda:'Left the party' in E.inner_text('#play'),'the others see that Cy left');wait(P[2],lambda:st(P[2]).get('party') is None,'and Cy plays on alone')
    # the host ends it, and everyone carries on alone at the same step
    E.click('.fix summary');tap(E,'[data-pa=end]');ok('Tap again' in E.inner_text('#play'),'end asks twice');tap(E,'[data-pa=end]')
    for g in P: wait(g,lambda:'party' in g.inner_text('#play .note').lower() and h2(g)=='Break the wall','ended, kept playing alone')
    ok(all(st(g).get('party') is None and st(g)['node']=='s4' for g in P),'saved as playing alone')
    # ---- a second party with 2 phones: the party bugs found by the 13 agent sweep (1.13.0)
    A=phone();tap(A,'[data-pa=host]');A.fill('#pnm','Ann ')
    A.evaluate("()=>{window.sent=0;const s=WebSocket.prototype.send;WebSocket.prototype.send=function(d){if(d!='ping')window.sent++;return s.call(this,d)}}")
    tap(A,'[data-pa=make]');wait(A,lambda:A.locator('.code b').count(),'second party made');code2=A.inner_text('.code b').strip()
    Bp=phone()
    Bp.evaluate("()=>{window.socks=[];const d=Object.getOwnPropertyDescriptor(WebSocket.prototype,'onmessage');Object.defineProperty(WebSocket.prototype,'onmessage',{configurable:true,get(){return d.get.call(this)},set(h){window.socks.push(this);const w=this;d.set.call(this,e=>{if(!w.mute)h(e)})}})}")
    tap(Bp,'[data-pa=join]');Bp.fill('#pcode',' '+code2[:2].lower()+'-'+code2[2:].lower()+' ');ok(Bp.input_value('#pcode')==code2,'a pasted code with a dash and spaces still works '+Bp.input_value('#pcode'))
    Bp.fill('#pnm','Ben');tap(Bp,'[data-pa=find]');wait(Bp,lambda:h2(Bp)=='Where are you sitting?','seat picker, second party');tap(Bp,'[data-pa=sit][data-v="1"]');wait(Bp,lambda:h2(Bp)=='You’re in!','Ben seated')
    A.wait_for_timeout(1500);n1=A.evaluate('window.sent');A.wait_for_timeout(1500);ok(A.evaluate('window.sent')==n1 and n1<6,'a name ending in a space does not make the phone message the room nonstop '+str(n1))
    ok(A.locator('.ring [role=listitem]').count()==0 and A.get_attribute('.ring','role')=='group','seat map is a group, and seats you can tap are real buttons')
    # a connection that dies without saying so (the phone hears nothing more from the room): the phone notices by itself, says so, and comes back
    Bp.evaluate("()=>{window.socks.forEach(w=>w.mute=1)}");wait(Bp,lambda:'Reconnecting' in Bp.inner_text('.pty'),'a silently dead connection is noticed in about half a minute',45000);wait(Bp,lambda:'Reconnecting' not in Bp.inner_text('.pty') and h2(Bp)=='You’re in!','and the phone reconnects by itself',10000)
    # round 3: a link to another party, opened while this phone is still in one, is not ignored
    Bp.evaluate("()=>location.hash='#join=ZZZZ'");wait(Bp,lambda:'You opened a link to party ZZZZ' in Bp.inner_text('#play') and Bp.locator('[data-pa=swap]').count()==1,'a link to another party offers to switch');tap(Bp,'[data-pa=stay]');ok('ZZZZ' not in Bp.inner_text('#play') and h2(Bp)=='You’re in!','and staying is one tap')
    tap(A,'[data-pa=start]');wait(Bp,lambda:h2(Bp)=='First time? Put 14 tiles away','second party starts')
    for _ in range(14):
        A.wait_for_timeout(250)
        if h2(A)=='Discard one tile': break
        if A.locator('#play > .opts [data-pa=go]').count(): tap(A,'> .opts [data-pa=go]')
        else:
            t0=h2(A);tap(A,'[data-pa=ready]');tap(Bp,'[data-pa=ready]');wait(A,lambda:h2(A)!=t0,'step moves on from '+t0)
    ok(h2(A)=='Discard one tile' and h2(Bp)=='East goes first','2 players reach the first turn '+h2(A)+' | '+h2(Bp))
    tap(A,'.opts [data-pa=pass]');wait(Bp,lambda:h2(Bp)=='Pick a tile','Ben picks')
    # right after your own discard the call button steps back, and the status line uses names, not winds
    wait(A,lambda:h2(A)=='Ben’s turn','Ann waits for Ben')
    ok(A.locator('#play .opts .go').count()==0 and A.locator('#play [data-pd=d1]').count()==0 and 'You just discarded' in A.inner_text('#play') and 'Ben picks next' in A.inner_text('#play'),'2 players, after your own discard: you can’t call your own tile, and names not winds '+A.inner_text('#play')[:300].replace('\n',' | '))
    ok('Someone says my hand is dead' in Bp.inner_text('#play .opts'),'the dead hand button is there on your own turn')
    # the Score tab opened from the tab bar in a party is set for that table: 2 players and their names (round 2: it opened at 4)
    A.evaluate("location.hash='#score'");A.wait_for_timeout(450);s=st(A);ok(s['np']==2 and s['names'][:2]==['Ann','Ben'] and A.locator('#players input').count()==2 and 'the other player gives' in A.inner_text('#scIntro'),'the Score tab takes the party’s count and names '+json.dumps([s['np'],s['names']]))
    A.fill('#nm1','Benny');A.evaluate("location.hash='#play'");A.wait_for_timeout(450);A.evaluate("location.hash='#score'");A.wait_for_timeout(450);ok(st(A)['names'][1]=='Benny','a name fixed by hand on the Score tab is kept');A.fill('#nm1','Ben');A.evaluate("location.hash='#play'");A.wait_for_timeout(450)
    # the hand finder finds a win in the middle of a party game: it goes back to the game, so the table hears about it
    Bp.evaluate("k=>{const s=JSON.parse(localStorage[k]);s.rack=['D5','D5','D5','B8','B8','B8','C1','C1','C1','r','r','r','E','E'];s.up=[];s.tab='mine';localStorage[k]=JSON.stringify(s)}",K);Bp.reload();wait(Bp,lambda:h2(Bp)=='Pick a tile','Ben is still on his turn after a reload')
    Bp.evaluate("location.hash='#hands'");Bp.wait_for_timeout(450);ok('Back to the game to say' in Bp.inner_text('#hands'),'in a party a finder win goes back to the game');Bp.click('[data-win]');Bp.wait_for_timeout(450)
    ok(h2(Bp)=='How did you get the last tile?' and h2(A)=='Ben’s turn','on your own turn the finder’s win asks how the last tile came');tap(Bp,'[data-pd=w1]');ok(h2(Bp)=='Check before you say it','the win goes to the check step');tap(Bp,'[data-pdb]');tap(Bp,'[data-pdb]');ok(h2(Bp)=='Pick a tile','and back')
    # Ann thinks about calling the tile: Ben's phone says to wait
    # a reload in the middle of your turn keeps your step
    tap(Bp,'[data-pd=m2]');tap(Bp,'[data-pd=m3]');ok(h2(Bp)=='Discard one tile','Ben at discard');Bp.reload();wait(Bp,lambda:h2(Bp)=='Discard one tile','a reload in the middle of a turn does not go back to Pick a tile')
    # a side trip from the discard step comes back to the discard step
    tap(Bp,'[data-pd=x1]');tap(Bp,'[data-pd=wn]');ok(h2(Bp)=='The tile was named wrong' and 'tell the table' in Bp.inner_text('#play .opts') and 'You said' in Bp.inner_text('#play'),'in a party “Is it really dead?” leads to the wrong-name case '+h2(Bp));tap(Bp,'[data-pdb]');ok(h2(Bp)=='Is it really dead?','and back again '+h2(Bp));tap(Bp,'[data-pd=""]');ok(h2(Bp)=='Discard one tile','"No, I’m fine" goes back to the step you were on, not to Pick a tile '+h2(Bp))
    # a discard tapped too early, then "Go back one step for everyone": Ben has his turn back and is not told to pick again
    tap(Bp,'[data-pa=pass]');wait(A,lambda:h2(A)=='Pick a tile','Ann picks');A.click('.fix summary');tap(A,'[data-pa=back]')
    wait(Bp,lambda:h2(Bp)=='Discard one tile' and 'already picked' in Bp.inner_text('#play'),'going back lands on the discard step, not on Pick a tile')
    wait(A,lambda:h2(A)=='Ben’s turn','Ann waits again')
    tap(Bp,'[data-pa=pass]');wait(A,lambda:h2(A)=='Pick a tile','Ann picks again')
    # a wrong tile name and "Mahjong": every phone hears it, and the Score tab is set for it
    tap(A,'[data-pd=m2]');tap(A,'[data-pd=m3]');tap(A,'[data-pa=pass]');wait(Bp,lambda:h2(Bp)=='Pick a tile','Ben picks again')
    tap(Bp,'[data-pd=d1]');tap(Bp,'[data-pd=w0]');tap(Bp,'[data-pd=w1]');tap(Bp,'[data-pd=w3]');ok('named wrong' in Bp.inner_text('#play .opts'),'wrong name choice in a party');tap(Bp,'[data-pd=wn]');tap(Bp,'[data-pa=win]')
    for q in (A,Bp): wait(q,lambda:h2(q)=='The tile was named wrong','both phones hear about the wrong name')
    wait(Bp,lambda:'See who pays' in Bp.inner_text('#play'),'Ben sees the game over screen')
    ok('You pay Ben 4 times' in A.inner_text('#play') and 'Ann pays you 4 times' in Bp.inner_text('#play'),'who pays is spelled out '+A.inner_text('#play')[:400].replace('\n',' | ')+' ## '+Bp.inner_text('#play')[:400].replace('\n',' | '))
    tap(A,'[data-pa=pay]');A.wait_for_timeout(500);s=st(A);ok(s['how']=='m' and s['won']==1 and s['threw']==0 and s['val']==25,'Score tab set for a wrong name '+json.dumps({k:s.get(k) for k in('how','won','threw','val')}))
    ok('Filled in from Ben’s phone' in A.inner_text('#note'),'the points came from the winner’s phone')
    # round 13: with 2 players, tapping the wrong winner and then the right one before saving gave a false "not the same as what was saved" warning
    A.click('[data-k=won][data-v="0"]');A.wait_for_timeout(300);A.click('[data-k=won][data-v="1"]');A.wait_for_timeout(500)
    A.click('#addWin');A.wait_for_timeout(450);s=st(A);ok(len(s['log'])==1 and s['log'][0]['d'][:2]==[-100,100] and 'not the same as what was saved' not in A.inner_text('#note'),'a right save after a slip gets no false warning with 2 players '+str(s['log'])+A.inner_text('#note')[:120])
    A.click('#addWin');A.wait_for_timeout(200);ok(len(st(A)['log'])==1 and 'already on the scoreboard' in A.inner_text('#note'),'the same party game cannot be added twice '+A.inner_text('#note'))
    A.evaluate("location.hash='#play'");A.wait_for_timeout(450)
    # it doesn't win after all, with 2 players: that hand is dead, only one is left, so the game ends and says why
    tap(A,'[data-pa=nowin]');ok('Did Ben show any tiles?' in A.inner_text('#play') and A.locator('[data-pa=nowin]').count()==3,'a wrong win asks if the tiles were shown');tap(A,'[data-pa=nowin][data-v=x]');ok(h2(A)=='The tile was named wrong' and 'Did Ben show' not in A.inner_text('#play'),'never mind keeps the win')
    # the tiles stayed hidden: nothing happens, and play goes on from where it was
    tap(A,'[data-pa=nowin]');tap(A,'[data-pa=nowin][data-v=h]');wait(Bp,lambda:h2(Bp)=='Pick a tile' and 'out until' not in Bp.inner_text('#play'),'tiles stayed hidden: Ben has his turn back and nobody is out');wait(A,lambda:h2(A)=='Ben’s turn','and Ann waits again')
    tap(Bp,'[data-pd=d1]');tap(Bp,'[data-pd=w0]');tap(Bp,'[data-pd=w1]');tap(Bp,'[data-pa=win]');wait(A,lambda:'Ben won' in h2(A),'Ben says it again')
    tap(A,'[data-pa=nowin]');tap(A,'[data-pa=nowin][data-v=s]')
    for q in (A,Bp): wait(q,lambda:h2(q)=='Nobody wins this one' and 'Only one hand was still in the game' in q.inner_text('#play'),'2 players: a dead hand ends the game and says why')
    # the next game clears the tiles and marks in the hand finder, on whatever tab the phone is showing
    Bp.evaluate("k=>{const s=JSON.parse(localStorage[k]);s.rack=['D1','D1','D1'];s.up=[1,1,1];localStorage[k]=JSON.stringify(s)}",K);Bp.reload();wait(Bp,lambda:h2(Bp)=='Nobody wins this one','Ben is back');Bp.evaluate("location.hash='#hands'");Bp.wait_for_timeout(450)
    ok(Bp.locator('#mine button').count()==3,'Ben has tiles in the finder')
    tap(A,'[data-pa=next]');tap(A,'[data-pa=next]');wait(Bp,lambda:st(Bp)['rack']==[] and st(Bp)['up']==[] and Bp.locator('#mine button').count()==0,'the next game clears tiles and marks, and redraws the Hands tab');Bp.evaluate("location.hash='#play'")
    wait(Bp,lambda:h2(Bp)=='East moves','game 2 of the second party')
    # the host's phone dies: the seat can be taken back, and the party's end names the host
    A.context.close();Bp.wait_for_timeout(1500);n2=phone();n2.goto(U+'#join='+code2);n2.wait_for_selector('#pcode');n2.fill('#pnm','Ann2');tap(n2,'[data-pa=find]')
    wait(n2,lambda:n2.locator('[data-pa=sit][data-v="0"]').count()==1,'the host’s seat is offered when the host’s phone is away, even if it never said goodbye',100000)
    tap(n2,'[data-pa=sit][data-v="0"]');wait(n2,lambda:'You are' in n2.inner_text('.pty'),'and it can be taken back')
    n2.click('.fix summary');ok(n2.locator('[data-pa=end]').count()==1,'the new phone can end the party');tap(n2,'[data-pa=end]');tap(n2,'[data-pa=end]')
    wait(Bp,lambda:'The host ended the party' in Bp.inner_text('#play .note'),'the host is named, not East')
    # someone who opens an invite link has a table waiting: no “install this app” popup over the join screen (round 2)
    # ---- round 4 of the sweep: a party of 3 (Ann is East, then Ben, then Cy)
    A3=phone();tap(A3,'[data-pa=host]');A3.fill('#pnm','Ann');tap(A3,'[data-pa=make]');wait(A3,lambda:A3.locator('.code b').count(),'third party made');code3=A3.inner_text('.code b').strip();Q=[A3]
    for i,nm in ((1,'Ben'),(2,'Cy')):
        g=phone();g.goto(U+'#join='+code3);g.wait_for_selector('#pcode');g.fill('#pnm',nm);tap(g,'[data-pa=find]');wait(g,lambda:h2(g)=='Where are you sitting?','seat picker, third party');tap(g,f'[data-pa=sit][data-v="{i}"]');wait(g,lambda:h2(g)=='You’re in!',nm+' seated');Q.append(g)
    B3,C3=Q[1],Q[2]
    # round 5: tiles tried out in the waiting room are gone when the game starts
    B3.evaluate("([k])=>{const s=JSON.parse(localStorage[k]);s.rack=['F','F','N'];s.up=[];localStorage[k]=JSON.stringify(s)}",[K]);B3.reload();wait(B3,lambda:h2(B3)=='You’re in!' and st(B3).get('rack')==['F','F','N'],'Ben tries tiles in the waiting room',8000)
    tap(A3,'[data-pa=start]')
    for _ in range(16):
        A3.wait_for_timeout(250)
        if h2(A3)=='Discard one tile': break
        if A3.locator('#play > .opts [data-pa=go]').count(): tap(A3,'> .opts [data-pa=go]')
        else:
            t0=h2(A3)
            for q in Q: tap(q,'[data-pa=ready]')
            wait(A3,lambda:h2(A3)!=t0,'step moves on from '+t0)
    ok(h2(A3)=='Discard one tile','3 players reach the first turn '+h2(A3));ok(st(B3).get('rack')==[],'the waiting room tiles do not come into the game '+str(st(B3).get('rack')))
    ok(A3.locator('#play [data-pd=x1]').count()==1,'East can say their hand is dead before the first throw')
    # round 6: the table hears about a dead hand at “Yes, it’s dead”, not at the OK after it
    tap(A3,'[data-pd=x1]');tap(A3,'[data-pd=x2]');wait(B3,lambda:h2(B3)=='Pick a tile','East’s hand is dead as soon as East says so: Ben starts '+h2(B3));ok('out until the next game' in A3.inner_text('#play'),'and East still reads what to do')
    B3.wait_for_timeout(400);B3.evaluate("document.querySelector('#play .fix').open=true");tap(B3,'[data-pa=back]');wait(A3,lambda:h2(A3)=='Discard one tile','one step back for everyone: East is in again '+h2(A3))
    tap(A3,'.opts [data-pa=pass]');wait(B3,lambda:h2(B3)=='Pick a tile','Ben picks');wait(C3,lambda:C3.locator('#play [data-pd=d1]').count()==1,'Cy may call Ann’s tile')
    # round 6: Ben threw at the table without tapping. Ann, who threw the tile before, can still say Mahjong on Ben’s tile
    tap(A3,'[data-pd=d1]');ok('only for a tile that a player after you threw' in A3.inner_text('#play'),'the screen says what this is for');tap(A3,'[data-pd=w0]');tap(A3,'[data-pd=w1]');tap(A3,'[data-pa=win]');tap(A3,'[data-pa=win][data-v="1"]')
    wait(B3,lambda:'Mahjong' in h2(B3) and 'Ann' in B3.inner_text('#play'),'Ann’s Mahjong on the tile of a player after her reaches the table '+h2(B3));B3.wait_for_timeout(400);B3.evaluate("document.querySelector('#play .fix').open=true");tap(B3,'[data-pa=back]');wait(B3,lambda:h2(B3)=='Pick a tile','and one step back undoes it');wait(C3,lambda:C3.locator('#play [data-pd=d1]').count()==1,'Cy may call again')
    WIN3=['D5']*3+['B8']*3+['C1']*3+['r']*3+['E']*2
    # round 5: the finder can't send Ann back to say Mahjong on the tile she threw herself
    A3.evaluate("([k,r])=>{const s=JSON.parse(localStorage[k]);s.rack=r;s.up=[];s.tab='mine';localStorage[k]=JSON.stringify(s)}",[K,WIN3]);A3.reload();wait(A3,lambda:h2(A3)=='Ben’s turn','Ann is back after a reload',8000)
    A3.evaluate("()=>location.hash='#hands'");A3.wait_for_timeout(450);A3.locator('#hands [data-win]').first.click();wait(A3,lambda:'The last tile thrown was your own' in A3.inner_text('#play') and h2(A3)=='Ben’s turn','no Mahjong on your own thrown tile')
    # Ben picks: nobody can call the tile before. Ben steps back (a slip): they can again
    tap(B3,'[data-pd=m2]');wait(C3,lambda:C3.locator('#play [data-pd=d1]').count()==0,'after Ben picked, Cy is not offered the old tile')
    tap(B3,'[data-pdb]');wait(C3,lambda:C3.locator('#play [data-pd=d1]').count()==1,'Ben steps back to “Pick a tile”: the table hears the tile is not picked after all');wait(B3,lambda:h2(B3)=='Pick a tile' and 'You already picked' not in B3.inner_text('#play'),'and Ben is asked to pick, once: '+B3.inner_text('#play')[:200].replace('\n',' | '))
    tap(B3,'[data-pd=m2]');wait(C3,lambda:C3.locator('#play [data-pd=d1]').count()==0,'Ben picks again')
    # a late "Mahjong!" from the hand finder: Ben already picked, so Cy can't take the tile before, and hears it at once
    C3.evaluate("([k,r])=>{const s=JSON.parse(localStorage[k]);s.rack=r;s.up=[1,1,1];s.tab='mine';localStorage[k]=JSON.stringify(s)}",[K,['D5','D5','J']+WIN3[3:]]);C3.reload();wait(C3,lambda:h2(C3)=='Ben’s turn','Cy is back after a reload',8000)
    C3.evaluate("()=>location.hash='#hands'");C3.wait_for_timeout(450);ok(C3.locator('#hands [data-win]').count()>=1,'the finder offers Mahjong for 14 winning tiles');C3.locator('#hands [data-win]').first.click()
    wait(C3,lambda:'already picked a tile, so it is too late' in C3.inner_text('#play') and h2(C3)=='Ben’s turn','a late Mahjong from the finder is stopped before the check, with the reason')
    # a pick that is checked in the finder is told to the table too
    tap(B3,'[data-pd=m3]');tap(B3,'[data-pa=pass]');wait(C3,lambda:h2(C3)=='Pick a tile','Cy’s turn');wait(A3,lambda:A3.locator('#play [data-pd=d1]').count()==1,'Ann may call Ben’s tile')
    C3.evaluate("()=>location.hash='#hands'");C3.wait_for_timeout(450);C3.locator('#hands [data-win]').first.click();wait(C3,lambda:h2(C3)=='How did you get the last tile?','on your own turn the finder asks how the tile came')
    tap(C3,'[data-pd=w1]');wait(A3,lambda:A3.locator('#play [data-pd=d1]').count()==0,'“I picked it” after a finder check tells the table the tile is picked')
    # round 5: a finder left open on another phone can't start a Mahjong check after the game is won
    A3.evaluate("()=>location.hash='#hands'");A3.wait_for_timeout(450);ok(A3.locator('#hands [data-win]').count()==1,'Ann’s finder is open with a win button')
    tap(C3,'[data-pa=win]');wait(B3,lambda:'Mahjong' in h2(B3),'Cy wins');A3.wait_for_timeout(700)
    # round 14: the Hands tab is redrawn when the step changes, so the stale win button is gone. If one is still there, tapping it must say the game is won
    if A3.locator('#hands [data-win]').count()==0: ok(True,'a finder left open on another phone is redrawn when the game is won: no stale win button')
    else: A3.locator('#hands [data-win]').first.click();wait(A3,lambda:'already said “Mahjong”' in A3.inner_text('#play') and 'Mahjong' in h2(A3),'a win button left open after the game was won says so')
    A3.wait_for_timeout(400);A3.evaluate("()=>location.hash='#score'");wait(A3,lambda:st(A3).get('won')==2 and st(A3).get('pf'),'Ann’s Score tab is filled in with the win')
    # round 13: Cy's only Joker is in a face-up group, and another player may have swapped it away without Cy's phone hearing of it.
    # So the points come from Cy's phone but the Jokers answer does not: every scorekeeper answers it (it was filled in as "with Jokers", half the payment)
    A3.wait_for_timeout(500);s3=st(A3);ok(s3['val']==25 and s3['jok']=='u' and 'swapped away since' in A3.inner_text('#jokBox'),'a Joker that is only face up is not sent as “with Jokers” '+json.dumps({k:s3.get(k) for k in('val','jok','how','won')})+A3.inner_text('#note')[:160])
    # the next game starts while Ann's Score tab is open: nothing was "taken back"
    C3.wait_for_timeout(450);tap(B3,'[data-pa=next]');tap(B3,'[data-pa=next]');wait(B3,lambda:h2(B3)=='East moves','the next game starts')
    wait(A3,lambda:st(A3).get('pf')=='','the win is forgotten quietly');s3=st(A3);ok('taken back' not in A3.inner_text('#score') and s3['won']==-1 and s3['val']==0 and s3.get('pw') and s3['pw'][0]['k'].endswith(':1') and 'in game 1, and that game was not added' in A3.inner_text('#park') and 'Cy' not in A3.inner_text('#park') and A3.locator('#park [data-s=pwadd], #park [data-s=pwfill]').count()==0,'a new game does not say “That Mahjong was taken back”. A reminder names the game only, with nothing in it that can save, and nothing is chosen for the new game '+str(s3.get('pw')))
    A3.reload();A3.wait_for_timeout(1500);ok('taken back' not in A3.inner_text('#score') and 'in game 1, and that game was not added' in A3.inner_text('#park'),'also after a reload')
    # round 11: adding the older game by hand during the next game works with two taps and points at the reminder's OK. The very same game again is asked about as the same game
    pk=A3.inner_text('#park');ok('by hand at the top' in pk and 'Already added? Tap OK.' in pk,'mid game the reminder says to add it by hand '+pk[:80])
    def pick3():
        for sel in ('[data-k=val][data-v="25"]','[data-k=how][data-v="p"]','[data-k=jok][data-v="y"]','[data-k=won][data-v="2"]'): A3.click(sel);A3.wait_for_timeout(200)
        A3.wait_for_timeout(400);A3.click('#addWin');A3.wait_for_timeout(500)
    pick3();ok(len(st(A3)['log'])==0 and 'older game you forgot to add' in A3.inner_text('#note'),'a win typed in by hand in a party asks first '+A3.inner_text('#note')[:80])
    A3.click('#addWin');A3.wait_for_timeout(600);ok(len(st(A3)['log'])==1 and 'tap OK there' in A3.inner_text('#note') and len(st(A3)['pw'])==1,'the second tap saves it and says to tap OK on the reminder '+A3.inner_text('#note')[:120])
    pick3();ok(len(st(A3)['log'])==1 and 'This is the same as the last game on the scoreboard' in A3.inner_text('#note'),'typing the same game in again is asked about as the same game '+A3.inner_text('#note')[:80])
    A3.locator('[data-s=pwok]').click();A3.wait_for_timeout(300);s3=st(A3);ok(len(s3['log'])==1 and not s3.get('pw') and A3.locator('[data-s=pwok]').count()==0,'“OK, stop reminding me” only takes the reminder away: nothing is saved '+str(s3['log']))
    # round 11: a phone that had a Mahjong on its Score tab and was closed until the next game hears about it wherever it reopens (here: on the Play tab)
    A3.evaluate("()=>{const s=JSON.parse(localStorage.getItem('mahj-buddy-2')),c=s.pfg.split(':');s.pfg=c[0]+':1';s.pf=c[0]+':1:2';s.won=2;s.val=25;s.how='p';s.jok='y';s.log=[];localStorage.setItem('mahj-buddy-2',JSON.stringify(s));location.hash='#play';location.reload()}")
    A3.wait_for_timeout(2000);s3=st(A3);ok(A3.url.endswith('#play') and s3.get('pw') and s3['pw'][0]['k'].endswith(':1') and s3['won']==-1 and s3['val']==0 and s3['pf']=='','reopened on the Play tab in a later game: the reminder is kept and the old choices are emptied without opening Score '+json.dumps({k:s3.get(k) for k in('pw','won','val','pf','pfg')}))
    # round 13: a phone that leaves the party takes the table's last word with it. Cy's Score tab was opened while the table showed an ordinary win,
    # then the table said "the tile was named wrong" while Cy was on the Play tab, then Cy left: the Score tab kept the ordinary win (a wrong payment)
    fake="(w)=>{const m=JSON.parse(window.$last);m.r.sv++;m.r.step='won';m.r.win=w;window.$last=JSON.stringify(m);window.$on.call(window.$sock,{data:window.$last})}"
    C3.evaluate("()=>{location.hash='#play'}");C3.wait_for_timeout(400);C3.evaluate(fake,{'p':1,'how':'d','from':0,'v':25,'j':'y'});C3.wait_for_timeout(400)
    C3.evaluate("()=>{location.hash='#score'}");C3.wait_for_timeout(700);s=st(C3);ok(s['how']=='d' and s['won']==1 and s['threw']==0 and s['val']==25,'Cy’s Score tab shows the ordinary win '+json.dumps({k:s.get(k) for k in('how','won','threw','val')}))
    C3.evaluate("()=>{location.hash='#play'}");C3.wait_for_timeout(400);C3.evaluate(fake,{'p':1,'how':'m','from':0,'v':25,'j':'y','cv':1});C3.wait_for_timeout(400)
    ok(h2(C3)=='The tile was named wrong','the table now says the tile was named wrong '+h2(C3))
    C3.click('.fix summary');tap(C3,'[data-pa=leave]');tap(C3,'[data-pa=leave]');wait(C3,lambda:st(C3).get('party') is None,'Cy left the party')
    C3.wait_for_timeout(400);s=st(C3);ok(s['how']=='m' and s['won']==1 and s['threw']==0 and s['node']=='wn' and h2(C3)=='The tile was named wrong','a phone that leaves keeps “the tile was named wrong” on its Score and Play tabs '+json.dumps({k:s.get(k) for k in('how','won','threw','val','node')})+' '+h2(C3))
    # round 14: Ann SAVED the ordinary win, then the table said "named wrong", then Ann left: the warning used to be lost with the party and the old payments stayed
    A3.evaluate("()=>{location.hash='#play'}");A3.wait_for_timeout(400);A3.evaluate(fake,{'p':1,'how':'d','from':0,'v':25,'j':'y'});A3.wait_for_timeout(400)
    A3.evaluate("()=>{location.hash='#score'}");A3.wait_for_timeout(700);n0=len(st(A3)['log']);A3.click('#addWin');A3.wait_for_timeout(700);n1=len(st(A3)['log'])
    A3.evaluate("()=>{location.hash='#play'}");A3.wait_for_timeout(400);A3.evaluate(fake,{'p':1,'how':'m','from':0,'v':25,'j':'y','cv':1});A3.wait_for_timeout(400)
    ok(st(A3)['log'][-1].get('w')=='d','round 16: the saved game is marked in the saved data as soon as the table changes it, so a page closed when the next game starts still warns '+json.dumps(st(A3)['log'][-1]))
    # round 15: the table goes on to the next game before Ann acts: the warning stays with that saved game (it used to vanish, and the wrong payment stayed)
    A3.evaluate("()=>{const m=JSON.parse(window.$last);m.r.sv++;m.r.game++;m.r.step='play';m.r.win=null;window.$last=JSON.stringify(m);window.$on.call(window.$sock,{data:window.$last})}");A3.wait_for_timeout(500)
    A3.evaluate("()=>{location.hash='#score'}");A3.wait_for_timeout(500);rg=A3.inner_text('#note');ok('what the table ended with' in rg and 'Undo last game' in rg,'a saved game the table changed is still warned about after the next game starts '+rg[:160]);A3.evaluate("()=>{location.hash='#play'}");A3.wait_for_timeout(300)
    # round 16: the NEXT game's Mahjong is on the table before Ann fixes the older game. Three testers got the corrected older game filed as the table's game.
    # Now: adding the table's game first asks (the warning is not buried); after Undo, answers that differ from the table's win are the older game, corrected; then the table's win is filled in again
    A3.evaluate(fake,{'p':1,'how':'p','from':-1,'v':30,'j':'n'});A3.wait_for_timeout(500)
    A3.evaluate("()=>{location.hash='#score'}");A3.wait_for_timeout(700);s=st(A3);k0=s['log'][-1].get('k');nb=len(s['log']);w1=s['won'];A3.click('#addWin');A3.wait_for_timeout(500);q1=A3.inner_text('#note')
    ok(len(st(A3)['log'])==nb and 'has a warning' in q1,'adding the table’s game after a game with a warning asks first '+q1[:100])
    A3.click('#undo');A3.wait_for_timeout(600);q2=A3.inner_text('#note');s=st(A3);ok('choose that game’s answers at the top now' in q2 and s['pf'].startswith('u|'+k0) and len(s['log'])==nb-1 and s['won']==-1 and s['val']==0 and s['how']=='u','Undo of the older game empties the answers (they were the table’s game) and says what to choose '+q2[:160]+json.dumps([s['won'],s['val'],s['how']]))
    # round 17: "Put it back as it was" right after that Undo brings the table's answers back too, not an empty top
    A3.click('[data-s=putback]');A3.wait_for_timeout(600);s=st(A3);ok(len(s['log'])==nb and s['won']==w1 and s['val']==30 and not s['pf'].startswith('u|'),'Put it back after that Undo fills the table’s win in again '+json.dumps([len(s['log']),nb,s['won'],s['val'],s['pf']]))
    A3.click('#undo');A3.wait_for_timeout(600);s=st(A3);ok(len(s['log'])==nb-1 and s['won']==-1 and s['pf'].startswith('u|'+k0),'and Undo again is the same as the first time '+json.dumps([s['won'],s['pf']]))
    # the corrected older game (another winner than the table's win) keeps its own place
    A3.locator('#vals [data-v="30"]').click();A3.locator('#how [data-v=p]').click();A3.locator('#jok [data-v=n]').click();A3.locator('#won button').nth((w1+1)%3).click();A3.wait_for_timeout(300);A3.click('#addWin');A3.wait_for_timeout(700);s=st(A3);q3=A3.inner_text('#note')
    ok(len(s['log'])==nb and s['log'][-1].get('k')==k0 and 'w' not in s['log'][-1] and s['won']==w1 and s['val']==30 and 'filled in at the top again' in q3,'the corrected older game keeps its own game, and the table’s win is filled in again '+json.dumps([s['log'][-1].get('k'),k0,s['won'],s['val']])+q3[:120])
    A3.click('#addWin');A3.wait_for_timeout(700);s=st(A3);ok(len(s['log'])==nb+1 and s['log'][-1].get('k')!=k0 and s['log'][-1].get('k','').split(':')[0]==k0.split(':')[0],'then the table’s game is added as the table’s game '+json.dumps([e.get('k') for e in s['log'][-2:]])+A3.inner_text('#note')[:100])
    # round 17 (two testers, ordinary taps): the marked game is taken off while the NEXT game is still being played, and then someone wins that game.
    # The table's win takes the top (a note says the removed game is not back), and it is saved as the table's game, once
    A3.evaluate("()=>{location.hash='#play'}");A3.wait_for_timeout(300);A3.evaluate(fake,{'p':1,'how':'m','from':0,'v':30,'j':'n','cv':1});A3.wait_for_timeout(500)
    A3.evaluate("()=>{const m=JSON.parse(window.$last);m.r.sv++;m.r.game++;m.r.step='play';m.r.win=null;window.$last=JSON.stringify(m);window.$on.call(window.$sock,{data:window.$last})}");A3.wait_for_timeout(500)
    A3.evaluate("()=>{location.hash='#score'}");A3.wait_for_timeout(600);s=st(A3);m0=len(s['log']);ku=s['log'][-1].get('k');wd=s['log'][-1].get('w');A3.click('#undo');A3.wait_for_timeout(600);s=st(A3)
    ok(wd=='d' and len(s['log'])==m0-1 and s['pf'].startswith('u|'+ku),'a marked game undone during the next game: the top is that game’s from now '+json.dumps([wd,len(s['log']),m0,s['pf']]))
    A3.evaluate(fake,{'p':2,'how':'p','from':-1,'v':25,'j':'n'});A3.wait_for_timeout(800);s=st(A3);q=A3.inner_text('#note')
    ok(s['won']==2 and s['val']==25 and not s['pf'].startswith('u|') and 'has not been added again' in q,'then someone wins the next game: the table’s win takes the top and a note says the removed game is not back '+json.dumps([s['won'],s['val'],s['pf']])+q[:140])
    A3.click('#addWin');A3.wait_for_timeout(700);s=st(A3);kn=s['log'][-1].get('k') or ''
    ok(len(s['log'])==m0 and kn!=ku and kn.split(':')[-1]==str(int(ku.split(':')[1])+1),'it is saved as the table’s game, not as the game that was taken off '+json.dumps([kn,ku,len(s['log']),m0])+A3.inner_text('#note')[:100])
    A3.click('#addWin');A3.wait_for_timeout(600);ok(len(st(A3)['log'])==m0,'and one more tap does not add it twice '+A3.inner_text('#note')[:100])
    # the same story again for the new game, so the checks below have a marked game last and the table in the game after it
    A3.evaluate("()=>{location.hash='#play'}");A3.wait_for_timeout(400);A3.evaluate(fake,{'p':1,'how':'m','from':0,'v':30,'j':'n','cv':1});A3.wait_for_timeout(500)
    A3.evaluate("()=>{const m=JSON.parse(window.$last);m.r.sv++;m.r.game++;m.r.step='play';m.r.win=null;window.$last=JSON.stringify(m);window.$on.call(window.$sock,{data:window.$last})}");A3.wait_for_timeout(500)
    ok(st(A3)['log'][-1].get('w')=='d' and 'Score tab has a warning' in A3.inner_text('#play'),'the Play tab points to the warning during the next game too, not only when a game ends '+A3.inner_text('#play')[:80].replace('\n',' | '))
    A3.click('.fix summary');tap(A3,'[data-pa=leave]');tap(A3,'[data-pa=leave]');wait(A3,lambda:st(A3).get('party') is None,'Ann left the party')
    A3.wait_for_timeout(400);pl=A3.inner_text('#play');A3.evaluate("()=>{location.hash='#score'}");A3.wait_for_timeout(500);rs=A3.inner_text('#note')
    ok(n1==n0+1 and 'Score tab has a warning' in pl and 'Undo last game' in rs and 'what the table ended with' in rs,'a phone that saved a win the table then changed keeps the warning when it leaves '+str((n0,n1))+' '+pl[:120].replace('\n',' | ')+' // '+rs[:160])
    # round 15: the warning belongs to that saved game. A tab change or a reload does not lose it, and Undo takes it away with the game
    A3.evaluate("()=>{location.hash='#play'}");A3.wait_for_timeout(300);A3.evaluate("()=>{location.hash='#score'}");A3.wait_for_timeout(400);r1=A3.inner_text('#note');A3.reload();A3.wait_for_timeout(1200);r2=A3.inner_text('#note')
    ok('what the table ended with' in r1 and 'what the table ended with' in r2,'the kept warning is still there after a tab change and after a reload '+r1[:60]+' // '+r2[:60])
    A3.click('#undo');A3.wait_for_timeout(600);r3=A3.inner_text('#note');A3.evaluate("()=>{location.hash='#play'}");A3.wait_for_timeout(400);p3=A3.inner_text('#play')
    ok(len(st(A3)['log'])==n0+1 and 'what the table ended with' not in r3 and 'Score tab has a warning' not in p3,'and it is gone once that game is undone '+r3[:120]+' // '+p3[:80].replace('\n',' | '))
    # round 18 (three testers): no guessing which game an add is. The same player wins two games running the same way and the table has no points
    # for the second. The first game is undone to correct its points: the answers look like the table's win, so the app ASKS once, then files it as the game taken off
    NX="()=>{const m=JSON.parse(window.$last);m.r.sv++;m.r.game++;m.r.step='play';m.r.win=null;window.$last=JSON.stringify(m);window.$on.call(window.$sock,{data:window.$last})}"
    def pick(pg,w,v):
        pg.locator('#vals [data-v="%d"]'%v).click();pg.locator('#how [data-v=p]').click();pg.locator('#jok [data-v=n]').click();pg.locator('#won button').nth(w).click();pg.wait_for_timeout(250)
    def add(pg):
        n=len(st(pg)['log']);pg.click('#addWin');pg.wait_for_timeout(600);return len(st(pg)['log'])-n
    B3.evaluate("()=>{location.hash='#play'}");B3.wait_for_timeout(300);B3.evaluate(NX);B3.wait_for_timeout(400);B3.evaluate(fake,{'p':1,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(500);B3.evaluate("()=>{location.hash='#score'}");B3.wait_for_timeout(700)
    if not add(B3): add(B3)
    c0=len(st(B3)['log']);ka=st(B3)['log'][-1].get('k')
    B3.evaluate(NX);B3.wait_for_timeout(400);B3.evaluate(fake,{'p':1,'how':'p','from':-1,'v':0,'j':''});B3.wait_for_timeout(700);B3.click('#undo');B3.wait_for_timeout(600);s=st(B3)
    ok(len(s['log'])==c0-1 and s['pf'].startswith('u|'+ka) and s['won']==-1,'an older game undone with the next win waiting: the top is emptied for it '+json.dumps([s['pf'],s['won']]))
    pick(B3,1,30);d1=add(B3);q1=B3.inner_text('#note');d2=add(B3);s=st(B3);q2=B3.inner_text('#note')
    ok(d1==0 and 'same winner' in q1 and 'See who pays' in q1 and d2==1 and s['log'][-1].get('k')==ka and s['log'][-1]['d'][1]>0 and 'filled in at the top again' in q2 and s['won']==1,'answers that look like the table’s win are asked about once, then saved as the game that was taken off '+json.dumps([d1,d2,s['log'][-1].get('k'),ka,s['won']])+q1[:90]+' // '+q2[:90])
    pick(B3,1,25)
    if not add(B3): add(B3)
    s=st(B3);kb=s['log'][-1].get('k');ok(len(s['log'])==c0+1 and kb!=ka and [e.get('k') for e in s['log'][-2:]]==[ka,kb],'then the table’s game is added as the table’s game: both games are on the scoreboard '+json.dumps([e.get('k') for e in s['log'][-2:]])+B3.inner_text('#note')[:90])
    # two games are taken off to mend the older one while the next win waits: the other one stays in the Removed box and goes back after it
    B3.evaluate(NX);B3.wait_for_timeout(400);B3.evaluate(fake,{'p':2,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(700);B3.click('#undo');B3.wait_for_timeout(500);B3.click('#undo');B3.wait_for_timeout(600);s=st(B3)
    ok(len(s['log'])==c0-1 and s['pf'].startswith('u|'+ka),'two Undos: the top belongs to the older of the two games '+s['pf'])
    pick(B3,1,30);d1=add(B3);s=st(B3);q1=B3.inner_text('#note')
    ok(d1==1 and s['log'][-1].get('k')==ka and s['pf'].startswith('u|'+kb) and 'still off the scoreboard' in q1 and B3.locator('[data-s=putback]').count()==1,'the mended game goes back in its own place and the other removed game is still offered '+json.dumps([d1,s['log'][-1].get('k'),s['pf']])+q1[:120])
    B3.click('[data-s=putback]');B3.wait_for_timeout(700);s=st(B3)
    ok([e.get('k') for e in s['log'][-2:]]==[ka,kb] and not s['pf'].startswith('u|') and s['won']==2 and s['val']==25,'Put it back brings the second game back after it, and then the table’s win is filled in '+json.dumps([[e.get('k') for e in s['log'][-2:]],s['pf'],s['won'],s['val']]))
    if not add(B3): add(B3)
    s=st(B3);kc=s['log'][-1].get('k');ok(len(s['log'])==c0+2 and s['log'][-1].get('k') not in (ka,kb),'and the table’s game is added last '+json.dumps([e.get('k') for e in s['log'][-3:]]))
    B3.evaluate(NX);B3.wait_for_timeout(400)
    # round 19 (four testers): a saved game the table then CANCELLED is taken off with Undo during the next game. It is not a game to add again:
    # no marker for it, and the reminder list never asks for it back
    TB="()=>{const m=JSON.parse(window.$last);m.r.sv++;m.r.step='play';m.r.win=null;window.$last=JSON.stringify(m);window.$on.call(window.$sock,{data:window.$last})}"
    B3.evaluate(fake,{'p':0,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(700)
    if not add(B3): add(B3)
    s=st(B3);kd=s['log'][-1].get('k');c1=len(s['log']);B3.evaluate(TB);B3.wait_for_timeout(600);wb=st(B3)['log'][-1].get('w')
    # round 19 (game 4): the same player then says Mahjong again the same way and the table has no points: the warning stays (it is another win)
    B3.evaluate(fake,{'p':0,'how':'p','from':-1,'v':0,'j':''});B3.wait_for_timeout(700);ok(st(B3)['log'][-1].get('w')=='r' and 'said “Mahjong” again' in B3.inner_text('#note') and len(st(B3)['log'])==c1,'a Mahjong taken back and said again the same way keeps its warning '+json.dumps(st(B3)['log'][-1].get('w'))+B3.inner_text('#note')[:110])
    B3.evaluate(TB);B3.wait_for_timeout(600);B3.evaluate(NX);B3.wait_for_timeout(500);B3.click('#undo');B3.wait_for_timeout(600);s=st(B3)
    ok(wb=='b' and len(s['log'])==c1-1 and not s['pf'].startswith('u|'),'a cancelled game taken off with Undo gets no marker '+json.dumps([wb,c1,len(s['log']),s['pf']]))
    B3.evaluate(fake,{'p':2,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(700);s=st(B3)
    ok(kd not in json.dumps(s.get('pw')) and 'in game' not in B3.inner_text('#note') and s['won']==2,'and nothing asks for the cancelled game back when the next game is won '+json.dumps(s.get('pw'))+B3.inner_text('#note')[:90])
    if not add(B3): add(B3)
    s=st(B3);ke=s['log'][-1].get('k');c2=len(s['log']);B3.evaluate(NX);B3.wait_for_timeout(500)
    # round 19 (five testers): two games taken off and the table moves on. BOTH are on the saved reminder list (the first from the moment of the second Undo, so a reload can't lose it)
    # (game 4) answers picked before a mid-game Undo may be for yet another game: the Undo empties them and says so
    pick(B3,0,40);B3.click('#undo');B3.wait_for_timeout(500);e1=st(B3);n1=B3.inner_text('#note');ok(e1['won']==-1 and e1['val']==0 and e1['pf'].startswith('u|'+ke) and 'were emptied' in n1,'a mid-game Undo of an older game empties what was picked before it '+json.dumps([e1['won'],e1['val'],e1['pf']])+n1[:100])
    B3.click('#undo');B3.wait_for_timeout(600);s=st(B3)
    ok(len(s['log'])==c2-2 and s['pf'].startswith('u|'+kc) and ke in json.dumps(s.get('pw')) and 'Someone said' not in B3.inner_text('#park'),'two Undos: the game taken off first is on the saved reminder list at once, but not asked for on screen while the top belongs to the other one '+json.dumps([c2,len(s['log']),s['pf'],s.get('pw')])+B3.inner_text('#park')[:80])
    B3.evaluate(fake,{'p':1,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(700);s=st(B3);pw=json.dumps(s.get('pw'))
    ok(B3.locator('[data-s=pwok][data-w]').count()==2,'a reminder that names two games has one OK button for each game '+str(B3.locator('[data-s=pwok]').count()))
    ok(kc in pw and ke in pw and not s['pf'].startswith('u|') and 'those games were' in B3.inner_text('#park'),'the table moves on: both removed games are on the reminder list and on screen, not only the older one '+pw+B3.inner_text('#park')[:120])
    B3.click('[data-s=putback]');B3.wait_for_timeout(600);B3.click('[data-s=putback]');B3.wait_for_timeout(700);s=st(B3);pw=json.dumps(s.get('pw'))
    ok(len(s['log'])==c2 and [e.get('k') for e in s['log'][-2:]]==[kc,ke] and kc not in pw and ke not in pw,'Put it back twice brings both back and takes them off the reminder list '+json.dumps([[e.get('k') for e in s['log'][-2:]],kc,ke])+pw)
    if not add(B3): add(B3)
    ok(len(st(B3)['log'])==c2+1,'and the table’s game is added after them '+str((c2,len(st(B3)['log'])))+B3.inner_text('#note')[:90]);B3.evaluate(NX);B3.wait_for_timeout(400)
    # round 20 (rules tester): "Nobody won" was saved here, then the table went back and somebody won that game (mark 'd'). Taken off while the NEXT win waits,
    # it is a game to add again (the table ended it with a win): the marker is set, so the mended game is not filed as the table's game
    O1="()=>{const m=JSON.parse(window.$last);m.r.sv++;m.r.step='o1';m.r.win=null;window.$last=JSON.stringify(m);window.$on.call(window.$sock,{data:window.$last})}"
    B3.evaluate(O1);B3.wait_for_timeout(600);c3=len(st(B3)['log']);B3.click('[data-s=draw]');B3.wait_for_timeout(600)
    if len(st(B3)['log'])==c3: B3.click('[data-s=draw]');B3.wait_for_timeout(600)
    s=st(B3);kn=s['log'][-1].get('k');c3=len(s['log']);B3.evaluate(fake,{'p':2,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(600);wd=st(B3)['log'][-1].get('w')
    B3.evaluate(NX);B3.wait_for_timeout(400);B3.evaluate(fake,{'p':1,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(700);B3.click('#undo');B3.wait_for_timeout(600);s=st(B3)
    ok(wd=='d' and len(s['log'])==c3-1 and s['pf'].startswith('u|'+str(kn)) and s['won']==-1,'a saved “nobody won” that the table ended with a win is a game to add again after Undo '+json.dumps([wd,kn,c3,len(s['log']),s['pf'],s['won']])+B3.inner_text('#note')[:100])
    B3.click('[data-s=putback]');B3.wait_for_timeout(700)
    if not add(B3): add(B3)
    B3.evaluate(NX);B3.wait_for_timeout(400)
    # round 20 (hand finder tester): game X was saved as "Nobody won", game Y is a win. Two Undos during the next game to change X: what is added next
    # belongs to the game on top of the Removed box (X), and Y stays in the box. (1.13.12 filed it as Y and dropped Y's win)
    B3.evaluate(O1);B3.wait_for_timeout(600);c4=len(st(B3)['log']);B3.click('[data-s=draw]');B3.wait_for_timeout(600)
    if len(st(B3)['log'])==c4: B3.click('[data-s=draw]');B3.wait_for_timeout(600)
    kx=st(B3)['log'][-1].get('k');B3.evaluate(NX);B3.wait_for_timeout(400);B3.evaluate(fake,{'p':0,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(700)
    if not add(B3): add(B3)
    s=st(B3);ky=s['log'][-1].get('k');c4=len(s['log']);B3.evaluate(NX);B3.wait_for_timeout(400);B3.click('#undo');B3.wait_for_timeout(500);B3.click('#undo');B3.wait_for_timeout(600);s=st(B3);n2=B3.inner_text('#note')
    ok(kx!=ky and len(s['log'])==c4-2 and s['pf'].startswith('u|'+str(kx)) and 'takes that game' in n2,'two Undos down to a “nobody won” game: the top belongs to that game '+json.dumps([kx,ky,s['pf']])+n2[:100])
    pick(B3,1,30);d1=add(B3);s=st(B3)
    ok(d1==1 and s['log'][-1].get('k')==kx and s['pf'].startswith('u|'+str(ky)) and B3.locator('[data-s=putback]').count()==1,'the changed game is saved in its own place and the other removed game is still offered '+json.dumps([d1,s['log'][-1].get('k'),s['pf']])+B3.inner_text('#note')[:100])
    B3.click('[data-s=putback]');B3.wait_for_timeout(700);s=st(B3);ok([e.get('k') for e in s['log'][-2:]]==[kx,ky] and len(s['log'])==c4,'and Put it back brings the other game back after it '+json.dumps([e.get('k') for e in s['log'][-2:]]))
    # round 21 (rules tester): game C was saved, then cancelled at the table (mark b). Game W is added, the next game starts. Undo takes W off, and the
    # warning on C says to Undo it too. W typed again is W (its own key), not C, and W is not offered a second time. (1.13.13 filed it as C and offered W again)
    B3.evaluate(fake,{'p':0,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(700)
    if not add(B3): add(B3)
    kc=st(B3)['log'][-1].get('k');B3.evaluate(TB);B3.wait_for_timeout(600);wc=st(B3)['log'][-1].get('w');B3.evaluate(NX);B3.wait_for_timeout(500)
    B3.evaluate(fake,{'p':1,'how':'p','from':-1,'v':30,'j':'n'});B3.wait_for_timeout(700)
    if not add(B3): add(B3)
    s=st(B3);kw=s['log'][-1].get('k');c7=len(s['log']);B3.evaluate(NX);B3.wait_for_timeout(500);B3.click('#undo');B3.wait_for_timeout(600);B3.click('#undo');B3.wait_for_timeout(600);s=st(B3)
    ok(wc=='b' and kc and kw and kc!=kw and len(s['log'])==c7-2 and s['pf'].startswith('u|'+str(kw)+'|'),'second Undo over a cancelled game: the turn at the top stays with the game taken off first '+json.dumps([wc,kc,kw,c7,len(s['log']),s['pf']]))
    pick(B3,1,35)
    if not add(B3): add(B3)
    s=st(B3);ok(len(s['log'])==c7-1 and s['log'][-1].get('k')==kw and kw not in json.dumps(s.get('pw')) and not s['pf'].startswith('u|'),'the game typed again keeps its own place, and nothing asks for it a second time '+json.dumps([s['log'][-1].get('k'),s['pf'],s.get('pw')]))
    B3.evaluate(NX);B3.wait_for_timeout(500)
    # round 21 (robustness tester): game H was added BY HAND (no party key), then game Z was saved at the table. Two Undos during the next game to change H:
    # what is added next is H again (no key), Z stays in the Removed box, and Put it back brings Z back once. (1.13.13 filed H as Z and offered the old H again)
    pick(B3,2,35)
    if not add(B3): add(B3)
    hk=st(B3)['log'][-1].get('k');B3.evaluate(fake,{'p':0,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(700)
    if not add(B3): add(B3)
    s=st(B3);kz=s['log'][-1].get('k');c5=len(s['log']);B3.evaluate(NX);B3.wait_for_timeout(400);B3.click('#undo');B3.wait_for_timeout(500);B3.click('#undo');B3.wait_for_timeout(600);pick(B3,2,40)
    if not add(B3): add(B3)
    s=st(B3);ok(hk is None and kz and len(s['log'])==c5-1 and s['log'][-1].get('k') is None and s['log'][-1]['d'][2]>0 and s['pf'].startswith('u|'+str(kz)) and B3.locator('[data-s=putback]').count()==1,'two Undos down to a game added by hand: the mended game is that hand game, and the table’s game is still in the Removed box '+json.dumps([hk,kz,c5,len(s['log']),s['log'][-1].get('k'),s['pf']])+B3.inner_text('#note')[:100])
    B3.click('[data-s=putback]');B3.wait_for_timeout(700);s=st(B3);ok(len(s['log'])==c5 and [e.get('k') for e in s['log'][-2:]]==[None,kz] and B3.locator('[data-s=putback]').count()==0,'Put it back brings the table’s game back once, and nothing is left to put back twice '+json.dumps([e.get('k') for e in s['log'][-2:]]))
    # round 16: the party ends on a game this phone already SAVED (two phones named different Easts when one had skipped an earlier game).
    # The Play tab goes on to "East moves", the same as alone after a save, and the counter is never behind the scoreboard, so both tabs name the next East
    B3.evaluate("()=>{location.hash='#play'}");B3.wait_for_timeout(300);B3.evaluate(fake,{'p':1,'how':'p','from':-1,'v':25,'j':'n'});B3.wait_for_timeout(500);B3.evaluate("()=>{location.hash='#score'}");B3.wait_for_timeout(700);b0=len(st(B3)['log']);B3.click('#addWin');B3.wait_for_timeout(600)
    if len(st(B3)['log'])==b0: B3.click('#addWin');B3.wait_for_timeout(600)
    ea=B3.evaluate("()=>JSON.parse(window.$last).r.east");B3.evaluate("()=>{const m=JSON.parse(window.$last);m.r.sv++;m.r.step='over';window.$on.call(window.$sock,{data:JSON.stringify(m)})}");B3.wait_for_timeout(800);s=st(B3);B3.evaluate("()=>{location.hash='#play'}");B3.wait_for_timeout(400)
    ok(len(s['log'])==b0+1 and s.get('party') is None and s['node']=='n1' and s['gm']>=len(s['log']) and s['gm']%3==(ea+1)%3 and h2(B3)=='East moves','a party that ends on a saved game leaves the Play tab on “East moves” with the next East on both tabs '+json.dumps({k:s.get(k) for k in('node','gm','np')})+str((b0,len(s['log']),ea))+' '+h2(B3)+' // '+B3.inner_text('#note')[:100])
    for q in Q: q.context.close()
    # round 19 (game 5): someone left for good and the table plays on with fewer players. A phone whose scoreboard was started for the bigger table
    # leaves too: the smaller table's win is NOT left filled in at the top (the seats are not the same people), so one tap can't add it
    X4=phone();tap(X4,'[data-pa=host]');X4.fill('#pnm','Ida');tap(X4,'[data-pa=make]');wait(X4,lambda:X4.locator('.code b').count(),'fourth party made');code4=X4.inner_text('.code b').strip();W=[X4]
    for i,nm in ((1,'Jo'),(2,'Kit')):
        g=phone();g.goto(U+'#join='+code4);g.wait_for_selector('#pcode');g.fill('#pnm',nm);tap(g,'[data-pa=find]');wait(g,lambda:h2(g)=='Where are you sitting?','seat picker, fourth party');tap(g,f'[data-pa=sit][data-v="{i}"]');wait(g,lambda:h2(g)=='You’re in!',nm+' seated');W.append(g)
    Y4=W[1];tap(X4,'[data-pa=start]');wait(Y4,lambda:h2(Y4)!='You’re in!','the fourth party starts');Y4.wait_for_timeout(600)
    Y4.evaluate(fake,{'p':0,'how':'p','from':-1,'v':25,'j':'n'});Y4.wait_for_timeout(500);Y4.evaluate("()=>{location.hash='#score'}");Y4.wait_for_timeout(700)
    if not add(Y4): add(Y4)
    y0=st(Y4);Y4.evaluate("(w)=>{const m=JSON.parse(window.$last);m.r.sv++;m.r.game++;m.r.n=2;m.r.step='won';m.r.win=w;window.$last=JSON.stringify(m);window.$on.call(window.$sock,{data:window.$last})}",{'p':1,'how':'p','from':-1,'v':30,'j':'n'});Y4.wait_for_timeout(700)
    Y4.evaluate("()=>{location.hash='#play'}");Y4.wait_for_timeout(400);Y4.click('.fix summary');tap(Y4,'[data-pa=leave]');tap(Y4,'[data-pa=leave]');wait(Y4,lambda:st(Y4).get('party') is None,'Jo left the smaller table')
    Y4.evaluate("()=>{location.hash='#score'}");Y4.wait_for_timeout(600);y1=st(Y4);Y4.click('#addWin');Y4.wait_for_timeout(600);y2=st(Y4)
    ok(len(y0['log'])==1 and y0.get('sn')==3 and y1['won']==-1 and y1['val']==0 and len(y2['log'])==1,'a smaller table’s win is not left at the top of a bigger scoreboard when the phone leaves '+json.dumps([len(y0['log']),y0.get('sn'),y1['won'],y1['val'],len(y2['log'])])+Y4.inner_text('#note')[:100])
    for q in W: q.context.close()
    cx=b.new_context(viewport={'width':390,'height':844},has_touch=True,service_workers='block');j=cx.new_page();j.goto(U+'#join=ABCD');j.wait_for_timeout(1500)
    ok(j.inner_text('#play h2').strip()=='Join a party' and j.input_value('#pcode')=='ABCD' and (j.locator('#inst').count()==0 or j.locator('#inst').is_hidden()) and 'already filled in' in j.inner_text('#play'),'an invite link opens the join screen with no popup over it')
    ok(not err,'no errors '+str(err[:3]))
    b.close()
finally:
    srv.terminate()
print('party checks',len(R),'failed',R.count(False))
sys.exit(1 if False in R else 0)
