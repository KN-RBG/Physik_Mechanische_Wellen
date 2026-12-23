import tkinter as tk
import time
from tkinter import ttk, messagebox

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.ticker import FuncFormatter


def standing_positions(L, A1, l1, f1, d1, s1, A2, l2, f2, d2, s2, t):
    """Knoten/Bäuche nur bei vollständiger Überlagerung gleicher Gegenläufer."""
    if d1 == d2 or A1 == 0 or not np.isclose(abs(A1), abs(A2), rtol=1e-10, atol=0) or not np.isclose(l1,l2,rtol=1e-10,atol=0) or not np.isclose(f1,f2,rtol=1e-10,atol=0) or t+1e-10 < L/min(l1*f1,l2*f2):
        return np.array([]), np.array([])
    # Relative Phase bei x=L/2 beträgt 0 bzw. pi je nach Startform.
    same = A1*s1*A2*s2 > 0
    if L/l1>500:return np.array([]),np.array([])  # vermeidet Tausende unlesbare Markierungen
    n=np.arange(-int(np.ceil(2*L/l1))-2,int(np.ceil(2*L/l1))+3)
    nodes=L/2+(n/2+(0.25 if same else 0))*l1
    antinodes=L/2+(n/2+(0 if same else .25))*l1
    def inside(a):return np.clip(a[(a >= -1e-10)&(a <= L+1e-10)],0,L)
    return inside(nodes),inside(antinodes)

def local_phasor(x,t,L,A,wavelength,f,direction,sign):
    s=x if direction==1 else L-x
    if t<=0 or s>f*wavelength*t+1e-10:return 0j
    z=-sign*A*np.exp(2j*np.pi*(s/wavelength-f*t))
    return complex(-z.real,z.imag)  # CCW mit vertikaler Projektion y.

class WellenApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Überlagerung sinusförmiger Wellen")
        # Fenster an die nutzbare Bildschirmgroesse anpassen.
        screen_w = root.winfo_screenwidth()
        screen_h = root.winfo_screenheight()
        win_w = min(1260, max(760, screen_w - 80))
        win_h = min(840, max(500, screen_h - 120))
        root.geometry(f"{win_w}x{win_h}")
        root.minsize(700, 450)

        # Eingabewerte als Strings, damit ein Dezimalkomma möglich ist.
        self.abstand = tk.StringVar(value="16,0")

        self.A1 = tk.StringVar(value="1,0")
        self.lambda1 = tk.StringVar(value="4,0")
        self.f1 = tk.StringVar(value="0,32")

        self.A2 = tk.StringVar(value="1,0")
        self.lambda2 = tk.StringVar(value="4,0")
        self.f2 = tk.StringVar(value="0,32")

        # +1: von links nach rechts, -1: von rechts nach links
        self.richtung1 = tk.IntVar(value=1)
        self.richtung2 = tk.IntVar(value=-1)

        # +1: +sin, -1: -sin
        self.vorzeichen1 = tk.IntVar(value=1)
        self.vorzeichen2 = tk.IntVar(value=1)

        self.zeige_welle1 = tk.BooleanVar(value=True)
        self.zeige_welle2 = tk.BooleanVar(value=True)
        self.zeige_summe = tk.BooleanVar(value=False)
        self.zeige_knoten = tk.BooleanVar(value=False)
        self.zeige_zeiger = tk.BooleanVar(value=False)
        self.zeiger_x = tk.StringVar(value="8,0")
        self.phasor_position=8.0

        # Slider 0 ... 200 %
        self.fortschritt = tk.DoubleVar(value=0.0)

        self.t = 0.0
        self.t_basis = 1.0
        self.spielt = False
        self.letzter_zeitpunkt = None
        self.animation_job = None

        # -----------------------------
        # Linker Bedienbereich
        # -----------------------------
        # Scrollbarer Bedienbereich links (auch auf kleinen Laptops).
        left = ttk.Frame(root)
        left.pack(side=tk.LEFT, fill=tk.Y)

        controls_canvas = tk.Canvas(left, width=290, highlightthickness=0)
        self.controls_canvas=controls_canvas
        controls_scroll = ttk.Scrollbar(
            left, orient=tk.VERTICAL, command=controls_canvas.yview
        )
        controls_canvas.configure(yscrollcommand=controls_scroll.set)
        controls_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        controls_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        controls = ttk.Frame(controls_canvas, padding=5)
        controls_window = controls_canvas.create_window(
            (0, 0), window=controls, anchor="nw"
        )

        def update_scroll_region(event=None):
            controls_canvas.configure(scrollregion=controls_canvas.bbox("all"))

        def update_controls_width(event):
            controls_canvas.itemconfigure(controls_window, width=event.width)

        controls.bind("<Configure>", update_scroll_region)
        controls_canvas.bind("<Configure>", update_controls_width)

        def scroll_controls(event):
            delta = -1 if event.delta > 0 else 1
            if event.delta:
                controls_canvas.yview_scroll(delta, "units")

        # Rad nur im linken Bedienbereich nutzen; Plot bleibt unbeeinflusst.
        def bind_wheel(event):
            event.widget.bind_all("<MouseWheel>", scroll_controls)

        def unbind_wheel(event):
            event.widget.unbind_all("<MouseWheel>")

        left.bind("<Enter>", bind_wheel)
        left.bind("<Leave>", unbind_wheel)
        controls_canvas.bind("<Enter>", bind_wheel)
        controls_canvas.bind("<Leave>", unbind_wheel)

        ttk.Label(
            controls,
            text="Überlagerung von Wellen",
            font=("TkDefaultFont", 14, "bold"),
        ).pack(pady=(0, 5))

        allgemein = ttk.LabelFrame(
            controls,
            text="Versuchsaufbau",
            padding=5,
        )
        allgemein.pack(fill=tk.X, pady=3)

        self.eingabefeld(
            allgemein,
            "Abstand der Enden",
            self.abstand,
            "m",
        )

        ttk.Label(
            allgemein,
            text="Der Abstand legt den dargestellten\nOrtsbereich von 𝑥 = 0 bis 𝑥 = 𝐿 fest.",
        ).pack(anchor="w", pady=(6, 0))

        # Welle 1
        frame1 = ttk.LabelFrame(controls, text="Welle 1", padding=10)
        frame1.pack(fill=tk.X, pady=3)

        self.eingabefeld(frame1, "Amplitude 𝐴₁", self.A1, "m")
        self.eingabefeld(frame1, "Wellenlänge 𝜆₁", self.lambda1, "m")
        self.eingabefeld(frame1, "Frequenz 𝑓₁", self.f1, "Hz")

        ttk.Label(frame1, text="Ausbreitung:").pack(anchor="w", pady=(4, 1))
        ttk.Radiobutton(
            frame1,
            text="von links nach rechts →",
            variable=self.richtung1,
            value=1,
            command=self.neustart,
        ).pack(anchor="w")
        ttk.Radiobutton(
            frame1,
            text="von rechts nach links ←",
            variable=self.richtung1,
            value=-1,
            command=self.neustart,
        ).pack(anchor="w")

        ttk.Label(frame1, text="Startform:").pack(anchor="w", pady=(4, 1))
        ttk.Radiobutton(
            frame1,
            text="+ sin",
            variable=self.vorzeichen1,
            value=1,
            command=self.zeichnen,
        ).pack(anchor="w")
        ttk.Radiobutton(
            frame1,
            text="− sin",
            variable=self.vorzeichen1,
            value=-1,
            command=self.zeichnen,
        ).pack(anchor="w")

        ttk.Checkbutton(
            frame1,
            text="Welle 1 anzeigen",
            variable=self.zeige_welle1,
            command=self.zeichnen,
        ).pack(anchor="w", pady=(4, 0))

        # Welle 2
        frame2 = ttk.LabelFrame(controls, text="Welle 2", padding=10)
        frame2.pack(fill=tk.X, pady=3)

        self.eingabefeld(frame2, "Amplitude 𝐴₂", self.A2, "m")
        self.eingabefeld(frame2, "Wellenlänge 𝜆₂", self.lambda2, "m")
        self.eingabefeld(frame2, "Frequenz 𝑓₂", self.f2, "Hz")

        ttk.Label(frame2, text="Ausbreitung:").pack(anchor="w", pady=(4, 1))
        ttk.Radiobutton(
            frame2,
            text="von links nach rechts →",
            variable=self.richtung2,
            value=1,
            command=self.neustart,
        ).pack(anchor="w")
        ttk.Radiobutton(
            frame2,
            text="von rechts nach links ←",
            variable=self.richtung2,
            value=-1,
            command=self.neustart,
        ).pack(anchor="w")

        ttk.Label(frame2, text="Startform:").pack(anchor="w", pady=(4, 1))
        ttk.Radiobutton(
            frame2,
            text="+ sin",
            variable=self.vorzeichen2,
            value=1,
            command=self.zeichnen,
        ).pack(anchor="w")
        ttk.Radiobutton(
            frame2,
            text="− sin",
            variable=self.vorzeichen2,
            value=-1,
            command=self.zeichnen,
        ).pack(anchor="w")

        ttk.Checkbutton(
            frame2,
            text="Welle 2 anzeigen",
            variable=self.zeige_welle2,
            command=self.zeichnen,
        ).pack(anchor="w", pady=(4, 0))

        # Überlagerung
        sum_frame = ttk.LabelFrame(
            controls,
            text="Überlagerung",
            padding=5,
        )
        sum_frame.pack(fill=tk.X, pady=3)

        ttk.Checkbutton(
            sum_frame,
            text="Überlagerung y₁ + y₂ anzeigen",
            variable=self.zeige_summe,
            command=self.zeichnen,
        ).pack(anchor="w")

        ttk.Label(
            sum_frame,
            text="Die Summe wird nur dort gezeichnet,\nwo beide Wellen angekommen sind.",
        ).pack(anchor="w", pady=(6, 0))

        extras=ttk.LabelFrame(controls,text="Stehende Welle / Zeiger",padding=6)
        extras.pack(fill=tk.X,pady=4)
        self.marker_check=ttk.Checkbutton(extras,text="Knoten und Bäuche markieren",variable=self.zeige_knoten,command=self.zeichnen)
        self.marker_check.pack(anchor="w")
        self.phasor_check=ttk.Checkbutton(extras,text="Zeiger am gewählten Ort",variable=self.zeige_zeiger,command=self.zeichnen)
        self.phasor_check.pack(anchor="w")
        field=ttk.Frame(extras);field.pack(fill=tk.X)
        ttk.Label(field,text="Ort 𝑥 / m").pack(side=tk.LEFT)
        self.phasor_entry=ttk.Entry(field,textvariable=self.zeiger_x,width=10);self.phasor_entry.pack(side=tk.RIGHT)
        self.phasor_entry.bind("<Return>",self.apply_phasor_position)
        self.phasor_entry.bind("<FocusOut>",self.apply_phasor_position)
        self.marker_status=ttk.Label(extras,text="",wraplength=275);self.marker_status.pack(anchor="w")
        ttk.Button(
            controls,
            text="Werte übernehmen / neu starten",
            command=self.neustart,
        ).pack(fill=tk.X, pady=(10, 4))

        ttk.Label(
            controls,
            text=(
                "Zusammenhänge:\n"
                "ω = 2πf\n"
                "v = f·λ"
            ),
            justify=tk.LEFT,
        ).pack(anchor="w", pady=8)

        # -----------------------------
        # Rechter Bereich
        # -----------------------------
        right = ttk.Frame(root, padding=(0, 8, 10, 8))
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        plot_frame = ttk.Frame(right)
        

        self.fig, self.ax = plt.subplots(figsize=(7.0, 4.5))
        self.phasor_ax=self.fig.add_axes([.73,.18,.24,.68]);self.phasor_ax.set_visible(False)
        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.canvas.mpl_connect("resize_event", self.resize_diagrams)

        # -----------------------------
        # Zeit-Schieberegler
        # -----------------------------
        slider_frame = ttk.LabelFrame(
            right,
            text="Wellenausbreitung",
            padding=5,
        )
        slider_frame.pack(side=tk.BOTTOM,fill=tk.X, pady=(6, 0))
        plot_frame.pack(side=tk.TOP,fill=tk.BOTH,expand=True)

        self.zeit_label = ttk.Label(
            slider_frame,
            text="t = 0,00 s   |   0 %",
            font=("TkDefaultFont", 11, "bold"),
        )
        self.zeit_label.pack()

        self.slider = ttk.Scale(
            slider_frame,
            from_=0,
            to=200,
            orient=tk.HORIZONTAL,
            variable=self.fortschritt,
            command=self.slider_bewegt,
        )
        self.slider.pack(fill=tk.X, padx=5, pady=8)
        # Bei manueller Bedienung die Animation anhalten.
        self.slider.bind("<ButtonPress-1>", self.pause)
        self.slider.bind("<KeyPress>", self.pause)

        labels = ttk.Frame(slider_frame)
        labels.pack(fill=tk.X)
        ttk.Label(labels, text="0 %").pack(side=tk.LEFT)
        ttk.Label(labels, text="100 %").pack(side=tk.LEFT, expand=True)
        ttk.Label(labels, text="200 %").pack(side=tk.RIGHT)

        steuerung = ttk.Frame(slider_frame)
        steuerung.pack(pady=(4, 0))

        self.play_button = ttk.Button(
            steuerung,
            text="▶ Play",
            command=self.play_pause,
        )
        self.play_button.pack(side=tk.LEFT, padx=5)

        ttk.Button(
            steuerung,
            text="Zurück zum Start",
            command=self.reset,
        ).pack(side=tk.LEFT, padx=5)

        self.neustart()

    @staticmethod
    def zahl_einlesen(variable):
        """Liest sowohl deutsches Dezimalkomma als auch Dezimalpunkt ein."""
        text = variable.get().strip().replace(" ", "").replace(",", ".")
        value=float(text)
        if not np.isfinite(value):raise ValueError("Nur endliche Werte sind zulässig.")
        return value

    @staticmethod
    def de_zahl(wert, stellen=2):
        """Formatiert eine Zahl mit deutschem Dezimalkomma."""
        return f"{wert:.{stellen}f}".replace(".", ",")

    @staticmethod
    def achsenformat(wert, position=None):
        """Matplotlib-Ticks mit Dezimalkomma und ohne unnötige Nullen."""
        if abs(wert) < 1e-12:
            wert = 0.0
        return f"{wert:g}".replace(".", ",")

    def eingabefeld(self, parent, text, variable, einheit):
        frame = ttk.Frame(parent)
        frame.pack(fill=tk.X, pady=2)

        ttk.Label(frame, text=text).pack(side=tk.LEFT)
        ttk.Label(
            frame,
            text=einheit,
            width=4,
            anchor="w",
        ).pack(side=tk.RIGHT)

        entry = ttk.Entry(
            frame,
            textvariable=variable,
            width=10,
        )
        entry.pack(side=tk.RIGHT, padx=(6, 2))
        entry.bind("<Return>", lambda event: self.neustart())

    def apply_phasor_position(self,event=None):
        try:
            self.phasor_position=min(self.zahl_einlesen(self.abstand),max(0,self.zahl_einlesen(self.zeiger_x)))
        except ValueError:pass
        self.zeiger_x.set(self.de_zahl(self.phasor_position))
        self.zeichnen()

    def get_parameter(self):
        try:
            L = self.zahl_einlesen(self.abstand)
            A1 = self.zahl_einlesen(self.A1)
            l1 = self.zahl_einlesen(self.lambda1)
            f1 = self.zahl_einlesen(self.f1)
            A2 = self.zahl_einlesen(self.A2)
            l2 = self.zahl_einlesen(self.lambda2)
            f2 = self.zahl_einlesen(self.f2)
        except ValueError as exc:
            raise ValueError(
                "Bitte gültige Zahlen eingeben, z. B. 1,5."
            ) from exc

        if L <= 0:
            raise ValueError("Der Abstand der beiden Enden muss größer als 0 sein.")
        if l1 <= 0 or l2 <= 0:
            raise ValueError("Die Wellenlänge muss größer als 0 sein.")
        if f1 <= 0 or f2 <= 0:
            raise ValueError("Die Frequenz muss größer als 0 sein.")

        return L, A1, l1, f1, A2, l2, f2

    def berechne_t_basis(self):
        """
        100 % entsprechen dem Zeitpunkt, an dem die langsamere
        der beiden Wellen den gesamten Abstand L durchlaufen hat.
        200 % entsprechen der doppelten Zeit.
        """
        L, A1, l1, f1, A2, l2, f2 = self.get_parameter()
        v1 = f1 * l1
        v2 = f2 * l2
        self.t_basis = L / min(v1, v2)

    def berechne_welle(
        self,
        x,
        A,
        wellenlaenge,
        frequenz,
        richtung,
        vorzeichen,
        L,
    ):
        k = 2 * np.pi / wellenlaenge
        omega = 2 * np.pi * frequenz
        v = frequenz * wellenlaenge

        y_phys = np.zeros_like(x)
        y_plot = np.full_like(x, np.nan, dtype=float)
        aktiv = np.zeros_like(x, dtype=bool)

        if self.t <= 0:
            return y_phys, y_plot, aktiv, v

        strecke = v * self.t

        if richtung == 1:
            aktiv = x <= strecke
            phase = k * x - omega * self.t
        else:
            s = L - x
            aktiv = s <= strecke
            phase = k * s - omega * self.t

        werte = -vorzeichen * A * np.sin(phase)
        y_phys[aktiv] = werte[aktiv]
        y_plot[aktiv] = werte[aktiv]

        return y_phys, y_plot, aktiv, v

    def slider_bewegt(self, wert=None):
        try:
            prozent = self.fortschritt.get()
            self.t = (prozent / 100.0) * self.t_basis
            self.zeichnen()
        except (tk.TclError, ValueError):
            pass

    def resize_diagrams(self, event=None):
        """Own both layout states; don't run tight_layout on manually positioned axes."""
        w,h=self.fig.bbox.width,self.fig.bbox.height
        if w<100 or h<100:return
        left=max(.12,76/w);bottom=max(.15,62/h);top=min(.90,1-42/h)
        if self.zeige_zeiger.get():
            right=min(.63,1-220/w)
            self.ax.set_position([left,bottom,max(.15,right-left),max(.15,top-bottom)])
            self.phasor_ax.set_position([.73,.23,.20,.58])
        else:
            right=min(.94,1-30/w)
            self.ax.set_position([left,bottom,max(.15,right-left),max(.15,top-bottom)])
        if event is not None:self.canvas.draw_idle()

    def zeichnen(self):
        try:
            L, A1, l1, f1, A2, l2, f2 = self.get_parameter()
            x = np.linspace(0, L, 2200)

            y1_phys, y1_plot, aktiv1, v1 = self.berechne_welle(
                x,
                A1,
                l1,
                f1,
                self.richtung1.get(),
                self.vorzeichen1.get(),
                L,
            )
            y2_phys, y2_plot, aktiv2, v2 = self.berechne_welle(
                x,
                A2,
                l2,
                f2,
                self.richtung2.get(),
                self.vorzeichen2.get(),
                L,
            )

            ueberlagerungsbereich = aktiv1 & aktiv2
            y_sum_plot = np.full_like(x, np.nan, dtype=float)
            y_sum_plot[ueberlagerungsbereich] = (
                y1_phys[ueberlagerungsbereich]
                + y2_phys[ueberlagerungsbereich]
            )

            self.ax.clear()
            self.phasor_ax.clear()
            show_phasor=self.zeige_zeiger.get()
            self.phasor_ax.set_visible(show_phasor)
            self.resize_diagrams()
            colors=("#2d80bd","#dd7d2b","#198251")

            if self.zeige_welle1.get():
                self.ax.plot(
                    x,
                    y1_plot,
                    linewidth=2,color=colors[0],
                    label=(
                        "Welle 1   "
                        f"$f$={self.de_zahl(f1)} Hz, "
                        f"$v$={self.de_zahl(v1)} m/s"
                    ),
                )

            if self.zeige_welle2.get():
                self.ax.plot(
                    x,
                    y2_plot,
                    linewidth=2,color=colors[1],
                    label=(
                        "Welle 2   "
                        f"$f$={self.de_zahl(f2)} Hz, "
                        f"$v$={self.de_zahl(v2)} m/s"
                    ),
                )

            if self.zeige_summe.get():
                self.ax.plot(
                    x,
                    y_sum_plot,
                    linewidth=3,
                    color=colors[2],
                    label="Überlagerung",
                )

            max_amp = abs(A1) + abs(A2)
            if max_amp == 0:
                max_amp = 1

            self.ax.set_xlim(0, L)
            self.ax.set_ylim(-1.2 * max_amp, 1.2 * max_amp)

            self.ax.axhline(0, color="gray", linewidth=0.8)
            self.ax.axvline(0, color="gray", linewidth=0.8)
            self.ax.axvline(L, color="gray", linewidth=0.8)

            # Wellenfronten markieren
            if self.t > 0:
                front1 = v1 * self.t
                if self.richtung1.get() == -1:
                    front1 = L - front1
                if 0 <= front1 <= L:
                    self.ax.axvline(front1, linestyle=":", alpha=0.5)

                front2 = v2 * self.t
                if self.richtung2.get() == -1:
                    front2 = L - front2
                if 0 <= front2 <= L:
                    self.ax.axvline(front2, linestyle=":", alpha=0.5)

            nodes,bellies=standing_positions(L,A1,l1,f1,self.richtung1.get(),self.vorzeichen1.get(),A2,l2,f2,self.richtung2.get(),self.vorzeichen2.get(),self.t)
            self.marker_status.config(text=("Knoten/Bäuche: vollständig überlagert." if len(nodes)+len(bellies) else "Knoten/Bäuche nur bei vollständig überlagerten gleichartigen Gegenläufern.") if self.zeige_knoten.get() else "")
            if self.zeige_knoten.get() and len(nodes)+len(bellies):
                self.ax.scatter(nodes,np.zeros_like(nodes),marker="x",c="#653ba1",s=40,label="Knoten",zorder=8)
                for b in bellies:self.ax.axvline(b,color="#b78316",ls="--",alpha=.7)
                self.ax.scatter(bellies,np.zeros_like(bellies),marker="o",facecolors="none",edgecolors="#b78316",s=40,label="Bäuche (Ort)",zorder=8)
            if show_phasor:
                xp=min(L,max(0,self.phasor_position))
                if xp!=self.phasor_position:
                    self.phasor_position=xp;self.zeiger_x.set(self.de_zahl(xp))
                z1=local_phasor(xp,self.t,L,A1,l1,f1,self.richtung1.get(),self.vorzeichen1.get())
                z2=local_phasor(xp,self.t,L,A2,l2,f2,self.richtung2.get(),self.vorzeichen2.get())
                zz=z1+z2
                self.ax.axvline(xp,color="#7a3eb1",ls=":",lw=1.5)
                for z,vis,col in zip((z1,z2,zz),(self.zeige_welle1.get(),self.zeige_welle2.get(),self.zeige_summe.get()),colors):
                    if vis and abs(z)>1e-12:self.phasor_ax.quiver(0,0,z.real,z.imag,angles="xy",scale_units="xy",scale=1,color=col,width=.015)
                self.phasor_ax.set(xlim=(-1.1*max_amp,1.1*max_amp),ylim=(-1.1*max_amp,1.1*max_amp),title=f"Zeiger am Ort {self.de_zahl(xp)} m",xlabel="Horizontale / m",ylabel="Projektion / m")
                self.phasor_ax.title.set_fontsize(9);self.phasor_ax.xaxis.label.set_fontsize(8);self.phasor_ax.yaxis.label.set_fontsize(8);self.phasor_ax.tick_params(labelsize=8);self.phasor_ax.set_aspect("equal",adjustable="box");self.phasor_ax.axhline(0,color="gray",lw=.8);self.phasor_ax.axvline(0,color="gray",lw=.8);self.phasor_ax.grid(alpha=.22)
                self.phasor_ax.xaxis.set_major_formatter(FuncFormatter(self.achsenformat));self.phasor_ax.yaxis.set_major_formatter(FuncFormatter(self.achsenformat))
            self.ax.grid(True, alpha=0.3)

            # Achsenticks mit deutschem Dezimalkomma
            formatter = FuncFormatter(self.achsenformat)
            self.ax.xaxis.set_major_formatter(formatter)
            self.ax.yaxis.set_major_formatter(formatter)

            self.ax.set_xlabel("Ort $x$ in m")
            self.ax.set_ylabel("Auslenkung $y$ in m")
            self.ax.set_title(
                "Ausbreitung und Überlagerung – "
                f"t = {self.de_zahl(self.t)} s", fontsize=11
            )

            if (
                self.zeige_welle1.get()
                or self.zeige_welle2.get()
                or self.zeige_summe.get()
            ):
                self.ax.legend(loc="upper right",fontsize=8,framealpha=.8)

            self.zeit_label.config(
                text=(
                    f"t = {self.de_zahl(self.t)} s   |   "
                    f"{self.fortschritt.get():.0f} %"
                )
            )

            self.resize_diagrams()
            self.canvas.draw_idle()

        except (tk.TclError, ValueError) as e:
            messagebox.showerror("Ungültige Eingabe", str(e))

    def pause(self, event=None):
        """Hält die Animation an, ohne den Zeitregler zurückzusetzen."""
        self.spielt = False
        self.letzter_zeitpunkt = None
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None
        self.play_button.configure(text="▶ Play")

    def play_pause(self):
        """Startet oder pausiert die zeitkontinuierliche Ausbreitung."""
        if self.spielt:
            self.pause()
            return
        try:
            self.berechne_t_basis()
        except (tk.TclError, ValueError) as e:
            messagebox.showerror("Ungültige Eingabe", str(e))
            return
        if self.fortschritt.get() >= 200:
            self.fortschritt.set(0)
            self.slider_bewegt()
        self.spielt = True
        self.letzter_zeitpunkt = time.monotonic()
        self.play_button.configure(text="⏸ Pause")
        self.animation_job = self.root.after(33, self.animationsschritt)

    def animationsschritt(self):
        """Zeitfortschritt in Echtzeit; UI bleibt dank Tk-after bedienbar."""
        self.animation_job = None
        if not self.spielt:
            return
        jetzt = time.monotonic()
        dt = max(0.0, jetzt - self.letzter_zeitpunkt)
        self.letzter_zeitpunkt = jetzt
        # 100 % entsprechen t_basis; 200 % der doppelten Laufzeit.
        fortschritt = min(200.0, self.fortschritt.get() + 100.0 * dt / self.t_basis)
        self.fortschritt.set(fortschritt)
        self.slider_bewegt()
        if fortschritt >= 200:
            self.pause()
        else:
            self.animation_job = self.root.after(33, self.animationsschritt)

    def reset(self):
        self.pause()
        self.fortschritt.set(0)
        self.t = 0.0
        self.zeichnen()

    def neustart(self):
        self.pause()
        try:
            self.berechne_t_basis()
            self.fortschritt.set(0)
            self.t = 0.0
            self.zeichnen()
        except (tk.TclError, ValueError) as e:
            messagebox.showerror("Ungültige Eingabe", str(e))


if __name__ == "__main__":
    root = tk.Tk()
    app = WellenApp(root)
    root.mainloop()
