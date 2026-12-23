"""Actual Tk GUI event tests; run in a virtual or physical screen >= 1920×1080."""
import sys,pathlib,time,tkinter as tk,_tkinter,json
import numpy as np
from PIL import ImageGrab
here=pathlib.Path(__file__).parent
sys.path.insert(0,str(here.parent))
import harmonische_wellen as m
root=tk.Tk(); errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
a=m.App(root)
def flush(n=2):
    for _ in range(n):root.update();time.sleep(.02)
def pump(t):
    until=time.monotonic()+t
    while time.monotonic()<until:
        root.tk.dooneevent(_tkinter.ALL_EVENTS | _tkinter.DONT_WAIT);time.sleep(.004)
results=[]
def check(name,ok,details=""):
    results.append(dict(name=name,passed=bool(ok),details=str(details)));print("OK" if ok else "FAIL",name,details,flush=True)
def enter(k,value):
    e=a.entries[k];e.focus_force();e.delete(0,tk.END);e.insert(0,str(value));e.event_generate("<Return>");flush()
def near(x,y,tol=1e-8):return bool(np.allclose(x,y,atol=tol,rtol=tol))
def shot(name):
    flush();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def select(i,num):
    a.pickers[i].current(0 if num is None else num);a.pickers[i].event_generate("<<ComboboxSelected>>");flush()
def scene_click(ax,x,y):
    px,py=ax.transData.transform((x,y));w=a.canvas.get_tk_widget();w.event_generate("<ButtonPress-1>",x=int(px),y=int(w.winfo_height()-py));w.event_generate("<ButtonRelease-1>",x=int(px),y=int(w.winfo_height()-py));flush()
flush()
check("Startwerte und Teilchen 1,3,9",a.p==m.DEFAULT and a.selected==[1,3,9] and a.t==0)
check("Start nur Erreger aktiv",[x.get_visible() for x in a.pharrows]==[True,False,False])
shot("MW02_Start_1366x768.png")
for i,t in enumerate([1,1.5,2,3]):
    a.presets[i].invoke();flush()
    check(f"Skriptzeitpunkt {t}",near(a.t,t) and all(near(line.get_xdata()[-1],t) for line in a.traces))
    check(f"Teilchenauslenkungen {t}",all(near(ax.collections[0].get_offsets()[0,1],m.state(a.p,(n-1)*a.p.dx,t)) for ax,n in zip(a.temporal_axes,a.selected)))
shot("MW02_Skript_1366x768.png")
enter("T","4,0");check("Periodendauer Eingabe/Regler",near(a.p.T,4) and near(a.scales["T"].get(),4) and near(a.p.c,2))
a.scales["lam"].set(12);flush();check("Wellenlängenregler synchron",near(a.p.lam,12) and a.vars["lam"].get()=="12,00" and near(a.p.c,3))
enter("A","2,2");check("Amplitude",near(a.p.A,2.2))
enter("dx","1,5");check("Teilchenabstand",near(a.p.dx,1.5))
enter("T","nan");check("Ungültige Eingabe verworfen",near(a.p.T,4))
enter("A","999");check("Amplitude Grenzwert",near(a.p.A,3))
select(1,7);check("Auswahl 7",a.selected==[1,7,9])
select(0,7);check("Doppelte Auswahl wird getauscht",a.selected==[7,1,9])
select(2,None);check("Drittes Diagramm abwählbar",a.selected[2] is None)
scene_click(a.space,3*a.p.dx,0);check("Teilchen 4 anklickbar",a.selected[2]==4)
scene_click(a.temporal_axes[1],3.2,0);check("Zeit per Diagramm anklickbar",abs(a.t-3.2)<.06)
enter("t","5,12");check("Zeitsprung",near(a.t,5.12) and all(near(ax.collections[0].get_offsets()[0,0],5.12) for ax in a.temporal_axes))
a.rewind.invoke();flush();check("Anfang behält Parameter",a.t==0 and a.p.T==4 and a.selected==[7,1,4])
enter("speed","2,0");check("Tempo",near(a.speed,2))
a.play.invoke();start=a.last;pump(.7);a.play.invoke();end=a.last;flush();check("Animation läuft und pausiert",not a.running and a.t>.1 and near(a.t,2*(end-start),.02),(a.t,2*(end-start)))
old=a.t;pump(.3);check("Pause hält Zeit",near(a.t,old))
enter("t","999");check("Endbegrenzung",near(a.t,a.p.duration))
a.play.invoke();pump(.15);a.play.invoke();flush();check("Neustart am Ende",a.t<a.p.duration)
a.reset_btn.invoke();flush();check("Vollständiger Reset",a.p==m.DEFAULT and a.t==0 and a.speed==1 and a.selected==[1,3,9])
a.presets[2].invoke();flush()
def visible(w):
    x=w.winfo_rootx()-root.winfo_rootx();y=w.winfo_rooty()-root.winfo_rooty()
    return w.winfo_ismapped() and x>=0 and y>=0 and x+w.winfo_width()<=root.winfo_width() and y+w.winfo_height()<=root.winfo_height()
for w,h in [(1000,660),(1920,1080)]:
    root.geometry(f"{w}x{h}+0+0");flush(4)
    check(f"Bedienelemente sichtbar {w}×{h}",all(visible(wid) for wid in [*a.entries.values(),*a.scales.values(),*a.pickers,a.play,a.rewind,a.reset_btn,*a.presets]))
    shot(f"MW02_{w}x{h}.png")
check("Keine Callbackfehler",not errors,errors)
a.close()
(here/"gui-results.json").write_text(json.dumps(results,ensure_ascii=False,indent=2))
print("FINAL",sum(r["passed"] for r in results),"/",len(results),flush=True)
assert all(r["passed"] for r in results)
