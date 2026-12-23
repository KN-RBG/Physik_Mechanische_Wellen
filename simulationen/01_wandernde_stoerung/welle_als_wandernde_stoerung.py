#!/usr/bin/env python3
"""MW01: mechanische Welle als wandernde Störung. Standalone Python/Tk/Matplotlib."""
from __future__ import annotations
import math,sys,time,unittest
from dataclasses import dataclass
import numpy as np
import tkinter as tk
from tkinter import ttk
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter, MultipleLocator
from matplotlib.patches import FancyArrowPatch
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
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


BG="#f5f7fa"; WHITE="#ffffff"; INK="#253946"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"; ORANGE="#b87520"; MUTED="#536477"; GRID="#dce4ec"
DX=.1; VISIBLE=12.; LENGTH=72.; MARKS=(3.,7.); MARKCOL=(RED,GREEN)
KINDS=("Einzelimpuls","Doppelimpuls","Harmonisch")
MODES=("Transversalwelle","Longitudinalwelle")
LIMITS={"amp":(.02,.10,.005),"c":(1.,4.,.1),"period":(1.5,4.,.1),"tempo":(.25,2.,.05)}

def fmt(v,d=3):
    if abs(v)<.5*10**(-d):v=0.
    return f"{v:.{d}f}".rstrip("0").rstrip(".").replace(".",",").replace("-","−") if d else str(round(v)).replace("-","−")
def parse(s):
    v=float(str(s).strip().replace(",",".").replace("−","-"))
    if not math.isfinite(v):raise ValueError("Keine endliche Zahl")
    return v

def source(t,p):
    """Boundary displacement and speed; smooth starts and finite pulses."""
    a,T=p.amp,p.period
    if t<0:return 0.,0.
    if p.kind==KINDS[2]:
        if t<T:
            r=math.sin(math.pi*t/(2*T))**2; dr=math.pi/(2*T)*math.sin(math.pi*t/T)
        else:r=1.;dr=0.
        w=2*math.pi/T
        return a*r*math.sin(w*t),a*(dr*math.sin(w*t)+r*w*math.cos(w*t))
    q=v=0.
    for start,sign in ([(0.,1.),(1.35*T,-1.)] if p.kind==KINDS[1] else [(0.,1.)]):
        z=(t-start)/T
        if 0.<z<1.:
            q+=sign*a*math.sin(math.pi*z)**2;v+=sign*a*math.pi/T*math.sin(2*math.pi*z)
    return q,v

@dataclass(frozen=True)
class Params:
    amp:float=.06
    c:float=2.
    period:float=2.
    kind:str=KINDS[0]
    mode:str=MODES[0]
    def __post_init__(self):
        for k in ("amp","c","period"):
            a,b,_=LIMITS[k];v=getattr(self,k)
            if not math.isfinite(v) or not a<=v<=b:raise ValueError("Ungültiger Parameterbereich")
        if self.kind not in KINDS or self.mode not in MODES:raise ValueError("Ungültiger Modus")
    @property
    def tmax(self):
        # Even the latest drive wave cannot return from the remote fixed end within the visible experiment.
        return max(2*VISIBLE/self.c,2.7*self.period+VISIBLE/self.c)
DEFAULT=Params()

