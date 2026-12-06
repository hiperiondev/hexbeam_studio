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
language) and photographs every tab and every plot.  The images are written to
``<out>/<lang>/<name>.png``.

Usage
-----
  xvfb-run -a -s "-screen 0 1500x950x24" python3 tools/make_screenshots.py --out docs/images
  python3 tools/make_screenshots.py --out docs/images --langs en --bands 20m,17m,15m

Requirements: nec2c, Tk (python3-tk), a display (a real one or Xvfb) and the packages of
requirements.txt.
"""

from __future__ import annotations

import argparse
import os
import sys
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from PIL import ImageGrab  # noqa: E402

import hexbeam_gui  # noqa: E402
import i18n  # noqa: E402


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
        x, y = app.winfo_rootx(), app.winfo_rooty()
        w, h = app.winfo_width(), app.winfo_height()
        im = ImageGrab.grab(bbox=(x, y, x + w, y + h), xdisplay=os.environ.get("DISPLAY"))
        path = os.path.join(self.out_dir, name + ".png")
        im.save(path, optimize=True)
        print("  saved", path)

    def tab(self, key: str) -> None:
        self.app.tabs.set(self.app.t(key))
        self.settle()


def find_help_icon(widget, key: str):
    """First visible HelpIcon with the given help key below ``widget``."""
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
    args = ap.parse_args()

    export_dir = os.path.join(args.export_dir, "hexbeam_out")
    os.makedirs(export_dir, exist_ok=True)
    app = hexbeam_gui.App()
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
