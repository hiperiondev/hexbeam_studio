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
hexbeam.py - command-line parser and entry function of Hexbeam Studio: calculation, nec2c simulation, optimisation and
construction report for multiband hexagonal beams (G3TXQ style).

Usage
-----
  python3 hexbeam_studio.py                # opens the GUI (CustomTkinter, light mode)
  python3 hexbeam_studio.py --cli --bands 20m,15m,10m --out result_dir
  python3 hexbeam_studio.py --cli --load project.json --out result_dir --simulate-only

Files of the toolkit (all in src/; hexbeam_studio.py in the project root starts it)
--------------------
  hexbeam_core.py    band database, 3-D conformal geometry, NEC-2 deck, nec2c runner/parser
  hexbeam_opt.py     optimiser of the complete multi-band structure (stages A/B/C, Pareto,
                     convergence study)
  hexbeam_build.py   wire cut list, supports, marks on spreaders, purchase plan
  hexbeam_pattern.py smooth resampling of the radiation-pattern tables
  hexbeam_plots.py   presentation figures (side view, VSWR/impedance, patterns, 3-D surface)
  hexbeam_plans.py   construction drawing sheets (assembly, hub, post, marks, cords, frame,
                     wire plan per band, cut list)
  hexbeam_report.py  text/CSV exports and the PDF report
  hexbeam_run.py     quality presets, optimise() and export_all() shared by CLI and GUI
  hexbeam_gui.py     CustomTkinter front-end

