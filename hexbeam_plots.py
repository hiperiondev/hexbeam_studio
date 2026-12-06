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
hexbeam_plots.py - presentation-quality figures: side view, VSWR / impedance
sweeps, continuous azimuth / elevation patterns and the 3-D gain surface.
"""

from __future__ import annotations

import functools
import math
import re
import threading
from typing import Dict, Optional

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import Normalize  # noqa: E402
from matplotlib.patches import FancyBboxPatch  # noqa: E402
from matplotlib.ticker import NullLocator  # noqa: E402

from hexbeam_core import (SPREADER_ANGLES, Design, bow_z, build_wires,  # noqa: E402
                          driver_halves, reflector_path)
from hexbeam_pattern import FLOOR_DB, cuts, dense_pattern  # noqa: E402
from i18n import tr  # noqa: E402

PALETTE = ["#1f77b4", "#d62728", "#2ca02c", "#9467bd", "#ff7f0e",
           "#17becf", "#8c564b", "#e377c2"]
INK = "#2b3642"
MUTED = "#6b7886"
PAPER = "#fbfcfd"

plt.rcParams.update({
    "font.family": "DejaVu Sans", "axes.edgecolor": "#c5ced8", "axes.labelcolor": INK,
    "xtick.color": MUTED, "ytick.color": MUTED, "text.color": INK,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "bold",
    "axes.titlesize": 10, "axes.labelsize": 9, "figure.facecolor": PAPER,
    "axes.facecolor": PAPER, "savefig.facecolor": PAPER,
})


_PLOT_LOCK = threading.RLock()   # pyplot keeps global state: one figure at a time


def plot_locked(fn):
    """Serialise a figure function (the GUI and the export may draw concurrently)."""
    @functools.wraps(fn)
    def wrapper(*args, **kw):
        with _PLOT_LOCK:
            return fn(*args, **kw)
    return wrapper


def safe_name(name: str) -> str:
    """Band name usable inside a file name."""
    return re.sub(r"[^\w.-]+", "_", name) or "band"


def band_colors(design: Design) -> Dict[str, str]:
    names = [b.name for b in design.active_bands()]
    return {n: PALETTE[i % len(PALETTE)] for i, n in enumerate(names)}


def _t(lang: str, key: str) -> str:
    return tr(lang, key)


def _save(fig, path: str, dpi: int = 150) -> str:
    fig.savefig(path, dpi=dpi)
    plt.close(fig)
    return path


# ---------------------------------------------------------------------------
# Side view
# ---------------------------------------------------------------------------


def structure_geometry(design: Design, build) -> Dict[str, list]:
    """The constructed antenna as 3-D lines (metres, hub plane at z = 0):
      wires      (band, role, p1, p2)  every conductor of the NEC model, both halves
      spreaders  polylines of the six bowed spreaders
      cords      (post top, attachment point on the spreader) of the six support cords
      post       (bottom, top) of the central post
      joints     band -> wire vertices tied to a spreader (tips, apexes, knees)
      drops      (band, wire vertex, point of the spreader below it): the drop cords of
                 the cut list (only where the wire does not lie on the spreader)
    Everything comes from the same geometry that is simulated and cut."""
    st = design.settings
    R = build.r_out
    wires, _, _ = build_wires(design, design.seg_freq(), 1.0, mesh=False)
    zb = st.hub_height_m if st.ground == "real" else 10.0      # height of the hub plane in the NEC model
    rs = np.linspace(0.0, R, 60)
    spreaders = []
    for a in SPREADER_ANGLES:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        spreaders.append(np.array([(r * ca, r * sa, bow_z(r, st.bow_c)) for r in rs]))
    rc = st.cord_frac * R
    cords = []
    for a in SPREADER_ANGLES:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        cords.append(((0.0, 0.0, build.post_top), (rc * ca, rc * sa, bow_z(rc, st.bow_c))))
    joints: Dict[str, list] = {}
    for bb in build.bands:
        p = design.params[bb.name]
        plus, minus = driver_halves(p, st)
        pts = list(plus[:2]) + list(minus[:2]) + list(reflector_path(p, st))
        joints[bb.name] = pts
    drops = []
    for name, pts in joints.items():
        for q in pts:
            r = math.hypot(q[0], q[1])
            if r > 0.2 and q[2] - bow_z(r, st.bow_c) > 0.005:
                drops.append((name, tuple(q), (q[0], q[1], bow_z(r, st.bow_c))))
    return {"drops": drops, "wires": [(w.band, w.role, (w.p1[0], w.p1[1], w.p1[2] - zb),
                       (w.p2[0], w.p2[1], w.p2[2] - zb)) for w in wires],
            "spreaders": spreaders, "cords": cords,
            "post": ((0.0, 0.0, build.post_top - build.post_len), (0.0, 0.0, build.post_top)),
            "joints": joints}


@plot_locked
def fig_side_view(design: Design, build, path: str, lang: str = "es") -> str:
    """Side view: orthographic projection along the Y axis of the constructed antenna,
    so every line is a real conductor, spreader, cord or the post, seen from the -Y
    side (nearer parts are drawn over farther ones)."""
    st = design.settings
    cols = band_colors(design)
    R = build.r_out
    top = build.post_top
    geo = structure_geometry(design, build)
    items = []                              # (depth y, kind, xs, zs, colour)
    for sp in geo["spreaders"]:
        items.append((float(sp[:, 1].mean()), "spreader", sp[:, 0], sp[:, 2], "#34414f"))
    for band, role, p1, p2 in geo["wires"]:
        c = cols.get(band, "#555555")
        items.append((0.5 * (p1[1] + p2[1]), "feed" if role in ("feedline", "source") else "wire",
                      np.array([p1[0], p2[0]]), np.array([p1[2], p2[2]]), c))
    for pt, pa in geo["cords"]:
        items.append((0.5 * (pt[1] + pa[1]), "cord", np.array([pt[0], pa[0]]),
                      np.array([pt[2], pa[2]]), "#c58a2b"))
    for band, q, sp in geo["drops"]:
        items.append((q[1], "cord", np.array([q[0], sp[0]]), np.array([q[2], sp[2]]),
                      cols.get(band, "#555555")))
    xs_all = np.concatenate([it[2] for it in items])
    zs_all = np.concatenate([it[3] for it in items])
    half = float(np.abs(xs_all).max())
    ymin = -0.95
    ymax = float(max(top, zs_all.max())) + 0.45
    labx = half * 1.12
    xmin, xmax = -half * 1.3, labx + 0.62 * R
    W = 8.4
    fig, ax = plt.subplots(figsize=(W, W * (ymax - ymin) / (xmax - xmin) + 1.0))
    ax.set_axis_off()
    # post and hub plate (on the axis, behind the nearer conductors)
    ax.add_patch(FancyBboxPatch((-0.045, geo["post"][0][2]), 0.09, top - geo["post"][0][2],
                                boxstyle="round,pad=0,rounding_size=0.03",
                                fc="#aab6c2", ec="#46515c", lw=1.0, zorder=1))
    ax.add_patch(FancyBboxPatch((-0.26, -0.055), 0.52, 0.11, boxstyle="round,pad=0,rounding_size=0.04",
                                fc="#2f3b49", ec="#1d2631", lw=1.0, zorder=1.5))
    ax.plot([0], [top], "o", color="#46515c", ms=6, zorder=1.6)
    # conductors, far (+Y) to near (-Y)
    for k, (_, kind, xs, zs, c) in enumerate(sorted(items, key=lambda it: -it[0])):
        zo = 3.0 + k * 0.002
        if kind == "spreader":
            ax.plot(xs, zs, color=c, lw=6.5, solid_capstyle="round", zorder=zo)
            ax.plot(xs, zs, color="#7f93a8", lw=2.2, solid_capstyle="round", zorder=zo + 0.001)
        elif kind == "cord":
            ax.plot(xs, zs, color=c, lw=1.1, zorder=zo)
        elif kind == "feed":
            ax.plot(xs, zs, color="#2b3642", lw=1.6, solid_capstyle="round", zorder=zo)
        else:
            ax.plot(xs, zs, color=c, lw=2.4, solid_capstyle="round", zorder=zo)
    for pt, pa in geo["cords"]:
        ax.plot([pa[0]], [pa[2]], "o", color="#c58a2b", ms=3.5, zorder=9)
    # band tags: the leader ends on the band's rightmost conductor point
    order = []
    for bb in build.bands:
        pts = geo["joints"][bb.name]
        q = max(pts, key=lambda v: v[0])
        order.append((q[2], q[0], bb))
    order.sort(key=lambda t: t[0])
    zspan = ymax - ymin
    gap = 0.075 * zspan * 1.45
    ly = []
    for z, _, bb in order:
        y = z if not ly or z >= ly[-1] + gap else ly[-1] + gap
        ly.append(y)
    for (z, x, bb), yl in zip(order, ly):
        c = cols[bb.name]
        for q in geo["joints"][bb.name]:
            ax.plot([q[0]], [q[2]], "o", color="white", mec=c, mew=1.3, ms=4.0, zorder=8)
        ax.plot([x, labx - 0.05], [z, yl], color=c, lw=0.8, alpha=0.8, zorder=2)
        ax.text(labx, yl, "%s   z = %.2f m" % (bb.name, bb.z), va="center", ha="left",
                fontsize=9, color="white", fontweight="bold", zorder=10,
                bbox=dict(boxstyle="round,pad=0.32,rounding_size=0.5", fc=c, ec="none"))
    # dimensions
    yd = -0.55
    xr = R * math.cos(math.radians(abs(SPREADER_ANGLES[0])))
    ax.annotate("", xy=(xr, yd), xytext=(0, yd), arrowprops=dict(arrowstyle="<->", color=MUTED, lw=1.1))
    ax.text(xr / 2, yd - 0.12, "R = %.2f m  (x %.2f m)" % (R, xr), ha="center", va="top",
            fontsize=9, color=INK)
    xd = -half * 1.12
    zb = geo["post"][0][2]
    ax.annotate("", xy=(xd, top), xytext=(xd, zb), arrowprops=dict(arrowstyle="<->", color=MUTED, lw=1.1))
    ax.text(xd - 0.08, 0.5 * (top + zb), "%s %.2f m" % (_t(lang, "plt.post"), build.post_len),
            rotation=90, ha="right", va="center", fontsize=9, color=INK)
    ax.set_xlim(xmin, xmax)
    ax.set_ylim(ymin, ymax)
    ax.set_aspect("equal")
    fig.suptitle(_t(lang, "plt.side_title"), x=0.02, y=1 - 0.12 / fig.get_figheight(), ha="left", fontsize=13, fontweight="bold")
    fig.text(0.02, 1 - 0.50 / fig.get_figheight(), _t(lang, "plt.side_sub") % (st.bow_c, build.post_len), fontsize=8.5, color=MUTED)
    fig.subplots_adjust(left=0.02, right=0.99, top=1 - 0.95 / fig.get_figheight(), bottom=0.02)
    return _save(fig, path, 160)


VIEWS_3D = {"iso": (24.0, -58.0), "top": (90.0, -90.0), "front": (0.0, 0.0),
            "side": (0.0, -90.0)}    # (elevation, azimuth) of the 3-D antenna view


def draw_antenna3d(ax, design: Design, build, lang: str = "es", view: str = "iso") -> None:
    """Draw the constructed antenna (wires by band, spreaders, cords, post, feed bus) on
    a 3-D axes with true proportions.  The view can be changed afterwards with the
    mouse (rotate / pan / zoom) or ``set_antenna_view``."""
    cols = band_colors(design)
    geo = structure_geometry(design, build)
    R = build.r_out
    ax.set_axis_on()
    ax.plot([0, 0], [0, 0], [geo["post"][0][2], geo["post"][1][2]], color="#8f9eab", lw=5,
            solid_capstyle="round")
    for sp in geo["spreaders"]:
        ax.plot(sp[:, 0], sp[:, 1], sp[:, 2], color="#34414f", lw=3.2, solid_capstyle="round")
    for pt, pa in geo["cords"]:
        ax.plot([pt[0], pa[0]], [pt[1], pa[1]], [pt[2], pa[2]], color="#c58a2b", lw=0.9)
    for band, q, sp in geo["drops"]:
        ax.plot([q[0], sp[0]], [q[1], sp[1]], [q[2], sp[2]], color=cols.get(band, "#555555"), lw=0.8)
    seen = set()
    for band, role, p1, p2 in geo["wires"]:
        if role in ("feedline", "source"):
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]], color="#2b3642", lw=1.6)
            continue
        ax.plot([p1[0], p2[0]], [p1[1], p2[1]], [p1[2], p2[2]], color=cols.get(band, "#555555"),
                lw=1.8, label=None if band in seen else band)
        seen.add(band)
    allp = [q for _, _, p1, p2 in geo["wires"] for q in (p1, p2)] + [tuple(v) for sp in geo["spreaders"] for v in sp[::59]]
    allp.append(geo["post"][0])
    allp.append(geo["post"][1])
    a = np.array(allp)
    lo, hi = a.min(axis=0), a.max(axis=0)
    c = 0.5 * (lo + hi)
    span = np.maximum(hi - lo, 0.2 * R)
    ax.set_xlim(c[0] - span[0] / 2, c[0] + span[0] / 2)
    ax.set_ylim(c[1] - span[1] / 2, c[1] + span[1] / 2)
    ax.set_zlim(c[2] - span[2] / 2, c[2] + span[2] / 2)
    ax.set_box_aspect(tuple(span))
    ax.set_xlabel("X (m)  " + _t(lang, "plt.front"), fontsize=8)
    ax.set_ylabel("Y (m)", fontsize=8)
    ax.set_zlabel("Z (m)", fontsize=8)
    ax.tick_params(labelsize=7)
    ax.legend(loc="upper left", fontsize=8, framealpha=0.9)
    set_antenna_view(ax, view)


def set_antenna_view(ax, view: str) -> None:
    """Camera of a 3-D antenna axes: ``iso``, ``top``, ``front`` (seen from +X) or
    ``side``."""
    elev, azim = VIEWS_3D.get(view, VIEWS_3D["iso"])
    ax.view_init(elev=elev, azim=azim)


# ---------------------------------------------------------------------------
# VSWR and impedance
# ---------------------------------------------------------------------------


def _band_sweep(ev):
    if ev.ext_freqs:
        return ev.ext_freqs, ev.ext_swr, ev.ext_z
    return ev.freqs, ev.swr, ev.z


@plot_locked
def fig_swr(design: Design, result, path: str, lang: str = "es") -> str:
    bands = design.active_bands()
    cols = band_colors(design)
    n = max(1, len(bands))
    fig, axes = plt.subplots(n, 1, figsize=(7.6, 2.15 * n + 0.5), squeeze=False)
    ticks = [1, 1.5, 2, 3, 5, 10, 20, 50, 100, 200]
    for ax, b in zip(axes[:, 0], bands):
        ev = result.evals.get(b.name)
        c = cols[b.name]
        if not ev or not ev.freqs:
            ax.text(0.5, 0.5, b.name + ": n/a", transform=ax.transAxes, ha="center")
            continue
        f, s, _ = _band_sweep(ev)
        s = [min(max(x, 1.0), 500.0) for x in s]
        ax.axvspan(b.f_lo, b.f_hi, color=c, alpha=0.13, lw=0)
        ax.axhspan(1.0, 2.0, color="#2ca02c", alpha=0.05, lw=0)
        ax.plot(f, s, color=c, lw=2.0, zorder=3)
        ax.plot(ev.freqs, [min(max(x, 1.0), 500.0) for x in ev.swr], "o", color="white", mec=c,
                mew=1.2, ms=3.6, zorder=4)
        ax.set_yscale("log")
        top = min(max(max(s) * 1.25, 3.2), 500.0)
        ax.set_ylim(1.0, top)
        tk = [t for t in ticks if 1.0 <= t <= top]
        ax.set_yticks(tk)
        ax.set_yticklabels(["%g" % t for t in tk])
        ax.yaxis.set_minor_locator(NullLocator())
        ax.axhline(2.0, color="#8a96a3", lw=0.8, ls="--")
        ax.axhline(1.5, color="#b9c3cd", lw=0.8, ls=":")
        i = int(np.argmin(s))
        ax.plot([f[i]], [s[i]], "v", color=c, ms=7, zorder=5)
        ax.annotate("%.2f @ %.3f" % (s[i], f[i]), (f[i], s[i]), xytext=(0, 9), textcoords="offset points",
                    ha="center", fontsize=8, color=INK)
        ax.set_xlim(f[0], f[-1])
        ax.set_ylabel(_t(lang, "plt.vswr"))
        sw = ev.swr
        ax.set_title("%s   %.3f - %.3f MHz      %s %.2f / %.2f" % (
            b.name, b.f_lo, b.f_hi, _t(lang, "plt.in_segment"), min(sw), max(sw)),
            fontsize=9, loc="left")
        ax.grid(alpha=0.25, which="major")
    axes[-1, 0].set_xlabel("MHz")
    fig.tight_layout()
    return _save(fig, path, 140)


@plot_locked
def fig_impedance(design: Design, result, path: str) -> str:
    bands = design.active_bands()
    cols = band_colors(design)
    n = max(1, len(bands))
    fig, axes = plt.subplots(n, 1, figsize=(7.6, 2.15 * n + 0.5), squeeze=False)
    for ax, b in zip(axes[:, 0], bands):
        ev = result.evals.get(b.name)
        c = cols[b.name]
        if not ev or not ev.freqs:
            continue
        f, _, z = _band_sweep(ev)
        r = np.clip([x.real for x in z], -400, 400)
        x = np.clip([x.imag for x in z], -400, 400)
        ax.axvspan(b.f_lo, b.f_hi, color=c, alpha=0.13, lw=0)
        ax.plot(f, r, color=c, lw=2.0, label="R")
        ax.plot(f, x, color="#4a5560", lw=1.6, ls="--", label="X")
        ax.axhline(0, color="#9aa6b2", lw=0.7)
        ax.axhline(design.settings.z0, color="#b9c3cd", lw=0.9, ls=":")
        lim = max(120.0, min(400.0, 1.1 * max(abs(r).max(), abs(x).max())))
        ax.set_ylim(-lim * 0.6, lim)
        ax.set_xlim(f[0], f[-1])
        ax.set_ylabel("ohm")
        ax.set_title(b.name, fontsize=9, loc="left")
        ax.grid(alpha=0.25)
        ax.legend(fontsize=7, loc="upper right", frameon=False, ncol=2)
    axes[-1, 0].set_xlabel("MHz")
    fig.tight_layout()
    return _save(fig, path, 140)


# ---------------------------------------------------------------------------
# Patterns
# ---------------------------------------------------------------------------


def _style_polar(ax) -> None:
    """Rings are labelled in dB relative to the peak gain (0 dB at the outer ring)."""
    ax.set_ylim(0, FLOOR_DB)
    ax.set_yticks([10, 20, 30, 40])
    ax.set_yticklabels(["%.0f" % (v - FLOOR_DB) for v in (10, 20, 30, 40)], fontsize=6,
                       color=MUTED)
    ax.grid(color="#d3dbe3", lw=0.7)
    ax.spines["polar"].set_color("#c5ced8")
    ax.tick_params(axis="x", labelsize=7)


@plot_locked
def fig_patterns(design: Design, result, path: str, lang: str = "es",
                 bands: Optional[list] = None) -> str:
    bands = bands or design.active_bands()
    n = max(1, len(bands))
    cols = band_colors(design)
    ground = design.settings.ground == "real"
    fig = plt.figure(figsize=(7.6, 3.3 * n))
    for i, b in enumerate(bands):
        ev = result.evals.get(b.name)
        dn = dense_pattern(ev.pattern, 1.0) if ev else None
        if dn is None:
            continue
        ct = cuts(dn)
        gmax = ct["gmax"]
        floor = gmax - FLOOR_DB
        c = cols[b.name]
        ph = np.radians(ct["phi"])
        # azimuth cut
        ax = fig.add_subplot(n, 2, 2 * i + 1, projection="polar")
        ax.set_theta_zero_location("N")
        ax.set_theta_direction(-1)
        r = np.clip(ct["az"] - floor, 0, FLOOR_DB)
        ax.fill(ph, r, color=c, alpha=0.18, lw=0)
        ax.plot(ph, r, color=c, lw=2.0)
        _style_polar(ax)
        ax.set_title("%s  %s   (%s %.0f°)" % (b.name, _t(lang, "rep.azimut"), _t(lang, "plt.elev"),
                                              90.0 - ct["th0"]), fontsize=9)
        # vertical plane through the peak
        ax2 = fig.add_subplot(n, 2, 2 * i + 2, projection="polar")
        ax2.set_theta_zero_location("E")
        ax2.set_theta_direction(1)
        th = ct["theta"]
        e = np.radians(90.0 - th)
        rf = np.clip(ct["el_f"] - floor, 0, FLOOR_DB)
        rr = np.clip(ct["el_r"] - floor, 0, FLOOR_DB)
        ang = np.concatenate([e, np.pi - e[::-1]])
        rad = np.concatenate([rf, rr[::-1]])
        ax2.fill(ang, rad, color=c, alpha=0.18, lw=0)
        ax2.plot(ang, rad, color=c, lw=2.0)
        _style_polar(ax2)
        if ground:
            ax2.set_thetamin(0)
            ax2.set_thetamax(180)
        ax2.tick_params(axis="y", labelsize=6)
        ax2.set_rlabel_position(95 if ground else 100)
        ax2.set_title("%s  %s   (%.1f dBi)" % (b.name, _t(lang, "rep.elevacion"), gmax), fontsize=9)
    fig.tight_layout()
    return _save(fig, path, 130)


# ---------------------------------------------------------------------------
# 3-D pattern
# ---------------------------------------------------------------------------


def draw_pattern3d(ax, dense, ground: bool, lang: str = "es", title: str = "",
                   cmap: str = "turbo", step: int = 3):
    """Draw the gain surface on a 3-D axes (shared by the PDF and the GUI) and return the
    colour-bar mappable."""
    th = np.radians(dense["theta"][::step])
    ph = np.radians(dense["phi"][::step])
    G = dense["gain"][::step, ::step]
    gmax = float(dense["gain"].max())
    floor = gmax - FLOOR_DB
    rad = 10.0 ** ((np.maximum(G, floor) - gmax) / 20.0)      # field amplitude (linear)
    T, P = np.meshgrid(th, ph, indexing="ij")
    X = rad * np.sin(T) * np.cos(P)
    Y = rad * np.sin(T) * np.sin(P)
    Z = rad * np.cos(T)
    norm = Normalize(vmin=gmax - 30.0, vmax=gmax)
    fc = plt.get_cmap(cmap)(norm(G))
    ax.plot_surface(X, Y, Z, facecolors=fc, rstride=1, cstride=1, linewidth=0, antialiased=True,
                    shade=False, alpha=0.96)
    # ground disc and antenna footprint
    a = np.linspace(0, 2 * np.pi, 120)
    ax.plot(1.05 * np.cos(a), 1.05 * np.sin(a), 0 * a, color="#9aa6b2", lw=0.8)
    for k in (0.5, 0.25):
        ax.plot(k * np.cos(a), k * np.sin(a), 0 * a, color="#d5dce3", lw=0.6)
    for ang in SPREADER_ANGLES:
        # antenna +X (front) is azimuth 0; spreaders are drawn at their true angles
        ax.plot([0, 0.12 * math.cos(math.radians(ang))], [0, 0.12 * math.sin(math.radians(ang))],
                [0, 0], color=INK, lw=1.4)
    ax.plot([1.05, 1.3], [0, 0], [0, 0], color="#d62728", lw=1.6)
    ax.text(1.38, 0, 0, _t(lang, "plt.front"), color="#d62728", fontsize=8, ha="center")
    ax.set_xlim(-1.0, 1.0)
    ax.set_ylim(-1.0, 1.0)
    ax.set_zlim(0 if ground else -1.0, 1.0)
    ax.set_box_aspect((1, 1, 0.5 if ground else 1), zoom=1.35)
    ax.set_axis_off()
    ax.view_init(elev=24, azim=-52)
    if title:
        ax.set_title(title, fontsize=10, fontweight="bold")
    m = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    m.set_array([])
    return m


@plot_locked
def fig_pattern3d(design: Design, result, path: str, lang: str = "es",
                  bands: Optional[list] = None) -> str:
    bands = bands or design.active_bands()
    ground = design.settings.ground == "real"
    n = len(bands)
    ncol = 1 if n == 1 else 2
    nrow = int(math.ceil(n / ncol))
    fig = plt.figure(figsize=(7.6, 3.6 * nrow if ncol == 2 else 6.2))
    mappable = None
    for i, b in enumerate(bands):
        ev = result.evals.get(b.name)
        dn = dense_pattern(ev.pattern, 1.0) if ev else None
        if dn is None:
            continue
        ax = fig.add_subplot(nrow, ncol, i + 1, projection="3d")
        mappable = draw_pattern3d(ax, dn, ground, lang,
                                  "%s   %.1f dBi   F/B %.1f dB" % (b.name, ev.gain_dbi, ev.fb_db))
        cb = fig.colorbar(mappable, ax=ax, shrink=0.55, pad=0.1, aspect=18)
        cb.set_label("dBi", fontsize=8)
        cb.ax.tick_params(labelsize=7)
    fig.tight_layout()
    return _save(fig, path, 130)
