"""Offline Playwright tests for MW03 and approved Python reference.
CHROMIUM_PATH may override the Chromium executable. Run from tests or local html folder."""
from pathlib import Path
import math,random,importlib.util,sys,os,json
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).parent.resolve()
html=here/'simulation.html'
if not html.exists(): html=here.parent/'simulation.html'
src=here.parent/'03_Gegenlaeufige_Einzelstoerungen.py'
if not src.exists():src=here.parent/'gegenlaeufige_einzelstoerungen.py'
spec=importlib.util.spec_from_file_location('reference_mw03',src);ref=importlib.util.module_from_spec(spec);sys.modules[spec.name]=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[];console=[]
def check(name,condition,detail=''):
    r={'name':name,'passed':bool(condition),'detail':str(detail)};results.append(r);print(('OK' if condition else 'FAIL'),name,detail,flush=True)
def near(a,b,tol=1e-10):return bool(np.allclose(a,b,rtol=tol,atol=tol))
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 ctx=b.new_context(viewport={'width':1366,'height':768},offline=True)
 pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.on('console',lambda m:console.append([m.type,m.text]) if m.type in ('warning','error') else None)
 pg.goto(html.as_uri());pg.wait_for_timeout(200)
 def state(page=pg):return page.evaluate('({p,t,running,vis,end:end(p),crossing:crossing(p)})')
 def val(k,x):pg.locator('#'+k+'-field').fill(str(x));pg.locator('#'+k+'-field').press('Enter')
 def slid(k,x):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',x)
 def scrub(x,page=pg):page.locator('#time').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',x)
 def shot(name,page=pg):page.screenshot(path=str(here/name),full_page=True)
 defs={'A1':4,'A2':4,'b1':3,'b2':3,'x1':4,'x2':16,'c':1,'tempo':1,'xp':10,'sign1':1,'sign2':1}
 check('Offline-Start, alle drei Kurven und Messpunkt',pg.url.startswith('file:') and pg.locator('#plot [data-curve]').count()==3 and pg.locator('#plot [data-point]').count()==3)
 check('Defaultparameter und Beginn',state()['p']==defs and state()['t']==0 and not state()['running'])
 check('Indizes, Kursivgrößen und Einheiten in Ausgabe',pg.locator('#readS i').count()==4 and pg.locator('#readV sub').count()==2)
 shot('HTML_MW03_Start_1366x768.png')
 # independent parity: randomized physically allowed cases, both signs, 5 times, 101 x positions
 rng=random.Random(3103);cases=[];py=[]
 for sign1 in (-1,1):
  for sign2 in (-1,1):
   for j in range(10):
    q=ref.Params(A1=rng.uniform(0,8),A2=rng.uniform(0,8),b1=rng.uniform(.6,4),b2=rng.uniform(.6,4),x1=rng.uniform(2,8),x2=rng.uniform(12,18),c=rng.uniform(.5,4),sign1=sign1,sign2=sign2)
    xs=np.linspace(0,20,101)
    for t in (0,q.crossing*.8,q.crossing,q.crossing*1.1,q.end):
     z=ref.model(q,xs,t)
     cases.append([q.__dict__,xs.tolist(),t])
     py.extend([[float(z[k][i]) for k in ('s1','s2','s','v1','v2','v')] for i in range(len(xs))])
 js=pg.evaluate('cs=>cs.flatMap(([p,xs,t])=>xs.map(x=>{let z=model(p,x,t);return [z.s1,z.s2,z.s,z.v1,z.v2,z.v]}))',cases)
 diff=np.abs(np.asarray(js)-np.asarray(py));check(f'Python-Parität: {len(py)} Ort-Zeit-Fälle × 6 Werte',near(js,py),f'max. abs. Auslenkungsfehler {np.max(diff[:,:3]):.4g} cm; Schnellenfehler {np.max(diff[:,3:]):.4g} cm/s')
 check('Lineare Addition von Elongationen und Schnellen',all(near(r[0]+r[1],r[2]) and near(r[3]+r[4],r[5]) for r in js))
 check('Kompakter Bereich und glatter Rand',pg.evaluate('()=>[.6,2,4].every(b=>[-b,-b/2,b/2,b].every(u=>pulse(u,3,b).every(v=>v===0)))'))
 check('Keine Reflexion / kein Rücklauf nach Ende',pg.evaluate('()=>{let q=defaults();return [end(q),end(q)+10].every(t=>Array.from({length:101},(_,i)=>model(q,i*.2,t)).every(z=>z.s===0))}'))
 check('Formkonstanz nach Translation',pg.evaluate('()=>{let q=defaults(),t=.8;return Array.from({length:101},(_,i)=>-2+i*.04).every(u=>Math.abs(model(q,q.x1+q.c*t+u,t).s1-model(q,q.x1+u,0).s1)<1e-12&&Math.abs(model(q,q.x2-q.c*t+u,t).s2-model(q,q.x2+u,0).s2)<1e-12)}'))
 for k,raw,expected in [('A1','3,5',3.5),('b1','1,6',1.6),('x1','6,1',6.1),('A2','5,3',5.3),('b2','2,6',2.6),('x2','14,2',14.2),('c','1,8',1.8),('tempo','1,3',1.3),('xp','8,4',8.4)]:
  val(k,raw);check('Zahleingabe synchron: '+k,near(state()['p'][k],expected) and near(float(pg.locator('#'+k+'-range').input_value()),expected))
 for k,x in [('A1',4.),('b1',3.),('x1',4.),('A2',4.),('b2',3.),('x2',16.),('c',1.),('tempo',1.),('xp',10.)]:
  slid(k,x);check('Regler synchron: '+k,near(state()['p'][k],x) and near(float(pg.locator('#'+k+'-field').input_value().replace(',','.')),x))
 for k,x in [('c','0'),('A1','NaN'),('xp','21'),('b2','Infinity')]:
  before=state()['p'][k];val(k,x);check('Ungültiger Wert abgewiesen: '+k,state()['p'][k]==before and 'Ungültiger Wert' in pg.locator('#status').inner_text())
 pg.locator('#reset').click();scrub(state()['crossing'])
 check('Konstruktive Interferenz am Messort',near(pg.evaluate('model(p,p.xp,t).s'),8) and pg.locator('#message').inner_text().startswith('Überlagerung'))
 check('Messort mit s1/s2/s und v1/v2/v',all(s in pg.locator('#readS').inner_text() for s in ('4 cm','8 cm')) and 'cm/s' in pg.locator('#readV').inner_text())
 shot('HTML_MW03_Konstruktiv_1366x768.png')
 for k,id_ in [('s1','s1'),('s2','s2'),('s','sum')]:
  pg.locator('#'+id_).uncheck();check('Kurve/Punkt unabhängig ausgeblendet: '+k,pg.locator(f'[data-curve="{k}"],[data-point="{k}"]').count()==0);pg.locator('#'+id_).check()
 pg.locator('#point').uncheck();check('Messpunkt ausblendbar',pg.locator('[data-point]').count()==0 and 'ausgeblendet' in pg.locator('#readS').inner_text());pg.locator('#point').check()
 old=state()['t'];val('xp','9');check('Messort ändert Zeit nicht',near(state()['t'],old) and state()['p']['xp']==9)
 box=pg.locator('#plot').bounding_box();geom=pg.evaluate('plotGeom');pg.mouse.click(box['x']+geom['left']+geom['w']*11/20,box['y']+100)
 check('Diagrammklick setzt Messort',near(state()['p']['xp'],11))
 pg.locator('#plot').focus();pg.locator('#plot').press('ArrowRight');check('Tastatur setzt Messort fein',near(state()['p']['xp'],11.1))
 old=state()['t'];val('tempo','0,5');check('Tempoänderung lässt Phase bei Pause unverändert',near(state()['t'],old))
 pg.locator('input[name=sign2][value="-1"]').check();check('Talwahl und Parameterwechsel beginnen bei null',state()['p']['sign2']==-1 and state()['t']==0)
 scrub(state()['crossing']);check('Destruktive Interferenz bei bewegtem Träger',abs(pg.evaluate('model(p,p.xp,t).s'))<1e-10 and abs(pg.evaluate('model(p,p.xp,t).v'))>1)
 shot('HTML_MW03_Destruktiv_1366x768.png')
 scrub(state()['crossing']+3);check('Nach Begegnung Einzelprofile unverändert',pg.locator('#message').inner_text().startswith('Nach') and near(pg.evaluate('model(p,p.x1+p.c*t,t).s1'),4) and near(pg.evaluate('model(p,p.x2-p.c*t,t).s2'),-4))
 shot('HTML_MW03_Nach_Begegnung_1366x768.png')
 pg.locator('#reset').click()
 pg.evaluate('''()=>{window.clickTimes=[];document.querySelector("#play").addEventListener("click",()=>clickTimes.push(performance.now()),true)}''')
 pg.locator('#play').click();pg.wait_for_timeout(320);pg.locator('#play').click();at=state()['t'];times=pg.evaluate('clickTimes');expected=(times[-1]-times[-2])/1000
 check('Reale Browserwiedergabe und Pause',abs(at-expected)<.16 and not state()['running'],f'sim={at:.4f}, browser clicks={expected:.4f}')
 pg.wait_for_timeout(100);check('Pause hält Zeit konstant',near(state()['t'],at))
 pg.locator('#play').click();pg.wait_for_timeout(100);val('tempo','0,5');q=state();check('Tempoänderung während Animation erhält Phase und Laufzustand',q['running'] and q['t']>=at)
 pg.locator('#rewind').click();check('Anfang setzt Zeit 0 und stoppt',state()['t']==0 and not state()['running'])
 val('tempo','2');scrub(state()['end']-.015);pg.locator('#play').click();pg.wait_for_timeout(160);q=state();check('Automatisches Ende ohne Reflexion',not q['running'] and near(q['t'],q['end']) and pg.evaluate('model(p,10,t).s')==0)
 pg.locator('#play').click();pg.wait_for_timeout(70);q=state();check('Start nach Ende beginnt neu',q['running'] and q['t']<q['end']/2)
 pg.locator('#sum').uncheck();val('A1','0');val('A2','0');check('Nullamplituden sind wohldefiniert',pg.evaluate('()=>Object.values(model(p,10,t)).every(z=>z===0)'))
 pg.locator('#reset').click();check('Vollständiger Reset',state()['p']==defs and state()['t']==0 and not state()['running'] and all(state()['vis'].values()))
 def bounds(page):
  return page.evaluate('''()=>({page:[document.documentElement.scrollWidth,innerWidth],control:document.querySelector(".checks").getBoundingClientRect().bottom,svg:(()=>{let s=document.querySelector("svg");return {w:s.clientWidth,h:s.clientHeight,overflow:[...s.querySelectorAll("text")].filter(e=>{let b=e.getBBox(),m=e.getCTM(),a=[new DOMPoint(b.x,b.y).matrixTransform(m),new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m),new DOMPoint(b.x,b.y+b.height).matrixTransform(m),new DOMPoint(b.x+b.width,b.y).matrixTransform(m)];return a.some(p=>p.x< -1.5||p.x>s.clientWidth+1.5||p.y< -1.5||p.y>s.clientHeight+1.5)}).map(e=>e.textContent)}})()})''')
 for w,h in [(1920,1080),(1366,768),(1000,645),(390,844)]:
  pg.set_viewport_size({'width':w,'height':h});pg.wait_for_timeout(120);scrub(state()['crossing']);pg.wait_for_timeout(120)
  bb=bounds(pg);check(f'{w}x{h}: Grafikbeschriftungen, Seitenbreite, PC-Bedienelemente',bb['page'][0]<=w and not bb['svg']['overflow'] and (w<881 or bb['control']<=h),bb)
  shot(f'HTML_MW03_Verlaeufe_{w}x{h}.png')
  edge=pg.evaluate('''()=>{let saved={...p},savedT=t,out=[];for(let amp of [0,.1,8])for(let x of [0,20]){p={...saved,A1:amp,A2:amp,xp:x};t=crossing(p);draw();let s=document.querySelector("svg");let overflow=[...s.querySelectorAll("text")].filter(e=>{let b=e.getBBox(),m=e.getCTM(),a=[new DOMPoint(b.x,b.y).matrixTransform(m),new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m),new DOMPoint(b.x,b.y+b.height).matrixTransform(m),new DOMPoint(b.x+b.width,b.y).matrixTransform(m)];return a.some(p=>p.x< -1.5||p.x>s.clientWidth+1.5||p.y< -1.5||p.y>s.clientHeight+1.5)}).map(e=>e.textContent);out.push({amp,x,overflow})}p=saved;t=savedT;draw();return out}''')
  check(f'{w}x{h}: 6 Randfälle ohne abgeschnittene Beschriftung',all(not x['overflow'] for x in edge),[x for x in edge if x['overflow']])
 ctx2=b.new_context(viewport={'width':1000,'height':645},device_scale_factor=2,offline=True)
 p2=ctx2.new_page();p2.on('pageerror',lambda e: errors.append(str(e)));p2.on('request',lambda r:requests.append(r.url))
 p2.goto(html.as_uri());p2.wait_for_timeout(200);scrub(state(p2)['crossing'],p2);p2.wait_for_timeout(100)
 bb=bounds(p2);check('1000x645 DPR 2: vollständige skalierbare Grafik',p2.evaluate('devicePixelRatio')==2 and bb['page'][0]<=1000 and not bb['svg']['overflow'] and bb['control']<=645,bb)
 shot('HTML_MW03_DPR2_1000x645.png',p2)
 check('Keine externen Ressourcenabrufe',all(x.startswith('file:') for x in requests),requests)
 check('Keine JS-Fehler, Konsolenwarnungen oder -fehler',not errors and not console,(errors,console))
 b.close()
(here/'html-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2));print('FINAL',sum(a['passed'] for a in results),'/',len(results))
assert all(a['passed'] for a in results)
