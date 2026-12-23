"""Offline standalone HTML MW09: independently execute and compare approved Python."""
import importlib.util,sys,pathlib,random,math,json,os,hashlib
import numpy as np
from playwright.sync_api import sync_playwright
root=pathlib.Path(__file__).parent.resolve()
html=root/'simulation.html'
if not html.exists(): html=root.parent/'simulation.html'
source=root.parent/'dopplereffekt.py'
if not source.exists(): source=root.parent/'09_Akustischer_Dopplereffekt.py'
spec=importlib.util.spec_from_file_location('reference09',source);ref=importlib.util.module_from_spec(spec);sys.modules['reference09']=ref;spec.loader.exec_module(ref)
results=[];errors=[];requests=[];console=[]
def check(name,condition,detail=''):
    r={'name':name,'passed':bool(condition),'detail':str(detail)};results.append(r);print(('OK' if condition else 'FAIL'),name,detail,flush=True)
def near(a,b,rtol=1e-9,atol=1e-10):return bool(np.allclose(a,b,rtol=rtol,atol=atol,equal_nan=True))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pd(q):return {k:getattr(q,k) for k in ('c','f','vQ','vB','Ma','mode','direction','xQ','yQ','xB','yB','duration')}
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 def newpage(W,H,dpr):
  c=b.new_context(viewport={'width':W,'height':H},device_scale_factor=dpr,offline=True)
  q=c.new_page();q.on('pageerror',lambda e: errors.append(str(e)));q.on('request',lambda r:requests.append(r.url));q.on('console',lambda m:console.append([m.type,m.text]) if m.type in ('warning','error') else None)
  q.goto(html.as_uri());q.wait_for_timeout(120);return c,q
 ctx,pg=newpage(1366,768,1)
 def state(q=pg):return q.evaluate('({p,t,running,showwave,showlambda})')
 def val(k,x):pg.locator('#'+k+'-field').fill(str(x));pg.locator('#'+k+'-field').press('Enter')
 def slid(k,x):pg.locator('#'+k+'-range').evaluate('(e,v)=>{e.value=String(v);e.dispatchEvent(new Event("input",{bubbles:true}))}',x)
 def advance(x,q=pg):q.evaluate('x=>{stop();t=Math.min(x,end(p));draw()}',x)
 def shot(name,q=pg):q.wait_for_timeout(120);q.screenshot(path=str(root/name),full_page=True,scale='css')
 def text(id):return pg.locator('#'+id).inner_text()
 def orient(q):return q.evaluate('()=>({scroll:document.documentElement.scrollWidth,w:innerWidth,h:innerHeight,height:document.documentElement.scrollHeight,svgs:[...document.querySelectorAll("svg")].map(s=>{const r=s.getBoundingClientRect();return [r.width,r.height,r.left,r.right,s.viewBox.baseVal.width,s.viewBox.baseVal.height]})})')
 def drag(q,key,dx,dy):
  start=q.evaluate('key=>{const e=[...document.querySelectorAll("#wave [data-object]")].find(x=>x.dataset.object===key),r=document.querySelector("#wave").getBoundingClientRect();return [r.left+Number(e.getAttribute("cx"))*r.width/waveChart.W,r.top+Number(e.getAttribute("cy"))*r.height/waveChart.H]}',key)
  target=q.evaluate('([dx,dy])=>{const r=document.querySelector("#wave").getBoundingClientRect();return [r.left+waveChart.X(dx)*r.width/waveChart.W,r.top+waveChart.Y(dy)*r.height/waveChart.H]}',[dx,dy])
  q.mouse.move(*start);q.mouse.down();q.mouse.move(*target,steps=6);q.mouse.up();q.wait_for_timeout(80)
 default={'p':{**pd(ref.Params()),'speed':1},'t':0,'running':False,'showwave':True,'showlambda':True}
 check('Freigegebene Python-Quelle bytegleich',sha(source)=='359ceb660f2d8d48b5baac4f9b3a1c875c84455f67145529a577b729b2d5df1e')
 check('Offline-Start, zwei SVGs und Startobjekte',pg.url.startswith('file:') and pg.locator('svg').count()==2 and pg.locator('#wave [data-object="Q"]').count()==2 and pg.locator('#wave [data-object="B"]').count()==2)
 check('Defaultparameter, Zeitfenster und Checkboxen',state()==default and pg.locator('#duration').input_value()=='0.08' and pg.locator('#vB-field').is_disabled())
 check('Keine vorweggenommene Ankunft',pg.locator('#timeline [data-emission]').count()==1 and pg.locator('#timeline [data-arrival]').count()==0 and 'vor Signalankunft' in text('info'))
 shot('HTML09_Start_1366x768.png')
 cases=[]
 for mode in (0,1,2):
  for c in (300,340,370):
   for f in (100,440,1000):
    for vq in (-250,-40,0,85,250):
     for vb in (-250,-40,0,85,250):cases.append(ref.Params(c=c,f=f,vQ=vq,vB=vb,mode=mode))
 for mode in (0,1,2):
  for xB,yB in ((-10,0),(0,2),(4,6),(-3,-8),(20,-20)):
   for vq in (-250,0,100,250):
    for vb in (-250,0,85,250):cases.append(ref.Params(mode=mode,xB=xB,yB=yB,vQ=vq,vB=vb,duration=.16))
 rng=random.Random(909)
 for _ in range(260):
  xQ,yQ,xB,yB=[rng.uniform(-20,20) for _ in range(4)]
  if math.hypot(xB-xQ,yB-yQ)>=ref.MIN_GAP:cases.append(ref.Params(c=rng.uniform(300,370),f=rng.uniform(100,1000),vQ=rng.uniform(-250,250),vB=rng.uniform(-250,250),mode=rng.choice([0,1,2]),xQ=xQ,yQ=yQ,xB=xB,yB=yB,duration=rng.choice([.08,.16,.32])))
 for Ma in (.8,1,1.00001,1.4,2):
  for d in (-1,1):
   for x,y in ((0,0),(-8,3),(10,-4)):cases.append(ref.Params(mode=3,Ma=Ma,direction=d,xQ=x,yQ=y))
 num=[];par=[]
 for q in cases:
  for t in (0,q.end*.35,q.end*.7,q.end*.93,q.end):
   num.append([pd(q),t]);par.append((q,t))
 js=[]
 for j in range(0,len(num),200):
  js+=pg.evaluate('cs=>cs.map(([q,t])=>({end:end(q),f:fronts(q,t),a:arrivals(q,t),r:retarded(q,t),i:instantaneous(q,t),m:measured(q,t),co:cone(q,t),lp:lplus(q),lm:lminus(q),mu:mu(q)}))',num[j:j+200])
 def asnan(v):return float('nan') if v is None else v
 max_time=max_ray=max_f=max_front=max_cone=0.;events=0
 ok={k:True for k in ('end','fronts','arrivals','retarded','freq','measured','cone','lambda')}
 for (q,t),z in zip(par,js):
  er,x,r=ref.fronts(q,t);aa=ref.arrivals(q,t);rr=ref.retarded(q,t);ii=ref.instantaneous(q,t);mm=ref.measured(q,t);co=ref.cone(q,t)
  ok['end'] &= near(q.end,z['end'],1e-10,1e-12)
  fe=z['f'];ok['fronts'] &= len(er)==len(fe['e']) and near(er,fe['e']) and near(x,fe['x']) and near(r,fe['r'])
  if len(er) and len(er)==len(fe['e']):max_front=max(max_front,np.max(np.abs(x-fe['x'])),np.max(np.abs(r-fe['r'])))
  ok['arrivals'] &= len(aa)==len(z['a']) and near(aa,z['a'],1e-10,1e-12)
  if len(aa) and len(aa)==len(z['a']):max_time=max(max_time,np.max(np.abs(aa-z['a'])));events+=len(aa)
  ok['retarded'] &= near(rr,[asnan(v) for v in z['r']],1e-9,1e-9)
  if math.isfinite(rr[0]):max_ray=max(max_ray,abs(rr[0]-z['r'][0]))
  ok['freq'] &= near(ii,asnan(z['i']),1e-9,1e-8)
  if math.isfinite(ii):max_f=max(max_f,abs(ii-z['i']))
  ok['measured'] &= near(mm,asnan(z['m']),1e-9,1e-8)
  ok['cone'] &= (co is None)==(z['co'] is None) and (co is None or near(co,z['co']))
  if co is not None:max_cone=max(max_cone,np.max(np.abs(co-z['co'])))
  ok['lambda'] &= near([q.lplus,q.lminus,q.mu],[asnan(z[k]) for k in ('lp','lm','mu')])
 for k,v in ok.items():check('Python-Parität '+k,v)
 print(f'NUMERIC {len(cases)} parameter cases, {len(num)} states, {events} arrival comparisons; max arrival {max_time:.4g} s, retarded {max_ray:.4g} s, freq {max_f:.4g} Hz, fronts {max_front:.4g} m, cone {max_cone:.4g} m',flush=True)
 check('Unabhängige kollineare Quellfrequenz rechts/links',near(pg.evaluate('()=>[instantaneous({...defaults(),vQ:50},.06),instantaneous({...defaults(),xB:-10,vQ:50},.06)]'),[440*340/(340-50),440*340/(340+50)]))
 check('Unabhängiger Empfänger-Fall',near(pg.evaluate('()=>instantaneous({...defaults(),mode:1,vB:-80},.04)'),440*(340+80)/340))
 check('Unabhängige stationäre 3–4–5-Laufzeit',near(pg.evaluate('()=>arrivals({...defaults(),vQ:0,xB:3,yB:4},.02)[0]'),5/340))
 check('Unabhängiger Mach-Kegel, sin μ und Tangentialorthogonalität',pg.evaluate('()=>{const q={...defaults(),mode:3,Ma:1.6,xQ:-3,yQ:2},t=.05,c=cone(q,t),a=c[0][0],v=c[0][1].map((x,i)=>x-[q.xQ,q.yQ][i]);return Math.abs(Math.sin(mu(q))-1/q.Ma)<1e-12&&Math.abs(v[0]*(a[0]-c[0][1][0])+v[1]*(a[1]-c[0][1][1]))<1e-10}'))
 for k,x,w in [('c','345',345),('f','450',450),('vQ','55,5',55.5),('speed','0,53',.53)]:
  val(k,x);check('Zahleingabe '+k,near(state()['p'][k],w) and near(float(pg.locator('#'+k+'-range').input_value()),w))
 for k,x,w in [('c',330,330),('f',600,600),('vQ',-75,-75),('speed',1.8,1.8)]:
  slid(k,x);check('Regler synchron '+k,near(state()['p'][k],w) and near(float(pg.locator('#'+k+'-field').input_value().replace(',','.').replace('−','-')),w))
 for k,x in [('c','0'),('f','NaN'),('vQ','300'),('speed','0')]:
  before=state()['p'][k];val(k,x);check('Ungültig abgefangen '+k,state()['p'][k]==before and 'Ungültiger Wert' in text('status'))
 pg.locator('#reset').click();pg.locator('#preset1').click();advance(.05);check('Quelle Annäherung, tatsächliche Fronten und Messung',state()['p']['vQ']==50 and pg.locator('#timeline [data-arrival]').count()==len(ref.arrivals(ref.Params(),.05)) and '515,86 Hz' in text('info'))
 shot('HTML09_Quelle_Annaeherung_1366x768.png')
 pg.locator('#presetm').click();advance(.06);check('Quelle Entfernung',state()['p']['vQ']==-50 and '383,59 Hz' in text('info'));shot('HTML09_Quelle_Entfernung_1366x768.png')
 pg.locator('#preset0').click();check('Ruhe gewählt',state()['p']['vQ']==0)
 pg.locator('#mode').select_option('1');check('Empfänger-Modus, nur Empfängergeschwindigkeit aktiv',pg.locator('#vQ-field').is_disabled() and not pg.locator('#vB-field').is_disabled());val('vB','−80,5');advance(.05);check('Empfänger bewegt, Wellenlängen unverändert',state()['p']['vB']==-80.5 and near(pg.evaluate('lplus(p)'),pg.evaluate('lambda0(p)')))
 shot('HTML09_Empfaenger_Annaeherung_1366x768.png')
 pg.locator('#mode').select_option('2');pg.locator('#preset1').click();advance(.045);check('Beide bewegt',state()['p']['vQ']==50 and state()['p']['vB']==-50 and pg.locator('#timeline [data-arrival]').count()>0);shot('HTML09_Beide_Annaeherung_1366x768.png')
 val('vQ','250');val('vB','−250');check('Kollisionsgrenze',pg.evaluate('end(p)<.02 && end(p)>.01999'));advance(.0198);pg.locator('#play').click();pg.wait_for_timeout(250);check('Echter automatischer Stopp vor Begegnung',not state()['running'] and 'Begegnung' in text('status'))
 pg.locator('#mode').select_option('3');check('Mach-Modus getrennt, kein Empfänger/keine Empfangsformel',not pg.locator('#wave [data-object="B"]').count() and pg.locator('#vQ-field').is_disabled() and not pg.locator('#Ma-field').is_disabled() and 'Keine gewöhnliche' in text('remarks'))
 pg.locator('#preset1').click();advance(.04);check('Ma 0,8 unterhalb Schallgeschwindigkeit',state()['p']['Ma']==.8 and pg.evaluate('cone(p,t)===null'))
 pg.locator('#preset0').click();advance(.045);check('Ma 1 Frontenberührung',state()['p']['Ma']==1 and 'Fronten treffen' in pg.locator('#wave').text_content());shot('HTML09_Schallmauer_1366x768.png')
 pg.locator('#presetm').click();advance(.045);check('Ma 1,4 Mach-Kegel und Winkel',state()['p']['Ma']==1.4 and pg.locator('#wave [data-curve="mach-angle"]').count()==1 and '45,58°' in text('info'));shot('HTML09_Machkegel_1366x768.png')
 pg.locator('#direction').select_option('-1');val('Ma','1,6');advance(.04);check('Mach-Richtung umgekehrt, abgeleitete Geschwindigkeit',state()['p']['direction']==-1 and state()['p']['Ma']==1.6 and near(float(pg.locator('#vQ-range').input_value()),-544));shot('HTML09_Machkegel_links_1366x768.png')
 pg.locator('#reset').click();pg.locator('#showwave').uncheck();advance(.03);check('Kreisfronten ausblendbar',not pg.locator('#wave [data-front]').count());pg.locator('#showwave').check();pg.locator('#showlambda').uncheck();check('Wellenlängen ausblendbar','λ' not in pg.locator('#wave').text_content());pg.locator('#showlambda').check()
 pg.locator('#position').click();check('Positionsdialog geöffnet',pg.locator('#positionDialog').evaluate('e=>e.open'))
 for key,v in [('xQ','−6'),('yQ','0'),('xB','2'),('yB','3,5')]:pg.locator('#'+key).fill(v)
 shot('HTML09_Positionsdialog_1366x768.png')
 pg.locator('#applyPosition').click();check('Vier Positionen tatsächlich übernommen',state()['p']['xQ']==-6 and state()['p']['yQ']==0 and state()['p']['xB']==2 and state()['p']['yB']==3.5 and state()['t']==0)
 pg.locator('#position').click();pg.locator('#xB').fill('−6');pg.locator('#yB').fill('0');pg.locator('#applyPosition').click();check('Identische Positionen zurückgewiesen',pg.locator('#positionDialog').evaluate('e=>e.open') and 'mindestens' in text('posError'));pg.locator('#cancelPosition').click()
 drag(pg,'Q',-5,1.2);check('Echter Pointer-Drag Quelle',abs(state()['p']['xQ']+5)<.05 and abs(state()['p']['yQ']-1.2)<.05,state()['p'])
 drag(pg,'B',1,2.1);check('Echter Pointer-Drag Empfänger',abs(state()['p']['xB']-1)<.05 and abs(state()['p']['yB']-2.1)<.05,state()['p'])
 pg.locator('#flyby').click();check('Vorbeiflug-Vorwahl und 160 ms',state()['p']['xQ']==-6 and state()['p']['yB']==2 and state()['p']['duration']==.16)
 advance(.045);check('Vorbeiflug nähert sich, retardierte Richtung gezeichnet',pg.evaluate('instantaneous(p,t)>p.f') and pg.locator('#wave [data-ray-origin]').count()==1 and pg.locator('#timeline [data-arrival]').count()>1);shot('HTML09_2D_Vorbeiflug_Annaeherung_1366x768.png')
 advance(.1);check('Vorbeiflug nach Passage ohne Stopp, Empfangsfrequenz niedriger',pg.evaluate('p.xQ+qv(p)*t>p.xB&&instantaneous(p,t)<p.f&&end(p)===.16'));shot('HTML09_2D_Vorbeiflug_Entfernung_1366x768.png')
 pg.locator('#duration').select_option('0.32');check('320 ms auswählbar und neuer Versuch',state()['p']['duration']==.32 and state()['t']==0)
 pg.locator('#mode').select_option('3');advance(.04);check('Mach-Quellenposition bleibt versetzt',state()['p']['xQ']==-6 and pg.evaluate('cone(p,t)[0][0][0]===p.xQ+qv(p)*t'))
 pg.locator('#reset').click();check('Vollständiger Reset',state()==default)
 pg.locator('#play').click();pg.wait_for_timeout(500);old=state()['t'];check('Reale Wiedergabe',old>.002 and state()['running']);val('speed','2');pg.wait_for_timeout(200);check('Tempoänderung ohne Reset',state()['t']>old and state()['running'])
 pg.locator('#play').click();paused=state()['t'];pg.wait_for_timeout(180);check('Pause hält Zeit',state()['t']==paused and not state()['running'])
 pg.locator('#rewind').click();check('Anfang behält Parameter',state()['t']==0 and state()['p']['speed']==2)
 for W,H,dpr in [(1366,768,1.25),(1366,768,1.5),(1366,768,2),(1000,690,1.25),(1920,1080,1.5),(390,844,2)]:
  c,qpg=newpage(W,H,dpr);qpg.locator('#flyby').click()
  qpg.locator('#wave').scroll_into_view_if_needed();drag(qpg,'Q',-5,1)
  check(f'{W}×{H}, DPR {dpr}: echter Pointer-Drag',abs(state(qpg)['p']['xQ']+5)<.10 and abs(state(qpg)['p']['yQ']-1)<.10)
  drag(qpg,'B',.5,3)
  check(f'{W}×{H}, DPR {dpr}: echter Pointer-Drag Empfänger',abs(state(qpg)['p']['xB']-.5)<.10 and abs(state(qpg)['p']['yB']-3)<.10)
  qpg.locator('#flyby').click();advance(.1,qpg);m0=orient(qpg);qpg.evaluate('()=>{for(let i=0;i<24;i++)draw()}');m1=orient(qpg)
  check(f'{W}×{H}, DPR {dpr}: zwei gültige SVGs, 24 Redraws stabil',m0['svgs']==m1['svgs'] and qpg.evaluate('Math.abs(waveChart.X(1)-waveChart.X(0)+waveChart.Y(1)-waveChart.Y(0))<1e-8') and m1['scroll']<=W+1 and all(v[0]>100 and v[1]>=60 and abs(v[4]-v[0])<1.1 and abs(v[5]-v[1])<1.1 for v in m1['svgs']),m1)
  shot(f'HTML09_2D_{W}x{H}_DPR{str(dpr).replace(".","")}.png',qpg);c.close()
 for W,H in [(1000,690),(1920,1080),(1366,768)]:
  pg.set_viewport_size({'width':W,'height':H});pg.wait_for_timeout(200);m=orient(pg);check(f'Live-Resize {W}×{H}: SVG neu gezeichnet',m['scroll']<=W+1 and all(abs(v[4]-v[0])<1.1 and abs(v[5]-v[1])<1.1 for v in m['svgs']))
 check('Keine externen Ressourcen im Offlinebetrieb',all(v.startswith('file:') for v in requests),requests[:3]);check('Keine ungültigen SVG-Koordinaten',pg.evaluate('()=>[...document.querySelectorAll("svg")].every(s=>!/(?:="NaN|="Infinity)/.test(s.innerHTML))'));check('Keine JavaScript-Fehler',not errors,errors);check('Keine Konsolenwarnung',not console,console)
 ctx.close();b.close()
summary={'passed':sum(v['passed'] for v in results),'total':len(results),'parameter_cases':len(cases),'numeric_states':len(num),'arrival_comparisons':events,'max_errors':{'arrival_s':max_time,'retarded_s':max_ray,'instantaneous_Hz':max_f,'front_m':max_front,'cone_m':max_cone},'sha256_html':sha(html),'sha256_python':sha(source),'results':results}
(root/'html-results.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2));print('FINAL',summary['passed'],'/',summary['total'],flush=True)
sys.exit(0 if summary['passed']==summary['total'] else 1)