class Wave:
    """Linear nearest-neighbor chain: ü_j=(c/dx)^2 (u_{j+1}-2u_j+u_{j-1})."""
    def __init__(self,p=DEFAULT,dx=DX,length=LENGTH,courant=.09):
        self.p=p;self.dx=dx;self.x=np.arange(round(length/dx)+1)*dx
        self.dt=courant*dx/p.c;self.n=0;self.t=0.
        self.u=np.zeros(len(self.x));self.v=np.zeros_like(self.u);self.acc=np.zeros_like(self.u)
        self.indices=np.rint(np.array(MARKS)/dx).astype(int);self.hist_t=[0.];self.hist_u=[self.u[self.indices].copy()]
        self.target=0.
    def step(self):
        dt=self.dt;self.n+=1;self.t=self.n*dt
        self.u[1:-1]+=self.v[1:-1]*dt+.5*self.acc[1:-1]*dt*dt
        self.u[0],self.v[0]=source(self.t,self.p)
        new=(self.p.c/self.dx)**2*(self.u[2:]-2*self.u[1:-1]+self.u[:-2])
        self.v[1:-1]+=.5*dt*(self.acc[1:-1]+new);self.acc[1:-1]=new
        if self.n%3==0:
            self.hist_t.append(self.t);self.hist_u.append(self.u[self.indices].copy())
    def advance(self,seconds):
        self.target=min(self.p.tmax,max(0.,self.target+seconds))
        while self.t+self.dt<=self.target+1e-12:self.step()
    def history(self):
        t=np.array(self.hist_t);u=np.array(self.hist_u)
        if t[-1]<self.t:return np.append(t,self.t),np.vstack([u,self.u[self.indices]])
        return t,u
    def energy(self, mass=1.):
        # Finite chain, actuator at j=0 excluded from kinetic energy.
        return .5*mass*(np.sum(self.v[1:-1]**2)+(self.p.c/self.dx)**2*np.sum(np.diff(self.u)**2))

