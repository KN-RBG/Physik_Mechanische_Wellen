import os,pathlib,json,importlib.util,types,math
os.environ['MPLBACKEND']='Agg'
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location('mw05',here.parent.parent/'Ueberlagerung_Wellen.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
results=[];errors=[];remote=[]
def check(name,ok,details=''):
 results.append(dict(name=name,passed=bool(ok),details=str(details)));print('OK' if ok else 'FAIL',name,details,flush=True)
rng=np.random.default_rng(20261223);cases=[]
# Compare actual, approved Python functions: exact front masks, signed wave values,
# marker locations and phasor projections for all directions, signs and arrivals.
for k in range(96):
 L=float(rng.choice([8,12,16,24]));a1=float(rng.choice([-2,-1,0,1,2]));a2=float(rng.choice([-2,-1,0,1,2]));l1=float(rng.choice([1,2,4,8]));l2=float(rng.choice([1,2,4,8]));f1=float(rng.choice([.25,.5,1,2]));f2=float(rng.choice([.25,.5,1,2]));d1=int(rng.choice([-1,1]));d2=int(rng.choice([-1,1]));s1=int(rng.choice([-1,1]));s2=int(rng.choice([-1,1]));percent=float(rng.choice([0,25,50,100,150,200]));t=percent/100*L/min(f1*l1,f2*l2)
 if k<24:L=16;a1=a2=1;l1=l2=4;f1=f2=.32;d1=1;d2=-1;s1=1;s2=(-1 if k%2 else 1);percent=[0,25,50,100,150,200][(k//2)%6];t=percent/100*L/min(f1*l1,f2*l2)
 p={'L':L,'waves':[dict(A=a1,**{'lambda':l1},f=f1,dir=d1,sign=s1),dict(A=a2,**{'lambda':l2},f=f2,dir=d2,sign=s2)]}
 xs=np.linspace(0,L,41)
 w1=m.WellenApp.berechne_welle(types.SimpleNamespace(t=t),xs,a1,l1,f1,d1,s1,L)
 w2=m.WellenApp.berechne_welle(types.SimpleNamespace(t=t),xs,a2,l2,f2,d2,s2,L)
 states=[]
 for j,x in enumerate(xs):
  z1=m.local_phasor(x,t,L,a1,l1,f1,d1,s1);z2=m.local_phasor(x,t,L,a2,l2,f2,d2,s2)
  states.append(dict(a=dict(y=float(w1[0][j]),active=bool(w1[2][j])),b=dict(y=float(w2[0][j]),active=bool(w2[2][j])),sum=float(w1[0][j]+w2[0][j]) if w1[2][j] and w2[2][j] else None,z1=[z1.real,z1.imag],z2=[z2.real,z2.imag],zsum=[(z1+z2).real,(z1+z2).imag]))
 nodes,bellies=m.standing_positions(L,a1,l1,f1,d1,s1,a2,l2,f2,d2,s2,t)
 cases.append(dict(p=p,t=t,xs=xs.tolist(),states=states,nodes=nodes.tolist(),bellies=bellies.tolist()))
def field(page,id,val):el=page.locator('#'+id);el.fill(str(val));el.press('Enter')
def observe(p):p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None);p.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http:','https:')) else None)
exe=str(pathlib.Path('release-tools/chromium').resolve())
def layout(page,w,h):
 return page.evaluate('''([w,h])=>{let outside=[];for(const svg of document.querySelectorAll('svg')){if(!svg.getBoundingClientRect().width)continue;const vb=svg.viewBox.baseVal;for(const e of svg.querySelectorAll('text')){const b=e.getBBox(),m=e.getCTM(),im=svg.getCTM().inverse(),t=im.multiply(m),pts=[new DOMPoint(b.x,b.y),new DOMPoint(b.x+b.width,b.y),new DOMPoint(b.x,b.y+b.height),new DOMPoint(b.x+b.width,b.y+b.height)].map(p=>p.matrixTransform(t));if(pts.some(p=>p.x<-.5||p.y<-.5||p.x>vb.width+.5||p.y>vb.height+.5))outside.push({text:e.textContent,svg:svg.id,pts:pts.map(p=>[p.x,p.y]),size:[vb.width,vb.height]})}}return {sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,axes:outside,main:document.querySelector("#diagramm").getBoundingClientRect().width,phasor:document.querySelector("#phasor-panel").getBoundingClientRect().width}}''',[w,h])
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote']);ctx=br.new_context(viewport={'width':1366,'height':768},offline=True);page=ctx.new_page();observe(page);page.goto((here.parent/'simulation.html').resolve().as_uri())
 check('Standalone-Datei offline',page.locator('#diagramm').count()==1 and page.locator('#phasor-panel').is_hidden())
 js=page.evaluate('''rows=>rows.map(r=>({states:r.xs.map(x=>model(r.p,x,r.t)),...standingPositions(r.p,r.t)}))''',cases)
 maxwave=maxphase=maxmarkers=0;bad=0;count=0
 for py,v in zip(cases,js):
  for a,b in zip(py['states'],v['states']):
   for k in ('a','b'):
    count+=1
    if a[k]['active']!=b[k]['active']:bad+=1
    maxwave=max(maxwave,abs(a[k]['y']-b[k]['y']))
   if (a['sum'] is None)!=(b['sum'] is None):bad+=1
   elif a['sum'] is not None:maxwave=max(maxwave,abs(a['sum']-b['sum']))
   for k in ('z1','z2','zsum'):maxphase=max(maxphase,np.max(np.abs(np.array(a[k])-b[k])))
  for k in ('nodes','bellies'):
   if len(py[k])!=len(v[k]):bad+=1
   elif py[k]:maxmarkers=max(maxmarkers,np.max(np.abs(np.array(py[k])-v[k])))
 check(f'96 Python-Zustände × 41 Orte: Wellenwerte und Ankunftsmasken ({count})',bad==0 and maxwave<1e-10,(bad,maxwave))
 check('Python-Zeigerprojektionen und Summenzeiger',maxphase<1e-10,maxphase);check('Python-Knoten/Bauchpositionen',maxmarkers<1e-10,maxmarkers)
 page.locator('#summe').check();page.locator('#markers').check();page.locator('#phasor').check();field(page,'phasor-x','5,50')
 check('Direkte Ortswahl',page.evaluate('phasorX')==5.5 and page.locator('#phasor-panel').is_visible())
 for percent,dist in [(25,4),(50,8),(100,16)]:
  page.locator('#zeit').fill(str(percent));check(f'{percent}% richtige Wellenfronten',page.evaluate('''([percent,dist])=>progress===percent&&Math.abs(tBasis*progress/100*parameter.waves[0].f*parameter.waves[0].lambda-dist)<1e-10''',[percent,dist]))
  check(f'{percent}% Marker erst vollständige Überlagerung',bool(page.locator('[data-node]').count())==(percent==100))
  page.screenshot(path=str(here/f'MW05_HTML_{percent}Prozent.png'),full_page=True)
 for sign in ('1','-1'):
  page.locator(f'input[name=vorzeichen2][value="{sign}"]').check()
  check('Startform '+sign,page.evaluate('parameter.waves[1].sign')==int(sign))
  n=page.evaluate('standingPositions(parameter,progress/100*tBasis).nodes')
  check('Knotenverschiebung '+sign,np.allclose(n[:2],[1,3] if sign=='1' else [0,2]),n)
 # both signs and direction, local phasors rotate CCW and projection matches physical wave.
 for direction in (1,-1):
  ok=page.evaluate('''d=>{const w={A:1,lambda:4,f:.32,dir:d,sign:1},a=localPhasor(w,5.5,13,16),b=localPhasor(w,5.5,13.1,16);return a[0]*b[1]-a[1]*b[0]>0 && Math.abs(a[1]-waveAt(w,5.5,13,16).y)<1e-12}''',direction)
  check('CCW/Projektion '+str(direction),ok)
 field(page,'zeit-field','12,5');check('Direkter Zeitwert',page.evaluate('progress')==12.5)
 field(page,'phasor-x','16,5');check('Ortswahl am rechten Ende begrenzt',page.evaluate('phasorX')==16)
 field(page,'phasor-x','-2');check('Ortswahl am linken Ende begrenzt',page.evaluate('phasorX')==0)
 field(page,'phasor-x','8');field(page,'zeit-field','200');check('200% wählbar',page.evaluate('progress')==200)
 page.click('#play');page.wait_for_timeout(200);page.click('#play');t=page.evaluate('progress');page.wait_for_timeout(100);check('Wiederstart vom Ende/Animation/Pause',0<t<200 and page.evaluate('progress')==t,t)
 field(page,'L','12,0');check('Änderung und Neustart',page.evaluate('parameter.L===12&&progress===0'))
 for id,bad in [('L','0'),('lambda1','-1'),('f1','NaN'),('L','abc')]:
  e=page.locator('#'+id);old=e.input_value();e.fill(bad);page.click('#uebernehmen');check('Ungültig '+id+' '+bad,page.locator('#fehler').is_visible());e.fill(old)
 page.click('#uebernehmen');check('Korrektur des Fehlers',page.locator('#fehler').is_hidden())
 page.locator('input[name=richtung2][value="1"]').check();field(page,'zeit-field','100');check('Keine Knoten bei gleicher Richtung',page.locator('[data-node]').count()==0)
 page.locator('input[name=richtung2][value="-1"]').check();field(page,'A2','2');field(page,'zeit-field','100');check('Keine Knoten bei unterschiedlichen Amplituden',page.locator('[data-node]').count()==0)
 field(page,'A2','1');field(page,'f2','0,4');field(page,'zeit-field','100');check('Keine Knoten bei unterschiedlichen Frequenzen',page.locator('[data-node]').count()==0)
 field(page,'f2','0,32');field(page,'lambda2','5');field(page,'zeit-field','100');check('Keine Knoten bei unterschiedlichen Wellenlängen',page.locator('[data-node]').count()==0)
 field(page,'lambda2','4');field(page,'zeit-field','100')
 for id in ('zeige1','zeige2','summe'):
  page.locator('#'+id).uncheck();check('Kurve ausblendbar '+id,not page.locator('#'+id).is_checked());page.locator('#'+id).check()
 page.click('#reset');check('Zurück zum Start, Parameter/Checkboxen erhalten',page.evaluate('progress===0&&parameter.L===12') and page.locator('#markers').is_checked())
 ctx.close()
 for w,h,dpr in [(1366,768,1),(1920,1080,1),(1000,660,1.25),(1366,768,1.5),(1280,720,2),(390,844,2)]:
  context=br.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=context.new_page();observe(pg);pg.goto((here.parent/'simulation.html').resolve().as_uri());pg.locator('#summe').check();pg.locator('#markers').check();field(pg,'zeit-field','100')
  sizes=layout(pg,w,h);check(f'Zeiger AUS {w}×{h} DPR{dpr}',sizes['sw']<=w and (w<850 or sizes['sh']<=h) and not sizes['axes'] and not sizes['phasor'],sizes)
  pg.screenshot(path=str(here/f'MW05_HTML_{w}x{h}_DPR{str(dpr).replace(".","_")}_aus.png'),full_page=True)
  for cycle in range(2):
   pg.locator('#phasor').check();pg.wait_for_timeout(60);on=layout(pg,w,h);check(f'Zeiger AN Zyklus {cycle+1} {w}×{h} DPR{dpr}',on['sw']<=w and (w<850 or (on['sh']<=h and on['main']<sizes['main'])) and not on['axes'] and on['phasor']>0,on)
   if cycle==0:pg.screenshot(path=str(here/f'MW05_HTML_{w}x{h}_DPR{str(dpr).replace(".","_")}_an.png'),full_page=True)
   pg.locator('#phasor').uncheck();pg.wait_for_timeout(60);off=layout(pg,w,h);check(f'Zeiger AUS Zyklus {cycle+1} {w}×{h} DPR{dpr}',off['main']==sizes['main'] and not off['phasor'] and not off['axes'],off)
  context.close()
 check('Keine externen Ressourcen',not remote,remote);check('Keine unbehandelten JS-Fehler',not errors,errors);br.close()
(here/'html-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print('FINAL',sum(r['passed'] for r in results),'/',len(results));assert all(r['passed'] for r in results)
