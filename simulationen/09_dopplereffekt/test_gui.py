import os,sys,math,time,importlib.util,pathlib,json
import tkinter as tk
from PIL import ImageGrab
import numpy as np
d=pathlib.Path(__file__).parent.resolve()
spec=importlib.util.spec_from_file_location('mw09',d/'09_Akustischer_Dopplereffekt.py');m=importlib.util.module_from_spec(spec);sys.modules['mw09']=m;spec.loader.exec_module(m)
out=[]
def check(name,good,details=''):
    out.append(dict(name=name,passed=bool(good),details=str(details)));print("OK" if good else "FAIL",name,details,flush=True)
def flush(r):r.update_idletasks();r.update();r.update_idletasks()
def shot(r,name):
    flush(r);time.sleep(.12);r.update_idletasks();im=ImageGrab.grab(xdisplay=os.environ['DISPLAY']);x,y=r.winfo_rootx(),r.winfo_rooty();w,h=r.winfo_width(),r.winfo_height();im.crop((x,y,x+w,y+h)).save(d/name);print("SCREEN",name,w,h,flush=True)
def setentry(a,key,v):
    e=a.entries[key];e.focus_force();e.delete(0,'end');e.insert(0,str(v));e.event_generate('<Return>');flush(a.root)
def mode(a,k):
    a.modebox.set(m.MODES[k]);a.modebox.event_generate('<<ComboboxSelected>>');flush(a.root)
def loop(r,duration):
    start=time.monotonic()
    while time.monotonic()-start<duration:flush(r);time.sleep(.02)
def at(a,t):
    a.clock.rewind();a.clock.t=t/.01;a.draw();flush(a.root)
root=tk.Tk();errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
a=m.App(root);root.geometry('1326x722+10+10');flush(root)
check('Tk-Start, alle Startparameter und Ruhe des Empfängers',a.p==m.Params() and a.p.bv==0 and a.entries['vB'].instate(['disabled']))
check('Am Anfang nur erste Emission, keine angekommenen Fronten','Emissionen: 1' in a.live.get() and 'Ankünfte: 0' in a.live.get())
shot(root,'MW09_Start_1366x768.png')
for k,v in [('c','345'),('f','450'),('vQ','55,5')]:
    setentry(a,k,v);check('Zahleingabe '+k,abs(getattr(a.p,k)-float(v.replace(',','.')))<1e-10)
