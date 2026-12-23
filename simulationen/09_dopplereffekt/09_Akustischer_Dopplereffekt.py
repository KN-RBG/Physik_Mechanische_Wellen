#!/usr/bin/env python3
"""09 – Akustischer Dopplereffekt | Mechanische Wellen (JG1/JG2).
Start: python 09_Akustischer_Dopplereffekt.py
Dependencies: Python 3, Tkinter, NumPy, Matplotlib (Pillow).
--test: analytical model self-tests.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import sys
import time
import unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator, FixedLocator
import re

# Embedded in each standalone simulation. Tk's Unicode mathematical alphabet
# falls back to another font on Windows, so draw math labels with MathText.
import tkinter as _tk
import tkinter.ttk as _ttk
import tkinter.font as _tkfont
import matplotlib as _mpl
from matplotlib import font_manager as _font_manager
from matplotlib.mathtext import MathTextParser as _MathTextParser
from PIL import Image as _Image, ImageTk as _ImageTk, ImageColor as _ImageColor
from functools import lru_cache as _lru_cache
import numpy as _np

UI_FONT = "DejaVu Sans"
_math_parser = _MathTextParser("agg")

def setup_math_typography(root):
    """Select a sans font available to both Tk and Matplotlib."""
    global UI_FONT
    available = {x.casefold():x for x in _tkfont.families(root)}
    for preferred in ("Arial","DejaVu Sans","Liberation Sans"):
        if preferred.casefold() not in available: continue
        try:
            _font_manager.findfont(_font_manager.FontProperties(family=[preferred]),fallback_to_default=False)
        except ValueError: continue
        UI_FONT = preferred
        break
    _mpl.rcParams.update({"font.family":"sans-serif","font.sans-serif":[UI_FONT,"DejaVu Sans"],
        "mathtext.fontset":"custom","mathtext.rm":UI_FONT,
        "mathtext.it":UI_FONT+":italic","mathtext.bf":UI_FONT+":bold",
        "mathtext.sf":UI_FONT,"mathtext.cal":UI_FONT+":italic",
        "mathtext.tt":UI_FONT,"mathtext.fallback":"stixsans","mathtext.default":"it"})
    _math_rgba.cache_clear()
    return UI_FONT

@_lru_cache(maxsize=256)
def _math_rgba(line, size, dpi, color, family):
    prop=_font_manager.FontProperties(family=[family],size=size,weight="normal")
    parsed=_math_parser.parse(line,dpi=dpi,prop=prop)
    alpha=_np.asarray(parsed.image,dtype=_np.uint8)
    rgba=_np.empty((alpha.shape[0],alpha.shape[1],4),dtype=_np.uint8)
    rgba[:,:,:3]=_ImageColor.getrgb(color)[:3];rgba[:,:,3]=alpha
    return _Image.fromarray(rgba,"RGBA")

def math_photo(master, text, size=10, color="#253946"):
    """Rendered, transparent mixed math/text; multiline values align left."""
    dpi=round(float(master.winfo_fpixels("1i")))
    content=str(text).splitlines() or [" "]
    imgs=[_math_rgba(line or " ",float(size),dpi,color,UI_FONT) for line in content]
    # Stable label height, enough space for descenders and subscripts.
    lineheight=max(round(size*dpi/72*1.35),max(im.height+3 for im in imgs))
    canvas=_Image.new("RGBA",(max(im.width for im in imgs)+3,lineheight*len(imgs)))
    for i,im in enumerate(imgs):canvas.alpha_composite(im,(1,i*lineheight+(lineheight-im.height)//2))
    return _ImageTk.PhotoImage(canvas,master=master)

class MathLabel(_ttk.Label):
    """MathText label with an optional StringVar; native Tk controls stay native."""
    def __init__(self,master,text="",textvariable=None,size=10,color="#253946",**kw):
        self._math_var=textvariable;self._math_text=text;self._math_size=size;self._math_color=color;self._math_last=None
        kw.pop("font",None);kw.pop("foreground",None)
        super().__init__(master,**kw)
        self._math_trace=None
        if textvariable is not None:self._math_trace=textvariable.trace_add("write",self._redraw_math)
        self._redraw_math()
        self.bind("<Destroy>",self._remove_math_trace,add="+")
    def _redraw_math(self,*_):
        new=str(self._math_var.get() if self._math_var is not None else self._math_text)
        if new==self._math_last:return
        self._math_last=new
        self._math_image=math_photo(self,new,self._math_size,self._math_color)
        self.configure(image=self._math_image)
    def _remove_math_trace(self,event):
        if event.widget is self and self._math_trace is not None:
            try:self._math_var.trace_remove("write",self._math_trace)
            except _tk.TclError:pass
            self._math_trace=None



INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"
PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
SUPERS=str.maketrans("-+0123456789","⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹")
PI=math.pi
def fmt(x,digits=3,scientific=True):
    x=float(x)
    if math.isnan(x): return "—"
    if math.isinf(x): return "∞" if x>0 else "−∞"
    if scientific and x and (abs(x)<10**(-digits) or abs(x)>=1e5):
        e=math.floor(math.log10(abs(x)))
        return fmt(x/10**e,digits,False)+" · 10"+str(e).translate(SUPERS)
    if abs(x)<.5*10**(-digits):x=0.
    return f"{x:.{digits}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if digits else str(round(x)).replace("-","−")

def parse_entry(text):
    text=text.strip().replace(",",".").replace("−","-").replace(" ","")
    if "·10" in text:
        mant,exponent=text.split("·10",1)
        normal=str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789")
        e=int(exponent.translate(normal))
        if abs(e)>300:raise ValueError('Exponent außerhalb des zulässigen Bereichs.')
        return float(mant)*10.**e
    return float(text)

def mathnum(x,digits=3):
    text=fmt(x,digits)
    if " · 10" in text:
        mant,e=text.split(" · 10",1)
        e=e.translate(str.maketrans("⁻⁺⁰¹²³⁴⁵⁶⁷⁸⁹","-+0123456789"))
        mant=mant.replace(",", "{,}").replace("−","-")
        return r"$"+mant+r"\cdot 10^{"+e+"}$"
    return text

def math_wrap(text, max_chars):
    """Wrap plain words while preserving each complete MathText span."""
    chunks=re.findall(r"\$[^$]*\$|[^$\s]+|\s+",text)
    lines=[];line="";width=0
    for part in chunks:
        estimate=(len(re.sub(r"\\(?:mathrm|varphi|pi|Delta|hat|zeta)|[{}_^\$]","",part))+1
                  if part.startswith("$") else len(part))
        if not part.isspace() and width+estimate>max_chars and line.strip():
            lines.append(line.rstrip());line="";width=0
        if not line and part.isspace():continue
        line+=part;width+=estimate
    if line:lines.append(line.rstrip())
    return "\n".join(lines)

def entryfmt(value):
    return fmt(value,4,True)

class Clock:
    def __init__(self):self.t=0.;self.running=False;self.speed=1.;self.last=time.monotonic()
    def advance(self,now=None):
        now=time.monotonic() if now is None else now
        dt=max(0.,now-self.last);self.last=max(now,self.last)
        if self.running:self.t+=dt*self.speed
        return self.t
    def set_running(self,on):self.advance();self.running=bool(on)
    def rewind(self):self.advance();self.running=False;self.t=0.
    def set_speed(self,n):
        if not math.isfinite(n) or not .1<=n<=2:raise ValueError("Tempo: 0,1 bis 2 ×.")
        self.advance();self.speed=n

# UI quantities in SI. Physical duration is 80 ms, slowed to 10 ms / real second.
D0=10.;TMAX=.080
MODES=('Bewegte Quelle','Bewegter Empfänger','Beide bewegt','Schallmauer / Mach-Kegel')
LIMITS={'c':(300.,370.,1.),'f':(100.,1000.,10.),'vQ':(-250.,250.,5.),'vB':(-250.,250.,5.),'Ma':(.8,2.,.05)}
@dataclass(frozen=True)
class Params:
    c:float=340.
    f:float=440.
    vQ:float=50.
    vB:float=-50.
    Ma:float=1.4
    mode:int=0
    direction:int=1
    def __post_init__(self):
        for k,(lo,hi,_) in LIMITS.items():
            n=getattr(self,k)
            if not math.isfinite(n) or not lo<=n<=hi:raise ValueError(f"{k}: zulässig {fmt(lo)} bis {fmt(hi)}.")
        if self.mode not in range(4) or self.direction not in (-1,1):raise ValueError("Ungültiger Modus oder Richtung.")
    @property
    def qv(self):return self.direction*self.Ma*self.c if self.mode==3 else self.vQ if self.mode in (0,2) else 0.
    @property
    def bv(self):return self.vB if self.mode in (1,2) else 0.
    @property
    def end(self):
        # Before the roles swap: the longitudinal propagation direction is +x.
        if self.mode!=3 and self.qv>self.bv:return min(TMAX,D0/(self.qv-self.bv)*(1-1e-8))
        return TMAX
    @property
    def lambda0(self):return self.c/self.f
    @property
    def lplus(self):return (self.c-self.qv)/self.f if self.mode!=3 else math.nan
    @property
    def lminus(self):return (self.c+self.qv)/self.f if self.mode!=3 else math.nan
    @property
    def fB(self):return self.f*(self.c-self.bv)/(self.c-self.qv) if self.mode!=3 else math.nan
    @property
    def mu(self):return math.asin(1/self.Ma) if self.mode==3 and self.Ma>1 else math.nan

def emission_times(p,t):
    """Emit the first front at t=0 and each subsequent front at an exact period."""
    t=float(t)
    if t<0:return np.empty(0)
    n=math.floor(t*p.f+1e-10)
    return np.arange(n+1,dtype=float)/p.f

def fronts(p,t):
    e=emission_times(p,t)
    return e,p.qv*e,np.maximum(0.,p.c*(t-e))

def arrivals(p,t):
    """Exact front intersection with receiver x_B = D0 + v_B t, on +x.
    No reception model when the Mach geometry supplement is selected."""
    if p.mode==3:return np.empty(0)
    e=emission_times(p,t)
    arr=(D0+(p.c-p.qv)*e)/(p.c-p.bv)
    return arr[arr<=t+1e-12]

def measured(p,t):
    a=arrivals(p,t)
    return float(1/(a[-1]-a[-2])) if len(a)>=2 else math.nan

def cone(p,t):
    """Two finite envelope segments from apex to the oldest front's tangencies."""
    if p.mode!=3 or p.Ma<=1 or t<=0:return None
    apex=p.qv*t;x=p.direction*p.c*t/p.Ma;y=p.c*t*math.sqrt(1-1/p.Ma**2)
    return np.array([[[apex,0],[x,y]],[[apex,0],[x,-y]]])

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        from matplotlib.collections import LineCollection
        setup_math_typography(root);self.tk,self.ttk=tk,ttk;self.root=root
        self.p=Params();self.clock=Clock();self.updating=False;self.closed=False;self.last_draw=-1.
        self.mode=tk.StringVar(value=MODES[0]);self.direction=tk.StringVar(value='+x');self.showwave=tk.BooleanVar(value=True);self.showlambda=tk.BooleanVar(value=True)
        self.vars={};self.scales={};self.entries={}
        self.status=tk.StringVar(value='Quelle bewegt sich auf den Empfänger zu; Wellen breiten sich mit c aus.')
        self.readout=tk.StringVar();self.live=tk.StringVar();self.formula=tk.StringVar();self.remarks=tk.StringVar()
        root.title('09 – Akustischer Dopplereffekt | Mechanische Wellen JG1/JG2')
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1340,sw-32)}x{min(790,sh-46)}+10+10")
        root.minsize(min(980,sw-20),min(620,sh-20));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        self.style()
        h=tk.Frame(root,bg='#f5f7fa',padx=12,pady=8);h.grid(row=0,column=0,sticky='ew')
        tk.Label(h,text='09 – Akustischer Dopplereffekt',font=(UI_FONT,19,'bold'),bg='#f5f7fa',fg='#203248',anchor='w').pack(fill='x')
        tk.Label(h,text='Kursstufe JG1/JG2 · Bewegte Schallquelle und bewegter Empfänger im ruhenden Medium',font=(UI_FONT,10),bg='#f5f7fa',fg='#536477',anchor='w').pack(fill='x')
        body=ttk.Frame(root,padding=(8,5));body.grid(row=1,column=0,sticky='nsew');body.rowconfigure(0,weight=1);body.columnconfigure(1,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky='nsew',padx=(0,7));left.columnconfigure(0,weight=1);left.rowconfigure(1,weight=1)
        controls=ttk.LabelFrame(left,text='Versuchsparameter',padding=6);controls.grid(row=0,column=0,sticky='ew',pady=(0,5));controls.columnconfigure(1,weight=1)
        ttk.Label(controls,text='Modus',style='Card.TLabel').grid(row=0,column=0,sticky='w')
        self.modebox=ttk.Combobox(controls,textvariable=self.mode,values=MODES,state='readonly',width=22);self.modebox.grid(row=0,column=1,columnspan=2,sticky='ew',pady=2);self.modebox.bind('<<ComboboxSelected>>',lambda _:self.change_mode())
        fields=[('c',r'$c$ / m/s'),('f',r'$f_0$ / Hz'),('vQ',r'$v_\mathrm{Q}$ / m/s'),('vB',r'$v_\mathrm{B}$ / m/s'),('Ma',r'$\mathrm{Ma}$')]
        for row,(k,label) in enumerate(fields,1):
            MathLabel(controls,text=label,style='Card.TLabel').grid(row=row,column=0,sticky='w',padx=(0,5),pady=1)
            v=tk.StringVar();self.vars[k]=v;lo,hi,_=LIMITS[k]
            sc=ttk.Scale(controls,from_=lo,to=hi,length=100,command=lambda x,k=k:self.slider(k,x));sc.grid(row=row,column=1,sticky='ew',padx=3,pady=2);self.scales[k]=sc
            ent=ttk.Entry(controls,width=9,textvariable=v,justify='right');ent.grid(row=row,column=2,padx=(3,0));self.entries[k]=ent
            ent.bind('<Return>',lambda _e,k=k:self.commit(k));ent.bind('<FocusOut>',lambda _e,k=k:self.commit(k));ent.bind('<Escape>',lambda _e:self.sync())
        ttk.Label(controls,text='Mach-Richtung',style='Card.TLabel').grid(row=6,column=0,sticky='w')
        self.dirbox=ttk.Combobox(controls,textvariable=self.direction,values=('+x','−x'),state='readonly',width=7);self.dirbox.grid(row=6,column=1,columnspan=2,sticky='ew',pady=2);self.dirbox.bind('<<ComboboxSelected>>',lambda _:self.change_direction())
        ttk.Label(controls,text='Tempo',style='Card.TLabel').grid(row=7,column=0,sticky='w',pady=1)
        self.speedvar=tk.StringVar();self.speedscale=ttk.Scale(controls,from_=.1,to=2,command=self.change_speed)
        self.speedscale.grid(row=7,column=1,sticky='ew',padx=3);self.speedentry=ttk.Entry(controls,width=9,textvariable=self.speedvar,justify='right');self.speedentry.grid(row=7,column=2,padx=(3,0));self.speedentry.bind('<Return>',lambda _e:self.commit_speed());self.speedentry.bind('<FocusOut>',lambda _e:self.commit_speed())
        preset=ttk.Frame(controls,style='Card.TFrame');preset.grid(row=8,column=0,columnspan=3,sticky='ew',pady=(4,2))
        self.presets=[]
        for j,(label,cmd) in enumerate([('Annäherung',lambda:self.preset(1)),('Ruhe',lambda:self.preset(0)),('Entfernung',lambda:self.preset(-1))]):
            preset.columnconfigure(j,weight=1);btn=ttk.Button(preset,text=label,command=cmd);btn.grid(row=0,column=j,sticky='ew',padx=1);self.presets.append(btn)
        action=ttk.Frame(controls,style='Card.TFrame');action.grid(row=9,column=0,columnspan=3,sticky='ew',pady=(2,4))
        for j in range(3):action.columnconfigure(j,weight=1)
        self.play=ttk.Button(action,text='Start',command=self.toggle,style='Primary.TButton');self.play.grid(row=0,column=0,sticky='ew',padx=1)
        self.begin=ttk.Button(action,text='Anfang',command=self.rewind);self.begin.grid(row=0,column=1,sticky='ew',padx=1)
        self.reset_button=ttk.Button(action,text='Startwerte',command=self.reset);self.reset_button.grid(row=0,column=2,sticky='ew',padx=1)
        self.wavecheck=ttk.Checkbutton(controls,text='Kreisfronten',variable=self.showwave,command=self.draw,style='Card.TCheckbutton');self.wavecheck.grid(row=10,column=0,columnspan=2,sticky='w')
        self.lambdacheck=ttk.Checkbutton(controls,text='Wellenlängen',variable=self.showlambda,command=self.draw,style='Card.TCheckbutton');self.lambdacheck.grid(row=11,column=0,columnspan=2,sticky='w')
        explain=ttk.LabelFrame(left,text='Modell und Vorzeichen',padding=6);explain.grid(row=1,column=0,sticky='nsew');explain.columnconfigure(0,weight=1)
        MathLabel(explain,text=r'Ruhendes Medium; $+x$ nach rechts.',style='Card.TLabel').grid(row=0,column=0,sticky='w')
        MathLabel(explain,text=r'$v_\mathrm{Q}>0$: Quelle nach rechts.'+'\n'+r'$v_\mathrm{B}<0$: Empfänger nach links.',style='Small.TLabel',color=MUTED).grid(row=1,column=0,sticky='w')
        MathLabel(explain,textvariable=self.formula,style='Card.TLabel',color=NAVY).grid(row=2,column=0,sticky='w',pady=(6,3))
        MathLabel(explain,textvariable=self.remarks,style='Small.TLabel',color=MUTED).grid(row=3,column=0,sticky='w')
        right=ttk.LabelFrame(body,text='Ausbreitung und Ankunft der Wellenmaxima',padding=5);right.grid(row=0,column=1,sticky='nsew');right.columnconfigure(0,weight=1);right.rowconfigure(2,weight=1)
        MathLabel(right,textvariable=self.readout,style='Card.TLabel',anchor='w').grid(row=0,column=0,sticky='ew',padx=3,pady=(0,2))
        MathLabel(right,textvariable=self.live,style='Small.TLabel',color=MUTED,anchor='w').grid(row=1,column=0,sticky='ew',padx=3,pady=(0,2))
        self.fig=Figure(figsize=(5,4),dpi=100,facecolor=WHITE);gs=self.fig.add_gridspec(2,1,left=.155,right=.965,bottom=.12,top=.93,hspace=.47,height_ratios=(2.0,1.0))
        self.ax_wave=self.fig.add_subplot(gs[0]);self.ax_time=self.fig.add_subplot(gs[1]);self.g=FigureCanvasTkAgg(self.fig,master=right);self.g.get_tk_widget().configure(width=400,height=280);self.g.get_tk_widget().grid(row=2,column=0,sticky='nsew')
        ttk.Label(root,textvariable=self.status,style='Status.TLabel',padding=(9,3),anchor='w').grid(row=2,column=0,sticky='ew')
        self.sync();self.draw();root.protocol('WM_DELETE_WINDOW',self.close);self.after_id=root.after(90,self.tick)
    def style(self):
        s=self.ttk.Style(self.root);s.theme_use('clam')
        s.configure('.',font=(UI_FONT,10),background=BG,foreground=INK)
        s.configure('TFrame',background=BG);s.configure('Card.TFrame',background=WHITE);s.configure('Card.TLabel',background=WHITE,foreground=INK)
        s.configure('Small.TLabel',background=WHITE,foreground=MUTED);s.configure('Status.TLabel',background='#e6eef4',foreground=MUTED)
        s.configure('TLabelframe',background=WHITE,bordercolor=BORDER,relief='solid',borderwidth=1)
        s.configure('TLabelframe.Label',background=WHITE,foreground=NAVY,font=(UI_FONT,12))
        s.configure('TButton',padding=(4,2),background='#eef4f8',foreground=INK,bordercolor='#afc2d0');s.map('TButton',background=[('active','#dcebf4')])
        s.configure('Primary.TButton',background=BLUE,foreground=WHITE);s.map('Primary.TButton',background=[('active','#124a8b')]);s.configure('Card.TCheckbutton',background=WHITE,foreground=INK)
    def sync(self):
        self.updating=True
        try:
            self.mode.set(MODES[self.p.mode]);self.direction.set('+x' if self.p.direction>0 else '−x')
            effective={'vQ':self.p.qv,'vB':self.p.bv}
            for k,(lo,hi,_) in LIMITS.items():
                self.entries[k].state(['!disabled']);self.scales[k].state(['!disabled'])
                if k=='vQ':
                    lo,hi=(-740.,740.) if self.p.mode==3 else (-250.,250.);self.scales[k].configure(from_=lo,to=hi)
                value=effective.get(k,getattr(self.p,k));self.vars[k].set(entryfmt(value));self.scales[k].set(max(lo,min(hi,value)))
                if (k=='vQ' and self.p.mode not in (0,2)) or (k=='vB' and self.p.mode not in (1,2)) or (k=='Ma' and self.p.mode!=3):
                    self.entries[k].state(['disabled']);self.scales[k].state(['disabled'])
            self.speedvar.set(fmt(self.clock.speed));self.speedscale.set(self.clock.speed)
            self.dirbox.configure(state='readonly' if self.p.mode==3 else 'disabled')
            self.lambdacheck.state(['disabled'] if self.p.mode==3 else ['!disabled'])
            for b,label in zip(self.presets,('Ma = 0,8','Ma = 1','Ma = 1,4') if self.p.mode==3 else ('Annäherung','Ruhe','Entfernung')):b.configure(text=label)
        finally:self.updating=False
    def change(self,k,v):
        try:p=replace(self.p,**{k:v})
        except (ValueError,TypeError) as e:self.status.set(str(e));self.sync();return
        if p==self.p:self.sync();return
        self.p=p;self.clock.rewind();self.sync();self.update_play();self.draw();self.status.set('Parameter geändert – neuer Versuch ab Beginn.')
    def change_mode(self):self.change('mode',MODES.index(self.mode.get()))
    def change_direction(self):self.change('direction',1 if self.direction.get()=='+x' else -1)
    def slider(self,k,x):
        if self.updating:return
        lo,hi,step=LIMITS[k];self.change(k,round(min(hi,max(lo,round((float(x)-lo)/step)*step+lo)),10))
    def commit(self,k):
        if self.updating or self.entries[k].instate(['disabled']) or self.vars[k].get()==entryfmt(getattr(self.p,k)):return
        try:v=parse_entry(self.vars[k].get())
        except (ValueError,OverflowError):self.status.set('Bitte gültige Zahl eingeben.');self.sync();return
        self.change(k,v)
    def change_speed(self,x):
        if not self.updating:self.clock.set_speed(round(float(x)*20)/20);self.sync()
    def commit_speed(self):
        if self.updating:return
        try:self.clock.set_speed(parse_entry(self.speedvar.get()))
        except (ValueError,OverflowError):self.status.set('Tempo: gültige Zahl von 0,1 bis 2 eingeben.')
        self.sync()
    def preset(self,sign):
        if self.p.mode==3:self.change('Ma',{1:.8,0:1.,-1:1.4}[sign]);return
        if self.p.mode==0:p=replace(self.p,vQ=50.*sign)
        elif self.p.mode==1:p=replace(self.p,vB=-50.*sign)
        else:p=replace(self.p,vQ=50.*sign,vB=-50.*sign)
        self.p=p;self.clock.rewind();self.sync();self.update_play();self.draw();self.status.set('Bewegungsrichtung für den Vergleich gewählt.')
    def update_play(self):self.play.configure(text='Pause' if self.clock.running else 'Start')
    def toggle(self):
        if not self.clock.running and self.clock.t*.01>=self.p.end-1e-11:self.clock.rewind()
        self.clock.set_running(not self.clock.running);self.update_play();self.draw()
    def rewind(self):self.clock.rewind();self.update_play();self.draw();self.status.set('Anfangszustand mit aktuellen Parametern.')
    def reset(self):
        self.p=Params();self.clock.rewind();self.clock.set_speed(1.);self.showwave.set(True);self.showlambda.set(True);self.sync();self.update_play();self.draw();self.status.set('Alle Startwerte wiederhergestellt.')
    def axes(self,ax,xlabel,ylabel):
        ax.set_xlabel(xlabel,labelpad=1,fontsize=10);ax.set_ylabel(ylabel,labelpad=2,fontsize=10);ax.tick_params(labelsize=9);ax.grid(True,color=GRID,lw=.7);ax.set_axisbelow(True)
        ax.xaxis.set_major_locator(MaxNLocator(7));ax.yaxis.set_major_locator(MaxNLocator(5));fo=FuncFormatter(lambda v,_:mathnum(v,2));ax.xaxis.set_major_formatter(fo);ax.yaxis.set_major_formatter(fo)
        for sp in ax.spines.values():sp.set_color(BORDER)
    def draw(self,render=True):
        if self.closed:return
        from matplotlib.collections import LineCollection
        p=self.p;t=min(p.end,self.clock.t*.01);e,x,r=fronts(p,t);sx=p.qv*t;bx=D0+p.bv*t
        ax=self.ax_wave;ax.clear();self.axes(ax,r'$x$ / m',r'$y$ / m');ax.set_title('Wellenfronten (Schnitt durch ruhende Luft)',fontsize=12,color=NAVY,loc='left')
        if p.mode==3:
            # Show the apex and the full support of the emitted wavefronts.
            left=min(sx,float(np.min(x-r)) if len(x) else 0.)-max(3,3*p.lambda0);right=max(sx,float(np.max(x+r)) if len(x) else 0.)+max(3,3*p.lambda0)
        else:
            pad=max(2.5,4*max(p.lplus,p.lminus));left=min(sx,bx)-pad;right=max(sx,bx)+pad
        span=max(right-left,1.);half=max(2.,span*.22)
        if p.mode==3 and p.Ma>1 and t>0:half=max(half,1.10*abs(cone(p,t)[0,1,1]))
        ax.set_xlim(left,right);ax.set_ylim(-half,half);ax.set_aspect('equal',adjustable='box')
        ax.axhline(0,color=MUTED,lw=.8,ls=':')
        if self.showwave.get():
            theta=np.linspace(0,2*PI,160)
            seg=[np.column_stack((xx+rr*np.cos(theta),rr*np.sin(theta))) for xx,rr in zip(x,r) if rr>1e-12]
            if seg:ax.add_collection(LineCollection(seg,colors='#8eb0cf',linewidths=.85,alpha=.85,label='Wellenfronten'))
            if len(x):ax.scatter(x,r*0,color='#9fb5c8',s=8,alpha=.55,zorder=3)
        ax.plot([sx],[0],'o',color=RED,ms=8,label='Quelle',zorder=6)
        ax.annotate('Quelle',(sx,0),xytext=(0,11),textcoords='offset points',ha='center',color=RED,fontsize=10)
        if p.mode!=3:
            ax.plot([bx],[0],'o',color=GREEN,ms=8,label='Empfänger',zorder=6)
            ax.annotate('Empfänger',(bx,0),xytext=(0,-19),textcoords='offset points',ha='center',color=GREEN,fontsize=10)
            # Wavefront spacing along both x-directions, measured directly on adjacent emitted circles.
            if self.showlambda.get() and self.showwave.get() and len(e)>=2:
                for sig,dy,col,lab in [(1,.34*half,BLUE,r'$\lambda_+$'),(-1,-.34*half,PURPLE,r'$\lambda_-$')]:
                    xx1=x[-2]+sig*r[-2];xx2=x[-1]+sig*r[-1]
                    if left<=xx1<=right and left<=xx2<=right:
                        ax.plot([xx1,xx1],[0,dy],color=col,lw=.7,ls=':');ax.plot([xx2,xx2],[0,dy],color=col,lw=.7,ls=':');ax.annotate('',(xx2,dy),(xx1,dy),arrowprops=dict(arrowstyle='<->',color=col,lw=1.3))
                        ax.annotate(lab,((xx1+xx2)/2,dy),xytext=(0,6 if sig>0 else -13),textcoords='offset points',ha='center',fontsize=10,color=col)
            if p.bv!=0:ax.annotate('',(bx+math.copysign(span*.06,p.bv),-.62*half),(bx,-.62*half),arrowprops=dict(arrowstyle='->',color=GREEN,lw=1.5))
        elif p.Ma==1:
            ax.annotate('Fronten treffen an der Quelle',xy=(sx,0),xytext=(0,-27),textcoords='offset points',ha='center',color=BLUE,fontsize=9)
        elif p.Ma>1 and t>0:
            co=cone(p,t);ax.add_collection(LineCollection(co,colors=BLUE,linewidths=2,linestyles='--',label='Mach-Kegel'));base=PI if p.direction>0 else 0.;theta=np.linspace(base,base-p.direction*p.mu,30);rad=span*.085;ax.plot(sx+rad*np.cos(theta),rad*np.sin(theta),color=BLUE,lw=1.5);mid=base-p.direction*p.mu/2;ax.text(sx+1.25*rad*math.cos(mid),1.25*rad*math.sin(mid),r'$\mu$',color=BLUE,fontsize=10,ha='center',va='center')
        if p.qv!=0:ax.annotate('',(sx+math.copysign(span*.06,p.qv),.60*half),(sx,.60*half),arrowprops=dict(arrowstyle='->',color=RED,lw=1.5))
        # Timeline: events, not a sampled waveform. No future event lines.
        at=self.ax_time;at.clear();self.axes(at,r'$t$ / ms','');at.set_title('Emittierte und empfangene Maxima' if p.mode!=3 else 'Emittierte Maxima (rein geometrischer Modus)',fontsize=12,color=NAVY,loc='left')
        a=arrivals(p,t);at.set_xlim(0,p.end*1000);at.set_ylim(-.48,1.48)
        at.yaxis.set_major_locator(FixedLocator([0,1] if p.mode!=3 else [1]));at.yaxis.set_major_formatter(FuncFormatter(lambda v,_:'Quelle' if round(v)==1 else 'Empfänger'))
        at.tick_params(axis='y',labelsize=9);at.axhline(1,color=GRID,lw=1)
        at.vlines(e*1000,.80,1.20,color=RED,lw=1.15,label='Emission')
        if p.mode!=3:
            at.axhline(0,color=GRID,lw=1);at.vlines(a*1000,-.20,.20,color=GREEN,lw=1.35,label='Ankunft')
            if len(a)>=2:
                at.annotate('',(a[-1]*1000,.32),(a[-2]*1000,.32),arrowprops=dict(arrowstyle='<->',color=GREEN,lw=1.2))
                at.annotate(r'$T_\mathrm{B}$',((a[-1]+a[-2])*500,.32),xytext=(0,5),textcoords='offset points',ha='center',color=GREEN,fontsize=9)
        else:at.text(.5,.2,'Keine gewöhnliche Empfangsfrequenz in diesem Modus',transform=at.transAxes,ha='center',color=MUTED,fontsize=10)
        at.axvline(t*1000,color=BLUE,lw=1.4,ls='--')
        # Separate exact model value from the count-based measurement.
        if p.mode!=3:
            fm=measured(p,t);fstr=mathnum(fm,2)+' Hz' if math.isfinite(fm) else '— (ab zwei Ankünften)'
            self.readout.set(r'$f_\mathrm{B}$ = '+mathnum(p.fB,2)+r' Hz (berechnet)   |   $f_\mathrm{B}$ = '+fstr+' (gemessen)'+'\n'+r'$\lambda_+$ = '+mathnum(p.lplus,3)+r' m ($+x$)   |   $\lambda_-$ = '+mathnum(p.lminus,3)+r' m ($-x$)')
            self.live.set(r'$t$ = '+mathnum(t*1000,2)+' ms  |  Emissionen: '+str(len(e))+'  |  Ankünfte: '+str(len(a))+'  |  Abstand: '+mathnum(max(0,bx-sx),2)+' m')
            self.formula.set(r'$\lambda_\pm=(c\mp v_\mathrm{Q})/f_0$'+'\n'+r'$f_\mathrm{B}=f_0\,(c-v_\mathrm{B})/(c-v_\mathrm{Q})$')
            self.remarks.set('Empfänger rechts von Quelle; Unterschall.\nVersuch endet vor einer Begegnung.\nTempo 1: 10 ms pro Sekunde. Kein Audio.')
        else:
            mus=mathnum(p.mu*180/PI,2)+'°' if math.isfinite(p.mu) else '—'
            self.readout.set(r'$\mathrm{Ma}$ = '+mathnum(p.Ma,2)+r'   |   $|v_\mathrm{Q}|$ = '+mathnum(abs(p.qv),1)+r' m/s   |   $\mu$ = '+mus)
            self.live.set(r'$t$ = '+mathnum(t*1000,2)+' ms  |  Emissionen: '+str(len(e))+'  |  '+('Mach-Kegel' if p.Ma>1 else 'Schallgeschwindigkeit' if p.Ma==1 else 'Unterschall'))
            self.formula.set(r'$\mathrm{Ma}=|v_\mathrm{Q}|/c$'+'\n'+r'$\sin\mu=c/|v_\mathrm{Q}|$'+'  (Ma > 1)')
            self.remarks.set('Geometrisches Modell, keine Stoßwellenphysik.\nKeine gewöhnliche Empfangsfrequenz.\nTempo 1: 10 ms pro Sekunde. Kein Audio.')
        if render:self.g.draw_idle()
        self.last_draw=t
    def tick(self):
        if self.closed:return
        self.clock.advance()
        if self.clock.running:
            if self.clock.t*.01>=self.p.end:
                self.clock.t=self.p.end/.01;self.clock.running=False;self.update_play()
                self.status.set('Versuch endet vor Begegnung der beiden Körper.' if self.p.end<TMAX-1e-10 else 'Zeitfenster beendet; Anfang oder Start für Wiederholung.')
            self.draw(render=False);self.g.draw()
        self.after_id=self.root.after(120,self.tick)
    def close(self):
        self.closed=True
        if self.after_id is not None:
            try:self.root.after_cancel(self.after_id)
            except Exception:pass
        self.root.destroy()

