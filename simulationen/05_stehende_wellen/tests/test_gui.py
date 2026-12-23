import importlib.util,sys,pathlib,time,json,tkinter as tk
import numpy as np
from PIL import ImageGrab
here=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location('mw05',here.parent/'Ueberlagerung_Wellen.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
root=tk.Tk();a=m.WellenApp(root);root.geometry('1280x720+0+0');results=[];errors=[];root.report_callback_exception=lambda t,v,tb:errors.append(str(v))
def flush():root.update_idletasks();root.update();a.canvas.draw()
def check(name,ok,details=''):
 results.append(dict(name=name,passed=bool(ok),details=str(details)));print('OK' if ok else 'FAIL',name,details,flush=True)
def near(a,b,tol=1e-8):return np.allclose(a,b,rtol=tol,atol=tol)
def shot(name):
 flush();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
flush()
check('Tk GUI gestartet',root.winfo_exists())
a.zeige_summe.set(True);a.marker_check.invoke();a.phasor_check.invoke();flush()
for percent in (25,50,100):
 a.slider.set(percent);flush();check('Zeitfortschritt '+str(percent),near(a.t,12.5*percent/100))
 nodes,bellies=m.standing_positions(16,1,4,.32,1,1,1,4,.32,-1,1,a.t)
 check('Vollständigkeitsbedingung '+str(percent),bool(len(nodes))==(percent==100))
a.zeige_summe.set(True);a.zeichnen();flush()
for sign in (1,-1):
 a.vorzeichen2.set(sign);a.zeichnen();flush()
 nodes,bellies=m.standing_positions(16,1,4,.32,1,1,1,4,.32,-1,sign,a.t)
 for t in (12.5,12.7,13,14.1):
  z=[m.local_phasor(x,t,16,1,4,.32,1,1)+m.local_phasor(x,t,16,1,4,.32,-1,sign) for x in nodes]
  w=[m.local_phasor(x,t,16,1,4,.32,1,1)+m.local_phasor(x,t,16,1,4,.32,-1,sign) for x in bellies]
  check(f'Startform {sign} Knoten bei t={t}',all(abs(v)<1e-9 for v in z));check(f'Startform {sign} Bauchhülle 2 bei t={t}',all(near(abs(v),2) for v in w))
 check('Knoten verschoben durch Startform',near(nodes[:2],[1,3] if sign==1 else [0,2]),nodes)
a.phasor_entry.focus_force();a.phasor_entry.delete(0,tk.END);a.phasor_entry.insert(0,'5,50');a.phasor_entry.event_generate('<Return>');flush()
check('Ort direkt eingebbar',near(a.phasor_position,5.5) and a.phasor_ax.get_visible(),a.phasor_position)
for direction in (1,-1):
 z0=m.local_phasor(5.5,13,16,1,4,.32,direction,1);z1=m.local_phasor(5.5,13.1,16,1,4,.32,direction,1)
 check('CCW '+str(direction),(z0.conjugate()*z1).imag>0)
 a.t=13;yy=a.berechne_welle(np.array([5.5]),1,4,.32,direction,1,16)[0][0];check('Vertikale Projektion '+str(direction),near(z0.imag,yy))
for args in [(2,4,.32,-1),(1,5,.32,-1),(1,4,.33,-1),(1,4,.32,1)]:
 n,b=m.standing_positions(16,1,4,.32,1,1,*args,1,13);check('Keine Knoten für Nicht-Eigenfall '+str(args),not len(n) and not len(b))
a.t=13;a.zeichnen();flush();shot('MW05_1280x720.png')
root.geometry('1000x660+0+0');flush();a.controls_canvas.yview_moveto(1);flush();shot('MW05_1000x660.png')
check('Wiedergabe-Schalter im kompakten Fenster',a.play_button.winfo_rooty()+a.play_button.winfo_height()<=root.winfo_rooty()+root.winfo_height() and a.play_button.winfo_height()>15,a.play_button.winfo_height())
def layout_ok():
 flush();bbox=a.fig.bbox;r=a.canvas.get_renderer()
 artists=[]
 for ax in (a.ax,a.phasor_ax):
  if not ax.get_visible():continue
  artists.extend([ax.xaxis.label,ax.yaxis.label,ax.title])
  for axis,limits in [(ax.xaxis,ax.get_xlim()),(ax.yaxis,ax.get_ylim())]:
   lo,hi=sorted(limits)
   artists.extend(t.label1 for t in axis.get_major_ticks() if lo-1e-10<=t.get_loc()<=hi+1e-10)
 bounds=[x.get_window_extent(r) for x in artists if x.get_visible() and x.get_text()]
 return all(z.x0>=-1 and z.y0>=-1 and z.x1<=bbox.width+1 and z.y1<=bbox.height+1 for z in bounds)
for width,height in ((1280,720),(1000,660)):
 root.geometry(f"{width}x{height}+0+0");flush()
 for cycle in range(3):
  target=not a.zeige_zeiger.get();a.phasor_check.invoke();flush()
  check(f"Zeigerwechsel {width}×{height}, {cycle}: {target}, Achsentexte vollständig",a.phasor_ax.get_visible()==target and layout_ok(),a.ax.get_position().bounds)
  shot(f"MW05_{width}x{height}_Zeiger_{'an' if target else 'aus'}.png")
 if a.zeige_zeiger.get():a.phasor_check.invoke()
 flush();check(f"Zeiger aus nach {width}×{height}: größere Nutzfläche, Achsen vollständig",layout_ok() and a.ax.get_position().width>.65)
 shot(f"MW05_{width}x{height}_Zeiger_aus.png")
a.reset();flush();check('Rücksetzen Zeit',a.t==0);check('Keine Tk-Callbackfehler',not errors,errors)
(here/'gui-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print('FINAL',sum(r['passed'] for r in results),'/',len(results));root.destroy();assert all(r['passed'] for r in results)
