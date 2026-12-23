#!/usr/bin/env python3
"""02 – Zeitliche und räumliche Darstellung harmonischer Wellen.
Python 3 mit NumPy, Matplotlib, Tkinter und Pillow.
Start: python harmonische_wellen.py; Modelltests: --test.
"""
from __future__ import annotations
from dataclasses import dataclass, replace
import math, sys, time, unittest
import numpy as np
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle, Circle, FancyArrowPatch
from matplotlib.lines import Line2D
from matplotlib.ticker import FuncFormatter, MaxNLocator
INK="#253946"; NAVY="#193c58"; BLUE="#1759a7"; GREEN="#16805d"; RED="#b6383d"; PURPLE="#805ca4"; MUTED="#536477"; GRID="#dce4ec"; BG="#f2f6f9"; WHITE="#ffffff"; BORDER="#d4dfe8"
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
    heights=[max(round(size*dpi/72*1.18),im.height+2) for im in imgs]
    canvas=_Image.new("RGBA",(max(im.width for im in imgs)+3,sum(heights)))
    y=0
    for im,h in zip(imgs,heights):
        canvas.alpha_composite(im,(1,y+(h-im.height)//2));y+=h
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


@dataclass(frozen=True)
class Parameters:
    A: float=1.0   # cm
    T: float=2.0   # s
    lam: float=8.0 # cm
    dx: float=1.0  # cm
    N: int=11
    @property
    def c(self): return self.lam/self.T
    @property
    def f(self): return 1/self.T
    @property
    def length(self): return (self.N-1)*self.dx
    @property
    def duration(self): return max(3*self.T,self.length/self.c+2*self.T)
DEFAULT=Parameters()
def phase(p,x,t):
    return 2*np.pi*(np.asarray(t,dtype=float)/p.T-np.asarray(x,dtype=float)/p.lam)
def arrival(p,x): return np.asarray(x,dtype=float)/p.c
def state(p,x,t):
    a=phase(p,x,t)
    active=np.asarray(t)>=arrival(p,x)-1e-12
    return np.where(active,p.A*np.sin(a),0)
def phasor(p,x,t):
    if t<arrival(p,x)-1e-12: return None
    a=float(phase(p,x,t))
    return math.cos(a), math.sin(a)
def fmt(x,n=2):
    if abs(x)<0.5*10**(-n): x=0
    return f"{x:.{n}f}".replace(".",",")
COLORS=[BLUE,RED,GREEN]
LIMITS={"A":(.2,3.,.1),"T":(.5,5.,.1),"lam":(2.,20.,.5),"dx":(.5,2.,.1),"speed":(.1,2.,.1)}
LABELS={"A":r"$\hat{s}$ / cm","T":r"$T$ / s","lam":r"$\lambda$ / cm","dx":r"$\Delta x$ / cm","speed":"Tempo / ×","t":r"$t$ / s"}

class App:
    def __init__(self,root):
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
        self.root=root; self.p=DEFAULT; self.t=0.; self.speed=1.;self.running=False;self.last=time.monotonic();self._sync=False;self._programmed={}
        self.selected=[1,3,9];self.root.title("02 – Zeitliche und räumliche Darstellung harmonischer Wellen")
        root.geometry("1366x768+0+0"); root.minsize(1000,660);root.configure(bg=BG);root.protocol("WM_DELETE_WINDOW",self.close)
        font=setup_math_typography(root);root.option_add("*Font",(font,10))
        st=_ttk.Style(root);st.theme_use("clam");st.configure("TFrame",background=BG);st.configure("TLabel",background=BG,foreground=INK);st.configure("Heading.TLabel",font=(font,15,"bold"),foreground=NAVY);st.configure("TButton",padding=(5,4));st.configure("TCombobox",padding=2)
        top=_ttk.Frame(root,padding=(12,7));top.pack(fill="x")
        _ttk.Label(top,text="Zeitliche und räumliche Darstellung harmonischer Wellen",style="Heading.TLabel",font=(font,15,"bold")).pack(anchor="w")
        MathLabel(top,text=r"$s(x,t)=\hat{s}\,\sin[2\pi(t/T-x/\lambda)]$ für $t\geq t_x=x/c$; vorher $s=0$.",size=10).pack(anchor="w")
        body=_ttk.Frame(root,padding=(8,0,8,7));body.pack(fill="both",expand=True)
        side=_ttk.Frame(body,padding=(5,4));side.pack(side="left",fill="y");self.side=side
        plot=_ttk.Frame(body);plot.pack(side="left",fill="both",expand=True)
        self.entries={};self.scales={};self.vars={};self.pickers=[]
        _ttk.Label(side,text="Parameter",font=(font,11,"bold")).grid(row=0,column=0,columnspan=3,sticky="w")
        for r,k in enumerate(("A","T","lam","dx"),1):self.addinput(side,r,k,LIMITS[k],getattr(self.p,k))
        self.derived=_tk.StringVar();MathLabel(side,textvariable=self.derived,size=10).grid(row=5,column=0,columnspan=3,sticky="w",pady=(4,4))
        _ttk.Separator(side).grid(row=6,column=0,columnspan=3,sticky="ew",pady=4)
        _ttk.Label(side,text="Teilchen (Nummer)",font=(font,11,"bold")).grid(row=7,column=0,columnspan=3,sticky="w")
        self.pickvars=[]
        for i,num in enumerate(self.selected):
            var=_tk.StringVar(value=str(num));self.pickvars.append(var)
            _ttk.Label(side,text=f"{i+1}. Zeiger",foreground=COLORS[i]).grid(row=8+i,column=0,sticky="w",pady=2)
            box=_ttk.Combobox(side,textvariable=var,values=["–"]+[str(j) for j in range(1,12)],state="readonly",width=10)
            box.grid(row=8+i,column=1,columnspan=2,sticky="ew",pady=2);box.bind("<<ComboboxSelected>>",lambda e,i=i:self.select(i));self.pickers.append(box)
        _ttk.Label(side,text="Teilchen im Wellenbild anklicken").grid(row=11,column=0,columnspan=3,sticky="w",pady=3)
        _ttk.Separator(side).grid(row=12,column=0,columnspan=3,sticky="ew",pady=4)
        _ttk.Label(side,text="Zeitsteuerung",font=(font,11,"bold")).grid(row=13,column=0,columnspan=3,sticky="w")
        self.addinput(side,14,"t",(0,self.p.duration,.01),0)
        self.addinput(side,15,"speed",LIMITS["speed"],1)
        self.play=_ttk.Button(side,text="Start",command=self.toggle);self.play.grid(row=16,column=0,columnspan=2,sticky="ew",pady=4)
        self.rewind=_ttk.Button(side,text="Anfang",command=lambda:self.seek(0));self.rewind.grid(row=16,column=2,sticky="ew")
        self.reset_btn=_ttk.Button(side,text="Startwerte",command=self.reset);self.reset_btn.grid(row=17,column=0,columnspan=3,sticky="ew")
        _ttk.Label(side,text="Zeitpunkte aus dem Skript").grid(row=18,column=0,columnspan=3,sticky="w",pady=(5,1))
        times=_ttk.Frame(side);times.grid(row=19,column=0,columnspan=3,sticky="ew")
        self.presets=[]; self.preset_images=[]
        for i,(label,u) in enumerate(((r"$T/2$",.5),(r"$3T/4$",.75),(r"$T$",1),(r"$3T/2$",1.5))):
            im=math_photo(times,label,10);self.preset_images.append(im)
            b=_ttk.Button(times,image=im,command=lambda u=u:self.seek(u*self.p.T));b.pack(side="left",fill="x",expand=True);self.presets.append(b)
        self.status=_tk.StringVar();MathLabel(side,textvariable=self.status,size=9).grid(row=20,column=0,columnspan=3,sticky="w",pady=(7,0))
        self.fig=Figure(figsize=(10,6),dpi=100,facecolor=WHITE)
        gs=self.fig.add_gridspec(2,2,width_ratios=[3.5,1.3],height_ratios=[1,1.65],hspace=.45,wspace=.18,left=.11,right=.97,bottom=.10,top=.93)
        self.space=self.fig.add_subplot(gs[0,:])
        tgs=gs[1,0].subgridspec(3,1,hspace=.22)
        pgs=gs[1,1].subgridspec(3,1,hspace=.34)
        self.temporal_axes=[self.fig.add_subplot(tgs[i,0]) for i in range(3)]
        self.temporal=self.temporal_axes[0]
        self.phaxes=[self.fig.add_subplot(pgs[i,0]) for i in range(3)]
        self.canvas=FigureCanvasTkAgg(self.fig,master=plot);self.canvas.get_tk_widget().pack(fill="both",expand=True)
        self.canvas.mpl_connect("button_press_event",self.click)
        self._plot_key=None;self.synchronize();self.redraw();self.root.after(25,self.tick)
    def addinput(self,side,row,k,limits,value):
        lo,hi,step=limits
        MathLabel(side,text=LABELS[k],size=10).grid(row=row,column=0,sticky="w",padx=(0,5),pady=3)
        scale=_tk.Scale(side,from_=lo,to=hi,resolution=step,orient="horizontal",showvalue=False,length=105,highlightthickness=0,bg=BG,troughcolor="#dce4ec",activebackground=BLUE,command=lambda value,k=k:self.slider(k,value))
        scale.set(value);scale.grid(row=row,column=1,sticky="ew")
        v=_tk.StringVar(value=fmt(value));e=_ttk.Entry(side,textvariable=v,width=7,justify="right");e.grid(row=row,column=2,sticky="e",padx=(4,0));e.bind("<Return>",lambda ev,k=k:self.change(k,self.vars[k].get()));e.bind("<FocusOut>",lambda ev,k=k:self.change(k,self.vars[k].get()))
        self.vars[k]=v;self.entries[k]=e;self.scales[k]=scale
    def synchronize(self):
        self._sync=True
        self.scales["t"].configure(to=self.p.duration)
        for k in self.vars:
            val=self.t if k=="t" else self.speed if k=="speed" else getattr(self.p,k)
            self.vars[k].set(fmt(val));self.scales[k].set(val);self._programmed[k]=float(self.scales[k].get())
        for i,num in enumerate(self.selected):self.pickvars[i].set(str(num) if num else "–")
        self._sync=False
        p=self.p;self.derived.set(r"$f$ = "+fmt(p.f)+r" Hz     $c=\lambda f$ = "+fmt(p.c)+" cm/s")
    def slider(self,k,raw):
        if self._sync or k not in self.vars:return
        if abs(float(raw)-self._programmed.get(k,float("inf")))<1e-8:return
        self.change(k,raw)
    def change(self,k,raw):
        if self._sync or k not in self.vars:return
        try:
            val=float(str(raw).replace(",","."))
            if not math.isfinite(val):raise ValueError
        except ValueError:
            self.synchronize();return
        if k=="t":
            if abs(val-self.t)>.0051:self.seek(val)
            return
        lo,hi,step=LIMITS[k];val=round(max(lo,min(hi,lo+round((val-lo)/step)*step)),3)
        if k=="speed":
            if self.running:self.advance()
            self.speed=val
        else:
            if abs(val-getattr(self.p,k))<1e-9:return
            self.pause();self.p=replace(self.p,**{k:val});self.t=min(self.t,self.p.duration)
        self.synchronize();self.redraw()
    def select(self,i):
        try:num=int(self.pickvars[i].get())
        except ValueError:num=None
        if num in self.selected and num is not None and self.selected[i]!=num:
            j=self.selected.index(num);self.selected[j]=self.selected[i]
        self.selected[i]=num;self.synchronize();self.redraw()
    def click(self,event):
        if event.xdata is None:return
        if event.inaxes in self.temporal_axes:self.seek(event.xdata)
        elif event.inaxes is self.space:
            n=int(round(event.xdata/self.p.dx))+1
            if 1<=n<=self.p.N:
                if n in self.selected:return
                i=self.selected.index(None) if None in self.selected else 0
                self.selected[i]=n;self.synchronize();self.redraw()
    def pause(self):
        self.running=False;self.play.configure(text="Start")
    def seek(self,t):
        self.pause();self.t=max(0,min(self.p.duration,float(t)));self.synchronize();self.redraw()
    def reset(self):
        self.pause();self.p=DEFAULT;self.speed=1;self.t=0;self.selected=[1,3,9];self.synchronize();self.redraw()
    def advance(self):
        now=time.monotonic();self.t=min(self.p.duration,self.t+(now-self.last)*self.speed);self.last=now
        if self.t>=self.p.duration:self.pause()
    def toggle(self):
        if self.running:self.advance();self.pause();self.synchronize();self.redraw()
        else:
            if self.t>=self.p.duration-1e-8:self.t=0
            self.last=time.monotonic();self.running=True;self.play.configure(text="Pause")
    def tick(self):
        if self.running:self.advance();self.synchronize();self.redraw()
        self.root.after(40,self.tick)
    def close(self):self.root.destroy()
    def axis(self,ax,xlab,title):
        ax.clear();ax.set_facecolor(WHITE);ax.set_title(title,loc="left",fontsize=11,color=NAVY,pad=7)
        ax.set_xlabel(xlab,fontsize=10,color=INK,labelpad=2);ax.set_ylabel(r"$s$ / cm",fontsize=10,color=INK,labelpad=3)
        ax.grid(True,color=GRID,linewidth=.7);ax.axhline(0,color=MUTED,lw=.8);ax.set_axisbelow(True)
        ax.tick_params(labelsize=9,colors=INK);ax.xaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,1)));ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:fmt(x,1)))
        for sp in ax.spines.values():sp.set_color(BORDER)
        ax.set_ylim(-1.3*self.p.A,1.5*self.p.A)
    def redraw(self):
        p,t=self.p,self.t
        self.derived.set(r"$f$ = "+fmt(p.f)+r" Hz     $c=\lambda f$ = "+fmt(p.c)+" cm/s")
        x=np.arange(p.N)*p.dx;y=state(p,x,t);front=p.c*t
        self.status.set(r"$t$ = "+fmt(t)+r" s     $x_{\mathrm{F}}$ = "+fmt(front)+" cm\nWellenfront: "+("im Bild" if front<=p.length else "außerhalb des Bildes"))
        key=(p,tuple(self.selected))
        if key!=self._plot_key:
            self._plot_key=key
            self.axis(self.space,r"$x$ / cm",r"Momentaufnahme: $s(x)$")
            self.space.set_xlim(-.4*p.dx,p.length+.4*p.dx)
            self.xx=np.linspace(0,p.length,max(501,int(100*p.length/p.lam)))
            self.wave,=self.space.plot([],[],lw=1.7,color=NAVY)
            self.stems=[];self.dots=[]
            for xj,n in zip(x,range(1,p.N+1)):
                col=COLORS[self.selected.index(n)] if n in self.selected else MUTED
                stem,=self.space.plot([xj,xj],[0,0],color=col,lw=.9,alpha=.7);self.stems.append(stem)
                self.dots.append(self.space.scatter([xj],[0],s=45 if n in self.selected else 23,color=col,zorder=4))
                self.space.text(xj,1.28*p.A,str(n),ha="center",va="center",fontsize=8,color=col)
            self.front=self.space.axvline(0,color="#c38724",ls="--",lw=1.1,label="Wellenfront")
            self.front_legend=self.space.legend(loc="lower right",fontsize=8,frameon=False)
            self.traces=[];self.markers=[];self.cursors=[];self.pharrows=[];self.proj=[];self.vert=[];self.phdots=[];self.ccw=[];self.rest=[]
            for i,n in enumerate(self.selected):
                tax=self.temporal_axes[i]
                self.axis(tax,r"$t$ / s" if i==2 else "",r"Zeitliche Verläufe: $s(t)$" if i==0 else "")
                tax.set_xlim(0,p.duration);tax.set_ylim(-1.25*p.A,1.25*p.A);tax.set_yticks([-p.A,0,p.A])
                if i<2:tax.tick_params(labelbottom=False)
                cursor=tax.axvline(0,color=MUTED,ls="--",lw=1);self.cursors.append(cursor)
                ax=self.phaxes[i];ax.clear();ax.set_aspect("equal",adjustable="box");ax.set_xlim(-1.25,1.25);ax.set_ylim(-1.15,1.15);ax.axis("off")
                col=COLORS[i]
                line,=tax.plot([],[],color=col,lw=1.6);self.traces.append(line)
                marker=tax.scatter([],[],s=25,color=col,zorder=3);self.markers.append(marker)
                ax.add_patch(Circle((0,0),1,fill=False,color=BORDER,lw=1.2))
                ax.axhline(0,color=GRID,lw=.8);ax.axvline(0,color=GRID,lw=.8)
                arrow=FancyArrowPatch((0,0),(1,0),arrowstyle="-|>",mutation_scale=12,color=col,lw=2,shrinkA=0,shrinkB=0);ax.add_patch(arrow);self.pharrows.append(arrow)
                pr,=ax.plot([],[],color=col,ls="--",lw=1);self.proj.append(pr)
                vert,=ax.plot([],[],color=col,lw=3);self.vert.append(vert)
                dot=ax.scatter([],[],color=col,s=15);self.phdots.append(dot)
                ccw=FancyArrowPatch((.93,.36),(.55,.84),connectionstyle="arc3,rad=.25",arrowstyle="-|>",mutation_scale=9,color=MUTED,lw=1);ax.add_patch(ccw);self.ccw.append(ccw)
                self.rest.append(ax.text(0,0,"noch in\nRuhe",ha="center",va="center",fontsize=9,color=MUTED))
                if n is None:
                    ax.set_title("Kein Teilchen",fontsize=10,color=MUTED)
                    self.rest[-1].set_text("nicht\nausgewählt")
                    tax.set_ylabel(r"$s$ / cm",fontsize=9,labelpad=2)
                else:
                    xj=(n-1)*p.dx
                    tax.set_ylabel(f"Teilchen {n}\n"+r"$s$ / cm",color=col,fontsize=9,labelpad=2)
                    ax.set_title(f"Teilchen {n} · "+r"$x$ = "+fmt(xj,1)+" cm",fontsize=10,color=col,pad=2)
                    if arrival(p,xj)>0:tax.axvline(arrival(p,xj),color=col,ls=":",lw=.8,alpha=.6)
        self.wave.set_data(self.xx,state(p,self.xx,t))
        for xj,yj,stem,dot in zip(x,y,self.stems,self.dots):
            stem.set_ydata([0,yj]);dot.set_offsets([[xj,yj]])
        self.front.set_xdata([front,front]);self.front.set_visible(front<=p.length);self.front_legend.set_visible(front<=p.length)
        # Exact arrival joins are inserted, so the trace stays flat before t_x.
        for i,n in enumerate(self.selected):
            self.cursors[i].set_xdata([t,t])
            q=None
            if n is None:
                self.traces[i].set_data([],[]);self.markers[i].set_offsets(np.empty((0,2)))
            else:
                xj=(n-1)*p.dx;ta=float(arrival(p,xj))
                tt=np.linspace(0,t,max(2,int(120*t/p.T)+1))
                if 0<ta<t:tt=np.sort(np.append(tt,ta))
                yy=state(p,xj,tt);self.traces[i].set_data(tt,yy);self.markers[i].set_offsets([[t,float(state(p,xj,t))]])
                q=phasor(p,xj,t)
            active=q is not None
            self.rest[i].set_visible(not active)
            for art in (self.pharrows[i],self.proj[i],self.vert[i],self.phdots[i],self.ccw[i]):art.set_visible(active)
            if active:
                u,v=q;self.pharrows[i].set_positions((0,0),(u,v));self.proj[i].set_data([u,0],[v,v]);self.vert[i].set_data([0,0],[0,v]);self.phdots[i].set_offsets([[0,v]])
        self.canvas.draw_idle()

