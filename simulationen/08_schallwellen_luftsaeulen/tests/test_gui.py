import os,sys,time,pathlib,importlib.util
import tkinter as tk
import numpy as np
from PIL import ImageGrab
p=pathlib.Path(__file__).parent
source=next(x for x in (p/'08_Schallwellen_Luftsaeulen.py',p.parent/'schallwellen_luftsaeulen.py',p.parent/'08_Schallwellen_Luftsaeulen.py') if x.exists())
spec=importlib.util.spec_from_file_location('mw08',source);m=importlib.util.module_from_spec(spec);sys.modules['mw08']=m;spec.loader.exec_module(m)
results=[]
def check(name,condition):
    results.append(bool(condition));print('OK' if condition else 'FAIL',name,flush=True)
def flush():root.update_idletasks();root.update();root.update_idletasks()
def change(k,v):
    e=app.entries[k];e.focus_force();e.delete(0,'end');e.insert(0,v);e.event_generate('<Return>');flush()
def choose(box,var,val):
    var.set(val);box.event_generate('<<ComboboxSelected>>');flush()
def shot(name):
    flush();time.sleep(.12);root.update_idletasks();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height()
    ImageGrab.grab(xdisplay=os.environ['DISPLAY']).crop((x,y,x+w,y+h)).save(p/name);print('SCREEN',name,w,h,flush=True)
def advance(f):
    app.t=f*app.p.period;app.render();flush()
root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
app=m.App(root);root.geometry('1326x722+10+10');flush()
check('Anfangswerte, Modus und Zeit',app.p==m.DEFAULT and app.t==0)
check('Keine Zukunftskurven am Anfang',np.max(app.timep.get_xdata())==0 and np.max(app.timev.get_xdata())==0)
check('Eigenmode nicht im Wellenmodus eingeblendet',not app.entries['n'].winfo_ismapped())
shot('MW08_Start_1366x768.png')
check('Standard: Diagrammachsen innerhalb Canvas',all(a.get_tightbbox(app.canvas.get_renderer()).x1<=app.fig.bbox.width+1 and a.get_tightbbox(app.canvas.get_renderer()).y0>=-1 for a in [app.axp,app.axv,app.atp,app.atv]))
for k,v,val in [('L','0,75',.75),('c','345',345),('f','625',625),('A','42,5',42.5),('probe','33',33),('speed','0,5',.5)]:
    change(k,v);check(k+' synchronisierte Eingabe',np.isclose(app.scales[k].get(),val) and np.isclose(app.speed if k=='speed' else getattr(app.p,k),val))
for k,v in [('L','NaN'),('f','1'),('A','101')]:
    old=app.p;change(k,v);check(k+' ungültig verworfen',app.p==old)
app.scales['f'].set(700);app.slider('f','700');flush();check('Slider auf Eingabefeld',app.vars['f'].get()=='700')
app.resetbtn.invoke();flush()
app.playbtn.invoke();start=time.monotonic()
while time.monotonic()-start<5 and app.t<.25*app.p.period:root.update();time.sleep(.01)
if app.running:app.playbtn.invoke()
flush();check('Reale Animation und Pause',app.t>.2*app.p.period and not app.running)
old=app.t;time.sleep(.2);flush();check('Pause hält Zeit',app.t==old)
check('Kurven wachsen synchron',np.isclose(app.timep.get_xdata()[-1],old*1000) and np.isclose(app.timev.get_xdata()[-1],old*1000))
app.playbtn.invoke();start=time.monotonic()
while time.monotonic()-start<4 and app.t<=old:root.update();time.sleep(.01)
if app.running:app.playbtn.invoke()
flush();check('Fortsetzen',app.t>old)
advance(.35);old=app.t;change('probe','70');check('Messortänderung bewahrt Zeit',app.t==old)
shot('MW08_Welle_1366x768.png')
choose(app.modebox,app.modevar,m.MODES[1]);check('Luftsäulenmodus: Frequenz aus Mode',app.p.mode==1 and not app.entries['f'].winfo_ismapped() and app.entries['n'].winfo_ismapped())
check('Skriptbeispiel ideal offen-offen',np.isclose(app.p.freq,340/1.2) and np.isclose(app.p.Leff,.6))
app.corrbtn.invoke();flush();check('Endkorrektur explizit',np.isclose(app.p.Leff,.63) and np.isclose(app.p.freq,340/1.26))
change('n','2');check('Mode 2: doppelte Eigenfrequenz',app.p.n==2 and np.isclose(app.p.freq,680/1.26))
advance(.15);shot('MW08_OffenOffen_1366x768.png')
for en,desc in enumerate(m.ENDS):
    choose(app.endbox,app.endvar,desc);advance(.23)
    check(desc+' korrekte Randbedingungen',all(abs(m.fields(app.p,x,app.t)[2 if opened else 1])<1e-8 for x,opened in [(app.p.left,app.p.left_open),(app.p.right,app.p.right_open)]))
    if en==2:shot('MW08_GeschlossenOffen_1366x768.png')
