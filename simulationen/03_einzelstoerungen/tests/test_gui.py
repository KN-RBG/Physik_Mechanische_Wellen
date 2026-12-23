"""Reproduzierbare Tk-Prüfungen mit einer echten X11-Anzeige."""
from pathlib import Path
import importlib.util,sys,time,os,tkinter as tk,math
from PIL import ImageGrab
import numpy as np
here=Path(__file__).parent
src=here/'03_Gegenlaeufige_Einzelstoerungen.py'
if not src.exists():src=here.parent/'gegenlaeufige_einzelstoerungen.py'
spec=importlib.util.spec_from_file_location('mw03',src);m=importlib.util.module_from_spec(spec);sys.modules[spec.name]=m;spec.loader.exec_module(m)
root=tk.Tk();errors=[];root.report_callback_exception=lambda exc,val,tb:errors.append(str(val))
app=m.App(root);root.update()
checks=[]
def check(name,condition):
    checks.append((name,bool(condition)));print('OK' if condition else 'FAIL',name,flush=True)
def pump(sec=.08):
    stop=time.monotonic()+sec
    while time.monotonic()<stop:root.update();time.sleep(.01)
    root.update()
def shot(name):
    pump(.25);check('Diagramm vollständig im Fenster: '+name, abs(app.figure.bbox.width-app.canvas.get_tk_widget().winfo_width())<1.1 and app.ax.bbox.x1<app.canvas.get_tk_widget().winfo_width());im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x=root.winfo_rootx();y=root.winfo_rooty();w=root.winfo_width();h=root.winfo_height();im.crop((x,y,x+w,y+h)).save(here/name)
def ent(k,v):
    e=app.entries[k];e.focus_force();e.delete(0,tk.END);e.insert(0,str(v));root.update();e.event_generate('<Return>');root.update()
def settime(t):app.timescale.set(t);pump()
def widgets(w):
    for x in w.winfo_children():yield x;yield from widgets(x)
check('Start und Defaultwerte',app.p==m.Params() and app.t==0)
check('MathText-Labels und gemeinsame UI-Schrift',all(w._math_image.width()>0 for w in widgets(root) if isinstance(w,m.MathLabel)) and all(m.UI_FONT in str(w.cget('font')) for w in app.entries.values()))
check('Initiale Kurven',all(np.allclose(app.lines[k].get_ydata(),m.model(app.p,app.x,0)[k]) for k in ('s1','s2','s')))
shot('MW03_Start_1320x716.png')
for key,v,target in (('A1','3,5',3.5),('b1','1,6',1.6),('x1','6,1',6.1),('A2','5,3',5.3),('b2','2,6',2.6),('x2','14,2',14.2),('c','1,8',1.8),('tempo','1,3',1.3),('xp','8,4',8.4)):
    ent(key,v);check('Zahleingabe synchron: '+key,math.isclose(getattr(app.p,key),target) and math.isclose(app.vars[key].get(),target))
for key,v in (('A1',4.),('b1',3.),('x1',4.),('A2',4.),('b2',3.),('x2',16.),('c',1.),('tempo',1.),('xp',10.)):
    app.scales[key].set(v);pump(.035);check('Schieberegler synchron: '+key,math.isclose(getattr(app.p,key),v) and math.isclose(m.parse(app.entries[key].get()),v))
ent('c','0');check('Ungültiger Wert bleibt unverändert',app.p.c==1 and bool(app.status.cget('text')))
ent('c','nan');check('NaN abgewiesen',app.p.c==1 and bool(app.status.cget('text')))
app.resetbut.invoke();pump()
app.play.invoke();pump(.2);check('Start und echter Fortschritt',app.running and app.t>0)
check('Kurven folgen der aktuellen Zeit',all(np.allclose(app.lines[k].get_ydata(),m.model(app.p,app.x,app.t)[k]) for k in ('s1','s2','s')))
app.play.invoke();t=app.t;pump(.12);check('Pause hält Zeit',not app.running and app.t==t)
settime(app.p.crossing);check('Zeitregler und konstruktive Interferenz',abs(app.t-app.p.crossing)<1e-6 and abs(max(app.lines['s'].get_ydata())-8)<1e-8)
check('Lokale Auslenkung und Schnellenausgabe vorhanden',all(k in app.readvar.get() for k in (r'$s_1$',r'$s_2$',r'$s$',r'$v_1$',r'$v_2$',r'$v$')))
shot('MW03_Konstruktiv_1320x716.png')
for k in ('s1','s2','s'):
    app.checks[k].invoke();pump(.04);check('Unabhängige Sichtbarkeit '+k,not app.lines[k].get_visible() and not app.dots[k].get_visible());app.checks[k].invoke()
app.checks['point'].invoke();pump();check('Beobachtungspunkt ausblendbar',not app.marker.get_visible() and not any(d.get_visible() for d in app.dots.values()))
app.checks['point'].invoke()
ent('xp','9');check('Messort verschoben, Phase unverändert',app.p.xp==9 and abs(app.t-app.p.crossing)<1e-6 and app.dots['s'].get_xdata()[0]==9)
# Real matplotlib click
from matplotlib.backend_bases import MouseEvent
x,y=app.ax.transData.transform((11.,0));event=MouseEvent('button_press_event',app.canvas,x,y,button=1);app.canvas.callbacks.process('button_press_event',event);pump(.04);check('Klick im Diagramm verschiebt Messort',abs(app.p.xp-11)<.11)
old=app.t;ent('tempo','0,5');check('Tempoänderung lässt Phase unverändert',app.p.tempo==.5 and app.t==old)
app.signbuttons[('sign2',-1)].invoke();pump();check('Talwahl und Parameterwechsel starten bei null',app.p.sign2==-1 and app.t==0)
settime(app.p.crossing);check('Destruktive Interferenz',np.max(np.abs(app.lines['s'].get_ydata()))<1e-10)
shot('MW03_Destruktiv_1320x716.png')
settime(app.p.crossing+3);check('Nach Begegnung: Einzelprofile unverändert',app.msg.cget('text').startswith('Nach') and abs(max(app.lines['s1'].get_ydata())-4)<.001 and abs(min(app.lines['s2'].get_ydata())+4)<.001)
root.geometry('1800x950');pump(.2);shot('MW03_Nach_Begegnung_1800x950.png')
settime(app.p.end-.015);ent('tempo','2');app.play.invoke();pump(.20);check('Automatisches Ende ohne Reflexion',not app.running and abs(app.t-app.p.end)<1e-6 and np.max(np.abs(app.lines['s'].get_ydata()))<1e-10)
app.play.invoke();pump(.12);check('Start am Ende beginnt erneut',app.running and app.t<app.p.end/2)
app.begin.invoke();check('Anfang stoppt und setzt Zeit 0',not app.running and app.t==0)
app.checks['s'].invoke();app.resetbut.invoke();pump();check('Reset vollständig',app.p==m.Params() and app.t==0 and all(v.get() for v in app.vis.values()) and app.status.cget('text')=='')
root.geometry('1000x645');pump(.2);settime(app.p.crossing);shot('MW03_Kompakt_1000x645.png')
check('Kompakt: alle Eingabefelder und Schalter sichtbar',all(w.winfo_viewable() for w in list(app.entries.values())+list(app.checks.values())+[app.resetbut]))
check('Keine Callback-Ausnahmen',not errors)
root.destroy();print('FINAL',sum(a[1] for a in checks),'/',len(checks));assert all(a[1] for a in checks)
