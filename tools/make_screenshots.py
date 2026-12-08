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
make_screenshots.py - Regenerate the GUI screenshots used by the README files.

The script starts the real GUI and, for every requested language, optimises a small
design (default: 20m, 15m, 10m with the "fast" preset, so that the log is in that
language) and photographs every tab and every plot.  It also saves three sample sheets of
the construction drawings (assembly, marking chart and the wire plan of the first band).
The images are written to ``<out>/<lang>/<name>.png``.

With ``--plans-only`` only the sample sheets are written, from the initial dimensions of
the design: no GUI, no display and no nec2c are needed.

Usage
-----
  xvfb-run -a -s "-screen 0 1500x950x24" python3 tools/make_screenshots.py --out docs/images
  python3 tools/make_screenshots.py --out docs/images --langs en --bands 20m,17m,15m
  python3 tools/make_screenshots.py --out docs/images --plans-only

Requirements: nec2c, Tk (python3-tk), a display (a real one or Xvfb) and the packages of
requirements.txt (``--plans-only`` needs only the packages of requirements.txt).
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))

import i18n  # noqa: E402
from hexbeam_build import make_build  # noqa: E402
from hexbeam_core import Design, default_bands, initial_params  # noqa: E402
from hexbeam_plans import make_plans  # noqa: E402

# Sample construction sheets: (number of the sheet, file name); the first band sheet is the eighth.
PLAN_SAMPLES = [(1, "16_plan_assembly"), (5, "17_plan_marks"), (8, "18_plan_band")]


class Shooter:
    """Drives the GUI and saves one PNG per view."""

    def __init__(self, app, out_dir: str, lang: str, only=None) -> None:
        self.app = app
        self.lang = lang
        self.out_dir = out_dir
        self.only = only
        os.makedirs(out_dir, exist_ok=True)

    def settle(self, seconds: float = 0.6) -> None:
        end = time.time() + seconds
        while time.time() < end:
            self.app.update()
            time.sleep(0.02)

    def grab(self, name: str) -> None:
        if self.only and name not in self.only:
            return
        self.settle()
        app = self.app
        from PIL import ImageGrab
        x, y = app.winfo_rootx(), app.winfo_rooty()
        w, h = app.winfo_width(), app.winfo_height()
        im = ImageGrab.grab(bbox=(x, y, x + w, y + h), xdisplay=os.environ.get("DISPLAY"))
        path = os.path.join(self.out_dir, name + ".png")
        im.save(path, optimize=True)
        print("  saved", path)

    def tab(self, key: str) -> None:
        self.app.tabs.set(self.app.t(key))
        self.settle()


