#!/usr/bin/env python3
"""Offline Chromium GUI and complete-state Python comparison."""
import argparse,importlib.util,sys,math,json,os
from pathlib import Path
import numpy as np
from playwright.sync_api import sync_playwright
here=Path(__file__).resolve().parent
ap=argparse.ArgumentParser()
ap.add_argument("--html",type=Path,default=next((x for x in (here/"simulation.html",here.parent/"simulation.html") if x.exists()),here/"simulation.html"))
ap.add_argument("--python",type=Path,default=next((x for x in (here/"01_Welle_als_wandernde_Stoerung.py",here.parent/"01_Welle_als_wandernde_Stoerung.py",here/"welle_als_wandernde_stoerung.py",here.parent/"welle_als_wandernde_stoerung.py") if x.exists()),here.parent/"01_Welle_als_wandernde_Stoerung.py"))
ap.add_argument("--output",type=Path,default=here);args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
spec=importlib.util.spec_from_file_location("approved_mw01",args.python);py=importlib.util.module_from_spec(spec);sys.modules[spec.name]=py;spec.loader.exec_module(py)
checks=[]
def check(s,c):
    if not c:raise AssertionError(s)
    checks.append(s);print("OK",s,flush=True)
def near(a,b,tol=1e-8):return abs(a-b)<=tol
with sync_playwright() as pw:
    launch={"headless":True,"args":["--no-sandbox","--disable-dev-shm-usage","--disable-gpu","--no-zygote"]}
    if os.environ.get("CHROMIUM_EXECUTABLE"):launch["executable_path"]=os.environ["CHROMIUM_EXECUTABLE"]
    browser=pw.chromium.launch(**launch);errors=[];remote=[]
    def newpage(w,h,dpr=1):
        ctx=browser.new_context(viewport={"width":w,"height":h},device_scale_factor=dpr,locale="de-DE",offline=True)
        page=ctx.new_page();page.on("pageerror",lambda e:errors.append(str(e)));page.on("request",lambda req:remote.append(req.url) if req.url.startswith(("http:","https:")) else None)
        page.goto(args.html.resolve().as_uri(),wait_until="load");page.wait_for_function("window.mw01!==undefined");page.wait_for_timeout(100)
        return ctx,page
    context,page=newpage(1366,768)
    def state(pg=page):return pg.evaluate("mw01.snapshot()")
    def field(name,v,pg=page):pg.locator("#"+name+"-field").fill(v);pg.locator("#"+name+"-field").press("Enter");pg.wait_for_timeout(35)
    def click(name,pg=page):pg.locator("#"+name).click();pg.wait_for_timeout(35)
    def choose(name,val,pg=page):pg.locator("#"+name).select_option(label=val);pg.wait_for_timeout(35)
    def advance(t,pg=page):pg.evaluate("t=>mw01.advanceForTest(t)",t);pg.wait_for_timeout(35)
    def shot(name,pg=page,full=False):pg.screenshot(path=str(args.output/name),full_page=full,animations="disabled")
    def fit(w,h,dpr,pg=page,scroll=False):
        r=pg.evaluate("""()=>({w:document.documentElement.scrollWidth,h:document.documentElement.scrollHeight,dpr:devicePixelRatio,
        c:[...document.querySelectorAll('button,input,select')].map(x=>{let b=x.getBoundingClientRect();return [x.id,b.left,b.right,b.top,b.bottom]}),
        s:[...document.querySelectorAll('svg')].map(x=>[x.id,x.clientWidth,x.clientHeight]),footer:document.querySelector('footer').getBoundingClientRect().bottom,
        panels:[...document.querySelectorAll(".panel p,.panel output")].map(e=>{let b=e.getBoundingClientRect(),p=e.closest(".panel").getBoundingClientRect();return b.bottom<=p.bottom+1&&b.right<=p.right+1&&b.top>=p.top-1}),
        txt:[...document.querySelectorAll('svg text')].map(e=>{let b=e.getBoundingClientRect(),s=e.ownerSVGElement.getBoundingClientRect();return [e.textContent,e.ownerSVGElement.id,b.left-s.left,b.right-s.right,b.top-s.top,b.bottom-s.bottom]})})""")
        check(f"Layout {w}×{h} DPR {dpr}: kein horizontaler Überlauf, Bedienelemente und SVGs vollständig",r["w"]<=w+1 and near(r["dpr"],dpr) and all(a[1]>=-1 and a[2]<=w+1 and a[4]>a[3] for a in r["c"]) and all(a[1]>100 and a[2]>=100 for a in r["s"]))
        check(f"Layout {w}×{h} DPR {dpr}: Modellhinweise und Messwerte innerhalb der Karten",all(r["panels"]))
        if not scroll:check(f"Layout {w}×{h} DPR {dpr}: alles ohne vertikales Scrollen",r["footer"]<=h+3 and all(a[3]>=0 and a[4]<=h+1 for a in r["c"]))
        bad=[x for x in r["txt"] if x[2]<-1 or x[3]>1 or x[4]<-1 or x[5]>1];
        if bad:print("CLIP",bad,flush=True)
        check(f"Layout {w}×{h} DPR {dpr}: Achsenskalen, Beschriftungen, Legenden vollständig",not bad and all(int(pg.locator("#"+k).get_attribute("data-y-tick-count"))>=3 for k in ("profile","history")))
    check("Autonomer Start aus lokaler Datei bei Offline-Browser",page.url.startswith("file:") and page.title().startswith("01") and not remote)
    s=state();check("Startwerte und Anfangsruhe",s["p"]["amp"]==.06 and s["p"]["c"]==2 and s["p"]["period"]==2 and s["p"]["kind"]==py.KINDS[0] and s["p"]["mode"]==py.MODES[0] and s["t"]==0 and not any(s["u"]) and not any(s["v"]))
    check("Deutsche Notation und Indizes",page.locator("#amp-field").input_value()=="0,06" and "ŝ" in page.locator("#amp-label i").text_content() and page.locator("#read sub").all_text_contents()==["1","1","2","2"])
    check("Kurve beginnt bei t=0",page.locator("#history").get_attribute("data-points")=="1" and page.locator("#history").get_attribute("data-last-time")=="0")
    fit(1366,768,1);shot("MW01_HTML_Start_1366x768.png")
    # Full-range comparison of all 721 displacement and velocity entries, history and energy.
    maxu=maxv=maxe=maxh=0.;points=0
    cases=[]
    for a in (.02,.1):
      for c in (1.,4.):
       for T in (1.5,4.):
        for kind in py.KINDS:cases.append((a,c,T,kind))
    cases.extend([(.06,2.,2.,k) for k in py.KINDS])
    for a,c,T,k in cases:
        prm=py.Params(a,c,T,k);m=py.Wave(prm);deltas=np.diff(np.linspace(0,prm.tmax,10),prepend=0).tolist()
        values=json.loads(page.evaluate("""({p,deltas})=>{let m=new mw01.Wave(p);return JSON.stringify(deltas.map(d=>{m.advance(d);return {t:m.t,n:m.n,u:Array.from(m.u),v:Array.from(m.v),history:JSON.parse(JSON.stringify(m.history())),energy:m.energy(),dt:m.dt,tmax:m.p.tmax}}))}""",{"p":{"amp":a,"c":c,"period":T,"kind":k,"mode":py.MODES[0]},"deltas":deltas}))
        for d,j in zip(deltas,values):
            m.advance(d);tt,hu=m.history()
            assert j["n"]==m.n and near(j["t"],m.t,1e-12) and near(j["dt"],m.dt,1e-15) and near(j["tmax"],prm.tmax,1e-12)
            maxu=max(maxu,float(np.max(abs(np.asarray(j["u"])-m.u))))
            maxv=max(maxv,float(np.max(abs(np.asarray(j["v"])-m.v))))
            maxe=max(maxe,abs(j["energy"]-m.energy()))
            maxh=max(maxh,float(np.max(abs(np.asarray(j["history"][1])-hu))))
            assert np.allclose(j["history"][0],tt,atol=1e-12,rtol=0)
            assert all(np.isfinite(j["u"])) and all(np.isfinite(j["v"])) and min(np.diff(m.x+np.asarray(j["u"])))>.035
            points+=1
        print(f"Vergleich {a}/{c}/{T}/{k} abgeschlossen",flush=True)
    check("Python-Parität: vollständige Felder, Historie, Energie über 27 Fälle",maxu<1e-11 and maxv<1e-9 and maxe<1e-8 and maxh<1e-11 and points==270)
    print("PARITÄT "+json.dumps(dict(cases=len(cases),points=points,nodes=721,max_u_m=maxu,max_v_m_s=maxv,max_energy_J_mass1=maxe,max_history_m=maxh)),flush=True)
    check("Transversal-/Longitudinalmodell numerisch identisch",page.evaluate("""()=>{let a=new mw01.Wave(),b=new mw01.Wave({...a.p,mode:'Longitudinalwelle'});a.advance(4.5);b.advance(4.5);return a.u.every((x,i)=>x===b.u[i]&&a.v[i]===b.v[i])}"""))
    check("Doppelstörung, Anfangsruhe, Laufzeit und Energiebilanz",page.evaluate("""()=>{let p=mw01.params({amp:.06,c:2,period:2,kind:'Doppelimpuls',mode:'Transversalwelle'});let z=mw01.source(.5*p.period,p),z2=mw01.source(1.85*p.period,p);let m=new mw01.Wave();m.advance(1);let delay=Math.abs(m.u[70])<1e-8;m.advance(1.2);let e=m.energy();m.advance(4);return Math.abs(z[0]-p.amp)<1e-12&&Math.abs(z2[0]+p.amp)<1e-12&&delay&&Math.abs(m.energy()-e)/e<.002}"""))
    for name,val in (("amp","0,08"),("c","3,2"),("period","2,5"),("tempo","1,5")):
        field(name,val);x=float(val.replace(",","."));z=state();check("Direkte Eingabe "+name+" synchron",near(z["tempo"] if name=="tempo" else z["p"][name],x) and near(float(page.locator("#"+name+"-range").input_value()),x))
    field("c","0");check("Ungültige Eingabe abgefangen",state()["p"]["c"]==3.2 and "Ungültige" in page.locator("#status").text_content())
    for name,key in (("amp","Home"),("c","End"),("period","Home"),("tempo","End")):
        q=page.locator("#"+name+"-range");q.focus();q.press(key);page.wait_for_timeout(30);v=float(q.input_value());z=state();check("Tastatur-Regler "+name+" synchron",near(float(page.locator("#"+name+"-field").input_value().replace(",",".")),v) and near(z["tempo"] if name=="tempo" else z["p"][name],v))
    click("reset");check("Rücksetzen aller Einstellungen",state()["p"]["amp"]==.06 and state()["p"]["c"]==2 and state()["tempo"]==1)
    click("play");page.wait_for_timeout(650);click("play");s=state();check("Reale Animation und Pause",not s["running"] and s["t"]>.1 and s["u"][0]!=0 and s["history"][0][-1]==s["t"])
    page.wait_for_timeout(200);check("Zeit bei Pause konstant",state()["t"]==s["t"])
    field("tempo","2");check("Tempo ändert nicht den physikalischen Zustand",state()["t"]==s["t"] and state()["u"]==s["u"])
    click("play");page.wait_for_timeout(500);click("play");check("Fortsetzen",state()["t"]>s["t"])
    click("rewind");check("Zum Anfang behält Tempo und setzt Modell zurück",state()["t"]==0 and state()["tempo"]==2 and not any(state()["u"]))
    choose("kind",py.KINDS[1]);check("Doppelstörung gewählt und neu gestartet",state()["p"]["kind"]==py.KINDS[1] and state()["t"]==0)
    # Set parameters to the Python screenshot case and progress through the actual controls.
    field("amp","0,05");field("c","2,5");click("play");page.wait_for_timeout(500);click("play");advance(max(0,4.8-state()["target"]));s=state()
    check("Berg und Tal im sichtbaren Bereich",max(s["u"][:121])>.025 and min(s["u"][:121])<-.025)
    check("Progressive Zeitdiagramme",int(page.locator("#history").get_attribute("data-points"))>20 and near(float(page.locator("#history").get_attribute("data-last-time")),s["t"],1e-12))
    check("Transversale Teilchenkoordinaten",near(float(page.locator("#carrier").get_attribute("data-mark1-x")),3) and near(float(page.locator("#carrier").get_attribute("data-mark1-y")),s["u"][30]))
    shot("MW01_HTML_Doppelimpuls_1366x768.png")
    click("showVelocity");check("Schnelle ausgeblendet",not page.locator("#showVelocity").is_checked() and page.locator("#carrier").get_attribute("data-velocity-arrows")=="0")
    click("showVelocity");check("Schnelle wieder sichtbar",page.locator("#showVelocity").is_checked())
    click("showPoints");check("Ruhelagen ausgeblendet",page.locator("#carrier").get_attribute("data-rest-points")=="false")
    click("showPoints");check("Ruhelagen wieder sichtbar",page.locator("#carrier").get_attribute("data-rest-points")=="true")
    choose("mode",py.MODES[1]);check("Longitudinal gewählt und neu gestartet",state()["p"]["mode"]==py.MODES[1] and state()["t"]==0)
    choose("kind",py.KINDS[2]);check("Harmonische Anregung und Periodenbeschriftung",state()["p"]["kind"]==py.KINDS[2] and "Periode" in page.locator("#period-label").text_content() and "λ" in page.locator("#theory").text_content())
    click("play");page.wait_for_timeout(480);click("play");advance(max(0,7.5-state()["target"]));s=state();check("Longitudinale Teilchenkoordinaten und Schnelle",near(float(page.locator("#carrier").get_attribute("data-mark1-x")),3+s["u"][30]) and float(page.locator("#carrier").get_attribute("data-mark1-y"))==0 and int(page.locator("#carrier").get_attribute("data-velocity-arrows"))==2)
    shot("MW01_HTML_Longitudinal_1366x768.png")
    advance(max(0,s["p"]["tmax"]-.12-state()["target"]));click("play");page.wait_for_timeout(450);check("Versuchsende stoppt automatisch vor Rückkehr einer Randreflexion",not state()["running"] and near(state()["target"],state()["p"]["tmax"]) and "beendet" in page.locator("#status").text_content() and state()["p"]["c"]*state()["p"]["tmax"]<2*72-12)
    click("play");page.wait_for_timeout(220);click("play");check("Start nach Versuchsende beginnt neu",state()["t"]<2)
    click("reset");check("Vollständiger Startwerte-Reset",state()["p"]["mode"]==py.MODES[0] and state()["p"]["kind"]==py.KINDS[0] and state()["tempo"]==1 and state()["t"]==0 and page.locator("#showPoints").is_checked() and page.locator("#showVelocity").is_checked())
    for w,h,dpr,mode,filename,scroll in [
      (1920,1080,1,py.MODES[0],"MW01_HTML_1920x1080.png",False),
      (1000,660,1.25,py.MODES[1],"MW01_HTML_1000x660_DPR1_25.png",False),
      (1366,768,1.5,py.MODES[0],"MW01_HTML_1366x768_DPR1_5.png",False),
      (1280,720,2,py.MODES[1],"MW01_HTML_1280x720_DPR2.png",False),
      (390,844,2,py.MODES[0],"MW01_HTML_390x844_DPR2.png",True)]:
        ctx,pg=newpage(w,h,dpr);fit(w,h,dpr,pg,scroll)
        choose("kind",py.KINDS[2],pg);choose("mode",mode,pg);field("tempo","2",pg);click("play",pg);pg.wait_for_timeout(420);click("play",pg);advance(max(0,7.5-state(pg)["target"]),pg)
        fit(w,h,dpr,pg,scroll);check(f"Interaktion {w}×{h} DPR {dpr}",state(pg)["p"]["mode"]==mode and state(pg)["t"]>7.4 and not state(pg)["running"])
        shot(filename,pg,scroll);ctx.close()
    check("Keine externen Ressourcen oder JavaScript-Fehler",not errors and not remote)
    browser.close()
print(f"RESULT {len(checks)}/{len(checks)}",flush=True)