License: GNU GPL v3 or later.  Author: Emiliano Gonzalez - LU3VEA.
"""

from __future__ import annotations

import argparse
import os
import time
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import i18n  # noqa: E402
from i18n import tr  # noqa: E402
from hexbeam_core import (BAND_DB, Band, Design, GROUND_PRESETS, Settings,  # noqa: E402
                          WIRE_PRESETS, assign_heights, default_bands, find_nec2c, initial_params,
                          validate_geometry, validate_settings)
from hexbeam_opt import EtaClock, simulate_current  # noqa: E402
from hexbeam_run import QUALITY, export_all, optimise  # noqa: E402

D = Settings()


# Design options: (flag, argparse type, Settings attribute, help).  Their default is
# "not given", so that a loaded project keeps its own values unless the flag is used.
OPTIONS = [
    ("--ground", str, "ground", "free | real"),
    ("--ground-class", str, "ground_class", "ground class: " + ", ".join(GROUND_PRESETS)),
    ("--height", float, "hub_height_m", "hub height above ground (m)"),
    ("--wire-dia", float, "wire_dia_mm", "wire diameter (mm)"),
    ("--wire", str, "wire_preset", "wire preset: " + ", ".join(WIRE_PRESETS)),
    ("--shape", str, "refl_shape", "reflector shape: U | W"),
    ("--rmax", float, "rmax_m", "max radius of the lowest band (m), 0 = auto"),
    ("--bow", float, "bow_c", "spreader bow c (z = c r^2)"),
    ("--geometry", str, "geometry_mode",
     "conformal: wires follow the bowed spreaders; flat: one plane per band"),
    ("--stack-pitch", float, "stack_pitch_m", "minimum (and starting) wire-to-wire spacing between bands (m)"),
    ("--stack-max", float, "stack_max_m", "largest band spacing the optimiser may use (m)"),
    ("--feed-gap", float, "feed_gap_m", "feed gap (m)"),
    ("--feed-zone-h", float, "feed_zone_h_m", "segment length of the feed zone (m)"),
    ("--final-scale", float, "final_scale",
     "segmentation scale of the final polish, sweeps and deck (higher = slower, more converged)"),
    ("--swr-target", float, "swr_target", "target VSWR"),
    ("--fb-target", float, "fb_target_db", "front-to-back target (dB)"),
]
CHOICES = {"ground": ["free", "real"], "ground_class": list(GROUND_PRESETS),
           "wire_preset": list(WIRE_PRESETS), "refl_shape": ["U", "W"],
           "geometry_mode": ["conformal", "flat"]}


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Hexbeam Studio (nec2c)")
    ap.add_argument("--cli", action="store_true", help="run without GUI")
    ap.add_argument("--bands", default=None,
                    help="comma separated (default 20m,17m,15m,12m,10m): " + ",".join(BAND_DB))
    ap.add_argument("--custom-band", action="append", default=[],
                    metavar="NAME:FLO:FHI", help="extra band, e.g. 60m:5.3515:5.3665")
    ap.add_argument("--out", default="hexbeam_out")
    ap.add_argument("--load", default="", help="project .json to load (its bands are kept; "
                    "every design option given here overrides the loaded value)")
    ap.add_argument("--simulate-only", action="store_true",
                    help="simulate the loaded/initial geometry without optimising")
    ap.add_argument("--quality", choices=list(QUALITY), default="normal")
    ap.add_argument("--warm", action="store_true",
                    help="start the optimisation from the dimensions of the loaded project")
    for flag, typ, attr, hlp in OPTIONS:
        ap.add_argument(flag, type=typ, default=None, dest=attr, choices=CHOICES.get(attr),
                        help="%s (default %s)" % (hlp, getattr(D, attr)))
    ap.add_argument("--lang", choices=i18n.available(), default=None)
    ap.add_argument("--nec2c", default="")
    ap.add_argument("--jobs", type=int, default=0)
    ap.add_argument("--fast-ground", action="store_true",
                    help="optimiser stage B over the faster reflection-coefficient ground (GN 0); the "
                         "final polish, the sweeps and the deck keep the Sommerfeld ground")
    ap.add_argument("--no-symmetry", action="store_true",
                    help="simulate every wire explicitly instead of the half structure plus "
                         "the X-Z mirror card (same results, slower)")
    return ap


def apply_options(st: Settings, args: argparse.Namespace) -> None:
    """Copy the design options that were given on the command line into ``st``."""
    for _flag, _typ, attr, _hlp in OPTIONS:
        v = getattr(args, attr)
        if v is None:
            continue
        if attr == "wire_preset":
            st.apply_wire_preset(v)
        elif attr == "ground_class":
            st.apply_ground_class(v)
        else:
            setattr(st, attr, v)


def main(argv=None) -> int:
    args = build_parser().parse_args(argv)
    if not args.cli:
        try:
            from hexbeam_gui import launch
        except ImportError as e:
            print("GUI unavailable (%s). Install customtkinter or use --cli." % e)
            return 2
        launch()
        return 0

    lang = args.lang or D.lang
    if args.load:
        try:
            with open(args.load, "r", encoding="utf-8") as fh:
                design = Design.from_json(fh.read())
        except (OSError, ValueError, TypeError) as e:
            print(tr(lang, "cli.load_failed") % (args.load, e))
            return 2
        if args.bands is not None or args.custom_band:
            print(tr(lang, "cli.bands_ignored"))
    else:
        design = Design()
        names = [b.strip() for b in (args.bands or "20m,17m,15m,12m,10m").split(",") if b.strip()]
        unknown = [n for n in names if n not in BAND_DB]
        if unknown:
            print(tr(lang, "cli.bad_band") % (", ".join(unknown), ", ".join(BAND_DB)))
            return 2
        design.bands = default_bands(names)
        for cb in args.custom_band:
            try:
                n, lo, hi = cb.split(":")
                design.bands.append(Band(n, float(lo), float(hi)))
            except ValueError:
                print(tr(lang, "cli.bad_custom") % cb)
                return 2
        design.settings.lang = D.lang
    apply_options(design.settings, args)
    if args.lang:
        design.settings.lang = args.lang
    design.settings.nec2c = args.nec2c or design.settings.nec2c
    design.settings.jobs = args.jobs or design.settings.jobs
    if args.no_symmetry:
        design.settings.symmetry = False
    if args.fast_ground:
        design.settings.fast_ground_search = True
    lang = design.settings.lang
    if not find_nec2c(design.settings.nec2c):
        print(tr(lang, "cli.no_nec"))
        return 2
    errs = validate_settings(design)
    if errs:
        for k, a in errs:
            print(tr(lang, k) % a if a else tr(lang, k))
        return 2

    last_tick = [0.0]
    clock = EtaClock()

    def cb(kind, frac, msg):
        clock.note(frac)
        if kind == "log":
            print("%s %s" % (clock.stamp(), msg), flush=True)
        elif kind == "tick":                        # frequent updates: at most one line a second
            now = time.monotonic()
            if now - last_tick[0] >= 1.0:
                last_tick[0] = now
                print("%s [%3.0f%%] %s" % (clock.stamp(), 100 * frac, msg), flush=True)
        elif frac >= 0:
            print("%s [%3.0f%%] %s" % (clock.stamp(), 100 * frac, msg), flush=True)

    if not design.params or any(b.name not in design.params for b in design.active_bands()):
        design.params = initial_params(design)
    else:
        assign_heights(design, design.params)       # the geometry options may have changed
    bad = validate_geometry(design)
    if bad:
        print(tr(lang, "opt.err_geom") % (bad[0],))
        return 2
    if args.simulate_only:
        result = simulate_current(design, cb)
    else:
        result = optimise(design, args.quality, cb, warm=args.warm)
    files = export_all(design, result, args.out, design.settings.lang, cb)
    print("%s %s" % (clock.stamp(), tr(lang, "cli.done") % os.path.abspath(args.out)))
    for k in ("pdf", "txt", "csv", "nec", "json"):
        if k in files:
            print("  %-4s %s" % (k, files[k]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
