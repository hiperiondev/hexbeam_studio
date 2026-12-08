#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# Hexbeam Studio - calculation, nec2c simulation, optimisation and build plan for multiband hexbeams.
# Copyright (C) 2026 Emiliano Gonzalez - LU3VEA
#
# SPDX-License-Identifier: GPL-3.0-or-later
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""
hexbeam_gui.py - CustomTkinter front-end (light mode) for Hexbeam Studio.

Tabs: Design (bands and settings) / Dimensions / Simulate and optimise /
Construction (cut list, supports, purchase plan) / Plots / Export.
All heavy work runs in a worker thread and reports through a queue.
"""

from __future__ import annotations

import copy
import json
import os
import queue
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, List, Optional, Tuple

import customtkinter as ctk
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hexbeam_run import QUALITY, export_all, optimise  # noqa: E402
from hexbeam_build import Build, make_build  # noqa: E402
from hexbeam_core import (BAND_DB, GROUND_PRESETS, WIRE_PRESETS, Band, Design,  # noqa: E402
                          complete_params, default_bands, find_nec2c, initial_params,
                          simulation_key, validate_geometry, validate_settings)
from hexbeam_opt import EtaClock, OptResult, simulate_current  # noqa: E402
from hexbeam_plans import make_plans  # noqa: E402
import hexbeam_project as hp  # noqa: E402
from hexbeam_report import bandwidth_swr2, fig_side_view, fig_top_view, make_figures  # noqa: E402
import i18n  # noqa: E402
from hexbeam_pattern import dense_pattern  # noqa: E402
from hexbeam_plots import PAPER, draw_antenna3d, draw_pattern3d  # noqa: E402
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg  # noqa: E402
from matplotlib.figure import Figure  # noqa: E402

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

FIG_TABS = ["top", "side", "swr", "imp", "pat", "pareto"]
SCALES = [100, 125, 150, 175, 200, 250, 300]
PREFS_PATH = os.path.join(os.path.expanduser("~"), ".hexbeam_gui.json")
AUTOSAVE_MS = 1000          # the project is compared with its files (and saved when it differs) this often
ORANGE = "#b8460a"          # dark orange of the help icons
ORANGE_EDGE = "#8f3506"


def load_prefs() -> dict:
    try:
        with open(PREFS_PATH, "r", encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def save_prefs(p: dict) -> None:
    try:
        with open(PREFS_PATH, "w", encoding="utf-8") as fh:
            json.dump(p, fh)
    except OSError:
        pass


def detect_scale() -> int:
    """Suggested UI scale in percent.  Windows/macOS scale the widgets by themselves
    through customtkinter / Tk, so only X11 needs a correction from the screen DPI."""
    if not sys.platform.startswith("linux"):
        return 100
    try:
        r = tk.Tk()
        r.withdraw()
        dpi = r.winfo_fpixels("1i")
        r.destroy()
    except tk.TclError:
        return 100
    want = dpi / 96.0 * 100
    return min(SCALES, key=lambda x: abs(x - want))


def _bg_of(w) -> str:
    """Resolved (light mode) background colour of a customtkinter widget."""
    while w is not None:
        try:
            c = w.cget("fg_color")
        except (tk.TclError, ValueError, AttributeError):
            c = None
        if c and c != "transparent":
            return c[0] if isinstance(c, (tuple, list)) else c
        w = getattr(w, "master", None)
    return "#ebebeb"


def _open_image(path: str) -> Image.Image:
    """Load an image completely and close its file."""
    with Image.open(path) as im:
        return im.convert("RGB")


class MapVar:
    """Option-menu variable showing a translated label but returning the raw value."""

    def __init__(self, var: tk.StringVar, rev: Dict[str, str]) -> None:
        self.var, self.rev = var, rev

    def get(self) -> str:
        return self.rev.get(self.var.get(), self.var.get())

    def set(self, raw: str) -> None:
        """Show the translated label of the raw value ``raw``."""
        for label, value in self.rev.items():
            if value == raw:
                self.var.set(label)
                return
        self.var.set(raw)


class Tooltip:
    """Small floating help window shown while the mouse is over a widget."""

    def __init__(self, widget, text_fn, scale_fn) -> None:
        self.w, self.text_fn, self.scale_fn = widget, text_fn, scale_fn
        self.tip = None
        self.job = None
        widget.bind("<Enter>", self._enter, add="+")
        widget.bind("<Leave>", self._leave, add="+")
        widget.bind("<Destroy>", self._leave, add="+")

    def _enter(self, _e=None) -> None:
        self._leave()
        self.job = self.w.after(120, self._show)

    def _leave(self, _e=None) -> None:
        if self.job:
            try:
                self.w.after_cancel(self.job)
            except tk.TclError:
                pass
            self.job = None
        if self.tip is not None:
            try:
                self.tip.destroy()
            except tk.TclError:
                pass
            self.tip = None

    def _show(self) -> None:
        text = self.text_fn()[:i18n.MAX_HELP]
        if not text:
            return
        sc = self.scale_fn()
        tip = tk.Toplevel(self.w)
        tip.wm_overrideredirect(True)
        try:
            tip.wm_attributes("-topmost", True)
        except tk.TclError:
            pass
        tk.Label(tip, text=text, justify="left", wraplength=int(430 * sc), bg="#fff8e1",
                 fg="#222222", relief="solid", borderwidth=1, padx=int(8 * sc), pady=int(6 * sc),
                 font=("Segoe UI", max(8, int(round(10 * sc))))).pack()
        tip.update_idletasks()
        x = self.w.winfo_rootx() + int(18 * sc)
        y = self.w.winfo_rooty() + int(22 * sc)
        tw, th = tip.winfo_reqwidth(), tip.winfo_reqheight()
        x = max(0, min(x, self.w.winfo_screenwidth() - tw - 4))
        if y + th > self.w.winfo_screenheight() - 4:
            y = max(0, self.w.winfo_rooty() - th - 6)
        tip.wm_geometry("+%d+%d" % (x, y))
        self.tip = tip


class HelpIcon(tk.Canvas):
    """Dark orange circle with a white '?'; the help text appears on mouse-over."""

    def __init__(self, parent, app, key: str) -> None:
        d = max(14, int(round(18 * app.scale)))
        super().__init__(parent, width=d, height=d, highlightthickness=0, bd=0,
                         bg=_bg_of(parent), cursor="question_arrow")
        self.create_oval(1, 1, d - 1, d - 1, fill=ORANGE, outline=ORANGE_EDGE)
        self.create_text(d / 2, d / 2 + 0.5, text="?", fill="white",
                         font=("Segoe UI", max(7, int(round(d * 0.55))), "bold"))
        self.key = key
        Tooltip(self, lambda: i18n.help_text(app.lang, key), lambda: app.scale)


class ProjectWindow(ctk.CTkToplevel):
    """Window of the Project button: main directory, new project and change of project."""

    def __init__(self, app: "App") -> None:
        super().__init__(app)
        self.app = app
        self.title(app.t("proj.title"))
        self.geometry("580x540")
        self.minsize(500, 440)
        self.transient(app)
        self.root_var = tk.StringVar(value=app.project_root)
        self.lbl_cur = ctk.CTkLabel(self, text="", anchor="w", font=ctk.CTkFont(size=15, weight="bold"))
        self.lbl_cur.pack(fill="x", padx=14, pady=(14, 2))
        self.lbl_hint = ctk.CTkLabel(self, text=app.t("proj.first_run"), anchor="w", justify="left",
                                     wraplength=540, text_color=ORANGE)
        ctk.CTkLabel(self, text=app.t("proj.root"), anchor="w").pack(fill="x", padx=14, pady=(12, 2))
        row = ctk.CTkFrame(self, fg_color="transparent")
        row.pack(fill="x", padx=14)
        self.ent_root = ctk.CTkEntry(row, textvariable=self.root_var)
        self.ent_root.pack(side="left", fill="x", expand=True)
        ctk.CTkButton(row, text="...", width=36, command=self._browse).pack(side="left", padx=(6, 0))
        self.ent_root.bind("<Return>", lambda _e: self._apply_root())
        self.ent_root.bind("<FocusOut>", lambda _e: self._apply_root())
        ctk.CTkButton(self, text=app.t("proj.new"), command=self._new).pack(anchor="w", padx=14, pady=(14, 8))
        ctk.CTkLabel(self, text=app.t("proj.switch"), anchor="w",
                     font=ctk.CTkFont(size=14, weight="bold")).pack(fill="x", padx=14, pady=(6, 2))
        self.listing = ctk.CTkScrollableFrame(self)
        self.listing.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        self.bind("<Escape>", lambda _e: self.destroy())
        self.refresh()
        self.after(200, self._grab)

    def _grab(self) -> None:
        try:
            if self.winfo_exists():
                self.grab_set()
                self.focus_force()
        except tk.TclError:
            pass

    def refresh(self) -> None:
        """Current project, hint and the list of the projects found in the main directory."""
        app = self.app
        name = os.path.basename(app.project_dir) if app.project_dir else app.t("proj.none_current")
        self.lbl_cur.configure(text=app.t("proj.current") % name)
        if app.project_dir:
            self.lbl_hint.pack_forget()
        else:
            self.lbl_hint.pack(fill="x", padx=14, pady=(0, 2), after=self.lbl_cur)
        for w in self.listing.winfo_children():
            w.destroy()
        names = hp.list_projects(app.project_root)
        if not names:
            ctk.CTkLabel(self.listing, text=app.t("proj.no_projects"), text_color="#5b6b78").pack(
                anchor="w", padx=6, pady=6)
        cur = os.path.normpath(app.project_dir) if app.project_dir else ""
        for n in names:
            mine = os.path.normpath(hp.project_path(app.project_root, n)) == cur
            ctk.CTkButton(self.listing, text=("\u2713  " if mine else "      ") + n, anchor="w",
                          fg_color="#1f7a8c" if mine else "#5b6b78",
                          command=lambda n=n: self._pick(n)).pack(fill="x", padx=4, pady=2)

    def _browse(self) -> None:
        d = filedialog.askdirectory(initialdir=self.app.project_root if os.path.isdir(self.app.project_root)
                                    else os.path.expanduser("~"), parent=self)
        if d:
            self.root_var.set(d)
            self._apply_root()
        self._grab()

    def _apply_root(self) -> bool:
        """Use the typed main directory; an invalid one is reverted."""
        new = self.root_var.get().strip()
        if not new:
            self.root_var.set(self.app.project_root)
            return False
        if os.path.normpath(os.path.abspath(os.path.expanduser(new))) != os.path.normpath(self.app.project_root):
            if not self.app.set_project_root(new):
                self.root_var.set(self.app.project_root)
                return False
        self.root_var.set(self.app.project_root)
        self.refresh()
        return True

    def _new(self) -> None:
        if not self._apply_root():
            return
        name = self._ask_name()
        if name and self.app.new_project(name):
            self.destroy()
        elif self.winfo_exists():
            self.refresh()
            self._grab()

    def _pick(self, name: str) -> None:
        if self.app.switch_project(name):
            self.destroy()
        else:
            self.refresh()

    def _ask_name(self) -> Optional[str]:
        """Ask for the name of a new project; only letters and digits are accepted."""
        app = self.app
        dlg = ctk.CTkToplevel(self)
        dlg.title(app.t("proj.name_title"))
        dlg.geometry("500x250")
        dlg.transient(self)
        ctk.CTkLabel(dlg, text=app.t("proj.name_prompt"), anchor="w", justify="left", wraplength=460).pack(
            fill="x", padx=16, pady=(16, 6))
        var = tk.StringVar()
        ent = ctk.CTkEntry(dlg, textvariable=var)
        ent.pack(fill="x", padx=16)
        msg = ctk.CTkLabel(dlg, text="", anchor="w", justify="left", wraplength=460, text_color="#b00020")
        msg.pack(fill="x", padx=16, pady=(6, 0))
        bar = ctk.CTkFrame(dlg, fg_color="transparent")
        bar.pack(side="bottom", fill="x", padx=16, pady=14)
        ok = ctk.CTkButton(bar, text=app.t("proj.create"), state="disabled")
        out: Dict[str, Optional[str]] = {"name": None}

        def check(*_a) -> None:
            n = var.get()
            if not n:
                text, good = "", False
            elif not hp.valid_name(n):
                text, good = app.t("proj.name_invalid"), False
            elif hp.name_taken(app.project_root, n):
                text, good = app.t("proj.name_exists"), False
            else:
                text, good = "", True
            msg.configure(text=text)
            ok.configure(state="normal" if good else "disabled")

        def accept(_e=None) -> None:
            if str(ok.cget("state")) == "normal":
                out["name"] = var.get()
                dlg.destroy()

        var.trace_add("write", check)
        ok.configure(command=accept)
        ok.pack(side="right")
        ctk.CTkButton(bar, text=app.t("ui.cancelar"), fg_color="#5b6b78", command=dlg.destroy).pack(
            side="right", padx=8)
        ent.bind("<Return>", accept)
        dlg.bind("<Escape>", lambda _e: dlg.destroy())

        def focus() -> None:
            try:
                if dlg.winfo_exists():
                    dlg.grab_set()
                    ent.focus_set()
            except tk.TclError:
                pass

        dlg.after(200, focus)
        self.wait_window(dlg)
        return out["name"]


class App(ctk.CTk):
    def __init__(self, use_projects: bool = True) -> None:
        prefs = load_prefs()
        pct = int(prefs.get("scale", 0)) or detect_scale()
        self.lang = prefs.get("lang", "es") if prefs.get("lang") in i18n.available() else "es"
        self.scale_pct = pct if pct in SCALES else 100
        self.scale = self.scale_pct / 100.0
        ctk.set_widget_scaling(self.scale)
        ctk.set_window_scaling(self.scale)
        super().__init__()
        self.title("Hexbeam Studio")
        self._fit_window()
        self.use_projects = use_projects
        self.project_root = (str(prefs.get("project_root") or "") or hp.default_root()) if use_projects \
            else hp.default_root()
        self.project_dir = ""          # folder of the open project ("" = none)
        self.project_meta: dict = {}
        self.proj_win: Optional[ProjectWindow] = None
        self._saved_sig: Optional[tuple] = None      # what the project files hold (see ``_autosave``)
        self._stale_shown = False                    # the status line already says that the results are outdated
        self._saved_nec_sig: Optional[tuple] = None    # design the folder nec_model holds (see ``_autosave``)
        self._saved_result: Optional[OptResult] = None
        self._save_err = ""
        self._load_warning = ""
        self._startup_error = ""
        self.worker_kind = ""          # "sim" or "opt": what the running worker does
        self.fig_dir = tempfile.mkdtemp(prefix="hexbeam_gui_")
        self.q: "queue.Queue" = queue.Queue()
        self.cancel_ev = threading.Event()
        self.worker: Optional[threading.Thread] = None
        self.exporting = False         # an export thread is running
        self._last_prog = ""
        self.eta = EtaClock()
        self.bv: Dict[str, dict] = {}
        self.tab_names: List[str] = []
        self._fresh_state()
        startup_ui: Optional[dict] = None
        last = str(prefs.get("last_project") or "") if use_projects else ""
        if last and hp.is_project(last):
            try:
                startup_ui = self._load_project_state(last)
            except hp.ProjectError as e:
                self._startup_error = str(e)
        self._build_ui()
        if startup_ui is not None:
            self._apply_ui(startup_ui)
            self._saved_sig = self._state_sig()[1]
        self.after(150, self._poll)
        self._project_jobs: Dict[str, str] = {}      # pending ``after`` jobs of the project machinery
        if use_projects:
            self._project_jobs["tick"] = self.after(AUTOSAVE_MS, self._autosave_tick)
            self._project_jobs["startup"] = self.after(300, self._startup_dialog)

    def _fresh_state(self, out_path: Optional[str] = None) -> None:
        """The state of a project that was just created: default design, no result, nothing drawn."""
        self.design = Design()
        self.design.bands = default_bands(list(BAND_DB.keys()))
        for b in self.design.bands:
            b.active = b.name in ("20m", "17m", "15m", "12m", "10m")
        self.design.settings.nec2c = find_nec2c("")
        self.design.settings.lang = self.lang
        self.result: Optional[OptResult] = None
        self.chk_new: set = set()      # bands ticked in the results table: the next optimisation treats them as new
        self.build: Optional[Build] = None
        self.figs: Dict[str, str] = {}
        self.result_key = ""           # ``simulation_key`` of the design the result belongs to
        self.cur_fig = "top"
        self.plan_sheets: List[Tuple[str, str, str]] = []   # (key, PNG path, title) of the drawn sheets
        self.plan_sig: Optional[Tuple[str, str]] = None     # (design JSON, language) the sheets belong to
        self.plan_cur = 0                                   # index of the sheet on display
        self._quality = "normal"
        self.out_path = out_path or os.path.join(os.path.expanduser("~"), "hexbeam_out")
        self.band3d = ""
        self.view3d = "iso"            # camera preset of the 3-D antenna
        self.zoom3d = 1.0
        self.mode3d = "antenna"        # "antenna" | "pattern"
        self.cam3d_pending: Optional[Tuple[float, float]] = None   # camera to restore on the next 3-D drawing
        self._dense = (None, None)     # (band evaluation, its dense pattern grid)
        self.log_buf: List[str] = []
        self.exp_lines: List[str] = []

    # ------------------------------------------------------------------ helpers
    def t(self, key: str) -> str:
        return i18n.tr(self.lang, key)

    def _fit_window(self) -> None:
        """Window size in unscaled units, limited to the screen."""
        sw = self.winfo_screenwidth() / self.scale
        sh = self.winfo_screenheight() / self.scale
        w, h = int(min(1280, sw - 40)), int(min(820, sh - 80))
        self.geometry("%dx%d" % (w, h))
        self.minsize(int(min(1100, w)), int(min(700, h)))

    def _help(self, parent, key: str) -> HelpIcon:
        return HelpIcon(parent, self, key)

    def _save_prefs(self) -> None:
        p = load_prefs()
        p.update({"lang": self.lang, "scale": self.scale_pct})
        if self.use_projects:
            p["project_root"] = self.project_root
            p["last_project"] = self.project_dir
        save_prefs(p)

    def _tree(self, parent, cols, widths, height=8):
        style = ttk.Style()
        style.theme_use("clam")
        fs = max(8, int(round(10 * self.scale)))
        style.configure("Treeview", rowheight=int(24 * self.scale), font=("Segoe UI", fs),
                        background="#ffffff", fieldbackground="#ffffff")
        style.configure("Treeview.Heading", font=("Segoe UI", fs, "bold"),
                        background="#e5edf1")
        fr = ctk.CTkFrame(parent, fg_color="transparent")
        tv = ttk.Treeview(fr, columns=cols, show="headings", height=height)
        for c, w in zip(cols, widths):
            tv.heading(c, text=c)
            tv.column(c, width=int(w * self.scale), anchor="center", stretch=True)
        sb = ttk.Scrollbar(fr, orient="vertical", command=tv.yview)
        tv.configure(yscrollcommand=sb.set)
        tv.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")
        return fr, tv

    def _fill(self, tv, rows):
        tv.delete(*tv.get_children())
        for r in rows:
            tv.insert("", "end", values=r)

    # --------------------------------------------------------------------- UI
    def _build_ui(self) -> None:
        for w in self.winfo_children():
            w.destroy()
        top = ctk.CTkFrame(self, fg_color="transparent")
        top.pack(fill="x", padx=10, pady=(8, 0))
        ctk.CTkLabel(top, text="Hexbeam Studio", font=ctk.CTkFont(size=22, weight="bold")).pack(side="left")
        ctk.CTkLabel(top, text="  " + self.t('ui.calculo_simulacion_nec2c_y_construccion'),
                     text_color="#5b6b78").pack(side="left")
        self._help(top, "scale").pack(side="right", padx=(4, 0))
        self.scale_menu = ctk.CTkOptionMenu(top, values=["%d%%" % x for x in SCALES], width=80,
                                            command=self._set_scale)
        self.scale_menu.set("%d%%" % self.scale_pct)
        self.scale_menu.pack(side="right")
        ctk.CTkLabel(top, text=self.t("ui.scale")).pack(side="right", padx=6)
        self._help(top, "lang").pack(side="right", padx=(14, 0))
        self.lang_codes = {i18n.language_name(c): c for c in i18n.available()}
        self.lang_menu = ctk.CTkOptionMenu(top, values=list(self.lang_codes), width=110,
                                           command=self._set_lang)
        self.lang_menu.set(i18n.language_name(self.lang))
        self.lang_menu.pack(side="right")
        ctk.CTkLabel(top, text=self.t('ui.idioma')).pack(side="right", padx=6)
        self.btn_proj = ctk.CTkButton(top, text=self.t("ui.proyecto"), width=96, fg_color="#1f7a8c",
                                      command=self.open_project_window)
        self.btn_proj.pack(side="right", padx=(0, 18))

        self.tabs = ctk.CTkTabview(self, command=self._on_tab)
        self.tabs.pack(fill="both", expand=True, padx=10, pady=8)
        names = [self.t('ui.diseno'), self.t('ui.dimensiones'),
                 self.t('ui.simular_optimizar'),
                 self.t('ui.construccion'), self.t('ui.graficos'), self.t("ui.tab_3d"),
                 self.t('ui.exportar')]
        self.tab_names = names
        self.tab = {}
        for n in names:
            self.tab[n] = self.tabs.add(n)
        self._tab_design(self.tab[names[0]])
        self._tab_dims(self.tab[names[1]])
        self._tab_run(self.tab[names[2]])
        self._tab_build(self.tab[names[3]])
        self._tab_plots(self.tab[names[4]])
        self._tab_3d(self.tab[names[5]])
        self._tab_export(self.tab[names[6]])
        self.status = ctk.CTkLabel(self, text=self.t('ui.listo'), anchor="w",
                                   text_color="#34495e")
        self.status.pack(fill="x", padx=12, pady=(0, 6))
        if self.use_projects and not self.project_dir:
            self.status.configure(text=self.t("proj.no_project"))
        self._refresh_all()
        self._set_busy(bool(self.worker and self.worker.is_alive()))
        self._update_title()

    def _update_title(self) -> None:
        name = os.path.basename(self.project_dir) if self.project_dir else ""
        self.title("Hexbeam Studio - %s" % name if name else "Hexbeam Studio")

    def _set_lang(self, shown: str) -> None:
        v = self.lang_codes.get(shown, shown)
        self._read()
        self.lang = v
        self.design.settings.lang = v
        self._save_prefs()
        if self.result and self.build:
            self.build = make_build(self.design, self.lang)
            try:
                self.figs = make_figures(self.design, self.result, self.build, self.fig_dir, self.lang,
                                         plans=False)
            except Exception as e:  # noqa: BLE001
                self.log_buf.append("figures: %s" % e)
        self._build_ui()

    def _set_scale(self, v: str) -> None:
        self._read()
        self.scale_pct = int(v.rstrip("%"))
        self.scale = self.scale_pct / 100.0
        ctk.set_widget_scaling(self.scale)
        ctk.set_window_scaling(self.scale)
        self._save_prefs()
        self._fit_window()
        self._build_ui()

    # ------------------------------------------------------------ design tab
    def _tab_design(self, p) -> None:
        left = ctk.CTkFrame(p)
        left.pack(side="left", fill="y", padx=(0, 8), pady=4)
        ctk.CTkLabel(left, text=self.t('ui.bandas_a_cubrir'),
                     font=ctk.CTkFont(size=14, weight="bold")).grid(row=0, column=0, columnspan=5,
                                                                       pady=(8, 4), padx=8, sticky="w")
        for j, (h, hk) in enumerate([(self.t('ui.usar'), "band_use"), (self.t('ui.banda'), "band_name"),
                                     (self.t('ui.desde_mhz'), "band_lo"), (self.t('ui.hasta_mhz'), "band_hi"),
                                     (self.t('ui.peso'), "band_w")]):
            hf = ctk.CTkFrame(left, fg_color="transparent")
            hf.grid(row=1, column=j, padx=2)
            ctk.CTkLabel(hf, text=h, text_color="#5b6b78").pack(side="left")
            self._help(hf, hk).pack(side="left", padx=(3, 0))
        self.bv = {}
        all_b = {b.name: b for b in self.design.bands}
        row = 2
        for name in list(all_b.keys()):
            b = all_b[name]
            a = tk.BooleanVar(value=b.active)
            lo = tk.StringVar(value="%.3f" % b.f_lo)
            hi = tk.StringVar(value="%.3f" % b.f_hi)
            w = tk.StringVar(value="%.1f" % b.weight)
            ctk.CTkCheckBox(left, text="", variable=a, width=24, command=self._on_bands).grid(
                row=row, column=0, padx=6, pady=2)
            ctk.CTkLabel(left, text=name).grid(row=row, column=1, padx=4)
            ctk.CTkEntry(left, textvariable=lo, width=78).grid(row=row, column=2, padx=3)
            ctk.CTkEntry(left, textvariable=hi, width=78).grid(row=row, column=3, padx=3)
            ctk.CTkEntry(left, textvariable=w, width=48).grid(row=row, column=4, padx=3)
            self.bv[name] = dict(a=a, lo=lo, hi=hi, w=w)
            row += 1
        ctk.CTkLabel(left, text=self.t('ui.banda_propia_nombre_mhz'),
                     text_color="#5b6b78").grid(row=row, column=0, columnspan=5, pady=(10, 2), padx=8, sticky="w")
        row += 1
        self.cb_name = tk.StringVar(value="60m")
        self.cb_lo = tk.StringVar(value="5.3515")
        self.cb_hi = tk.StringVar(value="5.3665")
        ctk.CTkEntry(left, textvariable=self.cb_name, width=60).grid(row=row, column=1, padx=3)
        ctk.CTkEntry(left, textvariable=self.cb_lo, width=78).grid(row=row, column=2, padx=3)
        ctk.CTkEntry(left, textvariable=self.cb_hi, width=78).grid(row=row, column=3, padx=3)
        ctk.CTkButton(left, text="+", width=30, command=self._add_custom).grid(row=row, column=4, padx=3)
        self._help(left, "custom_band").grid(row=row, column=5, padx=3)
        ctk.CTkLabel(left, text=self.t('ui.los_segmentos_por_defecto_son_el_area_de_i'),
                     text_color="#5b6b78", wraplength=360, justify="left").grid(
            row=row + 1, column=0, columnspan=5, padx=8, pady=8, sticky="w")

        right = ctk.CTkScrollableFrame(p)
        right.pack(side="left", fill="both", expand=True, pady=4)
        st = self.design.settings
        self.sv: Dict[str, tk.Variable] = {}

        def sect(txt):
            ctk.CTkLabel(right, text=txt, font=ctk.CTkFont(size=14, weight="bold")).pack(
                anchor="w", pady=(10, 2), padx=6)

        def line(label, widget_fn):
            f = ctk.CTkFrame(right, fg_color="transparent")
            f.pack(fill="x", padx=6, pady=2)
            ctk.CTkLabel(f, text=label, width=340, anchor="w").pack(side="left")
            widget_fn(f)
            self._help(f, widget_fn.hk).pack(side="left", padx=8)

        def entry(key, val, w=110):
            v = tk.StringVar(value=str(val))
            self.sv[key] = v

            def mk(f):
                ctk.CTkEntry(f, textvariable=v, width=w).pack(side="left")
            mk.hk = key
            return mk

        def menu(key, vals, val, w=200, prefix=None):
            if prefix is None:
                v = tk.StringVar(value=val)
                self.sv[key] = v
                shown = list(vals)
                var = v
            else:
                lab = {x: self.t("opt.%s.%s" % (prefix, x)) for x in vals}
                var = tk.StringVar(value=lab.get(val, val))
                self.sv[key] = MapVar(var, {y: x for x, y in lab.items()})
                shown = [lab[x] for x in vals]

            def mk(f):
                ctk.CTkOptionMenu(f, values=shown, variable=var, width=w).pack(side="left")
            mk.hk = key
            return mk

        sect(self.t('ui.material_y_estructura'))
        line(self.t('ui.alambre_del_elemento'), menu("wire_preset", list(WIRE_PRESETS), st.wire_preset, 240, "wire"))
        line(self.t('ui.diametro_del_alambre_mm'), entry("wire_dia", st.wire_dia_mm))
        line(self.t('ui.forma_del_reflector'),
             menu("shape", ["U", "W"], st.refl_shape, 160, "shape"))
        line(self.t('ui.radio_max_de_la_banda_mas_baja_m_0_auto'),
             entry("rmax", st.rmax_m))
        line(self.t('ui.arco_del_spreader_c_z_cr2'), entry("bow", st.bow_c))
        line(self.t('ui.geometria'),
             menu("geom", ["conformal", "flat"], st.geometry_mode, 300, "geom"))
        line(self.t('ui.paso_de_apilado_entre_bandas_m'), entry("pitch", st.stack_pitch_m))
        line(self.t('ui.stack_max'), entry("stackmax", st.stack_max_m))
        line(self.t('ui.separacion_minima_entre_planos_m'), entry("zstep", st.min_z_step_m))
        line(self.t('ui.separacion_de_alimentacion_m'), entry("feedgap", st.feed_gap_m))
        line(self.t('ui.feed_zone_h'), entry("feedh", st.feed_zone_h_m))
        line(self.t('ui.final_scale'), entry("finalscale", st.final_scale))
        line(self.t('ui.tolerancia_de_punta_por_extremo_m'),
             entry("endallow", st.end_allow_m))
        sect(self.t('ui.entorno_de_simulacion'))
        line(self.t('ui.entorno'), menu("ground", ["free", "real"], st.ground, 150, "ground"))
        line(self.t('ui.tipo_de_suelo'), menu("gclass", list(GROUND_PRESETS), st.ground_class, 150, "gclass"))
        line(self.t('ui.altura_del_plato_sobre_el_suelo_m'),
             entry("hub", st.hub_height_m))
        sect(self.t('ui.objetivos_de_optimizacion'))
        line(self.t('ui.f_b_objetivo_db'), entry("fb", st.fb_target_db))
        line(self.t('ui.roe_objetivo'), entry("swrt", st.swr_target))
        line(self.t('ui.impedancia_de_referencia_ohm'), entry("z0", st.z0))
        line(self.t('ui.calidad_de_la_busqueda'),
             menu("quality", list(QUALITY), self._quality, 150, "quality"))
        self.sv["fast_ground"] = tk.BooleanVar(value=st.fast_ground_search)
        f = ctk.CTkFrame(right, fg_color="transparent")
        f.pack(fill="x", padx=6, pady=2)
        ctk.CTkCheckBox(f, text=self.t('ui.fast_ground'),
                        variable=self.sv["fast_ground"]).pack(side="left")
        self._help(f, "fast_ground").pack(side="left", padx=8)
        line(self.t('ui.nucleos_de_cpu_0_auto'), entry("jobs", st.jobs))
        sect(self.t('ui.motor_nec2c'))
        f = ctk.CTkFrame(right, fg_color="transparent")
        f.pack(fill="x", padx=6, pady=2)
        self.sv["nec2c"] = tk.StringVar(value=st.nec2c)
        ctk.CTkEntry(f, textvariable=self.sv["nec2c"], width=420).pack(side="left")
        ctk.CTkButton(f, text="...", width=36, command=self._browse_nec).pack(side="left", padx=4)
        self._help(f, "nec2c").pack(side="left", padx=4)
        sect(self.t('ui.largos_comerciales_disponibles_m_separados'))
        line(self.t('ui.spreaders'), entry("stock_sp", ", ".join("%g" % x for x in st.stock_spreader_m), 320))
        line(self.t('ui.poste_central'), entry("stock_post", ", ".join("%g" % x for x in st.stock_post_m), 320))
        line(self.t('ui.rollos_de_alambre'), entry("stock_wire", ", ".join("%g" % x for x in st.stock_wire_roll_m), 320))
        line(self.t('ui.rollos_de_cuerda'), entry("stock_cord", ", ".join("%g" % x for x in st.stock_cord_roll_m), 320))
        self.sv["cuttable"] = tk.BooleanVar(value=st.spreader_cuttable)
        f = ctk.CTkFrame(right, fg_color="transparent")
        f.pack(fill="x", padx=6, pady=2)
        ctk.CTkCheckBox(f, text=self.t('ui.los_spreaders_son_tubos_que_se_cortan_a_me'),
                        variable=self.sv["cuttable"]).pack(side="left")
        self._help(f, "cuttable").pack(side="left", padx=8)
        bf = ctk.CTkFrame(right, fg_color="transparent")
        bf.pack(fill="x", padx=6, pady=12)
        ctk.CTkButton(bf, text=self.t('ui.calcular_dimensiones_iniciales'),
                      command=self._calc_initial).pack(side="left", padx=4)
        ctk.CTkButton(bf, text=self.t('ui.cargar_proyecto'),
                      command=self._load, fg_color="#5b6b78").pack(side="left", padx=4)
        ctk.CTkButton(bf, text=self.t('ui.guardar_proyecto'),
                      command=self._save, fg_color="#5b6b78").pack(side="left", padx=4)

    def _add_custom(self) -> None:
        try:
            n = self.cb_name.get().strip()
            lo, hi = float(self.cb_lo.get()), float(self.cb_hi.get())
            if not n or hi <= lo:
                raise ValueError
        except ValueError:
            messagebox.showerror("Hexbeam", self.t('ui.banda_no_valida'))
            return
        self._read()
        self.design.bands = [b for b in self.design.bands if b.name != n]
        self.design.bands.append(Band(n, lo, hi))
        self.design.bands.sort(key=lambda b: b.f_mid)
        self._build_ui()
        self.tabs.set(self.t('ui.diseno'))

    def _on_bands(self) -> None:
        """A band was ticked or unticked.  When dimensions exist, the bands that have none get the
        starting geometry (the others keep theirs) and the dimension views are redrawn."""
        if self._busy() or not self.design.params:
            return
        self._read()
        if self.read_ok:
            self._refresh_all()

    def _browse_nec(self) -> None:
        p = filedialog.askopenfilename(title="nec2c")
        if p:
            self.sv["nec2c"].set(p)

    # ---------------------------------------------------------------- read UI
    def _floats(self, s: str) -> List[float]:
        out = []
        for x in s.replace(";", ",").split(","):
            x = x.strip()
            if x:
                out.append(float(x))
        return out

    def _read(self) -> Design:
        """Copy the widgets into self.design (keeps the dimensions of every band).  Every
        value is parsed first, so an invalid entry leaves the design untouched."""
        st = self.design.settings
        self.read_ok = True
        try:
            new_bands = None
            if self.bv:
                parsed = {name: (float(d["lo"].get()), float(d["hi"].get()),
                                 float(d["w"].get()), bool(d["a"].get()))
                          for name, d in self.bv.items()}
                old = {b.name: b for b in self.design.bands}
                new_bands = []
                for name, (lo, hi, w, act) in parsed.items():
                    b = old.get(name, Band(name, 0, 0))
                    b.f_lo, b.f_hi, b.weight, b.active = lo, hi, w, act
                    new_bands.append(b)
            vals = None
            if self.sv:
                num = {k: float(self.sv[k].get()) for k in (
                    "wire_dia", "rmax", "bow", "pitch", "stackmax", "zstep", "feedgap", "feedh", "finalscale", "swrt",
                    "endallow", "hub", "fb", "z0")}
                num["jobs"] = int(float(self.sv["jobs"].get()))
                stocks = {k: self._floats(self.sv[k].get())
                          for k in ("stock_sp", "stock_post", "stock_wire", "stock_cord")}
                vals = (num, stocks)
        except ValueError:
            self.read_ok = False
            messagebox.showerror("Hexbeam", self.t('ui.hay_un_valor_numerico_no_valido'))
            st.lang = self.lang
            return self.design
        if self.sv:
            self._quality = self.sv["quality"].get()
        out_dir = getattr(self, "out_dir", None)
        if out_dir is not None:
            self.out_path = out_dir.get()
        if new_bands is not None:
            self.design.bands = new_bands
        if vals:
            num, stocks = vals
            if self.sv["wire_preset"].get() != st.wire_preset:
                st.apply_wire_preset(self.sv["wire_preset"].get())
            st.wire_dia_mm = num["wire_dia"]
            st.refl_shape = self.sv["shape"].get()
            st.rmax_m = num["rmax"]
            st.bow_c = num["bow"]
            st.geometry_mode = self.sv["geom"].get()
            st.stack_pitch_m = num["pitch"]
            st.stack_max_m = num["stackmax"]
            st.min_z_step_m = num["zstep"]
            st.feed_gap_m = num["feedgap"]
            st.feed_zone_h_m = num["feedh"]
            st.final_scale = num["finalscale"]
            st.swr_target = num["swrt"]
            st.end_allow_m = num["endallow"]
            st.ground = self.sv["ground"].get()
            if self.sv["gclass"].get() != st.ground_class:
                st.apply_ground_class(self.sv["gclass"].get())
            st.hub_height_m = num["hub"]
            st.fb_target_db = num["fb"]
            st.z0 = num["z0"]
            st.jobs = num["jobs"]
            st.nec2c = self.sv["nec2c"].get().strip()
            st.stock_spreader_m = stocks["stock_sp"]
            st.stock_post_m = stocks["stock_post"]
            st.stock_wire_roll_m = stocks["stock_wire"]
            st.stock_cord_roll_m = stocks["stock_cord"]
            st.spreader_cuttable = bool(self.sv["cuttable"].get())
            st.fast_ground_search = bool(self.sv["fast_ground"].get())
            if self.design.params:      # the new bands get the starting geometry, the others keep theirs
                self.design.params = complete_params(self.design)[0]
        st.lang = self.lang
        return self.design

    # ------------------------------------------------------------ dims tab
    def _tab_dims(self, p) -> None:
        cols = [self.t('ui.banda'), "MHz", "ra (m)", "rr (m)", self.t('ui.punta_m'),
                self.t('ui.sep_puntas_m'), "z (m)", "dz (m)",
                self.t('ui.excitado_mitad_m'), self.t('ui.reflector_m')]
        fr, self.tv_dims = self._tree(p, cols, [60, 70, 80, 80, 80, 100, 70, 70, 130, 110], 7)
        fr.pack(fill="x", padx=4, pady=4)
        self.dim_img = ctk.CTkLabel(p, text="")
        self.dim_img.pack(fill="both", expand=True)

    # ------------------------------------------------------------- run tab
    def _tab_run(self, p) -> None:
        bar = ctk.CTkFrame(p, fg_color="transparent")
        bar.pack(fill="x", pady=4)
        self.btn_sim = ctk.CTkButton(bar, text=self.t('ui.simular_geometria_actual'),
                                     command=self._simulate)
        self.btn_sim.pack(side="left", padx=4)
        self.btn_opt = ctk.CTkButton(bar, text=self.t('ui.optimizar_dimensiones'),
                                     command=self._optimise, fg_color="#1f7a8c")
        self.btn_opt.pack(side="left", padx=4)
        self.btn_cancel = ctk.CTkButton(bar, text=self.t('ui.cancelar'), command=self.cancel_ev.set,
                                        fg_color="#c0392b", width=90, state="disabled")
        self.btn_cancel.pack(side="left", padx=4)
        self.pb = ctk.CTkProgressBar(bar, width=300)
        self.pb.set(0)
        self.pb.pack(side="left", padx=12)
        self.pb_lbl = ctk.CTkLabel(bar, text="")
        self.pb_lbl.pack(side="left")
        cols = [self.t('ui.h_nueva'), self.t('ui.banda'), self.t('ui.h_swrmin'), self.t('ui.h_swrmax'),
                self.t('ui.h_bw2'), self.t('ui.gan_dbi'), "F/B dB", self.t('ui.elev'),
                self.t('ui.z_centro_ohm')]
        fr, self.tv_res = self._tree(p, cols, [60, 60, 70, 70, 90, 80, 70, 70, 140], 7)
        fr.pack(fill="x", padx=4, pady=4)
        self.tv_res.bind("<Button-1>", self._res_click)
        self.log = ctk.CTkTextbox(p, height=260)
        self.log.insert("end", "\n".join(self.log_buf) + ("\n" if self.log_buf else ""))
        self.log.pack(fill="both", expand=True, padx=4, pady=4)

    CHK_OFF, CHK_ON = "\u2610", "\u2611"

    def _res_click(self, ev) -> Optional[str]:
        """A click on the check column of the results table ticks / unticks that band."""
        tv = self.tv_res
        if tv.identify_region(ev.x, ev.y) != "cell" or tv.identify_column(ev.x) != "#1":
            return None
        iid = tv.identify_row(ev.y)
        if not iid or self._busy():
            return "break"
        band = tv.set(iid, tv["columns"][1])
        if band in self.chk_new:
            self.chk_new.discard(band)
        else:
            self.chk_new.add(band)
        tv.set(iid, tv["columns"][0], self.CHK_ON if band in self.chk_new else self.CHK_OFF)
        return "break"

    # ----------------------------------------------------------- build tab
    def _tab_build(self, p) -> None:
        ctk.CTkLabel(p, text=self.t('ui.lista_de_corte_m'),
                     font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=6)
        cols = [self.t('ui.banda'), self.t('ui.elemento'), self.t('ui.cant'),
                "NEC (m)", self.t('ui.corte_m'), self.t('ui.tramos_m')]
        fr, self.tv_cut = self._tree(p, cols, [60, 200, 50, 90, 90, 330], 8)
        fr.pack(fill="x", padx=4, pady=4)
        ctk.CTkLabel(p, text=self.t('ui.elementos_de_soporte'),
                     font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=6)
        cols = [self.t('ui.elemento'), self.t('ui.cant'), self.t('ui.largo_m'),
                self.t('ui.observaciones')]
        fr, self.tv_sup = self._tree(p, cols, [260, 50, 90, 540], 6)
        fr.pack(fill="x", padx=4, pady=4)
        ctk.CTkLabel(p, text=self.t('ui.plan_de_compra'),
                     font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=6)
        cols = [self.t('ui.item'), self.t('ui.largo_comercial'),
                self.t('ui.cant'), self.t('ui.desperdicio'), self.t('ui.cortes_detalle')]
        fr, self.tv_buy = self._tree(p, cols, [200, 140, 50, 90, 450], 5)
        fr.pack(fill="x", padx=4, pady=4)

    # ----------------------------------------------------------- plots tab
    def _tab_plots(self, p) -> None:
        bar = ctk.CTkFrame(p, fg_color="transparent")
        bar.pack(fill="x")
        for key in FIG_TABS + ["plans"]:
            ctk.CTkButton(bar, text=self.t("fig." + key), width=110,
                          command=lambda k=key: self._show_fig(k)).pack(side="left", padx=3, pady=3)
        # selector of the construction sheets, shown only on the Plans view
        self.plan_bar = ctk.CTkFrame(p, fg_color="transparent")
        ctk.CTkButton(self.plan_bar, text="<", width=34, command=lambda: self._plan_step(-1)).pack(
            side="left", padx=(3, 0), pady=2)
        self.plan_var = tk.StringVar()
        self.plan_menu = ctk.CTkOptionMenu(self.plan_bar, values=[" "], variable=self.plan_var, width=380,
                                           command=self._plan_pick)
        self.plan_menu.pack(side="left", padx=3, pady=2)
        ctk.CTkButton(self.plan_bar, text=">", width=34, command=lambda: self._plan_step(1)).pack(
            side="left", padx=(0, 8), pady=2)
        ctk.CTkLabel(self.plan_bar, text=self.t("ui.plans_hint"), text_color="#34495e", justify="left",
                     anchor="w", wraplength=520).pack(side="left", padx=4)
        self.plot_scroll = ctk.CTkScrollableFrame(p, fg_color="transparent")
        self.plot_scroll.pack(fill="both", expand=True)
        self.plot_lbl = ctk.CTkLabel(self.plot_scroll, text="")
        self.plot_lbl.pack(fill="both", expand=True)

    def _on_tab(self) -> None:
        """A tab was selected: the Plans view is drawn when the Plots tab is opened."""
        if self.cur_fig == "plans" and self._plots_visible():
            self._show_fig("plans")

    def _plots_visible(self) -> bool:
        return self.tabs.get() == self.t('ui.graficos')

    def _plan_path(self) -> Optional[str]:
        """PNG of the selected construction sheet.  The sheets are drawn again only when the design
        or the language changed since they were last drawn."""
        if self.build is None:
            return None
        sig = (self.design.to_json(), self.lang)
        if sig != self.plan_sig:
            shown = self.status.cget("text")
            self.status.configure(text=self.t("ui.plans_busy"))
            self.update_idletasks()
            try:
                self.plan_sheets = make_plans(self.design, self.build, self.fig_dir, self.lang)
            except Exception as e:  # noqa: BLE001
                self.plan_sheets = []
                self._say("plans: %s" % e)
            self.plan_sig = sig
            self.status.configure(text=shown)
            labels = ["%d. %s" % (n, s[2]) for n, s in enumerate(self.plan_sheets, 1)]
            self.plan_menu.configure(values=labels or [" "])
        if not self.plan_sheets:
            return None
        self.plan_cur = max(0, min(self.plan_cur, len(self.plan_sheets) - 1))
        self.plan_var.set("%d. %s" % (self.plan_cur + 1, self.plan_sheets[self.plan_cur][2]))
        return self.plan_sheets[self.plan_cur][1]

    def _plan_step(self, step: int) -> None:
        if self.plan_sheets:
            self.plan_cur = (self.plan_cur + step) % len(self.plan_sheets)
        self._show_fig("plans")

    def _plan_pick(self, label: str) -> None:
        for n, s in enumerate(self.plan_sheets):
            if label == "%d. %s" % (n + 1, s[2]):
                self.plan_cur = n
        self._show_fig("plans")

    def _show_fig(self, key: str, label=None) -> None:
        if label is None:
            self.cur_fig = key            # the figure tab; the dimension preview does not change it
            label = self.plot_lbl
            if key == "plans":
                # a CTkScrollableFrame packs its outer container, not itself: ``before`` needs that one
                self.plan_bar.pack(fill="x", before=getattr(self.plot_scroll, "_parent_frame", self.plot_scroll))
            else:
                self.plan_bar.pack_forget()
        if key == "plans" and label is self.plot_lbl:
            path = self._plan_path()
        else:
            path = self.figs.get(key)
        if not path or not os.path.isfile(path):
            self._set_label_image(label, None, self.t('ui.aun_no_hay_datos_para_este_grafico'))
            return
        im = _open_image(path)
        if key == "pat":
            # several bands: stack the continuation files and scroll vertically
            parts = [im]
            k = 1
            while label is not self.dim_img and self.figs.get("%s%d" % (key, k)):
                parts.append(_open_image(self.figs["%s%d" % (key, k)]))
                k += 1
            if len(parts) > 1:
                W = max(p.size[0] for p in parts)
                canvas = Image.new("RGB", (W, sum(p.size[1] for p in parts)), "white")
                y = 0
                for p_ in parts:
                    canvas.paste(p_, (0, y))
                    y += p_.size[1]
                im = canvas
        w, h = im.size
        avail_w = self.winfo_width() / self.scale - 80
        avail_h = self.winfo_height() / self.scale - (330 if label is self.dim_img else 190)
        maxw = max(300, min(1500, avail_w))
        maxh = max(200, min(900, avail_h))
        if label is not self.dim_img and key in ("pat", "swr", "imp", "pareto", "plans"):
            s = min(maxw / w, 1.4)           # width-limited, scrolls vertically
        else:
            s = min(maxw / w, maxh / h)
        img = ctk.CTkImage(light_image=im, size=(int(w * s), int(h * s)))
        self._set_label_image(label, img, "")

    @staticmethod
    def _set_label_image(label, img, text: str) -> None:
        """Show ``img`` (a CTkImage, or None for text only) on a CTkLabel.

        CTkLabel.configure(image=None) leaves the old PhotoImage name on the inner
        tk label; once that image is garbage collected every later configure fails
        with 'image "pyimageN" does not exist'. The inner label is cleared first and
        the CTkImage is kept referenced for as long as it is displayed."""
        inner = getattr(label, "_label", None)
        if inner is not None:
            inner.configure(image="")
        label._image = None
        label.configure(image=img, text=text)
        label._hex_img = img

    # -------------------------------------------------------------- 3-D tab
    def _tab_3d(self, p) -> None:
        bar = ctk.CTkFrame(p, fg_color="transparent")
        bar.pack(fill="x")
        ctk.CTkLabel(bar, text=self.t("ui.band")).pack(side="left", padx=(6, 4))
        names = [b.name for b in self.design.active_bands()] or ["-"]
        if self.band3d not in names:
            self.band3d = names[0]
        self.band3d_var = tk.StringVar(value=self.band3d)
        ctk.CTkOptionMenu(bar, values=names, variable=self.band3d_var, width=90,
                          command=lambda _v: self._draw3d()).pack(side="left")
        self._help(bar, "view3d_band").pack(side="left", padx=8)
        self.mode3d_names = {self.t("ui.view3d_antenna"): "antenna", self.t("ui.view3d_pattern"): "pattern"}
        self.mode3d_var = tk.StringVar(value=next(
            (k for k, v in self.mode3d_names.items() if v == self.mode3d), self.t("ui.view3d_antenna")))
        ctk.CTkSegmentedButton(bar, values=list(self.mode3d_names), variable=self.mode3d_var,
                               command=lambda _v: self._draw3d(True)).pack(side="left", padx=6)
        bar2 = ctk.CTkFrame(p, fg_color="transparent")
        bar2.pack(fill="x")
        for key in ("iso", "top", "front", "side"):
            ctk.CTkButton(bar2, text=self.t("ui.view3d_" + key), width=84, fg_color="#5b6b78",
                          command=lambda k=key: self._view3d_preset(k)).pack(side="left", padx=3, pady=2)
        ctk.CTkButton(bar2, text=self.t("ui.view3d_reset"), width=110, fg_color="#1f7a8c",
                      command=lambda: self._view3d_preset("iso")).pack(side="left", padx=3)
        ctk.CTkLabel(bar2, text=self.t("ui.view3d_hint"), text_color="#5b6b78").pack(side="left", padx=10)
        self.fig3d = Figure(figsize=(7.5, 5.2), dpi=int(100 * self.scale), facecolor=PAPER)
        self.canvas3d = FigureCanvasTkAgg(self.fig3d, master=p)
        self.canvas3d.get_tk_widget().pack(fill="both", expand=True, padx=4, pady=4)
        self.canvas3d.mpl_connect("scroll_event", self._scroll3d)

    def _scroll3d(self, event) -> None:
        """Mouse wheel: zoom the 3-D view."""
        axes = self.fig3d.axes
        if not axes or not hasattr(axes[0], "get_box_aspect"):
            return
        self.zoom3d = min(4.0, max(0.4, self.zoom3d * (1.1 if event.step > 0 else 1 / 1.1)))
        axes[0].set_box_aspect(axes[0].get_box_aspect(), zoom=self.zoom3d)
        self.canvas3d.draw_idle()

    def _view3d_preset(self, key: str) -> None:
        self.view3d, self.zoom3d = key, 1.0
        self._draw3d(True)

    def _dense_of(self, ev) -> Optional[dict]:
        """Dense gain grid of a band evaluation; rebuilt only when the evaluation changes."""
        if not (ev and ev.pattern):
            return None
        if self._dense[0] is not ev:
            self._dense = (ev, dense_pattern(ev.pattern, 1.0))
        return self._dense[1]

    def _draw3d(self, keep_view: bool = False) -> None:
        """Redraw the 3-D tab: the constructed antenna or the radiation pattern of the band.
        The camera the user set with the mouse is kept unless a preset is chosen."""
        self.band3d = self.band3d_var.get()
        self.mode3d = self.mode3d_names.get(self.mode3d_var.get(), "antenna")
        old = self.fig3d.axes[0] if self.fig3d.axes and hasattr(self.fig3d.axes[0], "elev") else None
        cam = (old.elev, old.azim) if old is not None and not keep_view else None
        self.fig3d.clear()
        antenna = self.mode3d == "antenna"
        ev = self.result.evals.get(self.band3d) if self.result else None
        if antenna:
            if not (self.build and self.design.params):
                self.fig3d.text(0.5, 0.5, self.t("ui.view3d_no_antenna"), ha="center")
            else:
                ax = self.fig3d.add_subplot(111, projection="3d")
                draw_antenna3d(ax, self.design, self.build, self.lang, self.view3d)
                if cam is None and self.cam3d_pending:        # the camera of a project that was just opened
                    cam, self.cam3d_pending = self.cam3d_pending, None
                if cam:
                    ax.view_init(elev=cam[0], azim=cam[1])
                ax.set_box_aspect(ax.get_box_aspect(), zoom=self.zoom3d)
                self.fig3d.subplots_adjust(left=0.0, right=1.0, top=1.0, bottom=0.0)
        elif (dn := self._dense_of(ev)) is None:
            self.fig3d.text(0.5, 0.5, self.t("ui.aun_no_hay_datos_para_este_grafico"), ha="center")
        else:
            ax = self.fig3d.add_subplot(111, projection="3d")
            m = draw_pattern3d(ax, dn, self.design.settings.ground == "real", self.lang,
                               "%s   %.1f dBi   F/B %.1f dB" % (self.band3d, ev.gain_dbi, ev.fb_db),
                               step=3)
            cb = self.fig3d.colorbar(m, ax=ax, shrink=0.6, pad=0.02, aspect=20)
            cb.set_label("dBi", fontsize=8)
            self.fig3d.subplots_adjust(left=0.0, right=0.95, top=0.95, bottom=0.0)
        self.canvas3d.draw_idle()

    # ---------------------------------------------------------- export tab
    def _tab_export(self, p) -> None:
        ctk.CTkLabel(p, text=self.t('ui.informe_final_pdf_lista_de_corte_deck_nec_'),
                     font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=6, pady=6)
        f = ctk.CTkFrame(p, fg_color="transparent")
        f.pack(fill="x", padx=6)
        self.out_dir = tk.StringVar(value=self.out_path)
        ctk.CTkEntry(f, textvariable=self.out_dir, width=520).pack(side="left")
        self._help(f, "outdir").pack(side="left", padx=(6, 0))
        ctk.CTkButton(f, text="...", width=36, command=self._browse_out).pack(side="left", padx=4)
        ctk.CTkButton(f, text=self.t('ui.generar_informe'),
                      command=self._export, fg_color="#1f7a8c").pack(side="left", padx=8)
        ctk.CTkButton(f, text=self.t('ui.abrir_carpeta'),
                      command=self._open_out, fg_color="#5b6b78").pack(side="left")
        self.exp_log = ctk.CTkTextbox(p, height=380)
        self.exp_log.insert("end", "".join(x + "\n" for x in self.exp_lines))
        self.exp_log.pack(fill="both", expand=True, padx=6, pady=8)

    def _browse_out(self) -> None:
        d = filedialog.askdirectory()
        if d:
            self.out_dir.set(d)

    def _open_out(self) -> None:
        d = self.out_dir.get()
        if not os.path.isdir(d):
            return
        try:
            if sys.platform.startswith("win"):
                os.startfile(d)  # type: ignore[attr-defined]
            elif sys.platform == "darwin":
                subprocess.Popen(["open", d])
            else:
                subprocess.Popen(["xdg-open", d])
        except OSError:
            pass

    # -------------------------------------------------------------- actions
    def _say(self, msg: str, box=None) -> None:
        if box is None:
            msg = "%s %s" % (self.eta.stamp(), msg)
            self.log_buf.append(msg)
            box = self.log
        if box is getattr(self, "exp_log", None):
            self.exp_lines.append(msg)
        box.insert("end", msg + "\n")
        box.see("end")

    def _busy(self) -> bool:
        return bool(self.worker and self.worker.is_alive())

    def _calc_initial(self) -> None:
        if self._busy():
            return
        d = self._read()
        if not self.read_ok:
            return
        if not d.active_bands():
            messagebox.showerror("Hexbeam", self.t('ui.seleccione_al_menos_una_banda'))
            return
        d.params = initial_params(d)
        self.result = None
        self.figs = {}
        self._refresh_all()
        self.tabs.set(self.t('ui.dimensiones'))
        self.status.configure(text=self.t('ui.dimensiones_iniciales_calculadas_plantilla'))

    def _check_ready(self) -> bool:
        if self._busy():
            return False
        d = self._read()
        if not self.read_ok:
            return False
        errs = validate_settings(d)
        if errs:
            messagebox.showerror("Hexbeam", "\n".join(
                self.t(k) % a if a else self.t(k) for k, a in errs))
            return False
        if not find_nec2c(d.settings.nec2c):
            messagebox.showerror("nec2c", self.t('ui.no_se_encontro_nec2c_instalelo_apt_install'))
            return False
        return True

    def _set_busy(self, busy: bool) -> None:
        st = "disabled" if busy else "normal"
        self.btn_sim.configure(state=st)
        self.btn_opt.configure(state=st)
        self.btn_cancel.configure(state="normal" if busy else "disabled")
        # the language and scale menus rebuild the whole UI: not while a worker runs
        self.lang_menu.configure(state=st)
        self.scale_menu.configure(state=st)

    def _simulate(self) -> None:
        if not self._check_ready():
            return
        d = copy.deepcopy(self.design)
        d.params = complete_params(d)[0]
        bad = validate_geometry(d)
        if bad:
            messagebox.showerror("Hexbeam", self.t("opt.err_geom") % (bad[0],))
            return
        self.cancel_ev.clear()
        self._t_start = time.time()
        self.eta = EtaClock(self._t_start)
        self._set_busy(True)
        self.log.delete("1.0", "end")
        self.log_buf.clear()
        self.worker_kind = "sim"
        self._say(self.t('ui.simulando_la_geometria_actual'))

        def work():
            try:
                res = simulate_current(d, lambda k, fr, m: self.q.put((k, fr, m)))
                self.q.put(("done", res))
            except Exception as e:  # noqa: BLE001
                self.q.put(("error", str(e)))

        self.worker = threading.Thread(target=work, daemon=True)
        self.worker.start()

    def _optimise(self) -> None:
        if not self._check_ready():
            return
        d = copy.deepcopy(self.design)
        d.params = complete_params(d)[0]
        for name in self.chk_new:           # the ticked bands are searched like newly added ones
            if name in d.params:
                d.params[name].tuned = False
        bad = validate_geometry(d)
        if bad:
            messagebox.showerror("Hexbeam", self.t("opt.err_geom") % (bad[0],))
            return
        self.cancel_ev.clear()
        self._t_start = time.time()
        self.eta = EtaClock(self._t_start)
        self._set_busy(True)
        self.log.delete("1.0", "end")
        self.log_buf.clear()
        q = self.sv["quality"].get()
        self.worker_kind = "opt"
        self._say(self.t('ui.optimizando_calidad_s_puede_tardar_varios_') % q)

        def cb(kind, frac, msg):
            self.q.put((kind, frac, msg))

        start_params = copy.deepcopy(d.params)

        def work():
            try:
                res = optimise(d, q, cb, self.cancel_ev)
                self.q.put(("done", res))
            except Exception as e:  # noqa: BLE001
                # a failure after the search (the final sweep) still leaves the optimised dimensions in ``d``
                self.q.put(("error", str(e), d if d.params and d.params != start_params else None))

        self.worker = threading.Thread(target=work, daemon=True)
        self.worker.start()

    def _poll(self) -> None:
        try:
            while True:
                item = self.q.get_nowait()
                k = item[0]
                if k == "log":
                    self._say(item[2])
                elif k == "progress":
                    self.eta.note(item[1])
                    self.pb.set(item[1])
                    self.pb_lbl.configure(text="%s  ETA %s" % (item[2], self.eta.remaining()))
                    if item[2] and item[2] != self._last_prog:
                        self._last_prog = item[2]
                        self._say("%3d%%  %s" % (round(100 * item[1]), item[2]))
                elif k == "tick":
                    self.eta.note(item[1])
                    self.pb.set(item[1])
                    self.pb_lbl.configure(text="%s  ETA %s" % (item[2], self.eta.remaining()))
                elif k == "done":
                    self._finish(item[1])
                elif k == "error":
                    self._set_busy(False)
                    text = item[1]
                    if len(item) > 2 and item[2] is not None:
                        self.chk_new.clear()     # the optimisation ran: the checks go off
                        self.design, self.result, self.figs = item[2], None, {}
                        self._refresh_all()
                        text = "%s\n\n%s" % (text, self.t('ui.dims_kept'))
                    messagebox.showerror("Hexbeam", text)
                elif k == "export_done":
                    self._say(item[1], self.exp_log)
                    self.status.configure(text=self.t('ui.informe_generado'))
                elif k == "export_log":
                    self._say(item[1], self.exp_log)
                elif k == "export_end":
                    self.exporting = False
        except queue.Empty:
            pass
        self.after(150, self._poll)

    def _finish(self, res: OptResult) -> None:
        if self.worker_kind == "opt":
            self.chk_new.clear()         # the ticked bands have been optimised: every check goes off
        self.design = res.design         # the worker's copy: optimised dimensions included
        self.result = res
        self.result_key = simulation_key(self.design)
        if not res.elapsed:
            res.elapsed = time.time() - getattr(self, "_t_start", time.time())
        self._set_busy(False)
        self.pb.set(1.0)
        self.build = make_build(self.design, self.lang)
        try:
            self.figs = make_figures(self.design, res, self.build, self.fig_dir, self.lang, plans=False)
        except Exception as e:  # noqa: BLE001
            self._say("figures: %s" % e)
        self._refresh_all()
        self.status.configure(text=self.t('ui.calculo_terminado_d_simulaciones_0f_s') % (res.n_sims, res.elapsed)
                              if res.n_sims else self.t('ui.simulacion_terminada_en_0f_s') % res.elapsed)
        bad = [c.band for c in res.conv if not c.ok]
        if bad:
            self.status.configure(text=self.t('ui.conv_warn') % ", ".join(bad),
                                  text_color="#b00020")
        else:
            self.status.configure(text_color="#34495e")
        self._say(self.t('ui.terminado'))
        self._autosave_safe()

    def _export(self) -> None:
        if not self.result:
            messagebox.showinfo("Hexbeam", self.t('ui.primero_simule_u_optimice'))
            return
        if self.exporting:
            return
        self._read()
        if not self.read_ok:
            return
        if simulation_key(self.design) != self.result_key:
            messagebox.showwarning("Hexbeam", self.t('ui.stale_results'))
            return
        out = self.out_dir.get()
        self.exp_log.delete("1.0", "end")
        self.exp_lines.clear()
        d, r = copy.deepcopy((self.design, self.result))
        lang = self.lang
        self.exporting = True

        def work():
            try:
                f = export_all(d, r, out, lang, lambda k, fr, m: self.q.put(("export_log", m)))
                lines = ["%s: %s" % (k, f[k]) for k in ("pdf", "txt", "csv", "nec", "json") if k in f]
                self.q.put(("export_done", "\n".join(lines)))
            except Exception as e:  # noqa: BLE001
                self.q.put(("export_log", "ERROR: %s" % e))
            finally:
                self.q.put(("export_end",))

        threading.Thread(target=work, daemon=True).start()

    def _save(self) -> None:
        self._read()
        if not self.read_ok:
            return
        p = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON", "*.json")])
        if not p:
            return
        try:
            with open(p, "w", encoding="utf-8") as fh:
                fh.write(self.design.to_json())
        except OSError as e:
            messagebox.showerror("Hexbeam", "%s\n%s" % (p, e))

    def _load(self) -> None:
        if self._busy():
            return
        p = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if not p:
            return
        try:
            with open(p, "r", encoding="utf-8") as fh:
                loaded = Design.from_json(fh.read())
        except (OSError, ValueError, TypeError) as e:
            messagebox.showerror("Hexbeam", "%s\n%s" % (self.t('ui.proyecto_no_valido'), e))
            return
        self.chk_new.clear()
        self.design = loaded
        if not self.design.settings.nec2c:
            self.design.settings.nec2c = find_nec2c("")
        self.result = None
        self.figs = {}
        self._build_ui()

    # ------------------------------------------------------------- projects
    def open_project_window(self) -> None:
        """The Project button: main directory, new project, change project."""
        if not self.use_projects:
            return
        if self.proj_win is not None:
            try:
                if self.proj_win.winfo_exists():
                    self.proj_win.lift()
                    self.proj_win.focus_force()
                    return
            except tk.TclError:
                pass
        self.proj_win = ProjectWindow(self)

    def _startup_dialog(self) -> None:
        """First start (or the last project is gone): the Project window opens to create a project."""
        if self._startup_error:
            messagebox.showerror("Hexbeam", self.t("proj.load_error") % self._startup_error)
            self._startup_error = ""
        if self._load_warning:
            messagebox.showwarning("Hexbeam", self.t("proj.result_warn") % self._load_warning)
            self._load_warning = ""
        if not self.project_dir:
            self.open_project_window()

    def set_project_root(self, path: str) -> bool:
        """Change the main directory (the folder that holds the projects)."""
        root = os.path.normpath(os.path.abspath(os.path.expanduser(path.strip())))
        if os.path.exists(root) and not os.path.isdir(root):
            messagebox.showerror("Hexbeam", self.t("proj.root_invalid") % root)
            return False
        self.project_root = root
        self._save_prefs()
        return True

    def _project_busy(self) -> bool:
        if self._busy() or self.exporting:
            messagebox.showinfo("Hexbeam", self.t("proj.busy"))
            return True
        return False

    @staticmethod
    def _raw(var):
        try:
            return var.get()
        except (tk.TclError, ValueError):
            return None

    def _ui_snapshot(self) -> dict:
        """Every state of the interface that the design does not hold: the text of every entry (also what has
        not been applied yet), the checks, the tab, the figure and the 3-D camera, the logs."""
        bands = {}
        for name, d in self.bv.items():
            bands[name] = {"a": bool(self._raw(d["a"])), "lo": self._raw(d["lo"]), "hi": self._raw(d["hi"]),
                           "w": self._raw(d["w"])}
        try:
            tab = self.tab_names.index(self.tabs.get())
        except (ValueError, tk.TclError):
            tab = 0
        ax = self.fig3d.axes[0] if self.fig3d.axes else None
        if ax is not None and hasattr(ax, "elev"):
            cam = [float(ax.elev), float(ax.azim)]
        else:
            cam = list(self.cam3d_pending) if self.cam3d_pending else None
        return {
            "lang": self.lang,
            "tab": tab,
            "bands": bands,
            "settings": {k: self._raw(v) for k, v in self.sv.items()},
            "custom_band": [self._raw(self.cb_name), self._raw(self.cb_lo), self._raw(self.cb_hi)],
            "out_dir": self._raw(self.out_dir),
            "chk_new": sorted(self.chk_new),
            "result_key": self.result_key,
            "cur_fig": self.cur_fig,
            "plan_cur": self.plan_cur,
            "band3d": self._raw(self.band3d_var) or self.band3d,
            "mode3d": self.mode3d_names.get(self._raw(self.mode3d_var), self.mode3d),
            "view3d": self.view3d,
            "zoom3d": self.zoom3d,
            "cam3d": cam,
            "log": list(self.log_buf),
            "export_log": list(self.exp_lines),
        }

    def _state_sig(self) -> Tuple[dict, tuple]:
        ui = self._ui_snapshot()
        return ui, (json.dumps(ui, sort_keys=True), self.design.to_json())

    def _autosave(self, force: bool = False) -> None:
        """Write the project files when the state or the result changed since they were last written."""
        if not (self.use_projects and self.project_dir):
            return
        ui, sig = self._state_sig()
        if force or self.result is not self._saved_result:
            hp.save_result(self.project_dir, self.result)
            self._saved_result = self.result
        if force or sig != self._saved_sig:
            hp.save_state(self.project_dir, self.design, ui, self.project_meta)
            self._saved_sig = sig
        rkey = (self.result_key or simulation_key(self.design)) if self.result else None
        design_sig = (sig[1][1], rkey)          # the design as JSON (the NEC model follows its dimensions) + its result
        if force or design_sig != self._saved_nec_sig:
            if hp.save_nec_model(self.project_dir, self.design, rkey):   # False: half-edited design, keep the last model
                self._saved_nec_sig = design_sig
        self._warn_stale()

    def _warn_stale(self) -> None:
        """The plots and tables come from the result; the model, the 3-D view and the construction follow the
        design.  When the design changed after the last simulation they differ: say so on the status line."""
        stale = bool(self.result) and bool(self.result_key) and simulation_key(self.design) != self.result_key
        if stale and not self._stale_shown:
            self.status.configure(text=self.t("ui.stale_results"), text_color="#b00020")
        self._stale_shown = stale

    def _autosave_safe(self) -> None:
        """``_autosave`` that reports a failure on the status line (once) instead of raising."""
        try:
            self._autosave()
            self._save_err = ""
        except hp.ProjectError as e:
            if str(e) != self._save_err:
                self._save_err = str(e)
                self.status.configure(text=self.t("proj.save_error") % e, text_color="#b00020")

    def _autosave_tick(self) -> None:
        self._autosave_safe()
        self._project_jobs["tick"] = self.after(AUTOSAVE_MS, self._autosave_tick)

    def _flush(self) -> bool:
        """Save the open project before leaving it; False (and a message) when that fails."""
        try:
            self._autosave()
            return True
        except hp.ProjectError as e:
            messagebox.showerror("Hexbeam", self.t("proj.save_error") % e)
            return False

    def _load_project_state(self, path: str) -> dict:
        """Read the project folder into the application state (no widget is touched) and return the saved
        state of the interface for ``_apply_ui``.  Raises ``ProjectError`` before changing anything."""
        design, ui, meta, result, warn = hp.load_project(path)
        self._fresh_state()
        self.design = design
        if not self.design.settings.nec2c:
            self.design.settings.nec2c = find_nec2c("")
        for code in (self.design.settings.lang, ui.get("lang")):
            if code in i18n.available():
                self.lang = code
                break
        self.design.settings.lang = self.lang
        self.result = result
        self.result_key = str(ui.get("result_key") or "") or (simulation_key(design) if result else "")
        self.chk_new = {x for x in ui.get("chk_new", []) if isinstance(x, str)}
        if ui.get("cur_fig") in FIG_TABS + ["plans"]:
            self.cur_fig = ui["cur_fig"]
        for key, kind in (("plan_cur", int), ("zoom3d", float)):
            try:
                v = kind(ui.get(key, getattr(self, key)))
                setattr(self, key, max(0, v) if kind is int else min(4.0, max(0.4, v)))
            except (TypeError, ValueError):
                pass
        if ui.get("view3d") in ("iso", "top", "front", "side"):
            self.view3d = ui["view3d"]
        if ui.get("mode3d") in ("antenna", "pattern"):
            self.mode3d = ui["mode3d"]
        if isinstance(ui.get("band3d"), str):
            self.band3d = ui["band3d"]
        cam = ui.get("cam3d")
        if isinstance(cam, list) and len(cam) == 2 and all(isinstance(x, (int, float)) for x in cam):
            self.cam3d_pending = (float(cam[0]), float(cam[1]))
        q = (ui.get("settings") or {}).get("quality")
        if q in QUALITY:
            self._quality = q
        self.out_path = str(ui.get("out_dir") or os.path.join(path, "export"))
        self.log_buf = [str(x) for x in ui.get("log", [])]
        self.exp_lines = [str(x) for x in ui.get("export_log", [])]
        if result is not None:                  # the figures of the result are drawn again from it
            try:
                self.build = make_build(self.design, self.lang)
                self.figs = make_figures(self.design, result, self.build, self.fig_dir, self.lang, plans=False)
            except Exception as e:  # noqa: BLE001
                self.log_buf.append("figures: %s" % e)
        self.project_dir = os.path.normpath(path)
        self.project_meta = meta
        self._saved_result = result             # it is already in the folder
        self._saved_sig = None
        self._saved_nec_sig = None
        self._load_warning = warn
        return ui

    def _apply_ui(self, ui: dict) -> None:
        """Put the saved raw state into the widgets that ``_build_ui`` created from the design."""
        def put(var, value) -> None:
            if value is None:
                return
            try:
                var.set(bool(value) if isinstance(var, tk.BooleanVar) else str(value))
            except (tk.TclError, ValueError, TypeError):
                pass

        for name, d in (ui.get("bands") or {}).items():
            w = self.bv.get(name)
            if w and isinstance(d, dict):
                put(w["a"], d.get("a"))
                for k in ("lo", "hi", "w"):
                    put(w[k], d.get(k))
        for k, v in (ui.get("settings") or {}).items():
            if k in self.sv:
                put(self.sv[k], v)
        cb = ui.get("custom_band")
        if isinstance(cb, list) and len(cb) == 3:
            for var, v in zip((self.cb_name, self.cb_lo, self.cb_hi), cb):
                put(var, v)
        put(self.out_dir, ui.get("out_dir"))
        try:
            idx = int(ui.get("tab", 0))
            if 0 <= idx < len(self.tab_names):
                self.tabs.set(self.tab_names[idx])
                self._on_tab()
        except (TypeError, ValueError, tk.TclError):
            pass

    def new_project(self, name: str) -> bool:
        """Create ``<main directory>/<name>``: it starts from the default design and becomes the open project."""
        if self._project_busy():
            return False
        if not hp.valid_name(name):
            messagebox.showerror("Hexbeam", self.t("proj.create_error") % self.t("proj.name_invalid"))
            return False
        if not self._flush():
            return False
        path = hp.project_path(self.project_root, name)
        try:
            os.makedirs(self.project_root, exist_ok=True)
            if hp.name_taken(self.project_root, name):
                raise hp.ProjectError(self.t("proj.name_exists"))
            os.makedirs(path)
        except (OSError, hp.ProjectError) as e:
            messagebox.showerror("Hexbeam", self.t("proj.create_error") % e)
            return False
        self._fresh_state(out_path=os.path.join(path, "export"))
        self.project_dir = os.path.normpath(path)
        self.project_meta = {"created": hp.now_iso()}
        self._saved_sig, self._saved_result, self._saved_nec_sig = None, None, None
        self._build_ui()
        try:
            self._autosave(force=True)
        except hp.ProjectError as e:
            messagebox.showerror("Hexbeam", self.t("proj.save_error") % e)
        self._save_prefs()
        self.status.configure(text=self.t("proj.loaded") % name)
        return True

    def switch_project(self, name: str) -> bool:
        """Open the project ``name`` of the main directory."""
        if self._project_busy():
            return False
        path = os.path.normpath(hp.project_path(self.project_root, name))
        if path == self.project_dir:
            return True
        if not self._flush():
            return False
        try:
            ui = self._load_project_state(path)
        except hp.ProjectError as e:
            messagebox.showerror("Hexbeam", self.t("proj.load_error") % e)
            return False
        self._build_ui()
        self._apply_ui(ui)
        self._saved_sig = self._state_sig()[1]
        self._save_prefs()
        self.status.configure(text=self.t("proj.loaded") % name)
        if self._load_warning:
            messagebox.showwarning("Hexbeam", self.t("proj.result_warn") % self._load_warning)
            self._load_warning = ""
        return True

    # ------------------------------------------------------------- refresh
    def _refresh_all(self) -> None:
        d = self.design
        bands = [b for b in d.active_bands() if b.name in d.params]
        self.build = make_build(d, self.lang) if bands else None
        rows = []
        if self.build:
            for bb in self.build.bands:
                rows.append((bb.name, "%.3f" % bb.f_mid, "%.3f" % bb.ra, "%.3f" % bb.rr, "%.3f" % bb.yt_d,
                             "%.3f" % bb.gap, "%.3f" % bb.z, "%.3f" % bb.dz if bb.dz > 0 else "-",
                             "%.3f" % bb.driver_half_cut,
                             "%.3f" % bb.refl_cut))
        self._fill(self.tv_dims, rows)
        if self.build:
            try:
                self.figs["top"] = fig_top_view(d, self.build, os.path.join(self.fig_dir, "hexbeam_top.png"), self.lang)
                self.figs["side"] = fig_side_view(d, self.build, os.path.join(self.fig_dir, "hexbeam_side.png"), self.lang)
            except Exception as e:  # noqa: BLE001
                self.status.configure(text="plot: %s" % e)
            self._show_fig("top", self.dim_img)
        rows = []
        if self.result:
            for b in d.active_bands():
                ev = self.result.evals.get(b.name)
                if ev and ev.freqs:
                    z = ev.z_mid
                    rows.append((self.CHK_ON if b.name in self.chk_new else self.CHK_OFF,
                                 b.name, "%.2f" % ev.swr_min, "%.2f" % ev.swr_max,
                                 "%.3f" % bandwidth_swr2(ev, b.f_lo, b.f_hi), "%.2f" % ev.gain_dbi,
                                 "%.1f" % ev.fb_db, "%.0f" % ev.takeoff_deg,
                                 "%.1f %+.1fj" % (z.real, z.imag)))
        self._fill(self.tv_res, rows)
        cut, sup, buy = [], [], []
        if self.build:
            for bb in self.build.bands:
                cut.append((bb.name, self.t('ui.mitad_excitada'), 2, "%.3f" % bb.driver_half_nec,
                            "%.3f" % bb.driver_half_cut, " + ".join("%.3f" % x for x in bb.driver_legs)))
                cut.append((bb.name, self.t('bld.reflector'), 1, "%.3f" % bb.refl_nec, "%.3f" % bb.refl_cut,
                            " + ".join("%.3f" % x for x in bb.refl_legs)))
                cut.append((bb.name, self.t('bld.tipcord_d'), 2, "-", "%.3f" % (bb.cord_d + 0.06), ""))
                cut.append((bb.name, self.t('bld.tipcord_r'), 2, "-", "%.3f" % (bb.cord_r + 0.06), ""))
            for j in self.build.jumpers:
                cut.append(("%s-%s" % (j.lower, j.upper), self.t('bld.jumper'), 2,
                            "%.3f" % j.length, "%.3f" % j.cut, ""))
            for it in self.build.items:
                if it.kind != "tipcord":
                    sup.append((it.name, it.qty, "%.3f" % it.length, it.note))
            for pl in self.build.purchase:
                buy.append((pl.item, pl.stock, pl.qty, "%.1f" % pl.waste_pct, pl.cuts))
        self._fill(self.tv_cut, cut)
        self._fill(self.tv_sup, sup)
        self._fill(self.tv_buy, buy)
        if self.cur_fig != "plans" or self._plots_visible():
            self._show_fig(self.cur_fig)
        self._draw3d()

    def destroy(self) -> None:
        """Stop a running job, give it a moment to finish its nec2c processes and remove the
        folder of the temporary figures."""
        try:
            self._autosave()
        except Exception:  # noqa: BLE001 - the window is closing: nothing more can be done about it
            pass
        for job in self._project_jobs.values():
            try:
                self.after_cancel(job)
            except tk.TclError:
                pass
        self.cancel_ev.set()
        w = self.worker
        if w is not None and w.is_alive():
            w.join(timeout=5.0)
        shutil.rmtree(self.fig_dir, ignore_errors=True)
        super().destroy()


def launch() -> None:
    App().mainloop()


if __name__ == "__main__":
    launch()