class App:
    def __init__(self,root):
        self.root=root;setup_math_typography(root);self.p=DEFAULT;self.model=Wave(self.p)
        self.running=False;self.tempo=1.;self.last=time.monotonic();self.sync=False;self.job=None
        self.status=tk.StringVar(value="Bereit. Start: Anregung am linken Ende.")
        self.run_text=tk.StringVar(value="Start");self.kind=tk.StringVar(value=self.p.kind);self.mode=tk.StringVar(value=self.p.mode)
        self.read=tk.StringVar();self.theory=tk.StringVar()
        self.show_velocity=tk.BooleanVar(value=True);self.show_points=tk.BooleanVar(value=True)
        self.vars={};self.scales={};self.entries={}
        root.title("01 – Die Welle als wandernde Störung | Physik Kursstufe JG1/JG2")
        sw,sh=root.winfo_screenwidth(),root.winfo_screenheight()
        root.geometry(f"{min(1330,sw-32)}x{min(722,sh-40)}+10+10")
        root.minsize(min(1000,sw-25),min(645,sh-40));root.configure(bg=BG);root.columnconfigure(0,weight=1);root.rowconfigure(1,weight=1)
        st=ttk.Style(root);st.theme_use("clam")
        st.configure(".",font=(UI_FONT,10),foreground=INK);st.configure("TFrame",background=BG)
        st.configure("Card.TFrame",background=WHITE);st.configure("Card.TLabel",background=WHITE,foreground=INK)
        st.configure("TLabelframe",background=WHITE,foreground=INK);st.configure("TLabelframe.Label",font=(UI_FONT,12,"bold"),foreground="#203248",background=WHITE)
        st.configure("Card.TCheckbutton",background=WHITE);st.configure("Card.TRadiobutton",background=WHITE)
        st.configure("TButton",background="#eef5fa",padding=3);st.configure("Primary.TButton",background=BLUE,foreground=WHITE);st.map("Primary.TButton",background=[("active","#124a8b")])
        head=tk.Frame(root,bg=BG,padx=12,pady=8);head.grid(row=0,column=0,sticky="ew")
        tk.Label(head,text="01 – Die Welle als wandernde Störung",font=(UI_FONT,19,"bold"),bg=BG,fg="#203248",anchor="w").pack(fill="x")
        tk.Label(head,text="Kursstufe JG1/JG2 · Teilchen bewegen sich lokal, die Störung breitet sich aus",font=(UI_FONT,10),bg=BG,fg=MUTED,anchor="w").pack(fill="x")
        body=ttk.Frame(root,padding=(7,5));body.grid(row=1,column=0,sticky="nsew");body.columnconfigure(0,weight=0,minsize=340);body.columnconfigure(1,weight=1,minsize=570);body.rowconfigure(0,weight=1)
        left=ttk.Frame(body);left.grid(row=0,column=0,sticky="nsew",padx=(0,5));left.columnconfigure(0,weight=1);left.rowconfigure(2,weight=1)
        ctl=ttk.LabelFrame(left,text="Versuchseinstellungen",padding=6);ctl.grid(row=0,column=0,sticky="ew");ctl.columnconfigure(1,weight=1)
        ttk.Label(ctl,text="Wellenart",style="Card.TLabel").grid(row=0,column=0,sticky="w")
        self.mode_box=ttk.Combobox(ctl,textvariable=self.mode,values=MODES,state="readonly",width=18);self.mode_box.grid(row=0,column=1,columnspan=2,sticky="ew",pady=2);self.mode_box.bind("<<ComboboxSelected>>",self.selection)
        ttk.Label(ctl,text="Anregung",style="Card.TLabel").grid(row=1,column=0,sticky="w")
        self.kind_box=ttk.Combobox(ctl,textvariable=self.kind,values=KINDS,state="readonly",width=18);self.kind_box.grid(row=1,column=1,columnspan=2,sticky="ew",pady=2);self.kind_box.bind("<<ComboboxSelected>>",self.selection)
        self.time_label=tk.StringVar(value=r"Impulsdauer $\Delta t$ / s")
        for i,k in enumerate(("amp","c","period","tempo"),2):
            lo,hi,_=LIMITS[k];val=getattr(self.p,k) if k!="tempo" else self.tempo
            if k=="period":MathLabel(ctl,textvariable=self.time_label,style="Card.TLabel").grid(row=i,column=0,sticky="w")
            else:MathLabel(ctl,text={"amp":r"$\hat s$ / m","c":r"$c$ / m/s","tempo":"Tempo ×"}[k],style="Card.TLabel").grid(row=i,column=0,sticky="w")
            self.vars[k]=tk.StringVar(value=fmt(val));self.scales[k]=ttk.Scale(ctl,from_=lo,to=hi,value=val,command=lambda v,k=k:self.slider(k,v));self.scales[k].grid(row=i,column=1,sticky="ew",padx=4)
            self.entries[k]=ttk.Entry(ctl,textvariable=self.vars[k],justify="right",width=7);self.entries[k].grid(row=i,column=2,pady=2)
            self.entries[k].bind("<Return>",lambda ev,k=k:self.entry(k));self.entries[k].bind("<FocusOut>",lambda ev,k=k:self.entry(k))
        buttons=ttk.Frame(ctl,style="Card.TFrame");buttons.grid(row=6,column=0,columnspan=3,sticky="ew")
        for i in range(3):buttons.columnconfigure(i,weight=1)
        self.btn_run=ttk.Button(buttons,textvariable=self.run_text,command=self.toggle,style="Primary.TButton");self.btn_run.grid(row=0,column=0,sticky="ew",padx=1)
        self.btn_rewind=ttk.Button(buttons,text="Zum Anfang",command=self.rewind);self.btn_rewind.grid(row=0,column=1,sticky="ew",padx=1)
        self.btn_reset=ttk.Button(buttons,text="Startwerte",command=self.reset);self.btn_reset.grid(row=0,column=2,sticky="ew",padx=1)
        flags=ttk.Frame(ctl,style="Card.TFrame");flags.grid(row=7,column=0,columnspan=3,sticky="ew")
        self.velocity_check=ttk.Checkbutton(flags,text="Schnelle (Teilchen)",variable=self.show_velocity,command=self.draw,style="Card.TCheckbutton");self.velocity_check.pack(side="left")
        self.points_check=ttk.Checkbutton(flags,text="Ruhelagen",variable=self.show_points,command=self.draw,style="Card.TCheckbutton");self.points_check.pack(side="left")
        out=ttk.LabelFrame(left,text="Messwerte",padding=5);out.grid(row=1,column=0,sticky="ew",pady=(5,0))
        self.read_label=MathLabel(out,textvariable=self.read,style="Card.TLabel",size=10);self.read_label.pack(anchor="w")
        self.theory_label=MathLabel(out,textvariable=self.theory,style="Card.TLabel",size=10,color=GREEN);self.theory_label.pack(anchor="w")
        hints=ttk.LabelFrame(left,text="Physikalisches Modell",padding=6);hints.grid(row=2,column=0,sticky="nsew",pady=(5,0))
        hint=(
            "Elastisch gekoppelte Massepunkte.\n"
            "Kein Materietransport im linearen Modell.\n"
            "Langer Träger: keine sichtbare Reflexion."
        )
        self.hint_label=ttk.Label(hints,text=hint,style="Card.TLabel",justify="left");self.hint_label.pack(anchor="w")
        panel=ttk.LabelFrame(body,text="Wellenträger · Orts- und Zeitdiagramme",padding=3);panel.grid(row=0,column=1,sticky="nsew");panel.columnconfigure(0,weight=1);panel.rowconfigure(0,weight=1)
        self.fig=Figure(figsize=(5.5,4.0),dpi=100,facecolor=WHITE);self.axes=self.fig.subplots(3,1,gridspec_kw={"height_ratios":[1.05,1,1.05]})
        self.fig.subplots_adjust(left=.14,right=.925,bottom=.12,top=.94,hspace=.57)
        self.canvas=FigureCanvasTkAgg(self.fig,master=panel);self.canvas.get_tk_widget().configure(width=400,height=300);self.canvas.get_tk_widget().grid(row=0,column=0,sticky="nsew")
        self.canvas.mpl_connect("resize_event",lambda ev:self.canvas.draw_idle())
        ttk.Label(root,textvariable=self.status,background="#e6eef4",foreground=MUTED,padding=(8,4)).grid(row=2,column=0,sticky="ew")
        root.protocol("WM_DELETE_WINDOW",self.close);self.draw();self.schedule()
    def selection(self,_=None):
        self.p=Params(self.p.amp,self.p.c,self.p.period,self.kind.get(),self.mode.get());self.rewind()
    def slider(self,k,val):
        if not self.sync:self.set_parameter(k,float(val))
    def entry(self,k):
        if self.sync:return
        try:self.set_parameter(k,parse(self.vars[k].get()))
        except ValueError:
            self.sync=True;self.vars[k].set(fmt(self.tempo if k=="tempo" else getattr(self.p,k)));self.sync=False
            self.status.set("Ungültige Eingabe: Bitte einen Wert im angezeigten Reglerbereich wählen.")
    def set_parameter(self,k,value):
        lo,hi,step=LIMITS[k]
        if not lo<=value<=hi:raise ValueError()
        v=round(round(value/step)*step,6);self.sync=True
        self.vars[k].set(fmt(v));self.scales[k].set(v);self.sync=False
        if k=="tempo":self.tempo=v;return
        values={a:getattr(self.p,a) for a in ("amp","c","period","kind","mode")};values[k]=v
        p=Params(**values)
        if p!=self.p:self.p=p;self.rewind()
    def toggle(self):
        if self.model.target>=self.p.tmax:self.rewind()
        self.running=not self.running;self.run_text.set("Pause" if self.running else "Weiter");self.last=time.monotonic()
        self.status.set("Störung breitet sich aus." if self.running else "Simulation pausiert.")
    def rewind(self):
        self.running=False;self.model=Wave(self.p);self.run_text.set("Start");self.last=time.monotonic()
        self.status.set("Bereit. Start: Anregung am linken Ende.");self.draw()
    def reset(self):
        self.p=DEFAULT;self.tempo=1.;self.kind.set(DEFAULT.kind);self.mode.set(DEFAULT.mode);self.show_velocity.set(True);self.show_points.set(True)
        self.sync=True
        for k in self.vars:
            v=self.tempo if k=="tempo" else getattr(self.p,k);self.vars[k].set(fmt(v));self.scales[k].set(v)
        self.sync=False;self.rewind()
    def schedule(self):
        def tick():
            now=time.monotonic();dt=min(.2,max(0.,now-self.last));self.last=now
            if self.running:
                self.model.advance(dt*self.tempo);self.draw()
                if self.model.target>=self.p.tmax:
                    self.running=False;self.run_text.set("Start");self.status.set("Versuch beendet. Start wiederholt die Anregung.")
            self.job=self.root.after(55,tick)
        self.job=self.root.after(55,tick)
    def draw(self):
        p,m=self.p,self.model;long=p.mode==MODES[1];t=m.t
        a,b,d=self.axes
        for ax in self.axes:
            ax.clear();ax.tick_params(labelsize=9,colors=MUTED,pad=2)
            for s in ("top","right"):ax.spines[s].set_visible(False)
            for s in ("left","bottom"):ax.spines[s].set_color("#a7b6c3")
            ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,2)))
            ax.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt(y,2)))
        keep=m.x<=VISIBLE;xy=m.x[keep];u=m.u[keep];vel=m.v[keep];n=len(xy)
        xplot=xy+u if long else xy;yplot=np.zeros(n) if long else u
        # The carrier diagram uses physically scaled displacement. Velocity arrows are direction and relative length only.
        a.set_xlim(-.35,VISIBLE+.35);a.set_ylim(-.22,.25);a.set_yticks([]);a.spines["left"].set_visible(False)
        a.axhline(0,color=GRID,lw=1)
        if self.show_points.get():a.scatter(xy[::2],np.zeros(n)[::2],marker="|",s=30,color="#aab9c4",zorder=1)
        a.plot(xplot,yplot,color="#aab9c4",lw=1,zorder=2)
        a.scatter(xplot[::2],yplot[::2],s=11,color=BLUE,zorder=3)
        a.scatter([xplot[0]],[yplot[0]],s=45,color=ORANGE,zorder=5,label="Erreger")
        a.text(.03,-.175,"Erreger",ha="left",color=ORANGE,fontsize=9)
        for idx,c in zip(m.indices,MARKCOL):
            xx,yy=xplot[idx],yplot[idx];a.scatter([xx],[yy],s=49,color=c,zorder=6)
            a.text(xy[idx],-.175,rf"$x_{{{1 if idx==m.indices[0] else 2}}}$",ha="center",color=c,fontsize=10)
            vref=p.amp*2*math.pi/p.period
            if self.show_velocity.get() and abs(vel[idx])>.025*vref:
                # Visual arrows normalized by drive scale. Horizontal arrows draw in x units, vertical in s units.
                rel=max(-1.,min(1.,vel[idx]/vref))
                if long:
                    dx=.75*rel;start=(xx,.055);end=(xx+dx,.055)
                else:
                    dy=.09*rel;start=(xx,yy);end=(xx,yy+dy)
                a.add_patch(FancyArrowPatch(start,end,arrowstyle="-|>",mutation_scale=12,color=c,lw=2,zorder=7))
                a.text(end[0]+(.1 if not long else 0),end[1]+(.035 if long else 0),r"$\vec v$",color=c,fontsize=10,va="bottom" if long else "center",ha="center" if long else "left")
        a.add_patch(FancyArrowPatch((9.1,.19),(11.3,.19),arrowstyle="-|>",mutation_scale=13,color=BLUE,lw=2))
        a.text(10.2,.205,r"$\vec c$",ha="center",color=BLUE,fontsize=11)
        a.set_title("Longitudinal: Teilchen parallel zur Ausbreitung" if long else "Transversal: Teilchen senkrecht zur Ausbreitung",fontsize=11,loc="left",pad=4)
        a.set_xlabel(r"$x$ / m",labelpad=1,color=INK);a.set_xticks(np.arange(0,13,2))
        b.plot(xy,u,color=BLUE,lw=2,label=r"$s(x,t)$")
        for idx,c in zip(m.indices,MARKCOL):b.scatter([xy[idx]],[u[idx]],s=29,color=c,zorder=5)
        b.set(xlim=(0,VISIBLE),ylim=(-.115,.115),ylabel=r"$s$ / m",xlabel=r"$x$ / m");b.xaxis.set_major_locator(MultipleLocator(2));b.yaxis.set_major_locator(MultipleLocator(.05))
        b.grid(True,color=GRID,lw=.7);b.legend(loc="upper right",fontsize=9,framealpha=.9)
        tt,hh=m.history()
        for i,c in enumerate(MARKCOL):
            d.plot(tt,hh[:,i],color=c,lw=1.8,label=rf"$s_{i+1}(t)$")
            d.scatter([t],[m.u[m.indices[i]]],color=c,s=22,zorder=5)
            d.axvline(MARKS[i]/p.c,color=c,lw=.8,ls="--",alpha=.7)
        d.set(xlim=(0,p.tmax),ylim=(-.115,.115),ylabel=r"$s$ / m",xlabel=r"$t$ / s");d.yaxis.set_major_locator(MultipleLocator(.05));d.grid(True,color=GRID,lw=.7);d.legend(loc="upper right",fontsize=9,framealpha=.9,ncol=2)
        self.canvas.draw_idle()
        self.time_label.set(r"Periode $T$ / s" if p.kind==KINDS[2] else r"Impulsdauer $\Delta t$ / s")
        self.read.set(r"$t$ = "+fmt(t,2)+" s\n"+r"$s_1$ = "+fmt(m.u[m.indices[0]])+" m   "+r"$v_1$ = "+fmt(m.v[m.indices[0]])+" m/s\n"+r"$s_2$ = "+fmt(m.u[m.indices[1]])+" m   "+r"$v_2$ = "+fmt(m.v[m.indices[1]])+" m/s")
        self.theory.set(r"$x_1$ = 3 m   $x_2$ = 7 m"+"\n"+r"$x_1/c$ = "+fmt(MARKS[0]/p.c,2)+" s   "+r"$x_2/c$ = "+fmt(MARKS[1]/p.c,2)+" s\n"+(r"$\lambda\approx cT$ = "+fmt(p.c*p.period,2)+" m" if p.kind==KINDS[2] else "Gestrichelt: Laufzeit im Kontinuum."))
    def close(self):
        if self.job is not None:self.root.after_cancel(self.job)
        self.root.destroy()

