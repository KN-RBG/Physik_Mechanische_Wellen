"""Offline local file entry point, browser UI and approved Python parity."""
import pathlib,sys,os,json,random,math
import numpy as np
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).resolve().parent
refpath=here.parent/"harmonische_wellen.py"
if not refpath.exists():refpath=here.parent.parent/"02"/"harmonische_wellen.py"
sys.path.insert(0,str(refpath.parent))
import harmonische_wellen as ref
results=[];errors=[];requests=[];warnings=[]
def check(name,passed,details=""):
    results.append(dict(name=name,passed=bool(passed),details=str(details)));print("OK" if passed else "FAIL",name,details,flush=True)
def near(a,b,tol=1e-10):return bool(np.allclose(a,b,rtol=tol,atol=tol))
def state(page):return page.evaluate("MW02.snapshot()")
def field(page,k,s):
    e=page.locator("#"+k+"-field");e.fill(str(s));e.press("Enter")
def slider(page,k,value):
    page.locator("#"+k+"-range").evaluate("(e,v)=>{e.value=String(v);e.dispatchEvent(new Event('input',{bubbles:true}))}",value)
def attach(page):
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.on("request",lambda r:requests.append(r.url))
    page.on("console",lambda m:warnings.append(m.text) if m.type in ["error","warning"] else None)
    page.goto((here.parent/"simulation.html").as_uri());page.wait_for_timeout(120)
def shot(page,name):page.wait_for_timeout(90);page.screenshot(path=str(here/name),full_page=True)
def click_coord(page,id,x):
    geo=page.evaluate("(args)=>{let g=MW02.geometry(args[0]);return {x:g.X(args[1]),y:g.top+g.gh/2}}",[id,x])
    page.locator("#"+id).click(position=geo)
def visible(page):
    return page.evaluate("""() => [...document.querySelectorAll('input,button,select,svg')].every(e=>{let r=e.getBoundingClientRect();return r.width>0&&r.height>0&&r.left>=0&&r.right<=innerWidth+.8&&r.top>=0&&r.bottom<=innerHeight+.8})""")
