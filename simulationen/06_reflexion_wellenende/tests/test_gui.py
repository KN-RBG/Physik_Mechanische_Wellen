import importlib.util,sys,pathlib,json
import numpy as np
from matplotlib.backend_bases import MouseEvent
from PIL import ImageGrab
here=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location('mw06',here.parent/'reflexion_wellenende.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
a=m.Reflexion();a.timer.stop();canvas=a.fig.canvas;root=canvas.manager.window;root.deiconify();root.geometry('1280x720+0+0');results=[]
def flush():canvas.draw();root.update_idletasks();root.update()
def check(name,ok,details=''):
 results.append(dict(name=name,passed=bool(ok),details=str(details)));print('OK' if ok else 'FAIL',name,details,flush=True)
def near(a,b,tol=1e-8):return np.allclose(a,b,rtol=tol,atol=tol)
def shot(name):
 flush();x,y=root.winfo_rootx(),root.winfo_rooty();w,h=root.winfo_width(),root.winfo_height();ImageGrab.grab(bbox=(x,y,x+w,y+h)).save(here/name)
flush();check('TkAgg geöffnet',canvas.__class__.__name__=='FigureCanvasTkAgg')
for mode in ('Sinuswelle','Einzelimpuls','Doppelimpuls'):
 a.mode_choice.set_active(['Sinuswelle','Einzelimpuls','Doppelimpuls'].index(mode));flush()
 for fixed in (True,False):
  a.end_check.set_active(0 if fixed else 1);flush()
  for tau in (.375,.5,.625,1,1.25):
   a.slider_t.set_val(tau);flush();front=8+4*(tau-.5)
   reflected=np.asarray(a.reflected.get_ydata());total=np.asarray(a.total.get_ydata())
   if tau<.5:check(f'{mode} {fixed}: vor Reflexion keine reflektierte Welle',not np.any(np.isfinite(reflected)))
   else:
    check(f'{mode} {fixed} {tau}: reflektiert am Rand',near(reflected[-1],(-1 if fixed else 1)*a.wave(8,front)))
    check(f'{mode} {fixed} {tau}: korrektes Randverhalten',near(total[-1],0) if fixed else near(total[-1],2*a.wave(8,front)))
    start=2*8-front;check(f'{mode} {fixed} {tau}: stetiger Übergang',near(a.wave(2*8-start,front),0))
   if mode!='Sinuswelle':check(f'{mode}: kompakte Stütze',near(a.wave(front+1,front),0) and near(a.wave(front-5,front),0))
  if mode!='Sinuswelle':
   a.slider_t.set_val(.875);flush();shot('MW06_'+mode+'_'+('fest' if fixed else 'lose')+'_1280x720.png')
a.mode_choice.set_active(1);a.wave_choice.set_active(1);check('Minus Sinus/negativer Impuls',a.wave(8,10)<0)
for sl,v,e in [(a.slider_t,'0,625',.625),(a.slider_l,'5,5',5.5),(a.slider_v,'2,2',2.2)]:
 a.fields[sl].set_val(v);flush();check('Direkteingabe '+v,near(sl.val,e),sl.val)
v=a.slider_l.val;a.fields[a.slider_l].set_val('NaN');flush();check('Ungültiger Wert abgewiesen',near(a.slider_l.val,v))
a.visibility.set_active(1);flush();check('Virtuelle Welle ausblendbar',not a.virtual.get_visible())
a.step(1);check('T/8-Schritt',near(a.tau,.75))
a.reset(None);check('Zurücksetzen',a.tau==0)
a.wave_choice.set_active(0);a.visibility.set_active(1);a.mode_choice.set_active(2);a.slider_t.set_val(.85);root.geometry('1000x660+0+0');shot('MW06_Doppelimpuls_1000x660.png')
(here/'gui-results.json').write_text(json.dumps(results,indent=2,ensure_ascii=False));print('FINAL',sum(r['passed'] for r in results),'/',len(results));m.plt.close(a.fig);assert all(r['passed'] for r in results)
