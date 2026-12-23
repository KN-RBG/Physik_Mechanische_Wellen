import os,sys,pathlib,json,importlib.util,math
os.environ['MPLBACKEND']='Agg'
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent;src=here.parent.parent/'gleichlaufende_wellen.py'
spec=importlib.util.spec_from_file_location('mw04',src);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);m.animation.event_source.stop();m.fig.canvas.draw_idle=lambda:None
rows=[];results=[];errors=[];remote=[]
def check(name,ok,details=''):
 results.append(dict(name=name,passed=bool(ok),details=str(details)));print('OK' if ok else 'FAIL',name,details,flush=True)
rng=np.random.default_rng(42)
# Actual Python line arrays and quivers at exact deterministic times.
for k in range(72):
 t=float(rng.uniform(0,20));d=float(rng.choice([0,.25,.5,.75,1,1.5,2,2.5,3,rng.uniform(0,3)]));a1,a2=map(float,rng.uniform(0,2,2));f1,f2=map(float,rng.uniform(.2,1.5,2));xh=float(rng.uniform(0,10));v=.25
 if k<9:a1=a2=1;f1=f2=.6;d=[0,.25,.5,.75,1,1.5,2,2.5,3][k];xh=5
 for sl,val in zip((m.listener,m.distance,m.amp1,m.amp2,m.freq1,m.freq2),(xh,d,a1,a2,f1,f2)):sl.eventson=False;sl.drawon=False;sl.set_val(val)
 m.model_time=lambda now=None:t;m.update_curves()
 inds=np.linspace(0,len(m.x)-1,37,dtype=int);xs=m.x[inds];ys=[]
 for arr in (m.line1.get_ydata(),m.line2.get_ydata(),m.line_sum.get_ydata()):ys.append([float(arr[j]) if np.isfinite(arr[j]) else None for j in inds])
 ph=[[float(q.U[0]),float(q.V[0])] for q in m.phasors[:2]]
 p=dict(xh=xh,d=d,a1=a1,a2=a2,f1=f1,f2=f2,volume=v)
 out=np.zeros((128,1),np.float32);m.audio_params=(a1,a2,f1,f2,d,v,True,xh);m.audio_sample_count=3000;m.audio_gain_current=.01;m.audio_callback(out,128,None,None)
 rows.append(dict(p=p,t=t,xs=xs.tolist(),ys=ys,ph=ph,sound=out[:,0].tolist()))