def save_plan_samples(design: Design, out_dir: str, lang: str) -> None:
    """Write the sample construction sheets of ``design`` to ``out_dir``."""
    os.makedirs(out_dir, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        drawn = make_plans(design, make_build(design, lang), tmp, lang)
        sheets = {int(key[5:]): path for key, path, _title in drawn}
        for num, name in PLAN_SAMPLES:
            if num in sheets:
                shutil.copyfile(sheets[num], os.path.join(out_dir, name + ".png"))
                print("  saved", os.path.join(out_dir, name + ".png"))


def find_help_icon(widget, key: str):
    """First visible HelpIcon with the given help key below ``widget``."""
    import hexbeam_gui
    if isinstance(widget, hexbeam_gui.HelpIcon) and widget.key == key and widget.winfo_viewable():
        return widget
    for child in widget.winfo_children():
        hit = find_help_icon(child, key)
        if hit is not None:
            return hit
    return None


def scroll_design(app, fraction: float) -> None:
    """Scroll the settings column of the Design tab (0 = top, 1 = bottom)."""
    for child in app.tab[app.t("ui.diseno")].winfo_children():
        canvas = getattr(child, "_parent_canvas", None)
        if canvas is not None:
            canvas.yview_moveto(fraction)


def wait_until(app, done, timeout: float) -> bool:
    """Run the Tk event loop until ``done()`` is true or ``timeout`` seconds pass."""
    t0 = time.time()
    while not done():
        app.update()
        time.sleep(0.05)
        if time.time() - t0 > timeout:
            return False
    return True


def configure(app, bands: str, quality: str) -> None:
    """Select the bands and the search settings of the screenshot design."""
    wanted = set(bands.split(","))
    for name, var in app.bv.items():
        var["a"].set(name in wanted)
    app.sv["quality"].var.set(app.t("opt.quality." + quality))
    app.sv["ground"].var.set(app.t("opt.ground.real"))
    app.sv["hub"].set("10")


def shoot_language(app, shot: Shooter, args, export_dir: str) -> None:
    import hexbeam_gui
    app._set_lang(i18n.language_name(shot.lang))
    app.update()
    shot.settle(1.0)
    configure(app, args.bands, args.quality)
    app.result = None
    t0 = time.time()
    app._optimise()
    if not wait_until(app, lambda: app.result is not None, 3000):
        raise RuntimeError("optimisation timed out")
    print("  optimised in %.0f s" % (time.time() - t0))
    shot.settle(1.0)

    shot.tab("ui.diseno")
    scroll_design(app, 0.0)
    shot.grab("01_design")
    icon = find_help_icon(app, "band_use")
    if icon is not None:
        icon.event_generate("<Enter>")
        shot.settle(0.8)
        shot.grab("02_design_help")
        icon.event_generate("<Leave>")
    scroll_design(app, 1.0)
    shot.grab("03_design_more")
    scroll_design(app, 0.0)

    shot.tab("ui.dimensiones")
    shot.grab("04_dimensions")

    shot.tab("ui.simular_optimizar")
    app.pb.set(1.0)
    app.log.see("end")
    shot.grab("05_simulate")

    shot.tab("ui.construccion")
    shot.grab("06_construction")

    shot.tab("ui.graficos")
    for i, key in enumerate(hexbeam_gui.FIG_TABS):
        app._show_fig(key)
        shot.grab("%02d_plots_%s" % (7 + i, key))

    if not shot.only or any(name in shot.only for _num, name in PLAN_SAMPLES):
        save_plan_samples(app.design, shot.out_dir, shot.lang)

    shot.tab("ui.tab_3d")
    app.mode3d_var.set(app.t("ui.view3d_antenna"))
    app._view3d_preset("iso")
    shot.grab("13_3d_antenna")
    app.mode3d_var.set(app.t("ui.view3d_pattern"))
    app._draw3d(True)
    shot.grab("14_3d_pattern")
    app.mode3d_var.set(app.t("ui.view3d_antenna"))
    app._draw3d(True)

    shot.tab("ui.exportar")
    app.out_dir.set(export_dir)
    app._export()
    wait_until(app, lambda: "hexbeam_project.json" in app.exp_log.get("1.0", "end"), 600)
    shot.grab("15_export")


def main() -> int:
    ap = argparse.ArgumentParser(description="Regenerate the README screenshots")
    ap.add_argument("--out", default=os.path.join(ROOT, "docs", "images"))
    ap.add_argument("--langs", default=",".join(i18n.available()))
    ap.add_argument("--bands", default="20m,15m,10m")
    ap.add_argument("--quality", default="fast", choices=["fast", "normal", "thorough"])
    ap.add_argument("--only", default="",
                    help="comma separated image names to (re)write, e.g. 15_export; default: all")
    ap.add_argument("--export-dir", default="/tmp",
                    help="parent folder for the sample export shown on the Export tab")
    ap.add_argument("--plans-only", action="store_true",
                    help="write only the sample construction sheets, from the initial dimensions (no GUI)")
    args = ap.parse_args()

    if args.plans_only:
        for code in args.langs.split(","):
            print("language", code)
            design = Design()
            design.bands = default_bands(args.bands.split(","))
            design.settings.lang = code
            design.params = initial_params(design)
            save_plan_samples(design, os.path.join(args.out, code), code)
        return 0

    import hexbeam_gui

    export_dir = os.path.join(args.export_dir, "hexbeam_out")
    os.makedirs(export_dir, exist_ok=True)
    app = hexbeam_gui.App(use_projects=False)
    app.update()
    app._set_scale("100%")
    for code in args.langs.split(","):
        print("language", code)
        only = set(args.only.split(",")) if args.only else None
        shoot_language(app, Shooter(app, os.path.join(args.out, code), code, only), args, export_dir)
    app.destroy()
    return 0


if __name__ == "__main__":
    sys.exit(main())
