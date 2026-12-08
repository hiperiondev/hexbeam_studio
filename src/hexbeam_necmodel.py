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
hexbeam_necmodel.py - The NEC model of the last antenna, as text (no file is written here).

``build_nec_model(design)`` returns ``{file name: text}`` for the folder ``nec_model`` of a project:
the complete antenna with the latest dimensions and every deck the program feeds to nec2c.

    antenna.nec               portable deck of the final antenna: every wire explicit, final mesh,
                              final sweep of every band + radiation pattern at the band centres
                              (the same deck as the exported ``hexbeam_best.nec``)
    antenna_sim.nec           the deck as the final sweep and the simulation run it (mirror ``GX``
                              card when ``Settings.symmetry`` is set; same structure and results)
    antenna_opt_A_free.nec    optimiser, stage A: free space, coarse mesh
    antenna_opt_B_ground.nec  optimiser, stage B: the requested ground, coarse mesh
                              (reflection-coefficient ground when ``fast_ground_search``)
    wires.csv                 every wire of the final mesh (tag, role, band, ends, radius, segments)
    model.json                dimensions of every band, settings, meshes, source and ground
    README.txt                what each file is

Stage C of the optimiser (polish at ``final_scale`` over the requested ground) is the structure of
``antenna_sim.nec`` with ``n_freq_opt`` frequencies per band.
"""

from __future__ import annotations

import csv
import dataclasses
import io
import json
import math
from dataclasses import replace
from typing import Dict, List, Optional, Tuple

from hexbeam_build import make_build
from hexbeam_core import (Design, build_half_wires, deck_head, deck_tail, freq_list,
                          mirror_wires, simulation_key)
from hexbeam_opt import COARSE, focus_freqs, sweep_points

NEC_MODEL_DIR = "nec_model"
MODEL_VERSION = 1

# Every file this module may write (the ones of an older model that are no longer produced are removed).
FILES = ("antenna.nec", "antenna_sim.nec", "antenna_opt_A_free.nec", "antenna_opt_B_ground.nec",
         "wires.csv", "model.json", "README.txt")


def _fine(design: Design) -> Design:
    """The design with the 5 degree pattern grid of the final sweep."""
    return Design(design.bands, design.params, replace(design.settings, pattern_step_deg=5.0))


def final_freqs(design: Design) -> Tuple[List[float], List[float]]:
    """(frequencies, pattern frequencies) of the final sweep of every active band."""
    fl: List[float] = []
    rp: List[float] = []
    for b in design.active_bands():
        fl += freq_list(b.f_lo, b.f_hi, sweep_points(b, design.settings.n_freq_final))
        rp.append(b.f_mid)
    return sorted(set(round(f, 5) for f in fl + rp)), rp


def opt_freqs(design: Design) -> Tuple[List[float], List[float]]:
    """(frequencies, pattern frequencies) of the sweep of the optimiser: ``n_freq_opt`` per band."""
    fl: List[float] = []
    rp: List[float] = []
    for b in design.active_bands():
        fl += focus_freqs(b, design.settings.n_freq_opt)
        rp.append(b.f_mid)
    return sorted(set(round(f, 5) for f in fl + rp)), rp


def deck_text(design: Design, freqs: List[float], rp: List[float], comment: str,
              seg_scale: float, symmetric: bool) -> Tuple[str, int]:
    """Complete deck text and its segment count; the mesh basis is ``Design.seg_freq``."""
    basis = design.seg_freq() or max(list(freqs) + list(rp))
    head, n_seg = deck_head(design, basis, seg_scale, symmetric, comment)
    return "\n".join(head + deck_tail(design.settings, freqs, rp)) + "\n", n_seg


def final_deck_text(design: Design) -> str:
    """The portable deck of the final antenna (``hexbeam_best.nec``)."""
    fl, rp = final_freqs(design)
    return deck_text(_fine(design), fl, rp, "Hexbeam Studio - final multi-band deck",
                     design.settings.final_scale, False)[0]


def _wires_csv(wires, source_tag: int) -> str:
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["tag", "role", "band", "x1", "y1", "z1", "x2", "y2", "z2", "radius_m", "segments", "source"])
    for x in wires:
        w.writerow([x.tag, x.role, x.band] + ["%.5f" % v for v in (*x.p1, *x.p2)]
                   + ["%.6f" % x.radius, x.segs, 1 if x.tag == source_tag else 0])
    return buf.getvalue()


CONSISTENCY_TOL_M = 1e-6


def consistency(design: Design) -> Dict[str, dict]:
    """Per band, the conductor lengths of the NEC wires against those of the construction
    (``hexbeam_build``: the cut list is derived from them).  Both are taken from the same
    dimensions, so they must agree; ``ok`` False would mean that the model, the plots and the
    construction describe different antennas."""
    basis = design.seg_freq() or max(b.f_hi for b in design.active_bands())
    half, _, _ = build_half_wires(design, basis, 1.0, mesh=False)    # the physical conductors
    full = half + mirror_wires(half)
    build = make_build(design)
    out: Dict[str, dict] = {}
    for bb in build.bands:
        drv = sum(math.dist(w.p1, w.p2) for w in full if w.band == bb.name and w.role == "driver")
        ref = sum(math.dist(w.p1, w.p2) for w in full if w.band == bb.name and w.role == "reflector")
        d_b, r_b = 2.0 * bb.driver_half_nec, bb.refl_nec
        out[bb.name] = {
            "driver_nec_m": drv, "driver_construction_m": d_b,
            "reflector_nec_m": ref, "reflector_construction_m": r_b,
            "ok": abs(drv - d_b) < CONSISTENCY_TOL_M and abs(ref - r_b) < CONSISTENCY_TOL_M,
        }
    return out


def build_nec_model(design: Design, result_key: Optional[str] = None) -> Dict[str, str]:
    """Every file of the NEC model of ``design`` (name -> text).  Raises when the geometry of the
    design cannot be built (the caller then keeps the model it wrote before).

    ``result_key`` is the ``simulation_key`` of the design the stored result (the one the plots show)
    was simulated from, or None when there is no result; ``model.json`` tells whether it still matches."""
    st = design.settings
    bands = design.active_bands()
    if not bands:
        raise ValueError("no active bands")
    out: Dict[str, str] = {}
    fl, rp = final_freqs(design)
    fine = _fine(design)
    scale = st.final_scale
    out["antenna.nec"] = deck_text(fine, fl, rp, "Hexbeam Studio - final multi-band deck", scale, False)[0]
    out["antenna_sim.nec"], n_seg = deck_text(
        fine, fl, rp, "Hexbeam Studio - simulation deck (final sweep)", scale, bool(st.symmetry))
    ofl, orp = opt_freqs(design)
    free = Design(design.bands, design.params, replace(st, ground="free"))
    out["antenna_opt_A_free.nec"] = deck_text(
        free, ofl, orp, "Hexbeam Studio - optimiser stage A (free space, coarse mesh)", COARSE,
        bool(st.symmetry))[0]
    if st.ground == "real":
        b_st = replace(st, ground_rc=True) if st.fast_ground_search else st
        out["antenna_opt_B_ground.nec"] = deck_text(
            Design(design.bands, design.params, b_st), ofl, orp,
            "Hexbeam Studio - optimiser stage B (ground, coarse mesh)", COARSE, bool(st.symmetry))[0]

    basis = design.seg_freq() or max(fl)
    half, source_tag, _ = build_half_wires(design, basis, scale)
    wires = half + mirror_wires(half)
    out["wires.csv"] = _wires_csv(wires, source_tag)

    key = simulation_key(design)
    cons = consistency(design)
    build = make_build(design)
    meta = {
        "version": MODEL_VERSION,
        "simulation_key": key,
        "result": {"present": result_key is not None,
                   "matches_design": result_key == key if result_key is not None else None,
                   "note": "the plots and tables of the program come from this result; when it does not "
                           "match, simulate again"},
        "geometry_consistency": cons,
        "construction": {bb.name: {"z_m": bb.z, "dz_m": bb.dz, "driver_half_cut_m": bb.driver_half_cut,
                                   "reflector_cut_m": bb.refl_cut, "spacer_m": bb.spacer_len}
                         for bb in build.bands},
        "bands": [dataclasses.asdict(b) for b in bands],
        "dimensions_m": {b.name: dataclasses.asdict(design.params[b.name]) for b in bands},
        "settings": dataclasses.asdict(st),
        "mesh": {
            "segment_basis_mhz": basis,
            "seg_per_lambda": st.seg_per_lambda,
            "final_scale": scale,
            "coarse_scale_optimiser_AB": COARSE,
            "segments_total": n_seg,
            "wires_total": len(wires),
            "wires_in_half_model": len(half),
        },
        "source": {"half_tag": source_tag, "half_model_wires": len(half),
                   "note": "EX on the half-model wire; with GX the mirror wire carries tag + %d" % len(half)},
        "ground": {"type": st.ground, "eps_r": st.ground_eps, "sigma_s_m": st.ground_sigma,
                   "class": st.ground_class},
        "frequencies_mhz": {"final_sweep": fl, "final_pattern": rp, "optimiser_sweep": ofl},
    }
    out["model.json"] = json.dumps(meta, indent=1, ensure_ascii=False) + "\n"
    out["README.txt"] = _readme(design, n_seg, basis, "antenna_opt_B_ground.nec" in out)
    return out


def _readme(design: Design, n_seg: int, basis: float, has_b: bool) -> str:
    st = design.settings
    lines = [
        "Hexbeam Studio - NEC model of the last antenna",
        "",
        "Rewritten automatically every time the project saves, with the latest dimensions.",
        "Bands: " + ", ".join(b.name for b in design.active_bands()),
        "Segments of the complete structure: %d (basis %.3f MHz, %.0f seg/lambda, final scale %.2f)"
        % (n_seg, basis, st.seg_per_lambda, st.final_scale),
        "Ground: %s" % (("real, eps_r %.1f, sigma %.4f S/m" % (st.ground_eps, st.ground_sigma))
                        if st.ground == "real" else "free space"),
        "",
        "antenna.nec               portable deck: every wire explicit, final mesh, final sweep",
        "antenna_sim.nec           deck as the simulation runs it (GX mirror card: %s)" % (
            "yes" if st.symmetry else "no, explicit"),
        "antenna_opt_A_free.nec    optimiser stage A: free space, coarse mesh (scale %.2f)" % COARSE,
    ]
    if has_b:
        lines.append("antenna_opt_B_ground.nec  optimiser stage B: ground%s, coarse mesh" % (
            " by reflection coefficient (GN 0)" if st.fast_ground_search else ""))
    lines += [
        "                          stage C (final polish) = antenna_sim.nec structure, %d freqs/band" % st.n_freq_opt,
        "wires.csv                 wire table of the final mesh",
        "model.json                dimensions, settings, mesh, source, frequencies, cut lengths of the",
        "                          construction, NEC-vs-construction check, and whether the stored result",
        "                          (the plots) still matches this design",
        "",
        "Run:  nec2c -i antenna.nec -o antenna.out",
        "",
    ]
    return "\n".join(lines)
