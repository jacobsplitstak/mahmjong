# Random taps on the Score tab with party reminders in the box. After every tap these must hold:
#  1. every saved game's payments add up to 0
#  2. one tap adds or removes at most one game
#  3. only "Add this game to the score", "Nobody won" and "Put it back" can add a game, and only "Undo last game" can remove one
#  4. a reminder never saves anything, and only its own OK button (or Clear) takes it away
#  5. a game is never added by the first tap when it is the very same as the last one
# Usage: python tests/score_fuzz.py [webkit] [runs] [taps]
import json,random,sys,pathlib
from playwright.sync_api import sync_playwright
U=(pathlib.Path(__file__).resolve().parent.parent/'dist'/'index.html').as_uri();K='mahj-buddy-2'
eng='webkit' if 'webkit' in sys.argv else 'chromium';nums=[int(a) for a in sys.argv[1:] if a.isdigit()]
RUNS=nums[0] if nums else 6;TAPS=nums[1] if len(nums)>1 else 90;bad=[];n=0
def snap(c,how,val,jok,won,threw): return f"v2|{how}|{val}|{jok}|{won}|{threw}"
with sync_playwright() as p:
    b=getattr(p,eng).launch();g=b.new_page(viewport={'width':390,'height':844});err=[];g.on('pageerror',lambda e:err.append(str(e)))
    st=lambda:json.loads(g.evaluate("k=>localStorage[k]",K))
    for run in range(RUNS):
        rnd=random.Random(1000+run);np=rnd.choice([2,3,4]);names=['Ann','Ben','Cy','Dee'][:np]+['']*(4-np)
        g.goto(U+'#score');g.evaluate("localStorage.clear()");g.goto('about:blank');g.goto(U+'#score');g.wait_for_timeout(300)
        # learn the saved form of a finished choice from the app itself, so the waiting wins are real ones
        for q in [f'[data-k=np][data-v="{np}"]','[data-k=val][data-v="30"]','[data-k=how][data-v="p"]','[data-k=jok][data-v="y"]','[data-k=won][data-v="0"]','#addWin']:
            g.eval_on_selector(q,'e=>e.click()');g.wait_for_timeout(120)
        c0=st()['log'][0]['c'];pw=[]
        for i in range(rnd.randint(1,4)):
            w=rnd.randrange(np);pw.append({'k':f'ABCD:{i+1}','c':c0 if (w==0 and rnd.random()<.6) else '','w':names[w],'t':'','n':np if rnd.random()<.85 else (np%3)+2})
        o=dict(st(),names=names,log=[],pw=pw,val=0,how='u',jok='u',won=-1,threw=-1)
        g.evaluate("([k,v])=>localStorage[k]=v",[K,json.dumps(o)]);g.goto('about:blank');g.goto(U+'#score');g.wait_for_timeout(300)
        prev=st();asked=False
        for t in range(TAPS):
            r=rnd.random();pwn=len(prev['pw']);act='';key=''
            if r<.45: k=rnd.choice(['val','how','jok','won','threw']);v={'val':rnd.choice([25,30,50]),'how':rnd.choice('dpm'),'jok':rnd.choice('ynx'),'won':rnd.randrange(np),'threw':rnd.randrange(np)}[k];sel=f'#score [data-k={k}][data-v="{v}"]';act='pick'
            elif r<.65: sel='#addWin';act='add'
            elif r<.70: sel='[data-s=draw]';act='draw'
            elif r<.78: sel='#undo';act='undo'
            elif r<.83: sel='[data-s=putback]';act='putback'
            elif pwn: sel='[data-s=pwok]';act='pwok'
            else: continue
            if g.locator(sel).count()==0 or g.locator(sel).first.is_disabled(): continue
            filling=g.inner_text('#res');g.eval_on_selector(sel,'e=>e.click()');g.wait_for_timeout(rnd.choice([60,60,450,800]));n+=1
            s=st();log=s['log'];lk=[e.get('k') for e in log if e.get('k')];pk={w['k'] for w in s['pw']}
            def B(m): bad.append(f'run {run} tap {t} {act} {key}: {m}')
            if any(sum(e['d'])!=0 for e in log): B('payments do not add up to 0')
            if abs(len(log)-len(prev['log']))>1: B('more than one game changed')
            if len(log)>len(prev['log']) and act not in('add','draw','putback'): B('a game was added by '+act)
            if len(log)<len(prev['log']) and act!='undo': B('a game was removed by '+act)
            if pk!={w['k'] for w in prev['pw']} and act!='pwok': B('the reminder changed by '+act)
            if len(log)>len(prev['log']) and len(log)>1 and act=='add' and log[-1].get('c') and log[-1].get('c')==log[-2].get('c') and log[-1]['d']==log[-2]['d'] and not asked: B('the same game again was saved by one tap')
            asked='another game' in g.inner_text('#note')
            prev=s
    ok=not bad and not err
    for x in bad[:12]: print('BAD',x)
    if err: print('page errors',err[:3])
    print('score fuzz:',eng,'runs',RUNS,'taps',n,'bad',len(bad)+len(err));b.close();sys.exit(0 if ok else 1)