with sync_playwright() as pw:
    executable=os.environ.get("CHROMIUM_PATH","/tmp/mw03-chromium")
    b=pw.chromium.launch(executable_path=executable,headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--no-zygote"])
    ctx=b.new_context(viewport={"width":1366,"height":768},offline=True)
    page=ctx.new_page();attach(page);s=state(page)
    check("Eigenständiger Offline-Start und Startwerte",s["p"]==dict(A=1,T=2,lam=8,dx=1,N=11) and s["selected"]==[1,3,9] and s["t"]==0 and s["speed"]==1)
    check("Vor Ankunft nur erster Zeiger aktiv","noch in" in page.locator("#phasor1").text_content() and "noch in" in page.locator("#phasor2").text_content() and "noch in" not in page.locator("#phasor0").text_content())
    check("Elf Teilchen im Wellenbild",page.locator("#wave circle").count()==11)
    check("Drei einzelne Zeitdiagramme",page.locator(".timeGrid .plot").count()==3)
    shot(page,"HTML_MW02_Start_1366x768_dpr1.png")
    # Actual production model evaluated in browser against approved Python for 65 parameter sets,
    # including boundaries, 11 particle coordinates, exact arrivals and points on either side.
    rng=random.Random(274);params=[ref.DEFAULT,ref.Parameters(.2,.5,2,.5),ref.Parameters(3,5,20,2),ref.Parameters(3,5,2,2),ref.Parameters(.2,5,20,.5)]
    params += [ref.Parameters(rng.uniform(.2,3),rng.uniform(.5,5),rng.uniform(2,20),rng.uniform(.5,2)) for _ in range(60)]
    cases=[];expected=[]
    for p in params:
        for i in range(11):
            x=i*p.dx;ta=float(ref.arrival(p,x))
            for t in (0,max(0,ta-1e-6),ta,ta+1e-6,ta+p.T/4,ta+p.T/2,ta+p.T, rng.uniform(0,p.duration),p.duration):
                cases.append([vars(p),x,t]);q=ref.phasor(p,x,t);expected.append([float(ref.state(p,x,t)),q,p.c,p.f,p.length,p.duration])
    observed=page.evaluate("""cs=>cs.map(([p,x,t])=>{let m=MW02.model,i=m.info(p);return [m.state(p,x,t),m.phasor(p,x,t),i.c,i.f,i.length,i.duration]})""",cases)
    error=max(abs(a[0]-e[0]) for a,e in zip(observed,expected))
    check("Python-Parität: "+str(len(cases))+" Punkte; Amplitude, Phase, Frequenz, Geschwindigkeit, Länge, Dauer",all(near(a[0],e[0]) and ((a[1] is None and e[1] is None) or (a[1] is not None and e[1] is not None and near(a[1],e[1]))) and near(a[2:],e[2:]) for a,e in zip(observed,expected)),f"max |Δs|={error:.3g} cm")
    for u,time in [(".5",1),(".75",1.5),("1",2),("1.5",3)]:
        page.locator(f'[data-u="{u}"]').click();s=state(page)
        check("Skriptzeitpunkt "+str(time),near(s["t"],time) and page.locator("#t-field").input_value()==ref.fmt(time))
        check("Zeiger-Ankunft korrekt "+str(time),all(("noch in" not in page.locator("#phasor"+str(i)).text_content())==(time>=ref.arrival(ref.DEFAULT,(n-1))) for i,n in enumerate(s["selected"])))
    shot(page,"HTML_MW02_Skript_1366x768_dpr1.png")
    field(page,"T","4,0");check("Periodendauer Eingabe/Regler",state(page)["p"]["T"]==4 and page.locator("#T-range").input_value()=="4")
    slider(page,"lam",12);check("Wellenlängenregler synchron",state(page)["p"]["lam"]==12 and page.locator("#lam-field").input_value()=="12,00" and "3,00 cm/s" in page.locator("#derived").text_content())
    field(page,"A","2,2");check("Amplitude",near(state(page)["p"]["A"],2.2))
    field(page,"dx","1,5");check("Teilchenabstand",near(state(page)["p"]["dx"],1.5))
    field(page,"T","nan");check("Ungültige Eingabe verworfen",state(page)["p"]["T"]==4 and page.locator("#T-field").input_value()=="4,00")
    field(page,"A","999");check("Amplitude Grenzwert",state(page)["p"]["A"]==3)
    field(page,"A","-2");check("Amplitude unterer Grenzwert",state(page)["p"]["A"]==.2)
    page.locator("#pick1").select_option("7");check("Auswahl 7",state(page)["selected"]==[1,7,9])
    page.locator("#pick0").select_option("7");check("Doppelte Auswahl wird getauscht",state(page)["selected"]==[7,1,9])
    page.locator("#pick2").select_option("");check("Drittes Diagramm abwählbar",state(page)["selected"]==[7,1,None])
    click_coord(page,"wave",3*state(page)["p"]["dx"]);check("Teilchen 4 anklickbar",state(page)["selected"]==[7,1,4])
    click_coord(page,"time1",3.2);check("Zeit per Diagramm anklickbar",abs(state(page)["t"]-3.2)<.06)
    field(page,"t","5,12");check("Zeitsprung",near(state(page)["t"],5.12) and page.locator("#t-range").input_value()=="5.12")
    # Trace path terminates at the current time; inspect actual drawn SVG data.
    check("Progressive Kurven enden an aktueller Zeit",page.evaluate("""()=>[0,1,2].every(i=>{let g=MW02.geometry("time"+i),p=document.querySelector("#time"+i+" path");return Math.abs(Number(p.getAttribute("d").match(/L([0-9.]+) [0-9.]+$/)[1])-g.X(MW02.snapshot().t))<.02})"""))
    slider(page,"t",2.5);check("Zeitregler synchronisiert Eingabe",near(state(page)["t"],2.5) and page.locator("#t-field").input_value()=="2,50")
    page.locator("#rewind").click();check("Anfang behält Parameter",state(page)["t"]==0 and state(page)["p"]["T"]==4 and state(page)["selected"]==[7,1,4])
    field(page,"speed","2,0");check("Tempo per direkter Eingabe",state(page)["speed"]==2)
    page.locator("#play").click();start=page.evaluate("MW02.clock()");page.wait_for_timeout(600);page.locator("#play").click();end=page.evaluate("MW02.clock()");old=state(page)["t"]
    check("Tatsächliche Animation und Pause",not state(page)["running"] and old>.6 and near(old-start["t"],(end["last"]-start["last"])/1000*2,.03),(old,start,end))
    page.wait_for_timeout(200);check("Pause hält die Zeit",near(state(page)["t"],old))
    field(page,"t","999");check("Endbegrenzung",near(state(page)["t"],ref.Parameters(**state(page)["p"]).duration))
    page.locator("#play").click();restart=state(page);page.wait_for_timeout(100);page.locator("#play").click();check("Neustart am Ende",restart["t"]<ref.Parameters(**restart["p"]).duration/2 and not state(page)["running"])
    page.locator("#reset").click();check("Vollständiger Reset",state(page)==dict(p=dict(A=1,T=2,lam=8,dx=1,N=11),t=0,speed=1,selected=[1,3,9],running=False))
    ctx.close()
    for w,h in [(1920,1080),(1366,768),(1000,660),(390,844)]:
        for dpr in [1,1.25,1.5,2]:
            c=b.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,offline=True)
            pg=c.new_page();attach(pg);pg.locator('[data-u="1"]').click()
            ok=pg.evaluate("()=>document.documentElement.scrollWidth<=innerWidth+1&&[...document.querySelectorAll('svg')].every(e=>e.getBoundingClientRect().width>0&&e.getBoundingClientRect().height>0)")
            if w>=881:ok=ok and visible(pg) and pg.evaluate("()=>document.documentElement.scrollHeight<=innerHeight+2&&document.querySelector('.right').getBoundingClientRect().bottom<=document.querySelector('footer').getBoundingClientRect().top")
            check(f"Layout {w}×{h} DPR {dpr}",ok)
            if (w,h,dpr) in [(1920,1080,1),(1366,768,1.25),(1000,660,1.5),(1000,660,2),(390,844,2)]:shot(pg,f"HTML_MW02_Layout_{w}x{h}_dpr{dpr}.png")
            c.close()
    b.close()
check("Keine JavaScript-/Konsolenfehler",not errors and not warnings,[errors,warnings])
check("Keine Netzwerkzugriffe",all(x.startswith("file:") for x in requests),set(requests))
(here/"html-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("FINAL",sum(r["passed"] for r in results),"/",len(results),flush=True)
assert all(r["passed"] for r in results)
