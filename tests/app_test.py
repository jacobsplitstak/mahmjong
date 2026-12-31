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
    def setst(o,h='#play'): g.goto(U+h) if '#' not in g.url else None; g.evaluate("([k,v])=>localStorage[k]=v",[K,json.dumps(o) if not isinstance(o,str) else o]); g.goto('about:blank'); g.goto(U+h)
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
                if x[0][0]=='#': ok(x[0][1:] in('hands','score','play','up'),x)
                elif x[1] and int(x[1])!=np: pass
                else: q.append(x[0])
        print(np,'players reach',len(seen),'prompts')
        if np<4: ok(not seen&{'c1','c2','c3','c4','c5','c6','c7','c8'},'charleston leaked')
    allseen=seen
    # 2. a whole game by tapping, 4 players
    g.set_viewport_size({'width':390,'height':844});setst({},'#play')
    def tap(txt): tick();g.locator('#play .opts button, #play .row button').filter(has_text=txt).first.click()
    for t in['Setting up','4 players','Done, next','Next','Next','Next','Next','Next','Next','ready to trade','Passed','Passed','Passed','Yes, everyone','Passed','Passed','Passed','Done trading','No','It’s my turn','No, keep','No, keep','Done','Someone threw','Finish a group','X','Done, finish','No, keep','Done','Someone threw','Finish my whole','No, it’s a real','All good','Play again','Next','Next']: tap(t)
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
            if rnd.random()<.15: click('[data-s=draw]');n+=1;continue
            click(f'[data-k=won][data-v="{w}"]');t=None
            if how=='d' and np>2: t=rnd.choice([i for i in range(np) if i!=w]);click(f'[data-k=threw][data-v="{t}"]')
            if how=='d' and np==2:t=1-w
            click('#addWin');n+=1;m=v*(2 if j=='n' else 1)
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
    click('[data-k=won][data-v="0"]');tick();click('#addWin');ok(st()['log']==[],'misname needs who');click('[data-k=threw][data-v="2"]');tick();click('#addWin');ok(st()['log']==[{'d':[100,0,-100,0]}],'misname scored %s'%st()['log'])
    ok('Games so far (1)' in g.inner_text('#hist'),'game history');click('#hist summary');ok('+100' in g.inner_text('#hist'),'history detail')
    setst({'np':2,'val':25,'how':'m'},'#score');click('[data-k=won][data-v="1"]');tick();click('#addWin');ok(st()['log']==[{'d':[-100,100,0,0]}],'misname 2 players')
    # a leftover winner from a bigger table never gets the points
    setst({'np':2,'sn':4,'log':[{'d':[25,-25,0,0]}],'won':3},'#score');tick();click('#clear');tick();click('#clear');tick();click('#addWin');ok(st()['log']==[] and 'Choose who won' in g.inner_text('#note'),'no invisible winner')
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
        setst({'node':'s5','np':np},'#play');ok(g.evaluate("[...document.querySelectorAll('#play svg text')].filter(t=>t.getAttribute('font-size')=='8').map(t=>t.textContent).join('')")==want,f'deal picture marks {want}')
    setst({'node':'s6','np':4},'#play');ok(g.locator('#play svg[aria-label*="1st and 3rd"]').count()==1,'last tiles picture')
    for n in ['c1','c2','c5','c6','c8']: setst({'node':n,'np':4},'#play');ok(g.locator('#play .lab svg[aria-hidden]').count()==3,'face down tiles pictured on '+n)
    for n in ['c3','c7']: setst({'node':n,'np':4},'#play');ok(g.locator('#play .lab').count()==2 and 'never looked at' in g.inner_text('#play .felt'),'blind pass pictured on '+n)
    setst({'node':'d2','np':4},'#play');ok(g.eval_on_selector_all('#play .xc','e=>e.map(x=>x.textContent)')==['X','C'],'X or C shown on card lines')
    setst({'node':'dy','np':4},'#play');ok('Everyone can see these' in g.inner_text('#play .felt'),'face up pictured when calling')
    setst({'node':'x1','np':4},'#play');ok('Face up means' in g.inner_text('#play'),'face up explained on dead hand')
    setst({'node':'m2','np':4},'#play');ok('not just the one you picked' in g.inner_text('#play'),'any tile can swap')
    setst({'node':'m2b','np':4},'#play');ok('as many Jokers' in g.inner_text('#play'),'more than one swap')
    for n in ['m3','e1']: setst({'node':n,'np':4},'#play');ok('Say its name right' in g.inner_text('#play'),'name the discard right on '+n)
    setst({'node':'w2','np':4},'#play');ok('Everyone pays double' in g.inner_text('#play'),'who pays shown at game over')
    setst({'how':'m','val':50},'#score');ok('pays South 4 times' in g.inner_text('#howNote') and 'Paying is how you keep score' in g.inner_text('#score'),'wrong name explained')
    setst({'how':'d','val':50},'#score');ok(g.inner_text('#howNote').strip()=='','note only for a wrong name')
    # from the 10 beginner games: after a call you finish your turn, the turn step can call or end the game, a wrong win claim is handled,
    # the Score tab remembers how they won and the hand's points, and the deal's last tiles say who takes which
    setst({'node':'dy','np':4},'#play');tap('Done, finish');ok(st()['node']=='m2','after a call you go on to swap and discard')
    setst({'node':'m1','np':4},'#play');ok('I want the tile just thrown' in g.inner_text('#play .opts') and 'The tiles ran out' in g.inner_text('#play .opts'),'your turn can still call or end')
    tap('I want the tile just thrown');ok(st()['node']=='d1','call from your turn')
    setst({'node':'w1','np':4},'#play');tap('Oops');ok(st()['node']=='w3','oops asks if tiles were shown');tap('No, they stayed');tap('It’s my turn, keep');ok(st()['node']=='m2','oops goes back to your turn')
    setst({'node':'w0','np':4},'#play');ok('Two of us want it to win' in g.inner_text('#play'),'two want it to win');tap('Two of us');ok(st()['node']=='d3w','who gets a win');tap('I get it');ok(st()['node']=='w1' and st()['how']=='d','win on a discard remembered')
    setst({'node':'w0','np':2},'#play');ok('Two of us' not in g.inner_text('#play'),'not with 2 players')
    setst({'node':'m1','np':4,'goal':'pairs','how':'d','val':25},'#play');tap('Yes, I win');tap('All good');S2=st();ok(S2['how']=='p' and S2['val']==50 and S2['jok']=='x','picked win and hand points carried to the Score tab '+str([S2['how'],S2['val'],S2['jok']]))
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
    ok('Seven Pairs' not in g.inner_text('#hands') and 'C hands are left out' in g.inner_text('#hands'),'C hands left out once a group is face up')
    ok('Face up' in g.inner_text('#mine') and 'On your rack' in g.inner_text('#mine'),'face-up tiles shown apart')
    g.click('[data-upm]');ok(g.locator('[data-add]:visible').count()==9,'done marking')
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
    g.wait_for_timeout(200);ok(g.evaluate("location.hash")=='#hands' and 'Tap the tiles you laid on top of your rack' in g.inner_text('#hands') and g.locator('#mine [data-up]').count()==7,'it opens the finder ready to mark')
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
    g.wait_for_timeout(1300);gam(85,-85);g.wait_for_timeout(300);ok(all(backs()),'passing straight up is not a flip')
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
    ok(not err,err[:5]);ok(not req,('outside requests',req[:3]))
    print('checks',len(R),'failed',R.count(False));b.close()
sys.exit(1 if R.count(False) else 0)
