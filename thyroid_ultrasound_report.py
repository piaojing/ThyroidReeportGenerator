"""
Thyroid Ultrasound Report (ACR TI-RADS)
Tkinter GUI — generates Impression & Recommendation from entered data.

Requirements: Python 3.8+, tkinter (standard library on Windows/macOS;
on Linux install python3-tk: sudo apt-get install python3-tk)
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext, font as tkfont
import math

# ─────────────────────────────────────────────────────────────
# THEME / STYLE CONSTANTS
# ─────────────────────────────────────────────────────────────
C_BG        = "#f4f7fb"          # window background
C_HEADER_BG = "#1a3c5e"          # deep navy header
C_HEADER_FG = "#ffffff"
C_SECTION   = "#2c5f8a"          # section title bar bg
C_SECTION_FG= "#ffffff"
C_FRAME_BG  = "#ffffff"          # card background
C_BORDER    = "#b0c4de"
C_ACCENT    = "#2c7be5"          # primary button
C_ACCENT_HV = "#1a5fba"
C_CLEAR     = "#e8ecf1"
C_RESULT_BG = "#f0f5ff"
C_LABEL     = "#1d2d44"
C_MUTED     = "#6b7c93"
C_RED       = "#c0392b"
C_GREEN     = "#27ae60"
C_ORANGE    = "#e67e22"
C_YELLOW    = "#f1c40f"

FONT_TITLE  = ("Segoe UI", 15, "bold")
FONT_SECT   = ("Segoe UI", 12, "bold")
FONT_LABEL  = ("Segoe UI", 11)
FONT_SMALL  = ("Segoe UI", 10)
FONT_RESULT = ("Courier New", 12)


# ─────────────────────────────────────────────────────────────
# TI-RADS LOGIC
# ─────────────────────────────────────────────────────────────
def tirads_category(points: int) -> tuple[str, str]:
    """Return (category_label, recommendation_text)."""
    if points == 0:
        return "TR1 – Benign", "No FNA or follow-up required."
    elif points == 2:
        return "TR2 – Not Suspicious", "No FNA or follow-up required."
    elif points == 3:
        return "TR3 – Mildly Suspicious", (
            "FNA if ≥ 2.5 cm; follow-up ultrasound if ≥ 1.5 cm."
        )
    elif 4 <= points <= 6:
        return "TR4 – Moderately Suspicious", (
            "FNA if ≥ 1.5 cm; follow-up ultrasound if ≥ 1.0 cm."
        )
    else:  # ≥ 7
        return "TR5 – Highly Suspicious", (
            "FNA if ≥ 1.0 cm; follow-up ultrasound if ≥ 0.5 cm."
        )


def calc_volume(d1, d2, d3) -> float:
    """Ellipsoid volume in mL (cm inputs)."""
    return round(math.pi / 6 * d1 * d2 * d3, 2)


# ─────────────────────────────────────────────────────────────
# HELPER WIDGETS
# ─────────────────────────────────────────────────────────────
def section_header(parent, text, pady=(10, 4)):
    bar = tk.Frame(parent, bg=C_SECTION, bd=0)
    bar.pack(fill="x", pady=pady)
    tk.Label(bar, text=text, bg=C_SECTION, fg=C_SECTION_FG,
             font=FONT_SECT, padx=8, pady=4).pack(side="left")


def card(parent, pady=4, padx=6):
    f = tk.Frame(parent, bg=C_FRAME_BG, bd=1, relief="solid",
                 highlightbackground=C_BORDER, highlightthickness=1)
    f.pack(fill="x", padx=padx, pady=pady)
    return f


def lbl(parent, text, row, col, sticky="e", padx=(6, 2), pady=2,
        font=FONT_LABEL, fg=C_LABEL):
    tk.Label(parent, text=text, bg=C_FRAME_BG, font=font,
             fg=fg).grid(row=row, column=col, sticky=sticky,
                         padx=padx, pady=pady)


def entry(parent, textvariable, row, col, width=8, padx=(0, 6)):
    e = tk.Entry(parent, textvariable=textvariable, width=width,
                 relief="solid", bd=1, font=FONT_LABEL,
                 highlightbackground=C_BORDER, highlightthickness=1)
    e.grid(row=row, column=col, sticky="w", padx=padx, pady=2)
    return e


def radio_group(parent, var, options, start_row, col_label=0, col_radio=1):
    """options: list of (label, value)"""
    for i, (text, val) in enumerate(options):
        r = start_row + i
        tk.Radiobutton(parent, text=text, variable=var, value=val,
                       bg=C_FRAME_BG, activebackground=C_FRAME_BG,
                       font=FONT_LABEL, fg=C_LABEL,
                       selectcolor=C_ACCENT).grid(
            row=r, column=col_label, columnspan=2,
            sticky="w", padx=12, pady=1)


# ─────────────────────────────────────────────────────────────
# NODULE FRAME  (reusable for up to N nodules)
# ─────────────────────────────────────────────────────────────
class NoduleFrame(tk.LabelFrame):
    COMP_OPTS = [
        ("Cystic or almost completely cystic (0 pts)", 0),
        ("Spongiform (0 pts)", 0),
        ("Mixed cystic and solid (1 pt)", 1),
        ("Solid or almost completely solid (2 pts)", 2),
    ]
    ECHO_OPTS = [
        ("Anechoic (0 pts)", 0),
        ("Hyperechoic or isoechoic (1 pt)", 1),
        ("Hypoechoic (2 pts)", 2),
        ("Very hypoechoic (3 pts)", 3),
    ]
    SHAPE_OPTS = [
        ("Wider-than-tall (0 pts)", 0),
        ("Taller-than-wide (3 pts)", 3),
    ]
    MARGIN_OPTS = [
        ("Smooth (0 pts)", 0),
        ("Ill-defined (0 pts)", 0),
        ("Lobulated / Irregular (2 pts)", 2),
        ("Extrathyroidal extension (3 pts)", 3),
    ]
    FOCI_OPTS = [
        ("None or large comet-tail artifacts (0 pts)", 0),
        ("Macrocalcifications (1 pt)", 1),
        ("Peripheral/rim calcifications (2 pts)", 2),
        ("Punctate echogenic foci (3 pts)", 3),
    ]

    def __init__(self, parent, number: int, **kw):
        super().__init__(parent, text=f"  Nodule #{number}  ",
                         bg=C_BG, fg=C_SECTION, font=FONT_SECT,
                         bd=2, relief="groove", **kw)
        self.number = number
        self._build()

    def _build(self):
        # Location & size
        top = card(self, pady=4)
        top.columnconfigure(1, weight=1)

        lbl(top, "Location:", 0, 0)
        self.location = tk.StringVar()
        tk.Entry(top, textvariable=self.location, width=30,
                 relief="solid", bd=1, font=FONT_LABEL).grid(
            row=0, column=1, columnspan=5, sticky="w", padx=(0, 6), pady=2)

        lbl(top, "Size (mm):", 1, 0)
        self.sz1 = tk.StringVar()
        self.sz2 = tk.StringVar()
        self.sz3 = tk.StringVar()
        entry(top, self.sz1, 1, 1, width=6)
        tk.Label(top, text="×", bg=C_FRAME_BG, font=FONT_LABEL).grid(row=1, column=2)
        entry(top, self.sz2, 1, 3, width=6)
        tk.Label(top, text="×", bg=C_FRAME_BG, font=FONT_LABEL).grid(row=1, column=4)
        entry(top, self.sz3, 1, 5, width=6)

        # ACR TI-RADS feature columns
        feat = card(self, pady=4)
        cols = [tk.Frame(feat, bg=C_FRAME_BG) for _ in range(5)]
        headers = ["Composition", "Echogenicity", "Shape", "Margins", "Echogenic Foci"]
        opts_list = [self.COMP_OPTS, self.ECHO_OPTS, self.SHAPE_OPTS,
                     self.MARGIN_OPTS, self.FOCI_OPTS]

        self.comp   = tk.IntVar(value=-1)
        self.echo   = tk.IntVar(value=-1)
        self.shape  = tk.IntVar(value=-1)
        self.margin = tk.IntVar(value=-1)
        self.foci   = tk.IntVar(value=-1)
        vars_ = [self.comp, self.echo, self.shape, self.margin, self.foci]

        for i, (col_frame, hdr, opts, var) in enumerate(
                zip(cols, headers, opts_list, vars_)):
            col_frame.pack(side="left", fill="both", expand=True,
                           padx=4, pady=4, anchor="n")
            tk.Label(col_frame, text=hdr, bg=C_FRAME_BG,
                     fg=C_SECTION, font=FONT_SECT).pack(anchor="w")
            tk.Frame(col_frame, bg=C_BORDER, height=1).pack(fill="x", pady=2)
            for text, val in opts:
                tk.Radiobutton(col_frame, text=text, variable=var, value=val,
                               bg=C_FRAME_BG, activebackground=C_FRAME_BG,
                               font=FONT_SMALL, fg=C_LABEL,
                               selectcolor=C_ACCENT,
                               wraplength=140, justify="left").pack(
                    anchor="w", pady=1)

        # Live score display
        score_row = card(self, pady=2)
        self.score_lbl = tk.Label(score_row, text="TI-RADS Points: —",
                                  bg=C_FRAME_BG, font=FONT_SECT, fg=C_SECTION)
        self.score_lbl.pack(side="left", padx=10, pady=4)
        self.cat_lbl = tk.Label(score_row, text="Category: —",
                                bg=C_FRAME_BG, font=FONT_SECT, fg=C_MUTED)
        self.cat_lbl.pack(side="left", padx=10)

        for v in vars_:
            v.trace_add("write", self._update_score)

    def _update_score(self, *_):
        vals = [self.comp.get(), self.echo.get(), self.shape.get(),
                self.margin.get(), self.foci.get()]
        if any(v == -1 for v in vals):
            self.score_lbl.config(text="TI-RADS Points: (incomplete)")
            self.cat_lbl.config(text="Category: —", fg=C_MUTED)
            return
        pts = sum(vals)
        cat, _ = tirads_category(pts)
        color = (C_GREEN if pts <= 2 else
                 C_YELLOW if pts == 3 else
                 C_ORANGE if pts <= 6 else C_RED)
        self.score_lbl.config(text=f"TI-RADS Points: {pts}")
        self.cat_lbl.config(text=f"Category: {cat}", fg=color)

    def get_data(self) -> dict:
        vals = [self.comp.get(), self.echo.get(), self.shape.get(),
                self.margin.get(), self.foci.get()]
        complete = all(v != -1 for v in vals)
        pts = sum(vals) if complete else None
        return {
            "number":   self.number,
            "location": self.location.get().strip(),
            "size":     (self.sz1.get(), self.sz2.get(), self.sz3.get()),
            "comp":     self.comp.get(),
            "echo":     self.echo.get(),
            "shape":    self.shape.get(),
            "margin":   self.margin.get(),
            "foci":     self.foci.get(),
            "points":   pts,
            "complete": complete,
        }


# ─────────────────────────────────────────────────────────────
# MAIN APPLICATION
# ─────────────────────────────────────────────────────────────
class ThyroidReportApp(tk.Tk):
    MAX_NODULES = 4

    def __init__(self):
        super().__init__()
        self.title("Thyroid Ultrasound Report — ACR TI-RADS")
        self.configure(bg=C_BG)
        self.resizable(True, True)
        self.minsize(900, 650)

        self.nodule_frames: list[NoduleFrame] = []
        self._build_ui()

    # ──────────────────────────────────────────
    def _build_ui(self):
        # ── HEADER ──
        hdr = tk.Frame(self, bg=C_HEADER_BG)
        hdr.pack(fill="x")
        tk.Label(hdr, text="THYROID ULTRASOUND REPORT",
                 bg=C_HEADER_BG, fg=C_HEADER_FG,
                 font=("Segoe UI", 18, "bold"),
                 padx=20, pady=12).pack(side="left")
        tk.Label(hdr, text="ACR TI-RADS",
                 bg=C_HEADER_BG, fg="#90b8d8",
                 font=("Segoe UI", 13, "italic"),
                 padx=10, pady=12).pack(side="left")

        # ── SCROLLABLE CANVAS ──
        outer = tk.Frame(self, bg=C_BG)
        outer.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(outer, bg=C_BG, highlightthickness=0)
        vsb = ttk.Scrollbar(outer, orient="vertical",
                            command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.scroll_frame = tk.Frame(self.canvas, bg=C_BG)
        self._canvas_window = self.canvas.create_window(
            (0, 0), window=self.scroll_frame, anchor="nw")

        self.scroll_frame.bind("<Configure>", self._on_frame_configure)
        self.canvas.bind("<Configure>", self._on_canvas_configure)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>",
                             lambda e: self.canvas.yview_scroll(-1, "units"))
        self.canvas.bind_all("<Button-5>",
                             lambda e: self.canvas.yview_scroll(1, "units"))

        self._build_content(self.scroll_frame)

        # ── BOTTOM BUTTON BAR ──
        btn_bar = tk.Frame(self, bg=C_HEADER_BG, pady=6)
        btn_bar.pack(fill="x", side="bottom")

        self._make_button(btn_bar, "⟳  Clear All", self._clear_all,
                          bg="#4a6882", padx=14).pack(side="left", padx=12)
        self._make_button(btn_bar, "✔  Generate Impression & Recommendation",
                          self._generate, padx=18).pack(side="right", padx=12)

    # ──────────────────────────────────────────
    def _build_content(self, parent):
        # ── 1. THYROID GLAND ──
        section_header(parent, "  1.  THYROID GLAND")
        gland = card(parent)
        gland.columnconfigure((1, 3, 5), weight=1)

        # Right lobe
        lbl(gland, "Right Lobe (cm):", 0, 0, sticky="e")
        self.r1 = tk.StringVar(); self.r2 = tk.StringVar(); self.r3 = tk.StringVar()
        entry(gland, self.r1, 0, 1); tk.Label(gland, text="×", bg=C_FRAME_BG).grid(row=0, column=2)
        entry(gland, self.r2, 0, 3); tk.Label(gland, text="×", bg=C_FRAME_BG).grid(row=0, column=4)
        entry(gland, self.r3, 0, 5)
        self.r_vol_lbl = tk.Label(gland, text="Vol: — mL", bg=C_FRAME_BG,
                                  font=FONT_SMALL, fg=C_MUTED)
        self.r_vol_lbl.grid(row=0, column=6, padx=8)
        for v in (self.r1, self.r2, self.r3):
            v.trace_add("write", self._update_r_vol)

        # Left lobe
        lbl(gland, "Left Lobe (cm):", 1, 0, sticky="e")
        self.l1 = tk.StringVar(); self.l2 = tk.StringVar(); self.l3 = tk.StringVar()
        entry(gland, self.l1, 1, 1); tk.Label(gland, text="×", bg=C_FRAME_BG).grid(row=1, column=2)
        entry(gland, self.l2, 1, 3); tk.Label(gland, text="×", bg=C_FRAME_BG).grid(row=1, column=4)
        entry(gland, self.l3, 1, 5)
        self.l_vol_lbl = tk.Label(gland, text="Vol: — mL", bg=C_FRAME_BG,
                                  font=FONT_SMALL, fg=C_MUTED)
        self.l_vol_lbl.grid(row=1, column=6, padx=8)
        for v in (self.l1, self.l2, self.l3):
            v.trace_add("write", self._update_l_vol)

        # Isthmus
        lbl(gland, "Isthmus Thickness (mm):", 2, 0, sticky="e")
        self.isthmus = tk.StringVar()
        entry(gland, self.isthmus, 2, 1, width=6)

        # Parenchyma & Vascularity
        pv = card(parent)
        left_pv = tk.Frame(pv, bg=C_FRAME_BG)
        left_pv.pack(side="left", padx=10, pady=6, anchor="nw")
        tk.Label(left_pv, text="Parenchyma", bg=C_FRAME_BG,
                 fg=C_SECTION, font=FONT_SECT).grid(row=0, column=0,
                                                    sticky="w", pady=(0, 2))
        self.parenchyma = tk.StringVar(value="")
        for i, opt in enumerate(["Homogeneous", "Heterogeneous"]):
            tk.Radiobutton(left_pv, text=opt, variable=self.parenchyma,
                           value=opt, bg=C_FRAME_BG, font=FONT_LABEL,
                           fg=C_LABEL, selectcolor=C_ACCENT,
                           activebackground=C_FRAME_BG).grid(
                row=i+1, column=0, sticky="w", padx=4, pady=1)

        right_pv = tk.Frame(pv, bg=C_FRAME_BG)
        right_pv.pack(side="left", padx=30, pady=6, anchor="nw")
        tk.Label(right_pv, text="Vascularity", bg=C_FRAME_BG,
                 fg=C_SECTION, font=FONT_SECT).grid(row=0, column=0,
                                                    sticky="w", pady=(0, 2))
        self.vascularity = tk.StringVar(value="")
        for i, opt in enumerate(["Normal", "Increased", "Decreased"]):
            tk.Radiobutton(right_pv, text=opt, variable=self.vascularity,
                           value=opt, bg=C_FRAME_BG, font=FONT_LABEL,
                           fg=C_LABEL, selectcolor=C_ACCENT,
                           activebackground=C_FRAME_BG).grid(
                row=i+1, column=0, sticky="w", padx=4, pady=1)

        # ── 2. NODULES ──
        section_header(parent, "  2.  THYROID NODULE ASSESSMENT")

        self.nodule_container = tk.Frame(parent, bg=C_BG)
        self.nodule_container.pack(fill="x", padx=6)

        self._add_nodule()  # start with one nodule

        nodule_btn_row = tk.Frame(parent, bg=C_BG)
        nodule_btn_row.pack(fill="x", padx=6, pady=4)
        self._make_button(nodule_btn_row, "+ Add Nodule",
                          self._add_nodule, bg="#3a7ca5",
                          padx=10).pack(side="left")
        self._make_button(nodule_btn_row, "− Remove Last Nodule",
                          self._remove_nodule, bg="#6b7c93",
                          padx=10).pack(side="left", padx=8)

        # ── 3. CERVICAL LYMPH NODES ──
        section_header(parent, "  3.  CERVICAL LYMPH NODES")
        ln = card(parent)
        self.lymph_normal = tk.BooleanVar(value=True)

        tk.Radiobutton(ln, text="No abnormal cervical lymph nodes identified.",
                       variable=self.lymph_normal, value=True,
                       bg=C_FRAME_BG, font=FONT_LABEL, fg=C_LABEL,
                       selectcolor=C_ACCENT, activebackground=C_FRAME_BG,
                       command=self._toggle_lymph).pack(
            anchor="w", padx=10, pady=(6, 2))
        tk.Radiobutton(ln, text="Suspicious lymph node(s) present:",
                       variable=self.lymph_normal, value=False,
                       bg=C_FRAME_BG, font=FONT_LABEL, fg=C_RED,
                       selectcolor=C_ACCENT, activebackground=C_FRAME_BG,
                       command=self._toggle_lymph).pack(anchor="w", padx=10)

        self.lymph_detail_frame = tk.Frame(ln, bg=C_FRAME_BG)
        self.lymph_detail_frame.pack(fill="x", padx=20, pady=4)

        lbl(self.lymph_detail_frame, "Location:", 0, 0)
        self.lymph_loc = tk.StringVar()
        tk.Entry(self.lymph_detail_frame, textvariable=self.lymph_loc,
                 width=28, relief="solid", bd=1, font=FONT_LABEL).grid(
            row=0, column=1, sticky="w", padx=4, pady=2)

        tk.Label(self.lymph_detail_frame, text="Features:",
                 bg=C_FRAME_BG, font=FONT_LABEL, fg=C_LABEL).grid(
            row=1, column=0, sticky="ne", padx=(6, 2))
        feat_frame = tk.Frame(self.lymph_detail_frame, bg=C_FRAME_BG)
        feat_frame.grid(row=1, column=1, sticky="w")
        self.lymph_feats = {}
        for feat in ["Round morphology", "Loss of fatty hilum", "Cystic change",
                     "Calcification", "Peripheral vascularity"]:
            v = tk.BooleanVar()
            self.lymph_feats[feat] = v
            tk.Checkbutton(feat_frame, text=feat, variable=v,
                           bg=C_FRAME_BG, font=FONT_SMALL, fg=C_LABEL,
                           activebackground=C_FRAME_BG,
                           selectcolor=C_ACCENT).pack(anchor="w")

        self._toggle_lymph()

        # ── 4. RADIOLOGIST ──
        section_header(parent, "  4.  REPORT DETAILS")
        rd = card(parent)
        lbl(rd, "Radiologist:", 0, 0)
        self.radiologist = tk.StringVar()
        tk.Entry(rd, textvariable=self.radiologist, width=28,
                 relief="solid", bd=1, font=FONT_LABEL).grid(
            row=0, column=1, sticky="w", padx=4, pady=6)

        # ── 5. RESULT BOX ──
        section_header(parent, "  5.  GENERATED IMPRESSION & RECOMMENDATION")
        result_card = card(parent, pady=6)
        self.result_text = scrolledtext.ScrolledText(
            result_card, height=14, font=FONT_RESULT,
            bg=C_RESULT_BG, fg=C_LABEL, bd=0, relief="flat",
            wrap="word", state="disabled")
        self.result_text.pack(fill="both", expand=True, padx=6, pady=6)

    # ──────────────────────────────────────────
    def _make_button(self, parent, text, cmd, bg=None, padx=10, **kw):
        bg = bg or C_ACCENT
        btn = tk.Button(parent, text=text, command=cmd,
                        bg=bg, fg="white",
                        activebackground=C_ACCENT_HV, activeforeground="white",
                        font=FONT_SECT, relief="flat", cursor="hand2",
                        padx=padx, pady=5, **kw)
        btn.bind("<Enter>", lambda e: btn.config(bg=C_ACCENT_HV))
        btn.bind("<Leave>", lambda e: btn.config(bg=bg))
        return btn

    # ──────────────────────────────────────────
    def _on_frame_configure(self, *_):
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self.canvas.itemconfig(self._canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ──────────────────────────────────────────
    def _update_r_vol(self, *_):
        try:
            v = calc_volume(float(self.r1.get()), float(self.r2.get()),
                            float(self.r3.get()))
            self.r_vol_lbl.config(text=f"Vol: {v} mL", fg=C_SECTION)
        except ValueError:
            self.r_vol_lbl.config(text="Vol: — mL", fg=C_MUTED)

    def _update_l_vol(self, *_):
        try:
            v = calc_volume(float(self.l1.get()), float(self.l2.get()),
                            float(self.l3.get()))
            self.l_vol_lbl.config(text=f"Vol: {v} mL", fg=C_SECTION)
        except ValueError:
            self.l_vol_lbl.config(text="Vol: — mL", fg=C_MUTED)

    def _toggle_lymph(self):
        state = "normal" if not self.lymph_normal.get() else "disabled"
        for w in self.lymph_detail_frame.winfo_children():
            try:
                w.config(state=state)
            except Exception:
                for ww in w.winfo_children():
                    try:
                        ww.config(state=state)
                    except Exception:
                        pass

    def _add_nodule(self):
        if len(self.nodule_frames) >= self.MAX_NODULES:
            messagebox.showinfo("Limit", f"Maximum {self.MAX_NODULES} nodules supported.")
            return
        n = len(self.nodule_frames) + 1
        nf = NoduleFrame(self.nodule_container, n)
        nf.pack(fill="x", pady=6)
        self.nodule_frames.append(nf)

    def _remove_nodule(self):
        if not self.nodule_frames:
            return
        nf = self.nodule_frames.pop()
        nf.destroy()

    # ──────────────────────────────────────────
    def _generate(self):
        lines = []

        # ── Gland summary ──
        lines.append("═" * 58)
        lines.append("  IMPRESSION")
        lines.append("═" * 58)

        gland_notes = []
        try:
            r_vol = calc_volume(float(self.r1.get()), float(self.r2.get()),
                                float(self.r3.get()))
            l_vol = calc_volume(float(self.l1.get()), float(self.l2.get()),
                                float(self.l3.get()))
            total = round(r_vol + l_vol, 2)
            size_note = (
                "enlarged (total volume > 25 mL; consistent with goiter)"
                if total > 25 else "within normal size limits"
            )
            gland_notes.append(
                f"• Thyroid gland: right lobe {r_vol} mL, "
                f"left lobe {l_vol} mL (total {total} mL) — {size_note}."
            )
        except ValueError:
            gland_notes.append("• Thyroid lobe measurements: not provided / incomplete.")

        ist = self.isthmus.get().strip()
        if ist:
            try:
                ist_f = float(ist)
                ist_note = "thickened (> 3 mm)" if ist_f > 3 else "within normal limits"
                gland_notes.append(f"• Isthmus thickness: {ist_f} mm — {ist_note}.")
            except ValueError:
                pass

        if self.parenchyma.get():
            gland_notes.append(
                f"• Parenchymal echotexture: {self.parenchyma.get().lower()}."
            )
        if self.vascularity.get():
            gland_notes.append(
                f"• Vascularity: {self.vascularity.get().lower()}."
            )

        lines.extend(gland_notes)

        # ── Nodule summaries ──
        if self.nodule_frames:
            lines.append("")
            lines.append("Nodule Assessment (ACR TI-RADS):")
        else:
            lines.append("• No discrete thyroid nodules identified.")

        nodule_recs = []
        for nf in self.nodule_frames:
            d = nf.get_data()
            loc = d["location"] or "unspecified location"
            sz  = " × ".join(s for s in d["size"] if s)
            sz_str = f"{sz} mm" if sz else "size not provided"
            pts = d["points"]

            if not d["complete"]:
                lines.append(
                    f"  Nodule #{d['number']} ({loc}, {sz_str}): "
                    "TI-RADS features incomplete — cannot classify."
                )
                nodule_recs.append(
                    f"  Nodule #{d['number']}: Complete TI-RADS scoring required."
                )
                continue

            cat, rec = tirads_category(pts)
            lines.append(
                f"  Nodule #{d['number']} ({loc}, {sz_str}):\n"
                f"    TI-RADS score {pts} → {cat}."
            )

            # Size-specific FNA/follow-up threshold check
            try:
                dims = [float(s) for s in d["size"] if s]
                max_dim = max(dims) if dims else 0
                nodule_recs.append(
                    f"  Nodule #{d['number']} — {cat} ({pts} pts), "
                    f"max dimension {max_dim:.1f} mm:\n    {rec}"
                )
            except ValueError:
                nodule_recs.append(
                    f"  Nodule #{d['number']} — {cat} ({pts} pts): {rec}"
                )

        # ── Lymph nodes ──
        lines.append("")
        if self.lymph_normal.get():
            lines.append(
                "• Cervical lymph nodes: No abnormal cervical lymph nodes identified."
            )
        else:
            feats = [f for f, v in self.lymph_feats.items() if v.get()]
            feat_str = ", ".join(feats) if feats else "features not specified"
            loc = self.lymph_loc.get().strip() or "unspecified location"
            lines.append(
                f"• Cervical lymph nodes: Suspicious lymph node(s) identified at {loc} "
                f"({feat_str}). Recommend further evaluation."
            )

        # ── RECOMMENDATION ──
        lines.append("")
        lines.append("═" * 58)
        lines.append("  OVERALL RECOMMENDATION")
        lines.append("═" * 58)

        if nodule_recs:
            for r in nodule_recs:
                lines.append(r)
        else:
            lines.append(
                "• No thyroid nodules identified. "
                "Routine clinical follow-up as indicated."
            )

        if not self.lymph_normal.get():
            lines.append(
                "• Suspicious cervical lymphadenopathy: correlation with "
                "clinical findings; consider FNA or further imaging."
            )

        rad = self.radiologist.get().strip()
        lines.append("")
        lines.append("─" * 58)
        lines.append(f"  Radiologist: {rad if rad else '(not entered)'}")
        lines.append("─" * 58)

        report = "\n".join(lines)

        self.result_text.config(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.insert("1.0", report)
        self.result_text.config(state="disabled")

        # Save DOCX copy when recommendation is generated
        self._save_report_docx(report)

        # Scroll to results
        self.canvas.yview_moveto(1.0)

    # ──────────────────────────────────────────
    def _save_report_docx(self, report: str):
        try:
            from docx import Document
            from docx.shared import Pt, RGBColor
            from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
        except ImportError:
            messagebox.showwarning(
                "DOCX export unavailable",
                "python-docx is not installed. Install it with:\n"
                "pip install python-docx\n"
                "to enable DOCX report export."
            )
            return

        from pathlib import Path
        from subprocess import Popen
        import platform
        import os

        doc = Document()
        normal_style = doc.styles["Normal"]
        normal_style.font.name = "Courier New"
        normal_style.font.size = Pt(12)

        title = doc.add_paragraph()
        title.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        run = title.add_run("THYROID ULTRASOUND REPORT")
        run.font.name = "Segoe UI"
        run.font.size = Pt(18)
        run.font.bold = True
        run.font.color.rgb = RGBColor(26, 60, 94)

        title_shade = doc.add_paragraph()
        title_shade.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        run2 = title_shade.add_run("ACR TI-RADS")
        run2.font.name = "Segoe UI"
        run2.font.size = Pt(13)
        run2.font.italic = True
        run2.font.color.rgb = RGBColor(144, 184, 216)

        doc.add_paragraph("")

        for line in report.splitlines():
            if line.strip().startswith("═") or line.strip().startswith("─"):
                p = doc.add_paragraph(line)
                r = p.runs[0]
                r.font.name = "Segoe UI"
                r.font.size = Pt(12)
                r.font.bold = True
                r.font.color.rgb = RGBColor(26, 60, 94)
            elif line.strip().startswith("IMPRESSION") or line.strip().startswith("OVERALL RECOMMENDATION"):
                p = doc.add_paragraph(line)
                r = p.runs[0]
                r.font.name = "Segoe UI"
                r.font.size = Pt(13)
                r.font.bold = True
                r.font.color.rgb = RGBColor(26, 60, 94)
            else:
                p = doc.add_paragraph(line)
                r = p.runs[0]
                r.font.name = "Courier New"
                r.font.size = Pt(12)

        file_path = __file__
        out_dir = Path(file_path).resolve().parent / "record"
        out_dir.mkdir(parents=True, exist_ok=True)
        out_path = out_dir / "Thyroid_Ultrasound_Report.docx"

        try:
            doc.save(out_path)
            messagebox.showinfo(
                "DOCX Saved",
                f"A styled DOCX report was saved to:\n{out_path}"
            )

            system = platform.system()
            if system == "Linux":
                Popen(["xdg-open", str(out_path)])
            elif system == "Darwin":
                Popen(["open", str(out_path)])
            elif system == "Windows":
                os.startfile(str(out_path))
        except Exception as exc:
            messagebox.showerror(
                "DOCX Save Failed",
                f"Unable to save or open DOCX report: {exc}"
            )

    def _clear_all(self):
        if not messagebox.askyesno("Clear All", "Reset all fields?"):
            return
        for v in (self.r1, self.r2, self.r3, self.l1, self.l2, self.l3,
                  self.isthmus, self.radiologist, self.lymph_loc):
            v.set("")
        self.parenchyma.set("")
        self.vascularity.set("")
        self.lymph_normal.set(True)
        for bv in self.lymph_feats.values():
            bv.set(False)
        self._toggle_lymph()
        # Remove all nodules and re-add one blank
        for nf in self.nodule_frames:
            nf.destroy()
        self.nodule_frames.clear()
        self._add_nodule()
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", "end")
        self.result_text.config(state="disabled")


# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    app = ThyroidReportApp()
    app.mainloop()