class ModelTests(unittest.TestCase):
    def test_preset(self):
        p=DEFAULT;self.assertEqual(p.c,4);self.assertEqual(p.f,.5);self.assertEqual(p.length,10)
    def test_delay(self):
        p=DEFAULT
        for n in range(11):
            a=arrival(p,n);self.assertEqual(float(state(p,n,a-.001)),0);self.assertIsNone(phasor(p,n,a-.001))
            self.assertAlmostEqual(float(state(p,n,a)),0);self.assertAlmostEqual(float(state(p,n,a+p.T/4)),p.A)
    def test_script(self):
        p=DEFAULT
        for t in (p.T/2,.75*p.T,p.T,1.5*p.T):
            for x in range(11):
                exp=0 if x>p.c*t else math.sin(math.pi*t-math.pi*x/4)
                self.assertAlmostEqual(float(state(p,x,t)),exp)
    def test_projection(self):
        p=DEFAULT
        for x in range(11):
            for t in np.linspace(0,7,101):
                q=phasor(p,x,t)
                self.assertAlmostEqual(0 if q is None else p.A*q[1],state(p,x,t))
                if q is not None:self.assertAlmostEqual(q[0]**2+q[1]**2,1)
    def test_boundaries(self):
        for p in (Parameters(.2,.5,2,.5),Parameters(3,5,20,2),Parameters(3,5,2,2)):
            self.assertGreaterEqual(p.duration,p.length/p.c+2*p.T)
            x=np.linspace(0,p.length,200);y=state(p,x,p.duration)
            self.assertTrue(np.all(np.isfinite(y)));self.assertLessEqual(max(abs(y)),p.A+1e-10)
    def test_period_spatial(self):
        p=DEFAULT
        self.assertAlmostEqual(float(state(p,1,6)),float(state(p,1,8)))
        self.assertAlmostEqual(float(state(p,1,6)),float(state(p,9,6)))
if __name__=="__main__":
    if "--test" in sys.argv:unittest.main(argv=[sys.argv[0]],verbosity=2)
    else:
        root=_tk.Tk();App(root);root.mainloop()
