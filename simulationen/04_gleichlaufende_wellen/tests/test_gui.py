import importlib.util,sys,pathlib,time,json
import numpy as np
from matplotlib.backend_bases import MouseEvent,KeyEvent
from PIL import ImageGrab
here=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location('mw04',here.parent/'gleichlaufende_wellen.py');m=importlib.util.module_from_spec(spec);print("Importiere GUI",flush=True);spec.loader.exec_module(m);print("Importiert",flush=True)
fig=m.fig;canvas=fig.canvas;root=canvas.manager.window;root.deiconify();root.geometry('1280x720+0+0');results=[]
def flush():
 root.update_idletasks();root.update();canvas.draw();root.update_idletasks();root.update()
def check(name,ok,details=''):
 results.append(dict(name=name,passed=bool(ok),details=str(details)));print('OK' if ok else 'FAIL',name,details,flush=True)
def near(a,b,tol=1e-8):return np.allclose(a,b,rtol=tol,atol=tol)
def click(ax,fraction=.5):
 x,y=ax.transAxes.transform((fraction,.5))
 for kind in ('button_press_event','button_release_event'):canvas.callbacks.process(kind,MouseEvent(kind,canvas,x,y,button=1))
 flush()
def submit(slider,value):
 field=m.fields[slider];click(field.ax);field.set_val(str(value));flush()
def shot(name):
 flush();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
canvas.mpl_disconnect(m.animation._first_draw_id);m.animation.event_source.stop();flush()
check('TkAgg geöffnet',canvas.__class__.__name__=='FigureCanvasTkAgg')
m.toggle_pause(None)
check('Pause hält Zeit',not m.running)
for d,e in [(0.25,.25),(.47,.5),(.53,.5),(.97,1),(1.03,1),(1.27,1.27),(1.5,1.5),(2.47,2.5),(2.97,3),(3,3)]:
 # real canvas mouse event press/release, in normalized slider coordinate
 click(m.distance.ax,d/3)
 check(f'Einrasten {d} → {e}',near(m.distance.val,e),m.distance.val)
 check('Textfeld synchron',m.fields[m.distance].text==f'{e:.2f}'.replace('.',','))
for slider,value,exp in [(m.listener,'6,25',6.25),(m.distance,'0,47',.47),(m.amp1,'1,25',1.25),(m.amp2,'0,75',.75),(m.freq1,'0,72',.72),(m.freq2,'0,83',.83),(m.audio_volume,'0,80',.8)]:
 submit(slider,value);check('Zahlenfeld '+value,near(slider.val,exp),slider.val)
prev=m.distance.val
for v in ('abc','NaN','-1','4',''):
 submit(m.distance,v);check('Ungültig rejected '+v,near(m.distance.val,prev))
m.amp1.set_val(1);m.amp2.set_val(1);m.freq1.set_val(.6);m.freq2.set_val(.6);m.listener.set_val(5)
for d in (0,.25,.5,.75,1,1.5,2,2.5,3):
 m.distance.set_val(d);m.update_curves();mask=np.isfinite(m.line_sum.get_ydata());amp=np.max(np.abs(m.line_sum.get_ydata()[mask]));check('Interferenzhülle '+str(d),abs(amp-2*abs(np.cos(np.pi*d)))<1e-4,amp)
# projection and rotation using actual displayed quivers at exact paused times
m.distance.set_val(.25);m.clock_elapsed=0;m.update_curves();a=m.phasors[0];z0=np.array([a.U[0],a.V[0]]);m.clock_elapsed=.1;m.update_curves();z1=np.array([a.U[0],a.V[0]]);check('Zeiger CCW',np.linalg.det(np.vstack([z0,z1]))>0)
check('Projektionssumme stimmt mit Hörpunkt',near(m.phasors[2].V[0],m.listener_dot.get_ydata()[0]))
m.listener.set_val(0);m.update_curves();check('Vor zweitem Sender nur erster Zeiger',near(m.phasors[1].U[0],0) and near(m.phasors[1].V[0],0))
m.checks.set_active(1);check('Sichtbarkeit separat',not m.line2.get_visible() and not m.phasors[1].get_visible());m.checks.set_active(1)
m.reset(None);m.toggle_pause(None);m.distance.set_val(.5);m.update_curves();shot('MW04_1280x720.png')
root.geometry('1000x660+0+0');flush();shot('MW04_1000x660.png')
check('Kompakt und Standard: Zahleneingaben im Canvas',all(0<=f.ax.get_position().xmin<f.ax.get_position().xmax<=1 for f in m.fields.values()))
check('Alle sieben Zahlenfelder vorhanden',len(m.fields)==7)
# optional audio with no device, actual callback numerical output tested
out=np.zeros((128,1),np.float32);m.audio_params=(1,1,.6,.6,.5,.25,True,5);m.audio_gain_current=.03;m.audio_callback(out,128,None,None);check('Audio-Auslöschung am Hörpunkt',np.max(np.abs(out))<1e-7)
(here/'gui-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print('FINAL',sum(r['passed'] for r in results),'/',len(results));m.plt.close(fig);assert all(r['passed'] for r in results)
