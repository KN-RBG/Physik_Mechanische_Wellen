#!/usr/bin/env python3
"""08 – Schallwellen und Eigenschwingungen von Luftsäulen | JG1/JG2.
Python 3, NumPy, Matplotlib, Tkinter. Eigenständig, ohne Internet.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math, sys, time, unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MaxNLocator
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


INK="#253946"; NAVY="#203248"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"
PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f5f7fa"; WHITE="#ffffff"
RHO=1.20
LIMITS={"L":(.3,2.,.01),"c":(300.,370.,1.),"f":(100.,1800.,10.),"n":(1.,8.,1.),"A":(0.,100.,1.),"probe":(0.,100.,1.),"speed":(.25,3.,.25)}
MODES=("Fortschreitende Welle","Luftsäule: Eigenschwingung")
ENDS=("Offen – offen","Geschlossen – geschlossen","Geschlossen – offen","Offen – geschlossen")
def fmt(v,n=3):
    v=float(v)
    if abs(v)<.5*10**(-n):v=0.
    return (f"{v:.{n}f}".rstrip("0").rstrip(".") if n else f"{v:.0f}").replace(".",",").replace("-","−")

@dataclass(frozen=True)
class Params:
    L:float=.60
    c:float=340.
    f:float=500.
    n:int=1
    A:float=20.
    probe:float=50.
    mode:int=0
    ends:int=0
    correction:bool=False
    def __post_init__(self):
        for k in ("L","c","f","n","A","probe"):
            v=getattr(self,k);lo,hi,_=LIMITS[k]
            if not math.isfinite(v) or not lo<=v<=hi:raise ValueError(k)
        if int(self.n)!=self.n or self.mode not in (0,1) or self.ends not in range(4):raise ValueError("Auswahl")
    @property
    def left_open(self):return self.ends in (0,3)
    @property
    def right_open(self):return self.ends in (0,2)
    @property
    def extra(self):return .015 if self.correction and self.mode else 0.
    @property
    def offset(self):return self.extra if self.left_open else 0.
    @property
    def Leff(self):return self.L+self.extra*(self.left_open+self.right_open)
    @property
    def harmonic(self):return 2*self.n-1 if self.left_open!=self.right_open else self.n
    @property
    def freq(self):
        if not self.mode:return self.f
        return self.harmonic*self.c/(4*self.Leff if self.left_open!=self.right_open else 2*self.Leff)
    @property
    def wavelength(self):return self.c/self.freq
    @property
    def omega(self):return 2*math.pi*self.freq
    @property
    def k(self):return self.omega/self.c
    @property
    def period(self):return 1/self.freq
    @property
    def amp(self):return self.A*1e-6
    @property
    def vhat(self):return self.amp*self.omega
    @property
    def phat(self):return RHO*self.c*self.vhat
    @property
    def xp(self):return self.L*self.probe/100
    @property
    def left(self):return -self.offset if self.mode else 0.
    @property
    def right(self):return self.L+(self.extra if self.mode and self.right_open else 0.)
DEFAULT=Params()
def fields(p,x,t):
    """Small-amplitude linear acoustics. x is equilibrium position, t seconds.
    Return displacement in m, particle velocity in m/s, excess pressure in Pa.
    """
    x=np.asarray(x,float);t=np.asarray(t,float)
    if not p.mode:
        phase=p.omega*t-p.k*x
        return p.amp*np.sin(phase),p.vhat*np.cos(phase),p.phat*np.cos(phase)
    a=p.k*(x+p.offset);b=p.omega*t
    shape,der=(np.cos(a),-np.sin(a)) if p.left_open else (np.sin(a),np.cos(a))
    return p.amp*shape*np.cos(b),-p.vhat*shape*np.sin(b),-p.phat*der*np.cos(b)
def nodes(p,kind):
    if not p.mode:return np.array([])
    # Determine nodes analytically in the effective column.
    zeros_sine=(not p.left_open) if kind=="v" else p.left_open
    off=0. if zeros_sine else .5
    x=(np.arange(30)+off)*math.pi/p.k-p.offset
    return np.clip(x[(x>=p.left-1e-10)&(x<=p.right+1e-10)],p.left,p.right)

class App:
    def __init__(self,root):
        import tkinter as tk
        from tkinter import ttk
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root;self.tk=tk;self.ttk=ttk;setup_math_typography(root)
        root.title("08 – Schallwellen und Eigenschwingungen von Luftsäulen")
        root.geometry("1326x722");root.minsize(1000,690);root.configure(bg=BG)
        
        style=ttk.Style(root);style.theme_use("clam");style.configure(".",font=(UI_FONT,10),foreground=INK)
        style.configure("TFrame",background=BG);style.configure("TLabelframe",background=BG)
        style.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground=NAVY,background=BG)
        style.configure("TLabel",background=BG);style.configure("TCheckbutton",background=BG)
        style.configure("Title.TLabel",font=(UI_FONT,19,"bold"),foreground=NAVY)
        style.configure("Sub.TLabel",font=(UI_FONT,10),foreground=MUTED)
        self.p=DEFAULT;self.speed=1.;self.t=0.;self.running=False;self.busy=False;self.job=None;self.last=0.
        self.vars={};self.scales={};self.entries={};self.labels={}
        ttk.Label(root,text="08 – Schallwellen und Eigenschwingungen von Luftsäulen",style="Title.TLabel",font=(UI_FONT,19,"bold")).pack(anchor="w",padx=12,pady=(5,0))
        ttk.Label(root,text="Kursstufe JG1/JG2 · Longitudinalwelle und ideale akustische Eigenschwingungen",style="Sub.TLabel",font=(UI_FONT,10)).pack(anchor="w",padx=12,pady=(0,5))
        self.status=tk.StringVar(value="Bereit");ttk.Label(root,textvariable=self.status,style="Sub.TLabel",anchor="w").pack(side="bottom",fill="x",padx=10,pady=2)
        body=ttk.Frame(root);body.pack(fill="both",expand=True,padx=7,pady=2);body.columnconfigure(1,weight=1);body.rowconfigure(0,weight=1)
        left=ttk.Frame(body,width=340);left.grid(row=0,column=0,sticky="nsw",padx=(0,7))
        modebox=ttk.LabelFrame(left,text="Versuch",padding=5);modebox.pack(fill="x")
        self.modevar=tk.StringVar(value=MODES[0])
        self.modebox=ttk.Combobox(modebox,values=MODES,state="readonly",textvariable=self.modevar,width=28);self.modebox.pack(fill="x");self.modebox.bind("<<ComboboxSelected>>",self.select_mode)
        self.endvar=tk.StringVar(value=ENDS[self.p.ends])
        self.endbox=ttk.Combobox(modebox,values=ENDS,state="disabled",textvariable=self.endvar,width=28);self.endbox.pack(fill="x",pady=3);self.endbox.bind("<<ComboboxSelected>>",self.select_ends)
        self.correct=tk.BooleanVar(value=False)
        self.corrbtn=ttk.Checkbutton(modebox,text="Endkorrektur: 1,5 cm je offenem Ende",variable=self.correct,command=self.change_correction);self.corrbtn.pack(anchor="w");self.corrbtn.state(["disabled"])
        par=ttk.LabelFrame(left,text="Versuchsparameter",padding=5);par.pack(fill="x");par.columnconfigure(1,weight=1)
        for i,(k,lbl) in enumerate([("L",r"$L$ / m"),("c",r"$c$ / (m/s)"),("f",r"$f$ / Hz"),("n",r"Mode $n$"),("A",r"$\hat\xi$ / μm"),("probe",r"Messort / %"),("speed","Tempo / ×")]):
            lo,hi,step=LIMITS[k];self.labels[k]=MathLabel(par,text=lbl,size=10);self.labels[k].grid(row=i,column=0,sticky="w",pady=1)
            var=tk.StringVar(value=fmt(getattr(self.p,k) if k!="speed" else self.speed));self.vars[k]=var
            slider=ttk.Scale(par,from_=lo,to=hi,length=158,command=lambda raw,k=k:self.slider(k,raw));slider.grid(row=i,column=1,sticky="ew",padx=3,pady=1);slider.set(float(var.get().replace(",",".")));self.scales[k]=slider
            entry=ttk.Entry(par,width=7,justify="right",textvariable=var);entry.grid(row=i,column=2,sticky="e",pady=1);entry.bind("<Return>",lambda ev,k=k:self.commit(k));entry.bind("<FocusOut>",lambda ev,k=k:self.commit(k));self.entries[k]=entry
        btnbox=ttk.LabelFrame(left,text="Animation",padding=5);btnbox.pack(fill="x")
        btns=ttk.Frame(btnbox);btns.pack(fill="x")
        self.playbtn=ttk.Button(btns,text="Start",command=self.play);self.playbtn.pack(side="left",expand=True,fill="x")
        self.rewindbtn=ttk.Button(btns,text="Anfang",command=self.rewind);self.rewindbtn.pack(side="left",expand=True,fill="x",padx=3)
        self.resetbtn=ttk.Button(btns,text="Startwerte",command=self.reset);self.resetbtn.pack(side="left",expand=True,fill="x")
        ttk.Label(btnbox,text="Zeitlupe: 1 s = 1 Periode bei Tempo 1",style="Sub.TLabel").pack(anchor="w")
        self.envelopes=tk.BooleanVar(value=True)
        self.envbtn=ttk.Checkbutton(btnbox,text="Knoten und Hüllkurven (Luftsäule)",variable=self.envelopes,command=self.render);self.envbtn.pack(anchor="w")
        infobox=ttk.LabelFrame(left,text="Physikalische Größen",padding=5);infobox.pack(fill="x")
        self.info=tk.StringVar(value=" ");self.infolabel=MathLabel(infobox,textvariable=self.info,size=10);self.infolabel.pack(anchor="w")
        self.live=tk.StringVar(value=" ");self.livelabel=MathLabel(infobox,textvariable=self.live,size=9);self.livelabel.pack(anchor="w",pady=(4,0))
        graph=ttk.Frame(body);graph.grid(row=0,column=1,sticky="nsew")
        self.fig=Figure(figsize=(8,6),dpi=100,facecolor=WHITE);self.fig.subplots_adjust(left=.095,right=.93,top=.93,bottom=.12,hspace=.64,wspace=.31)
        gs=self.fig.add_gridspec(3,2,height_ratios=[.85,1.,1.])
        self.ap=self.fig.add_subplot(gs[0,:]);self.axp=self.fig.add_subplot(gs[1,0]);self.axv=self.fig.add_subplot(gs[1,1]);self.atp=self.fig.add_subplot(gs[2,0]);self.atv=self.fig.add_subplot(gs[2,1])
        self.canvas=FigureCanvasTkAgg(self.fig,master=graph);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.root.protocol("WM_DELETE_WINDOW",self.close)
        self.sync();self.render()
    def sync(self):
        self.busy=True
        for k,v in self.vars.items():
            value=self.speed if k=="speed" else getattr(self.p,k);v.set(fmt(value));self.scales[k].set(value)
            enabled=not ((k=="f" and self.p.mode) or (k=="n" and not self.p.mode))
            for w in (self.scales[k],self.entries[k]):w.state(["!disabled"] if enabled else ["disabled"])
            for w in (self.labels[k],self.scales[k],self.entries[k]):
                if enabled:w.grid()
                else:w.grid_remove()
        self.endvar.set(ENDS[self.p.ends]);self.endbox.configure(state="readonly" if self.p.mode else "disabled")
        self.modevar.set(MODES[self.p.mode]);self.correct.set(self.p.correction);self.corrbtn.state(["!disabled"] if self.p.mode and (self.p.left_open or self.p.right_open) else ["disabled"])
        self.envbtn.state(["!disabled"] if self.p.mode else ["disabled"])
        self.busy=False
    def slider(self,k,raw):
        if self.busy or k not in self.entries:return
        lo,hi,step=LIMITS[k];v=min(hi,max(lo,lo+round((float(raw)-lo)/step)*step))
        self.set(k,v)
    def commit(self,k):
        if self.busy or self.entries[k].instate(["disabled"]):return
        try:
            v=float(self.vars[k].get().replace(",",".").replace("−","-"));lo,hi,_=LIMITS[k]
            if not math.isfinite(v) or not lo<=v<=hi or (k=="n" and v!=int(v)):raise ValueError
        except ValueError:
            self.sync();self.status.set("Ungültige Eingabe – zulässigen Bereich beachten.");return
        self.set(k,v)
    def set(self,k,v):
        if k=="speed":
            self.speed=v;self.sync();return
        if k=="n":v=int(v)
        if v==getattr(self.p,k):self.sync();return
        self.p=replace(self.p,**{k:v})
        if k!="probe":self.stop();self.t=0.
        self.sync();self.render()
    def select_mode(self,*_):
        self.p=replace(self.p,mode=MODES.index(self.modevar.get()));self.stop();self.t=0.;self.sync();self.render()
    def select_ends(self,*_):
        self.p=replace(self.p,ends=ENDS.index(self.endvar.get()));self.stop();self.t=0.;self.sync();self.render()
    def change_correction(self):
        self.p=replace(self.p,correction=self.correct.get());self.stop();self.t=0.;self.sync();self.render()
    def stop(self):
        self.running=False
        if self.job is not None:self.root.after_cancel(self.job);self.job=None
        self.playbtn.configure(text="Start")
    def play(self):
        if self.running:self.stop();return
        if self.t>=3*self.p.period:self.t=0.
        self.running=True;self.last=time.monotonic();self.playbtn.configure(text="Pause");self.tick()
    def tick(self):
        self.job=None
        if not self.running:return
        now=time.monotonic();self.t=min(3*self.p.period,self.t+(now-self.last)*self.speed*self.p.period);self.last=now
        self.render(synchronous=True)
        if self.t>=3*self.p.period:self.stop()
        else:self.job=self.root.after(55,self.tick)
    def rewind(self):self.stop();self.t=0.;self.render()
    def reset(self):
        self.stop();self.p=DEFAULT;self.t=0.;self.speed=1.;self.envelopes.set(True);self.sync();self.render()
    def close(self):self.stop();self.root.destroy()
    def axis(self,a,title,xlabel,ylabel,xlim,ylim):
        a.clear();a.set_title(title,fontsize=10,color=NAVY,pad=3);a.set_xlim(xlim);a.set_ylim(ylim);a.set_xlabel(xlabel,fontsize=9,labelpad=1);a.set_ylabel(ylabel,fontsize=9,labelpad=2);a.grid(True,color=GRID,lw=.6)
        a.spines[['top','right']].set_visible(False);a.tick_params(labelsize=8,colors=INK,pad=2)
        for ax in [a.xaxis,a.yaxis]:ax.set_major_locator(MaxNLocator(5));ax.set_major_formatter(FuncFormatter(lambda v,pos:fmt(v,2)))
    def render(self,synchronous=False):
        p=self.p;t=self.t;X=np.linspace(p.left,p.right,600);xx=np.linspace(0,p.L,61)
        s,v,pr=fields(p,X,t);xp=p.xp
        # Amplified illustrative particle motion. Factor adapts to wavelength,
        # so the illustrative displacement gradient remains below 0.6.
        mag=min(4000.,.50/max(p.k*p.amp,1e-30),.065*p.L/max(p.amp,1e-30));d,_,pressure=fields(p,xx,t)
        key=(p,self.envelopes.get())
        static=key!=getattr(self,"_render_key",None)
        colors=np.clip(pressure/max(p.phat,1e-12),-1,1)
        offsets=np.column_stack((np.tile(xx+mag*d,3),np.repeat([-.30,0,.30],len(xx))))
        pscale=max(p.phat,.1);vscale=max(p.vhat*1000,.1)
        if static:
            self._render_key=key
            self.ap.clear();self.ap.set_title("Teilchenbewegung parallel zur Ausbreitung • Auslenkung vergrößert",fontsize=10,color=NAVY,pad=4)
            self.ap.set_xlim(p.left-.08*p.L,p.right+.08*p.L);self.ap.set_ylim(-.9,1.05);self.ap.axis("off")
            self.ap.hlines([-.50,.50],0,p.L,color=MUTED,lw=1.4)
            if p.mode:
                for x,opened in ((0,p.left_open),(p.L,p.right_open)):
                    if not opened:self.ap.vlines(x,-.52,.52,color=INK,lw=4)
                    else:self.ap.text(x,.76,"offen",ha="center",va="center",fontsize=8,color=MUTED)
                if p.correction:
                    for x in (p.left,p.right):
                        if x not in (0,p.L):self.ap.axvline(x,color=MUTED,ls="--",lw=1,alpha=.7)
            else:self.ap.annotate("Ausbreitung",xy=(.95*p.L,.75),xytext=(.66*p.L,.75),arrowprops={"arrowstyle":"->","color":MUTED},color=MUTED,fontsize=8,va="center")
            self.ap.axvline(xp,color=PURPLE,lw=1.2,ls="--",alpha=.7)
            self.particles=self.ap.scatter(offsets[:,0],offsets[:,1],c=np.tile(colors,3),cmap="coolwarm",vmin=-1,vmax=1,s=11,zorder=3)
            self.ap.text(.02*p.L,-.75,"Blau: Verdünnung  ·  Rot: Verdichtung",fontsize=8,color=MUTED)
            self.ap.text(.98*p.L,-.75,"Messort: violett",ha="right",fontsize=8,color=PURPLE)
            self.axis(self.axp,"Schalldruck im Ort",r"$x$ / m",r"$\Delta p$ / Pa",(p.left,p.right),(-1.12*pscale,1.12*pscale))
            self.axis(self.axv,"Schnelle im Ort",r"$x$ / m",r"$v$ / (mm/s)",(p.left,p.right),(-1.12*vscale,1.12*vscale))
            self.spacep,=self.axp.plot(X,pr,color=RED,lw=2);self.spacev,=self.axv.plot(X,v*1000,color=GREEN,lw=2)
            for a,k in [(self.axp,"p"),(self.axv,"v")]:
                a.axvline(xp,color=PURPLE,ls="--",lw=1)
                if p.mode and self.envelopes.get():
                    for x in nodes(p,k):a.axvline(x,color=MUTED,ls=":",lw=.8)
                    aa=p.k*(X+p.offset);shape=np.cos(aa) if p.left_open else np.sin(aa);der=-np.sin(aa) if p.left_open else np.cos(aa)
                    env=abs(der)*p.phat if k=="p" else abs(shape)*p.vhat*1000
                    a.plot(X,env,color=MUTED,ls="--",lw=.8);a.plot(X,-env,color=MUTED,ls="--",lw=.8)
                if p.mode and p.correction:
                    for x in (0,p.L):a.axvline(x,color=INK,lw=.7)
            self.axis(self.atp,"Schalldruck am Messort",r"$t$ / ms",r"$\Delta p$ / Pa",(0,3*p.period*1000),(-1.12*pscale,1.12*pscale))
            self.axis(self.atv,"Schnelle am Messort",r"$t$ / ms",r"$v$ / (mm/s)",(0,3*p.period*1000),(-1.12*vscale,1.12*vscale))
            self.timep,=self.atp.plot([],[],color=RED,lw=2);self.timev,=self.atv.plot([],[],color=GREEN,lw=2)
            self.pointp,=self.atp.plot([],[],"o",color=RED,ms=4);self.pointv,=self.atv.plot([],[],"o",color=GREEN,ms=4)
        self.particles.set_offsets(offsets);self.particles.set_array(np.tile(colors,3))
        self.spacep.set_ydata(pr);self.spacev.set_ydata(v*1000)
        T=np.linspace(0,t,max(2,int(300*t/p.period)+2));_,vp,pp=fields(p,xp,T)
        self.timep.set_data(T*1000,pp);self.timev.set_data(T*1000,vp*1000)
        self.pointp.set_data([T[-1]*1000],[pp[-1]]);self.pointv.set_data([T[-1]*1000],[vp[-1]*1000])
        info=f"$f$ = {fmt(p.freq,2)} Hz   $\\lambda$ = {fmt(p.wavelength)} m\n$T$ = {fmt(p.period*1000)} ms   $L$ = {fmt(p.L)} m"
        if p.mode:
            info+=f"\n$L_\\mathrm{{eff}}$ = {fmt(p.Leff)} m  •  Mode {p.n}"
            info+="\n"+(r"$\lambda_n=4L_\mathrm{eff}/(2n-1)$" if p.left_open!=p.right_open else r"$\lambda_n=2L_\mathrm{eff}/n$")
        else:info+=r"\n$\lambda=c/f$ • $\Delta p=\rho c v$".replace(r"\n","\n")
        if self.info.get()!=info:self.info.set(info)
        _,vv,ps=fields(p,xp,t)
        self.live.set(f"$t$ = {fmt(t*1000)} ms   $x$ = {fmt(xp)} m\n$\\Delta p$ = {fmt(ps)} Pa   $v$ = {fmt(vv*1000,2)} mm/s")
        self.status.set("Ideale freie Eigenmode (keine erzwungene Resonanz). Gestrichelt: Hülle; gepunktet: Knoten." if p.mode else "Fortschreitende harmonische Welle. Druck und Schnelle sind in Phase. Teilchen schwingen längs.")
        if synchronous:self.canvas.draw()
        else:self.canvas.draw_idle()

if __name__=="__main__":
    if "--test" in sys.argv:
        class Check(unittest.TestCase):
            def test_wave(self):
                p=DEFAULT;s,v,pr=fields(p,0,0);self.assertAlmostEqual(s,0);self.assertAlmostEqual(pr,RHO*p.c*v)
            def test_bc(self):
                for en in range(4):
                    for n in range(1,9):
                        for cor in [False,True]:
                            p=replace(DEFAULT,mode=1,ends=en,n=n,correction=cor)
                            for x,isopen in [(p.left,p.left_open),(p.right,p.right_open)]:
                                for t in (0,.25*p.period,.37*p.period):
                                    s,v,pr=fields(p,x,t)
                                    self.assertAlmostEqual(pr if isopen else v,0,places=9)
            def test_freq(self):
                p=replace(DEFAULT,mode=1,ends=2);self.assertAlmostEqual(p.freq,340/2.4)
                p=replace(p,ends=0,correction=True);self.assertAlmostEqual(p.Leff,.63)
            def test_nodes(self):
                for e in range(4):
                    p=replace(DEFAULT,mode=1,ends=e,n=8)
                    self.assertTrue(np.allclose(fields(p,nodes(p,"p"),0)[2],0))
                    self.assertTrue(np.allclose(fields(p,nodes(p,"v"),p.period/4)[1],0))
            def test_zero(self):
                for mode in [0,1]:
                    p=replace(DEFAULT,A=0,mode=mode)
                    self.assertTrue(np.allclose(fields(p,[0,.1],[0,.001]),0))
        unittest.main(argv=[sys.argv[0]])
    else:
        import tkinter as tk
        root=tk.Tk();App(root);root.mainloop()