class Tests(unittest.TestCase):
    def test_driver(self):
        for kind in KINDS:
            p=Params(kind=kind);self.assertEqual(source(0,p),(0.,0.))
            for t in np.linspace(.01,p.period*3,500):
                h=1e-6;u,v=source(t,p);self.assertAlmostEqual(v,(source(t+h,p)[0]-source(t-h,p)[0])/(2*h),delta=1e-7)
        p=Params();self.assertAlmostEqual(source(p.period/2,p)[0],p.amp)
        p=Params(kind=KINDS[1]);self.assertAlmostEqual(source(1.85*p.period,p)[0],-p.amp)
    def test_initial(self):
        m=Wave();self.assertEqual(m.energy(),0);self.assertTrue(np.all(m.u==0));self.assertTrue(np.all(m.v==0))
    def test_modes(self):
        ms=[Wave(Params(mode=k)) for k in MODES]
        for m in ms:m.advance(5.2)
        np.testing.assert_array_equal(ms[0].u,ms[1].u);np.testing.assert_array_equal(ms[0].v,ms[1].v)
    def test_delay(self):
        m=Wave();m.advance(1.)
        self.assertGreater(m.u[10],.005);self.assertLess(abs(m.u[m.indices[1]]),1e-8)
        m.advance(3.5);self.assertGreater(abs(m.u[m.indices[1]]),.002)
    def test_energy(self):
        m=Wave();m.advance(2.2);e=m.energy();m.advance(4.)
        self.assertLess(abs(m.energy()-e)/e,.002)
    def test_ranges(self):
        for a in (.02,.1):
            for c in (1.,4.):
                for T in (1.5,4.):
                    for kind in KINDS:
                        p=Params(a,c,T,kind);m=Wave(p);m.advance(p.tmax)
                        self.assertTrue(np.isfinite(m.u).all());self.assertLess(max(abs(m.u)),a*1.12)
                        self.assertGreater(np.min(np.diff(m.x+m.u)),.035)
                        self.assertLess(c*p.tmax,2*LENGTH-VISIBLE)
    def test_history(self):
        m=Wave();m.advance(5.);tt,z=m.history()
        self.assertEqual(tt[0],0);self.assertEqual(tt[-1],m.t)
        np.testing.assert_array_equal(z[-1],m.u[m.indices]);self.assertTrue(np.all(np.diff(tt)>0))
    def test_invalid(self):
        for args in ((.01,2,2),(.05,0,2),(.05,2,math.nan)):
            with self.assertRaises(ValueError):Params(*args)
        self.assertEqual(parse("0,18"),.18);self.assertEqual(fmt(-.25),"−0,25")
def main():
    if "--test" in sys.argv:
        r=unittest.TextTestRunner(verbosity=2).run(unittest.defaultTestLoader.loadTestsFromTestCase(Tests));raise SystemExit(0 if r.wasSuccessful() else 1)
    root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
