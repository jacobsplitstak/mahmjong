# Random real-button taps on the Play tab, the Score tab and the hand finder, playing alone.
# Every Score answer is stamped with the game it was picked in (set-up steps count as the game before). After every tap these must hold:
#  1. an answer picked in one game is never still lit in a later game
#  2. every saved game's payments add up to 0
#  3. the note "The last game was not added to the score" is never up when that game is on the scoreboard
#  4. "East moves" (the first step of a new game) is reached with nothing chosen, and so is Back out of a Mahjong screen
#  5. one tap saves at most one game, and a tap on the Play tab never changes the scoreboard
# (First written by the round 11 steps tester, after leftovers were found in rounds 9, 10 and 11.)
# Usage: python tests/leftover_fuzz.py [webkit] [runs] [taps]
import json,random,sys,pathlib,collections
from playwright.sync_api import sync_playwright
K='mahj-buddy-2';U='http://mahm.test/'
H=(pathlib.Path(__file__).resolve().parent.parent/'dist'/'index.html').read_text(encoding='utf-8')
assert H.count("let navT=-1e9;")==1,'the hook point moved'
H=H.replace("let navT=-1e9;","window.$E=c=>eval(c);let navT=-1e9;",1)   # test only: lets the test read the app's state
eng='webkit' if 'webkit' in sys.argv else 'chromium';nums=[int(a) for a in sys.argv[1:] if a.isdigit()]
RUNS=nums[0] if nums else 8;TAPS=nums[1] if len(nums)>1 else 140
SU={'n1','n2','z1','z2','s1','s2','s3','s4','s5','s6','s7','c1','c2','c3','c4','c5','c6','c7','c8','cs','e','c0','n0','t0','start'}
seen=collections.Counter();ex={};taps=0
# taps without the double-tap guards: reset them, then a real DOM click
JS="""sel=>{window.$E('last=-1e9;navT=-1e9;drawAt=-1e9;armAt=-1e9');return [...document.querySelectorAll(sel)].filter(x=>!x.disabled&&x.offsetParent).map(x=>x.outerHTML.slice(0,160))}"""
ST="()=>window.$E('({node:S.node,gid:gid(),val:S.val,how:S.how,jok:S.jok,won:S.won,threw:S.threw,log:S.log,pcm:pc.msg||\"\",hist:S.hist})')"
SEL={'play':'#play .opts button:not([data-n^="#"]),#play .opts button[data-n="#score"],#play [data-back]',
     'score':'#vals button,#how button,#jok button,#won button,#threw button,#addWin,#addWin,#addWin,[data-s=draw],#undo,[data-s=putback]',
     'hands':'#hands [data-pay],#hands [data-win]'}
with sync_playwright() as pw:
    b=getattr(pw,eng).launch();cx=b.new_context(viewport={'width':390,'height':844},has_touch=True,service_workers='block');g=cx.new_page()
    err=[];g.on('pageerror',lambda e:err.append(str(e)))
    g.route('**/*',lambda r:r.fulfill(body=H,content_type='text/html; charset=utf-8') if r.request.resource_type=='document' else r.abort())
    for run in range(RUNS):
        rnd=random.Random(7000+run)
        g.goto(U+'#play');g.evaluate("k=>localStorage.removeItem(k)",K);g.goto('about:blank');g.goto(U+'#play');g.wait_for_timeout(200)
        if g.locator('#instOk').count() and g.locator('#instOk').is_visible(): g.locator('#instOk').click()
        if rnd.random()<.6:   # a winning hand in the finder, so "See who pays" and "Mahjong" there get tapped too
            g.evaluate("i=>{window.$i=i;window.$E('(()=>{const h=HANDS[window.$i];S.rack=list(h.ex).map(k=>/^F/.test(k)?\"F\":k).slice(0,14);S.up=S.rack.map(()=>0);save();show()})()')}",rnd.randrange(10))
        stamp={};path=[];prev=g.evaluate(ST)
        for i in range(TAPS):
            tab=rnd.choices(['play','score','hands'],[6,4,.6])[0];sel=SEL[tab]
            if rnd.random()<.03: sel='#play [data-so]';tab='play'
            g.evaluate("t=>{location.hash='#'+t}",tab);g.wait_for_timeout(15)
            o=g.evaluate(JS,sel)
            if not o: continue
            go=[q for q,x in enumerate(o) if 'class="go"' in x];bk=[q for q,x in enumerate(o) if 'data-back' in x]
            j=rnd.choice(go) if go and tab=='play' and rnd.random()<.55 else rnd.randrange(len(o))
            if j in bk and rnd.random()<.5: j=rnd.randrange(len(o))
            g.evaluate("([sel,j])=>{[...document.querySelectorAll(sel)].filter(x=>!x.disabled&&x.offsetParent)[j].click()}",[sel,j]);g.wait_for_timeout(15)
            lab=o[j];s=g.evaluate(ST);path.append((tab,s['node'],lab[-50:]));taps+=1
            eff=s['gid']-(1 if s['node'] in SU and 'n1' in s['hist']+[s['node']] else 0)
            def bad(t):
                seen[t]+=1
                if t not in ex or len(path)<len(ex[t]): ex[t]=list(path)
            for f,z in (('val',0),('how','u'),('jok','u'),('won',-1),('threw',-1)):
                if s[f]==z: stamp.pop(f,None)
                elif s[f]!=prev[f] or ('data-k="%s"'%f) in lab or f not in stamp: stamp[f]=eff
                elif eff>stamp[f]: bad('an answer ('+f+') picked in one game is still lit in a later game')
            if any(sum(e['d']) for e in s['log']): bad('payments do not add up to 0')
            if 'was not added to the score' in s['pcm'] and any(e.get('g')==s['gid']-1 for e in s['log']): bad('the note says the last game was not added, but it is on the scoreboard')
            if 'was not added to the score' in s['pcm'] and 'was not added to the score' not in prev['pcm'] and prev['node']=='o1' and tab=='play': bad('the "not added" note came up after a game nobody won')
            if s['node']=='o1' and prev['node']!='o1' and 'data-back' not in lab and tab=='play' and (s['val'] or s['how']!='u' or s['jok']!='u' or s['won']>=0): bad('a game nobody won began with an answer still chosen')
            if s['node']=='n1' and prev['node']!='n1' and 'data-back' not in lab and tab=='play' and (s['val'] or s['how']!='u' or s['jok']!='u' or s['won']>=0 or s['threw']>=0): bad('a new game started with an answer already chosen')
            if 'data-back' in lab and prev['node'] in('w2','wn') and s['node']!='wn' and (s['val'] or s['how']!='u' or s['jok']!='u' or s['won']>=0): bad('Back out of a Mahjong screen left an answer chosen')
            if len(s['log'])-len(prev['log'])>1: bad('one tap saved two games')
            if tab=='play' and len(s['log'])!=len(prev['log']): bad('a tap on the Play tab changed the scoreboard')
            prev=s
    for t,c in seen.most_common():
        print('BAD',t,'x',c,'| shortest route',len(ex[t]));[print('    ',q) for q in ex[t][-10:]]
    if err: print('page errors',err[:3])
    n=sum(seen.values())+len(err)
    print('leftover fuzz:',eng,'runs',RUNS,'taps',taps,'bad',n);b.close();sys.exit(1 if n else 0)
