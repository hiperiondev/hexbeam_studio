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
hexbeam_run.py - High-level entry points shared by the GUI and the command line:
the optimisation quality presets, ``optimise`` and ``export_all``.

License: GNU GPL v3 or later.  Author: Emiliano Gonzalez - LU3VEA.
"""

from __future__ import annotations

import os
import threading
from typing import Callable, Optional

from hexbeam_build import make_build
from hexbeam_core import Design
from hexbeam_necmodel import NEC_MODEL_DIR
from hexbeam_opt import OptResult, Optimizer
from hexbeam_project import save_nec_model
from hexbeam_report import (make_figures, write_best_deck, write_cutlist_csv, write_pdf,
                            write_text_report)
from i18n import tr

# Search effort of every quality.  ``c_budget`` is the number of neighbouring
# candidates the final polish may score per band and round.
QUALITY = {
    "fast": dict(n_global=32, n_top=2, passes=1, c_rounds=1, c_budget=48),
    "normal": dict(n_global=64, n_top=3, passes=2, c_rounds=2, c_budget=96),
    "thorough": dict(n_global=120, n_top=4, passes=3, c_rounds=3, c_budget=160),
}


def optimise(design: Design, quality: str = "normal",
             progress: Optional[Callable[[str, float, str], None]] = None,
             cancel: Optional[threading.Event] = None) -> OptResult:
    """Run the full optimisation and return the result (design is updated).  The bands that were
    optimised before keep their dimensions as the starting point; the bands without optimised
    dimensions are tuned first (see ``hexbeam_opt``)."""
    q = QUALITY.get(quality, QUALITY["normal"])
    opt = Optimizer(design, progress, cancel, **q)
    return opt.run()


def export_all(design: Design, result: OptResult, outdir: str,
               lang: Optional[str] = None,
               progress: Optional[Callable[[str, float, str], None]] = None) -> dict:
    """Write PDF, TXT, CSV, NEC deck, JSON project and the PNG figures."""
    lang = lang or design.settings.lang
    os.makedirs(outdir, exist_ok=True)
    build = make_build(design, lang)

    def say(m: str) -> None:
        if progress:
            progress("log", -1.0, m)

    files = {}
    files["txt"] = write_text_report(design, result, build,
                                     os.path.join(outdir, "hexbeam_report.txt"), lang)
    files["csv"] = write_cutlist_csv(build, os.path.join(outdir, "hexbeam_cutlist.csv"), lang)
    files["nec"] = write_best_deck(design, os.path.join(outdir, "hexbeam_best.nec"))
    files["nec_model"] = os.path.join(outdir, NEC_MODEL_DIR)
    save_nec_model(outdir, design)
    files["json"] = os.path.join(outdir, "hexbeam_project.json")
    with open(files["json"], "w", encoding="utf-8") as fh:
        fh.write(design.to_json())
    say(tr(lang, "cli.figures"))
    figs = make_figures(design, result, build, outdir, lang)
    files["pdf"] = os.path.join(outdir, "hexbeam_report.pdf")
    say(tr(lang, "cli.pdf"))
    try:
        ok = write_pdf(design, result, build, figs, files["pdf"], lang)
    except Exception as e:  # noqa: BLE001
        ok = False
        say(tr(lang, "cli.pdf_failed") % e)
    if not ok:
        files.pop("pdf")
        say(tr(lang, "cli.pdf_missing"))
    files["figures"] = figs
    files["build"] = build
    return files