m.plt.close(m.fig)
def field(page,id,val):e=page.locator('#'+id+'-field');e.fill(str(val));e.press('Enter')
def observe(p):p.on('pageerror',lambda e:errors.append(str(e)));p.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None);p.on('request',lambda r:remote.append(r.url) if r.url.startswith(('http:','https:')) else None)
exe=str(pathlib.Path('release-tools/chromium').resolve())
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path=exe,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu','--no-zygote'])
 ctx=br.new_context(viewport={'width':1366,'height':768},offline=True);page=ctx.new_page();observe(page);page.goto((here.parent/'simulation.html').resolve().as_uri());page.click('#play')
 check('Tatsächliche standalone-Datei offline',page.locator('#plot').count()==1 and page.locator('#phasor').count()==1)
 js=page.evaluate('''rows=>rows.map(r=>({ys:[r.xs.map(x=>wave(x,r.t,r.p,1)),r.xs.map(x=>x>=r.p.d?wave(x,r.t,r.p,2):null),r.xs.map(x=>x>=r.p.d?wave(x,r.t,r.p,1)+wave(x,r.t,r.p,2):null)],ph:phasors(r.p,r.t),sound:audioBlock(r.p,r.t,3000,44100,128,.01,.03)}))''',rows)
 maxwave=maxphase=maxaudio=0
 for py,v in zip(rows,js):
  for a,b in zip(py['ys'],v['ys']):
   assert [x is None for x in a]==[x is None for x in b]
   for x,y in zip(a,b):
    if x is not None:maxwave=max(maxwave,abs(x-y))
  maxphase=max(maxphase,np.max(np.abs(np.array(py['ph'])-v['ph'])))
  maxaudio=max(maxaudio,np.max(np.abs(np.array(py['sound'])-v['sound'])))
 check('72 Python-Vergleichsfälle, je 37 Orte × 3 Wellen',maxwave<1e-10,maxwave);check('72 Zeigerpaarvergleiche',maxphase<1e-10,maxphase);check('9.216 Audiosamples gegen Python-Callback',maxaudio<1e-8,maxaudio)
 for val,expect in [(0.25,.25),(.47,.5),(.53,.5),(.97,1),(1.03,1),(1.27,1.27),(1.5,1.5),(2.47,2.5),(2.97,3),(3,3)]:
  page.locator('#distance').fill(str(val));page.locator('#distance').dispatch_event('pointerup');check(f'Loslassen {val} → {expect}',float(page.locator('#distance').input_value())==expect and page.locator('#distance-field').input_value()==f'{expect:.2f}'.replace('.',','))
 for id,v,exp in [('listener','6,25',6.25),('distance','0,47',.47),('amp1','1,25',1.25),('amp2','0,75',.75),('freq1','0,72',.72),('freq2','0,83',.83),('volume','0,80',.8)]:
  field(page,id,v);check('Direkteingabe '+id,float(page.locator('#'+id).input_value())==exp)
 for bad in ['abc','NaN','','4','-1']:
  field(page,'distance',bad);check('Ungültig '+bad,float(page.locator('#distance').input_value())==.47)
 page.locator('#distance').press('ArrowRight');check('Tastatur frei ohne Einrasten',float(page.locator('#distance').input_value())==.48)
 page.click('#reset');page.click('#play');check('Reset alle Parameter',page.evaluate('JSON.stringify(data())===JSON.stringify({xh:5,d:.25,a1:1,a2:1,f1:.6,f2:.6,volume:.25})'))
 field(page,'distance','0,50');page.locator('#show2').uncheck();check('Kurvenpaar unabhängig ausblendbar',not page.locator('#show2').is_checked());page.locator('#show2').check()
 for d in [0,.25,.5,.75,1,1.5,2,2.5,3]:
  amp=page.evaluate('d=>{const p={d,a1:1,a2:1,f1:.6,f2:.6};return Math.max(...Array.from({length:1001},(_,i)=>Math.abs(wave(5,i/(1000*.6),p,1)+wave(5,i/(1000*.6),p,2))))}',d)
  check('Interferenzhülle '+str(d),abs(amp-2*abs(math.cos(math.pi*d)))<2e-5,amp)
 check('Zeiger CCW',page.evaluate('''()=>{const p=data(),a=phasors(p,0)[0],b=phasors(p,.1)[0];return a[0]*b[1]-a[1]*b[0]>0}'''))
 field(page,'freq2','0,70');check('Schwebung Δf=.1 Hz','0,10' in page.locator('#info').inner_text())
 page.click('#play');page.wait_for_timeout(250);page.click('#play');t=page.evaluate('clock');page.wait_for_timeout(100);check('Animation startet und pausiert',t>0 and page.evaluate('clock')==t)
 page.locator('#sound').check();page.wait_for_timeout(250);check('WebAudio aktiviert',page.locator('#sound').is_checked() and 'Ton: an' in page.locator('#sound-status').inner_text(),page.locator('#sound-status').inner_text());page.locator('#sound').uncheck()
 ctx.close()
 for w,h,dpr in [(1366,768,1),(1920,1080,1),(1000,660,1.25),(1366,768,1.5),(1280,720,2),(390,844,2)]:
  context=br.new_context(viewport={'width':w,'height':h},device_scale_factor=dpr,offline=True);pg=context.new_page();observe(pg);pg.goto((here.parent/'simulation.html').resolve().as_uri());pg.click('#play');field(pg,'distance','0,50')
  sizes=pg.evaluate('''()=>({sw:document.documentElement.scrollWidth,sh:document.documentElement.scrollHeight,back:document.querySelector("#plot").width,ph:document.querySelector("#phasor").width})''')
  check(f'Layout {w}×{h} DPR{dpr}',sizes['sw']<=w and (w<700 or sizes['sh']<=h) and sizes['back']==round(1080*dpr) and sizes['ph']==round(420*dpr),sizes)
  pg.screenshot(path=str(here/f'MW04_HTML_{w}x{h}_DPR{str(dpr).replace(".","_")}.png'),full_page=True);context.close()
 check('Keine externen Ressourcen',not remote,remote);check('Keine unbehandelten JS-Fehler',not errors,errors);br.close()
(here/'html-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print('FINAL',sum(r['passed'] for r in results),'/',len(results));assert all(r['passed'] for r in results)
