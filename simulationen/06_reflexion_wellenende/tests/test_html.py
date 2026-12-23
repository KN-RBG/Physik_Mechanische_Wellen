import os,pathlib,json,importlib.util,math
os.environ['MPLBACKEND']='Agg'
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location('mw06',here.parent.parent/'reflexion_wellenende.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);a=m.Reflexion();a.timer.stop();a.fig.canvas.draw_idle=lambda:None
rows=[];results=[];errors=[];remote=[]
def check(name,ok,details=''):
 results.append(dict(name=name,passed=bool(ok),details=str(details)));print('OK' if ok else 'FAIL',name,details,flush=True)
# Actual Python waves and actual drawn arrays, including NaNs before front.
for mode,kind in [('Sinuswelle','sin'),('Einzelimpuls','single'),('Doppelimpuls','double')]:
 for fixed in (True,False):
  for sign in (False,True):
   for lam in (2,4,5.5,8):
    for tau in (0,.375,.5,.625,1,1.5,2):
     a.mode=mode;a.fixed=fixed;a.waveform='Minus Sinus' if sign else 'Sinus';a.wavelength=lam;a.tau=tau;a.draw()
     inds=np.linspace(0,1099,37,dtype=int);x=a.x_left[inds];xr=a.x_right[inds]
     def values(line):return [float(line.get_ydata()[i]) if np.isfinite(line.get_ydata()[i]) else None for i in inds]
     rows.append(dict(kind=kind,fixed=fixed,minus=sign,l=lam,t=tau,x=x.tolist(),xr=xr.tolist(),inc=values(a.incident),virtual=values(a.virtual),ref=values(a.reflected),sum=values(a.total)))
m.plt.close(a.fig)
def field(page,id,val):e=page.locator('#'+id+'-field');e.fill(str(val));e.press('Enter')
def observe(p):p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None);p.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http:','https:')) else None)
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=str(pathlib.Path('release-tools/chromium').resolve()),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote']);ctx=br.new_context(viewport={'width':1366,'height':768},offline=True);page=ctx.new_page();observe(page);page.goto((here.parent/'simulation.html').resolve().as_uri())
 check('Eigenständiges Offline-HTML gestartet',page.locator('#plot').count()==1)
 js=page.evaluate('''rows=>rows.map(r=>{const l=r.x.map(x=>state(x,r.t,r.l,r.fixed,r.minus,r.kind)),rr=r.xr.map(x=>state(x,r.t,r.l,r.fixed,r.minus,r.kind));return {inc:l.map(z=>z.inc),virtual:rr.map(z=>z.virtual),ref:l.map(z=>z.ref),sum:l.map(z=>z.sum)}})''',rows)
 mmax=0;bad=0;count=0
 for p,v in zip(rows,js):
  for k in ('inc','virtual','ref','sum'):
   for x,y in zip(p[k],v[k]):
    count+=1
    if (x is None)!=(y is None):bad+=1
    elif x is not None:mmax=max(mmax,abs(x-y))
 check(f'{len(rows)} Python-Zustände, {count} Kurvenwerte samt Frontmasken',bad==0 and mmax<1e-10,(bad,mmax,count))
 for kind in ('sin','single','double'):
  page.locator(f'input[name=mode][value={kind}]').check()
  check('Signalmodus '+kind,page.evaluate('mode')==kind)
  for end in ('fixed','free'):
   page.locator(f'input[name=end][value={end}]').check()
   for t in (0,.375,.5,.625,1,1.5,2):
    field(page,'time',str(t).replace('.',','));v=page.evaluate('state(8)')
    check(f'{kind} {end} {t}: Rand und Zeit',page.evaluate('tau')==t and (v['sum'] is None if t<.5 else abs(v['sum']-(0 if end=='fixed' else 2*v['inc']))<1e-8),v)
   field(page,'time','0,875');page.screenshot(path=str(here/f'MW06_HTML_{kind}_{end}_1366x768.png'),full_page=True)
 for id,v,expect in [('time','0,637',.637),('lambda','5,55',5.55),('speed','2,21',2.21)]:
  field(page,id,v);check('Freie Direkteingabe '+id,float(page.locator('#'+id).input_value())==expect)
 for bad in ('abc','NaN','-1','10',''):
  field(page,'lambda',bad);check('Ungültig '+bad,float(page.locator('#lambda').input_value())==5.55)
 for id in ('incident','virtual','reflected','total'):
  page.locator('#'+id).uncheck();check('Einzeln ausblendbar '+id,not page.locator('#'+id).is_checked());page.locator('#'+id).check()
 page.locator('input[name=wave][value=minus]').check();check('Negativer Impuls und Beschriftung',page.evaluate('minus && wave(8,10)<0') and page.locator('#negative').inner_text()=='Negativer Impuls')
 page.locator('input[name=mode][value=sin]').check();check('Zur Sinusform zurück',page.locator('#negative').inner_text()=='Minus Sinus' and page.locator('#lambdaLabel').inner_text().startswith('Wellenlänge'))
 field(page,'time','0,5');page.click('#forward');check('T/8 vor',page.evaluate('tau')==.625);page.click('#back');check('T/8 zurück',page.evaluate('tau')==.5)
 page.click('#play');page.wait_for_timeout(250);page.click('#play');t=page.evaluate('tau');page.wait_for_timeout(100);check('Wiedergabe hält',t>.5 and page.evaluate('tau')==t)
 page.click('#reset');check('Zeit-Reset ohne Parameterverlust',page.evaluate('tau===0 && lambda===5.55 && rate===2.21'))
 ctx.close()
 for w,h,dpr in [(1366,768,1),(1920,1080,1),(1000,660,1.25),(1366,768,1.5),(1280,720,2),(390,844,2)]:
  context=br.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=context.new_page();observe(pg);pg.goto((here.parent/'simulation.html').resolve().as_uri());pg.locator('input[name=mode][value=double]').check();field(pg,'time','0,875')
  sizes=pg.evaluate('''()=>({sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,back:document.querySelector("#plot").width})''')
  check(f'Layout {w}×{h} DPR{dpr}',sizes['sw']<=w and (w<700 or sizes['sh']<=h) and sizes['back']==round(1100*dpr),sizes)
  pg.screenshot(path=str(here/f'MW06_HTML_{w}x{h}_DPR{str(dpr).replace(".","_")}.png'),full_page=True);context.close()
 check('Keine externen Ressourcen',not remote,remote);check('Keine unbehandelten JS-Fehler',not errors,errors);br.close()
(here/'html-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print('FINAL',sum(r['passed'] for r in results),'/',len(results));assert all(r['passed'] for r in results)