class ModelTests(unittest.TestCase):
    def assertClose(self,a,b,rtol=1e-10,atol=1e-12):np.testing.assert_allclose(a,b,rtol=rtol,atol=atol)
    def test_stationary(self):
        p=replace(Params(),vQ=0.);self.assertEqual(p.fB,p.f);self.assertClose(p.lplus,p.lambda0);self.assertClose(p.lminus,p.lambda0)
    def test_moving_source(self):
        for v in [-250,-50,0,50,250]:
            p=replace(Params(),vQ=v)
            self.assertClose(p.fB,p.f/(1-v/p.c));self.assertClose(p.lplus,(p.c-v)/p.f);self.assertClose(p.lminus,(p.c+v)/p.f)
    def test_moving_receiver(self):
        for v in [-250,-50,0,50,250]:
            p=replace(Params(),mode=1,vB=v)
            self.assertClose(p.fB,p.f*(1-v/p.c));self.assertClose(p.lplus,p.lambda0);self.assertClose(p.lminus,p.lambda0)
    def test_both_same_velocity(self):
        for v in [-200,0,200]:
            p=replace(Params(),mode=2,vQ=v,vB=v);self.assertClose(p.fB,p.f)
    def test_exact_emission_geometry(self):
        for mode in [0,1,2,3]:
            p=replace(Params(),mode=mode)
            t=p.end*.85;e,x,r=fronts(p,t)
            self.assertClose(np.diff(e),1/p.f);self.assertClose(x,p.qv*e);self.assertClose(r,p.c*(t-e))
    def test_lambda_from_front_geometry(self):
        for mode in [0,1,2]:
            p=replace(Params(),mode=mode);t=p.end*.8;e,x,r=fronts(p,t)
            self.assertClose(-np.diff(x+r),p.lplus);self.assertClose(np.diff(x-r),p.lminus)
    def test_exact_measured_arrivals(self):
        for mode in [0,1,2]:
            for vQ in [-250,-50,0,100,250]:
                for vB in [-250,-50,0,100,250]:
                    p=replace(Params(),mode=mode,vQ=vQ,vB=vB);a=arrivals(p,p.end)
                    self.assertTrue(np.all(a<=p.end+1e-12));self.assertTrue(np.all(np.diff(a)>0))
                    e=np.arange(len(a))/p.f;self.assertClose(D0+p.bv*a-p.qv*e,p.c*(a-e))
                    if len(a)>=2:self.assertClose(measured(p,p.end),p.fB)
    def test_crossing_prevention(self):
        p=replace(Params(),mode=2,vQ=250,vB=-250);self.assertLess(p.end,.02);self.assertGreater(D0+(p.bv-p.qv)*p.end,0)
    def test_mach_geometry(self):
        for ma in [.8,1,1.01,1.4,2]:
            for direction in [-1,1]:
                p=replace(Params(),mode=3,Ma=ma,direction=direction);self.assertTrue(math.isnan(p.fB));self.assertEqual(len(arrivals(p,.04)),0)
                c=cone(p,.04)
                if ma<=1:self.assertIsNone(c)
                else:
                    self.assertClose(math.sin(p.mu),1/ma)
                    for seg in c:
                        apex,tan=seg;self.assertClose(np.linalg.norm(tan),p.c*.04);self.assertClose(np.dot(tan,apex-tan),0)
    def test_sonic_front_touch(self):
        for direction in [-1,1]:
            p=replace(Params(),mode=3,Ma=1,direction=direction);_,x,r=fronts(p,.04);self.assertClose(x+direction*r,p.qv*.04)
    def test_invalid_params(self):
        for k,v in [('c',0),('f',0),('vQ',300),('vB',-300),('Ma',2.1),('mode',6),('direction',0),('f',float('nan'))]:
            with self.assertRaises(ValueError):replace(Params(),**{k:v})

def main():
    if '--test' in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
if __name__=='__main__':main()
