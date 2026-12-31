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
    ok('Bea called Al’s tile' in P[1].inner_text('#play') and 'throws one away' in E.inner_text('#play'),'everyone hears about the call')
    ok(P[3].locator('.chip.me').inner_text().find('Your turn')>=0,'your own seat says your turn')
    tap(P[3],'[data-pd=m3]');tap(P[3],'[data-pa=pass]')
    wait(E,lambda:h2(E)=='Pick a tile','after North, East goes, and West missed a turn')
    ok('I want the tile just thrown' in E.inner_text('#play .opts'),'the next player can still call the tile just thrown')
    # a dead hand is skipped
    tap(P[2],'[data-pd=x1]');tap(P[2],'[data-pd=x2]');tap(P[2],'[data-pa=dead]')
    wait(P[2],lambda:'You’re out until the next game' in P[2].inner_text('#play'),'dead hand screen')
    tap(E,'[data-pd=m2]');tap(E,'[data-pd=m3]');tap(E,'[data-pa=pass]');wait(P[1],lambda:h2(P[1])=='Pick a tile','South next')
    tap(P[1],'[data-pd=m2]');tap(P[1],'[data-pd=m3]');tap(P[1],'[data-pa=pass]');wait(P[3],lambda:h2(P[3])=='Pick a tile','dead West skipped')
    # North wins on East's... no: Cy is out, so Bea wins on a discard from Al
    tap(P[3],'[data-pa=pass]') if False else None
    tap(E,'[data-pd=d1]');tap(E,'[data-pd=w0]');tap(E,'[data-pd=w1]');tap(E,'[data-pa=win]')
    wait(E,lambda:h2(E)=='Who threw the winning tile?','winner says who threw it')
    ok(E.locator('#play .opts .go').inner_text().startswith('Al'),'last discarder suggested first');tap(E,'[data-pa=win][data-v="1"]')
    for g in P: wait(g,lambda:h2(g).startswith('Mahjong!'),'everyone sees the win')
    ok(h2(E)=='Mahjong! You won' and h2(P[1])=='Mahjong! Mom won','win heading');ok('Al threw the winning tile' in P[2].inner_text('#play'),'who threw')
    # an undo for everyone, then win again
    P[2].click('.fix summary');tap(P[2],'[data-pa=back]');wait(E,lambda:h2(E)=='Bea’s turn','back undoes the win')
    tap(E,'[data-pd=d1]');tap(E,'[data-pd=w0]');tap(E,'[data-pd=w1]');tap(E,'[data-pa=win]');tap(E,'[data-pa=win][data-v="1"]')
    wait(P[1],lambda:h2(P[1])=='Mahjong! Mom won','won again')
    tap(P[1],'[data-pa=pay]');P[1].wait_for_timeout(300)
    s=st(P[1]);ok(P[1].url.endswith('#score') and s['won']==0 and s['threw']==1 and s['how']=='d' and s['names'][:4]==names and s['np']==4,'Score tab filled in '+json.dumps({k:s.get(k) for k in('won','threw','how','names','np')}))
    P[1].goto(U+'#play');P[1].wait_for_timeout(300)
    # the next game: East moves to the right
    tap(P[3],'[data-pa=next]')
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
    tap(n,'[data-pa=sit]');wait(n,lambda:h2(n)=='Break the wall' and 'You are' in n.inner_text('.pty'),'took the seat back');P[3]=n
    # the host ends it, and everyone carries on alone at the same step
    E.click('.fix summary');tap(E,'[data-pa=end]');ok('Tap again' in E.inner_text('#play'),'end asks twice');tap(E,'[data-pa=end]')
    for g in P: wait(g,lambda:'party' in g.inner_text('#play .note').lower() and h2(g)=='Break the wall','ended, kept playing alone')
    ok(all(st(g).get('party') is None and st(g)['node']=='s4' for g in P),'saved as playing alone')
    ok(not err,'no errors '+str(err[:3]))
    b.close()
finally:
    srv.terminate()
print('party checks',len(R),'failed',R.count(False))
sys.exit(1 if False in R else 0)
