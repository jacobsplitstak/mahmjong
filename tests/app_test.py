"""End-to-end test of dist/index.html. About 1170 checks, takes a few minutes.
Setup:  pip install playwright   then   python -m playwright install chromium webkit
Run:    python tests/app_test.py            (Chromium, the engine in Chrome on Android)
        python tests/app_test.py webkit     (WebKit, the engine in Safari on iPhone)
"""
import json,random,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
ENGINE=sys.argv[1] if len(sys.argv)>1 else 'chromium'
from playwright.sync_api import sync_playwright
U=(HERE.parent/'dist'/'index.html').as_uri();K='mahj-buddy-2'
R=[];
def ok(c,m):
    R.append(bool(c)); 
    if not c: print('FAIL',m)
with sync_playwright() as p:
    b=getattr(p,ENGINE).launch();cx=b.new_context(viewport={'width':390,'height':844},has_touch=True);g=cx.new_page();err=[]
    g.on('pageerror',lambda e:err.append(str(e)));g.on('console',lambda m:m.type in('error','warning') and 'cannot be parsed, or is out of range' not in m.text and err.append(m.text));req=[];g.on('request',lambda r:req.append(r.url) if r.url.startswith('http') else None)
    st=lambda:json.loads(g.evaluate(f"localStorage['{K}']||'null'") or 'null')
    def setst(o,h='#play'):
        # test data is this version's data (it has g0), with the Jokers question answered unless a check says otherwise
        if isinstance(o,dict): o=dict({'g0':0,'jok':'y','how':'d','val':25,'pw':[],'ve':1},**o)
        g.goto(U+h) if '#' not in g.url else None; g.evaluate("([k,v])=>localStorage[k]=v",[K,json.dumps(o) if not isinstance(o,str) else o]); g.goto('about:blank'); g.goto(U+h)
    wide=lambda:g.evaluate("document.documentElement.scrollWidth-innerWidth")
    click=lambda s:g.eval_on_selector(s,"e=>e.click()")
    tick=lambda:g.wait_for_timeout(360)
    g.goto(U)
    # the install popup is only for the real website, so opening the file must never cover the app
    g.wait_for_timeout(900);ok(g.query_selector('#inst') is None and g.is_hidden('#instAgain'),'no install popup from a file')
    # 1. walk every prompt for 2, 3, 4 players: every button leads somewhere real, no overflow at 320
    g.set_viewport_size({'width':320,'height':640})
    for np in(2,3,4):
        seen=set();q=['start']
        while q:
            n=q.pop()
            if n in seen: continue
            seen.add(n);setst({'node':n,'np':np});ok(st() is None or st().get('node')==n,'node');
            ok(g.inner_text('#play h2').strip()!='',n);ok(wide()<=0,f'overflow {n} {np} {wide()}')
            t=g.inner_text('#play')
            ok('undefined' not in t and '[object' not in t and 'NaN' not in t and '=>' not in t,f'bad text {n}')
            if np<4: ok('North' not in t or n in('s3',),f'{n} mentions North with {np}')
            if np==2: ok('West' not in t,f'{n} mentions West with 2')
            for x in g.eval_on_selector_all('#play .opts button','e=>e.map(x=>[x.dataset.n,x.dataset.np])'):
                if not x[0]: continue  # a button that steps back
                if x[0][0]=='#': ok(x[0][1:] in('hands','score','play','up'),x)
                elif x[1] and int(x[1])!=np: pass
                else: q.append(x[0])
        print(np,'players reach',len(seen),'prompts')
        if np<4: ok(not seen&{'c1','c2','c3','c4','c5','c6','c7','c8'},'charleston leaked')
    allseen=seen
    # 2. a whole game by tapping, 4 players
    g.set_viewport_size({'width':390,'height':844});setst({},'#play')
    def tap(txt): tick();g.locator('#play .opts button, #play .row button').filter(has_text=txt).first.click()
    for t in['Setting up','4 players','Done, next','Next','Next','Next','Next','Next','Next','ready to trade','Passed','Passed','Passed','Yes, everyone','Passed','Passed','Passed','Done trading','No','OK, East threw','It’s my turn','No, keep','No, keep','Done','Someone threw','Finish a group','X','Done, finish','No, keep','Done','Someone threw','Finish my whole','No, it’s a real','All good','Play again','Next','Next']: tap(t)
    ok(g.inner_text('#play h2')=='Break the wall','full game ended at '+g.inner_text('#play h2'))
    for _ in range(40):
        if g.locator('[data-back]').count(): tick();click('[data-back]')
    ok(g.inner_text('#play h2')=='Where are you?','back to beginning')
    # 3. fast double tap must not skip
    setst({'node':'c1','np':4});g.evaluate("()=>{for(let i=0;i<4;i++)document.querySelector('#play .go').click()}");ok(st()['node']=='c2','double tap went to '+st()['node'])
    setst({'les':0},'#learn');g.evaluate("()=>{for(let i=0;i<4;i++)document.querySelector('#learn .go').click()}");ok(st()['les']==1,'lesson double tap')
    setst({'np':4,'won':0,'threw':1},'#score');g.evaluate("()=>{for(let i=0;i<3;i++)document.querySelector('#addWin').click()}");ok(len(st()['log'])==1,'double save')
    # 4. broken saved data
    bad=['','null','[]','{','"x"','123','{"node":"__proto__"}','{"node":"constructor","hist":["toString"]}','{"node":7,"hist":7,"rack":"JJJ","names":5,"log":"x","les":-4,"q":99}','{"rack":["D5","D5","D5","D5","D5","D5","zz",null,"J"],"q":3,"ans":77}',
      '{"les":2.5,"val":-1,"val2":1,"np":9,"won":3,"threw":3,"goal":"nope","tile":"<img>","log":[{"d":[1,2]},{"d":["a",0,0,0]},null,{"d":[25,-25,0,0]}]}','{"q":12}','{"q":5,"ans":0}','{"names":["<img src=x onerror=alert(1)>","\\"\'&","WWWWWWWWWWWWWWWWWWWW",""]}']
    for v in bad:
        for h in['#learn','#play','#hands','#tiles','#score','','#nope','#__proto__']:
            setst(v,h);vis=g.evaluate("[...document.querySelectorAll('main>section')].filter(s=>!s.hidden&&s.textContent.trim().length>20).length");ok(vis==1,f'{v} {h} shows {vis}')
    setst(bad[9],'#hands');ok(g.locator('#mine button').count()==5,'rack cap from bad data %d'%g.locator('#mine button').count())
    # 5. names with code stay text
    setst(bad[-1],'#score');ok(g.locator('#score img').count()==0,'html injection');ok('<img src=x onerr' in g.inner_text('#won'),'name text');ok(wide()<=0,'long names overflow')
    # 6. pay sheet vs hand worked table
    for np in(2,3,4):
        for v in(25,50,37):
            for how in'dp':
                for j in'ynx':
                    setst({'np':np,'val':v,'how':how,'jok':j},'#score');m=v*(2 if j=='n' else 1);o=np-1
                    exp=[2*m]+([m] if o>1 else [])+[2*m+m*(o-1)] if how=='d' else [2*m,2*m*o]
                    got=[int(x) for x in g.eval_on_selector_all('#res b','e=>e.map(x=>x.textContent)')];ok(got==exp,(np,v,how,j,got,exp))
    # 7. scoreboard: random nights always balance, undo restores, East rotates
    rnd=random.Random(5)
    for np in(2,3,4):
        setst({'np':np},'#score');tot=[0]*4;n=0
        g.evaluate("()=>{let t=0;Object.defineProperty(Event.prototype,'timeStamp',{get(){return t+=1000}})}")
        for _ in range(40):
            how=rnd.choice('dp');j=rnd.choice('ynx');v=rnd.choice([25,30,50,75]);w=rnd.randrange(np)
            click(f'[data-k=how][data-v={how}]');click(f'[data-k=jok][data-v={j}]');click(f'[data-k=val][data-v="{v}"]')
            if rnd.random()<.15:
                click('[data-s=draw]')
                if 'Is this another game' in g.inner_text('#note'): click('[data-s=draw]')
                n+=1;continue
            click(f'[data-k=won][data-v="{w}"]');t=None
            if how=='d' and np>2: t=rnd.choice([i for i in range(np) if i!=w]);click(f'[data-k=threw][data-v="{t}"]')
            if how=='d' and np==2:t=1-w
            click('#addWin')
            if 'Is this another game' in g.inner_text('#note'): click('#addWin')
            n+=1;m=v*(2 if j=='n' else 1)
            for i in range(np):
                if i!=w: x=2*m if how=='p' or i==t else m;tot[i]-=x;tot[w]+=x
        s=st();got=[sum(l['d'][i] for l in s['log']) for i in range(4)];ok(got==tot and sum(got)==0 and len(s['log'])==n,('totals',np,got,tot))
        ok(f'Player {n%np+1} (East now)' in g.inner_text('#players'),'east');ok(g.locator('#cnt button:disabled').count()==3,'count locked')
        for _ in range(n): click('[data-s=undo]')
        ok(st()['log']==[],'undo all');ok(g.locator('#undo').is_disabled(),'undo off')
    setst({'np':4},'#score');click('#addWin');ok('Choose who won' in g.inner_text('#note'),'needs winner');tick();click('[data-k=won][data-v="0"]');click('#addWin');ok('Choose who threw' in g.inner_text('#note'),'needs thrower')
    ok(g.locator('[data-k=threw][data-v="0"]').is_disabled(),'winner cannot be thrower')
    # clear needs two taps
    setst({'log':[{'d':[25,-25,0,0]}]},'#score');click('#clear');ok(len(st()['log'])==1,'one tap');tick();click('#clear');ok(st()['log']==[],'two taps')
    # 8. hand finder through the screen: each example is a win and hands off to the right score
    ex={'family':'B2x3 D5x3 C7x3 Ex3 D9x2','kongs':'D3x4 B8x4 C1x4 rx2','garden':'Fx4 B4x4 C6x3 D9x3','low':'D1x3 B2x3 C3x3 D4x3 C2x2','suit':'B1x3 B3x3 B6x3 B8x3 B9x2','dragons':'rx3 gx3 sx3 D5x3 B1x2','winds':'Nx3 Ex3 Wx3 Sx3 C2x2','pairs':'D1x2 B3x2 C4x2 D8x2 Fx2 gx2 Wx2','straight':'D1 D2 D3 D4 D5 D6 D7 D8 D9 C5x3 rx2'}
    for k,v in ex.items():
        setst({},'#hands')
        for t in v.split():
            a,_,c=t.partition('x')
            for _ in range(int(c or 1)): click(f'[data-add="{a}"]')
        ok('That’s Mahjong' in g.inner_text('#hands'),k+' win');ok(g.locator('[data-add]:not([disabled])').count()==0,'15th tile blocked');ok(wide()<=0,'wide')
    click('[data-pay]');g.wait_for_timeout(50);ok(st()['val']==50,'val to score')
    setst({'rack':['B1']*3+['B2']*3+['B3']*3+['B4']*3+['B7']*2},'#hands');ok('One Suit, worth 35' in g.inner_text('#hands'),'best value wins')
    setst({'rack':['B1']*3+['B2']*3+['B3']*3+['J']*3+['B4']*2},'#hands');ok('worth 35' in g.inner_text('#hands'),'jokers best value')
    # 9. monkey: random taps everywhere, checking after each batch
    setst({},'#learn')
    g.evaluate("()=>{let t=0;Object.defineProperty(Event.prototype,'timeStamp',{get(){return t+=1000}})}")
    # high bits of the random number: the low bits repeat in short loops and can trap the taps on one screen
    res=g.evaluate("""async()=>{let s=11;const r=n=>{s=(s*1103515245+12345)&0x7fffffff;return (s>>16)%n};let bad=[],seen=new Set();
     for(let i=0;i<9000;i++){const nav=r(50)==0,els=[...document.querySelectorAll(nav?'nav a':'main>section:not([hidden]) button:not([disabled])')].filter(e=>e.id!='reset');const e=els[r(els.length)];if(!e)continue;if(r(25)==0){const n=document.querySelector('main>section:not([hidden]) input');if(n){n.value=['','0','-3','9999','37','abc'][r(6)];n.dispatchEvent(new Event('input',{bubbles:true}))}}
      e.click();if(e.tagName=='A'||e.dataset.n?.[0]=='#'||e.dataset.pay)await new Promise(q=>setTimeout(q,2));
      const o=JSON.parse(localStorage['mahj-buddy-2']||'{}');seen.add(location.hash+(o.node||''));
      const c={};(o.rack||[]).forEach(k=>c[k]=(c[k]||0)+1);
      if((o.rack||[]).length>14||Object.entries(c).some(([k,v])=>v>(k=='F'||k=='J'?8:4)))bad.push('rack');if((o.log||[]).some(g=>g.d.reduce((a,b)=>a+b)!=0))bad.push('log');
      const v=[...document.querySelectorAll('main>section')].filter(x=>!x.hidden);if(v.length!=1||v[0].textContent.length<20)bad.push('blank '+location.hash);if(/undefined|NaN|\\[object/.test(v[0].textContent))bad.push('text '+location.hash+o.node);if(document.documentElement.scrollWidth>innerWidth)bad.push('wide '+location.hash+o.node)}
     return{bad:[...new Set(bad)].slice(0,10),screens:seen.size}}""");ok(not res['bad'],res);ok(res['screens']>=60,'monkey reached too few screens');print('monkey 9000 taps',res)
    # 10. every width, both themes, accessibility rules
    axe=(HERE/'vendor'/'axe.min.js').read_text(encoding='utf-8');v={}
    for th in('light','dark'):
        g.emulate_media(color_scheme=th)
        for w,h in((320,568),(360,740),(390,844),(740,360),(768,1024),(1280,800)):
            g.set_viewport_size({'width':w,'height':h})
            for o,hs in[({},'#learn'),({'les':3},'#learn'),({'q':3,'ans':1},'#learn'),({'q':12,'right':4},'#learn'),({'node':'z1','goal':'pairs'},'#play'),({'node':'t','goal':'straight','rack':['D1','D2','J','J']},'#play'),({'rack':['D1','D2','D3','F','F','J','E','E','s','B1','B1','C5','C5','C5'],'goal':'family'},'#hands'),({'tab':'all'},'#hands'),({},'#tiles'),({'names':['WWWWWWWWWWWWWWWW']*4,'log':[{'d':[20000,-20000,0,0]}]*3},'#score')]:
                setst(o,hs);ok(wide()<=0,f'overflow {w} {hs} {o}')
                if w==390:
                    g.evaluate(axe);r=g.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa','best-practice']}).then(r=>r.violations.map(v=>[v.id,v.impact,v.nodes.length,v.nodes[0].html.slice(0,110),v.nodes[0].any[0]?.message?.slice(0,120)]))")
                    for x in r: v.setdefault(x[0],[th,hs]+x)
    for x in v.values(): ok(False,x)
    # 11. storage switched off
    c2=b.new_context(viewport={'width':390,'height':844});g2=c2.new_page();e2=[];g2.on('pageerror',lambda e:e2.append(str(e)));g2.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}})");g2.goto(U);g2.click('#learn .go');ok(g2.inner_text('#learn h2')=='Three suits','no storage');ok(not e2,e2)
    # 13. my card: add made-up hands by tapping, find them, edit, duplicate, delete, back up
    g.set_viewport_size({'width':390,'height':844})
    def slow(): g.evaluate("()=>{let t=0;Object.defineProperty(Event.prototype,'timeStamp',{configurable:true,get(){return t+=1000}})}")
    def add(gs,x='X',v=25,sh=None,name=''):
        click('[data-c=new]')
        for c,n,sy in gs: click(f'[data-e=pc][data-v="{c}"]');click(f'[data-e=pn][data-v="{n}"]');click(f'[data-sym="{sy}"]')
        click(f'[data-e=x][data-v="{x}"]');click(f'[data-e=v][data-v="{v}"]')
        if sh is not None: click(f'[data-e=sh][data-v="{sh}"]')
        if name: g.fill('#en',name)
        click('[data-c=save]')
    setst({'tab':'card'},'#hands');slow()
    add([(0,3,'F'),(0,4,'5'),(1,4,'6'),(2,3,'D')],name='Test <b>one</b>',v=30,sh=1)
    s=st();ok(len(s['mine'])==1 and s['use']=='card' and s['ed'] is None,'saved');ok(g.locator('#hands h3 b').count()==0,'name html')
    add([(0,2,'N'),(0,2,'S'),(1,1,'2'),(1,1,'0'),(1,2,'7'),(2,2,'D'),(0,2,'F'),(0,2,'E')],x='C',v=50);ok(len(st()['mine'])==2,'second')
    click('[data-tab=mine]')
    for k in ['F']*3+['C7']*4+['D8']*4+['g']*3: click(f'[data-add="{k}"]')
    ok('That’s Mahjong' in g.inner_text('#hands') and 'worth 30' in g.inner_text('#hands'),'slid and recolored win: '+g.inner_text('#hands')[-300:])
    click('[data-rk=undo]');ok('1 to go' in g.inner_text('#hands'),'one to go');click('[data-add=J]');ok('That’s Mahjong' in g.inner_text('#hands'),'joker finishes')
    click('[data-use=starter]');ok('Test <b>' not in g.inner_text('#hands'),'starter list only');click('[data-use=card]');click('[data-rk=clear]')
    for k in ['B2','s','B7','B7','C1','r']: click(f'[data-add="{k}"]')
    ok('5 of 14' not in g.inner_text('#hands') and '9 to go' in g.inner_text('#hands'),'S and P count: '+str(__import__('re').findall(r'\d+ to go',g.inner_text('#hands'))))
    click('[data-tab=card]');i=st()['mine'][0]['id'];click(f'[data-c=copy][data-id={i}]');click('[data-c=pop]');ok(g.locator('[data-c=save]').is_disabled(),'11 tiles cannot save');click('[data-e=pn][data-v="4"]');ok(g.locator('[data-sym="1"]').is_disabled(),'4 more cannot fit');click('[data-e=pn][data-v="3"]');click('[data-sym=W]');click('[data-c=save]');ok(len(st()['mine'])==3,'duplicate')
    click('[data-c=backup]');bk=g.input_value('#bk');ok(len(json.loads(bk)['hands'])==3,'backup');g.reload();slow();ok(len(st()['mine'])==3,'survives reload')
    click(f'[data-c=edit][data-id={i}]');g.fill('#en','Renamed');g.reload();slow();ok(g.input_value('#en')=='Renamed','draft survives reload');click('[data-c=save]');ok(st()['mine'][0]['name']=='Renamed' and len(st()['mine'])==3,'edit in place')
    click(f'[data-g={i}]');ok(st()['goal']==i,'goal');g.goto(U+'#play');g.wait_for_timeout(150);ok('Renamed' in g.inner_text('#play'),'goal shows');g.goto(U+'#hands');g.wait_for_timeout(150);slow()
    click(f'[data-c=del][data-id={i}]');ok(len(st()['mine'])==3,'delete asks');click(f'[data-c=del][data-id={i}]');ok(len(st()['mine'])==2 and st()['goal']=='','deleted')
    # “Tap to delete” is forgotten as soon as anything else is tapped (round 2: it stayed armed)
    i2=st()['mine'][0]['id'];click(f'[data-c=del][data-id={i2}]');ok('Tap to delete' in g.inner_text('#hands'),'delete is armed');g.locator('#hands [data-g]').first.click();ok('Tap to delete' not in g.inner_text('#hands'),'another tap disarms delete');g.locator('#hands [data-g][aria-pressed=true]').first.click();click(f'[data-c=del][data-id={i2}]');ok(len(st()['mine'])==2,'so one later tap does not delete');g.locator('#hands [data-g]').first.click();g.locator('#hands [data-g][aria-pressed=true]').first.click()
    for j in range(2): k=st()['mine'][0]['id'];click(f'[data-c=del][data-id={k}]');click(f'[data-c=del][data-id={k}]')
    ok(st()['use']=='starter','falls back to starter hands')
    for junk in ['','hello','{}','{"hands":5}','{"hands":[{"g":[{"s":"1","n":99}]}]}']: g.fill('#bk',junk);click('[data-c=restore]');ok(st()['mine']==[] ,'junk restore')
    g.fill('#bk',bk);click('[data-c=restore]');ok(len(st()['mine'])==3,'restore');g.fill('#bk',bk);click('[data-c=restore]');ok(len(st()['mine'])==3,'restore twice does not double')
    setst({'mine':[None,5,{'g':'x'},{'id':'"><img src=x>','g':[{'s':'F','n':6},{'s':'<b>','n':4},{'s':'1','n':4,'c':9},{'s':'D','n':4}],'name':'<img src=x onerror=1>','sh':44}],'ed':{'g':[{'s':'9','n':3}]},'use':'card','goal':'zz','tab':'card'},'#hands');ok(g.locator('#hands img').count()==0,'bad hands safe');click('[data-c=cancel]');ok(g.locator('#hands article').count()==1,'keeps only the valid hand')
    many={'mine':[{'id':f'm{i}','name':'W'*24,'x':'X','v':25,'sh':1,'g':[{'s':'F','n':2},{'s':str(i%5+1),'n':4,'c':0},{'s':str(i%5+2),'n':4,'c':1},{'s':str(i%5+3),'n':4,'c':2}]} for i in range(120)],'use':'card'}
    for w in (320,390,768):
        g.set_viewport_size({'width':w,'height':700})
        for o,hs in [({**many,'tab':'card'},'#hands'),({**many,'tab':'card','ed':{'g':[{'s':'1','n':1,'c':0}]*13}},'#hands'),({**many,'tab':'mine','rack':['F','J','B3','B3','C4','D5','N']},'#hands'),({**many,'goal':'m3'},'#play')]:
            setst(o,hs);ok(wide()<=0,f'card overflow {w}')
            if w==390:
                g.evaluate(axe);r=g.evaluate("axe.run(document,{runOnly:['wcag2a','wcag2aa','wcag21aa','wcag22aa','best-practice']}).then(r=>r.violations.map(v=>[v.id,v.nodes.length,v.nodes[0].html.slice(0,140),v.nodes[0].any[0]?.message?.slice(0,120)]))");ok(not r,r)
    setst({**many,'tab':'mine'},'#hands');slow();ms=g.evaluate("()=>{const t=performance.now();document.querySelector('[data-add=F]').click();for(const k of['B3','B4','C5','J'])document.querySelector(`[data-add=${k}]`).click();return (performance.now()-t)/5}");print('120 hands, ms per tap',round(ms));ok(ms<150,'slow')
    for h in ('#learn','#play','#tiles','#score','#hands'): setst({},h);g.wait_for_timeout(150);ok(g.evaluate('scrollY')==0,'starts at top '+h)
    # 14. checks added in 1.3.0, one per fix or new feature
    g.set_viewport_size({'width':390,'height':844})
    # a wrong quiz answer names the right one
    setst({'q':10,'ans':0},'#learn');ok('The answer is: 13' in g.inner_text('#learn'),'quiz shows right answer')
    # a spare Joker shows under "You don't need these"
    setst({'rack':['B2']*3+['D5']*3+['C7']*3+['E']*3+['D9','J']},'#hands');ok('don’t need these' in g.inner_text('#hands'),'spare joker listed')
    # misnamed tile: only the person who misnamed it pays, 4 times the hand
    setst({'np':4,'val':25,'how':'m'},'#score');ok([int(x) for x in g.eval_on_selector_all('#res b','e=>e.map(x=>x.textContent)')]==[100,0,100],'misname pay sheet');ok(g.is_hidden('#jokBox'),'jokers hidden for misname')
    click('[data-k=won][data-v="0"]');tick();click('#addWin');ok(st()['log']==[],'misname needs who');click('[data-k=threw][data-v="2"]');tick();click('#addWin');ok([x['d'] for x in st()['log']]==[[100,0,-100,0]],'misname scored %s'%st()['log'])
    ok('Games so far (1)' in g.inner_text('#hist'),'game history');click('#hist summary');ok('+100' in g.inner_text('#hist'),'history detail')
    setst({'np':2,'val':25,'how':'m'},'#score');click('[data-k=won][data-v="1"]');tick();click('#addWin');ok([x['d'] for x in st()['log']]==[[-100,100,0,0]],'misname 2 players')
    # a leftover winner from a bigger table never gets the points
    setst({'np':2,'sn':4,'log':[{'d':[25,-25,0,0]}],'won':3},'#score');tick();click('#clear');tick();click('#clear');tick();click('#addWin');ok(st()['log']==[] and st()['won']==-1 and 'Choose what the hand is worth' in g.inner_text('#note'),'no invisible winner')
    # summary of the choices above the save button
    setst({'val':40,'how':'p','jok':'n'},'#score');ok('40 points, picked it, no Jokers' in g.inner_text('#uses'),'uses line')
    # restoring 100 hands with no ids keeps all 100
    nid={'hands':[{'name':f'H{i}','v':25,'x':'X','g':[{'s':'F','n':2},{'s':str(i%9+1),'n':4,'c':0},{'s':'N','n':4},{'s':'E','n':4}]} for i in range(100)]}
    setst({'tab':'card'},'#hands');slow();g.fill('#bk',json.dumps(nid));click('[data-c=restore]');ok(len(st()['mine'])==100 and st()['use']=='card','restore without ids %d'%len(st()['mine']))
    # My card, the fast way: type the line, then tap each group to set its ink color (house hand "kongs" as the example)
    setst({'tab':'card'},'#hands');slow();click('[data-c=new]');g.fill('#qline','3333 8888 1111 dd')
    ok(st()['ed']['g']==[{'s':'3','n':4,'c':0},{'s':'8','n':4,'c':0},{'s':'1','n':4,'c':0},{'s':'D','n':2,'c':0}],'typed line '+json.dumps(st()['ed']['g']))
    ok(g.evaluate("document.activeElement.id")=='qline','typing keeps the box focused');ok(not g.locator('[data-c=save]').is_disabled(),'typed hand can save')
    click('[data-qc="1"]');click('[data-qc="2"]');click('[data-qc="2"]');click('[data-qc="3"]');click('[data-qc="3"]')
    ok([q['c'] for q in st()['ed']['g']]==[0,1,2,2],'tap to set colors')
    g.set_viewport_size({'width':320,'height':640});ok(wide()<=0,'quick box fits 320');g.set_viewport_size({'width':390,'height':844})
    click('[data-c=pop]');ok(g.input_value('#qline')=='3333 8888 1111','tapping keeps the line in step')
    g.fill('#qline','NNNN XYZ');ok('Only 1 to 9' in g.inner_text('#hands'),'bad letters explained')
    g.fill('#qline','1111111 2222 3333 4444');ok('at most 6' in g.inner_text('#hands') and 'more than 14' in g.inner_text('#hands'),'too big explained');ok(sum(q['n'] for q in st()['ed']['g'])<=14,'never over 14')
    tick();click('[data-c=cancel]');tick();click('[data-c=new]');g.fill('#qline','3333 8888 1111 DD');click('[data-qc="1"]');click('[data-qc="2"]');click('[data-qc="2"]');click('[data-qc="3"]');click('[data-qc="3"]');tick();click('[data-c=save]')
    h=st()['mine'][-1];ok(h['g']==[{'s':'3','n':4,'c':0},{'s':'8','n':4,'c':1},{'s':'1','n':4,'c':2},{'s':'D','n':2,'c':2}] and st()['ed'] is None,'typed hand saved')
    # the card guide in My card: closed at first, and it stays open while you work
    setst({'tab':'card'},'#hands');slow();ok(g.locator('.cg').count()==1 and not g.evaluate("document.querySelector('.cg').open"),'guide on My card, closed')
    click('[data-c=new]');ok('Every line on the card is a winning hand' in g.text_content('.cg'),'guide in the editor');g.click('.cg summary');g.fill('#qline','3333 8888');click('[data-qc="1"]')
    ok(g.evaluate("document.querySelector('.cg').open"),'guide stays open');g.set_viewport_size({'width':320,'height':640});ok(wide()<=0,'guide fits 320');g.set_viewport_size({'width':390,'height':844})
    # step pictures and answers where the questions come up: who deals from where, the last tiles, face down passes, a blind pass,
    # X or C on a card, what face up means, any tile can swap for a Joker, naming a discard right, and what paying means
    for np,want in [(4,'ESWN'),(3,'ESW'),(2,'ES')]:
        setst({'node':'s5','np':np},'#play');ok(g.evaluate("[...document.querySelectorAll('#play svg text')].filter(t=>t.getAttribute('font-size')=='11.5').map(t=>t.textContent).join('')")==want,f'deal picture marks {want}')
    setst({'node':'s6','np':4},'#play');ok(g.locator('#play svg[aria-label*="1st and 3rd"]').count()==1,'last tiles picture')
    for n in ['c1','c2','c5','c6','c8']: setst({'node':n,'np':4},'#play');ok(g.locator('#play .lab svg[aria-hidden]').count()==3,'face down tiles pictured on '+n)
    for n in ['c3','c7']: setst({'node':n,'np':4},'#play');ok(g.locator('#play .lab').count()==2 and 'never looked at' in g.inner_text('#play .felt'),'blind pass pictured on '+n)
    setst({'node':'d2','np':4},'#play');ok(g.eval_on_selector_all('#play .xc','e=>e.map(x=>x.textContent)')==['X','C'],'X or C shown on card lines')
    setst({'node':'dy','np':4},'#play');ok('Everyone can see these' in g.inner_text('#play .felt'),'face up pictured when calling')
    setst({'node':'x1','np':4},'#play');ok('Face up means' in g.inner_text('#play'),'face up explained on dead hand')
    setst({'node':'m2','np':4},'#play');ok('even one you’ve had all along' in g.inner_text('#play'),'any tile can swap')
    setst({'node':'m2b','np':4},'#play');ok('as many Jokers' in g.inner_text('#play'),'more than one swap')
    for n in ['m3','e1']: setst({'node':n,'np':4},'#play');ok('Say its name right' in g.inner_text('#play'),'name the discard right on '+n)
    # owner's walkthrough notes (1.13.5): the three things that can happen after a wrong tile name are spelled out the same way wherever a tile is thrown
    for n in ['m3','e1']:
        for k in (4,3,2): setst({'node':n,'np':k},'#play');x=g.inner_text('#play');ok('Someone spots it' in x and 'Nobody pays' in x and 'pay them 4 times' in x and 'their hand is dead. You pay nothing' in x and wide()<=0,'the three wrong-name cases on '+n+' with '+str(k)+' players')
    setst({'node':'dy','np':4,'hist':['t','d1','d2']},'#play');x=g.inner_text('#play');ok('before you touch it' in x and 'your hand is dead' in x,'the calling step says why to check the tile first')
    setst({'les':2},'#learn');x=g.inner_text('#learn');ok('Dragons are not wild' in x and 'matching dragon' in x,'the dragon lesson says what a suit’s dragon is for')
    setst({'les':9},'#learn');x=g.inner_text('#learn');ok('Lesson 10 of 10' in x and 'When a hand is dead' in x and 'still pays the winner' in x and 'does not make your own hand dead' in x and 'Take the quiz' in x and wide()<=0,'a lesson teaches what makes a hand dead '+x[:50])
    # round 13: the lesson is true for 2 players too, has the wrong-name exception, and says where the button is. The "Is it really dead?" step has the same exception and the numbers
    ok('With 2 players' in x and 'nobody pays' in x and 'Then the hand is not dead' in x and 'What’s happening?' in x,'the dead-hand lesson covers 2 players and the wrong-name exception')
    setst({'node':'x1','np':4,'hist':['t']},'#play');x=g.inner_text('#play');ok('13 while you wait' in x and 'Then your hand is not dead' in x and wide()<=0,'the dead-hand step gives the numbers and the wrong-name exception')
    # round 14: the route it names for the wrong-name case really leads to "The tile was named wrong" and ends the game there
    ok('It was that one case' in g.inner_text('#play .opts'),'“Is it really dead?” has a button for the wrong-name case');tap('It was that one case');ok(st()['node']=='wn' and 'Play again' in g.inner_text('#play .opts'),'and it ends the game with who pays '+st()['node'])
    # round 14: a game nobody won has no win. Answers chosen before it are emptied on arriving there, so the Score tab opened from the bottom bar can't add them
    setst({'node':'t','np':4,'sn':4,'hist':[],'out':1,'val':45,'how':'d','jok':'n','won':1,'threw':0},'#play');tap('The tiles ran out');s=st();ok(s['node']=='o1' and s['val']==0 and s['won']==-1 and s['how']=='u' and s['jok']=='u','answers chosen before “The tiles ran out” are emptied '+json.dumps({k:s.get(k) for k in('node','val','won','how','jok')}));tap('Back one step');s=st();ok(s['node']=='t' and s['val']==0 and s['won']==-1,'Back from “The tiles ran out” leaves the answers empty: nothing old is put back over what may have been chosen since')
    setst({'node':'wh','np':3,'out':1,'hist':['t','w2','wx']},'#play');ok('It was me' not in g.inner_text('#play .opts') and g.locator('#play .opts button').count()==1,'a player who is out is not offered a turn after a mistaken Mahjong')
    setst({'node':'wh','np':3,'out':0,'hist':['t','w2','wx']},'#play');ok('It was me' in g.inner_text('#play .opts'),'a player who is in still is')
    setst({'les':2},'#learn');ok('The starter hands never ask for one' in g.inner_text('#learn'),'the dragon lesson says the starter hands need no matching dragon')
    setst({'node':'dy','np':4,'hist':['t','d1','d2']},'#play');ok(g.evaluate("(()=>{const p=document.querySelectorAll('#play .tx>p');return p.length>1&&[...p].every(e=>parseFloat(getComputedStyle(e).marginTop)>6)})()"),'paragraphs of a step do not touch')
    setst({'node':'w2','np':4},'#play');ok('Everyone pays double' in g.inner_text('#play'),'who pays shown at game over')
    setst({'how':'m','val':50},'#score');ok('pays South 4 times' in g.inner_text('#howNote') and 'Paying is how you keep score' in g.inner_text('#score'),'wrong name explained')
    setst({'how':'d','val':50},'#score');ok(g.inner_text('#howNote').strip()=='','note only for a wrong name')
    # from the 10 beginner games: after a call you finish your turn, the turn step can call or end the game, a wrong win claim is handled,
    # the Score tab remembers how they won and the hand's points, and the deal's last tiles say who takes which
    setst({'node':'dy','np':4},'#play');tap('Done, finish');ok(st()['node']=='m2','after a call you go on to swap and discard')
    setst({'node':'m1','np':4},'#play');ok('I want the tile just thrown' in g.inner_text('#play .opts') and 'The tiles ran out' in g.inner_text('#play .opts'),'your turn can still call or end')
    tap('I want the tile just thrown');ok(st()['node']=='d1','call from your turn')
    setst({'node':'w1','np':4,'how':'p'},'#play');tap('Oops');ok(st()['node']=='w3','oops asks if tiles were shown');tap('No, they stayed');ok('Don’t pick a tile now' in g.inner_text('#play') and g.locator('#play .opts button').count()==1,'after a picked tile you are told not to pick again');tap('OK, on with my turn');ok(st()['node']=='m2','oops goes back to your turn')
    # a win claimed on a thrown tile and taken back: it is not your turn, so no button may skip the pick (the sweep's skipped pick bug)
    setst({'node':'w1','np':4,'my':'d'},'#play');tap('Oops');ok('named wrong' in g.inner_text('#play .opts'),'a thrown tile that was named wrong has its own way out');tap('No, they stayed');ok('Leave the thrown tile' in g.inner_text('#play') and 'my turn' not in g.inner_text('#play .opts'),'after a thrown tile you wait for your turn');tap('OK');ok(st()['node']=='t','and go back to waiting')
    setst({'node':'w0','np':4},'#play');ok('Two of us want it to win' in g.inner_text('#play'),'two want it to win');tap('Two of us');ok(st()['node']=='d3w','who gets a win');tap('I get it');ok(st()['node']=='w1' and st()['how']=='d','win on a discard remembered')
    setst({'node':'w0','np':2},'#play');ok('Two of us' not in g.inner_text('#play'),'not with 2 players')
    setst({'node':'m1','np':4,'goal':'pairs','how':'d','val':25},'#play');tap('Yes, I win');tap('All good');S2=st();ok(S2['how']=='p' and S2['val']==0,'a picked win is carried to the Score tab, and with no tiles in the finder the points are left for the players to choose '+str([S2['how'],S2['val'],S2['jok']]))
    tap('See who pays');g.wait_for_timeout(300);ok('Aiming for Seven Pairs? It is worth 50 points' in g.inner_text('#res') and 'Pick what the winning hand is worth first' in g.inner_text('#res'),'the Score tab names the goal hand’s points instead of guessing '+g.inner_text('#res')[:200])
    # the 14 tiles in the finder really make the goal hand: then the points are filled in
    setst({'node':'m1','np':4,'goal':'pairs','val':25,'rack':[t for t in ['D1','D3','D5','B2','B4','C7','N'] for _ in (0,1)],'up':[]},'#play');tap('Yes, I win');tap('All good');S2=st();ok(S2['how']=='p' and S2['val']==50 and S2['jok']=='x','picked win and hand points carried to the Score tab '+str([S2['how'],S2['val'],S2['jok']]))
    ok('It doesn’t win after all' in g.inner_text('#play .opts'),'a win can be taken back')
    for np,want in [(4,'ESWNE'),(3,'ESWE'),(2,'ESE')]:
        setst({'node':'s6','np':np},'#play');got=g.evaluate("[...document.querySelectorAll('#play svg text')].filter(t=>t.getAttribute('fill')=='#17211d').map(t=>t.textContent).join('')")
        ok(sorted(got)==sorted(want),f'last tiles marked for {np} players: '+got)
    for n in ['c3','c7']: setst({'node':n,'np':4},'#play');ok('Never pass a Joker' in g.inner_text('#play'),'no Jokers on '+n)
    setst({'node':'s7','np':3},'#play');ok('no trading' in g.inner_text('#play'),'3 players told there is no trading')
    setst({'node':'n1','np':3},'#play');ok(g.locator('#play svg').count()==0 and 'Nobody changes chairs' in g.inner_text('#play'),'3 player next game')
    setst({'np':3,'val':25,'how':'p'},'#score');ok('Both other players each pay' in g.inner_text('#res'),'3 player pay wording')
    # the hand finder shows one suit at a time with big tiles, keeps count bubbles off the tile labels, and can mark face-up tiles
    g.set_viewport_size({'width':320,'height':800});setst({'tab':'mine','rack':['J','J','B5','B5','B5','F','D2','D3','C9','C9','N','E','r']},'#hands')
    bw=g.evaluate("[...document.querySelectorAll('.pick:not([hidden]) button')].map(b=>b.getBoundingClientRect().width)");ok(len(bw)==9 and min(bw)>=44,'picker tiles are big enough to tap '+str([round(x) for x in bw]))
    ok(g.locator('.pick:not([hidden])').count()==1 and g.locator('[data-add=D1]').is_visible() and not g.locator('[data-add=B1]').is_visible(),'one suit at a time')
    g.click('[data-pk=O]');ok(g.locator('[data-add=J]').is_visible() and not g.locator('[data-add=D1]').is_visible(),'switch to the other tiles')
    cover=g.evaluate("""[...document.querySelectorAll('.pick:not([hidden]) u')].map(u=>{const a=u.getBoundingClientRect(),b=u.parentNode.querySelector('svg').getBoundingClientRect();
      return Math.max(0,Math.min(a.right,b.right)-Math.max(a.left,b.left))*Math.max(0,Math.min(a.bottom,b.bottom)-Math.max(a.top,b.top))})""");ok(cover and max(cover)<=110,'count bubbles stay off the tile labels '+str([round(x) for x in cover]))
    ok(wide()<=0,'picker fits 320')
    ok('I put a group face up' in g.inner_text('#hands'),'mark button')
    g.click('[data-upm]');ok(g.locator('[data-add]:visible').count()==9 and 'Tap the tiles you laid on top of your rack' in g.inner_text('#hands'),'marking mode says why, and you can still add tiles')
    for k in ['B5','B5','B5']: g.locator(f'#mine [data-up]:not([aria-pressed=true])').filter(has=g.locator(f'use[href="#t-{k}"]')).first.click()
    ok(st()['up'][2:5]==[1,1,1] and sum(st()['up'])==3,'three tiles marked face up '+str(st()['up']))
    ok('Seven Pairs' not in g.inner_text('#hands') and 'Tap “Done marking” when every face-up tile is marked' in g.inner_text('#hands') and 'Tap “I put a group face up” so' not in g.inner_text('#hands'),'C hands left out once a group is face up, and the hint names the button that is on screen')
    ok('Face up' in g.inner_text('#mine') and 'On your rack' in g.inner_text('#mine'),'face-up tiles shown apart')
    g.click('[data-upm]');ok(g.locator('[data-add]:visible').count()==9 and 'C hands are left out' in g.inner_text('#hands'),'done marking')
    g.locator('#mine [data-rm]').first.click();S3=st();ok(len(S3['rack'])==12 and len(S3['up'])==12 and sum(S3['up'])==2 and S3['rack'].count('B5')==2,'removing a face-up tile keeps the marks lined up '+str(S3['up']))
    pr=['D1','D1','B3','B3','C4','C4','D8','D8','F','F','g','g','g'];setst({'tab':'mine','rack':pr},'#hands');ok('Seven Pairs' in g.inner_text('#hands'),'C hand listed before anything is face up')
    setst({'tab':'mine','rack':pr,'up':[0]*10+[1,1,1]},'#hands');ok('Seven Pairs' not in g.inner_text('#hands'),'and left out after')
    setst({'tab':'mine','rack':['N','N','E','E','W','W','S','S','r','r','g','g','s','s'],'up':[1,0,1,0,1,0,1,0,1,0,1,0,1,0]},'#hands')
    ok('A face-up group has 3 or more' in g.inner_text('#hands') and 'Mahjong' not in g.inner_text('#hands'),'single face-up tiles are not groups, and a C hand is no win')
    setst({'tab':'mine','rack':['D5','D5','D5','D5','J','B8','B8','B8','B8','C1','C1','C1','r','r'],'up':[1,1,1,1,1]},'#hands');ok('None of the hands fit the tiles you marked face up' in g.inner_text('#hands'),'a face-up group of 5 fits no starter hand')
    # a face-up group can't change: 3 face up plus a 4th on the rack is not a group of 4
    X=lambda s:[t for q in s.split() for t in ([q.split('x')[0]]*int(q.split('x')[1]) if 'x' in q else [q])]
    fu=lambda rack,n:setst({'tab':'mine','rack':X(rack),'up':[1]*n},'#hands')
    fu('D5x4 B8x4 C1x4 rx2',3);T=g.inner_text('#hands');ok('That’s Mahjong' not in T and 'Three Kongs' not in T and 'Big Family' in T,'a face-up 3 can’t become a 4, so no false Mahjong')
    fu('D5x4 B8x4 C1x4 rx2',4);ok('That’s Mahjong' in g.inner_text('#hands') and 'Three Kongs' in g.inner_text('#hands'),'a face-up 4 still wins Three Kongs')
    fu('Fx3 B4x4 C6x3 D9x3',3);ok('Flower Garden' not in g.inner_text('#hands') and 'Big Family' in g.inner_text('#hands'),'3 Flowers face up can’t be the 4 Flowers')
    fu('D5x3 B1x3 B2x3 B3x2 B4x2',3);T=g.inner_text('#hands');ok('One Suit' not in T.split('Your closest hands')[1].split('You marked')[0] or '11 to go' in T,'face-up Dots are never thrown away for a Bam hand')
    ok(g.evaluate("[...document.querySelectorAll('#hands article')].every(a=>{const i=a.innerHTML.indexOf('need these');return i<0||!a.innerHTML.slice(i).includes('#t-D5')})"),'face-up tiles are never listed as not needed')
    setst({'tab':'mine','rack':X('D5x2 J Nx3 Ex3 Wx3 Sx2'),'up':[1,1,1]},'#hands');T=g.inner_text('#hands');ok('That’s Mahjong' in T and 'Big Family' in T.split('That’s Mahjong')[1][:80],'a face-up group with a Joker stays a group: Big Family, not Four Winds '+T.split('That’s Mahjong')[1][:60])
    fu('D5x2 B8x4 C1x4 rx2',2);ok('A face-up group has 3 or more' in g.inner_text('#hands'),'two tiles are not a face-up group')
    g.click('[data-upm]');ok('A face-up group has 3 or more' in g.inner_text('#hands p[data-say]'),'and marking mode says so')
    setst({'tab':'mine','rack':X('D5x3 D2 D3 J Nx2 Ex2 r g'),'up':[1,1,1,0,0,1]},'#hands');ok('None of the hands fit' not in g.inner_text('#hands') and 'A face-up group has' not in g.inner_text('#hands'),'a Joker in a face-up group is fine')
    # the goal on the Play tab knows about face-up groups, and the call step offers to mark them
    setst({'node':'m1','np':4,'goal':'kongs','rack':X('D5x4 B8x4 C1x4 r'),'up':[1,1,1]},'#play');ok('don’t fit this hand any more' in g.inner_text('#play'),'goal warns when face-up tiles don’t fit it')
    setst({'node':'m1','np':4,'goal':'family','rack':X('D5x4 B8x4 C1x4 r'),'up':[1,1,1]},'#play');ok('don’t fit this hand' not in g.inner_text('#play') and 'Aiming for' in g.inner_text('#play'),'goal that still fits shows as before')
    setst({'node':'m1','np':4,'goal':'pairs','rack':X('D5x4 B8x4 C1x4 r'),'up':[1,1,1]},'#play');ok('don’t fit this hand any more' in g.inner_text('#play'),'a C goal is out once a group is face up')
    setst({'node':'dy','np':4,'rack':X('D5x3 B8x4'),'tab':'all'},'#play');ok('can’t grow or shrink' in g.inner_text('#play'),'call step says the group is fixed');tap('Show the app my face-up group')
    g.wait_for_timeout(200);ok(g.evaluate("location.hash")=='#hands' and 'Show the app your face-up group' in g.inner_text('#hands') and 'Then add the tiles you picked and the tile you called' in g.inner_text('#hands') and g.locator('#mine [data-rm]').count()==7 and g.locator('#mine [data-up]').count()==0,'it opens the finder on the tile list, with the steps to fix the list and then mark the group')
    g.wait_for_timeout(400);g.click('[data-upm]');ok(g.locator('#mine [data-up]').count()==7 and 'Show the app your face-up group' in g.inner_text('#hands'),'the steps stay while marking');g.click('[data-upm]');ok('Show the app your face-up group' not in g.inner_text('#hands'),'and go away when marking is done')
    setst({'node':'dy','np':4,'rack':[]},'#play');tap('Show the app my face-up group');g.wait_for_timeout(200);ok('Your tiles show up here' in g.inner_text('#hands'),'with no tiles entered it opens the finder to add them')
    setst({'tab':'mine','rack':['B5','B6','zz'],'up':[1,'x',1,1]},'#hands');ok(g.locator('#mine button[aria-label*="face up"]').count()==1,'bad face-up marks cleaned')
    g.set_viewport_size({'width':390,'height':800})
    # the title screen toy: tap a tile and it tips over backwards, tap it again and it flips, the bird panics while any lie down
    setst({},'#learn');before=st();rk=g.locator('#rack .tw');TOY="document.querySelector('#rack').toy"
    def settle(ms=6000):
        for _ in range(ms//100):
            if not g.evaluate(TOY+".running"): return True
            g.wait_for_timeout(100)
        return False
    downs=lambda:g.evaluate("[...document.querySelectorAll('#rack .tw')].map(s=>s.classList.contains('down'))")
    flips=lambda:g.evaluate("[...document.querySelectorAll('#rack .tw')].map(s=>s.classList.contains('flip'))")
    ok(settle(),'the toy sleeps when nothing moves')
    rk.nth(2).click();rk.nth(6).click();g.wait_for_timeout(100)
    ok(downs()==[False,False,True,False,False,False,True,False,False],'tapped tiles fall '+str(downs()));ok(g.evaluate("document.querySelector('#bird').classList.contains('panic')"),'bird panics')
    settle();rk.nth(2).click();settle();ok(downs()[2] and flips()[2],'tap a lying tile and it flips onto its face')
    rk.nth(2).click();settle();ok(downs()[2] and not flips()[2],'tap again and it flips back')
    bot="t=>{const b=t.b,c=Math.abs(Math.cos(b.t)),s=Math.abs(Math.sin(b.t));return b.y+c*b.hy+s*b.hx}"
    bots=lambda:g.evaluate(f"{TOY}.tiles.map({bot})");FL=g.evaluate(TOY+".floor")
    ok(all(abs(x-FL)<1.5 for x in bots()),'every tile rests on the table top '+str(bots()))
    # no two tiles ever sit inside each other
    apart=lambda:g.evaluate(f"(()=>{{const L={TOY}.tiles.map(t=>t.b);let worst=0;for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){{const c={TOY}.collide(L[i],L[j]);if(c)for(const p of c)worst=Math.min(worst,p.sep)}}return worst}})()")
    ok(apart()>-2,'tiles never overlap '+str(apart()))
    def drag(i,path,hold=60):
        bx=rk.nth(i).bounding_box();x,y=bx['x']+bx['width']/2,bx['y']+bx['height']/2;g.mouse.move(x,y);g.mouse.down()
        for tx,ty in path:
            for k in range(1,9): g.mouse.move(x+(tx-x)*k/8,y+(ty-y)*k/8);g.wait_for_timeout(16)
            x,y=tx,ty
        g.wait_for_timeout(hold);g.mouse.up()
    # pick a tile up, carry it over its neighbor and set it down: it stacks
    t0=rk.nth(0).bounding_box();t1=rk.nth(1).bounding_box()
    drag(0,[(t0['x']+t0['width']/2,t1['y']-90),(t1['x']+t1['width']/2,t1['y']-90),(t1['x']+t1['width']/2,t1['y']-t1['height']/2+4)],400);settle()
    sk=g.evaluate(f"(()=>{{const[a,b]={TOY}.tiles.map(t=>t.b);return[Math.abs(a.x-b.x),({bot})({{b:a}})-(b.y-b.hy)]}})()")
    ok(sk[0]<g.evaluate(TOY+".tiles[0].b.hx") and abs(sk[1])<3,'drop a tile on another and it stacks '+str(sk))
    # a tile can't be dragged into the table, and a hard toss stays inside the header and comes to rest
    t5=rk.nth(5).bounding_box();drag(5,[(t5['x']+20,t5['y']-60),(t5['x']+20,t5['y']+300)],300);settle()
    ok(all(x<FL+1.5 for x in bots()),'nothing goes below the table top '+str(bots()))
    t7=rk.nth(7).bounding_box();g.mouse.move(t7['x']+10,t7['y']+10);g.mouse.down();g.mouse.move(t7['x']-20,t7['y']-80,steps=4);g.wait_for_timeout(40);g.mouse.move(t7['x']+300,t7['y']-260,steps=2);g.mouse.up()
    g.wait_for_timeout(150);ok(g.evaluate(TOY+".running"),'a tossed tile keeps moving after you let go');ok(wide()<=0,'tossing never scrolls sideways')
    ok(settle(8000),'tossed tile comes to rest');Wd=g.evaluate("document.querySelector('#top>div').clientWidth")
    ok(g.evaluate(f"{TOY}.tiles.every(t=>t.b.x>0&&t.b.x<{Wd})") and all(x<FL+1.5 for x in bots()),'tossed tile lands inside the header');ok(apart()>-2,'still no overlaps '+str(apart()))
    # tilt the top of the phone away: every tile lies down where it is. Toward you: every tile stands up, stacks included
    tilt=lambda *v:[g.evaluate("v=>{const e=new Event('deviceorientation');e.beta=v;dispatchEvent(e)}",x) or g.wait_for_timeout(60) for x in v]
    tilt(60,50,40,20);settle();ok(all(downs()),'tilt away lays every tile down '+str(downs()));ok(apart()>-2,'lying stacks don\'t overlap '+str(apart()))
    ok(all(x<FL+1.5 for x in bots()),'lying tiles stay on the table')
    g.wait_for_timeout(1300);tilt(20,30,45,70);settle();ok(not any(downs()),'tilt toward stands every tile up '+str(downs()));ok(apart()>-2,'standing stacks don\'t overlap '+str(apart()))
    g.wait_for_timeout(1300);tilt(60,58,62,60,55);g.wait_for_timeout(300);ok(not any(downs()),'small wobbles are not a tilt')
    g.evaluate("()=>{const e=new Event('deviceorientation');e.beta=60;dispatchEvent(e)}")
    # the gust: every tile flies back to its place in the row, standing, with new faces
    g.locator('#bird').click();g.wait_for_timeout(150);rk.nth(0).click();ok(not downs()[0],'no knocking over during the gust')
    g.wait_for_timeout(2600);settle();ok(downs().count(True)==0,'gust stands them up');ok(not g.evaluate("document.querySelector('#bird').classList.contains('panic')"),'bird rests')
    gp=g.evaluate(f"{TOY}.tiles.map((t,i)=>[+(t.b.x-{TOY}.slot(i)).toFixed(2),+t.b.t.toFixed(4)])");ok(all(abs(x)<1 and abs(t)<.01 for x,t in gp),'gust puts every tile back in its place in the row '+str(gp))
    ok(all(abs(x-FL)<1.5 for x in bots()),'back on the table')
    ok(g.evaluate("[...document.querySelectorAll('#rack use')].every(u=>document.getElementById(u.getAttribute('href').slice(1)))"),'new tiles all draw')
    ok(g.evaluate("[...document.querySelectorAll('#rack .fr svg')].every(s=>s.getAttribute('aria-label')&&!s.getAttribute('aria-label').includes('undefined'))"),'new tiles named')
    ok(g.evaluate("[...document.querySelectorAll('#rack .tw')].every(t=>t.querySelector('.bk svg[aria-hidden]')&&t.querySelectorAll('.fr svg').length==1)"),'every tile has the bird back')
    # side to side: every tile turns around in place to show its bird back, the way the phone turned. Again, and they all show their faces
    gam=lambda *v:[g.evaluate("v=>{const e=new Event('deviceorientation');e.beta=60;e.gamma=v;dispatchEvent(e)}",x) or g.wait_for_timeout(60) for x in v]
    see=lambda i,c:g.evaluate(f"getComputedStyle(document.querySelectorAll('#rack .tw')[{i}].querySelector('{c}')).visibility")=='visible'
    backs=lambda:[see(i,'.bk') and not see(i,'.fr') for i in range(9)];faces=lambda:[see(i,'.fr') and not see(i,'.bk') for i in range(9)]
    xs=lambda:g.evaluate(f"{TOY}.tiles.map(t=>t.b.x)")
    x0=xs();g.wait_for_timeout(1300);gam(0,0);gam(10,25,45);g.wait_for_timeout(250)
    turn=g.evaluate(f"{TOY}.tiles.map(t=>{{const M=t.M||t.O,O=t.O;return M[0]*O[6]+M[1]*O[7]+M[2]*O[8]}}).filter(v=>Math.abs(v)>.3)");ok(turn and all(v>0 for v in turn),'tip right: they turn to the right '+str(turn))
    settle();ok(all(backs()),'tip right: every tile shows its bird back '+str(backs()))
    ok(max(abs(a-b) for a,b in zip(x0,xs()))<2 and not any(downs()),'they turn in place, still standing')
    ok(apart()>-2 and all(abs(x-FL)<1.5 for x in bots()),'no overlaps, on the table')
    g.wait_for_timeout(1300);gam(45,30,10,0);g.wait_for_timeout(250)
    turn=g.evaluate(f"{TOY}.tiles.map(t=>{{const M=t.M||t.O,O=t.O;return M[0]*O[6]+M[1]*O[7]+M[2]*O[8]}}).filter(v=>Math.abs(v)>.3)");ok(turn and all(v<0 for v in turn),'tip left: they turn to the left '+str(turn))
    settle();ok(all(faces()),'tip again: every tile shows its face '+str(faces()))
    # a tile lying face up flips over too, and one already showing its back waits for the rest
    rk.nth(4).click();settle();ok(downs()[4],'one tile lying down')
    g.wait_for_timeout(1300);gam(0,-20,-40);settle();ok(all(backs()) and downs()[4] and flips()[4],'a lying tile flips face down with the rest '+str(backs()))
    g.wait_for_timeout(1300);gam(-40,-30,-45,-35);g.wait_for_timeout(300);ok(all(backs()),'small side wobbles are not a flip')
    both0=lambda *v:[g.evaluate("([b,c])=>{const e=new Event('deviceorientation');e.beta=b;e.gamma=c;dispatchEvent(e)}",list(x)) or g.wait_for_timeout(60) for x in v]
    g.wait_for_timeout(1300);both0((88,30),(89,60),(89,-60),(88,-30));g.wait_for_timeout(300);ok(all(backs()),'passing straight up is not a flip');gam(-40)
    # held fairly upright, a shaky hand swings the raw side reading a lot. That alone must not spin the tiles (found in round 2)
    g.wait_for_timeout(1300);both0((68,0),(68,19),(68,-19),(68,19),(68,-19),(68,0));g.wait_for_timeout(300);ok(all(backs()),'a shaky hand at a reading angle is not a flip')
    # resting on its long edge, the front and back reading jumps around by itself. Nothing may happen
    d0=downs();g.wait_for_timeout(1300);both0((2,89),(178,89),(2,89),(178,89));g.wait_for_timeout(700);ok(downs()==d0 and all(backs()),'a phone resting on its long edge does not stand tiles up or lay them down '+str(downs()));gam(-40);g.wait_for_timeout(700)
    g.wait_for_timeout(1300);gam(-40,-20,0);settle();ok(all(faces()) and not flips()[4],'and back to faces')
    # tipping front or back swings the side reading too. That must stand lying tiles up, never flip them straight over
    both=lambda *v:[g.evaluate("([b,c])=>{const e=new Event('deviceorientation');e.beta=b;e.gamma=c;dispatchEvent(e)}",list(x)) or g.wait_for_timeout(60) for x in v]
    g.wait_for_timeout(1300);tilt(60,50,40,20);settle();ok(all(downs()) and not any(flips()),'all lying face up')
    g.wait_for_timeout(1300);both((20,0),(30,25),(45,-30),(70,50));settle();ok(not any(downs()) and all(faces()),'tip toward with a wild side reading stands them up, faces showing '+str(downs()))
    g.wait_for_timeout(1300);both((85,0),(86,30),(84,60),(85,10));g.wait_for_timeout(300);ok(all(faces()),'held straight up, a swinging side reading is not a flip')
    g.wait_for_timeout(1300);both((50,0),(60,15),(70,30),(78,45));g.wait_for_timeout(300);ok(all(faces()) and not any(downs()),'a side reading that moves while the phone tips forward is not a flip')
    ok(st()==before,'turning saves nothing')
    g.locator('#bird').click();g.wait_for_timeout(2600);settle();ok(downs().count(True)==0,'the gust stands them back up')
    # tilts and taps go by which way each tile really faces. A tile lying on its side lies down along its length when you tilt away
    TH=g.evaluate("[document.querySelector('#rack .fr').offsetHeight,document.querySelector('#rack .tp').offsetHeight]")
    g.evaluate(f"(()=>{{const T={TOY},b=T.tiles[8].b,h={TH[0]};b.t=Math.PI/2;b.x+=(h-2*b.hx)/2+1;b.y=T.floor-b.hx-.3;b.vx=b.vy=b.w=0;T.wake()}})()");settle()
    scr=lambda i:g.evaluate(f"(()=>{{const b={TOY}.tiles[{i}].b,c=Math.abs(Math.cos(b.t)),s=Math.abs(Math.sin(b.t));return[2*(c*b.hx+s*b.hy),2*(s*b.hx+c*b.hy)]}})()")
    sd=scr(8);ok(abs(sd[0]-TH[0])<2 and abs(sd[1]-g.evaluate("document.querySelector('#rack .fr').offsetWidth"))<2,'a tile can stand on its side '+str(sd))
    tilt(60,50,40,20);settle();sd=scr(8);ok(downs()[8] and abs(sd[0]-TH[0])<2 and abs(sd[1]-TH[1])<2,'tilt away lays a tile on its side down along its length '+str(sd))
    see=lambda i,c:g.evaluate(f"getComputedStyle(document.querySelectorAll('#rack .tw')[{i}].querySelector('{c}')).visibility")=='visible'
    rk.nth(2).click();settle();ok(flips()[2],'tap flips it face down')
    g.wait_for_timeout(1300);tilt(20,30,45,70);settle()
    ok(not downs()[2] and see(2,'.bk') and not see(2,'.fr'),'a face down tile stands up showing its bird back')
    ok(not downs()[3] and see(3,'.fr') and not see(3,'.bk'),'a face up tile stands up showing its face')
    ok(apart()>-2 and all(x<FL+1.5 for x in bots()),'still on the table, no overlaps '+str(apart()))
    ok(st()==before,'the game saves nothing');rk.nth(0).click();ok(downs()[0],'can play again')
    # off the title screen the toy stops, and coming back it still works
    g.evaluate("location.hash='#tiles'");g.wait_for_timeout(200);ok(not g.evaluate(TOY+".running"),'toy stops when the header is hidden')
    g.evaluate("location.hash='#learn'");g.wait_for_timeout(300);settle();rk.nth(3).click();g.wait_for_timeout(100);ok(downs()[3],'toy works after coming back')
    g.emulate_media(reduced_motion='reduce');rk.nth(4).click();ok(downs()[4],'tap works with reduced motion');g.locator('#bird').click();g.wait_for_timeout(900);settle();ok(downs().count(True)==0,'gust works with reduced motion');g.emulate_media(reduced_motion='no-preference')
    # typed names can't flip the text direction
    setst({'names':['\u202eAnn','','','']},'#score');ok(g.input_value('#nm0')=='Ann','bidi stripped')
    # the app open twice: a tap in one copy keeps what the other copy saved
    # (WebKit sends no storage events between pages opened as files, so this runs on Chromium. Checked by hand on http in both.)
    if ENGINE=='chromium': setst({},'#learn');g3=cx.new_page();g3.goto(U+'#score');g3.fill('#nm0','Zed');g.wait_for_timeout(200);tick();click('#learn .go');ok(st()['names'][0]=='Zed','two copies keep each other\'s changes');g3.close()
    # What's new shows the version from package.json, and the offline copy never stores the redirecting address
    ver=json.loads((HERE.parent/'package.json').read_text(encoding='utf-8'))['version'];ok(f'version {ver}' in g.inner_text('#news summary'),'whats new version')
    sw=[l for l in (HERE.parent/'dist'/'sw.js').read_text(encoding='utf-8').splitlines() if l.startswith('const FILES=')][0];ok("'./index.html'" not in sw and "'./'" in sw and 'icon-192.png' in sw and '/*ICONS*/' not in sw,'sw files '+sw)
    g.set_viewport_size({'width':320,'height':640});setst({'log':[{'d':[20000,-20000,0,0]}]*3,'names':['WWWWWWWWWWWWWWWW']*4},'#score');click('#hist summary');g.evaluate("document.querySelector('#news').open=true");ok(wide()<=0,'history and news fit at 320');g.set_viewport_size({'width':390,'height':844})
    # 12. reset: two separate taps, and a quick double tap never counts as both
    g.emulate_media(color_scheme='light');setst({'les':4},'#score');g.evaluate("()=>{const b=document.querySelector('#reset');b.click();b.click()}");ok(st()['les']==4,'double tap reset does not erase')
    setst({'les':4,'names':['Ann','','','']},'#score');tick();click('#reset');ok(st()['les']==4,'reset asks first');tick();click('#reset');g.wait_for_timeout(100);ok(g.inner_text('#learn h2')=='The goal' and st() is None,'reset')
    # ---- 13. from the 13 agent sweep (1.13.0): a check for each bug fixed
    T=lambda s='#play':g.inner_text(s)
    # "Already playing" asks how many are playing, so a 3 player table never gets 4 player steps later
    setst({},'#play');tap('Already playing');ok(g.inner_text('#play h2')=='How many are playing?' and st()['node']=='t0','already playing asks the player count');tap('3 players');ok(st()['node']=='t' and st()['np']==3,'and then goes to the game')
    # Start over needs two taps
    tap('Start over');ok(st()['node']=='t' and 'Tap again to start over' in T(),'start over asks first');tap('Back one step');ok('Tap again' not in T(),'another button cancels it')
    tap('3 players');tap('Start over');tap('Tap again to start over');ok(st()['node']=='start','second tap starts over')
    # not East: told to wait for East's first throw
    setst({'node':'e','np':4},'#play');tap('No');ok(st()['node']=='e2' and 'East just throws one away' in T(),'not East: wait for the first throw');tap('OK, East threw');ok(st()['node']=='t','then on to the game')
    # someone else won: the Score tab must not use my own hand or last game's points
    setst({'node':'t','np':4,'goal':'pairs','val':35,'jok':'n','how':'m'},'#play');tap('Someone won');s=st();ok(s['node']=='w2' and s['val']==0 and s['jok']=='u' and s['how']=='u','someone else won: nothing filled in from my hand, and neither Jokers nor how they won is answered '+str([s['val'],s['jok'],s['how']]))
    tap('See who pays');g.wait_for_timeout(450);ok('Pick what the winning hand is worth first' in T('#res') and '?' in T('#res') and 'no points chosen yet' in T('#uses'),'the Score tab asks for the points')
    click('[data-k=won][data-v="0"]');click('[data-k=threw][data-v="1"]');tick();click('#addWin');ok(len(st()['log'])==0 and 'Choose what the hand is worth first' in T('#note'),'no game is saved without points')
    click('[data-k=val][data-v="50"]');tick();click('#addWin');ok(len(st()['log'])==0 and 'How did they win' in T('#note'),'nor before “How did they win?” is answered: it is never pre-set '+T('#note'));click('[data-k=how][data-v=d]');click('[data-k=threw][data-v="1"]');tick();click('#addWin');ok(len(st()['log'])==0 and 'Jokers' in T('#note'),'nor before the Jokers question is answered: it is never pre-set to Yes '+T('#note'));click('[data-k=jok][data-v="y"]');tick();click('#addWin');s=st();ok(len(s['log'])==1 and s['log'][0]['d']==[200,-100,-50,-50],'then it saves '+str(s['log']))
    ok(s['node']=='n1','after the game is saved the Play tab moves on, so it cannot be saved twice')
    # I won with a hand I aimed for: the points come from it
    setst({'node':'w1','np':4,'goal':'family','how':'p','val':35,'rack':X('D5x3 B8x3 C1x3 rx3 Ex2'),'up':[]},'#play');tap('All good');s=st();ok(s['val']==25 and s['how']=='p' and s['jok']=='n','my own win fills the points '+str([s['val'],s['how'],s['jok']]))
    # it doesn't win after all: ask whose hand it was and whether tiles were shown
    tap('It doesn’t win after all');ok(st()['node']=='wx' and 'show any of their tiles' in T(),'a wrong win asks if tiles were shown');tap('The tiles stayed hidden');ok(st()['node']=='wh' and 'don’t pick again' in T() and 'It was me, and I already had 14 tiles before that' in T(),'hidden tiles: no harm done, and the picker is told not to pick again');tap('OK');ok(st()['node']=='t','hidden tiles: play on')
    setst({'node':'wx','np':4},'#play');tap('someone else’s hand');ok(st()['node']=='wy' and 'You’re out' not in T() and 'If 3 hands are dead' in T(),'someone else’s wrong win does not put me out');tap('OK, play on');ok(st()['node']=='t','play on')
    setst({'node':'wx','np':2},'#play');tap('someone else’s hand');ok('nobody to play against' in T(),'2 players: the game ends');tap('OK');ok(st()['node']=='o1','and goes to game over')
    setst({'node':'wx','np':4},'#play');tap('it was my hand');ok(st()['node']=='x2','my own wrong win: I am out')
    # dead hands by player count, and the C hand line is gone
    for np,want in [(4,'If 3 hands are dead'),(3,'If 2 hands are dead'),(2,'nobody to play against')]:
        setst({'node':'x2','np':np},'#play');ok(want in T() and ('before your hand died' in T() or np==2),f'dead hand text for {np} players')
    setst({'node':'x2','np':2},'#play');tap('OK');ok(st()['node']=='o1','2 players: a dead hand ends the game')
    setst({'node':'x1','np':4},'#play');ok('for a C hand' not in T() and 'fits no X hand' in T(),'a face-up group does not kill a hand just for a C hand')
    # a wrong tile name and "Mahjong" has its own way to the right payment
    setst({'node':'w3','np':4,'my':'d','goal':'kongs','val':60,'rack':X('D3x4 B8x4 C1x4 rx2'),'up':[]},'#play');tap('named wrong');s=st();ok(s['node']=='wn' and s['how']=='m' and s['val']==25,'wrong name path sets the payment '+str([s['node'],s['how'],s['val']]));tap('See who pays');g.wait_for_timeout(450);ok('Whoever said the wrong name pays' in T('#res') and '100' in T('#res'),'and the Score tab shows 4 times the points')
    setst({'node':'w3','np':4,'my':'p'},'#play');ok('named wrong' not in T(),'no wrong name path for a picked tile')
    setst({'node':'wn','np':4,'how':'m','hist':['w1','w3']},'#play');tap('That’s not what happened');ok(st()['node']=='w3' and st()['how']=='u','backing out of the wrong name path')
    setst({'node':'wx','np':4,'hist':['w2']},'#play');tap('The thrown tile was named wrong');ok(st()['node']=='wn' and 'A player said' in T(),'a wrong name can be reported after “Mahjong” too, in words that fit any player');tap('That’s not what happened');ok(st()['node']=='wx','and backing out returns there')
    setst({'np':4,'how':'m','val':25,'won':0,'threw':1},'#score');tick();click('#addWin');ok(st()['how']=='u' and len(st()['log'])==1,'a wrong name payment does not stick for the next game')
    # nobody won: the game over step points to the Score tab, and the scoreboard says what to tap
    setst({'node':'o1','np':4,'won':2,'threw':1},'#play');ok('Nobody won' in T(),'game over says how to score it');tap('Open the Score tab');g.wait_for_timeout(450);s=st();ok(s['won']==-1 and 'Tap “Nobody won” below' in T('#note'),'the Score tab arrives with nobody lit')
    click('[data-s=draw]');s=st();ok(len(s['log'])==1 and s['node']=='n1','nobody won is saved, and the Play tab moves on')
    # typed points out of range are no choice at all (600 used to score 60)
    setst({'np':4,'val':25},'#score');g.fill('#own','600');ok(st()['val']==0 and '?' in T('#res') and 'from 1 to 500' in T('#ownNote'),'600 is not 60');click('[data-k=val][data-v="30"]');ok(st()['val']==30 and T('#ownNote').strip()=='' and g.input_value('#own')=='','a preset clears the error')
    g.fill('#own','77');ok(st()['val']==77,'a good typed value still works')
    g.set_viewport_size({'width':320,'height':640});setst({'np':4,'log':[{'d':[20000,-20000,0,0]}]*6,'names':['Ann','Ben','Cy','Di']},'#score');ok(wide()<=0,'totals of 100,000 fit at 320 '+str(wide()));g.set_viewport_size({'width':390,'height':844})
    setst({'np':3,'sn':4,'log':[{'d':[25,-25,0,0]}]},'#score');ok('started for 4 players, but the game on the Play tab has 3' in T('#cntNote'),'a scoreboard for another number of players says so')
    # the table picture turns with the game: with 2 or 3 players the empty chairs move
    setst({'node':'n0','np':4},'#play');tap('3 players');ok(st()['gm']==0,'set-up starts the game count')
    lab=lambda:g.get_attribute('#play svg[aria-label^="Table"]','aria-label')
    setst({'node':'s2','np':3,'gm':0},'#play');ok('North' not in lab() and 'The seat to East’s left is empty' in lab(),'game 1: the empty chair is on East’s left '+lab())
    setst({'node':'w2','np':3,'gm':0},'#play');tap('Play again');ok(st()['gm']==1 and st()['node']=='n1','next game counted');ok('The seat across from East is empty' in lab() and 'West to East’s left' in lab(),'game 2: the empty chair is across from East '+lab())
    tap('Back one step');ok(st()['gm']==0,'back takes the count back')
    setst({'node':'s4','np':2,'gm':1},'#play');ok('South to East’s left' in lab() and 'seats to East’s right and across from East are empty' in lab(),'2 players, game 2 '+lab())
    setst({'node':'n1','np':3,'gm':-1},'#play');ok(g.locator('#play .felt').count()==0,'no empty green box when the seats are not known')
    setst({'node':'s4','np':4,'gm':5},'#play');ok('East at the bottom, South to East’s right, West across from East, North to East’s left.' in lab(),'4 players never change '+lab())
    # wording
    setst({'node':'s6','np':3},'#play');ok('first the bottom tile of the 2nd stack' in T(),'3 players: which tile is next in line');setst({'node':'s6','np':2},'#play');ok('first the top tile of the 2nd stack' in T(),'2 players: which tile is next in line')
    setst({'node':'dy','np':2},'#play');ok('misses a turn' not in T() and 'the other player goes' in T() and 'Check it really is the tile that was named' in T(),'call step for 2 players, and check the tile')
    setst({'node':'w2','np':2},'#play');ok('Everyone' not in T() and 'double the hand’s points' in T(),'2 player game over wording');setst({'node':'w2','np':4},'#play');ok('pays double again' in T(),'the no Jokers double is said at game over')
    setst({'node':'w1','np':4},'#play');ok('a run like 1 2 3' in T(),'the win checklist rules out a Joker in a run')
    setst({'node':'s2','np':4},'#play');ok('the long holder' in T(),'a rack is explained');setst({'node':'s4','np':4},'#play');ok('again' not in T(),'no "again" on the wall break in later games')
    setst({'node':'dn3','np':4},'#play');ok('very last tile' not in T(),'C hand call wording')
    setst({'les':7},'#learn');ok('Once you swap for a Joker or throw a tile' in T('#learn'),'lesson 8 matches the call step')
    setst({'tab':'all'},'#hands');ok('both made of tiles from outside that suit' in T('#hands'),'Long Straight says both are outside the suit')
    # the hand finder
    setst({'node':'s7','np':3,'tab':'mine','rack':X('D5x3 B8x4 C1x4 r N E')},'#hands');ok('trading' not in T('#hands') and 'time to discard' in T('#hands'),'no trading talk with 3 players')
    setst({'node':'s7','np':4,'tab':'mine','rack':X('D5x3 B8x4 C1x4 r N E')},'#hands');ok('While you’re trading' in T('#hands'),'trading talk with 4 players')
    # a Joker in my own face-up group can be traded for the real tile on my rack (this used to say "1 to go")
    setst({'node':'m2','np':4,'tab':'mine','rack':X('D5 D5 J D5 B8x3 C1x3 r r E E'),'up':[1,1,1]},'#hands')
    # it is not Mahjong until the trade is made at the table, so the finder says to swap first (round 2: it used to say “That’s Mahjong!”)
    ok('Almost! Swap first' in T('#hands') and 'That’s Mahjong' not in T('#hands') and '5 Dot' in T('#hands') and g.locator('[data-win]').count()==0,'a win that needs a swap for my own face-up Joker says to swap first')
    setst({'node':'m2','np':4,'tab':'mine','goal':'family','rack':X('D5 D5 J D5 B8x3 C1x3 r r E E'),'up':[1,1,1]},'#play');ok('Swap first' in T('#play') and 'fix your tiles in the Hands tab' in T('#play'),'the goal box on the Play tab says to swap first')
    g.evaluate("location.hash='#hands'");g.wait_for_timeout(450);g.locator('#hands .go[data-swp]').click();g.wait_for_timeout(450);s=st()
    ok(s['rack'][:4]==['D5','D5','D5','J'] and s['up'][:4]==[1,1,1,0] and 'That’s Mahjong' in T('#hands') and 'Swap first' not in T('#hands'),'“I made the swap” puts the real tile in the group and the Joker in the hidden tiles '+str(s['rack'][:4]))
    ok('This is how the tiles group' in T('#hands') and 'Back to the game to say' in T('#hands'),'a win shows the grouping, and in a game it goes back to the game');g.locator('[data-win]').click();g.wait_for_timeout(450);s=st()
    ok(g.evaluate("location.hash")=='#play' and s['node']=='wq' and s['goal']=='family','the finder’s win asks how the last tile came, since that decides who pays '+str([s['node'],s['goal']]))
    tap('Joker swap');s=st();ok(s['node']=='w1' and s['my']=='p','a Joker swap counts as picked '+str([s['node'],s['my']]))
    setst({'node':'m2','np':4,'tab':'mine','rack':X('D5x3 B8x3 C1x3 rx3 Ex2'),'up':[]},'#hands');g.locator('[data-win]').click();g.wait_for_timeout(450);tap('Someone threw it');ok(st()['node']=='w0','a thrown tile goes to the thrown tile check');g.wait_for_timeout(450);g.locator('#play [data-back]').last.click();g.wait_for_timeout(450);g.locator('#play [data-back]').last.click();g.wait_for_timeout(450);ok(st()['node']=='m2','and backing out returns to the turn')
    setst({'node':'e1','np':4,'tab':'mine','rack':X('D5x3 B8x3 C1x3 rx3 Ex2'),'up':[]},'#hands');g.locator('[data-win]').click();g.wait_for_timeout(450);ok(st()['node']=='w1' and st()['my']=='p','East’s first hand needs no question: nothing has been thrown yet')
    setst({'node':'w1','np':4,'tab':'mine','rack':X('D5x3 B8x3 C1x3 rx3 Ex2'),'up':[]},'#play')
    tap('Check my tiles');g.wait_for_timeout(450);ok('Checking a win?' in T('#hands'),'checking a win says to tap in all 14 tiles')
    setst({'node':'w1','np':4,'tab':'mine','rack':X('D5x3 B8x4 C1x4 r N E')},'#hands');ok('don’t make a hand on the list' in T('#hands') and 'time to discard' not in T('#hands'),'a failed win check does not say to discard')
    setst({'node':'start','np':4,'tab':'mine','rack':X('D5x3 B8x3 C1x3 rx3 Ex2')},'#hands');ok('See who pays' in T('#hands') and g.locator('[data-win]').count()==0,'outside a game the win goes to the Score tab')
    setst({'node':'t','np':4,'tab':'mine','rack':X('D5x3 B8x3 C1x3 rx3 Ex2')},'#hands');g.locator('[data-win]').click();g.wait_for_timeout(450);ok(st()['node']=='wq','a win found while waiting asks how the tile came');tap('Someone threw it');ok(st()['node']=='w0','and a thrown tile goes to the thrown tile check')
    # 13 tiles and one to go: every tile that finishes it is listed
    setst({'tab':'mine','rack':X('D5x3 B8x3 C1x3 r r E E')},'#hands');ok('Any one of these tiles finishes it' in T('#hands') and g.locator('#hands article').first.locator('.tiles').last.locator('svg').count()==3,'all the finishing tiles are listed')
    # marks are cleared with the tiles
    setst({'node':'n1','np':4,'rack':X('D5x3 B8'),'up':[1,1,1,0]},'#play');tap('Next');s=st();ok(s['rack']==[] and s['up']==[],'a new game clears the face-up marks too')
    setst({'tab':'mine','rack':X('D5x3 B8'),'up':[1,1,1,0]},'#hands');click('[data-rk=clear]');ok(st()['up']==[],'clear all clears the marks')
    setst({'tab':'mine','rack':X('D5x3 B8'),'up':[0,0,0,1]},'#hands');click('[data-rk=undo]');click('[data-add=B8]');ok(sum(st()['up'])==0 and st()['rack'][-1]=='B8' and g.locator('#mine .fl').count()==0,'undo takes the mark with the tile '+str(st()['up']))
    setst({'node':'m1','np':4,'goal':'family','rack':X('D5x3 B8x4 C1x4 r'),'up':[1,1]},'#play');ok('Finish marking your face-up group' in T() and 'don’t fit this hand any more' not in T(),'unfinished marks are not blamed on the hand')
    setst({'tab':'all','goal':'pairs','rack':X('D5x4 B8x4 C1x4 r'),'up':[1,1,1]},'#hands');ok('don’t fit this hand' in T('#hands'),'aiming at a hand the face-up tiles rule out is flagged')
    setst({'tab':'card','mine':[{'id':'mspace1','name':'   ','x':'X','v':25,'sh':0,'g':[{'s':'1','n':3,'c':0},{'s':'2','n':3,'c':0},{'s':'3','n':3,'c':0},{'s':'4','n':3,'c':0},{'s':'5','n':2,'c':0}]}]},'#hands');ok(g.inner_text('#hands article h3').strip()!='','a name that is only spaces falls back to the hand')
    setst({'node':'s7','np':4,'ed':{'id':'mhalf1','name':'Half','x':'X','v':25,'sh':0,'g':[{'s':'1','n':3,'c':0}],'pn':3,'pc':0}},'#play');tap('Find my best hand');g.wait_for_timeout(450);ok(st()['ed'] is not None and st()['ed']['name']=='Half','a half typed My card hand is kept')
    # the second tap of a double tap on a button that opens another tab must not land on that tab
    setst({'node':'s7','np':4,'rack':[]},'#play');tick();g.evaluate("()=>{document.querySelector('[data-n=\"#hands\"]').click()}");g.wait_for_timeout(60);g.evaluate("()=>{const b=document.querySelector('[data-add=D1]');if(b)b.click()}");ok(st()['rack']==[],'the second tap of a double tap adds no tile');g.wait_for_timeout(400);click('[data-add=D1]');ok(st()['rack']==['D1'],'a later tap works')
    # an address the app doesn't know leaves you where you were
    setst({'node':'s7','np':4},'#play');g.evaluate("location.hash='#nope'");g.wait_for_timeout(100);tap('ready to trade');ok(not g.is_hidden('#play') and st()['node']=='c1','a junk address does not throw you to Learn')
    # saved data edited to break things never leaves a blank screen
    for v in ['{"rack":[{"toString":1,"valueOf":2}]}','{"mine":[{"g":[{"s":"1","n":3}],"x":{"toString":1}}]}','{"names":[{"toString":1}],"pname":{"a":1}}']:
        setst(v,'#hands');ok(g.evaluate("[...document.querySelectorAll('main>section')].filter(s=>!s.hidden&&s.textContent.trim().length>20).length")==1,'hostile saved data '+v)
    # layout
    g.set_viewport_size({'width':320,'height':640});setst({},'#tiles');hh=g.evaluate("[...document.querySelectorAll('.guide button')].map(b=>b.getBoundingClientRect().height)");ok(min(hh)>=44,'Tiles tab buttons are 44 tall at 320 '+str(round(min(hh))))
    setst({'q':0},'#learn');g.locator('[data-a]').first.click();g.wait_for_timeout(300);bb=g.evaluate("(()=>{const r=document.querySelector('[data-q=next]').getBoundingClientRect(),n=document.querySelector('nav').getBoundingClientRect();return [r.bottom,n.top]})()");ok(bb[0]<=bb[1]+1,'the quiz Next button is not under the tab bar at 320x640 '+str(bb));g.set_viewport_size({'width':390,'height':844})
    ok(g.evaluate("getComputedStyle(document.querySelector('#rack')).isolation")=='isolate','title tiles cannot draw over a popup')
    g.emulate_media(color_scheme='dark');setst({},'#play');ok(g.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--warn').trim()")=='#ffa79b','the warning colour is readable in dark');g.emulate_media(color_scheme='light')
    # tilt read from where gravity points: a tip toward you with a twist of the wrist stands the tiles up (it used to flip them over),
    # and with the phone held nearly upright a real lean to the side still turns them
    setst({},'#learn');g.wait_for_timeout(600);tilt(60,50,40,20);settle();ok(all(downs()),'lying down for the twist check')
    g.wait_for_timeout(1300);both0((35,0),(36,0),(38,-1),(44,-5),(52,-12),(59,-24),(64,-41),(65,-56),(66,-64));settle();ok(not any(downs()) and all(faces()),'a tip toward you with a twist stands them up, faces showing '+str(downs()))
    g.wait_for_timeout(1300);both0((80,0),(75.9,44.6),(67.7,62.7),(58.5,70.6),(49,74.7));settle();ok(all(backs()) and not any(downs()),'held nearly upright, a real lean to the side turns them '+str(backs()))
    # 14. round 2 of the sweep (1.13.0): one check for each thing it found
    g.set_viewport_size({'width':390,'height':844})
    setst({'node':'start','np':4},'#play');ok('Clear all' in T() and 'Anyone can read the Starter hands' in T(),'the first step says how to share one phone')
    setst({'node':'t','np':4,'hist':['t0']},'#play');ok('East goes first' in T(),'right after the deal the waiting step says East goes first');tap('Nobody has thrown a tile yet');ok(st()['node']=='e','and has a way to East’s first turn')
    setst({'node':'t','np':4,'hist':['m3']},'#play');ok('Nobody has thrown a tile yet' not in T(),'later in the game that button is gone')
    setst({'node':'m1','np':2},'#play');ok('the other player just threw' in T() and 'everyone' not in T() and 'where the deal or the last pick left off' in T(),'2 players: picking a tile does not talk about “everyone”')
    setst({'node':'dy','np':4},'#play');ok('Nobody else can see their faces' in g.inner_html('#play'),'the face up picture does not say “the others” for 2 players')
    setst({'node':'m2','np':4},'#play');ok('A dead hand’s face-up groups count too' in T(),'the swap step covers a dead hand’s groups')
    setst({'node':'x2','np':4},'#play');ok('stand them back up' in T() and 'skip your turns' in T() and 'The game is over. Next game' in T('#play .opts'),'a dead hand is told what to do with shown tiles, and the button to the next game says the game is over')
    setst({'node':'wy','np':4},'#play');ok('stand their tiles back up' in T() and 'skips their turns' in T(),'someone else’s dead hand: the same')
    for np,w in [(4,'the old East is now North'),(3,'the empty chair stays where it is'),(2,'you just take turns')]:
        setst({'node':'n1','np':np,'gm':1},'#play');ok(w in T() and 'ends up somewhere new' not in T(),f'East moves, {np} players: says what happens to the other winds')
    setst({'q':10},'#learn');g.locator('[data-a]').first.click();g.wait_for_timeout(300);ok('With 2 players, a dead hand just ends the game' in g.inner_text('#learn'),'the quiz answer about a dead hand covers 2 players')
    # a wrong “Mahjong”: what to do next depends on whose turn it is and on how many play
    setst({'node':'w3','np':4,'my':'d','hist':['t','m1','d1','w0','w1']},'#play');tap('No, they stayed');ok('It’s your turn, so pick as usual' in T(),'thrown tile, my own turn: I pick');tap('OK, my turn');ok(st()['node']=='m1','and go to my turn, so the pick is not skipped')
    setst({'node':'w3','np':4,'my':'d','hist':['t','d1','w0','w1']},'#play');tap('No, they stayed');ok('If it’s your turn, pick as usual. If not, wait for your turn' in T(),'thrown tile, turn not known: both cases are said');tap('OK');ok(st()['node']=='t','and back to waiting')
    setst({'node':'w3','np':2,'my':'d','hist':['t','d1','w0','w1']},'#play');tap('No, they stayed');ok('It’s your turn, so pick as usual' in T() and 'wait for your turn' not in T(),'2 players: after the other player’s throw it is always my turn');tap('OK, my turn');ok(st()['node']=='m1','2 players: on to my turn')
    setst({'node':'w3','np':4,'my':'p','hist':['t','m1','w1']},'#play');tap('No, they stayed');ok('Don’t pick a tile now' in T(),'a win claimed after a pick, a call or a swap: don’t pick now')
    setst({'node':'wh','np':4,'hist':['t','w2','wx']},'#play');ok('they don’t pick again' in T(),'hidden tiles: the player who had picked does not pick again');tap('It was me');ok(st()['node']=='m2','and has a way on with their turn')
    setst({'node':'wn','np':2,'hist':['w1','w3']},'#play');ok('pays you 4 times' in T() and 'Nobody else pays' not in T() and 'It isn’t a real win' in T(),'wrong name with 2 players: no “Nobody else pays”')
    setst({'node':'wn','np':4,'hist':['w2','wx']},'#play');ok('A player said' in T() and 'pays them 4 times' in T() and 'Nobody else pays' in T(),'wrong name reported by someone else: words that fit any player')
    # the Score tab's own "how did they win" buttons no longer change the steps of my own claim
    setst({'node':'w1','np':4,'my':'d','how':'d','hist':['t','d1','w0']},'#score');click('[data-k=how][data-v="p"]');g.evaluate("location.hash='#play'");g.wait_for_timeout(450);tap('Oops');ok('named wrong' in T('#play .opts'),'tapping around on the Score tab does not change the steps of a claim')
    # a new game clears the hand finder, and "Back one step" right after puts it back
    setst({'node':'n1','np':4,'gm':1,'goal':'family','rack':X('D5x3'),'up':[0,0,0]},'#play');g.locator('#play .opts .go').click();g.wait_for_timeout(450);ok(st()['rack']==[] and st()['goal']=='','the next game clears the finder')
    g.locator('#play [data-back]').last.click();g.wait_for_timeout(450);s=st();ok(s['node']=='n1' and len(s['rack'])==3 and s['goal']=='family','back one step puts the tiles and the goal back '+str([s['node'],s['rack'],s['goal']]))
    # the goal hand at the bottom of the Play tab can be hidden, for a shared phone
    setst({'node':'m1','np':4,'goal':'family'},'#play');ok('Aiming for Big Family' in T(),'the goal hand shows');click('[data-gh]');ok('Your goal hand is hidden' in T() and 'Big Family' not in T() and st()['gh']==1,'the goal hand can be hidden')
    g.reload();g.wait_for_timeout(300);ok('Your goal hand is hidden' in T(),'and stays hidden after a reload');click('[data-gh]');ok('Aiming for Big Family' in T() and st()['gh']==0,'and shown again')
    setst({'goal':'family','tab':'all','rack':X('D5x2 B8'),'up':[1,1,0]},'#hands');ok('Finish marking your face-up group' in T('#hands') and 'don’t fit this hand' not in T('#hands'),'a half marked group is not called a hand that no longer fits')
    setst({'node':'m2','np':4,'tab':'mine','rack':X('D5x3 B8x3 C1x3 r r E E'),'up':[]},'#hands');ok('A Joker only counts if you pick it yourself or get it with a Joker swap' in T('#hands'),'the list of finishing tiles says a Joker can’t be called')
    setst({'node':'w1','np':4,'tab':'mine','rack':X('D5x3')},'#hands');ok('If it isn’t your tiles as they are right now, tap “Clear all”' in T('#hands'),'checking a win asks if the list is really your tiles')
    # one tap in the finder reads out only what changed, not the whole how-to box again
    setst({'node':'dy','np':4,'rack':X('D5x3 B8x4'),'tab':'all'},'#play');tap('Show the app my face-up group');g.wait_for_timeout(450);g.locator('#hands [data-add]:not([disabled])').first.click();g.wait_for_timeout(200)
    say=g.evaluate("document.getElementById('say').textContent");ok(say and 'Make this list match' not in say and len(say)<120,'a tile tap reads out only the part that changed: '+say[:80])
    # Score tab
    setst({'np':4},'#score');g.fill('#own','77');ok(st()['val']==77,'typed points are used');g.fill('#own','7');g.fill('#own','');ok(st()['val']==0 and 'Pick what the winning hand is worth first' in T('#res'),'an emptied points box means no points are chosen')
    ok(g.evaluate("getComputedStyle(document.querySelector('#res .small')).color")=='rgb(255, 255, 255)','the note in the green box is white, so it can be read')
    g.fill('#own','2.5');ok(st()['val']==0 and 'whole number' in T('#ownNote'),'half points are refused');click('[data-k=val][data-v="25"]');ok(T('#ownNote').strip()=='' and st()['val']==25,'picking a value clears the red line')
    g.fill('#own','900');ok('whole number' in T('#ownNote'),'too many points are refused');g.fill('#own','');ok(T('#ownNote').strip()=='','emptying the box clears the red line')
    setst({'np':4,'val':25,'won':0,'threw':1,'how':'d','jok':'n'},'#score');click('#addWin');s=st();ok(len(s['log'])==1 and s['log'][0]['d']==[200,-100,-50,-50] and s['val']==0 and s['jok']=='u' and 'Pick what the winning hand is worth first' in T('#res') and 'Saved' in T('#note'),'after a game is saved the next game’s points start as not chosen '+str([s['val'],s['jok']]))
    setst({'node':'o1','np':4,'val':50,'how':'p'},'#play');tap('Open the Score tab');g.wait_for_timeout(450);ok('Nobody won that game, so nobody pays' in T('#res') and st()['val']==0,'after the tiles ran out the green box says nobody pays, not the last game’s numbers')
    click('[data-k=val][data-v="25"]');ok('Nobody won that game' not in T('#res'),'and the note goes once points are picked')
    setst({'np':3,'sn':4,'log':[{'d':[75,-25,-25,-25]}]},'#score');ok('These payments are for 4 players' in T('#res'),'a scoreboard started for another number of players says so at the top')
    setst({'np':2},'#score');ok('the other player gives' in T('#scIntro') and 'going around' not in T('#nmHint') and 'a dead hand ends the game' in T('#scFoot') and 'Nobody else pays' not in T('#scFoot'),'Score tab wording for 2 players')
    click('[data-k=how][data-v="m"]');ok('Nobody else pays' not in T('#howNote') and 'East pays South 4 times' in T('#howNote'),'wrong name note for 2 players')
    setst({'np':4},'#score');ok('the others give' in T('#scIntro') and 'a dead hand still pays' in T('#scFoot'),'and for 4')
    setst({'np':4,'gm':2,'log':[{'d':[0,0,0,0]}]},'#score');ok('Player 3 (East now)' in T('#players'),'a game played but never scored still moves East on the Score tab')
    setst({'np':4,'gm':0,'log':[{'d':[0,0,0,0]},{'d':[0,0,0,0]}]},'#score');ok('Player 3 (East now)' in T('#players'),'and a scoreboard kept without the Play tab still counts its own games')
    # new saved fields are kept, and damaged ones are cleaned
    setst({'np':4,'my':'d','gh':1,'pgm':'ABCD:3','pn':'ABCD'},'#score');click('[data-k=val][data-v="30"]');s=st();ok([s['my'],s['gh'],s['pgm'],s['pn']]==['d',1,'ABCD:3','ABCD'],'new saved fields survive '+str([s['my'],s['gh'],s['pgm'],s['pn']]))
    setst({'np':4,'my':'<b>','gh':'x','pgm':'<img>','pn':5},'#score');click('[data-k=val][data-v="30"]');s=st();ok([s['my'],s['gh'],s['pgm'],s['pn']]==['p',1,'',''],'damaged ones are cleaned '+str([s['my'],s['gh'],s['pgm'],s['pn']]))
    # "Start over" forgets a first tap after a while
    setst({'node':'m1','np':4},'#play');click('[data-so]');ok('Tap again to start over' in T(),'start over asks twice');g.wait_for_timeout(15600);ok('Tap again to start over' not in T() and st()['node']=='m1','“Start over” forgets the first tap after 15 seconds')
    # 15. round 3 of the sweep (1.13.0): one check for each thing it found
    WIN=X('D5x3 B8x3 C1x3 rx3 Ex2')
    # round 15: on "East moves" the tiles in the hand finder are last game's, so the goal hand box says nothing about them
    setst({'node':'t','np':4,'hist':[],'goal':'family','rack':WIN,'up':[]},'#play');a1=T('#play');setst({'node':'n1','np':4,'gm':1,'hist':['t','w2'],'goal':'family','rack':WIN,'up':[]},'#play');a2=T('#play')
    ok('This uses the tiles you tapped' in a1 and 'This uses the tiles you tapped' not in a2 and 'East moves' in a2,'the goal hand box does not talk about last game’s tiles on “East moves”')
    def back(): tick();g.locator('#play .row [data-back]').first.click()
    # East's wrong Mahjong on the dealt hand: East has 14 tiles and must not pick
    setst({'node':'e1','np':4,'hist':['e']},'#play');tap('I already have a winning hand');tap('All good');tap('It doesn’t win after all');tap('The tiles stayed hidden')
    ok('are East and have not thrown the first tile' in T() and 'It was me. On with my turn, no picking' in T(),'East’s wrong Mahjong on the dealt hand: told not to pick');tap('It was me. On with my turn');ok(st()['node']=='m2','and goes on to the rest of the turn, not to “Pick a tile”')
    # a wrong claim after a tile was already called for a group this turn: no picking either
    setst({'node':'w1','np':4,'my':'d','hist':['t','m1','d1','d2','dy','m2','wq','w0']},'#play');tap('Oops, not quite');tap('No, they stayed hidden');ok('so don’t pick' in T() and 'pick as usual' not in T(),'after a called group, a wrong claim does not say to pick');tap('OK, on with my turn');ok(st()['node']=='m2','and goes on with the turn')
    setst({'node':'w1','np':4,'my':'d','hist':['t','m1','d1','w0']},'#play');tap('Oops, not quite');tap('No, they stayed hidden');ok('pick as usual' in T(),'before picking, a wrong claim on a thrown tile still says to pick as usual')
    # "That's not what happened" and Back put the win back the way it was
    setst({'node':'w1','np':4,'goal':'family','my':'d','hist':['t','m1'],'rack':WIN,'up':[]},'#play');tap('All good');s=st();ok(s['how']=='d' and s['val']==25,'a win on a called tile')
    tap('It doesn’t win after all');ok(st()['val']==0,'a win that is taken back leaves the Score tab');tap('The thrown tile was named wrong');tap('That’s not what happened');ok(st()['node']=='wx','back to the question');back();s=st();ok(s['node']=='w2' and s['how']=='d' and s['val']==25,'Back to the Mahjong screen: still a picked win with its points '+str([s['node'],s['how'],s['val']]))
    # "it's your turn" never comes from the game before
    setst({'node':'w1','np':4,'my':'d','hist':['t','m1','w1','w2','n1','n2','e','e2','wq','w0']},'#play');tap('Oops, not quite');tap('No, they stayed hidden');ok('If it’s your turn, pick as usual' in T(),'the last game’s turn is not taken for this game’s')
    # a later claim does not change earlier screens after Back
    setst({'node':'w1','np':4,'my':'d','hist':['t','d1','w0']},'#play');tap('Oops, not quite');tap('No, they stayed hidden');tap('OK');tap('It’s my turn');tap('Yes, I win');ok(st()['my']=='p','a new claim on a picked tile');back();back();back();s=st();ok(s['node']=='w4' and s['my']=='d' and 'Leave the thrown tile' in T(),'Back to the first claim: it is a thrown tile again '+str([s['node'],s['my']]))
    # tiles cleared by a new game come back even from a step further on
    setst({'node':'n1','np':4,'goal':'family','rack':WIN,'up':[]},'#play');tick();g.locator('#play .opts .go').first.click();ok(st()['rack']==[],'a new game clears the tiles '+st()['node']);tick();g.locator('#play .opts .go').first.click();back();back();s=st();ok(len(s['rack'])==14 and s['goal']=='family','two steps back brings them back')
    # the number of players changed on the Score tab in the middle of the Charleston
    setst({'node':'c3','np':4,'hist':['c1','c2']},'#score');click('[data-k=np][data-v="3"]');ok(st()['node']=='e','with 3 players a Charleston step does not stay up '+st()['node'])
    setst({'node':'d3w','np':4,'hist':['t']},'#score');click('[data-k=np][data-v="2"]');ok(st()['node']=='t','with 2 players “Two of us want it” does not stay up')
    setst({'node':'wq','np':2},'#play');ok('It decides who pays' not in T(),'2 players: only the other player can pay');setst({'node':'wq','np':4},'#play');ok('It decides who pays' in T(),'4 players: it decides who pays')
    # a wrong tile name stays a wrong tile name through the finder
    setst({'node':'wn','np':4,'how':'m','goal':'family','rack':WIN,'up':[]},'#hands');ok(g.locator('[data-pay]').count()==1,'the finder offers “See who pays”');click('[data-pay]');g.wait_for_timeout(450);ok(st()['how']=='m','“See who pays” from the finder keeps the wrong tile name')
    # Play again takes the win off the Score tab
    setst({'node':'w1','np':4,'goal':'family','my':'p','hist':['t','m1'],'rack':WIN,'up':[]},'#play');tap('All good');tap('Play again');ok(st()['val']==0,'“Play again” takes the points off the Score tab');g.evaluate("location.hash='#score'");g.wait_for_timeout(450);ok('Filled in from the hand finder' not in T('#res'),'and the note about the hand finder')
    # round 13: "with Jokers" is only filled in when a Joker is among the hidden tiles. A Joker in a face-up group may have been swapped away by another player
    for rk,up,want,why in [(['D5','D5','J']+WIN[3:],[1,1,1],'u','only face up: left to answer'),(WIN[:3]+['B8','B8','J']+WIN[6:],[1,1,1],'y','hidden Joker: with Jokers'),(WIN,[1,1,1],'n','no Joker: without')]:
        setst({'node':'w1','np':4,'goal':'family','my':'p','hist':['t','m1'],'rack':rk,'up':up,'jok':'u','val':0,'how':'u'},'#play');tap('All good');g.wait_for_timeout(300);s=st();g.evaluate("location.hash='#score'");g.wait_for_timeout(450)
        ok(s['val']==25 and s['jok']==want and 'swapped away since' in g.inner_text('#jokBox'),'Jokers answer from the finder, '+why+' '+json.dumps({k:s.get(k) for k in('val','jok')})+T('#res')[:120])
    # round 16: why the Jokers question can be open is a fixed line under the question (rounds 13 to 16: every version that tried to say it only at the right moment was wrong somewhere)
    setst({'node':'w1','np':4,'goal':'family','my':'p','hist':['t','m1'],'rack':['D5','D5','J']+WIN[3:],'up':[1,1,1],'jok':'u','val':0,'how':'u'},'#play');tap('All good');g.wait_for_timeout(300);g.evaluate("location.hash='#score'");g.wait_for_timeout(450)
    ok('swapped away since' in g.inner_text('#jokBox') and 'swapped away since' not in T('#res') and 'swapped away since' not in T('#note'),'the open Jokers question is explained under the question only, never in a note')
    g.locator('#jok [data-v=n]').click();g.wait_for_timeout(300);ok(st()['jok']=='n' and 'swapped away since' not in T('#res') and 'swapped away since' not in T('#note'),'and no note says it after the question is answered')
    setst({'node':'wn','np':4,'how':'m','goal':'family','rack':['D5','D5','J']+WIN[3:],'up':[1,1,1]},'#hands');click('[data-pay]');g.wait_for_timeout(450);ok(st()['how']=='m' and 'swapped away since' not in g.inner_text('#score') and 'Jokers question' not in T('#note'),'a wrong tile name says nothing about a Jokers question '+T('#note')[:100])
    # "Nobody won" tapped twice saves one game
    setst({'np':4},'#score');click('[data-s=draw]');g.wait_for_timeout(500);click('[data-s=draw]');ok(len(st()['log'])==1 and 'Already saved' in T('#note'),'“Nobody won” tapped twice saves one game')
    # "Clear all" clears the goal too, so the next player at a shared phone starts clean
    setst({'np':4,'goal':'family','rack':WIN,'up':[]},'#hands');click('[data-rk=clear]');s=st();ok(s['rack']==[] and s['goal']=='','“Clear all” clears the goal hand too')
    # wording
    setst({'node':'dn3','np':4},'#play');ok('switch to an X hand' in T(),'a C hand is told it may switch to an X hand')
    setst({'node':'e','np':4},'#play');ok('the player who is holding it' in T(),'“Are you East?” says who “you” is on a shared phone')
    setst({'node':'w0','np':4},'#play');ok('check it really is the tile that was named' in T(),'winning on a thrown tile: check the tile')
    setst({'node':'m2','np':2},'#play');ok('dead hand' not in T(),'2 players: no dead hand’s groups to swap from');setst({'node':'m2','np':4},'#play');ok('A dead hand’s face-up groups count too' in T(),'4 players: there can be')
    setst({'node':'d2','np':4,'goal':'family'},'#play');ok('Big Family, is marked X' in T(),'X or C: the goal hand’s mark is said '+T()[-90:]);setst({'node':'d2','np':4,'goal':'family','gh':1},'#play');ok('Big Family, is marked' not in T(),'but not when the goal is hidden')
    setst({'node':'c3','np':4},'#play');ok('If everyone is waiting' in T(),'blind pass: someone has to go first')
    setst({'node':'m1','np':4,'goal':'family','rack':WIN[:13],'up':[]},'#play');ok('change them there' in T(),'the goal picture says where its tiles come from')
    setst({'q':12,'right':99},'#learn');ok('99' not in T('#learn'),'a damaged quiz score is not shown')
    # a burst of fast taps never answers "tap again"
    setst({'node':'m1','np':4},'#play');g.evaluate("async()=>{for(let i=0;i<8;i++){document.querySelector('[data-so]').click();await new Promise(r=>setTimeout(r,90))}}");ok(st()['node']=='m1' and 'Tap again to start over' in T(),'8 fast taps do not get past “tap again”');g.wait_for_timeout(450);click('[data-so]');ok(st()['node']=='start','a second, separate tap does')
    # a join link with letters missing still opens the join screen
    g.goto('about:blank');g.goto(U+'#join=AB');g.wait_for_timeout(300);ok(g.inner_text('#play h2')=='Join a party' and 'not complete' in T(),'a damaged join link says so')
    # My card: a hand that wins as it is comes before one that needs a swap; delete forgets its first tap after a trip to another tab
    M=lambda i,gs,v:{'id':'m'+str(i),'name':'Hand '+str(i),'x':'X','v':v,'sh':0,'g':[{'s':s,'n':n,'c':0} for s,n in gs]}
    mine=[M(1,[('F',3),('F',2),('N',3),('E',3),('S',3)],25),M(2,[('F',3),('F',1),('N',3),('E',3),('S',4)],50)]
    setst({'np':4,'mine':mine,'use':'card','tab':'mine','rack':['F','F','J','F','F','N','N','N','E','E','E','S','S','S'],'up':[1,1,1]},'#hands');ok('Almost! Swap first' not in T('#hands') and 'That’s Mahjong' in T('#hands') and 'Hand 1' in T('#hands'),'tiles that already win are not hidden behind “Swap first”')
    setst({'np':4,'mine':mine,'use':'card','tab':'card'},'#hands');g.locator('#hands [data-c=del]').first.click();ok('Tap to delete' in T('#hands'),'delete asks twice');g.evaluate("location.hash='#play'");g.wait_for_timeout(300);g.evaluate("location.hash='#hands'");g.wait_for_timeout(300);ok('Tap to delete' not in T('#hands'),'a trip to another tab forgets the first tap on Delete')
    # too many tiles typed: everything after the 14th is left off, not just one group in the middle
    g.locator('#hands [data-c=new]').first.click();g.fill('#qline','111 222 333 444 5555 6');g.wait_for_timeout(200);s=st();ok([x['s'] for x in s['ed']['g']]==['1','2','3','4'],'too many tiles: the rest of the line is left off '+str([x['s'] for x in s['ed']['g']]))
    # ink colors stay with their groups when a group is typed in front
    g.fill('#qline','111 222');g.wait_for_timeout(150);g.locator('[data-qc="1"]').click();g.fill('#qline','FFF 111 222');g.wait_for_timeout(150);s=st();ok([x['c'] for x in s['ed']['g']]==[0,0,1],'ink colors stay with their groups '+str([x['c'] for x in s['ed']['g']]))
    # new saved fields survive and are cleaned
    setst({'np':4,'node':'m2','hist':['t','m1'],'hx':['pd0y-1-1','pd0y-1-1'],'pf':'ABCD:1:0:d:1:25'},'#score');click('[data-k=val][data-v="30"]');s=st();ok(s['hx']==['pd0y-1-1','pd0y-1-1'] and s['pf']=='','round 3 saved fields: the Back notes survive, and a party win is forgotten outside a party '+str([s['hx'],s['pf']]))
    setst({'np':4,'node':'m2','hist':['t','m1'],'hx':['<b>',5],'pf':'<img>'},'#score');click('[data-k=val][data-v="30"]');s=st();ok(s['hx']==[] and s['pf']=='','damaged ones are cleaned')
    # 16. round 4 of the sweep (1.13.0): one check for each thing it found
    ck=lambda q:(g.wait_for_timeout(400),click(q))
    go=lambda h:(g.evaluate("h=>location.hash=h",h),g.wait_for_timeout(450))
    # "Back one step" never changes what was chosen on the Score tab
    setst({'node':'m1','np':4,'hist':['t']},'#play');tap('No, keep');go('#score');click('[data-k=val][data-v="30"]');click('[data-k=won][data-v="2"]');go('#play');back();s=st();ok(s['node']=='m1' and s['val']==30 and s['won']==2,'Back one step leaves the Score tab’s choices alone '+str([s['node'],s['val'],s['won']]))
    # a win that is on the scoreboard can't be added a second time by stepping back to it
    setst({'node':'w1','np':4,'goal':'family','my':'p','hist':['t','m1'],'rack':WIN,'up':[]},'#play');tap('All good');go('#score');click('[data-k=won][data-v="0"]');ck('#addWin');s=st();ok(len(s['log'])==1 and s['node']=='n1' and s['log'][0].get('g')==0 and 'The Play tab is ready' in T('#note'),'a saved win moves the Play tab on and says so '+str([len(s['log']),s['node'],s['log']]))
    go('#play');back();s=st();ok(s['node']=='w2' and s['val']==0 and s['won']==-1,'Back to the Mahjong screen does not choose the saved win again '+str([s['node'],s['val'],s['won']]))
    go('#score');click('[data-k=val][data-v="25"]');click('[data-k=how][data-v=p]');click('[data-k=jok][data-v=n]');click('[data-k=won][data-v="0"]');ck('#addWin');ok(len(st()['log'])==1 and 'Is this another game' in T('#note'),'the same game isn’t saved twice by one tap: the app asks first '+T('#note'));ck('[data-s=draw]');ok(len(st()['log'])==1 and 'Is this another game' in T('#note'),'nor as a game nobody won')
    ck('[data-s=undo]');s=st();ok(len(s['log'])==0 and s['val']==25 and s['won']==0 and 'Removed:' in T('#park'),'Undo last game takes it off, leaves what is chosen alone, and offers to put it back '+T('#park')[:60]);ck('[data-s=putback]');s=st();ok(len(s['log'])==1 and s['log'][0]['d']==[300,-100,-100,-100] and s['node']=='w2' and g.locator('[data-s=putback]').count()==0,'“Put it back as it was” returns the same game and the Play tab stays put '+str(s['log']));ck('[data-s=undo]');click('[data-k=jok][data-v="y"]');ck('#addWin');ok(len(st()['log'])==1,'after Undo it can be chosen and saved again')
    go('#play');tap('Play again');tap('Next');back();back();ok(st()['node']=='w2','Next, then Back twice: the Mahjong screen again');go('#score');click('[data-k=val][data-v="25"]');click('[data-k=how][data-v=p]');click('[data-k=jok][data-v="y"]');click('[data-k=won][data-v="0"]');ck('#addWin');ok(len(st()['log'])==1 and 'Is this another game' in T('#note'),'it still asks first after the next game was begun');ck('#addWin');ok(len(st()['log'])==2,'a second tap adds it as another game, so a real game is never refused')
    # stepping back from "It doesn't win after all" still puts the win back (the one case where Back restores it)
    setst({'node':'w1','np':4,'goal':'family','my':'p','hist':['t','m1'],'rack':WIN,'up':[]},'#play');tap('All good');tap('It doesn’t win after all');back();s=st();ok(s['node']=='w2' and s['how']=='p' and s['val']==25,'Back from “It doesn’t win after all” puts the win back '+str([s['node'],s['how'],s['val']]))
    # Nobody won, Undo, Nobody won again: it saves
    setst({'np':4},'#score');ck('[data-s=draw]');ck('[data-s=undo]');ck('[data-s=draw]');ok(len(st()['log'])==1 and 'Already saved' not in T('#note'),'Nobody won, Undo, Nobody won: the second one is saved '+T('#note')[:60])
    # after a game nobody won, the Score tab does not ask for the winning hand's points
    setst({'node':'o1','np':4},'#play');tap('Open the Score tab');g.wait_for_timeout(450);ok('Nobody won that game' in T('#score') and 'Pick what the winning hand is worth' not in T('#score') and 'each pay' not in T('#score'),'nobody won: no “pick what the hand is worth”')
    # a tile named wrong: the first question is who said Mahjong
    setst({'np':4,'how':'m','val':25},'#score');ok('Who said “Mahjong”?' in T('#wonQ'),'named wrong asks who said Mahjong: '+T('#wonQ'));click('[data-k=how][data-v=p]');ok('Who won?' in T('#wonQ'),'and a plain win asks who won')
    # Start over forgets the win that was filled in
    setst({'node':'w2','np':4,'hist':['t'],'val':30,'won':1,'how':'p'},'#play');tap('Start over');g.wait_for_timeout(450);tap('Tap again');s=st();ok(s['node']=='start' and s['val']==0 and s['won']==-1,'Start over clears the win on the Score tab '+str([s['node'],s['val'],s['won']]))
    # a dead hand is remembered until the next game
    setst({'node':'x1','np':4,'hist':['t']},'#play');tap('Yes, it’s dead');ok(st()['out']==1,'a dead hand is remembered');back();ok(st()['out']==0,'and Back takes it back')
    setst({'node':'t','np':4,'hist':['x1','x2'],'out':1},'#play');ok('out until the next game' in T() and 'It’s my turn' not in T() and 'Only one hand is left' in T(),'a dead player is not offered a turn, and can say the game is over');tap('Another player is using this phone now');ok(st()['out']==0 and 'It’s my turn' in T(),'on a shared phone the next player gets the usual choices')
    setst({'node':'t','np':4,'hist':['x1','x2'],'out':1},'#play');tap('The tiles ran out');tap('Open the Score tab');g.wait_for_timeout(450);ck('[data-s=draw]');ok(st()['out']==0 and st()['node']=='n1','the next game: nobody is out any more '+str([st()['out'],st()['node']]))
    setst({'node':'t','np':4,'out':'<b>','g0':'x','px':'<i>','pnm':[1,2],'inAt':'z'},'#play');tap('Someone won');s=st();ok(s['out']==1 and s['g0']==0 and s['px']=='' and s['pnm']==[] and s['inAt']==0,'the new saved fields are cleaned '+str([s['out'],s['g0'],s['px'],s['pnm']]))
    # East can say Mahjong on the dealt hand from another player's phone
    setst({'node':'e2','np':4,'hist':['e']},'#play');tap('East said');ok(st()['node']=='w2','“East said Mahjong” is offered before the first throw')
    # East's dealt hand: there was no thrown tile to name wrong
    setst({'node':'e1','np':4,'hist':['e']},'#play');tap('I already have a winning hand');tap('All good');tap('It doesn’t win after all');ok('The thrown tile was named wrong' not in T() and 'The tiles stayed hidden' in T(),'no “named wrong” when nothing was thrown')
    # "not this one" on your own turn goes back to picking, not to waiting
    setst({'node':'dn1','np':4,'hist':['t','m1','d1']},'#play');tap('OK');ok(st()['node']=='m1','on your own turn, OK goes back to “Pick a tile”')
    setst({'node':'dn1','np':4,'hist':['t','d1']},'#play');tap('OK');ok(st()['node']=='t','on someone else’s turn it goes back to waiting')
    # the tile is not the one that was named
    setst({'node':'w0','np':4,'my':'d','hist':['t','d1']},'#play');tap('It isn’t the tile that was named');ok(st()['node']=='wm' and 'Nobody pays anything for that' in T(),'a wrong name spotted before saying Mahjong has its own step');tap('OK');ok(st()['node']=='t','and play goes on')
    ok('East won with the tiles dealt' in g.evaluate("document.documentElement.innerHTML") ,'the paying text covers East winning on the dealt hand')
    # the hand finder: shared phone hint, and Clear all says it clears the goal
    setst({'np':4,'tab':'mine','goal':'family','rack':['F','F']},'#hands');ok('If the tiles below are not yours' in T('#hands') and 'Clear all, and my goal hand' in T('#hands'),'the finder says whose tiles these may be, and what Clear all clears')
    setst({'np':4,'tab':'mine','rack':['F','F']},'#hands');ok('Clear all, and my goal hand' not in T('#hands') and 'Clear all' in T('#hands'),'with no goal it just says Clear all')
    # a very long hand name does not push the step sideways on a small phone
    g.set_viewport_size({'width':320,'height':700});setst({'np':4,'mine':[{**mine[0],'name':'W'*40}],'use':'card','goal':'m1','node':'d2','hist':['t','d1']},'#play');w=g.evaluate("document.documentElement.scrollWidth");nm=st()['mine'][0]['name'];ok(len(nm)>=20 and nm[:24] in T() and w<=320,'a long hand name with no spaces does not scroll the step sideways at 320: '+str([w,len(nm),st().get('goal'),T()[380:640]]));g.set_viewport_size({'width':390,'height':844})
    # ink colors: a group typed right in front of a colored one, letter by letter
    setst({'np':4,'mine':mine,'use':'card','tab':'card'},'#hands');g.locator('#hands [data-c=new]').first.click();g.fill('#qline','111 222 333');g.wait_for_timeout(150);g.locator('[data-qc="0"]').click();c0=st()['ed']['g'][0]['c']
    for v in ['F111 222 333','FFF111 222 333','FFF 111 222 333']: g.fill('#qline',v);g.wait_for_timeout(150)
    s=st();ok(c0>0 and [x['c'] for x in s['ed']['g']]==[0,c0,0,0],'a group typed right in front keeps the next group’s ink color '+str([c0,[x['c'] for x in s['ed']['g']]]))
    g.fill('#qline','111 222 333');g.wait_for_timeout(150);s=st();ok([x['c'] for x in s['ed']['g']]==[c0,0,0],'taking the front group off again keeps the color too '+str([x['c'] for x in s['ed']['g']]))
    # 17. round 5 of the sweep (1.13.0): one check for each thing it found
    ck=lambda q:(g.wait_for_timeout(400),click(q));go=lambda h:(g.evaluate("h=>location.hash=h",h),g.wait_for_timeout(450))
    # Undo last game only takes the game off. “Put it back as it was” returns it exactly, Jokers answer and all
    setst({'np':4},'#score');click('[data-k=how][data-v=p]');click('[data-k=jok][data-v=n]');click('[data-k=val][data-v="25"]');click('[data-k=won][data-v="1"]');ck('#addWin');d1=st()['log'][0]['d'];ck('[data-s=undo]');s=st()
    ok(len(s['log'])==0 and s['jok']=='u' and s['val']==0 and s['won']==-1 and 'Removed: ' in T('#park') and '+300' in T('#park'),'Undo takes the game off and chooses nothing, so nothing leaks into the next game '+str([s['jok'],s['val'],s['won']])+T('#park')[:50]);ck('[data-s=putback]');ok(st()['log'][0]['d']==d1 and st()['log'][0]['c'][2:]=='25n1-1','and “Put it back as it was” pays the same '+str([d1,st()['log'][0]]))
    # round 7: two games undone come back in order, and Undo's leftovers never light up another game
    setst({'np':4,'log':[{'d':[75,-25,-25,-25],'c':'pp25y0-1'},{'d':[-50,150,-50,-50],'c':'pp50y1-1'}]},'#score');ck('[data-s=undo]');ck('[data-s=undo]');s=st();ok(len(s['log'])==0 and s['won']==-1 and '+75' in T('#park'),'two Undos take two games off '+T('#park')[:40]);ck('[data-s=putback]');ck('[data-s=putback]');s=st();ok([e['d'][0] for e in s['log']]==[75,-50] and g.locator('[data-s=putback]').count()==0,'and two “Put it back” taps return both, in order '+str(s['log']))
    # East wins on the dealt tiles: nobody threw the winning tile
    setst({'node':'e2','np':4,'hist':['e'],'how':'d'},'#play');tap('East said');ok(st()['how']=='p','“East said Mahjong” before the first throw is not a thrown-tile win')
    setst({'node':'e','np':4,'how':'d','rack':WIN,'up':[],'tab':'mine'},'#hands');click('#hands [data-win]');g.wait_for_timeout(450);ok(st()['node']=='wq' and st()['how']=='u' and 'tiles that were dealt' in T('#play'),'round 16: a win found in the finder on a set-up step goes through the Play tab, which asks how the last tile came '+st()['node'])
    tap('I picked it from the wall');tap('All good');g.wait_for_timeout(300);s=st();ok(s['node']=='w2' and s['how']=='p' and s['val']>0,'and East’s dealt win reaches the Mahjong screen as “picked” '+json.dumps({k:s.get(k) for k in('node','how','val')}))
    # a dead hand: saved from the Score tab, stepped back over, handed to another player and back
    setst({'node':'t','np':4,'hist':['x1','x2'],'out':1},'#score');click('[data-k=how][data-v=p]');click('[data-k=val][data-v="25"]');click('[data-k=won][data-v="1"]');ck('#addWin');s=st();ok(s['out']==1 and s['node']=='t' and s['log'][0].get('g')==0,'a dead player who writes a score down stays where they are in the game, still out '+str([s['out'],s['node']]))
    setst({'node':'t','np':4,'hist':['x1','x2'],'out':1},'#play');tap('The tiles ran out');back();ok(st()['out']==1 and 'It’s my turn' not in T(),'Back one step does not forget a dead hand');tap('Another player is using this phone now');ok(st()['out']==0,'another player takes the phone');back();ok(st()['out']==1,'and Back gives it back to the dead hand')
    setst({'node':'x2','np':4,'hist':['t','x1'],'out':1},'#play');back();ok(st()['out']==0,'Back over “Yes, it’s dead” takes the dead hand back')
    # "it isn't the tile that was named": OK goes back to where the player was, never to picking a 15th tile
    setst({'node':'w0','np':4,'my':'d','hist':['t','m1','m2','wq']},'#play');tap('It isn’t the tile that was named');tap('OK');ok(st()['node']=='m2','after a pick, “Say so” goes back to the rest of the turn, not to “Pick a tile”')
    setst({'node':'w0','np':4,'my':'d','hist':['t','m1','d1']},'#play');tap('It isn’t the tile that was named');tap('OK');ok(st()['node']=='m1','before picking it goes back to “Pick a tile”')
    setst({'node':'w0','np':4,'my':'d','hist':['t','m1','m2','m3','d1']},'#play');tap('It isn’t the tile that was named');tap('OK');ok(st()['node']=='t','from an old “Discard one tile” screen it goes back to waiting')
    # the hand finder: a dead hand can't win, and a win with no face-up marks asks about them
    setst({'np':4,'node':'t','hist':['x1','x2'],'out':1,'tab':'mine','rack':WIN,'up':[]},'#hands');ok('your hand is dead' in T('#hands') and g.locator('#hands [data-win], #hands [data-pay]').count()==0,'a dead hand is not offered Mahjong by the finder')
    setst({'np':4,'node':'t','tab':'mine','rack':WIN,'up':[]},'#hands');ok('Is a group face up on top of your rack?' in T('#hands') and g.locator('#hands [data-win]').count()==1,'a win with no face-up marks asks about face-up groups')
    setst({'np':4,'node':'wm','hist':['t','d1','w0'],'tab':'mine','rack':WIN,'up':[]},'#hands');ok(g.locator('#hands [data-win]').count()==1,'on the “Say so” step a win still goes back to the game')
    # a saved game, stepped back to, then "It doesn't win after all": the step says to undo the score
    setst({'node':'w1','np':4,'goal':'family','my':'p','hist':['t','m1'],'rack':WIN,'up':[]},'#play');tap('All good');go('#score');click('[data-k=won][data-v="0"]');ck('#addWin');go('#play');back();tap('It doesn’t win after all');ok('already on the scoreboard' in T() and 'Undo last game' in T(),'a win taken back after it was saved says to undo the score')
    # the note after saving only points at the Play tab when the Play tab moved
    setst({'np':4,'node':'m2','hist':['t','m1']},'#score');click('[data-k=how][data-v=p]');click('[data-k=val][data-v="25"]');click('[data-k=won][data-v="1"]');ck('#addWin');ok('Saved.' in T('#note') and 'The Play tab is ready' not in T('#note') and st()['node']=='m2','saving in the middle of a game does not say the Play tab is ready')
    setst({'np':4,'how':'m','val':25},'#score');ck('#addWin');ok('Choose who said “Mahjong” first' in T('#note'),'named wrong: the reminder asks who said Mahjong')
    # the saved choices of a game survive a reload and are cleaned
    setst({'np':4,'log':[{'d':[75,-25,-25,-25],'c':'pp25n0-1'},{'d':[0,0,0,0],'c':'<b>'}]},'#score');click('[data-k=val][data-v="30"]');s=st();ok(s['log'][0].get('c')=='pp25n0-1' and 'c' not in s['log'][1],'a game’s saved choices are kept, and damaged ones dropped')
    # 18. round 6 of the sweep
    ck=lambda q:(g.wait_for_timeout(400),click(q));go=lambda h:(g.evaluate("h=>location.hash=h",h),g.wait_for_timeout(450))
    G1={'d':[200,-100,-50,-50],'c':'pd25n01'}
    # the Jokers question has no answer until someone gives one
    setst({'np':4,'val':25,'won':0,'threw':1,'how':'d','jok':'u'},'#score');ok(g.locator('#jok button.on').count()==0 and '?' in T('#res'),'the Jokers question starts with no answer, and no payment is shown yet');ck('#addWin');ok(len(st()['log'])==0 and 'Jokers' in T('#note'),'a win can’t be added before the Jokers question is answered '+T('#note'))
    ck('[data-k=jok][data-v="n"]');ck('#addWin');s=st();ok(len(s['log'])==1 and s['log'][0]['d']==[200,-100,-50,-50] and s['jok']=='u','answered, it saves, and the next game starts unanswered again '+str(s['log']))
    setst({'np':4,'val':25,'won':0,'threw':1,'how':'m','jok':'u'},'#score');ck('#addWin');ok(len(st()['log'])==1,'a wrong tile name needs no Jokers answer')
    # a shared phone: after the hand-over, Back never marks the new player as out
    setst({'node':'x1','np':4,'hist':['t']},'#play');tap('Yes, it’s dead');tap('OK');ok(st()['out']==1,'the hand is dead');tap('Another player is using');ok(st()['out']==0,'another player took the phone');tap('It’s my turn');tap('No, keep');back();s=st();ok(s['node']=='m1' and s['out']==0,'Back on the new player’s turn keeps them in '+str([s['node'],s['out']]))
    back();ok(st()['out']==0 and 'It’s my turn' in T('#play'),'and one more Back too');back();s=st();ok(s['out']==1 and 'out until the next game' in T('#play'),'stepping back past the hand-over is the dead player’s screen again '+str([s['node'],s['out']]))
    setst({'node':'x2','np':4,'hist':['t','x1','x2','t','x1'],'out':1},'#play');back();ok(st()['out']==1,'Back from a second dead hand screen does not forget the first')
    # the finder's "See who pays" only turns a win into a picked one when nobody has thrown yet in a game being played
    setst({'node':'start','np':4,'how':'d','val':0,'rack':WIN,'up':[],'tab':'mine'},'#hands');ck('#hands [data-pay]');ok(st()['how']=='d' and st()['val']>0,'See who pays leaves “called” alone when the Play tab is not in use '+st()['how'])
    setst({'node':'n1','hist':['w2'],'np':4,'how':'d','val':0,'rack':WIN,'up':[],'tab':'mine'},'#hands');ck('#hands [data-pay]');ok(st()['how']=='d','and on “East moves”')
    setst({'node':'c1','hist':['s7'],'np':4,'how':'d','val':0,'rack':WIN,'up':[],'tab':'mine'},'#hands');ck('#hands [data-win]');g.wait_for_timeout(300);ok(st()['how']=='u' and st()['node']=='wq','during the trading a win in the finder goes to the Play tab’s question, and nothing is guessed '+st()['node'])
    # round 17: that "Mahjong" turns out wrong. Play goes back to the trading step it began on, not into the middle of a turn
    tap('I picked it from the wall');tap('Oops, not quite');tap('No, they stayed hidden');g.wait_for_timeout(200);n4=st()['node'];tap('OK, on with my turn');g.wait_for_timeout(300)
    ok(n4=='w4' and st()['node']=='c1' and 'still being set up' in T('#play'),'a wrong Mahjong that began during the trading goes back to that trading step '+n4+' '+st()['node']+' '+T('#play')[:90].replace('\n',' | '))
    # round 20: once the set-up is done, a player who is out is not asked "Are you East?" or told to throw: they get the out screen (with the shared phone button)
    setst({'node':'e','hist':['s7'],'np':4,'how':'u','val':0,'rack':WIN,'up':[],'tab':'mine'},'#hands');ck('#hands [data-win]');g.wait_for_timeout(300);tap('I picked it from the wall');tap('Oops, not quite');tap('Yes, I showed them');g.wait_for_timeout(200);tap('OK');g.wait_for_timeout(300)
    ok(st()['node']=='t' and st().get('out')==1 and 'out until the next game' in T('#play') and 'Another player is using this phone now' in T('#play'),'a hand that died on the first-turn step goes to the out screen, not back to “Are you East?” '+st()['node']+' '+T('#play')[:90].replace('\n',' | '))
    setst({'node':'c8','hist':['s7','c1'],'np':4,'out':1,'how':'u','val':0,'rack':[],'up':[],'tab':'mine'},'#play');tap('Done trading');g.wait_for_timeout(300)
    ok(st()['node']=='t' and 'Discard one tile' not in T('#play') and 'out until the next game' in T('#play'),'after the trading a player who is out gets the out screen, not the first turn '+st()['node']+' '+T('#play')[:90].replace('\n',' | '))
    # round 20 (game 2): the "Is this another game?" question names the last game on the scoreboard. After Undo and a step on the Play tab that is an OLDER game,
    # and the old words ("the last game is already on the scoreboard ... tap Undo last game") sent people to take the wrong game off
    setst({'node':'w2','np':3,'hist':['t']},'#score');ck('[data-k=val][data-v="25"]');ck('[data-k=how][data-v=p]');ck('[data-k=jok][data-v=n]');ck('[data-k=won][data-v="0"]');ck('#addWin')
    ck('[data-k=val][data-v="30"]');ck('[data-k=how][data-v=p]');ck('[data-k=jok][data-v=n]');ck('[data-k=won][data-v="1"]');ck('#addWin')
    if len(st()['log'])==1: ck('#addWin')
    l2=len(st()['log']);ck('#undo');go('#play');tap('Next');go('#score');ck('[data-k=val][data-v="30"]');ck('[data-k=how][data-v=p]');ck('[data-k=jok][data-v=n]');ck('[data-k=won][data-v="1"]');ck('#addWin');nt=g.inner_text('#note');l3=len(st()['log']);ck('#addWin')
    ok(l2==2 and l3==1 and 'is the one where' in nt and 'is game 1' not in nt and 'Is this another game' in nt and 'already on the scoreboard' not in nt and len(st()['log'])==2,'the question after Undo and a Play step names the older game that is last on the scoreboard '+str((l2,l3,len(st()['log'])))+' '+nt[:200])
    # round 21: the out player was NOT East. Living East takes the phone: the first-turn question is still offered (1.13.13 sent East to "Pick a tile")
    setst({'node':'c8','hist':['start','c0','c1'],'np':4,'out':1},'#play');tap('Done trading');ck('[data-np=in]');bv=T('#play');ok(st()['node']=='t' and 'Nobody has thrown a tile yet' in bv and 'East goes first' in bv,'round 21: after an out player hands the phone on at the end of set-up, the next player is still asked about East '+bv[:120])
    tap('Nobody has thrown a tile yet');ok(st()['node']=='e' and 'Are you East?' in T('#play'),'round 21: and that button leads to “Are you East?”')
    setst({'node':'t','hist':['start','c0','c8','t','m1','m2'],'np':4},'#play');ok('Nobody has thrown a tile yet' not in T('#play'),'round 21: once turns have been played, the first-turn button is gone')
    # round 19: the same with the tiles SHOWN (the player is out). On a shared phone the table is still trading: the app goes back to the trading step and says who it is for
    setst({'node':'c1','hist':['s7'],'np':4,'how':'u','val':0,'rack':WIN,'up':[],'tab':'mine'},'#hands');ck('#hands [data-win]');g.wait_for_timeout(300);tap('I picked it from the wall');tap('Oops, not quite');tap('Yes, I showed them');g.wait_for_timeout(200);nx=st()['node'];tap('OK');g.wait_for_timeout(300)
    ok(nx=='x2' and st()['node']=='c1' and 'for the other players' in T('#play'),'a wrong Mahjong during the trading with the tiles shown also goes back to the trading step '+nx+' '+st()['node']+' '+T('#play')[:90].replace('\n',' | '))
    setst({'node':'c1','hist':['s7'],'np':4,'how':'u','val':0,'rack':WIN,'up':[],'tab':'mine'},'#hands');ck('#hands [data-win]');g.wait_for_timeout(300);tap('I picked it from the wall');tap('Oops, not quite');tap('No, they stayed hidden');g.wait_for_timeout(200);tap('OK, on with my turn');g.wait_for_timeout(300)
    # round 18: that note is said once. The next step takes it away
    tap('Passed them');g.wait_for_timeout(300);ok(st()['node']=='c2' and 'still being set up' not in T('#play'),'the back-to-set-up note is gone on the next step '+st()['node']+' '+T('#play')[:80].replace('\n',' | '))
    setst({'node':'cs','hist':['s7'],'np':3,'how':'d','val':0,'rack':WIN,'up':[],'tab':'mine'},'#hands');ck('#hands [data-win]');g.wait_for_timeout(300);ok(st()['how']=='u' and st()['node']=='wq','also with 3 players on the “Skip it” step '+st()['node'])
    # round 16: a game with a warning is not buried without a word. Adding a game after it asks once; the second tap leaves it as it is
    setst({'node':'w2','np':4,'sn':4,'hist':['t'],'log':[{'d':[75,-25,-25,-25],'c':'pp25n0-1','g':0,'w':'d'}],'g0':1,'gm':1,'val':25,'how':'p','jok':'n','won':1,'threw':-1},'#score');n0=len(st()['log']);ck('#addWin');a1=T('#note');n1=len(st()['log']);ck('#addWin');g.wait_for_timeout(300);s=st()
    ok(n1==n0 and 'has a warning' in a1 and len(s['log'])==n0+1 and 'Undo last game' not in T('#note'),'adding a game after one with a warning asks first, then leaves that game as it is '+a1[:90]+' '+str((n0,n1,len(s['log']))))
    # round 17: after a party, Undo of a game with a warning empties the answers at the top (they may be the table's last win, another game)
    setst({'node':'t','np':4,'sn':4,'hist':['n1'],'log':[{'d':[75,-25,-25,-25],'c':'pp25n0-1','g':0,'w':'d'}],'g0':0,'gm':1,'won':2,'how':'d','threw':1,'val':0,'jok':'u'},'#score');click('#undo');g.wait_for_timeout(300);s=st()
    ok(len(s['log'])==0 and s['won']==-1 and s['how']=='u' and s['threw']==-1 and 'were emptied' in T('#note'),'Undo of a game with a warning, alone: the answers at the top are emptied and a note says so '+json.dumps([s['won'],s['how'],s['threw']])+T('#note')[:120])
    setst({'node':'o1','np':4,'sn':4,'hist':['t'],'log':[{'d':[75,-25,-25,-25],'c':'pp25n0-1','g':0,'w':'b'}],'g0':1,'gm':1},'#score');ck('[data-s=draw]');a1=T('#note');n1=len(st()['log']);ok(n1==1 and 'has a warning' in a1 and 'Undo last game' in a1,'“Nobody won” after a game with a warning asks first too '+a1[:90])
    # Undo and “Put it back” never move the Play tab or block the game it is on
    setst({'node':'t','np':4,'hist':['w2','n1','n2','t','x1','x2'],'out':1,'log':[dict(G1,g=0)],'sn':4,'jok':'u'},'#score');ck('[data-s=undo]');ok(st()['won']==-1 and st()['jok']=='u' and len(st()['log'])==0,'Undo takes the game off and chooses nothing');ck('[data-s=putback]');s=st();ok(len(s['log'])==1 and s['node']=='t' and s['out']==1 and s['log'][0].get('g')==0,'putting an older game back while out leaves the Play tab alone '+str([s['node'],s['log']]))
    setst({'node':'w2','np':4,'hist':['w2','n1','n2','t'],'log':[dict(G1,g=0)],'sn':4,'jok':'u','val':0,'won':-1},'#score');ck('[data-s=undo]');ck('[data-s=putback]');s=st();ok(len(s['log'])==1 and s['node']=='w2','fixing the game before: the Play tab stays on this game’s Mahjong screen')
    ck('[data-k=val][data-v="30"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=how][data-v="p"]');ck('[data-k=won][data-v="2"]');ck('#addWin');s=st();ok(len(s['log'])==2 and s['node']=='n1' and s['log'][1].get('g')==1,'and this game can still be added after that '+T('#note')+str(s['log']))
    go('#play');back();go('#score');ck('[data-k=val][data-v="30"]');ck('[data-k=how][data-v="p"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="2"]');ck('#addWin');ok(len(st()['log'])==2 and 'Is this another game' in T('#note'),'a second save from the same Mahjong screen asks first');ck('[data-s=undo]');ck('[data-s=putback]');go('#play');ok(st()['node']=='w2' and len(st()['log'])==2,'undo and put back from there');go('#score');ck('[data-k=val][data-v="30"]');ck('[data-k=how][data-v="p"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="2"]');ck('#addWin');ok(len(st()['log'])==2 and 'Is this another game' in T('#note'),'it still asks after an undo and put back')
    setst({'node':'o1','np':4,'hist':['t'],'jok':'u','val':0},'#score');ck('[data-s=draw]');s=st();ok(len(s['log'])==1 and s['node']=='n1','nobody won is saved');go('#play');back();go('#score');ck('[data-k=val][data-v="25"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=how][data-v="p"]');ck('[data-k=won][data-v="0"]');ck('#addWin');ok(len(st()['log'])==1 and 'Is this another game' in T('#note'),'a win isn’t added on top of a game saved as nobody won without asking first')
    setst({'node':'wx','np':4,'hist':['t','w2'],'log':[dict(G1,g=0)],'sn':4,'val':0,'won':-1,'jok':'u'},'#score');ck('[data-s=undo]');s=st();ok(s['val']==0 and s['won']==-1 and T('#note').startswith('Last game removed.'),'a win that turned out wrong is not chosen again by Undo '+T('#note'))
    setst({'node':'w2','np':2,'hist':['t']},'#score');ck('[data-k=val][data-v="25"]');ck('[data-k=won][data-v="0"]');ck('#addWin');ok(len(st()['log'])==1 and st()['node']=='n1','2 players: the win is saved and the Play tab moves on');ck('[data-k=val][data-v="25"]');ck('[data-k=how][data-v="d"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="0"]');ck('#addWin');ok(len(st()['log'])==1 and 'Is this another game' in T('#note'),'the same win again straight after is not saved by one tap '+T('#note'));ck('[data-s=draw]');ok(len(st()['log'])==1,'nor “Nobody won” straight after a win');go('#play');tap('Next');go('#score');ck('[data-k=val][data-v="25"]');ck('[data-k=how][data-v="d"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="0"]');ck('#addWin');ok(len(st()['log'])==1 and 'Is this another game' in T('#note') and 'Undo last game' in T('#note'),'after “Next” on the Play tab the same win still is not saved by one tap (round 8) '+T('#note'));ck('#addWin');ok(len(st()['log'])==2,'a second tap saves it, so a real game is never refused')
    # round 8: the Score tab used by itself: two games with the very same result ask first, also after a reload; a different result saves at once
    setst({'np':4,'how':'u','jok':'u','val':0},'#score');ck('[data-k=val][data-v="25"]');ck('#addWin');ok(len(st()['log'])==0 and 'How did they win' in T('#note'),'“How did they win?” starts unanswered and must be answered '+T('#note'));ck('[data-k=how][data-v="p"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="1"]');ck('#addWin');s=st();ok(len(s['log'])==1 and s['how']=='u' and s['jok']=='u' and s['val']==0,'after a save all three answers are empty again, so “Picked it” can’t carry over '+str([s['how'],s['jok'],s['val']]))
    g.reload();g.wait_for_timeout(300);ck('[data-k=val][data-v="25"]');ck('[data-k=how][data-v="p"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="1"]');ck('#addWin');ok(len(st()['log'])==1 and 'same as the last game' in T('#note'),'the very same win again, after a reload, asks first '+T('#note'));ck('[data-k=won][data-v="2"]');ck('#addWin');ok(len(st()['log'])==2,'a different winner saves with one tap')
    # Undo, choose it again, Add: no false question, the game keeps its number and the Play tab stays where it is
    setst({'node':'w2','np':4,'hist':['t']},'#score');ck('[data-k=val][data-v="25"]');ck('[data-k=how][data-v="p"]');ck('[data-k=won][data-v="0"]');ck('#addWin');ck('[data-s=undo]');ck('[data-k=val][data-v="50"]');ck('[data-k=how][data-v="p"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="0"]');ck('#addWin');s=st();ok(len(s['log'])==1 and s['log'][0]['d'][0]==300 and s['log'][0].get('g')==0 and s['node']=='n1' and 'another game' not in T('#note'),'a corrected game saves with one tap and keeps its game number '+T('#note')+str(s['log']))
    # “Put it back” only onto the same table
    setst({'np':4,'log':[{'d':[-100,-100,-100,300],'c':'pp50y3-1'}],'sn':4},'#score');ck('[data-s=undo]');ck('[data-k=np][data-v="3"]');ck('[data-s=putback]');ok(len(st()['log'])==0 and 'players changed' in T('#note'),'a 4 player game is not put back on a 3 player scoreboard '+T('#note'))
    # no "named wrong" for the hand East was dealt
    setst({'node':'e2','np':4,'hist':['e']},'#play');tap('East said');tap('It doesn’t win');ok('named wrong' not in g.inner_text('#play .opts') and 'named wrong' not in T() and st()['how']=='u','East said Mahjong: a picked win, and no “the thrown tile was named wrong” '+g.inner_text('#play .opts')[:80])
    # hand finder: Undo brings back a tile taken off by mistake, and a swapped-out Joker's real tile is face up
    setst({'rack':['B1','B2','B3'],'up':[0,0,0],'tab':'mine'},'#hands');ck('#hands [data-rm="0"]');ok(st()['rack']==['B2','B3'],'a tile is taken off');ck('#hands [data-rk=undo]');ok(st()['rack']==['B1','B2','B3'],'Undo puts it back '+str(st()['rack']));ck('#hands [data-rk=undo]');ok(st()['rack']==['B1','B2'],'and a second Undo takes off the last tile')
    setst({'rack':['B2','B2','B2','J'],'up':[1,1,1,1],'tab':'mine','tile':'B1'},'#hands');ck('#hands [data-rm="3"]');ok(g.locator('#hands [data-add="B2"]').count()>0,'the picker shows 2 Bam');ck('#hands [data-add="B2"]');s=st();ok(s['rack']==['B2','B2','B2','B2'] and [1 if x else 0 for x in s['up']]==[1,1,1,1],'the real tile that replaces a face-up Joker is face up too '+str(s['up']))
    # 19. round 7 of the sweep
    setst({'rack':['B1','B2','B3'],'up':[0,0,0],'tab':'mine'},'#hands');ck('#hands [data-rm="0"]');ck('#hands [data-rm="0"]');ok(st()['rack']==['B3'],'two tiles tapped off by mistake');ck('#hands [data-rk=undo]');ck('#hands [data-rk=undo]');ok(st()['rack']==['B1','B2','B3'],'two Undos bring both back, newest first '+str(st()['rack']))
    setst({'rack':['B2','B2','B2','J'],'up':[1,1,1,1],'tab':'mine','tile':'B1'},'#hands');ck('#hands [data-rm="3"]');ck('#hands [data-add="B5"]');ck('#hands [data-add="B2"]');s=st();ok(s['rack']==['B2','B2','B2','B5','B2'] and [1 if x else 0 for x in s['up']]==[1,1,1,0,1],'a face-up Joker taken off, another tile added, then the real tile: the real tile is still the face-up one '+str([s['rack'],s['up']]))
    setst({'rack':['B2','B2','B2','J'],'up':[1,1,1,1],'tab':'mine','tile':'B1'},'#hands');ck('#hands [data-add="B2"]');ck('#hands [data-rm="3"]');s=st();ok(s['rack']==['B2','B2','B2','B2'] and [1 if x else 0 for x in s['up']]==[1,1,1,1],'the real tile added first, then the Joker taken off: the group still has 4 face up '+str([s['rack'],s['up']]));ck('#hands [data-rk=undo]');s=st();ok(s['rack']==['B2','B2','B2','J','B2'] and [1 if x else 0 for x in s['up']]==[1,1,1,1,0],'and Undo puts the Joker back and takes the mark off again '+str([s['rack'],s['up']]))
    # the Jokers question is never answered by the app on the way from the Play tab, and old saved data starts unanswered too
    setst({'node':'t','np':4,'jok':'n'},'#play');tap('Someone won');tap('See who pays');g.wait_for_timeout(450);ok(st()['jok']=='u' and g.locator('[data-k=jok][aria-pressed=true]').count()==0 and 'if it had Jokers' in T('#res'),'“Someone won”, “See who pays”: no Jokers answer is lit, and the note asks for it '+T('#res')[:90])
    g.evaluate("([k,v])=>localStorage[k]=v",[K,json.dumps({'np':4,'jok':'y','val':25})]);g.goto('about:blank');g.goto(U+'#score');g.wait_for_timeout(300);ok(g.locator('[data-k=jok][aria-pressed=true]').count()==0,'data saved by the version before starts with the Jokers question open')
    # a phone that only watched a party is not told to tap a button it doesn't have after Back
    setst({'node':'t','np':4,'hist':['e2']},'#play');back();ok('Start over' not in T('#play .note') if g.locator('#play .note').count() else True,'no stale party note after Back one step')
    # a damaged record with the new fields still loads
    setst({'log':[{'d':[0,0,0,0],'g':'x','k':'<b>'},{'d':[25,-25,0,0],'g':3,'k':'ABCD:2','c':'pd25u01'}],'sn':2,'np':2,'jok':'q'},'#score');ck('[data-k=val][data-v="25"]');s=st();ok(s['log']==[{'d':[0,0,0,0]},{'d':[25,-25,0,0],'c':'pd25u01','g':3,'k':'ABCD:2'}] and s['jok']=='u','new fields on saved games are cleaned '+str(s['log']))
    ok(not err,err[:5]);ok(not req,('outside requests',req[:3]))
    # 20. round 9 of the sweep (v1.13.2)
    one=['B1']*3+['B2']*3+['B3']*3+['B4']*3+['B7']*2
    setst({'node':'w1','np':4,'hist':['t'],'rack':one,'up':[0]*14,'val':0,'how':'u','jok':'u'},'#play');tap('All good');ok(st()['val']==35,'my own win fills in the hand worth the most, not the first one that fits '+str(st()['val']))
    g.goto(U+'#score');g.evaluate("localStorage.clear()");g.goto('about:blank');g.goto(U+'#score');ok(g.locator('#score [data-k=val].on').count()==0 and g.locator('#score [data-k=how].on').count()==0,'a brand new phone has no points and no “how” chosen')
    ck('[data-k=how][data-v="p"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="0"]');ck('#addWin');ok(len(st()['log'])==0,'and Add refuses until points are chosen '+T('#note'))
    setst(json.dumps({'g0':0,'val':25,'how':'d','jok':'y','pw':[]}),'#score');ok(g.locator('#score [data-k=val].on').count()==0 and g.locator('#score [data-k=how].on').count()==0 and g.locator('#score [data-k=jok].on').count()==0,'data saved before 1.13.3 (also by 1.13.1 and 1.13.2) starts with the three answers empty')
    setst({'node':'w2','np':4,'hist':['t'],'how':'p','val':50,'jok':'y'},'#play');tap('Play again');ok(st()['how']=='u' and st()['val']==0,'a win looked at and never added leaves no “how they won” behind '+st()['how'])
    setst({'node':'w2','np':4,'hist':['t'],'how':'p','val':50,'jok':'y'},'#play');tap('Start over');tap('Tap again to start over');ok(st()['how']=='u','nor after Start over')
    # a changed choice after the "another game?" question means the question is asked again
    setst({'node':'w2','np':4,'hist':['t']},'#score');ck('[data-k=val][data-v="25"]');ck('[data-k=won][data-v="0"]');ck('[data-k=threw][data-v="1"]');ck('#addWin');n0=len(st()['log'])
    ck('[data-k=val][data-v="25"]');ck('[data-k=how][data-v="d"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="0"]');ck('[data-k=threw][data-v="1"]');ck('#addWin');ok('Is this another game' in T('#note') and len(st()['log'])==n0,'the same game again asks first')
    ck('[data-k=won][data-v="2"]');ck('#addWin');ok(len(st()['log'])==n0,'changing the winner after the question does not save by one tap '+T('#note'))
    # a Joker marked face up by mistake and taken off does not mark a later Joker
    setst({'rack':['J'],'up':[1],'tab':'mine','tile':'B1'},'#hands');ck('#hands [data-rm="0"]');ck('#hands [data-add="B2"]');ck('#hands [data-add="J"]');s=st();ok(not any(s['up']),'a lone face-up Joker taken off leaves no mark for a later Joker '+str(s['up']))
    # the wrong-name choice comes first after a wrong Mahjong on a thrown tile
    setst({'node':'w2','np':4,'hist':['t','d1']},'#play');tap('It doesn’t win after all');o=g.inner_text('#play .opts');ok(o.strip().startswith('The thrown tile was named wrong') if 'named wrong' in o else True,'“named wrong” is the first choice when it is offered '+o[:60])
    # a party win that was not added is a reminder in words only (rounds 7 to 9 tried boxes that could add it, and each found new ways to pay wrongly)
    pwd={'np':3,'sn':3,'names':['Ann','Ben','Cy',''],'val':0,'how':'u','jok':'u','pw':[{'k':'ABCD:1','c':'','w':'Cy','t':'Ann','n':3},{'k':'ABCD:2','c':'','w':'Ann','t':'','n':3}]}
    setst(pwd,'#score');pk=g.inner_text('#park');ok('in games 1 and 2, and those games were not added' in pk and 'Cy' not in pk and g.locator('[data-s=pwok][data-w]').count()==2 and g.locator('[data-s=pwadd],[data-s=pwfill],[data-s=pwdrop]').count()==0,'two games not added: one reminder that names the games, with an OK button for each game (round 20) and nothing that saves '+pk[:90])
    ck('[data-k=val][data-v="25"]');ck('[data-k=how][data-v="p"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="0"]');ck('#addWin');s=st();ok(len(s['log'])==1 and 'k' not in s['log'][0] and len(s['pw'])==2,'a win typed in by hand is its own game, and the reminder stays until OK '+str(s['log']))
    g.wait_for_timeout(700);ck('[data-s=pwok]');s=st();ok(len(s['log'])==1 and len(s['pw'])==1 and s['pw'][0]['k'].endswith(':2') and g.locator('[data-s=pwok]').count()==1,'round 20: OK for one game takes only that game off the reminder '+json.dumps(s['pw']))
    g.wait_for_timeout(700);ck('[data-s=pwok]');s=st();ok(len(s['log'])==1 and s['pw']==[] and g.locator('[data-s=pwok]').count()==0,'OK takes the reminder away and saves nothing')
    setst(dict(pwd,pw=[{'k':'ABCD:7','c':'','w':'','t':'','n':3}]),'#score');ok('in game 7, and that game was not added' in g.inner_text('#park'),'one game: the reminder says so')
    # round 11: the reminder's advice fits the moment. While a Mahjong or "tiles ran out" screen is up, whatever is added counts as this game
    pk=g.inner_text('#park');ok('by hand at the top' in pk and 'Already added? Tap OK.' in pk and 'First add the game that just ended' not in pk,'mid game the reminder says to add it by hand, and to tap OK once it is added '+pk[:80])
    for nd in ('w2','o1','wx'):
        setst(dict(pwd,node=nd,hist=['t']),'#score');pk=g.inner_text('#park');ok('First add the game that just ended' in pk and 'after the next game starts' in pk and 'by hand at the top' not in pk,'on the '+nd+' screen the reminder says to add this game first and the older one after the next game starts '+pk[:120])
    setst(dict(pwd,pw=[{'k':'ABCD:7','c':'','w':'','t':'','n':4}]),'#score');pk=g.inner_text('#park');ok('Write it down on paper' in pk and 'by hand at the top' not in pk,'a reminder for a game with another number of players says paper')
    # two games in a row where the tiles ran out are two games
    setst({'node':'o1','np':4,'hist':['t']},'#score');ck('[data-s=draw]');s=st();ok(len(s['log'])==1,'tiles ran out: saved');s['node']='o1';s['hist']=['n1','t'];setst(json.dumps(s),'#score');ck('[data-s=draw]');ok(len(st()['log'])==2,'the next game also runs out of tiles: saved by one tap, with no question '+T('#note'));g.wait_for_timeout(700);ck('[data-s=draw]');ok(len(st()['log'])==2 and ('Already saved' in T('#note') or 'another game' in T('#note')),'the same game again is not saved by one more tap '+T('#note'))
    # alone, a win on a tile you picked yourself is never a wrong tile name
    setst({'node':'w1','np':4,'hist':['t','d3'],'my':'p'},'#play');tap('All good');tap('It doesn’t win after all');ok('named wrong' not in T(),'alone, after a win on a picked tile, “named wrong” is not offered '+T()[:60])
    # the Mahjong screen's choices belong to that screen: Back out of it, or a new game from anywhere, empties them
    setst({'node':'w2','np':4,'hist':['t','w1'],'val':50,'how':'p','jok':'y','won':1},'#play');tap('Back one step');s=st();ok(s['val']==0 and s['how']=='u' and s['jok']=='u' and s['won']==-1,'Back out of the Mahjong screen leaves no points, Jokers answer or “Picked it” behind '+str([s['val'],s['how'],s['jok'],s['won']]))
    setst({'node':'o1','np':4,'hist':['t'],'val':50,'how':'p','jok':'y'},'#play');g.locator('#play .opts button').first.click();tick();s=st();ok(s['node']!='n1' or (s['val']==0 and s['how']=='u'),'a new game after the tiles ran out starts with nothing chosen '+str([s['node'],s['val'],s['how']]))
    setst({'node':'w2','np':4,'hist':['t'],'val':50,'how':'p','jok':'y','won':1},'#play');tap('Play again');ok('was not added to the score' in T(),'a chosen win that was never added: the next game says so once '+T()[:70]);tap('Next');tick();ok('was not added to the score' not in T(),'and the note goes at the next step')
    setst({'node':'w2','np':4,'hist':['t'],'val':0,'how':'u','jok':'u'},'#play');tap('Play again');ok('was not added to the score' not in T(),'no note when nothing was chosen')
    # round 13: nobody won (the tiles ran out), so a win that was chosen and never added is not spoken of, and it does not carry into the next game
    setst({'node':'o1','np':4,'hist':['n1','t'],'val':50,'how':'p','jok':'y','won':1},'#play');tap('Play again');s=st();ok('was not added to the score' not in T() and s['val']==0 and s['won']==-1,'no “not added” note after a game nobody won '+T()[:70])
    setst({'node':'wn','np':4,'hist':['t','w2','wx'],'val':30,'how':'m','jok':'u','won':1,'threw':2},'#play');g.locator('#play .opts button').filter(has_text='Play again').first.click();tick();ok('was not added to the score' in T(),'the note also comes after a wrong tile name that was chosen and never added '+T()[:60])
    setst({'node':'w2','np':4,'hist':['t'],'val':50,'how':'p','jok':'y','won':1},'#play');tap('Play again');go('#score');ck('[data-k=val][data-v="50"]');ck('[data-k=how][data-v="p"]');ck('[data-k=jok][data-v="y"]');ck('[data-k=won][data-v="1"]');ck('#addWin');n0=len(st()['log']);ck('#addWin');go('#play');ok(len(st()['log'])>=1 and 'was not added to the score' not in T(),'once a game is added the note on the Play tab goes '+str(n0))
    # round 11: answers picked while the table is being set up belong to the game before. They are emptied when play begins, and a full win is said once
    setst({'node':'n1','np':4,'hist':[],'val':50,'how':'p','jok':'n','won':-1},'#play')
    for k in range(40):
        if st()['node'] in ('t','e1','e2'): break
        tick();g.locator('#play .opts button:not([data-n^="#"])').first.click()
    tick();s=st();ok(s['node'] in ('t','e1','e2') and s['val']==0 and s['how']=='u' and s['jok']=='u' and 'was not added to the score' not in T(),'answers picked during set-up are emptied when play begins '+str([s['node'],s['val'],s['how'],s['jok']]))
    setst({'node':'n1','np':4,'hist':[],'val':50,'how':'p','jok':'n','won':2},'#play')
    for k in range(40):
        if st()['node'] in ('t','e1','e2'): break
        tick();g.locator('#play .opts button:not([data-n^="#"])').first.click()
    tick();s=st();ok(s['won']==-1 and s['val']==0 and 'was not added to the score' in T(),'a full win picked during set-up and never added is said once when play begins '+T()[:70])
    # round 12: tiles ran out, and a WIN was saved while the Play tab was on this game (an older game added late, or a wrong Mahjong): the message is true either way
    setst({'node':'o1','np':4,'hist':['t'],'log':[{'d':[75,-25,-25,-25],'g':0}]},'#play');g.locator('#play .opts button[data-n="#score"]').first.click();tick();nt=g.inner_text('#note');ok('A win was added to the scoreboard while it was being played' in nt and 'It is already on the scoreboard' not in nt,'after the tiles run out the Score tab does not call a saved win “nobody won” '+nt[:90])
    setst({'node':'o1','np':4,'hist':['t'],'log':[{'d':[0,0,0,0],'g':0}]},'#play');g.locator('#play .opts button[data-n="#score"]').first.click();tick();nt=g.inner_text('#note');ok('It is already on the scoreboard' in nt,'and a saved “nobody won” is still called saved '+nt[:90])
    # round 12: the dead-hand screens are in the middle of a game, not "setting up the table" (one shared list of set-up steps)
    setst({'node':'x2','np':4,'hist':['n1','t','x1'],'log':[{'d':[75,-25,-25,-25],'g':0}],'val':50,'how':'p','jok':'n','won':1},'#score');tick();click('#addWin');tick();s=st();ok(len(s['log'])==2 and 'setting up' not in g.inner_text('#note'),'a win added from the “You’re out” screen is saved without a false question '+g.inner_text('#note')[:90])
    setst({'node':'x2','np':4,'hist':['n1','t','x1'],'val':50,'how':'p','jok':'n','won':1},'#play');tap('OK');tick();s=st();ok(s['val']==50 and s['won']==1 and 'was not added to the score' not in T(),'“OK” on the “You’re out” screen keeps a win that was chosen '+str([s['node'],s['val'],s['won']]))
    setst({'np':3,'sn':3,'log':[{'d':[60,-30,-30,0]}],'val':40,'how':'d','jok':'y','won':0,'threw':2},'#score');tick();click('#clear');tick();click('#clear');tick();s=st();ok(s['log']==[] and s['val']==0 and s['how']=='u' and s['won']==-1,'clearing the scoreboard also empties the answers chosen for the old one '+str([len(s['log']),s['val'],s['how'],s['won']]))
    print('checks',len(R),'failed',R.count(False));b.close()
sys.exit(1 if R.count(False) else 0)
