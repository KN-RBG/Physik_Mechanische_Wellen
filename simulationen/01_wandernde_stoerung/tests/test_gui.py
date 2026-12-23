"""Actual Tk interactions and screenshots (Windows or Xvfb)."""
import math,time,importlib.util,sys
from pathlib import Path
import tkinter as tk
import numpy as np
from PIL import ImageGrab
here=Path(__file__).parent
src=next(x for x in (here/'01_Welle_als_wandernde_Stoerung.py',here.parent/'welle_als_wandernde_stoerung.py',here.parent/'01_Welle_als_wandernde_Stoerung.py',here/'welle_als_wandernde_stoerung.py') if x.exists())
spec=importlib.util.spec_from_file_location('mw01_gui',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
r=tk.Tk();errors=[];r.report_callback_exception=lambda t,v,tb:errors.append(str(v));a=m.App(r)
checks=[]
def check(s,condition):
    assert condition,s
    checks.append(s);print("OK",s,flush=True)
def flush(n=4):
    for _ in range(n):r.update();time.sleep(.025)
def shot(name):
    flush();x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
def pump(t):
    r.after(round(1000*t),r.quit);r.mainloop()
def enter(k,v):
    a.entries[k].focus_force();a.entries[k].delete(0,'end');a.entries[k].insert(0,v);a.entries[k].event_generate('<Return>');flush()
def choose(box,v):
    box.set(v);box.event_generate("<<ComboboxSelected>>");flush()
def actual(t):
    a.model.advance(t);a.draw();flush()
def all_desc(w):
    yield w
    for ch in w.winfo_children():yield from all_desc(ch)
def fit():
    widgets=[a.btn_run,a.btn_rewind,a.btn_reset,a.kind_box,a.mode_box,a.velocity_check,a.points_check,*a.entries.values(),*a.scales.values()]
    check("Bedienelemente vollständig sichtbar",all(w.winfo_ismapped() and w.winfo_rootx()+w.winfo_width()<=r.winfo_rootx()+r.winfo_width() and w.winfo_rooty()+w.winfo_height()<=r.winfo_rooty()+r.winfo_height() for w in widgets))
    check("MathText-Labels vollständig sichtbar",all(w._math_image.width()<=w.winfo_width()+2 for w in all_desc(r) if isinstance(w,m.MathLabel)))
    rr=a.canvas.get_renderer()
    check("Diagrammfläche vollständig im Fenster",a.canvas.get_tk_widget().winfo_rootx()+a.canvas.get_tk_widget().winfo_width()<=r.winfo_rootx()+r.winfo_width() and a.canvas.get_tk_widget().winfo_rooty()+a.canvas.get_tk_widget().winfo_height()<=r.winfo_rooty()+r.winfo_height())
    check("Achsenbeschriftungen und Legenden vollständig",all(ax.xaxis.label.get_window_extent(rr).y0>=0 and ax.yaxis.label.get_window_extent(rr).x0>=0 and (ax.get_legend() is None or ax.get_legend().get_window_extent(rr).x1<=a.fig.bbox.width+1) for ax in a.axes))
    check("Modellhinweis vollständig",a.hint_label.winfo_height()>=a.hint_label.winfo_reqheight() and a.hint_label.winfo_rooty()+a.hint_label.winfo_height()<=r.winfo_rooty()+r.winfo_height())
flush()
check("Startfenster",r.winfo_width()>=1300 and r.winfo_height()>=700)
check("Start in Ruhe",a.model.t==0 and np.all(a.model.u==0) and np.all(a.model.v==0))
fit();shot("MW01_Start_1366x768.png")
enter("amp","0,08");check("Maximalauslenkung direkt synchron",a.p.amp==.08 and abs(a.scales["amp"].get()-.08)<1e-10)
enter("c","3,2");check("Wellengeschwindigkeit direkt synchron",a.p.c==3.2 and abs(a.scales["c"].get()-3.2)<1e-10)
enter("period","2,5");check("Impulsdauer direkt synchron",a.p.period==2.5 and abs(a.scales["period"].get()-2.5)<1e-10)
enter("tempo","1,5");check("Tempo direkt synchron",a.tempo==1.5)
enter("c","0");check("Ungültige Eingabe abgefangen",a.p.c==3.2 and "Ungültige" in a.status.get())
for k,target in (("amp",.05),("c",2.5),("period",2.),("tempo",2.)):
    a.scales[k].set(target);flush();check("Regler "+k+" synchron",abs(float(a.vars[k].get().replace(",","."))-target)<1e-8)
a.btn_run.invoke();pump(.8);a.btn_run.invoke();flush()
check("Reale Animation und Pause",a.model.t>0 and not a.running and a.model.u[0]!=0)
t=a.model.t;pump(.25);check("Zeit bei Pause konstant",a.model.t==t)
a.btn_run.invoke();pump(.5);a.btn_run.invoke();flush();check("Fortsetzen",a.model.t>t)
a.btn_rewind.invoke();flush();check("Anfang setzt Modell zurück",a.model.t==0 and a.p.c==2.5)
choose(a.kind_box,m.KINDS[1]);check("Doppelimpuls gewählt",a.p.kind==m.KINDS[1] and a.model.t==0)
actual(4.8);check("Doppelimpuls Berg und Tal im sichtbaren Bereich",np.max(a.model.u[a.model.x<=m.VISIBLE])>.02 and np.min(a.model.u[a.model.x<=m.VISIBLE])<-.02)
check("Progressive Zeitdiagramme",all(len(l.get_xdata())>20 for l in (a.axes[-1].lines[0],a.axes[-1].lines[2])))
shot("MW01_Doppelimpuls_1366x768.png")
a.velocity_check.invoke();flush();check("Schnelle ausblendbar",not a.show_velocity.get() and len(a.axes[0].patches)==1)
a.velocity_check.invoke();flush();check("Schnelle wieder sichtbar",a.show_velocity.get())
a.points_check.invoke();flush();check("Ruhelagen ausblendbar",not a.show_points.get())
a.points_check.invoke();flush();check("Ruhelagen wieder sichtbar",a.show_points.get())
choose(a.mode_box,m.MODES[1]);check("Longitudinal gewählt und neu gestartet",a.p.mode==m.MODES[1] and a.model.t==0)
choose(a.kind_box,m.KINDS[2]);check("Harmonische Anregung und Periodenbeschriftung",a.p.kind==m.KINDS[2] and "Periode" in a.time_label.get())
actual(7.5);check("Harmonisch: Ortsprofil und Laufzeiten",a.model.t>7.4 and np.max(np.abs(a.model.u))>.02 and "lambda" in a.theory.get())
shot("MW01_Longitudinal_1366x768.png")
r.geometry("1000x660+10+10");flush();fit();shot("MW01_Longitudinal_1000x660.png")
choose(a.mode_box,m.MODES[0]);actual(7.5);fit();shot("MW01_Transversal_1000x660.png")
a.btn_reset.invoke();flush();check("Startwerte vollständig",a.p==m.DEFAULT and a.tempo==1 and a.show_points.get() and a.show_velocity.get() and a.model.t==0)
check("Keine GUI Callback-Ausnahmen",not errors)
print(f"RESULT {len(checks)}/{len(checks)}",flush=True);a.close()