check('Unabhängige Knoten-/Hüllkurven',len(app.axp.lines)>2)
app.envbtn.invoke();flush();check('Knoten/Hüllen ausblendbar',len(app.axp.lines)==4 and app.t>0 if app.p.correction else len(app.axp.lines)==2)
app.rewindbtn.invoke();flush();check('Anfang',app.t==0)
app.resetbtn.invoke();flush();check('Startwerte vollständig',app.p==m.DEFAULT and app.speed==1 and app.envelopes.get())
root.geometry('1000x690+10+10');flush();advance(.3);shot('MW08_Welle_1000x690.png')
check('Kompakt: relevante Steuerelemente und Daten sichtbar',all(w.winfo_ismapped() and w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height()-15 for w in [app.entries['A'],app.playbtn,app.livelabel,app.infolabel]))
choose(app.modebox,app.modevar,m.MODES[1]);choose(app.endbox,app.endvar,m.ENDS[2]);change('n','8');advance(.13);shot('MW08_Mischform_1000x690.png')
check('Kompakt: Diagrammachsen innerhalb Canvas',all(a.get_tightbbox(app.canvas.get_renderer()).x1<=app.fig.bbox.width+1 and a.get_tightbbox(app.canvas.get_renderer()).y0>=-1 for a in [app.axp,app.axv,app.atp,app.atv]))
check('Kompakt: MathText vollständig',all(w.winfo_width()>=w._math_image.width() and w.winfo_rooty()+w.winfo_height()<=root.winfo_rooty()+root.winfo_height()-15 for w in [app.infolabel,app.livelabel]))
root.geometry('1600x900+10+10');flush();shot('MW08_Mischform_1600x900.png')
app.resetbtn.invoke();flush();advance(2.94);app.playbtn.invoke();end=time.monotonic()+3
while app.running and time.monotonic()<end:root.update();time.sleep(.01)
check('Automatisches Ende nach 3 Perioden',not app.running and np.isclose(app.t,3*app.p.period))
app.playbtn.invoke();flush();check('Start nach Ende beginnt neu',app.t<app.p.period);app.rewindbtn.invoke();flush()
change('A','0');advance(.13);check('Nullamplitude ohne Druck/Schnelle/Auslenkung',np.allclose(app.spacep.get_ydata(),0) and np.allclose(app.spacev.get_ydata(),0))
check('Achsenbeschriftung mit Einheiten',all('/' in a.get_xlabel() and '/' in a.get_ylabel() for a in [app.axp,app.axv,app.atp,app.atv]))
print('TK ERROR DETAILS',errors);check('Keine Tk-Fehler',not errors)
app.close();print(f'FINAL {sum(results)}/{len(results)} bestanden');sys.exit(not all(results))
