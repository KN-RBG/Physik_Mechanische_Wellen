import importlib.util,pathlib,time
from PIL import ImageGrab
p=pathlib.Path(__file__).parent
spec=importlib.util.spec_from_file_location('mw04',p.parent/'gleichlaufende_wellen.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
canvas=m.fig.canvas;window=canvas.manager.window;window.deiconify()
canvas.mpl_disconnect(m.animation._first_draw_id);m.animation.event_source.stop()
m.toggle_pause(None);m.distance.set_val(.5);m.update_curves()
for w,h in ((1280,720),(1000,660)):
 window.geometry(f'{w}x{h}+0+0')
 for _ in range(3):window.update_idletasks();window.update();canvas.draw();time.sleep(.02)
 x,y=window.winfo_rootx(),window.winfo_rooty();ww,hh=window.winfo_width(),window.winfo_height()
 ImageGrab.grab(bbox=(x,y,x+ww,y+hh)).save(p/f'MW04_{w}x{h}.png')
 ext=m.audio_status.get_window_extent(canvas.get_renderer());assert ext.x0>=0 and ext.x1<=m.fig.bbox.width and ext.y0>=0 and ext.y1<=m.fig.bbox.height
 print('OK Audio-Status vollständig innerhalb Canvas',w,h)
m.plt.close(m.fig)
