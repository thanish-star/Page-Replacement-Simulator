"""
gui/main_window.py  —  Dark Theme + Splash Screen + Simulator
"""

import sys, os, threading, time

GUI_DIR      = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(GUI_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import tkinter as tk
from tkinter import ttk, messagebox

from core import simulator
from analytics import charts as ch

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.pyplot as plt

# ══════════════════════════════════════════════════════════════════════════════
#  DARK THEME COLOURS
# ══════════════════════════════════════════════════════════════════════════════
BG          = "#0F0F1A"   # deep dark background
CARD        = "#1A1A2E"   # card / panel background
CARD2       = "#16213E"   # slightly lighter card
ACCENT      = "#7C6FF7"   # purple accent
ACCENT2     = "#5A54D4"   # darker purple
HIT_C       = "#22C55E"   # green  for hits
FAULT_C     = "#EF4444"   # red    for faults
GOLD        = "#F59E0B"   # gold   for LFU
TEAL        = "#14B8A6"   # teal   for LRU
TEXT1       = "#F1F1F5"   # primary text
TEXT2       = "#9090B0"   # secondary text
BORDER      = "#2A2A45"   # border colour
TOPBAR      = "#13132B"   # top bar

ALGO_COLORS = {
    "fifo"    : ACCENT,
    "lru"     : TEAL,
    "lfu"     : GOLD,
    "optimal" : "#EF4444",
}
ALGO_LABELS = {
    "fifo": "FIFO", "lru": "LRU",
    "lfu": "LFU",  "optimal": "Optimal",
}


# ══════════════════════════════════════════════════════════════════════════════
#  SPLASH / FRONT PAGE
# ══════════════════════════════════════════════════════════════════════════════
class SplashScreen(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Page Replacement Simulator")
        self.geometry("900x580")
        self.configure(bg=BG)
        self.resizable(False, False)
        self._center()
        self._build()

    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 900) // 2
        y  = (sh - 580) // 2
        self.geometry(f"900x580+{x}+{y}")

    def _build(self):
        # ── Background canvas with grid pattern ──────────────────────────────
        canvas = tk.Canvas(self, bg=BG, highlightthickness=0)
        canvas.place(x=0, y=0, relwidth=1, relheight=1)

        # Draw faint grid dots
        for gx in range(0, 900, 40):
            for gy in range(0, 580, 40):
                canvas.create_oval(gx-1, gy-1, gx+1, gy+1,
                                   fill="#1E1E3A", outline="")

        # Glowing accent circle (decorative)
        canvas.create_oval(620, 80, 880, 340,
                           fill="#12123A", outline=ACCENT, width=1)
        canvas.create_oval(650, 110, 850, 310,
                           fill="#14144A", outline="", width=0)

        # Small floating page boxes (decorative)
        boxes = [
            (660, 130, "P7"), (720, 180, "P0"), (770, 140, "P2"),
            (810, 200, "P3"), (680, 240, "P1"), (750, 270, "P4"),
        ]
        colors = [ACCENT, TEAL, GOLD, FAULT_C, HIT_C, ACCENT2]
        for i, (bx, by, lbl) in enumerate(boxes):
            c = colors[i % len(colors)]
            canvas.create_rectangle(bx, by, bx+44, by+36,
                                    fill=CARD2, outline=c, width=1)
            canvas.create_text(bx+22, by+18, text=lbl,
                               fill=c, font=("Segoe UI", 10, "bold"))

        # ── Left content ─────────────────────────────────────────────────────
        # Badge
        badge = tk.Label(self, text="  OS PROJECT  ",
                         font=("Segoe UI", 9, "bold"),
                         fg=ACCENT, bg="#1E1832",
                         relief="flat", padx=8, pady=4)
        badge.place(x=60, y=80)

        # Title
        tk.Label(self, text="Page Replacement",
                 font=("Segoe UI", 32, "bold"),
                 fg=TEXT1, bg=BG).place(x=60, y=120)
        tk.Label(self, text="Algorithm Simulator",
                 font=("Segoe UI", 32, "bold"),
                 fg=ACCENT, bg=BG).place(x=60, y=170)

        # Subtitle
        tk.Label(self,
                 text="Simulate & compare FIFO · LRU · LFU · Optimal\n"
                      "with step-by-step frame visualization & analytics.",
                 font=("Segoe UI", 11),
                 fg=TEXT2, bg=BG, justify="left"
                 ).place(x=62, y=235)

        # ── Algorithm pills ───────────────────────────────────────────────────
        pill_frame = tk.Frame(self, bg=BG)
        pill_frame.place(x=60, y=300)
        pills = [("FIFO", ACCENT), ("LRU", TEAL),
                 ("LFU", GOLD),   ("Optimal", FAULT_C)]
        for name, col in pills:
            tk.Label(pill_frame, text=f"  {name}  ",
                     font=("Segoe UI", 10, "bold"),
                     fg=col, bg=CARD2,
                     relief="flat", padx=6, pady=4
                     ).pack(side="left", padx=4)

        # ── Stats row ─────────────────────────────────────────────────────────
        stats_frame = tk.Frame(self, bg=BG)
        stats_frame.place(x=60, y=365)
        stats = [("4", "Algorithms"),
                 ("∞", "Reference Strings"),
                 ("8", "Max Frames")]
        for val, lbl in stats:
            box = tk.Frame(stats_frame, bg=CARD, width=110, height=64,
                           highlightthickness=1,
                           highlightbackground=BORDER)
            box.pack(side="left", padx=6)
            box.pack_propagate(False)
            tk.Label(box, text=val, font=("Segoe UI", 20, "bold"),
                     fg=ACCENT, bg=CARD).pack(pady=(10, 0))
            tk.Label(box, text=lbl, font=("Segoe UI", 8),
                     fg=TEXT2, bg=CARD).pack()

        # ── Run Simulation button ─────────────────────────────────────────────
        run_btn = tk.Button(self,
                            text="  ▶   RUN SIMULATION  ",
                            font=("Segoe UI", 13, "bold"),
                            fg="white", bg=ACCENT,
                            activebackground=ACCENT2,
                            activeforeground="white",
                            relief="flat", cursor="hand2",
                            padx=20, pady=14,
                            command=self._launch_simulator)
        run_btn.place(x=60, y=460)

        # Hover effect
        run_btn.bind("<Enter>",
                     lambda e: run_btn.configure(bg=ACCENT2))
        run_btn.bind("<Leave>",
                     lambda e: run_btn.configure(bg=ACCENT))

        # ── Footer ────────────────────────────────────────────────────────────
        tk.Label(self,
                 text="Built with Python · Tkinter · Matplotlib",
                 font=("Segoe UI", 8),
                 fg="#404060", bg=BG
                 ).place(x=60, y=545)

        # Version tag
        tk.Label(self, text="v1.0",
                 font=("Segoe UI", 8),
                 fg="#404060", bg=BG
                 ).place(x=840, y=545)

    def _launch_simulator(self):
        self.destroy()
        app = SimulatorApp()
        app.mainloop()


# ══════════════════════════════════════════════════════════════════════════════
#  MAIN SIMULATOR WINDOW  (dark theme)
# ══════════════════════════════════════════════════════════════════════════════
class SimulatorApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Page Replacement Algorithm Simulator")
        self.geometry("1200x780")
        self.configure(bg=BG)
        self.minsize(960, 640)
        self._center()

        # State
        self.sim_results  = {}
        self.pages        = []
        self.n_frames     = 3
        self.current_step = 0
        self.total_steps  = 0
        self.playing      = False

        self.algo_vars = {
            "fifo"    : tk.BooleanVar(value=True),
            "lru"     : tk.BooleanVar(value=True),
            "lfu"     : tk.BooleanVar(value=True),
            "optimal" : tk.BooleanVar(value=True),
        }

        self._apply_styles()
        self._build_ui()

    def _center(self):
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        x  = (sw - 1200) // 2
        y  = (sh - 780)  // 2
        self.geometry(f"1200x780+{x}+{y}")

    # ── Dark ttk styles ───────────────────────────────────────────────────────
    def _apply_styles(self):
        s = ttk.Style(self)
        s.theme_use("clam")

        # Notebook tabs
        s.configure("TNotebook",
                    background=BG, borderwidth=0)
        s.configure("TNotebook.Tab",
                    background=CARD, foreground=TEXT2,
                    padding=[14, 7],
                    font=("Segoe UI", 10))
        s.map("TNotebook.Tab",
              background=[("selected", ACCENT)],
              foreground=[("selected", "white")])

        # Progress bar
        s.configure("dark.Horizontal.TProgressbar",
                    troughcolor=BORDER,
                    background=ACCENT,
                    thickness=6, borderwidth=0)

        # Scrollbar
        s.configure("Vertical.TScrollbar",
                    background=CARD, troughcolor=BG,
                    borderwidth=0, arrowcolor=TEXT2)

    # ── Top bar ───────────────────────────────────────────────────────────────
    def _build_ui(self):
        top = tk.Frame(self, bg=TOPBAR, height=52)
        top.pack(fill="x")
        top.pack_propagate(False)

        tk.Label(top,
                 text="  ◈  Page Replacement Algorithm Simulator",
                 font=("Segoe UI", 13, "bold"),
                 fg=TEXT1, bg=TOPBAR
                 ).pack(side="left", padx=14, pady=14)

        # Back to home button
        tk.Button(top, text="⌂  Home",
                  font=("Segoe UI", 9),
                  fg=TEXT2, bg=TOPBAR,
                  activebackground=CARD,
                  activeforeground=TEXT1,
                  relief="flat", cursor="hand2",
                  bd=0, padx=10,
                  command=self._go_home
                  ).pack(side="right", padx=14)

        # Theme badge
        tk.Label(top, text=" ◑ Dark ",
                 font=("Segoe UI", 8),
                 fg=ACCENT, bg="#1E1E3A",
                 ).pack(side="right", padx=4, pady=16)

        # Body
        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=10, pady=10)

        left  = self._build_left(body)
        right = self._build_right(body)
        left.pack (side="left", fill="y",    padx=(0, 8))
        right.pack(side="left", fill="both", expand=True)

    def _go_home(self):
        self.destroy()
        splash = SplashScreen()
        splash.mainloop()

    # ── Left panel ────────────────────────────────────────────────────────────
    def _build_left(self, parent):
        panel = tk.Frame(parent, bg=CARD, width=275,
                         highlightthickness=1,
                         highlightbackground=BORDER)
        panel.pack_propagate(False)

        # Reference string
        self._sec(panel, "REFERENCE STRING")
        self.ref_var = tk.StringVar(value="7,0,1,2,0,3,0,4,2,3,0,3,2")
        tk.Entry(panel, textvariable=self.ref_var,
                 font=("Courier New", 11),
                 bg=CARD2, relief="flat", bd=6,
                 fg=TEXT1, insertbackground=ACCENT,
                 ).pack(fill="x", padx=12, pady=(0, 4))

        tk.Button(panel, text="⟳  Generate Random",
                  command=self._random_ref,
                  bg=CARD, fg=ACCENT,
                  activebackground=CARD2,
                  activeforeground=ACCENT,
                  relief="flat", font=("Segoe UI", 9),
                  cursor="hand2", bd=0
                  ).pack(anchor="w", padx=14, pady=(0, 6))

        # Number of frames
        self._sec(panel, "NUMBER OF FRAMES")
        self.frame_var = tk.IntVar(value=3)
        frm_row = tk.Frame(panel, bg=CARD)
        frm_row.pack(fill="x", padx=12, pady=(0, 6))
        for v in range(1, 9):
            tk.Radiobutton(frm_row, text=str(v),
                           variable=self.frame_var, value=v,
                           bg=CARD, fg=TEXT1,
                           selectcolor=ACCENT,
                           activebackground=CARD,
                           activeforeground=TEXT1,
                           font=("Segoe UI", 10),
                           cursor="hand2"
                           ).pack(side="left")

        # Algorithms
        self._sec(panel, "ALGORITHMS")
        for algo, var in self.algo_vars.items():
            col = ALGO_COLORS[algo]
            tk.Checkbutton(panel,
                           text=f"  ▪  {ALGO_LABELS[algo]}",
                           variable=var,
                           font=("Segoe UI", 11, "bold"),
                           fg=col, bg=CARD,
                           selectcolor=CARD,
                           activebackground=CARD,
                           activeforeground=col,
                           cursor="hand2", relief="flat"
                           ).pack(anchor="w", padx=14, pady=2)

        tk.Frame(panel, bg=BORDER, height=1
                 ).pack(fill="x", padx=10, pady=10)

        # Run button
        tk.Button(panel, text="▶   RUN SIMULATION",
                  command=self._run,
                  bg=ACCENT, fg="white",
                  font=("Segoe UI", 12, "bold"),
                  relief="flat", cursor="hand2",
                  activebackground=ACCENT2,
                  activeforeground="white",
                  pady=10
                  ).pack(fill="x", padx=12)

        # Playback controls
        self._sec(panel, "PLAYBACK")
        ctrl = tk.Frame(panel, bg=CARD)
        ctrl.pack(padx=12, fill="x")

        bkw = dict(relief="flat", cursor="hand2",
                   font=("Segoe UI", 13), bd=0)

        self.btn_back = tk.Button(ctrl, text="⏮",
                                  bg=CARD2, fg=TEXT1,
                                  activebackground=CARD,
                                  activeforeground=TEXT1,
                                  command=self._step_back,
                                  state="disabled", **bkw)
        self.btn_play = tk.Button(ctrl, text="▶",
                                  bg=ACCENT, fg="white",
                                  activebackground=ACCENT2,
                                  activeforeground="white",
                                  command=self._toggle_play,
                                  state="disabled", **bkw)
        self.btn_fwd  = tk.Button(ctrl, text="⏭",
                                  bg=CARD2, fg=TEXT1,
                                  activebackground=CARD,
                                  activeforeground=TEXT1,
                                  command=self._step_fwd,
                                  state="disabled", **bkw)
        self.btn_rst  = tk.Button(ctrl, text="↺",
                                  bg=CARD2, fg=FAULT_C,
                                  activebackground=CARD,
                                  activeforeground=FAULT_C,
                                  command=self._reset,
                                  state="disabled", **bkw)
        for b in [self.btn_back, self.btn_play,
                  self.btn_fwd,  self.btn_rst]:
            b.pack(side="left", padx=5, pady=6)

        # Speed
        spd = tk.Frame(panel, bg=CARD)
        spd.pack(fill="x", padx=12)
        tk.Label(spd, text="Speed",
                 font=("Segoe UI", 9),
                 fg=TEXT2, bg=CARD).pack(side="left")
        self.speed_var = tk.IntVar(value=5)
        tk.Scale(spd, from_=1, to=10,
                 orient="horizontal",
                 variable=self.speed_var,
                 bg=CARD, fg=TEXT1,
                 highlightthickness=0,
                 troughcolor=CARD2,
                 activebackground=ACCENT,
                 sliderrelief="flat",
                 showvalue=False
                 ).pack(side="left", fill="x", expand=True)

        # Step label
        self.step_lbl = tk.Label(panel, text="Step: —",
                                 font=("Segoe UI", 9),
                                 fg=TEXT2, bg=CARD)
        self.step_lbl.pack(anchor="w", padx=14, pady=(6, 2))

        # Progress bar
        self.prog_var = tk.DoubleVar(value=0)
        ttk.Progressbar(panel,
                        variable=self.prog_var,
                        maximum=100,
                        style="dark.Horizontal.TProgressbar"
                        ).pack(fill="x", padx=12, pady=(0, 10))

        # Quick stats
        self._sec(panel, "QUICK STATS")
        self.stats_lbl = tk.Label(panel,
                                  text="Run a simulation to see stats.",
                                  font=("Segoe UI", 9),
                                  fg=TEXT2, bg=CARD,
                                  justify="left", wraplength=230)
        self.stats_lbl.pack(anchor="w", padx=14, pady=(0, 10))

        return panel

    # ── Right panel ───────────────────────────────────────────────────────────
    def _build_right(self, parent):
        nb = ttk.Notebook(parent)

        self.vis_tab = tk.Frame(nb, bg=BG)
        nb.add(self.vis_tab, text="  Frame Viewer  ")
        self._build_viewer(self.vis_tab)

        self.ana_tab = tk.Frame(nb, bg=BG)
        nb.add(self.ana_tab, text="  Analytics  ")
        self._build_analytics(self.ana_tab)

        return nb

    def _build_viewer(self, parent):
        # Reference string row
        ref_card = tk.Frame(parent, bg=CARD,
                            highlightthickness=1,
                            highlightbackground=BORDER)
        ref_card.pack(fill="x", padx=6, pady=(6, 4))
        tk.Label(ref_card, text="Reference String",
                 font=("Segoe UI", 9, "bold"),
                 fg=TEXT2, bg=CARD
                 ).pack(anchor="w", padx=10, pady=(6, 2))
        self.ref_badge_frame = tk.Frame(ref_card, bg=CARD)
        self.ref_badge_frame.pack(fill="x", padx=10, pady=(0, 8))

        # Scrollable panels
        outer = tk.Frame(parent, bg=BG)
        outer.pack(fill="both", expand=True, padx=6, pady=4)

        cvs = tk.Canvas(outer, bg=BG, highlightthickness=0)
        scr = ttk.Scrollbar(outer, orient="vertical", command=cvs.yview)
        self.panels_host = tk.Frame(cvs, bg=BG)
        self.panels_host.bind(
            "<Configure>",
            lambda e: cvs.configure(scrollregion=cvs.bbox("all")))
        cvs.create_window((0, 0), window=self.panels_host, anchor="nw")
        cvs.configure(yscrollcommand=scr.set)
        cvs.pack(side="left",  fill="both", expand=True)
        scr.pack(side="right", fill="y")
        cvs.bind_all("<MouseWheel>",
                     lambda e: cvs.yview_scroll(
                         int(-1*(e.delta/120)), "units"))

    def _build_analytics(self, parent):
        if not ch.CHARTS_AVAILABLE:
            tk.Label(parent,
                     text="Install matplotlib & numpy:\n\npip install matplotlib numpy seaborn",
                     font=("Segoe UI", 12), fg=TEXT2, bg=BG
                     ).pack(expand=True)
            return

        inner = ttk.Notebook(parent)
        inner.pack(fill="both", expand=True, padx=6, pady=6)
        self.chart_frames = {}
        for name in ["Fault Comparison", "Cumulative Faults",
                     "Heatmap", "Summary Table"]:
            f = tk.Frame(inner, bg=CARD)
            inner.add(f, text=f"  {name}  ")
            tk.Label(f, text="Run a simulation first.",
                     font=("Segoe UI", 11),
                     fg=TEXT2, bg=CARD).pack(expand=True)
            self.chart_frames[name] = f

    # ── Helpers ───────────────────────────────────────────────────────────────
    def _sec(self, parent, text):
        tk.Label(parent, text=text,
                 font=("Segoe UI", 8, "bold"),
                 fg=TEXT2, bg=CARD
                 ).pack(anchor="w", padx=12, pady=(10, 3))

    def _set_controls(self, on):
        state = "normal" if on else "disabled"
        for b in [self.btn_back, self.btn_play,
                  self.btn_fwd,  self.btn_rst]:
            b.configure(state=state)

    def _random_ref(self):
        import random
        arr = [str(random.randint(0, 7)) for _ in range(15)]
        self.ref_var.set(",".join(arr))

    # ── Simulation ────────────────────────────────────────────────────────────
    def _run(self):
        try:
            raw   = self.ref_var.get().strip()
            pages = [int(x.strip()) for x in raw.split(",") if x.strip()]
        except ValueError:
            messagebox.showerror("Input Error",
                                 "Use comma-separated integers.\nExample: 7,0,1,2,0,3")
            return
        if not pages:
            messagebox.showerror("Input Error", "Reference string is empty.")
            return
        algos = [a for a, v in self.algo_vars.items() if v.get()]
        if not algos:
            messagebox.showerror("Input Error", "Select at least one algorithm.")
            return

        self.pages        = pages
        self.n_frames     = self.frame_var.get()
        self.total_steps  = len(pages)
        self.current_step = 0
        self.playing      = False
        self.btn_play.configure(text="▶")

        all_res = simulator.run_all(pages, self.n_frames)
        self.sim_results = {a: all_res[a] for a in algos}

        self._build_ref_badges()
        self._build_algo_panels()
        self._render_step()
        self._update_stats()
        if ch.CHARTS_AVAILABLE:
            self._refresh_charts()
        self._set_controls(True)

    def _build_ref_badges(self):
        for w in self.ref_badge_frame.winfo_children():
            w.destroy()
        self.badges = []
        for i, p in enumerate(self.pages):
            lbl = tk.Label(self.ref_badge_frame,
                           text=str(p), width=2,
                           font=("Segoe UI", 11, "bold"),
                           bg=CARD2, fg=ACCENT,
                           relief="flat", padx=4, pady=3)
            lbl.pack(side="left", padx=2, pady=2)
            self.badges.append(lbl)

    def _build_algo_panels(self):
        for w in self.panels_host.winfo_children():
            w.destroy()
        self.algo_ui = {}

        for algo, res in self.sim_results.items():
            col = ALGO_COLORS[algo]

            card = tk.Frame(self.panels_host, bg=CARD,
                            highlightthickness=1,
                            highlightbackground=BORDER)
            card.pack(fill="x", padx=6, pady=4)

            # Header
            hdr = tk.Frame(card, bg=CARD2)
            hdr.pack(fill="x")
            # Coloured left bar
            tk.Frame(hdr, bg=col, width=4).pack(side="left", fill="y")
            tk.Label(hdr, text=f"  {ALGO_LABELS[algo]}",
                     font=("Segoe UI", 11, "bold"),
                     fg=col, bg=CARD2
                     ).pack(side="left", pady=6)
            status = tk.Label(hdr, text="",
                              font=("Segoe UI", 10),
                              fg=TEXT2, bg=CARD2)
            status.pack(side="right", padx=10)

            # Table host
            tbl = tk.Frame(card, bg=CARD)
            tbl.pack(fill="x", padx=8, pady=6)

            # Stats bar
            sbar = tk.Frame(card, bg=CARD2)
            sbar.pack(fill="x")
            fv = tk.StringVar(value="Faults: 0")
            hv = tk.StringVar(value="Hits: 0")
            rv = tk.StringVar(value="Hit ratio: 0%")
            for var, c in [(fv, FAULT_C), (hv, HIT_C), (rv, ACCENT)]:
                tk.Label(sbar, textvariable=var,
                         font=("Segoe UI", 9, "bold"),
                         fg=c, bg=CARD2
                         ).pack(side="left", padx=12, pady=4)

            self.algo_ui[algo] = {
                "table"  : tbl,
                "status" : status,
                "faults" : fv,
                "hits"   : hv,
                "ratio"  : rv,
            }

    # ── Render step ───────────────────────────────────────────────────────────
    def _render_step(self):
        step = self.current_step

        # Reference badges
        for i, badge in enumerate(self.badges):
            if i == step:
                badge.configure(bg=ACCENT, fg="white")
            elif i < step:
                badge.configure(bg="#2A2A45", fg=TEXT2)
            else:
                badge.configure(bg=CARD2, fg=ACCENT)

        # Progress
        self.prog_var.set((step + 1) / self.total_steps * 100)
        self.step_lbl.configure(
            text=f"Step: {step + 1} / {self.total_steps}")

        # Per-algorithm tables
        for algo, res in self.sim_results.items():
            trace = res["trace"]
            t     = trace[step]
            ui    = self.algo_ui[algo]

            for w in ui["table"].winfo_children():
                w.destroy()

            show_from  = max(0, step - 12)
            show_range = range(show_from, step + 1)

            # Header row
            tk.Label(ui["table"], text="Frame",
                     width=5, font=("Segoe UI", 8, "bold"),
                     fg=TEXT2, bg=CARD
                     ).grid(row=0, column=0, padx=2, pady=2)

            for ci, s in enumerate(show_range):
                is_curr = (s == step)
                bg = ACCENT  if is_curr else CARD2
                fg = "white" if is_curr else TEXT2
                tk.Label(ui["table"], text=str(self.pages[s]),
                         width=3, font=("Segoe UI", 9, "bold"),
                         bg=bg, fg=fg, relief="flat"
                         ).grid(row=0, column=ci+1, padx=1, pady=1)

            # Frame rows
            for fi in range(self.n_frames):
                tk.Label(ui["table"], text=f"F{fi+1}",
                         width=5, font=("Segoe UI", 9),
                         fg=TEXT2, bg=CARD
                         ).grid(row=fi+1, column=0, padx=2, pady=1)

                for ci, s in enumerate(show_range):
                    sd      = trace[s]
                    val     = sd["frames"][fi] if fi < len(sd["frames"]) else ""
                    is_curr = (s == step)
                    is_new  = (is_curr and not sd["hit"]
                               and val == sd["page"])

                    if is_new:
                        cbg, cfg = "#3A1A1A", FAULT_C
                    elif is_curr:
                        cbg, cfg = "#1E1E3A", ACCENT
                    else:
                        cbg, cfg = CARD, TEXT1

                    tk.Label(ui["table"],
                             text=str(val) if val != "" else "·",
                             width=3, font=("Segoe UI", 10),
                             bg=cbg, fg=cfg, relief="flat"
                             ).grid(row=fi+1, column=ci+1,
                                    padx=1, pady=1)

            # H/F row
            tk.Label(ui["table"], text="H/F",
                     width=5, font=("Segoe UI", 8, "bold"),
                     fg=TEXT2, bg=CARD
                     ).grid(row=self.n_frames+1, column=0,
                            padx=2, pady=1)

            for ci, s in enumerate(show_range):
                sd  = trace[s]
                lbl = "H" if sd["hit"] else "F"
                col = HIT_C if sd["hit"] else FAULT_C
                tk.Label(ui["table"], text=lbl,
                         width=3, font=("Segoe UI", 9, "bold"),
                         bg=CARD, fg=col
                         ).grid(row=self.n_frames+1, column=ci+1,
                                padx=1, pady=1)

            # Stats
            total = t["faults"] + t["hits"]
            ui["status"].configure(
                text="✓ Hit" if t["hit"] else "✗ Fault",
                fg=HIT_C if t["hit"] else FAULT_C)
            ui["faults"].set(f"Faults: {t['faults']}")
            ui["hits"].set(f"Hits: {t['hits']}")
            ui["ratio"].set(
                f"Hit ratio: {t['hits']/total:.1%}" if total else "Hit ratio: 0%")

    def _update_stats(self):
        min_f = min(r["total_faults"] for r in self.sim_results.values())
        lines = []
        for algo, res in self.sim_results.items():
            star = " ★" if res["total_faults"] == min_f else ""
            lines.append(
                f"{ALGO_LABELS[algo]}: "
                f"{res['total_faults']} faults  "
                f"{res['hit_ratio']:.1%} hit{star}")
        self.stats_lbl.configure(text="\n".join(lines))

    # ── Playback ──────────────────────────────────────────────────────────────
    def _step_fwd(self):
        if self.current_step < self.total_steps - 1:
            self.current_step += 1
            self._render_step()

    def _step_back(self):
        if self.current_step > 0:
            self.current_step -= 1
            self._render_step()

    def _toggle_play(self):
        self.playing = not self.playing
        self.btn_play.configure(text="⏸" if self.playing else "▶")
        if self.playing:
            threading.Thread(target=self._play_loop, daemon=True).start()

    def _play_loop(self):
        while self.playing and self.current_step < self.total_steps - 1:
            self.after(0, self._step_fwd)
            time.sleep(max(0.05, 1.2 / self.speed_var.get()))
        self.playing = False
        self.after(0, lambda: self.btn_play.configure(text="▶"))

    def _reset(self):
        self.playing      = False
        self.current_step = 0
        self.btn_play.configure(text="▶")
        self._render_step()

    # ── Charts ────────────────────────────────────────────────────────────────
    def _refresh_charts(self):
        # Dark matplotlib style
        plt.rcParams.update({
            "figure.facecolor" : CARD,
            "axes.facecolor"   : CARD2,
            "axes.edgecolor"   : BORDER,
            "axes.labelcolor"  : TEXT2,
            "text.color"       : TEXT1,
            "xtick.color"      : TEXT2,
            "ytick.color"      : TEXT2,
            "grid.color"       : BORDER,
        })

        chart_fns = [
            ("Fault Comparison",  ch.bar_chart_faults,            {"results": self.sim_results}),
            ("Cumulative Faults", ch.line_chart_cumulative_faults, {"results": self.sim_results}),
            ("Heatmap",           ch.heatmap_access_frequency,     {"pages":   self.pages}),
            ("Summary Table",     ch.summary_table_figure,         {"results": self.sim_results}),
        ]
        for name, fn, kwargs in chart_fns:
            frame = self.chart_frames[name]
            for w in frame.winfo_children():
                w.destroy()
            try:
                fig    = fn(**kwargs)
                fig.patch.set_facecolor(CARD)
                canvas = FigureCanvasTkAgg(fig, master=frame)
                canvas.draw()
                canvas.get_tk_widget().configure(bg=CARD)
                canvas.get_tk_widget().pack(fill="both", expand=True,
                                            padx=8, pady=8)
                plt.close(fig)
            except Exception as e:
                tk.Label(frame, text=f"Chart error:\n{e}",
                         font=("Segoe UI", 10),
                         fg=FAULT_C, bg=CARD).pack(expand=True)


# ══════════════════════════════════════════════════════════════════════════════
def launch():
    splash = SplashScreen()
    splash.mainloop()


if __name__ == "__main__":
    launch()