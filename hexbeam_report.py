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
hexbeam_report.py - Plots, text/CSV exports and the PDF report.

The PDF contains, in this order: overview, performance per band, complete
dimensions (leg by leg), wire cut list, marks along the spreaders, every
supporting element with the commercial lengths to buy, the construction
drawings, VSWR / radiation plots, the Pareto fronts of the optimiser and the
segmentation convergence check.
"""

from __future__ import annotations

import csv
import datetime
import math
import os
from dataclasses import replace
from typing import Dict, List, Optional, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from hexbeam_build import Build, cutlist_rows  # noqa: E402
from hexbeam_core import (BandEval, Design, SPREADER_ANGLES,  # noqa: E402
                          driver_halves, freq_list, reflector_path,
                          write_deck)
from hexbeam_opt import OptResult, sweep_points  # noqa: E402
from i18n import tr  # noqa: E402
from hexbeam_plots import (band_colors, fig_impedance, fig_pattern3d, fig_patterns,  # noqa: E402
                           fig_side_view, fig_swr, plot_locked, safe_name)

def L(lang: str, key: str) -> str:
    return tr(lang, key)


# ---------------------------------------------------------------------------
# Figures
# ---------------------------------------------------------------------------


def _uv(x: float, y: float, z: float = 0.0) -> Tuple[float, float]:
    """Plot coordinates of the plan view: front (+X) up, left (+Y) on the left (z is ignored)."""
    return -y, x


@plot_locked
def fig_top_view(design: Design, build: Build, path: str, lang: str = "es") -> str:
    st = design.settings
    cols = band_colors(design)
    fig, ax = plt.subplots(figsize=(7.4, 7.4))
    R = build.r_out
    # spreaders and perimeter
    pts = []
    for a in SPREADER_ANGLES:
        x, y = R * math.cos(math.radians(a)), R * math.sin(math.radians(a))
        u, v = _uv(x, y)
        ax.plot([0, u], [0, v], color="#777777", lw=2.2, solid_capstyle="round", zorder=1)
        pts.append((u, v))
    for i in range(6):
        a, b = pts[i], pts[(i + 1) % 6]
        ax.plot([a[0], b[0]], [a[1], b[1]], color="#bbbbbb", lw=1.0, ls=":", zorder=1)
    for i, a in enumerate(SPREADER_ANGLES):
        x, y = 1.08 * R * math.cos(math.radians(a)), 1.08 * R * math.sin(math.radians(a))
        u, v = _uv(x, y)
        ax.text(u, v, "S%d\n%+d°" % (i + 1, int(a)), ha="center", va="center",
                fontsize=8, color="#444444")
    for bb in build.bands:
        p = design.params[bb.name]
        plus, minus = driver_halves(p, st)
        for half in (plus, minus):
            uv = [_uv(*q) for q in half]
            ax.plot([q[0] for q in uv], [q[1] for q in uv], color=cols[bb.name],
                    lw=1.8, zorder=3)
        rp = [_uv(*q) for q in reflector_path(p, st)]
        ax.plot([q[0] for q in rp], [q[1] for q in rp], color=cols[bb.name], lw=1.8,
                ls="--", zorder=3)
        ax.plot([], [], color=cols[bb.name], lw=2, label="%s  (%.3f MHz)" % (bb.name, bb.f_mid))
    ax.annotate("", xy=(0, R * 1.0), xytext=(0, 0),
                arrowprops=dict(arrowstyle="->", color="#222222", lw=1.2))
    ax.text(0.04 * R, 0.62 * R, L(lang, 'rep.frente'), fontsize=9, rotation=90,
            color="#222222")
    ax.plot([0], [0], "ko", ms=5, zorder=5)
    ax.set_aspect("equal")
    lim = 1.22 * R
    ax.set_xlim(-lim, lim)
    ax.set_ylim(-lim, lim)
    ax.set_xlabel("m")
    ax.set_ylabel("m")
    ax.grid(alpha=0.25)
    ax.set_title(L(lang, 'rep.vista_superior_linea_continua_excitado_tra'), fontsize=10)
    ax.legend(loc="lower right", fontsize=8, framealpha=0.9)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path


@plot_locked
def fig_band_detail(design: Design, bb, path: str, lang: str = "es") -> str:
    """Drawing of one band with every leg length annotated."""
    st = design.settings
    p = design.params[bb.name]
    fig, ax = plt.subplots(figsize=(6.2, 5.0))
    plus, minus = driver_halves(p, st)
    rp = reflector_path(p, st)
    for half, sg in ((plus, 1), (minus, -1)):
        uv = [_uv(*q) for q in half]
        ax.plot([q[0] for q in uv], [q[1] for q in uv], color="#1f77b4", lw=2.2, marker="o", ms=3.5)
        for i in range(len(half) - 1):
            mx = 0.5 * (uv[i][0] + uv[i + 1][0])
            my = 0.5 * (uv[i][1] + uv[i + 1][1])
            ln = math.dist(half[i], half[i + 1])
            ax.text(mx, my, "%.3f" % ln, fontsize=8, color="#1f77b4",
                    bbox=dict(fc="white", ec="none", alpha=0.8, pad=0.5), ha="center")
    uv = [_uv(*q) for q in rp]
    ax.plot([q[0] for q in uv], [q[1] for q in uv], color="#d62728", lw=2.2, ls="--",
            marker="s", ms=3.5)
    for i in range(len(rp) - 1):
        mx = 0.5 * (uv[i][0] + uv[i + 1][0])
        my = 0.5 * (uv[i][1] + uv[i + 1][1])
        ln = math.dist(rp[i], rp[i + 1])
        ax.text(mx, my, "%.3f" % ln, fontsize=8, color="#d62728",
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=0.5), ha="center")
    R = max(p.ra, p.yt_d, p.rr, p.yt_r) * 1.1
    for a in SPREADER_ANGLES:
        u, v = _uv(R * math.cos(math.radians(a)), R * math.sin(math.radians(a)))
        ax.plot([0, u], [0, v], color="#aaaaaa", lw=1.5, zorder=0)
    ax.set_aspect("equal")
    ax.set_xlim(-R * 1.05, R * 1.05)
    ax.set_ylim(-R * 1.05, R * 1.05)
    ax.grid(alpha=0.25)
    ax.set_xlabel("m")
    ax.set_ylabel("m")
    ax.set_title("%s  %.3f-%.3f MHz   z=%.2f m   gap=%.3f m" % (bb.name, bb.f_lo, bb.f_hi, bb.z, bb.gap),
                 fontsize=10)
    ax.plot([], [], color="#1f77b4", lw=2, label=L(lang, 'rep.excitado_cada_mitad'))
    ax.plot([], [], color="#d62728", lw=2, ls="--", label=L(lang, 'rep.reflector'))
    ax.legend(fontsize=8, loc="lower right")
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


@plot_locked
def fig_pareto(design: Design, result: OptResult, path: str, lang: str = "es") -> str:
    bands = [b for b in design.active_bands() if result.history.get(b.name)]
    if not bands:
        return ""
    n = len(bands)
    cols = 2
    rows = int(math.ceil(n / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(7.4, 2.9 * rows), squeeze=False)
    for k, b in enumerate(bands):
        ax = axes[k // cols][k % cols]
        h = [c for c in result.history[b.name] if c.fb == c.fb and c.swr_mean < 6]
        if not h:
            continue
        sc = ax.scatter([c.swr_mean for c in h], [max(-5, c.fb) for c in h],
                        c=[c.gain for c in h], s=9, cmap="viridis", alpha=0.65)
        fr = result.pareto.get(b.name, [])
        ax.scatter([c.swr_mean for c in fr], [c.fb for c in fr], s=34, facecolors="none",
                   edgecolors="#d62728", lw=1.2, label=L(lang, 'rep.frente_de_pareto'))
        ev = result.evals.get(b.name)
        if ev:
            ax.scatter([ev.swr_mean], [ev.fb_db], marker="*", s=130, c="#ff7f0e",
                       edgecolors="k", zorder=5, label=L(lang, 'rep.diseno_final'))
        ax.set_title(b.name, fontsize=9)
        ax.set_xlabel(L(lang, 'rep.roe_medio'), fontsize=8)
        ax.set_ylabel("F/B (dB)", fontsize=8)
        ax.grid(alpha=0.25)
        ax.legend(fontsize=6, loc="lower right")
        cb = fig.colorbar(sc, ax=ax)
        cb.set_label("dBi", fontsize=7)
    for k in range(n, rows * cols):
        axes[k // cols][k % cols].axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)
    return path


def make_figures(design: Design, result: Optional[OptResult], build: Build, outdir: str,
                 lang: str = "es", full: bool = True) -> Dict[str, str]:
    """Write the PNG figures and return them by key.  With ``full`` false (or without a
    result) only the geometry figures (top, side, one per band) are drawn."""
    os.makedirs(outdir, exist_ok=True)
    f: Dict[str, str] = {}
    f["top"] = fig_top_view(design, build, os.path.join(outdir, "hexbeam_top.png"), lang)
    f["side"] = fig_side_view(design, build, os.path.join(outdir, "hexbeam_side.png"), lang)
    if not full or result is None:
        for bb in build.bands:
            f["band_" + bb.name] = fig_band_detail(design, bb, os.path.join(
                outdir, "hexbeam_band_%s.png" % safe_name(bb.name)), lang)
        return f
    f["swr"] = fig_swr(design, result, os.path.join(outdir, "hexbeam_swr.png"), lang)
    f["imp"] = fig_impedance(design, result, os.path.join(outdir, "hexbeam_impedance.png"))
    allb = design.active_bands()
    f["pat"] = fig_patterns(design, result, os.path.join(outdir, "hexbeam_patterns.png"), lang,
                            allb[:3])
    k = 1
    for i in range(3, len(allb), 3):
        f["pat%d" % k] = fig_patterns(design, result, os.path.join(
            outdir, "hexbeam_patterns_%d.png" % (k + 1)), lang, allb[i:i + 3])
        k += 1
    f["3d"] = fig_pattern3d(design, result, os.path.join(outdir, "hexbeam_3d.png"), lang, allb[:4])
    k = 1
    for i in range(4, len(allb), 4):
        f["3d%d" % k] = fig_pattern3d(design, result, os.path.join(
            outdir, "hexbeam_3d_%d.png" % (k + 1)), lang, allb[i:i + 4])
        k += 1
    par = fig_pareto(design, result, os.path.join(outdir, "hexbeam_pareto.png"), lang)
    if par:
        f["pareto"] = par
    for bb in build.bands:
        f["band_" + bb.name] = fig_band_detail(
            design, bb, os.path.join(outdir, "hexbeam_band_%s.png" % safe_name(bb.name)), lang)
    return f


# ---------------------------------------------------------------------------
# Plain-text / CSV / NEC exports
# ---------------------------------------------------------------------------


def bandwidth_swr2(ev: BandEval, f_lo: Optional[float] = None,
                   f_hi: Optional[float] = None) -> float:
    """Width (MHz) of the simulated range where VSWR < 2 (linear interpolation of
    the wide display sweep), clipped to [f_lo, f_hi] when these are given."""
    fr = ev.ext_freqs or ev.freqs
    sw = ev.ext_swr or ev.swr
    if not fr:
        return 0.0
    lo = f_lo if f_lo is not None else -1e9
    hi = f_hi if f_hi is not None else 1e9
    tot = 0.0
    for i in range(len(fr) - 1):
        a, b = sw[i], sw[i + 1]
        f0, f1 = fr[i], fr[i + 1]
        if a < 2 and b < 2:
            x0, x1 = f0, f1
        elif a < 2 or b < 2:
            t = (2.0 - a) / (b - a) if b != a else 0.0
            t = max(0.0, min(1.0, t))
            x0, x1 = (f0, f0 + (f1 - f0) * t) if a < 2 else (f0 + (f1 - f0) * t, f1)
        else:
            continue
        tot += max(0.0, min(x1, hi) - max(x0, lo))
    return tot


def write_text_report(design: Design, result: OptResult, build: Build, path: str,
                      lang: str = "es") -> str:
    st = design.settings
    T = lambda k: tr(lang, k)  # noqa: E731
    out: List[str] = []
    w = out.append
    w(T("txt.title") % datetime.datetime.now().strftime("%Y-%m-%d %H:%M"))
    w("=" * 78)
    w(T("txt.wire") % (st.wire_dia_mm, T("opt.wire." + st.wire_preset), st.sigma, st.ins_factor))
    if st.ground == "free":
        w(T("txt.env_free"))
    else:
        w(T("txt.env_real") % (T("opt.gclass." + st.ground_class), st.ground_eps, st.ground_sigma,
                               st.hub_height_m))
    w(T("txt.shape") % (st.refl_shape, st.bow_c, build.turn_radius))
    w(T("txt.geom") % (T("opt.geom." + st.geometry_mode).split(" (")[0], 1000 * st.stack_pitch_m,
                       1000 * st.feed_gap_m, 1000 * st.feed_zone_h_m))
    stack = ["%s %.0f" % (bb.name, 1000 * bb.dz) for bb in build.bands if bb.dz > 0]
    if stack:
        w(T("txt.stack") % ", ".join(stack))
    w("")
    w("%-5s %-17s %7s %7s %6s %7s %7s %6s %14s" % (
        T("txt.h_band"), T("txt.h_segment"), T("txt.h_swrmin"), T("txt.h_swrmax"), T("txt.h_bw2"),
        T("txt.h_gain"), "F/B",
        T("txt.h_toa"), T("txt.h_zc")))
    for b in design.active_bands():
        ev = result.evals.get(b.name)
        if not ev or not ev.freqs:
            continue
        z = ev.z_mid
        w("%-5s %7.3f-%-8.3f %7.2f %7.2f %6.3f %7.2f %7.1f %6.0f %7.1f%+7.1fj" % (
            b.name, b.f_lo, b.f_hi, ev.swr_min, ev.swr_max, bandwidth_swr2(ev, b.f_lo, b.f_hi),
            ev.gain_dbi, ev.fb_db, ev.takeoff_deg, z.real, z.imag))
    w("")
    w(T("txt.cutlist"))
    w("%-5s %-30s %9s %9s %9s" % (T("txt.h_band"), T("txt.h_element"), "NEC", T("txt.h_cut"), T("txt.h_qty")))
    for bb in build.bands:
        w("%-5s %-30s %9.3f %9.3f %9d" % (bb.name, T("bld.driven_half"), bb.driver_half_nec, bb.driver_half_cut, 2))
        w("%-5s %-30s %9.3f %9.3f %9d" % (bb.name, T("bld.reflector"), bb.refl_nec, bb.refl_cut, 1))
        w("%-5s %-30s %9s %9.3f %9d" % (bb.name, T("bld.spacer"), "-", bb.spacer_len + 0.06, 2))
    for j in build.jumpers:
        w("%-5s %-30s %9.3f %9.3f %9d" % ("%s-%s" % (j.lower, j.upper), T("bld.jumper"), j.length, j.cut, 2))
    w("")
    w(T("txt.supports"))
    for it in build.items:
        if it.kind == "spacer":
            continue
        w("  %-48s x%d  %.3f m   %s" % (it.name, it.qty, it.length, it.note))
    w("")
    w(T("txt.purchase"))
    for pl in build.purchase:
        w("  %-36s %3d x %-14s %s %4.1f %%   %s" % (pl.item, pl.qty, pl.stock, T("txt.waste"),
                                                    pl.waste_pct, pl.cuts))
    w("")
    w(T("txt.hardware"))
    for a, n, d in build.hardware:
        w("  %-56s x%d   %s" % (a, n, d))
    w("")
    w(T("txt.notes"))
    for n in build.notes:
        w("  - " + n)
    w("")
    for c in result.conv:
        w(T("txt.conv") % (c.band, c.dz_pct, c.dv_max, c.swr_ref, c.swr_fine,
                           "OK" if c.ok else T("txt.check")))
    if any(not c.ok for c in result.conv):
        w(T("txt.conv_warn"))
    if result.bound_hits:
        w("")
        w(T("txt.bounds"))
        for name, hits in result.bound_hits.items():
            for pn, side in hits:
                w(T("txt.bound_item") % (name, pn, T("opt." + side)))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(out) + "\n")
    return path


def write_cutlist_csv(build: Build, path: str, lang: str = "es") -> str:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        csv.writer(fh).writerows(cutlist_rows(build, lang))
    return path


def write_best_deck(design: Design, path: str) -> str:
    """Complete multi-band NEC deck (all bands, VSWR sweep + pattern at centres, on the
    same 5 degree grid as the final sweep of the report)."""
    fl: List[float] = []
    rp: List[float] = []
    for b in design.active_bands():
        fl += freq_list(b.f_lo, b.f_hi, sweep_points(b, design.settings.n_freq_final))
        rp.append(b.f_mid)
    fl = sorted(set(round(f, 5) for f in fl + rp))
    fine = Design(design.bands, design.params, replace(design.settings, pattern_step_deg=5.0))
    write_deck(fine, path, fl, rp, comment="Hexbeam Studio - final multi-band deck",
               seg_scale=design.settings.final_scale)
    return path


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------


def write_pdf(design: Design, result: OptResult, build: Build, figs: Dict[str, str],
              path: str, lang: str = "es") -> bool:
    try:
        from reportlab.lib import colors
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
        from reportlab.lib.units import mm
        from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph,
                                        SimpleDocTemplate, Spacer, Table, TableStyle)
    except ImportError:
        return False

    st = design.settings
    NAVY = colors.HexColor("#0f2a43")
    ACC = colors.HexColor("#1f7a8c")
    LIGHT = colors.HexColor("#f2f6f8")
    ss = getSampleStyleSheet()
    h0 = ParagraphStyle("h0", parent=ss["Title"], fontSize=24, leading=28, textColor=NAVY,
                        alignment=0, spaceAfter=2)
    h1 = ParagraphStyle("h1", parent=ss["Heading1"], fontSize=14, textColor=NAVY, spaceBefore=8,
                        spaceAfter=4)
    h2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=11, textColor=ACC, spaceBefore=6,
                        spaceAfter=3)
    body = ParagraphStyle("b", parent=ss["BodyText"], fontSize=8.8, leading=11.5)
    small = ParagraphStyle("s", parent=body, fontSize=7.4, leading=9.2)
    cell = ParagraphStyle("c", parent=body, fontSize=7.6, leading=9.2)
    cellb = ParagraphStyle("cb", parent=cell, fontName="Helvetica-Bold")

    def P(t, s=body):
        return Paragraph(t, s)

    def table(data, widths, header=True, zebra=True):
        rows = []
        for ri, r in enumerate(data):
            rr = []
            for v in r:
                if isinstance(v, str):
                    rr.append(Paragraph(v, cellb if (ri == 0 and header) else cell))
                else:
                    rr.append(v)
            rows.append(rr)
        t = Table(rows, colWidths=widths, repeatRows=1 if header else 0)
        sty = [("GRID", (0, 0), (-1, -1), 0.3, colors.HexColor("#c9d3da")),
               ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
               ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
        if header:
            sty += [("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe9ee"))]
        if zebra:
            for i in range(1, len(rows)):
                if i % 2 == 0:
                    sty.append(("BACKGROUND", (0, i), (-1, i), LIGHT))
        t.setStyle(TableStyle(sty))
        return t

    def img(p, wmm, hmax_mm=235):
        from PIL import Image as PI
        with PI.open(p) as im:
            w, h = im.size
        wd = wmm * mm
        ht = wd * h / w
        if ht > hmax_mm * mm:
            ht = hmax_mm * mm
            wd = ht * w / h
        return Image(p, width=wd, height=ht)

    def fm(x, nd=3):
        return ("%." + str(nd) + "f") % x

    def foot(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(colors.HexColor("#6b7785"))
        canvas.drawString(15 * mm, 8 * mm, "Hexbeam Studio  -  %s" %
                          ", ".join(b.name for b in design.active_bands()))
        canvas.drawRightString(195 * mm, 8 * mm, "%s %d" % (L(lang, 'rep.pagina'), doc.page))
        canvas.restoreState()

    doc = SimpleDocTemplate(path, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm,
                            topMargin=14 * mm, bottomMargin=14 * mm,
                            title="Hexbeam", author="Hexbeam Studio")
    S: list = []
    bands = design.active_bands()
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")

    # ---- cover / overview ----------------------------------------------------
    S.append(P(L(lang, 'rep.antena_hexbeam_multibanda'), h0))
    S.append(P(L(lang, 'rep.informe_de_diseno_simulacion_y_construccio'), h2))
    S.append(P("%s: %s &nbsp;&nbsp; %s" % (L(lang, 'rep.bandas'),
               ", ".join(b.name for b in bands), now), small))
    S.append(Spacer(1, 4))
    nsim = result.n_sims
    kp = [[L(lang, 'rep.radio_de_giro'), "%.2f m  (Ø %.2f m)" % (build.turn_radius, 2 * build.turn_radius)],
          [L(lang, 'rep.largo_de_cada_spreader'), "%.2f m  x 6" % build.spreader_len],
          [L(lang, 'ui.poste_central'), "%.2f m" % build.post_len],
          [L(lang, 'rep.alambre_total_cortes'), "%.1f m  (Ø %.1f mm)" % (build.wire_total, st.wire_dia_mm)],
          [L(lang, 'ui.forma_del_reflector'),
           L(lang, 'rep.u_banda_ancha') if st.refl_shape == "U" else L(lang, 'rep.w_clasica')],
          [L(lang, 'rep.entorno_simulado'),
           L(lang, 'rep.espacio_libre') if st.ground == "free" else
           L(lang, 'rep.tierra_s_eps_0f_sigma_4f_s_m_hub_a_1f_m') %
           (L(lang, 'opt.gclass.' + st.ground_class), st.ground_eps, st.ground_sigma, st.hub_height_m)],
          [L(lang, 'rep.material'), L(lang, "rep.material_fmt") %
           (L(lang, "opt.wire." + st.wire_preset), st.wire_dia_mm, st.sigma, st.ins_factor)],
          [L(lang, 'rep.motor'), L(lang, "rep.engine_text") % (
              st.seg_per_lambda, st.final_scale, nsim)]]
    S.append(table([[P("<b>%s</b>" % a, cell), P(b, cell)] for a, b in kp], [52 * mm, 128 * mm],
                   header=False))
    S.append(Spacer(1, 6))
    S.append(img(figs["top"], 150))

    # ---- performance -----------------------------------------------------------
    S.append(PageBreak())
    S.append(P(L(lang, 'rep.1_rendimiento_simulado_por_banda'), h1))
    hdr = [L(lang, "ui.banda"), L(lang, 'rep.segmento_mhz'), L(lang, "rep.h_swr_minmax"),
           L(lang, 'rep.bw_vswr_lt_2_mhz'), L(lang, 'rep.gan_dbi'),
           "F/B (dB)", L(lang, 'rep.f_r_peor_db'), L(lang, 'rep.elev'),
           L(lang, 'ui.z_centro_ohm')]
    rows = [hdr]
    for b in bands:
        ev = result.evals.get(b.name)
        if not ev or not ev.freqs:
            continue
        z = ev.z_mid
        rows.append([b.name, "%.3f - %.3f" % (b.f_lo, b.f_hi), "%.2f / %.2f" % (ev.swr_min, ev.swr_max),
                     "%.3f" % bandwidth_swr2(ev, b.f_lo, b.f_hi), "%.2f" % ev.gain_dbi, "%.1f" % ev.fb_db,
                     "%.1f" % ev.fr_worst_db, "%.0f" % ev.takeoff_deg, "%.1f %+.1fj" % (z.real, z.imag)])
    S.append(table(rows, [12 * mm, 28 * mm, 24 * mm, 22 * mm, 17 * mm, 15 * mm, 20 * mm, 14 * mm, 28 * mm]))
    S.append(Spacer(1, 4))
    S.append(P(L(lang, 'rep.el_vswr_se_calcula_respecto_de_0f_ohm_dire') % st.z0, small))
    S.append(Spacer(1, 6))
    S.append(img(figs["swr"], 165))

    # ---- dimensions --------------------------------------------------------------
    S.append(PageBreak())
    S.append(P(L(lang, 'rep.2_dimensiones_completas_del_elemento_radia'), h1))
    S.append(P(L(lang, 'rep.sistema_de_coordenadas_m_origen_en_el_eje_') % (1000 * st.end_allow_m, st.ins_factor), small))
    S.append(Spacer(1, 4))
    for bb in build.bands:
        p = design.params[bb.name]
        plus, _ = driver_halves(p, st)
        rp = reflector_path(p, st)
        blk = [P(L(lang, "rep.band_heading") % (bb.name, bb.f_lo, bb.f_hi), h2)]
        rows = [[L(lang, 'rep.punto'), "X (m)", "Y (m)", "Z (m)", L(lang, 'rep.tramo'),
                 L(lang, 'rep.largo_nec_m_2')]]
        names_d = [L(lang, 'rep.punta_s2'), L(lang, 'rep.vertice_s1'),
                   L(lang, 'rep.alimentacion')]
        for i, q in enumerate(plus):
            leg = "" if i == len(plus) - 1 else ("%.3f" % bb.driver_legs[i])
            legn = "" if i == len(plus) - 1 else "%s -> %s" % (names_d[i], names_d[i + 1])
            rows.append([L(lang, 'rep.excitado') + names_d[i], fm(q[0]), fm(q[1]), fm(q[2]), legn, leg])
        rows.append([P("<b>%s</b>" % L(lang, 'rep.excitado_total_por_mitad'), cell),
                     "", "", "", "", "<b>%.3f</b>" % bb.driver_half_nec])
        rn = []
        if st.refl_shape == "W":
            rn = [L(lang, 'rep.punta_s2'), L(lang, 'rep.rodilla_s3'),
                  L(lang, 'rep.centro_poste'), L(lang, 'rep.rodilla_s4'),
                  L(lang, 'rep.punta_s5')]
        else:
            rn = [L(lang, 'rep.punta_s2'), L(lang, 'rep.rodilla_s3'),
                  L(lang, 'rep.rodilla_s4'), L(lang, 'rep.punta_s5')]
        for i, q in enumerate(rp):
            leg = "" if i == len(rp) - 1 else ("%.3f" % bb.refl_legs[i])
            legn = "" if i == len(rp) - 1 else "%s -> %s" % (rn[i], rn[i + 1])
            rows.append([L(lang, 'rep.reflector_3') + rn[i], fm(q[0]), fm(q[1]), fm(q[2]), legn, leg])
        rows.append([P("<b>%s</b>" % L(lang, 'rep.reflector_total'), cell),
                     "", "", "", "", "<b>%.3f</b>" % bb.refl_nec])
        blk.append(table(rows, [46 * mm, 18 * mm, 18 * mm, 18 * mm, 52 * mm, 28 * mm]))
        blk.append(P(L(lang, 'rep.la_otra_mitad_del_excitado_s5_s6_es_la_ima') % (500 * st.feed_gap_m), small))
        blk.append(Spacer(1, 3))
        blk.append(P(L(lang, 'rep.separacion_de_puntas_excitado_reflector_3f') %
            (bb.gap, bb.ra, bb.rr, bb.yt_d, bb.z), small))
        S.append(KeepTogether(blk))

    # ---- cut list ---------------------------------------------------------------
    S.append(PageBreak())
    S.append(P(L(lang, 'rep.3_lista_de_corte_del_alambre_y_cuerdas_de_'), h1))
    rows = [[L(lang, 'ui.banda'), L(lang, 'ui.elemento'), L(lang, 'ui.cant'),
             L(lang, 'rep.largo_nec_m'), L(lang, 'rep.largo_de_corte_m'),
             L(lang, 'rep.largo_de_corte_mm'), L(lang, 'ui.tramos_m')]]
    for bb in build.bands:
        rows.append([bb.name, L(lang, 'ui.mitad_excitada'), "2", "%.3f" % bb.driver_half_nec,
                     "<b>%.3f</b>" % bb.driver_half_cut, "<b>%.0f</b>" % (1000 * bb.driver_half_cut),
                     " + ".join("%.3f" % x for x in bb.driver_legs)])
        rows.append([bb.name, L(lang, 'rep.reflector_2'), "1", "%.3f" % bb.refl_nec,
                     "<b>%.3f</b>" % bb.refl_cut, "<b>%.0f</b>" % (1000 * bb.refl_cut),
                     " + ".join("%.3f" % x for x in bb.refl_legs)])
        rows.append([bb.name, L(lang, 'ui.cuerda_separadora_de_puntas'), "2", "-",
                     "%.3f" % (bb.spacer_len + 0.06), "%.0f" % (1000 * (bb.spacer_len + 0.06)),
                     L(lang, 'rep.punta_a_punta_3f_0_06_de_nudos') % bb.spacer_len])
    for j in build.jumpers:
        rows.append(["%s-%s" % (j.lower, j.upper), L(lang, 'bld.jumper'), "2", "%.3f" % j.length,
                     "<b>%.3f</b>" % j.cut, "<b>%.0f</b>" % (1000 * j.cut),
                     L(lang, 'bld.jumper_note') % j.length])
    S.append(table(rows, [13 * mm, 40 * mm, 11 * mm, 20 * mm, 24 * mm, 24 * mm, 48 * mm]))
    S.append(Spacer(1, 4))
    S.append(P(L(lang, 'rep.alambre_total_de_corte_1f_m_marque_el_cent') % build.wire_total, body))

    # ---- marks on spreaders ---------------------------------------------------------
    S.append(P(L(lang, 'rep.4_marcas_sobre_los_spreaders'), h1))
    S.append(P(L(lang, 'rep.distancias_medidas_a_lo_largo_del_spreader'), small))
    S.append(Spacer(1, 3))
    rows = [[L(lang, 'ui.banda'),
             L(lang, 'rep.s1_s6_30_vertice_excitado'),
             L(lang, 'rep.soporte_cm'),
             L(lang, 'rep.s2_s5_90_punta_excitado'),
             L(lang, 'rep.s2_s5_punta_reflector'),
             L(lang, 'rep.soporte_cm'),
             L(lang, 'rep.s3_s4_150_rodilla_reflector'),
             L(lang, 'rep.soporte_cm')]]
    for bb in build.bands:
        rows.append([bb.name, "%.3f m" % bb.marks_front, "%+.0f" % (100 * bb.drop_front),
                     "%.3f m" % bb.marks_side_d, "%.3f m" % bb.marks_side_r,
                     "%+.0f / %+.0f" % (100 * bb.drop_side_d, 100 * bb.drop_side_r),
                     "%.3f m" % bb.marks_rear, "%+.0f" % (100 * bb.drop_rear)])
    S.append(table(rows, [13 * mm, 30 * mm, 17 * mm, 26 * mm, 26 * mm, 22 * mm, 30 * mm, 17 * mm]))

    # ---- support elements ----------------------------------------------------------------
    S.append(PageBreak())
    S.append(P(L(lang, 'rep.5_elementos_de_soporte_y_compra'), h1))
    rows = [[L(lang, 'ui.elemento'), L(lang, 'ui.cant'), L(lang, 'ui.largo_m'),
             L(lang, 'rep.largo_mm'), L(lang, 'ui.observaciones')]]
    for it in build.items:
        if it.kind == "spacer":
            continue
        rows.append([it.name, str(it.qty), "<b>%.3f</b>" % it.length, "%.0f" % (1000 * it.length), it.note])
    for bb in build.bands:
        rows.append([L(lang, 'rep.cuerda_separadora_de_puntas') + bb.name, "2",
                     "<b>%.3f</b>" % (bb.spacer_len + 0.06), "%.0f" % (1000 * (bb.spacer_len + 0.06)),
                     L(lang, 'rep.punta_a_punta_3f_m_nudos') % bb.spacer_len])
    S.append(table(rows, [58 * mm, 12 * mm, 20 * mm, 20 * mm, 70 * mm]))
    S.append(Spacer(1, 6))
    S.append(P(L(lang, 'rep.alturas_de_los_puntos_de_alimentacion_sobr'), h2))
    rows = [[L(lang, 'ui.banda'), L(lang, 'rep.altura_m'), L(lang, 'rep.desde_la_base_del_poste_m')]]
    for nm, z in build.feed_levels:
        rows.append([nm, "%.3f" % z, "%.3f" % (z + 0.20)])
    S.append(table(rows, [30 * mm, 40 * mm, 60 * mm]))
    S.append(Spacer(1, 6))
    S.append(P(L(lang, 'rep.plan_de_compra_largos_comerciales_configur'), h2))
    rows = [[L(lang, 'ui.item'), L(lang, 'ui.largo_comercial'), L(lang, 'ui.cant'),
             L(lang, 'rep.plan_de_cortes'), L(lang, 'rep.desperdicio')]]
    for pl in build.purchase:
        rows.append([pl.item, pl.stock, str(pl.qty), pl.cuts, "%.1f %%" % pl.waste_pct])
    S.append(table(rows, [40 * mm, 28 * mm, 12 * mm, 80 * mm, 20 * mm]))
    S.append(Spacer(1, 6))
    S.append(P(L(lang, 'rep.herrajes_y_varios'), h2))
    rows = [[L(lang, 'ui.item'), L(lang, 'ui.cant'), L(lang, 'rep.detalle')]]
    for a, n, d in build.hardware:
        rows.append([a, str(n), d])
    S.append(table(rows, [70 * mm, 14 * mm, 96 * mm]))
    S.append(Spacer(1, 4))
    for n in build.notes:
        S.append(P("- " + n, small))
    S.append(Spacer(1, 6))
    S.append(img(figs["side"], 160))

    # ---- per band drawings ----------------------------------------------------------------
    S.append(PageBreak())
    S.append(P(L(lang, 'rep.6_planos_por_banda_cotas_en_metros'), h1))
    pair: list = []
    for bb in build.bands:
        pair.append(img(figs["band_" + bb.name], 86))
        if len(pair) == 2:
            S.append(Table([pair], colWidths=[90 * mm, 90 * mm]))
            pair = []
    if pair:
        S.append(Table([pair + [""]], colWidths=[90 * mm, 90 * mm]))

    # ---- plots -------------------------------------------------------------------------------
    S.append(PageBreak())
    S.append(P(L(lang, 'rep.7_impedancia_y_diagramas_de_radiacion'), h1))
    S.append(img(figs["imp"], 160))
    keys3d = ["3d"] + sorted(k for k in figs if k.startswith("3d") and k != "3d")
    for key in ["pat"] + sorted(k for k in figs if k.startswith("pat") and k != "pat") + keys3d:
        S.append(PageBreak())
        S.append(img(figs[key], 150))
    if "pareto" in figs:
        S.append(PageBreak())
        S.append(P(L(lang, 'rep.8_busqueda_de_dimensiones_frente_de_pareto'), h1))
        S.append(P(L(lang, 'rep.cada_punto_es_una_geometria_simulada_con_n'), small))
        S.append(img(figs["pareto"], 160))

    # ---- convergence --------------------------------------------------------------------------
    S.append(Spacer(1, 6))
    S.append(P(L(lang, 'rep.9_verificacion_de_convergencia_de_la_segme'), h1))
    rows = [[L(lang, 'ui.banda'), L(lang, "rep.z_basis"),
             L(lang, "rep.z_seg2"), L(lang, "rep.h_dz"), L(lang, "rep.h_dv"),
             L(lang, "rep.h_vswr"), L(lang, 'rep.estado')]]
    for c in result.conv:
        rows.append([c.band, "%.1f %+.1fj" % (c.z_ref.real, c.z_ref.imag),
                     "%.1f %+.1fj" % (c.z_fine.real, c.z_fine.imag), "%.1f" % c.dz_pct,
                     "%.2f" % c.dv_max, "%.2f -> %.2f" % (c.swr_ref, c.swr_fine),
                     "OK" if c.ok else L(lang, 'rep.revisar')])
    S.append(table(rows, [14 * mm, 36 * mm, 36 * mm, 16 * mm, 16 * mm, 32 * mm, 24 * mm]))
    S.append(Spacer(1, 4))
    S.append(P(L(lang, 'rep.un_cambio_pequeno_al_aumentar_los_segmento'), small))
    if any(not c.ok for c in result.conv):
        S.append(P('<font color="#b00020"><b>%s</b></font>' % L(lang, "rep.conv_warn"), small))
    if result.bound_hits:
        S.append(Spacer(1, 4))
        S.append(P("<b>%s</b>: %s" % (L(lang, 'rep.bounds'), "; ".join(
            "%s %s (%s)" % (n, pn, L(lang, "opt." + sd))
            for n, hits in result.bound_hits.items() for pn, sd in hits)), small))

    # ---- notes ----------------------------------------------------------------------------------
    S.append(P(L(lang, 'rep.10_notas_de_ajuste_y_referencias'), h1))
    notes = [
        L(lang, 'rep.mida_con_un_analizador_de_antena_en_el_con'),
        L(lang, 'rep.las_bandas_cercanas_12_m_y_10_m_17_m_y_15_'),
        L(lang, 'rep.el_plano_de_tierra_la_altura_y_los_objetos'),
        L(lang, 'rep.un_choke_de_modo_comun_1_1_en_el_punto_de_'),
        L(lang, "rep.limits"),
        L(lang, "rep.refs"),
    ]
    for n in notes:
        S.append(P("- " + n, small))
    doc.build(S, onFirstPage=foot, onLaterPages=foot)
    return True
