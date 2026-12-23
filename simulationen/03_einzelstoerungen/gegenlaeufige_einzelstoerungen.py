#!/usr/bin/env python3
"""MW03 – Überlagerung gegenläufiger Einzelstörungen.
Python 3, NumPy, Matplotlib, Tkinter. --test: Modelltests ohne GUI.
Idealer eindimensionaler Träger ohne Dämpfung oder Reflexion.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math
import time
import sys
import unittest
from types import SimpleNamespace
import tkinter as tk
from tkinter import ttk
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.ticker import FuncFormatter, MaxNLocator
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


INK="#253946"; BLUE="#246da3"; RED="#ba3b42"; GREEN="#21815e"; PURPLE="#805ca4"; GREY="#7a8791"; GRID="#e0e6ea"; BG="#f2f6f9"; WHITE="#ffffff"
L=20.
@dataclass(frozen=True)
class Params:
    A1:float=4. # cm
    A2:float=4.
    b1:float=3. # m, full compact pulse width
    b2:float=3.
    x1:float=4. # initial centers m
    x2:float=16.
    c:float=1.
    tempo:float=1.
    xp:float=10.
    sign1:int=1
    sign2:int=1
    def __post_init__(self):
        specs={"A1":(0,8),"A2":(0,8),"b1":(.6,4),"b2":(.6,4),"x1":(2,8),"x2":(12,18),"c":(.5,4),"tempo":(.1,2),"xp":(0,L)}
        for k,(lo,hi) in specs.items():
            n=getattr(self,k)
            if not math.isfinite(n) or not lo<=n<=hi:raise ValueError("Außerhalb des Bereichs.")
        if self.sign1 not in (1,-1) or self.sign2 not in (1,-1):raise ValueError("Vorzeichen ±1 erforderlich.")
    @property
    def end(self):return max(L-self.x1+self.b1/2,self.x2+self.b2/2)/self.c
    @property
    def crossing(self):return (self.x2-self.x1)/(2*self.c)

def pulse(u,A,b):
    """u in m, signed A in cm, full width b in m. Returns s [cm], ds/du [cm/m]."""
    u=np.asarray(u,dtype=float);phase=2*np.pi*u/b
    active=np.abs(u)<b/2
    return np.where(active,A/2*(1+np.cos(phase)),0.),np.where(active,-A*np.pi/b*np.sin(phase),0.)

def model(p,x,t):
    """Analytic traveling profiles and local transverse velocity [cm/s]."""
    x=np.asarray(x,dtype=float);t=np.asarray(t,dtype=float)
    u1=x-p.x1-p.c*t;u2=x-p.x2+p.c*t
    s1,d1=pulse(u1,p.sign1*p.A1,p.b1);s2,d2=pulse(u2,p.sign2*p.A2,p.b2)
    v1=-p.c*d1;v2=p.c*d2
    return dict(s1=s1,s2=s2,s=s1+s2,v1=v1,v2=v2,v=v1+v2)

def encounter(p,t):
    if p.A1==0 or p.A2==0:return "Nur eine oder keine sichtbare Einzelstörung."
    gap=p.x2-p.x1-2*p.c*t; reach=(p.b1+p.b2)/2
    if gap>=reach:return "Vor der Begegnung: Beide Störungen laufen aufeinander zu."
    if gap<=-reach:return "Nach der Begegnung: Beide Einzelprofile laufen unverändert weiter."
    return "Überlagerung: Die Auslenkungen addieren sich an jedem Ort."

def fmt(x,d=2):
    x=float(x)
    if abs(x)<1e-12:return "0"
    if abs(x)<10**(-d) or abs(x)>=1e5:
        e=math.floor(math.log10(abs(x)))
        z=fmt(x/10**e,d)
        return z+" · 10"+str(e).translate(str.maketrans("-0123456789","⁻⁰¹²³⁴⁵⁶⁷⁸⁹"))
    return (f"{x:.{d}f}".rstrip("0").rstrip(".") if d else f"{x:.0f}").replace(".",",").replace("-","−")

def fmt_math(x,d=2):
    x=float(x)
    if abs(x)<1e-12:return "0"
    if abs(x)<10**(-d) or abs(x)>=1e5:
        e=math.floor(math.log10(abs(x)));return fmt(x/10**e,d)+r" $\cdot 10^{"+str(e)+"}$"
    return fmt(x,d)

def parse(s):
    v=float(str(s).replace("−","-").replace(",",".").strip())
    if not math.isfinite(v):raise ValueError("Nur endliche Zahlen erlaubt.")
    return v

class App:
    specs=(("A1",r"Amplitude $\hat{s}_1$ / cm",0,8,.1,1),("b1",r"Breite $b_1$ / m",.6,4,.1,1),("x1",r"Startort $x_{1,0}$ / m",2,8,.1,1),
           ("A2",r"Amplitude $\hat{s}_2$ / cm",0,8,.1,1),("b2",r"Breite $b_2$ / m",.6,4,.1,1),("x2",r"Startort $x_{2,0}$ / m",12,18,.1,1),
           ("c",r"Ausbreitung $c$ / (m/s)",.5,4,.1,1),("tempo","Tempo ×",.1,2,.1,1),("xp",r"Messort $x_\mathrm{P}$ / m",0,L,.1,1))
    def __init__(self,root):
        setup_math_typography(root);self.root=root;self.p=Params();self.t=0.;self.running=False;self.last=time.monotonic();self.sync=False
        root.title("MW03 – Überlagerung gegenläufiger Einzelstörungen")
        root.geometry("1320x716");root.minsize(1000,645);root.configure(bg=BG)
        sty=ttk.Style(root);sty.theme_use("clam");sty.configure("TFrame",background=BG);sty.configure("TLabel",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TButton",font=(UI_FONT,10));sty.configure("TCheckbutton",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TRadiobutton",background=BG,foreground=INK,font=(UI_FONT,10));sty.configure("TEntry",font=(UI_FONT,10))
        head=tk.Frame(root,bg="#f5f7fa");head.pack(fill="x")
        tk.Label(head,text="MW03  Überlagerung gegenläufiger Einzelstörungen",fg="#203248",bg="#f5f7fa",font=(UI_FONT,18,"bold"),padx=10,pady=8,anchor="w").pack(side="left")
        tk.Label(head,text="Kursstufe JG1/JG2",fg="#536477",bg="#f5f7fa",font=(UI_FONT,10),padx=10).pack(side="right")
        ctl=ttk.Frame(root,padding=(10,3))
        for i in range(3):ctl.columnconfigure(i,weight=1)
        self.vars={};self.entries={};self.scales={};self.signvars={};self.signbuttons={}
        for i,(name,col) in enumerate((("Einzelstörung 1   →",BLUE),("Einzelstörung 2   ←",RED),("Ausbreitung und Beobachtung",INK))):
            group=ttk.Frame(ctl,padding=(6,0));group.grid(row=0,column=i,sticky="nsew");group.columnconfigure(1,weight=1)
            tk.Label(group,text=name,bg=BG,fg=col,font=(UI_FONT,11,"bold"),anchor="w").grid(row=0,column=0,columnspan=3,sticky="w")
            for j,(k,label,lo,hi,step,d) in enumerate(self.specs[i*3:i*3+3]):
                MathLabel(group,text=label,size=10,color=INK).grid(row=j+1,column=0,sticky="w",padx=(0,5))
                v=tk.DoubleVar(value=getattr(self.p,k));self.vars[k]=v
                sc=ttk.Scale(group,from_=lo,to=hi,variable=v,command=lambda val,key=k:self.slider(key,val));sc.grid(row=j+1,column=1,sticky="ew",pady=2);self.scales[k]=sc
                en=ttk.Entry(group,width=6,justify="right",font=(UI_FONT,10));en.insert(0,fmt(getattr(self.p,k),d));en.grid(row=j+1,column=2,padx=(4,0));self.entries[k]=en
                en.bind("<Return>",lambda ev,key=k:self.commit(key));en.bind("<FocusOut>",lambda ev,key=k:self.commit(key))
            if i<2:
                key=f"sign{i+1}";v=tk.IntVar(value=1);self.signvars[key]=v
                frame=ttk.Frame(group);frame.grid(row=4,column=0,columnspan=3,sticky="w",pady=(2,0))
                for label,a in (("Berg",1),("Tal",-1)):
                    b=ttk.Radiobutton(frame,text=label,value=a,variable=v,command=lambda k=key:self.change(k,self.signvars[k].get()));b.pack(side="left",padx=(0,9));self.signbuttons[(key,a)]=b
        bar=ttk.Frame(root,padding=(10,3))
        self.play=ttk.Button(bar,text="Start",command=self.toggle,width=9);self.play.pack(side="left",padx=(4,5))
        self.begin=ttk.Button(bar,text="Anfang",command=self.rewind,width=10);self.begin.pack(side="left",padx=5)
        self.resetbut=ttk.Button(bar,text="Zurücksetzen",command=self.reset,width=14);self.resetbut.pack(side="left",padx=5)
        self.timevar=tk.DoubleVar(value=0.);self.timescale=ttk.Scale(bar,from_=0,to=self.p.end,variable=self.timevar,command=self.scrub);self.timescale.pack(side="left",fill="x",expand=True,padx=8)
        self.time_text=tk.StringVar(value=r"$t$ = 0 s");time_box=ttk.Frame(bar,width=125,height=24);time_box.pack(side="right",fill="y");time_box.pack_propagate(False);MathLabel(time_box,textvariable=self.time_text,size=10,color=INK).pack(side="left")
        row=ttk.Frame(root,padding=(10,3));self.vis={};self.checks={}
        for key,label in (("s1","Einzelstörung 1"),("s2","Einzelstörung 2"),("s","Überlagerung"),("point","Beobachtungspunkt")):
            v=tk.BooleanVar(value=True);self.vis[key]=v;b=ttk.Checkbutton(row,text=label,variable=v,command=self.update);b.pack(side="left",padx=5);self.checks[key]=b
        self.status=ttk.Label(row,text="",foreground=RED);self.status.pack(side="right",padx=4)
        self.read_frame=ttk.Frame(root,padding=(11,3));self.readvar=tk.StringVar();MathLabel(self.read_frame,textvariable=self.readvar,size=10,color=INK).pack(side="left")
        self.msg=ttk.Label(root,text="",font=(UI_FONT,10),padding=(11,4))
        row.pack(side="bottom",fill="x");bar.pack(side="bottom",fill="x");ctl.pack(side="bottom",fill="x");self.read_frame.pack(side="bottom",fill="x");self.msg.pack(side="bottom",fill="x")
        self.figure=Figure(figsize=(12,4),dpi=100,facecolor=WHITE);self.ax=self.figure.add_subplot(111)
        self.figure.subplots_adjust(left=.085,right=.97,bottom=.15,top=.78)
        self.canvas=FigureCanvasTkAgg(self.figure,master=root);self.canvas.get_tk_widget().pack(side="top",fill="both",expand=True,padx=8,pady=(5,2))
        self.canvas.mpl_connect("button_press_event",self.plot_click)
        self.x=np.linspace(0,L,2401);self.build_plot();self.update();root.after(70,self.fit_canvas);root.after(35,self.tick)
    def fit_canvas(self):
        # Tk/Matplotlib may adjust DPI just after the first Configure event.
        w=self.canvas.get_tk_widget().winfo_width();h=self.canvas.get_tk_widget().winfo_height()
        if w>100 and h>80 and (abs(self.figure.bbox.width-w)>1.1 or abs(self.figure.bbox.height-h)>1.1):
            self.canvas.resize(SimpleNamespace(width=w,height=h))
    def build_plot(self):
        ax=self.ax;ax.set_xlim(0,L);ax.set_xlabel(r"Ort $x$ / m",color=INK);ax.set_ylabel(r"Auslenkung $s$ / cm",color=INK)
        ax.set_title("Räumliche Auslenkung der überlagerten Einzelstörungen",loc="left",fontsize=12,fontweight="bold",color=INK,pad=32)
        ax.spines[["top","right"]].set_visible(False);ax.grid(color=GRID,linewidth=.7);ax.axhline(0,color=GREY,lw=.9)
        ax.xaxis.set_major_locator(MaxNLocator(10));ax.yaxis.set_major_locator(MaxNLocator(7))
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt_math(x,2)));ax.yaxis.set_major_formatter(FuncFormatter(lambda y,pos:fmt_math(y,2)))
        self.lines={};self.dots={}
        for k,c,style,w,label in (("s1",BLUE,(0,(5,3)),1.6,r"$s_1$ (nach rechts)"),("s2",RED,(4,(5,3)),1.6,r"$s_2$ (nach links)"),("s",GREEN,"-",3.0,r"$s=s_1+s_2$")):
            self.lines[k],=ax.plot([],[],color=c,linestyle=style,lw=w,label=label,zorder=3 if k=="s" else 4)
            self.dots[k],=ax.plot([],[],"o",color=c,markersize=5,zorder=6)
        self.marker=ax.axvline(self.p.xp,color=PURPLE,linestyle=":",lw=1.5,zorder=5)
        self.markerlabel=ax.text(self.p.xp,.78,r"$x_\mathrm{P}$",color=PURPLE,va="top",ha="center",transform=ax.get_xaxis_transform(),fontsize=10)
        ax.legend(loc="lower center",bbox_to_anchor=(.5,1.015),ncol=3,fontsize=10,framealpha=.95,borderaxespad=0.)
    def plot_click(self,e):
        if e.inaxes is self.ax and e.xdata is not None and e.button==1:self.slider("xp",e.xdata)
    def update(self,draw=True):
        self.fit_canvas()
        p=self.p;q=model(p,self.x,self.t);local=model(p,p.xp,self.t);ymax=max(1.,p.A1+p.A2)*1.25;self.ax.set_ylim(-ymax,ymax)
        for k in ("s1","s2","s"):
            self.lines[k].set_data(self.x,q[k]);self.lines[k].set_visible(self.vis[k].get())
            self.dots[k].set_data([p.xp],[local[k]]);self.dots[k].set_visible(self.vis["point"].get() and self.vis[k].get())
        self.marker.set_xdata([p.xp,p.xp]);self.marker.set_visible(self.vis["point"].get());self.markerlabel.set_x(p.xp);self.markerlabel.set_visible(self.vis["point"].get())
        self.msg.configure(text=encounter(p,self.t)+"  |  Keine Reflexion an den Bildrändern.")
        if self.vis["point"].get():
            self.readvar.set(r"Messort $x_\mathrm{P}$ = "+fmt_math(p.xp,1)+r" m     $s_1$ = "+fmt_math(local["s1"])+r" cm     $s_2$ = "+fmt_math(local["s2"])+r" cm     $s$ = "+fmt_math(local["s"])+r" cm"+"\n"+r"Schnellen am Messort: $v_1$ = "+fmt_math(local["v1"])+r" cm/s     $v_2$ = "+fmt_math(local["v2"])+r" cm/s     $v$ = "+fmt_math(local["v"])+r" cm/s")
        else:self.readvar.set("Beobachtungspunkt ausgeblendet. Durch Klick ins Diagramm lässt sich der Messort verschieben.")
        self.sync=True;self.timevar.set(self.t);self.time_text.set(r"$t$ = "+fmt_math(self.t,2)+" s");self.sync=False
        if draw:self.canvas.draw_idle()
    def fill_entry(self,key):
        d=next(x[-1] for x in self.specs if x[0]==key);e=self.entries[key];e.delete(0,tk.END);e.insert(0,fmt(getattr(self.p,key),d))
    def change(self,key,val):
        new=replace(self.p,**{key:val})
        if new==self.p:return
        if key not in ("tempo","xp"):self.stop();self.t=0.
        self.p=new;self.sync=True
        if key in self.vars:self.vars[key].set(getattr(new,key));self.fill_entry(key)
        self.timescale.configure(to=self.p.end);self.sync=False;self.update()
    def slider(self,key,val):
        if self.sync:return
        _,_,lo,hi,step,d=next(x for x in self.specs if x[0]==key);v=min(hi,max(lo,round(round((float(val)-lo)/step)*step+lo,5)))
        self.change(key,v);self.fill_entry(key);self.status.configure(text="")
    def commit(self,key):
        try:
            v=parse(self.entries[key].get());_,_,lo,hi,step,d=next(x for x in self.specs if x[0]==key)
            if not lo<=v<=hi:raise ValueError("Außerhalb des Bereichs.")
            self.change(key,round(round((v-lo)/step)*step+lo,5));self.status.configure(text="")
        except (ValueError,TypeError):self.status.configure(text="Ungültiger Wert – vorheriger Wert bleibt.")
        self.fill_entry(key)
    def scrub(self,val):
        if self.sync:return
        self.stop();self.t=min(self.p.end,max(0.,float(val)));self.update()
    def toggle(self):
        if self.running:self.stop();return
        if self.t>=self.p.end-1e-9:self.t=0.
        self.last=time.monotonic();self.running=True;self.play.configure(text="Pause")
    def stop(self):self.running=False;self.play.configure(text="Start")
    def rewind(self):self.stop();self.t=0.;self.update()
    def reset(self):
        self.stop();self.p=Params();self.t=0.;self.sync=True
        for k,*_ in self.specs:self.vars[k].set(getattr(self.p,k));self.fill_entry(k)
        for k,v in self.signvars.items():v.set(getattr(self.p,k))
        for v in self.vis.values():v.set(True)
        self.timescale.configure(to=self.p.end);self.sync=False;self.status.configure(text="");self.update()
    def tick(self):
        self.fit_canvas()
        now=time.monotonic();dt=max(0.,now-self.last);self.last=now
        if self.running:
            self.t=min(self.p.end,self.t+dt*self.p.tempo)
            if self.t>=self.p.end:self.stop()
            self.update(draw=False);self.canvas.draw()
        self.root.after(40,self.tick)

class ModelTests(unittest.TestCase):
    def test_initial(self):
        p=Params();self.assertAlmostEqual(model(p,p.x1,0)["s"],p.A1);self.assertAlmostEqual(model(p,p.x2,0)["s"],p.A2)
    def test_compact_smooth(self):
        for b in (.6,2.,4.):
            s,d=pulse(np.array([-b,-b/2,0,b/2,b]),3,b)
            np.testing.assert_array_equal(s,[0,0,3,0,0]);np.testing.assert_array_equal(d,[0,0,0,0,0])
    def test_translation(self):
        for c in (.5,1,4):
            p=Params(c=c);x=np.linspace(-2,2,1001);t=.8
            np.testing.assert_allclose(model(p,p.x1+c*t+x,t)["s1"],model(p,p.x1+x,0)["s1"],atol=1e-13)
            np.testing.assert_allclose(model(p,p.x2-c*t+x,t)["s2"],model(p,p.x2+x,0)["s2"],atol=1e-13)
    def test_constructive(self):
        p=Params();self.assertAlmostEqual(model(p,10,p.crossing)["s"],8.)
    def test_destructive(self):
        p=Params(sign2=-1);q=model(p,np.linspace(0,L,1001),p.crossing);np.testing.assert_allclose(q["s"],0,atol=1e-12)
        # At coincident equal opposite profiles the carrier is momentarily flat but generally moving.
        self.assertGreater(np.max(np.abs(q["v"])),1.)
    def test_asymmetric(self):
        p=Params(A1=3,A2=6,b1=1.2,b2=3.7,sign1=-1,x1=7,x2=13,c=2)
        r=model(p,10,p.crossing);self.assertAlmostEqual(r["s"],3.)
    def test_superposition(self):
        p=Params(A1=2.3,A2=5.1,b1=.7,b2=2.9,c=2.5,sign2=-1)
        for t in (0,p.crossing,p.end):
            q=model(p,np.linspace(-2,22,400),t);np.testing.assert_allclose(q["s"],q["s1"]+q["s2"]);np.testing.assert_allclose(q["v"],q["v1"]+q["v2"])
    def test_velocity_derivative(self):
        p=Params(b1=.8,b2=2.5,sign2=-1,c=3);x=np.linspace(0,L,501);dt=1e-6
        for t in (1.,p.crossing,3.):
            fd=(model(p,x,t+dt)["s"]-model(p,x,t-dt)["s"])/(2*dt)
            np.testing.assert_allclose(fd,model(p,x,t)["v"],atol=3e-4)
    def test_no_reflection(self):
        p=Params();x=np.linspace(0,L,2401)
        for t in (p.end,p.end+10):np.testing.assert_allclose(model(p,x,t)["s"],0)
    def test_limits(self):
        for kw in (dict(A1=-1),dict(b2=0),dict(c=0),dict(x1=9),dict(xp=21),dict(sign2=0),dict(tempo=float("nan"))):
            with self.assertRaises(ValueError):Params(**kw)
        self.assertEqual(parse("1,2"),1.2)
        with self.assertRaises(ValueError):parse("nan")
    def test_zero_and_enounter(self):
        p=Params(A1=0,A2=0);q=model(p,np.linspace(0,L,1001),2);self.assertTrue(all(np.all(z==0) for z in q.values()))
        p=Params();self.assertTrue(encounter(p,0).startswith("Vor"));self.assertTrue(encounter(p,p.crossing).startswith("Überlagerung"));self.assertTrue(encounter(p,p.end).startswith("Nach"))

def main():
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        root=tk.Tk();App(root);root.mainloop()
if __name__=="__main__":main()