p0=a.p;setentry(a,'c','0');check('Ungültiger Wert abgelehnt',a.p==p0)
setentry(a,'f','NaN');check('NaN abgelehnt',a.p==p0)
a.scales['vQ'].set(-75);flush(root);check('Negativer Quellenregler synchron',a.p.vQ==-75 and a.vars['vQ'].get()=='−75')
a.presets[0].invoke();flush(root);check('Quelle Annäherung',a.p.qv==50 and a.p.fB>a.p.f)
a.presets[2].invoke();flush(root);check('Quelle Entfernung',a.p.qv==-50 and a.p.fB<a.p.f)
a.presets[1].invoke();flush(root);check('Ruhe',a.p.qv==0 and a.p.fB==a.p.f)
a.reset_button.invoke();flush(root)
at(a,.05);check('Exakt progressive Kreise und Ankunftszahl',len(m.fronts(a.p,.05)[0])==23 and 'Ankünfte: '+str(len(m.arrivals(a.p,.05))) in a.live.get())
check('Messfrequenz stimmt mit Formel',abs(m.measured(a.p,.05)-a.p.fB)<1e-10 and 'gemessen' in a.readout.get())
shot(root,'MW09_Quelle_Annaeherung_1366x768.png')
a.wavecheck.invoke();flush(root);check('Kreisfronten ausblendbar',not a.showwave.get() and not any(c.get_label()=='Wellenfronten' for c in a.ax_wave.collections))
a.wavecheck.invoke();a.lambdacheck.invoke();flush(root);check('Wellenlängenmarkierungen ausblendbar',not a.showlambda.get());a.lambdacheck.invoke();flush(root)
a.presets[2].invoke();at(a,.06);shot(root,'MW09_Quelle_Entfernung_1366x768.png')
mode(a,1);check('Bewegter Empfänger, Quelle gesperrt und ruht',a.p.mode==1 and a.p.qv==0 and a.entries['vQ'].instate(['disabled']) and a.entries['vB'].instate(['!disabled']))
setentry(a,'vB','−80,5');check('Empfänger negativer Wert',a.p.bv==-80.5 and a.p.fB>a.p.f and a.p.lplus==a.p.lambda0)
at(a,.05);shot(root,'MW09_Empfaenger_Annaeherung_1366x768.png')
a.presets[2].invoke();check('Empfänger Entfernung',a.p.bv==50 and a.p.fB<a.p.f)
mode(a,2);check('Beide bewegt, beide Felder aktiv',a.p.mode==2 and all(a.entries[k].instate(['!disabled']) for k in ('vQ','vB')))
a.presets[0].invoke();at(a,.045);shot(root,'MW09_Beide_Annaeherung_1366x768.png')
setentry(a,'vQ','250');setentry(a,'vB','−250');check('Grenzfall Begegnung: geplantes Ende vor Zusammentreffen',a.p.end<.02 and a.p.end>.01999)
a.clock.t=a.p.end/.01-.03;a.play.invoke();loop(root,.5);check('Automatisches Ende vor Begegnung',not a.clock.running and abs(a.clock.t*.01-a.p.end)<1e-12 and 'Begegnung' in a.status.get())
mode(a,3);check('Getrennter Mach-Modus: Empfangsformel entfällt, Geschwindigkeit abgeleitet',a.p.mode==3 and math.isnan(a.p.fB) and a.entries['vB'].instate(['disabled']) and a.entries['vQ'].instate(['disabled']) and not a.entries['Ma'].instate(['disabled']) and abs(a.scales['vQ'].get()-a.p.qv)<1e-10)
a.presets[0].invoke();at(a,.04);check('Mach 0,8: Unterschall ohne Kegel',a.p.Ma==.8 and m.cone(a.p,.04) is None)
a.presets[1].invoke();at(a,.045);check('Mach 1: Fronten berühren sich, kein Kegel',a.p.Ma==1 and m.cone(a.p,.045) is None and any('Fronten treffen' in txt.get_text() for txt in a.ax_wave.texts))
shot(root,'MW09_Schallmauer_1366x768.png')
a.presets[2].invoke();at(a,.045);check('Mach 1,4: zwei echte Tangentialsegmente',a.p.Ma==1.4 and any(c.get_label()=='Mach-Kegel' for c in a.ax_wave.collections) and 'Keine gewöhnliche Empfangsfrequenz' in a.remarks.get())
shot(root,'MW09_Machkegel_1366x768.png')
a.dirbox.set('−x');a.dirbox.event_generate('<<ComboboxSelected>>');flush(root);check('Mach-Richtung umkehrbar',a.p.direction==-1 and a.p.qv<0 and abs(a.scales['vQ'].get()-a.p.qv)<1e-10)
a.scales['Ma'].set(1.7);flush(root);check('Machzahlregler synchron',a.p.Ma==1.7 and a.vars['Ma'].get()=='1,7')
setentry(a,'Ma','1,6');check('Machzahl direkt',a.p.Ma==1.6)
at(a,.04);shot(root,'MW09_Machkegel_links_1366x768.png')
a.reset_button.invoke();flush(root);check('Vollständiger Reset',a.p==m.Params() and a.showwave.get() and a.showlambda.get() and a.clock.speed==1 and a.clock.t==0)
a.speedscale.set(.5);flush(root);a.play.invoke();loop(root,.55);a.play.invoke();flush(root);check('Tempo und Start/Pause fortschreitend',a.clock.speed==.5 and a.clock.t>0 and not a.clock.running)
t=a.clock.t;loop(root,.2);check('Pause hält Zeit',a.clock.t==t)
a.begin.invoke();flush(root);check('Anfang setzt Zeit zurück',a.clock.t==0)
# Separate wide, compact geometry, verify controls visible and charts actually rendered.
for w,h,nm in [(1000,690,'MW09_Kompakt_1000x690.png'),(1880,1020,'MW09_Breit_1920x1080.png')]:
 a.reset_button.invoke();root.geometry(f'{w}x{h}+10+10');flush(root);at(a,.055);shot(root,nm)
 widgets=[a.play,a.begin,a.reset_button,a.modebox,a.dirbox,a.wavecheck,a.lambdacheck,a.g.get_tk_widget(),*a.entries.values(),*a.presets]
 ok=all(z.winfo_ismapped() and z.winfo_rootx()-root.winfo_rootx()+z.winfo_width()<=root.winfo_width() and z.winfo_rooty()-root.winfo_rooty()+z.winfo_height()<=root.winfo_height() for z in widgets)
 check(f'Alle Hauptbedienelemente in {w}×{h} sichtbar',ok)
check('Keine Tk-Callback-Ausnahme',not errors,errors)
a.close();print(f"FINAL {sum(x['passed'] for x in out)} / {len(out)}",flush=True);(d/'gui-results.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));sys.exit(0 if all(x['passed'] for x in out) else 1)
