"""Actual offline Chromium, Python parity and interactions."""
import hashlib,importlib.util,sys,pathlib,random,math,json,os,itertools
import numpy as np
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve()
html=root/'simulation.html'
if not html.exists(): html=root.parent/'simulation.html'
source=next(x for x in [root.parent/'08_Schallwellen_Luftsaeulen.py',root.parent/'schallwellen_luftsaeulen.py'] if x.exists())
assert hashlib.sha256(source.read_bytes()).hexdigest()=="fc93bd9a98592267f5930e38619c509564708346f48da33be2e1bc545f10bf94"
spec=importlib.util.spec_from_file_location('reference08',source);ref=importlib.util.module_from_spec(spec);sys.modules['reference08']=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[];console=[]
def check(name,condition,detail=''):
    r={'name':name,'passed':bool(condition),'detail':str(detail)};results.append(r);print(('OK' if condition else 'FAIL'),name,detail,flush=True)
def near(a,b,tol=1e-10):return np.allclose(a,b,rtol=tol,atol=tol)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 def page(w=1366,h=768,dpr=1):
  ctx=b.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True)
  pg=ctx.new_page();pg.on('pageerror',lambda e: errors.append(str(e)));pg.on('request',lambda r:requests.append(r.url));pg.on('console',lambda m:console.append([m.type,m.text]) if m.type in ('warning','error') else None)
  pg.goto(html.as_uri());pg.wait_for_timeout(120);return ctx,pg
 ctx,pg=page()
 def state():return pg.evaluate('({p,t,running,vis})')
 def val(k,x):pg.locator('#'+k+'-field').fill(str(x));pg.locator('#'+k+'-field').press('Enter')
 def slid(k,x):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',x)
 def advance(x):pg.evaluate('x=>{stop();t=x*period(p);draw()}',x)
 def shot(name):pg.screenshot(path=str(root/name),full_page=True)
 def curves(svg,k):return pg.locator('#'+svg+' [data-curve="'+k+'"]').count()
 def counts(svg,k):return pg.locator('#'+svg+' [data-'+k+']').count()
 def text(id):return pg.locator('#'+id).inner_text()
 def bounds():
  return pg.evaluate('''()=>({page:[document.documentElement.scrollWidth,innerWidth,document.documentElement.scrollHeight,innerHeight],body:document.querySelector("main").getBoundingClientRect().bottom,svgs:[...document.querySelectorAll("svg")].map(s=>({w:s.clientWidth,h:s.clientHeight,overflow:[...s.querySelectorAll("text")].filter(e=>{let b=e.getBBox(),m=e.getCTM(),a=[new DOMPoint(b.x,b.y).matrixTransform(m),new DOMPoint(b.x+b.width,b.y+b.height).matrixTransform(m),new DOMPoint(b.x,b.y+b.height).matrixTransform(m),new DOMPoint(b.x+b.width,b.y).matrixTransform(m)];return a.some(p=>p.x< -1.5||p.x>s.clientWidth+1.5||p.y< -1.5||p.y>s.clientHeight+1.5)}).map(e=>e.textContent)}))})''')
 check('Offline-Start, fünf Grafiken, 183 longitudinale Teilchen',pg.url.startswith('file:') and pg.locator('svg').count()==5 and pg.locator('[data-point=particle]').count()==183)
 check('Defaultparameter und Beginn',state()=={'p':{'L':.6,'c':340,'f':500,'n':1,'A':20,'probe':50,'mode':0,'ends':0,'correction':False,'speed':1},'t':0,'running':False,'vis':{'nodes':True,'hulls':True}})
 check('Anfang nur Zeitpunkte statt Zukunftskurven',all(curves(i,'signal')==0 and counts(i,'point')==1 for i in ('tp','tv')))
 check('Modusabhängige Steuerung',not pg.locator('#n-row').is_visible() and pg.locator('#f-row').is_visible() and pg.locator('#ends').is_disabled() and pg.locator('#correction').is_disabled())
 check('Dezimalkomma und kursiver Wert', '0,68 m' in text('info') and pg.locator('#info i').count()>=5)
 shot('HTML_MW08_Start_1366x768.png')
 # Numeric parity across all parameters plus seeded random and exact boundary points.
 cases=[]
 for L,c,A,e,n,cor in itertools.product([.3,.6,2],[300.,340.,370.],[0,20,100],range(4),range(1,9),[False,True]):
  q=ref.Params(L=L,c=c,A=A,ends=e,n=n,mode=1,correction=cor)
  cases += [(q,q.left,0),(q,q.right,.25*q.period),(q,q.L*.37,.63*q.period)]
 for L,c,f,A in itertools.product([.3,.6,2],[300,340,370],[100,500,1800],[0,20,100]):
  q=ref.Params(L=L,c=c,f=f,A=A);cases += [(q,0,0),(q,L*.27,.75*q.period),(q,L,3*q.period)]
 rng=random.Random(808)
 for i in range(250):
  q=ref.Params(L=rng.uniform(.3,2),c=rng.uniform(300,370),A=rng.uniform(0,100),f=rng.uniform(100,1800),probe=rng.uniform(0,100),mode=i%2,ends=i%4,n=rng.randint(1,8),correction=bool(i%3))
  cases.append((q,rng.uniform(q.left,q.right),rng.uniform(0,3*q.period)))
 data=[[vars(q),x,u] for q,x,u in cases]
 actual=pg.evaluate('''data=>data.map(([q,x,t])=>[...fields(q,x,t),freq(q),lambda(q),period(q),Leff(q),left(q),right(q),vhat(q),phat(q),probe(q),nodes(q,'p'),nodes(q,'v')])''',data)
 errors_num=[]
 for (q,x,u),a in zip(cases,actual):
  target=[*ref.fields(q,x,u),q.freq,q.wavelength,q.period,q.Leff,q.left,q.right,q.vhat,q.phat,q.xp]
  errors_num.append(max(abs(np.array(a[:12])-np.array(target))))
  assert near(a[:12],target) and near(a[12],ref.nodes(q,'p')) and near(a[13],ref.nodes(q,'v'))
 check(f'Python-Parität: {len(cases)} Fälle / 12 skalare Größen und beide Knotenmengen',True,f'max. absolute Abweichung {max(errors_num):.3g}')
 check('Anfangswelle: Druck/Schnelle gleichphasig',near(pg.evaluate('fields(p,0,0)[2]'),ref.RHO*340*pg.evaluate('fields(p,0,0)[1]')))
 for k,x in [('L','0,75'),('c','345'),('f','625,5'),('A','42,5'),('probe','33'),('speed','0,5')]:
  val(k,x);exp=float(x.replace(',','.'));check('Direkte Eingabe '+k,near(state()['p'][k],exp) and near(float(pg.locator('#'+k+'-range').input_value()),exp))
 for k,x in [('L','NaN'),('f','1'),('A','101')]:
  prev=state()['p'];val(k,x);check('Ungültig verworfen '+k,state()['p']==prev)
 for k,x in [('L',.81),('c',350),('f',700),('A',51),('probe',44),('speed',1.25)]:
  slid(k,x);check('Regler synchronisiert '+k,near(state()['p'][k],x) and near(float(pg.locator('#'+k+'-field').input_value().replace(',','.')),x))
 pg.locator('#f-range').press('ArrowRight');check('Tastaturschritt Frequenz',near(state()['p']['f'],710))
 pg.locator('#reset').click();advance(.35);old=state()['t'];val('probe',70)
 check('Messortänderung bewahrt Zeit und zeigt neue Probe',state()['t']==old and near(state()['p']['probe'],70) and '0,42 m' in text('live'))
 check('Fortschreitender Kurvenaufbau mit Ende am aktuellen Zeitpunkt',all(curves(i,'signal')==1 for i in ('tp','tv')) and pg.evaluate("()=>{let e=document.querySelector('#tp [data-curve=signal]'),c=document.querySelector('#tp-clip rect');return Math.abs(e.points.getItem(e.points.numberOfItems-1).x-(+c.getAttribute('x')+ +c.getAttribute('width')*t/end()))<.002}"))
 check('Teilchen bewegen sich ausschließlich längs ohne Kreuzung',pg.evaluate("()=>{let a=[...document.querySelectorAll('#particle [data-point=particle]')].filter((_,i)=>i%3===0);return a.every((e,i)=>i===0||+e.dataset.x>+a[i-1].dataset.x)}"))
 shot('HTML_MW08_Welle_1366x768.png')
 pg.locator('#mode').select_option('1');check('Luftsäulenmodus: Mode statt Frequenz, Zeit null',state()['p']['mode']==1 and state()['t']==0 and pg.locator('#n-row').is_visible() and not pg.locator('#f-row').is_visible())
 check('Skriptbeispiel ohne Endkorrektur',near(pg.evaluate('[freq(p),Leff(p)]'),[340/1.2,.60]))
 pg.locator('#correction').check();check('Skriptbeispiel mit Endkorrektur und zwei virtuellen Enden',near(pg.evaluate('[freq(p),Leff(p)]'),[340/1.26,.63]) and pg.locator('[data-boundary=effective]').count()==2)
 val('n',2);check('Mode 2: doppelte Eigenfrequenz',near(pg.evaluate('freq(p)'),680/1.26))
 val('n','2,5');check('Nur ganzzahlige Mode',state()['p']['n']==2)
 slid('n',3);check('Mode-Regler',state()['p']['n']==3)
 val('n',2);advance(.15);shot('HTML_MW08_OffenOffen_1366x768.png')
 for e in range(4):
  pg.locator('#ends').select_option(str(e));advance(.23)
  check('Randbedingung Rohrform '+str(e),pg.evaluate("()=>[[left(p),leftOpen(p)],[right(p),rightOpen(p)]].every(([x,o])=>Math.abs(fields(p,x,t)[o?2:1])<1e-8)"))
  check('Rohrende visuell '+str(e),pg.locator('[data-boundary=closed]').count()==[0,2,1,1][e])
  if e==2:shot('HTML_MW08_GeschlossenOffen_1366x768.png')
 pg.locator('#nodes').uncheck();check('Knoten unabhängig ausblendbar',not counts('xp','node') and curves('xp','hull')==2)
 pg.locator('#nodes').check();pg.locator('#hulls').uncheck();check('Hüllen unabhängig ausblendbar',counts('xp','node')>0 and curves('xp','hull')==0)
 pg.locator('#reset').click();check('Reset auf alle Startwerte',state()['p']=={'L':.6,'c':340,'f':500,'n':1,'A':20,'probe':50,'mode':0,'ends':0,'correction':False,'speed':1} and state()['vis']=={'nodes':True,'hulls':True} and state()['t']==0)
 val('speed','0,25');pg.locator('#play').click();pg.wait_for_timeout(270);pg.locator('#play').click()
 ts=state()['t'];check('Realer Start und Pause',ts>0 and not state()['running'])
 pg.wait_for_timeout(100);check('Pause hält Zeit',state()['t']==ts)
 pg.locator('#play').click();pg.wait_for_timeout(180);pg.locator('#play').click();check('Fortsetzen',state()['t']>ts)
 pg.locator('#rewind').click();pg.locator('#play').click();pg.wait_for_timeout(70);val('speed','0,5');check('Tempoänderung bewahrt Laufzustand',state()['running'] and state()['t']>0 and near(state()['p']['speed'],.5))
 pg.locator('#play').click();pg.locator('#rewind').click();check('Anfang',state()['t']==0 and not state()['running'])
 advance(2.94);pg.locator('#play').click();pg.wait_for_timeout(350);check('Automatisches Ende nach 3 Perioden',not state()['running'] and near(state()['t'],pg.evaluate('end()')))
 pg.locator('#play').evaluate("e=>e.addEventListener('click',()=>window.restartState={t,running},{once:true})");pg.locator('#play').click();check('Neustart nach Ende',pg.evaluate('restartState.running&&restartState.t===0'));pg.locator('#play').click()
 val('A',0);advance(.5);check('Nullamplitude ohne Auslenkung, Druck und Schnelle',pg.evaluate("()=>fields(p,.2,t).every(x=>x===0)&&[...document.querySelectorAll('[data-point=particle]')].every(e=>+e.dataset.x===+e.dataset.equilibrium)"))
 shot('HTML_MW08_Nullamplitude_1366x768.png')
 ctx.close()
 # 8 viewport/DPR combinations, 12 boundary scenarios each
 for w,h,dpr in [(1920,1080,1),(1366,768,1),(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1000,690,1),(1000,690,1.25),(390,844,2)]:
  ctx,pg=page(w,h,dpr);pg.locator('#mode').select_option('1');pg.locator('#ends').select_option('2');val('n',8);advance(.13)
  suff=f'{w}x{h}_DPR{str(dpr).replace(".","_")}'
  shot('HTML_MW08_Mischform_'+suff+'.png')
  result=bounds();check(suff+' vollständige sichtbare Grafik',result['page'][0]==w and (w<881 or result['page'][2]<=h+1) and all(not x['overflow'] for x in result['svgs']),result)
  pg.locator('#mode').select_option('0');advance(.55);shot('HTML_MW08_Welle_'+suff+'.png')
  bad=[]
  for e,L,c,A in [(e,L,c,A) for e,L,c,A in [(0,.3,370,100),(1,2,300,0),(2,.3,300,20),(3,2,370,100),(0,2,300,100),(1,.3,370,20),(2,2,370,0),(3,.3,300,100)]]+[(0,.3,300,100),(1,2,370,20),(2,.3,370,0),(3,2,300,100)]:
   pg.evaluate("([e,L,c,A])=>{p={...p,mode:1,ends:e,L,c,A,n:8,correction:true};t=.23*period(p);sync();draw()}",[e,L,c,A])
   z=bounds()
   if z['page'][0]!=w or (w>=881 and z['page'][2]>h+1) or any(x['overflow'] for x in z['svgs']):bad.append(z)
  check(suff+' 12 Randparameterfälle ohne Abschneiden',not bad,bad)
  ctx.close()
 check('Keine externen Ressourcenabrufe',all(x.startswith('file:') for x in requests),requests)
 check('Keine JS-Fehler, Konsolenwarnungen/-fehler',not errors and not console,(errors,console))
 b.close()
(root/'html-results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2))
print(f'FINAL {sum(x["passed"] for x in results)} / {len(results)}',flush=True)
assert all(x['passed'] for x in results)
