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
hexbeam_plans.py - Construction drawing set of the Hexbeam Studio toolkit.

Draws the sheets of a construction plan set, laid out the way published hexbeam plans
and kit manuals present the build: a general assembly with a parts key, the build
sequence, the hub, the centre post with the feed bus, the marks on the spreaders, the
support cords and bow, the frame layout with its squaring checks, one wire plan per
band and the tip-spacer / wire-end details.

Every number on a sheet is computed from the same ``Design`` and ``Build`` that are
simulated and cut (nothing is typed in): leg lengths, cut lengths, marks along the
spreaders, heights of the feed levels, cord and spacer lengths.  All dimensions are in
millimetres.  Each view is drawn at one true scale; the scale differs between sheets.

Conventions of the views (the same as the rest of the toolkit):

    plan view   : front (+X) up the page, left (+Y) on the left, hub at the origin
    front view  : seen from the front (+X) looking at the antenna, +Y on the right
    spreaders   : S1..S6 at azimuth +30, +90, +150, -150, -90, -30 degrees
    points      : A tip / B apex / C feed of the driven element,
                  D tip / E knee / F centre / E' knee / D' tip of the reflector
                  (primed letters belong to the mirror half, y < 0)
"""

from __future__ import annotations

import functools
import io
import math
import os
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import ft2font as _ft2font  # noqa: E402
from matplotlib.font_manager import FontProperties, findfont  # noqa: E402
from matplotlib.ft2font import FT2Font  # noqa: E402
from matplotlib.patches import Arc, Circle, Rectangle  # noqa: E402
from PIL import Image  # noqa: E402

from hexbeam_build import BandBuild, Build  # noqa: E402
from hexbeam_core import SPREADER_ANGLES, Design, bow_arc, bow_z, driver_halves, reflector_path  # noqa: E402
from hexbeam_plots import INK, MUTED, PAPER, band_colors, plot_locked  # noqa: E402
from i18n import tr  # noqa: E402

# Text is measured without hinting so widths do not depend on the output resolution.
_NO_HINTING = getattr(getattr(_ft2font, "LoadFlags", None), "NO_HINTING", None)
if _NO_HINTING is None:
    _NO_HINTING = _ft2font.LOAD_NO_HINTING

_MEDIAN_CUT = getattr(getattr(Image, "Quantize", Image), "MEDIANCUT")
_NO_DITHER = getattr(getattr(Image, "Dither", Image), "NONE")

SW, SH = 7.4, 10.46          # sheet size in inches (A4 proportions)
EDGE = 0.18                  # inset of the sheet border
PAD = 0.34                   # inset of the content
TBH = 0.62                   # height of the title block
TOP = SH - 1.04              # top of the drawing area (below the header)
BOT = EDGE + TBH + 0.14      # bottom of the drawing area (above the title block)
DPI = 200

DIM = "#17607f"              # dimension lines and figures
CORD = "#c58a2b"             # ropes and cords
SPR = "#34414f"              # spreader tubes
SPR_IN = "#8fa3b7"           # spreader tube core (drawn over the outline)
POST = "#aab6c2"
SOFT = "#eef3f6"             # light panel background
RULE = "#c5ced8"


# ---------------------------------------------------------------------------
# Small helpers
# ---------------------------------------------------------------------------


def mm(x: float) -> str:
    """A length in metres as whole millimetres (no thousands separator: it reads the same in every language)."""
    return "%d" % int(round(1000.0 * x))


def smm(x: float) -> str:
    """A signed length in metres as whole millimetres (zero without a sign)."""
    v = int(round(1000.0 * x))
    return "%+d" % v if v else "0"


def uv(x: float, y: float) -> Tuple[float, float]:
    """Plan view coordinates: front (+X) up the page, left (+Y) on the left."""
    return -y, x


@functools.lru_cache(maxsize=4)
def _face(bold: bool) -> FT2Font:
    """Font face used for measuring text in the sheet font."""
    return FT2Font(findfont(FontProperties(family="DejaVu Sans", weight="bold" if bold else "normal")))


@functools.lru_cache(maxsize=8192)
def _tw(text: str, fs: float, bold: bool = False) -> float:
    """Width in inches of ``text`` set at ``fs`` points in the sheet font."""
    if not text:
        return 0.0
    face = _face(bold)
    face.set_size(fs, 72)
    face.set_text(text, 0.0, flags=_NO_HINTING)
    return face.get_width_height()[0] / 64.0 / 72.0


def wrap(text: str, width_in: float, fs: float, bold: bool = False) -> List[str]:
    """Greedy word wrap of ``text`` to ``width_in`` inches, honouring explicit newlines."""
    out: List[str] = []
    for para in text.split("\n"):
        line = ""
        for word in para.split(" "):
            cand = word if not line else line + " " + word
            if line and _tw(cand, fs, bold) > width_in:
                out.append(line)
                line = word
            else:
                line = cand
        out.append(line)
    return out


@dataclass
class Ctx:
    """Everything the sheets need, computed once from the design and the build."""
    design: Design
    build: Build
    lang: str
    cols: Dict[str, str]
    total: int = 0                       # number of sheets of the set
    first_band_sheet: int = 0            # sheet number of the first band plan

    @property
    def st(self):
        return self.design.settings

    def T(self, key: str) -> str:
        return tr(self.lang, key)

    @property
    def R(self) -> float:
        return self.build.r_out

    def mark(self, r: float) -> float:
        """Distance along a spreader from the inner end of the tube to horizontal radius ``r``."""
        st = self.st
        return st.root_insert_m + bow_arc(r, st.bow_c) - bow_arc(st.hub_offset_m, st.bow_c)

    def z_bow(self, r: float) -> float:
        return bow_z(r, self.st.bow_c)

    @property
    def rc(self) -> float:
        """Horizontal radius at which the support cord is tied to the spreader."""
        return self.st.cord_frac * self.R

    @property
    def cord_len(self) -> float:
        return next(it.length for it in self.build.items if it.kind == "cord")

    @property
    def perimeter_len(self) -> float:
        return next(it.length for it in self.build.items if it.kind == "perimeter")


# ---------------------------------------------------------------------------
# Sheet (page, border, header, title block, tables)
# ---------------------------------------------------------------------------


class Sheet:
    """One drawing sheet: a figure in inches with a border, a header and a title block.
    Views are added with ``view`` (a data axes of true scale); free text and tables are
    placed in sheet inches with ``text``, ``paragraph`` and ``table``."""

    def __init__(self, ctx: Ctx, num: int, title: str, subtitle: str = "") -> None:
        self.ctx = ctx
        self.num = num
        self.title = title
        self.fig = plt.figure(figsize=(SW, SH), facecolor=PAPER)
        bg = self.bg = self.fig.add_axes([0, 0, 1, 1])
        bg.set_xlim(0, SW)
        bg.set_ylim(0, SH)
        bg.axis("off")
        bg.add_patch(Rectangle((EDGE, EDGE), SW - 2 * EDGE, SH - 2 * EDGE, fill=False, ec=INK, lw=1.1))
        tfs = 14.0
        while tfs > 10.0 and _tw(title, tfs, True) > SW - 2 * PAD:
            tfs -= 0.4
        bg.text(PAD, SH - 0.40, title, fontsize=tfs, fontweight="bold", color=INK, va="top")
        if subtitle:
            fs = 7.3
            while fs > 6.0 and len(wrap(subtitle, SW - 2 * PAD, fs)) > 2:
                fs -= 0.2
            self.paragraph(PAD, SH - 0.70, SW - 2 * PAD, subtitle, fs=fs, color=MUTED, ls=1.25)
        bg.plot([PAD, SW - PAD], [SH - 1.0, SH - 1.0], color=INK, lw=0.7)
        self._title_block(title)

    def _title_block(self, title: str) -> None:
        ctx = self.ctx
        bg = self.bg
        x0, y0, w, h = PAD, EDGE + 0.12, SW - 2 * PAD, TBH
        bg.add_patch(Rectangle((x0, y0), w, h, fill=False, ec=INK, lw=0.8))
        cells = [2.35, 2.55, 0.95, w - 2.35 - 2.55 - 0.95]
        x = x0
        for k, cw in enumerate(cells):
            if k:
                bg.plot([x, x], [y0, y0 + h], color=INK, lw=0.6)
            x += cw
        bands = ", ".join(b.name for b in ctx.build.bands)
        cx = x0 + 0.08
        bg.text(cx, y0 + h - 0.08, "HEXBEAM STUDIO", fontsize=7.6, fontweight="bold", color=INK, va="top")
        bg.text(cx, y0 + h - 0.26, bands, fontsize=7.0, color=MUTED, va="top")
        bg.text(cx, y0 + h - 0.42, "%s: %s" % (ctx.T("plan.tb_ref"), ctx.T("plan.tb_ref_value")),
                fontsize=5.6, color=MUTED, va="top")
        cx = x0 + cells[0] + 0.08
        bg.text(cx, y0 + h - 0.08, ctx.T("plan.tb_title"), fontsize=5.8, color=MUTED, va="top")
        lines = wrap(title, cells[1] - 0.16, 8.2, True)[:2]
        bg.text(cx, y0 + h - 0.22, "\n".join(lines), fontsize=8.2, fontweight="bold", color=INK, va="top",
                linespacing=1.15)
        cx = x0 + cells[0] + cells[1] + 0.08
        bg.text(cx, y0 + h - 0.08, ctx.T("plan.tb_sheet"), fontsize=5.8, color=MUTED, va="top")
        bg.text(cx, y0 + h - 0.22, "%d / %d" % (self.num, ctx.total), fontsize=12, fontweight="bold",
                color=INK, va="top")
        cx = x0 + cells[0] + cells[1] + cells[2] + 0.08
        bg.text(cx, y0 + h - 0.08, ctx.T("plan.tb_units"), fontsize=5.8, color=MUTED, va="top")
        bg.text(cx, y0 + h - 0.22, "mm", fontsize=12, fontweight="bold", color=INK, va="top")

    # ---------------------------------------------------------------- text
    def text(self, x: float, y: float, s: str, fs: float = 7.2, color: str = INK, bold: bool = False,
             ha: str = "left", va: str = "top", **kw):
        return self.bg.text(x, y, s, fontsize=fs, color=color, ha=ha, va=va,
                            fontweight="bold" if bold else "normal", **kw)

    def paragraph(self, x: float, y: float, width: float, s: str, fs: float = 7.2, color: str = INK,
                  bold: bool = False, ls: float = 1.3) -> float:
        """Wrapped paragraph with its top-left corner at (x, y); returns the y below it."""
        lines = wrap(s, width, fs, bold)
        self.bg.text(x, y, "\n".join(lines), fontsize=fs, color=color, va="top", ha="left", linespacing=ls,
                     fontweight="bold" if bold else "normal")
        return y - len(lines) * fs * ls / 72.0 - 0.03

    def bullets(self, x: float, y: float, width: float, items: Sequence[str], fs: float = 7.0,
                color: str = INK, gap: float = 0.035) -> float:
        for it in items:
            lines = wrap(it, width - 0.14, fs)
            self.bg.text(x, y, "•", fontsize=fs, color=DIM, va="top")
            self.bg.text(x + 0.14, y, "\n".join(lines), fontsize=fs, color=color, va="top", linespacing=1.28)
            y -= len(lines) * fs * 1.28 / 72.0 + gap
        return y

    def heading(self, x: float, y: float, s: str, width: float = 0.0) -> float:
        """Section heading with a rule under it; shrunk to fit ``width`` and wrapped onto a second line
        when it still does not fit.  Returns the y where the content below starts."""
        fs = 8.6
        while width and fs > 6.6 and _tw(s, fs, True) > width:
            fs -= 0.2
        lines = [s]
        if width and _tw(s, fs, True) > width:
            fs = 7.4
            lines = wrap(s, width, fs, True)
        for k, ln in enumerate(lines):
            self.bg.text(x, y - 0.14 * k, ln, fontsize=fs, fontweight="bold", color=DIM, va="top")
        drop = 0.14 * (len(lines) - 1)
        if width:
            self.bg.plot([x, x + width], [y - 0.17 - drop, y - 0.17 - drop], color=RULE, lw=0.7)
        return y - 0.23 - drop

    def panel(self, x0: float, y0: float, x1: float, y1: float, fc: str = SOFT, ec: str = RULE) -> None:
        self.bg.add_patch(Rectangle((x0, y0), x1 - x0, y1 - y0, fc=fc, ec=ec, lw=0.7, zorder=0))

    def table(self, x: float, y: float, widths: Sequence[float], rows: Sequence[Sequence[str]],
              fs: float = 6.5, row_h: float = 0.158, align: Optional[Sequence[str]] = None,
              bold_rows: Sequence[int] = (), hdr: bool = True, swatches: Optional[Dict[int, str]] = None) -> float:
        """Draw a ruled table with its top-left corner at (x, y); returns the y of its bottom edge.
        Cell text is shrunk (down to 5 pt) when it does not fit; a header cell that still does not fit
        is wrapped onto several lines and the header row grows to hold them.  ``swatches`` maps a row
        index to a colour drawn as a small bar at the left edge of the row."""
        bg = self.bg
        align = list(align) if align else ["l"] * len(widths)
        tw = sum(widths)
        heights = [row_h] * len(rows)
        head: List[Tuple[float, List[str]]] = []
        if hdr and rows:
            lines_max = 1
            for c, cell in enumerate(rows[0]):
                f = fs
                while f > 5.6 and _tw(cell, f, True) > widths[c] - 0.07:
                    f -= 0.2
                lines = [cell] if _tw(cell, f, True) <= widths[c] - 0.07 else wrap(cell, widths[c] - 0.07, f, True)
                head.append((f, lines))
                lines_max = max(lines_max, len(lines))
            heights[0] = max(row_h, 0.06 + lines_max * 1.2 * fs / 72.0)
        tops = [y]
        for h in heights:
            tops.append(tops[-1] - h)
        for r, row in enumerate(rows):
            top, rh = tops[r], heights[r]
            if hdr and r == 0:
                bg.add_patch(Rectangle((x, top - rh), tw, rh, fc="#dfe9ee", ec="none", zorder=0.5))
            elif r % 2 == 0:
                bg.add_patch(Rectangle((x, top - rh), tw, rh, fc="#f4f7f9", ec="none", zorder=0.5))
            if swatches and r in swatches:
                bg.add_patch(Rectangle((x, top - rh), 0.05, rh, fc=swatches[r], ec="none", zorder=0.8))
            cx = x
            for c, cell in enumerate(row):
                bold = (hdr and r == 0) or r in bold_rows
                if hdr and r == 0:
                    f, lines = head[c]
                    cell = "\n".join(lines)
                else:
                    f = fs
                    while f > 5.0 and _tw(cell, f, bold) > widths[c] - 0.07:
                        f -= 0.2
                kw = dict(fontsize=f, color=INK, va="center", fontweight="bold" if bold else "normal",
                          linespacing=1.1)
                if align[c] == "r":
                    bg.text(cx + widths[c] - 0.04, top - rh / 2, cell, ha="right", multialignment="right", **kw)
                elif align[c] == "c":
                    bg.text(cx + widths[c] / 2, top - rh / 2, cell, ha="center", multialignment="center", **kw)
                else:
                    bg.text(cx + 0.04 + (0.05 if swatches and c == 0 and r in swatches else 0), top - rh / 2,
                            cell, ha="left", multialignment="left", **kw)
                cx += widths[c]
        bottom = tops[-1]
        for t in tops:
            bg.plot([x, x + tw], [t] * 2, color=RULE, lw=0.5, zorder=0.9)
        cx = x
        for c in range(len(widths) + 1):
            bg.plot([cx, cx], [y, bottom], color=RULE, lw=0.5, zorder=0.9)
            if c < len(widths):
                cx += widths[c]
        return bottom

    # ---------------------------------------------------------------- views
    def view(self, rect: Tuple[float, float, float, float], ext: Tuple[float, float, float, float],
             valign: str = "center", halign: str = "center"):
        """A data axes of true scale (the same inches per unit in x and y) that fits ``ext``
        (xmin, xmax, ymin, ymax) into ``rect`` (x0, y0, x1, y1 in sheet inches).
        Returns (axes, inches per data unit)."""
        x0, y0, x1, y1 = rect
        xmin, xmax, ymin, ymax = ext
        w, h = x1 - x0, y1 - y0
        s = min(w / (xmax - xmin), h / (ymax - ymin))
        aw, ah = s * (xmax - xmin), s * (ymax - ymin)
        ax0 = x0 + {"left": 0.0, "center": (w - aw) / 2, "right": w - aw}[halign]
        ay0 = y0 + {"bottom": 0.0, "center": (h - ah) / 2, "top": h - ah}[valign]
        ax = self.fig.add_axes([ax0 / SW, ay0 / SH, aw / SW, ah / SH])
        ax.set_xlim(xmin, xmax)
        ax.set_ylim(ymin, ymax)
        ax.axis("off")
        return ax, s

    def save(self, path: str) -> str:
        """Write the sheet as a PNG with a 256-colour palette (flat colours: a third of the size)."""
        buf = io.BytesIO()
        self.fig.savefig(buf, format="png", dpi=DPI)
        plt.close(self.fig)
        buf.seek(0)
        with Image.open(buf) as im:
            im.convert("RGB").quantize(256, method=_MEDIAN_CUT, dither=_NO_DITHER).save(
                path, format="PNG", optimize=True)
        return path


# ---------------------------------------------------------------------------
# Drawing primitives on a view axes (``s`` is the inches per data unit of the view)
# ---------------------------------------------------------------------------


def dim(ax, s: float, p0: Sequence[float], p1: Sequence[float], text: str, off: float = 0.22,
        fs: float = 6.6, color: str = DIM, ext: bool = True, inline: bool = True) -> None:
    """Aligned dimension between p0 and p1 with arrowheads at both ends.  The dimension line is
    ``off`` inches away from the measured points (positive: to the left of p0 -> p1), joined to
    them by extension lines.  The text sits on the line (``inline``) or just above it."""
    a = np.array(p0[:2], float)
    b = np.array(p1[:2], float)
    d = b - a
    ln = float(np.hypot(*d))
    if ln < 1e-9:
        return
    u = d / ln
    n = np.array([-u[1], u[0]])
    o = n * (off / s)
    pa, pb = a + o, b + o
    if ext:
        sg = 1.0 if off >= 0 else -1.0
        g = n * (0.035 * sg / s)
        e = n * (0.045 * sg / s)
        ax.plot([a[0] + g[0], pa[0] + e[0]], [a[1] + g[1], pa[1] + e[1]], color=color, lw=0.5, clip_on=False)
        ax.plot([b[0] + g[0], pb[0] + e[0]], [b[1] + g[1], pb[1] + e[1]], color=color, lw=0.5, clip_on=False)
    ax.annotate("", xy=pb, xytext=pa, annotation_clip=False,
                arrowprops=dict(arrowstyle="<|-|>", color=color, lw=0.7, shrinkA=0, shrinkB=0, mutation_scale=5.5))
    ang = math.degrees(math.atan2(u[1], u[0]))
    if ang > 90 or ang <= -90:
        ang += 180.0
    mid = 0.5 * (pa + pb)
    if not text:
        return
    fits = _tw(text, fs) < ln * s - 0.12
    if inline and fits:
        ax.text(mid[0], mid[1], text, rotation=ang, rotation_mode="anchor", ha="center", va="center",
                fontsize=fs, color=color, bbox=dict(boxstyle="square,pad=0.10", fc=PAPER, ec="none"))
    else:
        t = n * (0.075 / s) * (1.0 if off >= 0 else -1.0)
        ax.text(mid[0] + t[0], mid[1] + t[1], text, rotation=ang, rotation_mode="anchor", ha="center",
                va="center", fontsize=fs, color=color,
                bbox=dict(boxstyle="square,pad=0.08", fc=PAPER, ec="none", alpha=0.85))


def balloon(ax, target: Sequence[float], at: Sequence[float], n: int, color: str = INK, fs: float = 6.4) -> None:
    """Numbered balloon at ``at`` with a leader to ``target`` (both in data units)."""
    ax.annotate(str(n), xy=target, xytext=at, ha="center", va="center", fontsize=fs, fontweight="bold",
                color="white", annotation_clip=False, zorder=20,
                bbox=dict(boxstyle="circle,pad=0.22", fc=color, ec="none"),
                arrowprops=dict(arrowstyle="-", color=color, lw=0.6, shrinkA=0, shrinkB=0))


def tag(ax, xy: Sequence[float], s: str, color: str = INK, fs: float = 6.4, ha: str = "center",
        va: str = "center", bold: bool = False, bg: bool = True, **kw):
    return ax.text(xy[0], xy[1], s, fontsize=fs, color=color, ha=ha, va=va,
                   fontweight="bold" if bold else "normal", zorder=15,
                   bbox=dict(boxstyle="square,pad=0.12", fc=PAPER, ec="none", alpha=0.9) if bg else None, **kw)


def dot(ax, xy: Sequence[float], color: str = INK, size: float = 3.4, fill: bool = True, z: float = 12) -> None:
    ax.plot([xy[0]], [xy[1]], "o", ms=size, mfc=color if fill else PAPER, mec=color, mew=0.9, zorder=z,
            clip_on=False)


def scale_bar(ax, s: float, x: float, y: float, length_m: float = 1.0, color: str = INK, fs: float = 6.2) -> None:
    """Horizontal scale bar of ``length_m`` metres starting at (x, y)."""
    ax.plot([x, x + length_m], [y, y], color=color, lw=1.4, solid_capstyle="butt", clip_on=False)
    for xx in (x, x + length_m):
        ax.plot([xx, xx], [y - 0.03 / s, y + 0.03 / s], color=color, lw=0.8, clip_on=False)
    ax.text(x + length_m / 2, y - 0.07 / s, "%d mm" % int(round(1000 * length_m)), ha="center", va="top",
            fontsize=fs, color=color)


def spreader_line(ax, pts: np.ndarray, width: float = 4.2) -> None:
    """A spreader tube drawn as a dark outline with a lighter core."""
    ax.plot(pts[:, 0], pts[:, 1], color=SPR, lw=width, solid_capstyle="round", zorder=4)
    ax.plot(pts[:, 0], pts[:, 1], color=SPR_IN, lw=width * 0.38, solid_capstyle="round", zorder=4.1)


def stagger(vals: Sequence[float], gap: float) -> List[float]:
    """Positions closest to ``vals`` (sorted ascending) that are at least ``gap`` apart."""
    out: List[float] = []
    for v in vals:
        out.append(v if not out or v >= out[-1] + gap else out[-1] + gap)
    return out


# ---------------------------------------------------------------------------
# Plan and front views shared by several sheets
# ---------------------------------------------------------------------------


def plan_frame(ax, ctx: Ctx, labels: bool = True, ties: bool = True, width: float = 3.4,
               lab_fs: float = 6.2, lab_out: float = 1.1) -> List[Tuple[float, float]]:
    """Plan view of the spreaders and the perimeter cords; returns the six tip points (u, v)."""
    R = ctx.R
    tips: List[Tuple[float, float]] = []
    for a in SPREADER_ANGLES:
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        tips.append(uv(R * ca, R * sa))
    if ties:
        for i in range(6):
            p, q = tips[i], tips[(i + 1) % 6]
            ax.plot([p[0], q[0]], [p[1], q[1]], color=CORD, lw=1.0, ls=(0, (3, 2)), zorder=2)
    for t in tips:
        spreader_line(ax, np.array([[0.0, 0.0], [t[0], t[1]]]), width)
    if labels:
        for i, a in enumerate(SPREADER_ANGLES):
            ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
            u, v = uv(lab_out * R * ca, lab_out * R * sa)
            tag(ax, (u, v), "S%d  %+d°" % (i + 1, int(a)), INK, lab_fs, bold=True)
    return tips


def plan_band(ax, ctx: Ctx, bb: BandBuild, lw: float = 1.5, only_color: Optional[str] = None,
              z: float = 6.0) -> None:
    """Driven halves (solid) and reflector (dashed) of one band in plan view."""
    st = ctx.st
    p = ctx.design.params[bb.name]
    c = only_color or ctx.cols[bb.name]
    plus, minus = driver_halves(p, st)
    for half in (plus, minus):
        pts = [uv(q[0], q[1]) for q in half]
        ax.plot([q[0] for q in pts], [q[1] for q in pts], color=c, lw=lw, solid_capstyle="round", zorder=z)
    rp = [uv(q[0], q[1]) for q in reflector_path(p, st)]
    ax.plot([q[0] for q in rp], [q[1] for q in rp], color=c, lw=lw, ls=(0, (4, 2)), zorder=z)


def tip_cords(ctx: Ctx, bb: BandBuild) -> List[Dict[str, object]]:
    """The four tip cords of a band (plan coordinates x, y).

    Each cord is the straight continuation of the last leg of its conductor, from the wire tip up to the
    axis of the side spreader (S2 for y > 0, S5 for y < 0).  Every entry holds the tip point ``tip``, the point
    ``tie`` where the cord meets the spreader, ``role`` (``d`` driven / ``r`` reflector), ``name`` (A*, A'*, D*,
    D'*), the ``mark`` (distance along the spreader from its inner end, as if it were straight, in metres) and
    the straight ``length`` of the cord."""
    st = ctx.st
    p = ctx.design.params[bb.name]
    plus, minus = driver_halves(p, st)
    rp = reflector_path(p, st)
    out: List[Dict[str, object]] = []
    for role, name, tips, r, mk, ln in (("d", "A", (plus[0], minus[0]), bb.tie_d_r, bb.marks_tie_d, bb.cord_d),
                                        ("r", "D", (rp[0], rp[-1]), bb.tie_r_r, bb.marks_tie_r, bb.cord_r)):
        for sg, tip in ((1, tips[0]), (-1, tips[1])):
            out.append(dict(role=role, name=name + ("*" if sg > 0 else "'*"), tip=(tip[0], tip[1]),
                            tie=(0.0, sg * r), mark=mk, length=ln))
    return out


def front_geometry(ctx: Ctx, bb: BandBuild):
    """Driven halves and reflector of a band as (horizontal = y, height) polylines of the front view."""
    st = ctx.st
    p = ctx.design.params[bb.name]
    plus, minus = driver_halves(p, st)
    rp = reflector_path(p, st)
    return ([(q[1], q[2]) for q in plus], [(q[1], q[2]) for q in minus], [(q[1], q[2]) for q in rp])


# ---------------------------------------------------------------------------
# Sheet: general assembly and parts key
# ---------------------------------------------------------------------------


def _clip_half(pts: Sequence[Tuple[float, float]]) -> List[Tuple[float, float]]:
    """The part of a (y, z) polyline with y >= 0, cut at the y = 0 plane."""
    out: List[Tuple[float, float]] = []
    for i, q in enumerate(pts):
        if q[0] >= -1e-9:
            out.append(q)
            continue
        if out:
            p = pts[i - 1]
            t = p[0] / (p[0] - q[0])
            out.append((0.0, p[1] + t * (q[1] - p[1])))
        break
    return out


def front_half(ax, s: float, ctx: Ctx, lw: float = 1.3, spreader_w: float = 3.6, wires: bool = True) -> None:
    """Front elevation of the y >= 0 half of the antenna on ``ax`` (the other half is its mirror image):
    post, hub plate, bowed spreaders S1/S3 and S2, support cords and the wires of every band.  The
    horizontal axis is y (looking at the antenna from the front), the vertical axis the height above
    the hub plane."""
    st, b, R = ctx.st, ctx.build, ctx.R
    c = st.bow_c
    top = b.post_top
    ax.plot([0, 0], [top - b.post_len, top], color=SPR, lw=5.0, solid_capstyle="butt", zorder=3)
    ax.plot([0, 0], [top - b.post_len, top], color=POST, lw=2.2, solid_capstyle="butt", zorder=3.1)
    ax.add_patch(Rectangle((0, -0.022), 0.20, 0.044, fc="#2f3b49", ec="#1d2631", lw=0.8, zorder=5))
    dot(ax, (0, top), SPR, 3.6)
    rs = np.linspace(0.0, R, 50)
    rc = ctx.rc
    for a in SPREADER_ANGLES:
        sa = math.sin(math.radians(a))
        if sa < 0:
            continue
        spreader_line(ax, np.column_stack([rs * sa, c * rs ** 2]), spreader_w)
        ax.plot([0, rc * sa], [top, c * rc ** 2], color=CORD, lw=0.8, zorder=2.5)
        dot(ax, (rc * sa, c * rc ** 2), CORD, 2.6, z=9)
    if wires:
        for bb in b.bands:
            col = ctx.cols[bb.name]
            dp, _, rf = front_geometry(ctx, bb)
            ax.plot([q[0] for q in dp], [q[1] for q in dp], color=col, lw=lw, solid_capstyle="round", zorder=6)
            rh = _clip_half(rf)
            ax.plot([q[0] for q in rh], [q[1] for q in rh], color=col, lw=lw, ls=(0, (4, 2)), zorder=6)
    for _, z in b.feed_levels:
        ax.plot([0], [z], "o", ms=2.6, mfc="white", mec=INK, mew=0.7, zorder=8)
    ax.plot([0, 0], [top + 0.10, top - b.post_len - 0.05], color=MUTED, lw=0.5, ls=(0, (8, 2, 1, 2)), zorder=1)


def _sheet_assembly(ctx: Ctx, num: int) -> Sheet:
    T = ctx.T
    b, st, R = ctx.build, ctx.st, ctx.R
    sh = Sheet(ctx, num, T("plan.s1_title"), T("plan.s1_sub"))
    nb = len(b.bands)

    # ---- plan view -----------------------------------------------------------
    h_plan = 3.75
    rect = (PAD, TOP - h_plan, SW - PAD, TOP)
    ax, s = sh.view(rect, (-1.62 * R, 1.62 * R, -1.04 * R, 1.04 * R))
    ax.add_patch(Circle((0, 0), b.turn_radius, fill=False, ec=MUTED, lw=0.7, ls=(0, (6, 2, 1, 2)), zorder=1))
    tips = plan_frame(ax, ctx, labels=True)
    for bb in b.bands:
        plan_band(ax, ctx, bb)
        p = ctx.design.params[bb.name]
        plus, minus = driver_halves(p, st)
        rp = reflector_path(p, st)
        for tc in tip_cords(ctx, bb):
            a_, t_ = uv(*tc["tip"]), uv(*tc["tie"])
            ax.plot([a_[0], t_[0]], [a_[1], t_[1]], color=CORD, lw=0.9, zorder=5)
    ax.add_patch(Circle((0, 0), 0.10 * R, fc="#2f3b49", ec="#1d2631", lw=0.8, zorder=7))
    ax.annotate("", xy=(0, 0.93 * R * 0.97), xytext=(0, 0.32 * R), annotation_clip=False,
                arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.9, mutation_scale=7))
    tag(ax, (0.09 * R, 0.62 * R), T("plan.front"), INK, 6.6, bold=True, rotation=90)
    ang = math.radians(-24)
    ax.annotate("%s %s" % (T("plan.turn_r"), mm(b.turn_radius)),
                xy=(b.turn_radius * math.cos(ang), b.turn_radius * math.sin(ang)),
                xytext=(1.20 * R, -0.50 * R), fontsize=6.6, color=MUTED, ha="left", va="center",
                annotation_clip=False, arrowprops=dict(arrowstyle="-", color=MUTED, lw=0.6))
    ca, sa = math.cos(math.radians(-30)), math.sin(math.radians(-30))
    dim(ax, s, (0, 0), uv(R * ca, R * sa), "R %s" % mm(R), off=-0.20)
    bw = b.bands[0]
    pw = ctx.design.params[bw.name]
    plus, _ = driver_halves(pw, st)
    rp = reflector_path(pw, st)
    mid = lambda p, q: (0.5 * (p[0] + q[0]), 0.5 * (p[1] + q[1]))  # noqa: E731
    balloon(ax, (0, 0), (-0.28 * R, -0.10 * R), 1)
    t_ = tips[1]
    balloon(ax, (0.62 * t_[0], 0.62 * t_[1]), (0.62 * t_[0], 0.62 * t_[1] + 0.30 * R), 3)
    m_ = mid(tips[3], tips[4])
    balloon(ax, m_, (m_[0], m_[1] - 0.17 * R), 5)
    a_, bq = uv(plus[0][0], plus[0][1]), uv(plus[1][0], plus[1][1])
    m_ = mid(a_, bq)
    balloon(ax, m_, (m_[0] - 0.22 * R, m_[1] + 0.12 * R), 6)
    rr_ = [uv(q[0], q[1]) for q in rp]
    m_ = mid(rr_[1], rr_[2])
    balloon(ax, m_, (m_[0], m_[1] - 0.2 * R), 7)
    tc0 = tip_cords(ctx, bw)[0]
    m_ = mid(uv(*tc0["tip"]), uv(*tc0["tie"]))
    balloon(ax, m_, (m_[0] - 0.20 * R, m_[1] - 0.18 * R), 8)
    scale_bar(ax, s, -1.56 * R, -1.0 * R, 1.0)

    # ---- front elevation (half) ---------------------------------------------------
    y_el = TOP - h_plan - 0.08
    h_el = 2.28
    rect = (PAD, y_el - h_el, SW - PAD, y_el)
    zlo = b.post_top - b.post_len - 0.50
    zhi = max(b.post_top, ctx.z_bow(R)) + 0.30
    ax, s = sh.view(rect, (-0.30 * R, 1.10 * R, zlo, zhi))
    front_half(ax, s, ctx)
    sh.text(PAD + 0.02, y_el - 0.02, T("plan.front_view"), 7.4, DIM, bold=True)
    sh.text(SW - PAD - 0.02, y_el - 0.02, T("plan.half_note"), 6.4, MUTED, ha="right")
    z_post0 = b.post_top - b.post_len
    dim(ax, s, (0, z_post0), (0, b.post_top), "%s %s" % (T("plan.post"), mm(b.post_len)), off=0.30)
    dim(ax, s, (R, 0), (R, ctx.z_bow(R)), mm(ctx.z_bow(R)), off=-0.16)
    dim(ax, s, (0, z_post0 - 0.03), (R, z_post0 - 0.03), "R %s" % mm(R), off=-0.20)
    zl0 = b.feed_levels[0][1]
    balloon(ax, (0, zl0), (-0.12 * R, zl0 - 0.20), 9)
    balloon(ax, (0, z_post0 + 0.06), (0.10 * R, z_post0 - 0.25), 10)
    balloon(ax, (0, 0.85 * b.post_top), (0.07 * R, b.post_top + 0.16), 2)
    sa2 = math.sin(math.radians(SPREADER_ANGLES[1]))
    balloon(ax, (0.80 * R * sa2, ctx.z_bow(0.80 * R)), (0.80 * R * sa2 + 0.03 * R, ctx.z_bow(0.80 * R) - 0.26), 3)
    rc = ctx.rc
    balloon(ax, (0.5 * rc * sa2, 0.5 * (b.post_top + ctx.z_bow(rc))),
            (0.5 * rc * sa2 + 0.04 * R, 0.5 * (b.post_top + ctx.z_bow(rc)) + 0.20), 4)
    for k in (0, 1):
        sk = math.sin(math.radians(SPREADER_ANGLES[k]))
        tag(ax, (R * sk, ctx.z_bow(R) + 0.10), "S1/S3" if k == 0 else "S2", INK, 6.2, bold=True)
    scale_bar(ax, s, 0.45 * R, zlo + 0.02, 1.0)

    # ---- parts key -------------------------------------------------------------
    y0 = y_el - h_el - 0.06
    y0 = sh.heading(PAD, y0, T("plan.key_title"), SW - 2 * PAD)
    jl = [mm(j.cut) for j in b.jumpers]
    fb = ctx.first_band_sheet
    bands_sheets = "%d-%d" % (fb, fb + nb - 1) if nb > 1 else str(fb)
    rows = [[T("plan.k_no"), T("plan.k_part"), T("plan.k_qty"), T("plan.k_size"), T("plan.k_sheet")]]
    rows.append(["1", T("plan.p_hub"), "1", T("plan.p_hub_sz") % mm(st.hub_offset_m), "3"])
    rows.append(["2", T("plan.p_post"), "1", mm(b.post_len), "4"])
    rows.append(["3", T("plan.p_spreader"), "6", mm(b.spreader_len), "5"])
    rows.append(["4", T("plan.p_cord"), "6", mm(ctx.cord_len), "6"])
    rows.append(["5", T("plan.p_perimeter"), "6", mm(ctx.perimeter_len), "7"])
    rows.append(["6", T("plan.p_driven"), str(2 * nb), T("plan.see_bands"), bands_sheets])
    rows.append(["7", T("plan.p_refl"), str(nb), T("plan.see_bands"), bands_sheets])
    rows.append(["8", T("plan.p_spacer"), str(4 * nb), T("plan.see_details"), str(ctx.total)])
    rows.append(["9", T("plan.p_bus"), str(2 * len(b.jumpers)), ", ".join(jl) if jl else "-", "4"])
    rows.append(["10", T("plan.p_coax"), "1", T("plan.p_coax_sz"), "4"])
    nguides = next((h[1] for h in b.hardware if h[0] == T("bld.hw_guides")), 0)
    rows.append(["11", T("plan.p_guides"), str(nguides), T("plan.p_guides_sz"), "5"])
    sh.table(PAD, y0, [0.35, 3.35, 0.45, 2.0, 0.57], rows, fs=6.7, row_h=0.158,
             align=["c", "l", "c", "l", "c"])
    return sh


# ---------------------------------------------------------------------------
# Sheet: centre post and feed bus
# ---------------------------------------------------------------------------


def _coil(ax, x: float, y0: float, y1: float, w: float = 0.16, turns: int = 7, color: str = INK) -> None:
    """Schematic coil (the common-mode choke) drawn along a vertical coax between y0 and y1."""
    ys = np.linspace(y0, y1, turns * 8 + 1)
    xs = x + 0.5 * w * np.sin(np.linspace(0, 2 * math.pi * turns, turns * 8 + 1))
    ax.plot(xs, ys, color=color, lw=1.0, zorder=6)


def _sheet_post(ctx: Ctx, num: int) -> Sheet:
    T = ctx.T
    b, st = ctx.build, ctx.st
    sh = Sheet(ctx, num, T("plan.s4_title"), T("plan.s4_sub"))
    levels = b.feed_levels                                   # lowest first
    z_post0 = b.post_top - b.post_len
    z_lo = z_post0 - 0.40
    z_hi = b.post_top + 0.07
    x0, x1 = PAD, PAD + 3.55
    y_bot, y_top = BOT + 0.10, TOP - 0.40
    # paper-space view: data units are inches
    ax, _ = sh.view((x0, y_bot, x1, y_top), (0, x1 - x0, 0, y_top - y_bot), valign="top", halign="left")
    H = y_top - y_bot
    sz = H / (z_hi - z_lo)                                   # inches per metre (heights are true)
    Y = lambda z: (z - z_lo) * sz  # noqa: E731
    xc = 2.05                                                # post axis
    pw = 0.20                                                # drawn width of the post
    sh.text(x0, y_top + 0.24, T("plan.s4_front"), 7.4, DIM, bold=True)
    # post, hub plate, spreader stubs, cap
    ax.add_patch(Rectangle((xc - pw / 2, Y(z_post0)), pw, Y(b.post_top) - Y(z_post0), fc="#cfd8e0", ec=SPR, lw=1.0,
                           zorder=3))
    ax.add_patch(Rectangle((xc - 0.55, Y(0) - 0.035), 1.10, 0.07, fc="#2f3b49", ec="#1d2631", lw=0.8, zorder=5))
    for sg in (-1, 1):
        ax.plot([xc + sg * 0.55, xc + sg * 0.80], [Y(0), Y(0.02)], color=SPR, lw=3.2, solid_capstyle="round", zorder=4)
    ax.add_patch(Rectangle((xc - 0.15, Y(b.post_top)), 0.30, 0.07, fc="#46515c", ec="#1d2631", lw=0.8, zorder=5))
    for sg in (-1, 1):
        ax.plot([xc + sg * 0.12], [Y(b.post_top) + 0.035], "o", ms=3.4, mfc=PAPER, mec=CORD, mew=1.1, zorder=7)
    tag(ax, (xc, Y(b.post_top) + 0.20), T("plan.s4_cap"), CORD, 6.4, bold=True)
    tag(ax, (xc + 0.62, Y(0) - 0.14), T("plan.s4_hubplate"), INK, 6.2, ha="left", va="top")
    # centre line
    ax.plot([xc, xc], [Y(z_lo + 0.02), Y(b.post_top) + 0.32], color=MUTED, lw=0.5, ls=(0, (8, 2, 1, 2)), zorder=1)
    # feed terminals and bus jumpers
    tx = 0.20                                                # terminal offset from the axis (drawn)
    for k, (nm, z) in enumerate(levels):
        col = ctx.cols[nm]
        for sg in (-1, 1):
            ax.plot([xc + sg * pw / 2, xc + sg * tx], [Y(z)] * 2, color=INK, lw=1.1, zorder=6)
            ax.plot([xc + sg * tx], [Y(z)], "o", ms=5.2, mfc="white", mec=INK, mew=1.2, zorder=8)
            ax.plot([xc + sg * tx, xc + sg * (tx + 0.50)], [Y(z)] * 2, color=col, lw=2.0, solid_capstyle="round",
                    zorder=6)
        tag(ax, (xc - tx - 0.62, Y(z)), nm, col, 7.2, bold=True, ha="right")
        ax.plot([xc - tx - 0.60, xc - tx - 0.52], [Y(z)] * 2, color=col, lw=0.6)
    for j in b.jumpers:
        z0 = dict(levels)[j.lower]
        z1 = dict(levels)[j.upper]
        for sg in (-1, 1):
            ax.plot([xc + sg * (tx + 0.07)] * 2, [Y(z0), Y(z1)], color="#2b3642", lw=1.6, zorder=6)
    # coax and choke below the hub
    z_c = levels[0][1]
    ax.plot([xc - tx, xc - tx], [Y(z_lo), Y(z_c)], color="#555555", lw=0.9, zorder=2)
    ax.plot([xc + tx, xc + tx], [Y(z_lo), Y(z_c)], color="#555555", lw=0.9, zorder=2)
    ax.plot([xc], [Y(z_lo) - 0.02], "v", ms=6, color=INK, zorder=7, clip_on=False)
    _coil(ax, xc - tx, Y(z_lo + 0.08), Y(z_lo + 0.28), 0.12)
    _coil(ax, xc + tx, Y(z_lo + 0.08), Y(z_lo + 0.28), 0.12)
    tag(ax, (xc + tx + 0.14, Y(z_lo + 0.18)), T("plan.s4_choke"), INK, 6.2, ha="left")
    tag(ax, (xc + 0.14, Y(z_lo) + 0.05), T("plan.s4_coax"), INK, 6.2, ha="left", va="bottom")
    # post bottom
    ax.plot([xc - pw / 2 - 0.05, xc + pw / 2 + 0.05], [Y(z_post0)] * 2, color=SPR, lw=1.0, zorder=4)
    # heights: ruler on the left (above the hub plate) and dimensions on the right
    rx = 0.55
    ticks = [z_post0, 0.0] + [z for _, z in levels if abs(z) > 1e-9] + [b.post_top]
    ax.plot([rx, rx], [Y(z_post0), Y(b.post_top)], color=DIM, lw=0.7)
    for z in sorted(set(ticks)):
        ax.plot([rx - 0.05, rx + 0.05], [Y(z)] * 2, color=DIM, lw=0.8)
    lab = sorted({round(z, 6) for z in ticks})
    ly = stagger([Y(z) for z in lab], 0.135)
    for z, yl in zip(lab, ly):
        ax.plot([rx + 0.05, rx + 0.12], [Y(z), yl], color=DIM, lw=0.4)
        ax.text(rx + 0.14, yl, mm(z) if abs(z) > 1e-9 else "0", fontsize=6.6, color=DIM, va="center", ha="left")
    ax.text(rx - 0.02, Y(b.post_top) + 0.16, T("plan.s4_ruler"), fontsize=6.2, color=DIM, ha="left", va="bottom")
    # dimensions right: post length, post top above the highest feed, bus jumpers
    dxr = xc + 1.45
    dim(ax, 1.0, (dxr, Y(z_post0)), (dxr, Y(b.post_top)), "%s %s" % (T("plan.post"), mm(b.post_len)), off=0.0,
        ext=False)
    ax.plot([xc + pw / 2, dxr + 0.04], [Y(z_post0)] * 2, color=DIM, lw=0.4)
    ax.plot([xc + pw / 2 + 0.15, dxr + 0.04], [Y(b.post_top)] * 2, color=DIM, lw=0.4)
    zt = levels[-1][1]
    dim(ax, 1.0, (dxr - 0.30, Y(zt)), (dxr - 0.30, Y(b.post_top)), mm(b.post_top - zt), off=0.0, ext=False)
    ax.plot([xc + tx + 0.52, dxr - 0.26], [Y(zt)] * 2, color=DIM, lw=0.4)
    ax.plot([xc + 0.18, dxr - 0.26], [Y(b.post_top)] * 2, color=DIM, lw=0.4)
    dim(ax, 1.0, (dxr, Y(z_post0)), (dxr, Y(0)), mm(0.0 - z_post0), off=0.0, ext=False, inline=False)
    ax.plot([xc + pw / 2, dxr + 0.04], [Y(0)] * 2, color=DIM, lw=0.4)
    # jumper dimensions (between adjacent levels)
    for j in b.jumpers:
        z0 = dict(levels)[j.lower]
        z1 = dict(levels)[j.upper]
        xx = xc + tx + 0.73
        dim(ax, 1.0, (xx, Y(z0)), (xx, Y(z1)), mm(z1 - z0), off=0.0, ext=False, inline=False, fs=6.2)
        ax.plot([xc + tx + 0.52, xx + 0.03], [Y(z0)] * 2, color=DIM, lw=0.3)
        ax.plot([xc + tx + 0.52, xx + 0.03], [Y(z1)] * 2, color=DIM, lw=0.3)
    tag(ax, (xc - 0.40, Y(b.post_top) - 0.14), "−Y", MUTED, 6.2)
    tag(ax, (xc + 0.40, Y(b.post_top) - 0.14), "+Y", MUTED, 6.2)

    # ---- right column ------------------------------------------------------------
    rx0 = x1 + 0.20
    rw = SW - PAD - rx0
    y = TOP - 0.04
    y = sh.heading(rx0, y, T("plan.s4_plan"), rw)
    # enlarged plan detail of the feed point of the highest-frequency band (not to scale)
    rect = (rx0, y - 1.85, rx0 + rw, y)
    fg = st.feed_gap_m
    ax2, s2 = sh.view(rect, (-1.05, 1.05, -0.62, 1.0))
    ax2.add_patch(Circle((0, 0), 0.22, fc="#cfd8e0", ec=SPR, lw=1.0, zorder=2))
    for sg in (1, -1):                                      # +Y half on the left of the plan view
        px = -sg * 0.13
        ax2.plot([px], [0.0], "o", ms=5.2, mfc="white", mec=INK, mew=1.2, zorder=6)
        vx, vy = -sg * 0.46, 0.62                           # towards the front spreader S1 (+Y) / S6 (-Y)
        ax2.plot([px, px + vx], [0.0, vy], color=INK, lw=2.0, zorder=5, solid_capstyle="round")
        tag(ax2, (px + vx * 1.18, vy * 1.06), "S1" if sg == 1 else "S6", INK, 6.4, bold=True)
    dim(ax2, s2, (-0.13, 0.0), (0.13, 0.0), mm(fg), off=-0.30, fs=6.6, inline=False)
    ax2.annotate("", xy=(0.0, 0.80), xytext=(0.0, 0.34), annotation_clip=False,
                 arrowprops=dict(arrowstyle="-|>", color=INK, lw=0.8, mutation_scale=6))
    tag(ax2, (0.0, 0.82), T("plan.front"), INK, 6.4, bold=True, va="bottom")
    tag(ax2, (-0.45, -0.34), "+Y", MUTED, 6.2)
    tag(ax2, (0.45, -0.34), "\u2212Y", MUTED, 6.2)
    y = y - 1.85 - 0.05
    y = sh.paragraph(rx0, y, rw, T("plan.s4_plan_note"), fs=6.6, color=MUTED)
    # level table
    y -= 0.04
    y = sh.heading(rx0, y, T("plan.s4_levels"), rw)
    rows = [[T("plan.band"), T("plan.s4_h_z"), T("plan.s4_h_zb"), T("plan.s4_h_jump")]]
    sw = {}
    for k, (nm, z) in enumerate(levels):
        jin = next((j for j in b.jumpers if j.upper == nm), None)
        jtxt = "-" if jin is None else "%s → %s" % (mm(jin.length), mm(jin.cut))
        rows.append([nm, mm(z) if abs(z) > 1e-9 else "0", mm(z - z_post0), jtxt])
        sw[k + 1] = ctx.cols[nm]
    y = sh.table(rx0, y, [0.50, 0.55, 0.78, rw - 1.83], rows, fs=6.4, row_h=0.16,
                 align=["l", "r", "r", "r"], swatches=sw)
    y = sh.paragraph(rx0, y - 0.03, rw, T("plan.s4_levels_note") % (st.ins_factor, mm(st.end_allow_m)), fs=6.2,
                     color=MUTED)
    y -= 0.06
    y = sh.heading(rx0, y, T("plan.s4_build"), rw)
    items = [T("plan.s4_b1"), T("plan.s4_b2") % mm(st.feed_gap_m), T("plan.s4_b3"), T("plan.s4_b4"),
             T("plan.s4_b5") % T("bld.hw_choke_note")]
    sh.bullets(rx0, y, rw, items, fs=6.6)
    return sh


# ---------------------------------------------------------------------------
# Sheet: spreader marking chart
# ---------------------------------------------------------------------------


def _marks_of(ctx: Ctx, kind: str) -> List[Tuple[str, float, float, float, str, bool]]:
    """Marks of one spreader type as (label, mark, horizontal radius, stand-off, colour, filled)."""
    out: List[Tuple[str, float, float, float, str, bool]] = []
    for bb in ctx.build.bands:
        col = ctx.cols[bb.name]
        if kind == "front":
            out.append((bb.name, bb.marks_front, bb.ra, bb.drop_front, col, True))
        elif kind == "rear":
            out.append((bb.name, bb.marks_rear, bb.rr, bb.drop_rear, col, True))
        else:
            if abs(bb.marks_side_d - bb.marks_side_r) < 5e-4 and abs(bb.drop_side_d - bb.drop_side_r) < 5e-4:
                out.append(("%s D+R" % bb.name, bb.marks_side_d, bb.yt_d, bb.drop_side_d, col, True))
            else:
                out.append(("%s D" % bb.name, bb.marks_side_d, bb.yt_d, bb.drop_side_d, col, True))
                out.append(("%s R" % bb.name, bb.marks_side_r, bb.yt_r, bb.drop_side_r, col, False))
    return out


def _strip(ax, ctx: Ctx, kind: str, x0: float, y0: float, width: float) -> None:
    """One spreader tube drawn as a ruler (data units are inches) with the marks of ``kind``."""
    T = ctx.T
    st = ctx.st
    L = ctx.build.spreader_len
    sc = width / L                                          # inches per metre along the tube
    X = lambda m: x0 + m * sc  # noqa: E731
    th = 0.085
    ax.add_patch(Rectangle((x0, y0 - th / 2), width, th, fc=SPR_IN, ec=SPR, lw=0.9, zorder=3))
    clamp = st.root_insert_m
    ax.add_patch(Rectangle((x0, y0 - th / 2), clamp * sc, th, fc="#5d6f82", ec=SPR, lw=0.9, zorder=3.5))
    # ruler ticks every 500 mm along the bottom edge
    k = 0
    while k * 0.5 <= L + 1e-9:
        ax.plot([X(k * 0.5)] * 2, [y0 - th / 2, y0 - th / 2 - 0.045], color=MUTED, lw=0.6, zorder=2)
        ax.text(X(k * 0.5), y0 - th / 2 - 0.06, "%d" % int(round(k * 500)), fontsize=5.0, color=MUTED, ha="center",
                va="top")
        k += 1
    # post axis and spreader root
    m_axis = clamp - bow_arc(st.hub_offset_m, st.bow_c)
    ax.plot([X(m_axis)] * 2, [y0 - th / 2 - 0.17, y0 + 0.30], color=INK, lw=0.7, ls=(0, (6, 2, 1, 2)), zorder=5)
    tag(ax, (X(m_axis) + 0.04, y0 + 0.30), T("plan.s5_axis"), INK, 5.8, ha="left", va="bottom", bg=False)
    # marks
    ent = _marks_of(ctx, kind)
    rc = ctx.rc
    cord_m = ctx.mark(rc)
    pts = [(m, lab, col, fill, 0) for lab, m, _, _, col, fill in ent]
    pts.append((cord_m, T("plan.s5_cord"), CORD, True, 1))
    if kind == "side":                                      # where the tip cords meet the spreader
        for bb in ctx.build.bands:
            pts.append((bb.marks_tie_d, "%s A*" % bb.name, ctx.cols[bb.name], True, 2))
            pts.append((bb.marks_tie_r, "%s D*" % bb.name, ctx.cols[bb.name], False, 2))
    pts.sort(key=lambda t: t[0])
    xs = stagger([X(p[0]) for p in pts], 0.115)
    for (m, lab, col, fill, sq), xl in zip(pts, xs):
        if sq == 1:
            ax.plot([X(m)], [y0], "s", ms=4.6, mfc=col, mec=INK, mew=0.6, zorder=8)
        elif sq == 2:
            ax.plot([X(m)], [y0], "D", ms=4.8, mfc=col if fill else "white", mec=INK, mew=0.7, zorder=8)
        else:
            ax.plot([X(m)], [y0], "o", ms=5.4, mfc=col if fill else "white", mec=col, mew=1.5, zorder=8)
        ax.plot([X(m), xl], [y0 + th / 2 + 0.01, y0 + th / 2 + 0.11], color=col, lw=0.7, zorder=7)
        ax.text(xl, y0 + th / 2 + 0.13, "%s %s" % (lab, mm(m)), fontsize=5.9, color=col if col != CORD else "#8a5d12",
                rotation=90, ha="center", va="bottom", fontweight="bold", zorder=9)
    # overall dimensions below the ruler
    dim(ax, 1.0, (X(0), y0), (X(L), y0), T("plan.s5_len") % mm(L), off=-0.47, fs=6.4, ext=False, inline=True)
    ax.plot([X(0)] * 2, [y0 - th / 2 - 0.10, y0 - 0.51], color=DIM, lw=0.4)
    ax.plot([X(L)] * 2, [y0 - th / 2 - 0.10, y0 - 0.51], color=DIM, lw=0.4)
    # hub clamp and free end
    dim(ax, 1.0, (X(0), y0), (X(clamp), y0), mm(clamp), off=-0.30, fs=6.0, ext=False, inline=False)
    tag(ax, (X(clamp) + 0.30, y0 - 0.30), T("plan.s5_clamp"), MUTED, 5.8, ha="left", bg=False)
    last = max([p[0] for p in pts])
    if L - last > 0.02:
        dim(ax, 1.0, (X(last), y0), (X(L), y0), mm(L - last), off=-0.30, fs=6.0, ext=False, inline=False)
        tag(ax, (X(last) - 0.04, y0 - 0.30), T("plan.s5_free"), MUTED, 5.8, ha="right", bg=False)


def _sheet_marks(ctx: Ctx, num: int) -> Sheet:
    T = ctx.T
    st = ctx.st
    b = ctx.build
    sh = Sheet(ctx, num, T("plan.s5_title"), T("plan.s5_sub"))
    wfull = SW - 2 * PAD
    y = TOP - 0.02
    strip_h = 1.80
    kinds = [("front", T("plan.s5_front")), ("side", T("plan.s5_side")), ("rear", T("plan.s5_rear"))]
    ax, _ = sh.view((PAD, y - 3 * strip_h, SW - PAD, y), (0, wfull, 0, 3 * strip_h), valign="top", halign="left")
    for i, (kind, ttl) in enumerate(kinds):
        top = 3 * strip_h - i * strip_h
        ax.text(0.0, top - 0.02, ttl, fontsize=7.8, fontweight="bold", color=DIM, va="top", ha="left")
        ax.plot([0, wfull], [top - 0.17, top - 0.17], color=RULE, lw=0.7)
        _strip(ax, ctx, kind, 0.05, top - strip_h + 0.66, wfull - 0.12)
    y -= 3 * strip_h + 0.04
    # table of marks, radii and stand-offs
    y = sh.heading(PAD, y, T("plan.s5_table"), wfull)
    cw = [0.62] + [(wfull - 0.62) / 12.0] * 12
    gx = PAD + cw[0]
    gw = 3 * cw[1]
    heads = [T("plan.s5_g_front"), T("plan.s5_g_side_d"), T("plan.s5_g_side_r"), T("plan.s5_g_rear")]
    gfs = 6.1
    while gfs > 5.4 and max(_tw(hd, gfs, True) for hd in heads) > gw - 0.08:
        gfs -= 0.1
    split = [wrap(hd, gw - 0.08, gfs, True) for hd in heads]
    gh = 0.17 if max(len(w) for w in split) == 1 else 0.17 + 0.10 * (max(len(w) for w in split) - 1)
    for g, lines in enumerate(split):
        sh.panel(gx + g * gw + 0.01, y - gh, gx + (g + 1) * gw - 0.01, y, fc="#dfe9ee")
        sh.text(gx + g * gw + gw / 2, y - gh / 2, "\n".join(lines), gfs, INK, bold=True, ha="center", va="center")
    y -= gh + 0.01
    sub = [T("plan.s5_h_mark"), T("plan.s5_h_rad"), T("plan.s5_h_off")]
    rows = [[T("plan.band")] + sub * 4]
    sw: Dict[int, str] = {}
    for k, bb in enumerate(b.bands):
        rows.append([bb.name,
                     mm(bb.marks_front), mm(bb.ra), smm(bb.drop_front),
                     mm(bb.marks_side_d), mm(bb.yt_d), smm(bb.drop_side_d),
                     mm(bb.marks_side_r), mm(bb.yt_r), smm(bb.drop_side_r),
                     mm(bb.marks_rear), mm(bb.rr), smm(bb.drop_rear)])
        sw[k + 1] = ctx.cols[bb.name]
    y = sh.table(PAD, y, cw, rows, fs=6.3, row_h=0.165, align=["l"] + ["r"] * 12, swatches=sw)
    y -= 0.05
    axis_m = st.root_insert_m - bow_arc(st.hub_offset_m, st.bow_c)
    y = sh.paragraph(PAD, y, wfull, T("plan.s5_cordnote") % (mm(ctx.mark(ctx.rc)), mm(ctx.rc)), fs=6.5, color=INK)
    y -= 0.06
    y = sh.heading(PAD, y, T("plan.s5_how"), wfull)
    items = [T("plan.s5_n1"), T("plan.s5_n2"), T("plan.s5_n3"), T("plan.s5_tie_note"),
             T("plan.s5_n4") % (mm(axis_m), mm(st.root_insert_m), mm(st.hub_offset_m))]
    sh.bullets(PAD, y, wfull, items, fs=6.6)
    return sh


# ---------------------------------------------------------------------------
# Sheet: support cords and spreader bow
# ---------------------------------------------------------------------------


def _sheet_cords(ctx: Ctx, num: int) -> Sheet:
    T = ctx.T
    st, b = ctx.st, ctx.build
    R, c, rc = ctx.R, st.bow_c, ctx.rc
    zc = ctx.z_bow(rc)
    zt = ctx.z_bow(R)
    sh = Sheet(ctx, num, T("plan.s6_title"), T("plan.s6_sub"))
    wfull = SW - 2 * PAD
    y = TOP - 0.02
    y = sh.heading(PAD, y, T("plan.s6_view"), wfull)
    z_post0 = b.post_top - b.post_len
    h = 2.10
    ext = (-0.62, R + 0.50, -0.42, max(b.post_top, zt) + 0.20)
    ax, s = sh.view((PAD, y - h, SW - PAD, y), ext, valign="top", halign="left")
    # hub plate, post, spreader (bowed), cord
    ax.add_patch(Rectangle((-0.025, z_post0), 0.05, b.post_len, fc="#cfd8e0", ec=SPR, lw=0.9, zorder=3))
    ax.add_patch(Rectangle((-0.16, -0.012), 0.32, 0.024, fc="#2f3b49", ec="#1d2631", lw=0.7, zorder=5))
    xs = np.linspace(0.0, R, 80)
    spreader_line(ax, np.column_stack([xs, c * xs ** 2]), 4.0)
    ax.plot([-0.55, R + 0.30], [0, 0], color=MUTED, lw=0.5, ls=(0, (8, 2, 1, 2)), zorder=1)
    tag(ax, (R - 0.12, -0.04), T("plan.s6_plane"), MUTED, 5.8, ha="right", va="top", bg=False)
    ax.plot([0, rc], [b.post_top, zc], color=CORD, lw=1.5, zorder=6, solid_capstyle="round")
    dot(ax, (0, b.post_top), CORD, 3.6)
    dot(ax, (rc, zc), CORD, 3.6)
    dot(ax, (R, zt), CORD, 3.6, fill=False)
    tag(ax, (rc + 0.03, zc + 0.10), T("plan.s6_tie"), "#8a5d12", 6.0, ha="left", bold=True)
    tag(ax, (R - 0.05, zt + 0.10), T("plan.s6_tip"), "#8a5d12", 6.0, ha="right", bold=True)
    tag(ax, (0.10, b.post_top + 0.05), T("plan.s6_eye"), "#8a5d12", 6.0, ha="left", va="bottom", bold=True)
    tag(ax, (R * 0.5, c * (R * 0.5) ** 2 - 0.10), T("plan.s6_spreader"), INK, 6.0, va="top", bold=True)
    # dimensions
    dim(ax, s, (0, 0), (0, b.post_top), mm(b.post_top), off=0.30, fs=6.4)
    zd = -0.20
    ax.plot([0, 0], [-0.01, zd - 0.03], color=DIM, lw=0.4)
    ax.plot([rc, rc], [zc - 0.03, zd - 0.03], color=DIM, lw=0.4)
    dim(ax, s, (0, zd), (rc, zd), mm(rc), off=0.0, ext=False, fs=6.4)
    zd2 = -0.34
    ax.plot([R, R], [zt - 0.03, zd2 - 0.03], color=DIM, lw=0.4)
    ax.plot([0, 0], [zd - 0.03, zd2 - 0.03], color=DIM, lw=0.4)
    dim(ax, s, (0, zd2), (R, zd2), mm(R), off=0.0, ext=False, fs=6.4)
    xr = rc + 0.20
    ax.plot([rc + 0.03, xr + 0.03], [zc, zc], color=DIM, lw=0.4)
    ax.plot([rc + 0.03, xr + 0.03], [0, 0], color=DIM, lw=0.4)
    dim(ax, s, (xr, 0), (xr, zc), mm(zc), off=0.0, ext=False, fs=6.2, inline=False)
    xr2 = R + 0.22
    ax.plot([R + 0.03, xr2 + 0.03], [zt, zt], color=DIM, lw=0.4)
    dim(ax, s, (xr2, 0), (xr2, zt), mm(zt), off=0.0, ext=False, fs=6.2, inline=False)
    straight = math.hypot(rc, b.post_top - zc)
    dim(ax, s, (0, b.post_top), (rc, zc), mm(straight), off=0.16, fs=6.4)
    scale_bar(ax, s, 1.6, max(b.post_top, zt) + 0.13, 1.0)
    y -= h + 0.04
    y = sh.paragraph(PAD, y, wfull, T("plan.s6_view_note") % ("%d" % int(round(100 * st.cord_frac))), fs=6.4,
                     color=MUTED)
    y -= 0.04
    # left column: bow profile; right column: cords
    colw = (wfull - 0.25) / 2.0
    xl, xr_ = PAD, PAD + colw + 0.25
    yl = sh.heading(xl, y, T("plan.s6_bow"), colw)
    rs = [0.0]
    k = 1
    while 0.5 * k < R - 0.15:
        rs.append(0.5 * k)
        k += 1
    rs.append(R)
    rows = [[T("plan.s6_h_r"), T("plan.s6_h_z"), T("plan.s6_h_m")]]
    for r in rs:
        rows.append([mm(r), mm(ctx.z_bow(r)), mm(ctx.mark(r)) if r >= st.hub_offset_m else "-"])
    yl = sh.table(xl, yl, [colw * 0.30, colw * 0.30, colw * 0.40], rows, fs=6.8, row_h=0.19,
                  align=["r", "r", "r"], bold_rows=[len(rows) - 1])
    sh.paragraph(xl, yl - 0.03, colw, T("plan.s6_bow_note") % ("%.2f" % c), fs=6.2, color=MUTED)
    yr = sh.heading(xr_, y, T("plan.s6_cords"), colw)
    per = ctx.perimeter_len
    cl = ctx.cord_len
    rows = [[T("plan.s6_h_part"), T("plan.s6_h_qty"), T("plan.s6_h_cut")],
            [T("plan.s6_c_support"), "6", mm(cl)],
            [T("plan.s6_c_perim"), "6", mm(per)],
            [T("plan.s6_c_total"), "", "%.1f m" % (6.0 * (cl + per))]]
    yr = sh.table(xr_, yr, [colw * 0.56, colw * 0.12, colw * 0.32], rows, fs=6.8, row_h=0.21,
                  align=["l", "r", "r"], bold_rows=[3])
    yr = sh.paragraph(xr_, yr - 0.03, colw, T("plan.s6_cut_note") % (mm(straight), mm(0.30), mm(R), mm(0.25)),
                      fs=6.2, color=MUTED)
    yr -= 0.04
    yr = sh.heading(xr_, yr, T("plan.s6_fit"), colw)
    items = [T("plan.s6_f1"), T("plan.s6_f2") % mm(ctx.mark(rc)), T("plan.s6_f3") % mm(zt), T("plan.s6_f4")]
    sh.bullets(xr_, yr, colw, items, fs=6.8)
    return sh


# ---------------------------------------------------------------------------
# Sheet: frame layout and squaring checks
# ---------------------------------------------------------------------------


def _sheet_frame(ctx: Ctx, num: int) -> Sheet:
    T = ctx.T
    R, rc = ctx.R, ctx.rc
    sh = Sheet(ctx, num, T("plan.s7_title"), T("plan.s7_sub"))
    wfull = SW - 2 * PAD
    y = TOP - 0.02
    y = sh.heading(PAD, y, T("plan.s7_view"), wfull)
    h = 4.70
    e = 1.34 * R
    ax, s = sh.view((PAD, y - h, SW - PAD, y), (-e, e, -e, e), valign="top")
    tips = plan_frame(ax, ctx, labels=False, ties=True, width=3.0)
    t = np.linspace(0, 2 * math.pi, 200)
    for rad in (rc, R):
        ax.plot(rad * np.cos(t), rad * np.sin(t), color=MUTED, lw=0.5, ls=":", zorder=1)
    for i, a in enumerate(SPREADER_ANGLES):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        u, v = uv(rc * ca, rc * sa)
        dot(ax, (u, v), CORD, 3.0)
        u, v = uv(1.17 * R * ca, 1.17 * R * sa)
        tag(ax, (u, v), "S%d  %+d°" % (i + 1, int(a)), INK, 6.2, bold=True)
        dot(ax, tips[i], INK, 3.2)
    # radius, one side of the hexagon and one short diagonal, with dimensions
    p1, p2, p3 = tips[0], tips[1], tips[2]
    ax.plot([p1[0], p3[0]], [p1[1], p3[1]], color=DIM, lw=0.5, ls=(0, (4, 2)), zorder=2)
    ang = math.degrees(math.atan2(p3[1] - p1[1], p3[0] - p1[0]))
    if ang > 90.0 or ang <= -90.0:
        ang += 180.0
    tag(ax, (0.5 * (p1[0] + p3[0]), 0.5 * (p1[1] + p3[1])), "\u221a3\u00b7R = %s" % mm(math.sqrt(3.0) * R), DIM, 6.0,
        rotation=ang)
    dim(ax, s, (0.0, 0.0), tips[4], "R = %s" % mm(R), off=-0.16, fs=6.3, inline=False)
    dim(ax, s, p3, p2, "R = %s" % mm(R), off=0.34, fs=6.3)
    # angle between S1 and S2
    ax.add_patch(Arc((0, 0), 0.9 * R, 0.9 * R, theta1=120.0, theta2=180.0, color=DIM, lw=0.7))
    tag(ax, (0.56 * R * math.cos(math.radians(150)), 0.56 * R * math.sin(math.radians(150))), "60°", DIM, 6.4,
        bold=True)
    # post and front arrow
    ax.add_patch(Circle((0, 0), 0.07, fc="#cfd8e0", ec=SPR, lw=0.8, zorder=7))
    ax.annotate("", xy=(0, 1.27 * R), xytext=(0, 0.20 * R), annotation_clip=False,
                arrowprops=dict(arrowstyle="-|>", color="#b00020", lw=0.9, mutation_scale=7), zorder=1)
    tag(ax, (0.06 * R, 1.27 * R), T("plan.front"), "#b00020", 6.4, bold=True, ha="left")
    tag(ax, (-0.68 * R, -1.30 * R), "• " + T("plan.s7_leg_cord"), "#8a5d12", 6.0, ha="left", bg=False)
    tag(ax, (-0.68 * R, -1.22 * R), T("plan.s7_leg_ring"), MUTED, 6.0, ha="left", bg=False)
    scale_bar(ax, s, -e + 0.2, -e + 0.35, 1.0)
    y -= h + 0.18
    # squaring checks and tip coordinates
    colw = (wfull - 0.22) / 2.0
    xl, xr_ = PAD, PAD + colw + 0.22
    yl = sh.heading(xl, y, T("plan.s7_checks"), colw)
    rows = [[T("plan.s7_h_check"), T("plan.s7_h_pairs"), T("plan.s7_h_len")],
            [T("plan.s7_ck_side"), "S1-S2 … S6-S1", mm(R)],
            [T("plan.s7_ck_short"), "S1-S3 … S6-S2", mm(math.sqrt(3.0) * R)],
            [T("plan.s7_ck_long"), "S1-S4, S2-S5, S3-S6", mm(2.0 * R)],
            [T("plan.s7_ck_tip"), "S1 … S6", mm(ctx.z_bow(R))],
            [T("plan.s7_ck_perim"), "S1-S2 … S6-S1", mm(ctx.perimeter_len)]]
    yl = sh.table(xl, yl, [colw * 0.43, colw * 0.37, colw * 0.20], rows, fs=6.2, row_h=0.19,
                  align=["l", "l", "r"])
    yl = sh.paragraph(xl, yl - 0.03, colw, T("plan.s7_ck_note"), fs=6.2, color=MUTED)
    yr = sh.heading(xr_, y, T("plan.s7_tips"), colw)
    rows = [[T("plan.s7_h_sp"), T("plan.s7_h_az"), T("plan.s7_h_fx"), T("plan.s7_h_ly"), T("plan.s7_h_hz")]]
    for i, a in enumerate(SPREADER_ANGLES):
        rows.append(["S%d" % (i + 1), "%+d°" % int(a), smm(R * math.cos(math.radians(a))),
                     smm(R * math.sin(math.radians(a))), mm(ctx.z_bow(R))])
    yr = sh.table(xr_, yr, [colw * 0.16, colw * 0.18, colw * 0.22, colw * 0.22, colw * 0.22], rows, fs=6.3,
                  row_h=0.16, align=["l", "r", "r", "r", "r"])
    yr = sh.paragraph(xr_, yr - 0.03, colw, T("plan.s7_tips_note"), fs=6.2, color=MUTED)
    ybot = min(yl, yr) - 0.04
    ybot = sh.heading(PAD, ybot, T("plan.s7_how"), wfull)
    sh.bullets(PAD, ybot, wfull, [T("plan.s7_h1"), T("plan.s7_h2"), T("plan.s7_h3")], fs=6.5)
    return sh


# ---------------------------------------------------------------------------
# Sheets: wire plan of each band
# ---------------------------------------------------------------------------


def _dim_side(ax, s: float, p0: Sequence[float], p1: Sequence[float], text: str, off: float,
              ref: Sequence[float], **kw) -> None:
    """Aligned dimension placed on the side of the segment p0 -> p1 that faces the direction ``ref``."""
    d = np.array(p1[:2], float) - np.array(p0[:2], float)
    n = np.array([-d[1], d[0]])
    sign = 1.0 if float(np.dot(n, np.array(ref[:2], float))) >= 0.0 else -1.0
    dim(ax, s, p0, p1, text, off=sign * abs(off), **kw)


def _band_points(ctx: Ctx, bb: BandBuild):
    """Labelled points of the band in plan coordinates.

    Returns (driven, reflector, labels) where ``driven`` is the +Y half tip -> apex -> feed, ``reflector``
    the whole reflector path from the +Y tip to the -Y tip, and ``labels`` the letters of the points of
    each polyline (primed letters belong to the -Y half)."""
    st = ctx.st
    p = ctx.design.params[bb.name]
    plus, minus = driver_halves(p, st)
    rp = reflector_path(p, st)
    if st.refl_shape == "W":
        rl = ["D", "E", "F", "E'", "D'"]
    else:
        rl = ["D", "E", "E'", "D'"]
    return plus, minus, rp, rl


def _sheet_band(ctx: Ctx, num: int, bb: BandBuild, order: int) -> Sheet:
    T = ctx.T
    st, b = ctx.st, ctx.build
    col = ctx.cols[bb.name]
    sh = Sheet(ctx, num, T("plan.sb_title") % bb.name,
               T("plan.sb_sub") % (bb.f_lo, bb.f_hi, order, len(b.bands)))
    wfull = SW - 2 * PAD
    y = TOP - 0.02
    y = sh.heading(PAD, y, T("plan.sb_view") % bb.name, wfull)
    plus, minus, rp, rl = _band_points(ctx, bb)
    rmax = max(bb.ra, bb.rr, bb.yt_d, bb.yt_r)
    h = 4.70
    s0 = min(wfull / (2.0 * (rmax + 0.95)), h / (2.0 * 0.866 * (rmax + 0.9) + 0.80))
    lab_gap = max(0.32, 0.30 / s0)                 # the spreader names stand at least 0.3 in beyond the tube end
    eu = rmax + 0.63 + lab_gap
    vt = 0.866 * (rmax + 0.58 + lab_gap) + 0.15
    vb = 0.866 * (rmax + 0.58 + lab_gap) + 0.65
    # key of the line styles and the front arrow, in sheet coordinates above the view
    sh.text(PAD, y - 0.02, "\u2501\u2501 %s" % T("plan.sb_leg_d"), 6.3, col, bold=True)
    sh.text(PAD + 2.35, y - 0.02, "\u2504\u2504 %s" % T("plan.sb_leg_r"), 6.3, col, bold=True)
    sh.text(PAD + 3.55, y - 0.02, "\u2501 %s" % T("plan.sb_leg_s"), 6.3, "#8a5d12", bold=True)
    sh.text(PAD + 4.85, y - 0.02, "\u25a0 %s" % T("plan.sb_leg_t"), 6.3, "#8a5d12", bold=True)
    y -= 0.17
    ax, s = sh.view((PAD, y - h, SW - PAD, y), (-eu, eu, -vb, vt), valign="top")
    sh.bg.annotate("", xy=(SW - PAD - 0.15, y - 0.05), xytext=(SW - PAD - 0.15, y - 0.50), annotation_clip=False,
                   arrowprops=dict(arrowstyle="-|>", color="#b00020", lw=0.9, mutation_scale=7))
    sh.text(SW - PAD - 0.15, y - 0.52, T("plan.front"), 6.4, "#b00020", bold=True, ha="center")
    # spreaders (thin) and the guides of the other bands in light grey
    for i, a in enumerate(SPREADER_ANGLES):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        u, v = uv((rmax + 0.30) * ca, (rmax + 0.30) * sa)
        spreader_line(ax, np.array([[0.0, 0.0], [u, v]]), 2.4)
        lab_r = rmax + 0.30 + lab_gap
        u2, v2 = uv(lab_r * ca, lab_r * sa)
        tag(ax, (u2, v2), "S%d" % (i + 1), MUTED, 6.2, bold=True, bg=False)
    for other in b.bands:
        if other.name != bb.name:
            plan_band(ax, ctx, other, lw=0.6, only_color="#cdd4db", z=3.0)
    # driven halves (solid) and reflector (dashed)
    for half in (plus, minus):
        q = [uv(t[0], t[1]) for t in half]
        ax.plot([t[0] for t in q], [t[1] for t in q], color=col, lw=2.4, solid_capstyle="round", zorder=8)
    r = [uv(t[0], t[1]) for t in rp]
    ax.plot([t[0] for t in r], [t[1] for t in r], color=col, lw=2.4, ls=(0, (5, 2.5)), zorder=8)
    # tip cords: each one continues the straight line of its conductor up to the spreader
    cords = tip_cords(ctx, bb)
    for tc in cords:
        a_, t_ = uv(*tc["tip"]), uv(*tc["tie"])
        ax.plot([a_[0], t_[0]], [a_[1], t_[1]], color=CORD, lw=1.7, zorder=9, solid_capstyle="butt")
        ax.plot([t_[0]], [t_[1]], "s", ms=4.6, mfc=CORD, mec=INK, mew=0.6, zorder=11, clip_on=False)
    # point letters
    off = 0.20 / s
    letters = [("A", plus[0], 1), ("B", plus[1], 1), ("A'", minus[0], -1), ("B'", minus[1], -1)]
    for lab, pt, sg in letters:
        u, v = uv(pt[0], pt[1])
        dot(ax, (u, v), INK, 3.0)
        tag(ax, (u + (-1.0 if u < 0 else 1.0) * off * 0.9, v + off * 0.55), lab, INK, 7.0, bold=True)
    for lab, pt in zip(rl, rp):
        u, v = uv(pt[0], pt[1])
        dot(ax, (u, v), INK, 3.0, fill=False)
        sgx = -1.0 if u < -1e-6 else (1.0 if u > 1e-6 else 0.0)
        tag(ax, (u + sgx * off * 0.9, v - off * 0.75), lab, INK, 7.0, bold=True)
    cu, cv = uv(plus[2][0], 0.0)
    dot(ax, (cu, cv), INK, 3.4)
    tag(ax, (cu, cv - 1.6 * off), "C, C'", INK, 7.0, bold=True)
    # leg dimensions (true 3-D lengths)
    for k in range(2):
        for half, sg in ((plus, 1), (minus, -1)):
            p0 = uv(half[k][0], half[k][1])
            p1 = uv(half[k + 1][0], half[k + 1][1])
            mid = (0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]))
            ref = mid if k == 0 else (-sg * 1.0, 0.0)
            _dim_side(ax, s, p0, p1, mm(bb.driver_legs[k]), 0.26, ref, fs=6.4)
    for k in range(len(bb.refl_legs)):
        p0 = uv(rp[k][0], rp[k][1])
        p1 = uv(rp[k + 1][0], rp[k + 1][1])
        ref = (0.5 * (p0[0] + p1[0]), 0.5 * (p0[1] + p1[1]))
        if st.refl_shape == "W" and k in (1, 2):          # the two legs that meet at the centre point F
            ref = (-1.0, 0.0) if k == 1 else (1.0, 0.0)
        _dim_side(ax, s, p0, p1, mm(bb.refl_legs[k]), 0.26, ref, fs=6.4)
    # mark (mm along the spreader from its inner end) at every point where a tip cord is tied
    for tc in cords:
        t_ = uv(*tc["tie"])
        a_ = uv(*tc["tip"])
        up = 1.0 if a_[1] > t_[1] else -1.0                 # the label goes to the side of its own conductor
        lab = (-(rmax + 0.30) - 0.10 / s if t_[0] < 0 else (rmax + 0.30) + 0.10 / s, t_[1] + up * 0.22 / s)
        ax.plot([t_[0], lab[0]], [t_[1], lab[1]], color="#8a5d12", lw=0.5, zorder=10)
        tag(ax, lab, "%s %s" % (tc["name"], mm(tc["mark"])), "#8a5d12", 6.2, bold=True,
            ha="right" if t_[0] < 0 else "left")
    scale_bar(ax, s, -eu + 0.1, -vb + 0.45, 1.0)
    y -= h + 0.05
    # points table (left) and cut list (right)
    lw_ = 3.55
    xl, xr_ = PAD, PAD + lw_ + 0.20
    rw_ = SW - PAD - xr_
    yl = sh.heading(xl, y, T("plan.sb_points"), lw_)
    sp = T("plan.s5_h_off")
    rows = [[T("plan.sb_h_pt"), T("plan.sb_h_sp"), T("plan.s5_h_mark"), T("plan.s5_h_rad"), sp]]
    rows.append(["A, A'", "S2, S5", mm(bb.marks_side_d), mm(bb.yt_d), smm(bb.drop_side_d)])
    rows.append(["A*, A'*", "S2, S5", mm(bb.marks_tie_d), mm(bb.tie_d_r), "-"])
    rows.append(["B, B'", "S1, S6", mm(bb.marks_front), mm(bb.ra), smm(bb.drop_front)])
    rows.append(["C, C'", T("plan.sb_post"), "-", "%s" % mm(st.feed_gap_m / 2.0), "z %s" % mm(bb.z)])
    rows.append(["D, D'", "S2, S5", mm(bb.marks_side_r), mm(bb.yt_r), smm(bb.drop_side_r)])
    rows.append(["D*, D'*", "S2, S5", mm(bb.marks_tie_r), mm(bb.tie_r_r), "-"])
    rows.append(["E, E'", "S3, S4", mm(bb.marks_rear), mm(bb.rr), smm(bb.drop_rear)])
    if st.refl_shape == "W":
        rows.append(["F", T("plan.sb_post"), "-", mm(st.hub_offset_m), "z %s" % mm(bb.z)])
    yl = sh.table(xl, yl, [0.50, 0.70, 0.78, 0.78, 0.79], rows, fs=6.4, row_h=0.17,
                  align=["l", "l", "r", "r", "r"])
    yl = sh.paragraph(xl, yl - 0.03, lw_, T("plan.sb_points_note"), fs=6.1, color=MUTED)
    yr = sh.heading(xr_, y, T("plan.sb_cut"), rw_)
    nxt = next((j for j in b.jumpers if j.lower == bb.name), None)
    rows = [[T("plan.sb_h_wire"), T("plan.s6_h_qty"), T("plan.sb_h_nec"), T("plan.sb_h_cutl")],
            [T("plan.sb_w_driven"), "2", mm(bb.driver_half_nec), mm(bb.driver_half_cut)],
            [T("plan.sb_w_refl"), "1", mm(bb.refl_nec), mm(bb.refl_cut)],
            [T("plan.sb_w_tipd"), "2", mm(bb.cord_d), mm(bb.cord_d + 0.06)],
            [T("plan.sb_w_tipr"), "2", mm(bb.cord_r), mm(bb.cord_r + 0.06)]]
    if nxt is not None:
        rows.append([T("plan.sb_w_jump") % nxt.upper, "2", mm(nxt.length), mm(nxt.cut)])
    yr = sh.table(xr_, yr, [rw_ * 0.40, rw_ * 0.10, rw_ * 0.25, rw_ * 0.25], rows, fs=6.3, row_h=0.19,
                  align=["l", "r", "r", "r"])
    yr = sh.paragraph(xr_, yr - 0.03, rw_, T("plan.sb_cut_note") % (st.ins_factor, mm(st.end_allow_m)),
                      fs=6.1, color=MUTED)
    ybot = min(yl, yr) - 0.04
    ybot = sh.heading(PAD, ybot, T("plan.sb_how"), wfull)
    trim_lo, trim_hi = 0.01 * bb.driver_half_cut, 0.02 * bb.driver_half_cut
    items = [T("plan.sb_n1") % (order, len(b.bands)),
             T("plan.sb_n2"),
             T("plan.sb_n3") % (mm(trim_lo), mm(trim_hi)),
             T("plan.sb_n4")]
    sh.bullets(PAD, ybot, wfull, items, fs=6.5)
    return sh


# ---------------------------------------------------------------------------
# Sheet: hub and spreader seats
# ---------------------------------------------------------------------------


def _sheet_hub(ctx: Ctx, num: int) -> Sheet:
    T = ctx.T
    st, b = ctx.st, ctx.build
    sh = Sheet(ctx, num, T("plan.s3_title"), T("plan.s3_sub"))
    wfull = SW - 2 * PAD
    clamp = st.root_insert_m
    root_arc = bow_arc(st.hub_offset_m, st.bow_c)
    axis_m = clamp - root_arc
    first = min(m for bb in b.bands for m in (bb.marks_front, bb.marks_side_d, bb.marks_side_r, bb.marks_rear))
    y = TOP - 0.02
    y = sh.heading(PAD, y, T("plan.s3_seat"), wfull)
    # ---- longitudinal view of the seat (true scale along the tube) -------------------------------------
    h = 1.95
    xmax = 0.70
    ax, s = sh.view((PAD, y - h, SW - PAD, y), (-0.04, xmax, -0.10, 0.10), valign="top", halign="left")
    th = 0.026
    ax.add_patch(Rectangle((0, -th / 2), xmax - 0.06, th, fc=SPR_IN, ec=SPR, lw=0.9, zorder=3))
    ax.add_patch(Rectangle((0, -th / 2), clamp, th, fc="#5d6f82", ec=SPR, lw=0.9, zorder=3.5))
    for dx_ in (0.25, 0.75):                                      # U-bolts inside the clamp length
        ax.add_patch(Rectangle((clamp * dx_ - 0.006, -0.028), 0.012, 0.056, fc="none", ec=INK, lw=1.0, zorder=5))
    ax.plot([axis_m] * 2, [-0.085, 0.085], color=INK, lw=0.8, ls=(0, (6, 2, 1, 2)), zorder=6)
    ax.plot([clamp] * 2, [-0.060, 0.060], color=INK, lw=0.8, zorder=6)
    # break symbol and pointer to the first wire mark
    xb = xmax - 0.06
    for dx_ in (0.0, 0.012):
        ax.plot([xb + dx_ - 0.006, xb + dx_ + 0.006], [-0.02, 0.02], color=INK, lw=0.9, zorder=7)
    tag(ax, (xb + 0.006, 0.060), T("plan.s3_first") % mm(first), INK, 6.0, ha="right", bg=False)
    tag(ax, (0.0, 0.060), T("plan.s3_inner"), INK, 6.0, ha="left", bg=False)
    tag(ax, (axis_m, 0.090), T("plan.s5_axis"), INK, 6.2, ha="center", bold=True)
    tag(ax, (clamp, 0.066), T("plan.s3_root"), INK, 6.2, ha="left", bold=True, bg=False)
    tag(ax, (clamp + 0.012, 0.030), T("plan.s3_ubolts"), INK, 6.0, ha="left", va="bottom", bg=False)
    dim(ax, s, (0.0, 0.0), (axis_m, 0.0), mm(axis_m), off=-0.38, fs=6.4, ext=False, inline=True)
    dim(ax, s, (axis_m, 0.0), (clamp, 0.0), mm(root_arc), off=-0.38, fs=6.4, ext=False, inline=False)
    dim(ax, s, (0.0, 0.0), (clamp, 0.0), mm(clamp), off=-0.62, fs=6.4, ext=False, inline=True)
    for xx in (0.0, axis_m, clamp):
        ax.plot([xx, xx], [-th / 2 - 0.004, -0.62 / s - 0.01], color=DIM, lw=0.4, zorder=1)
    y -= 0.20 * s + 0.06
    y = sh.paragraph(PAD, y, wfull, T("plan.s3_seat_note") % (mm(axis_m), mm(clamp), mm(root_arc)), fs=6.4,
                     color=MUTED)
    y -= 0.04
    # ---- plan of the six seats (left) and parts (right) -------------------------------------------------
    colw = 3.20
    xl, xr_ = PAD, PAD + colw + 0.30
    rw = SW - PAD - xr_
    yl = sh.heading(xl, y, T("plan.s3_plan"), colw)
    ph = 2.55
    e = 0.34
    ax2, s2 = sh.view((xl, yl - ph, xl + colw, yl), (-e, e, -e, e), valign="top", halign="center")
    t = np.linspace(0, 2 * math.pi, 120)
    ax2.plot(st.hub_offset_m * np.cos(t), st.hub_offset_m * np.sin(t), color=MUTED, lw=0.6, ls=":", zorder=1)
    ax2.add_patch(Circle((0, 0), 0.020, fc="#cfd8e0", ec=SPR, lw=0.8, zorder=6))
    for i, a in enumerate(SPREADER_ANGLES):
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
        u0, v0 = uv(st.hub_offset_m * ca, st.hub_offset_m * sa)
        u1, v1 = uv(0.27 * ca, 0.27 * sa)
        spreader_line(ax2, np.array([[u0, v0], [u1, v1]]), 3.2)
        dot(ax2, (u0, v0), INK, 2.8)
        u2, v2 = uv(0.305 * ca, 0.305 * sa)
        tag(ax2, (u2, v2), "S%d" % (i + 1), INK, 6.2, bold=True)
        u3, v3 = uv(0.145 * ca, 0.145 * sa)
        tag(ax2, (u3, v3), "%+d°" % int(a), MUTED, 5.6, bg=True)
    ax2.annotate("", xy=(0, 0.335), xytext=(0, 0.26), annotation_clip=False,
                 arrowprops=dict(arrowstyle="-|>", color="#b00020", lw=0.8, mutation_scale=6))
    tag(ax2, (0.07, 0.325), T("plan.front"), "#b00020", 6.0, ha="left", bold=True, bg=False)
    scale_bar(ax2, s2, -0.30, -0.315, 0.10)
    yl -= ph + 0.14
    yl = sh.paragraph(xl, yl, colw, T("plan.s3_plan_note") % mm(st.hub_offset_m), fs=6.2, color=MUTED)
    yr = sh.heading(xr_, y, T("plan.s3_parts"), rw)
    rows = [[T("plan.k_part"), T("plan.k_qty")]]
    wanted = [T("bld.hw_hub"), T("bld.hw_ubolts")]
    notes: List[str] = []
    for name, qty, note in b.hardware:
        if name in wanted:
            rows.append([name, "%d" % qty])
            notes.append("%s: %s" % (name, note))
    yr = sh.table(xr_, yr, [rw - 0.5, 0.5], rows, fs=6.3, row_h=0.30, align=["l", "r"])
    yr = sh.paragraph(xr_, yr - 0.03, rw, "\n".join(notes), fs=6.1, color=MUTED)
    yr -= 0.05
    yr = sh.heading(xr_, yr, T("plan.s3_how"), rw)
    items = [T("plan.s3_h1"), T("plan.s3_h2") % mm(clamp), T("plan.s3_h3"), T("plan.s3_h4")]
    yr = sh.bullets(xr_, yr, rw, items, fs=6.4)
    y = min(yl, yr) - 0.06
    y = sh.heading(PAD, y, T("plan.s3_roles"), wfull)
    roles = {"front": (T("plan.s3_c_front"), T("plan.s3_r_front")),
             "side": (T("plan.s3_c_side"), T("plan.s3_r_side")),
             "rear": (T("plan.s3_c_rear"), T("plan.s3_r_rear"))}
    kinds = ["front", "side", "rear", "rear", "side", "front"]
    spreader_mm = mm(b.spreader_len)
    rows = [[T("plan.s7_h_sp"), T("plan.s7_h_az"), T("plan.s3_h_chart"), T("plan.s3_h_pts"), T("plan.s3_h_len")]]
    for i, (a, k) in enumerate(zip(SPREADER_ANGLES, kinds)):
        rows.append(["S%d" % (i + 1), "%+d\u00b0" % int(a), roles[k][0], roles[k][1], spreader_mm])
    sh.table(PAD, y, [0.75, 0.75, 1.05, wfull - 3.55, 1.0], rows, fs=6.5, row_h=0.19,
             align=["l", "r", "l", "l", "r"])
    return sh


# ---------------------------------------------------------------------------
# Sheet: tip spacers, wire ends and stand-offs
# ---------------------------------------------------------------------------


def _tip_detail(ax, s: float, ctx: Ctx, labels: bool = True) -> None:
    """Enlarged plan of the tip of a side spreader (S2): the driven tip A and the reflector tip D, each tied with
    its own cord.  The cord is the straight continuation of the last leg of the wire up to the axis of the
    spreader (it is not perpendicular to the tube); the mark is measured along the tube from its inner end
    (schematic, not to scale; ``s`` is the inches per data unit)."""
    T = ctx.T
    th = 0.12
    ax.add_patch(Rectangle((-0.62, -th / 2), 1.62, th, fc=SPR_IN, ec=SPR, lw=1.0, zorder=3))
    ya = 0.34
    legs = ((1.0, (0.62, 0.46), None), (-1.0, (0.62, -0.54), (0, (4, 2))))      # (side, direction of the leg, style)
    ties = []
    for sg, (dx, dy), ls in legs:
        ya_ = sg * ya
        ax.plot([0.0, dx], [ya_, ya_ + dy], color=INK, lw=2.0, zorder=5, solid_capstyle="round",
                **({"ls": ls} if ls else {}))
        k = ya / abs(dy)                                 # the cord goes on in the same direction as the wire
        xt = -dx * k
        ties.append((sg, xt))
        ax.plot([0.0, xt], [ya_, 0.0], color=CORD, lw=1.8, zorder=6, solid_capstyle="butt")
        ax.plot([xt], [0.0], "s", ms=4.8, mfc=CORD, mec=INK, mew=0.7, zorder=9)
        ax.add_patch(Circle((0.0, ya_), 0.050, fc="white", ec=INK, lw=1.1, zorder=8))
    if labels:
        tag(ax, (-0.14, ya), "A", INK, 7.0, bold=True)
        tag(ax, (-0.14, -ya), "D", INK, 7.0, bold=True)
        for (sg, xt), nm in zip(ties, ("A*", "D*")):
            tag(ax, (xt - 0.10, sg * 0.20), nm, "#8a5d12", 6.6, bold=True, ha="right", va="center", bg=False)
        tag(ax, (0.88, -0.17), "S2", MUTED, 6.2, bold=True, bg=False)
        tag(ax, (-0.10, 0.60), T("plan.s8_spacer_l"), "#8a5d12", 6.2, bold=True, ha="right", va="center", bg=False)
        xa = min(xt for _, xt in ties)
        ax.annotate("", xy=(xa, 0.0), xytext=(1.0, 0.0), zorder=10,
                    arrowprops=dict(arrowstyle="<|-|>", color=DIM, lw=0.7, shrinkA=0, shrinkB=0, mutation_scale=5.5))
        tag(ax, (0.52, 0.13), T("plan.s5_h_mark"), DIM, 6.4, bold=True, bg=False)


def _sheet_details(ctx: Ctx, num: int) -> Sheet:
    T = ctx.T
    st, b = ctx.st, ctx.build
    sh = Sheet(ctx, num, T("plan.s8_title"), T("plan.s8_sub"))
    wfull = SW - 2 * PAD
    colw = (wfull - 0.30) / 2.0
    xl, xr_ = PAD, PAD + colw + 0.30
    y = TOP - 0.02
    yl = sh.heading(xl, y, T("plan.s8_tip"), colw)
    yr = sh.heading(xr_, y, T("plan.s8_stack"), colw)
    h = 2.45
    # tip detail (schematic)
    ax, s = sh.view((xl, yl - h, xl + colw, yl), (-0.70, 1.00, -0.95, 0.95), valign="top")
    _tip_detail(ax, s, ctx)
    # stand-off stack at the front apex (heights to scale; enlarged when the heights are small)
    drops = [(bb.name, bb.drop_front) for bb in b.bands]
    rng = max(0.0, max(d for _, d in drops)) - min(0.0, min(d for _, d in drops))
    margin = 0.15 * rng + 0.012
    lo = min(0.0, min(d for _, d in drops)) - margin
    hi = max(0.0, max(d for _, d in drops)) + margin
    s_t = min(2.05 / (hi - lo), 20.0)                       # inches per metre of the stack view
    ax2, s2 = sh.view((xr_, yr - h, xr_ + colw, yr), (-0.50 / s_t, (colw - 0.50) / s_t, lo, hi),
                      valign="top", halign="left")
    ax2.add_patch(Circle((0, 0), 0.016, fc=SPR_IN, ec=SPR, lw=1.0, zorder=3))
    ax2.plot([0, 0], [0.016, hi - margin / 2], color=SPR, lw=1.2, zorder=2)
    ax2.plot([-0.10 / s2, 0.10 / s2], [0.0, 0.0], color=MUTED, lw=0.5, ls=(0, (6, 2, 1, 2)))
    tag(ax2, (0.0, -0.016 - 0.04 / s2), T("plan.s8_tube"), MUTED, 6.0, va="top", bg=False)
    ladder = sorted(drops, key=lambda t: t[1])
    for nm, d in ladder:
        ax2.plot([-0.016, 0.016], [d, d], color=ctx.cols[nm], lw=2.4, zorder=6, solid_capstyle="round")
        dot(ax2, (0.0, d), ctx.cols[nm], 4.2)
    labs = stagger([d for _, d in ladder], 0.11 / s2)
    for (nm, d), yy in zip(ladder, labs):
        ax2.plot([0.03 / s2 + 0.016, 0.45 / s2], [d, yy], color=ctx.cols[nm], lw=0.5)
        ax2.text(0.50 / s2, yy, "%s  %s" % (nm, smm(d)), fontsize=6.4, color=ctx.cols[nm], fontweight="bold",
                 va="center", ha="left")
    levels = [0.0] + [d for _, d in ladder if abs(d) > 1e-9]
    levels = sorted(set(round(v, 6) for v in levels))
    for a_, b_ in zip(levels, levels[1:]):
        if (b_ - a_) * s2 >= 0.14:
            dim(ax2, s2, (0.0, a_), (0.0, b_), mm(b_ - a_), off=0.20, fs=6.2, ext=False, inline=False)
    yl -= h + 0.04
    yr -= h + 0.04
    yl = sh.paragraph(xl, yl, colw, T("plan.s8_tip_note"), fs=6.2, color=MUTED)
    yr = sh.paragraph(xr_, yr, colw, T("plan.s8_stack_note"), fs=6.2, color=MUTED)
    y = min(yl, yr) - 0.03
    # ---- wire end (schematic) and tip spacer table ---------------------------------------------------
    yl = sh.heading(xl, y, T("plan.s8_end"), colw)
    yr = sh.heading(xr_, y, T("plan.s8_spacers"), colw)
    he = 1.32
    ax3, s3 = sh.view((xl, yl - he, xl + colw, yl), (-0.15, 1.45, -0.40, 0.62), valign="top", halign="left")
    ax3.plot([0.0, 1.35], [0.0, 0.0], color=INK, lw=2.2, zorder=4, solid_capstyle="butt")
    ax3.add_patch(Circle((0.40, 0.0), 0.085, fc="white", ec=INK, lw=1.3, zorder=6))
    ax3.plot([0.40], [0.0], "+", ms=5, color=INK, zorder=7)
    ax3.plot([0.40, 0.40], [0.09, 0.38], color=INK, lw=0.5)
    tag(ax3, (0.40, 0.40), T("plan.s8_vertex"), INK, 6.0, bold=True, va="bottom")
    ax3.plot([0.40, 0.40], [-0.10, -0.26], color=DIM, lw=0.5)
    ax3.plot([0.0, 0.0], [-0.04, -0.26], color=DIM, lw=0.5)
    dim(ax3, s3, (0.40, -0.22), (0.0, -0.22), mm(st.end_allow_m), off=0.0, fs=6.4, ext=False, inline=False)
    tail = "\n".join(wrap(T("plan.s8_tail"), 0.38 * s3 - 0.04, 6.0))
    tag(ax3, (0.02, 0.15), tail, MUTED, 6.0, ha="left", va="bottom", bg=False, linespacing=1.15)
    tag(ax3, (1.35, 0.13), T("plan.s8_to_leg"), MUTED, 6.0, ha="right", va="bottom", bg=False)
    yl -= he + 0.03
    yl = sh.paragraph(xl, yl, colw, T("plan.s8_end_note") % (mm(st.end_allow_m), st.ins_factor), fs=6.2, color=MUTED)
    rows = [[T("plan.band"), T("plan.s8_h_l"), T("plan.s5_h_mark"), T("plan.sb_h_cutl")]]
    sw: Dict[int, str] = {}
    for bb in b.bands:
        for nm, ln, mk in ((T("plan.s8_r_d"), bb.cord_d, bb.marks_tie_d), (T("plan.s8_r_r"), bb.cord_r, bb.marks_tie_r)):
            rows.append(["%s %s" % (bb.name, nm), mm(ln), mm(mk), mm(ln + 0.06)])
            sw[len(rows) - 1] = ctx.cols[bb.name]
    yr = sh.table(xr_, yr, [colw * 0.34, colw * 0.22, colw * 0.22, colw * 0.22], rows, fs=6.4, row_h=0.17,
                  align=["l", "r", "r", "r"], swatches=sw)
    yr = sh.paragraph(xr_, yr - 0.03, colw, T("plan.s8_sp_note"), fs=6.2, color=MUTED)
    y = min(yl, yr) - 0.05
    # ---- cut list of the whole antenna ------------------------------------------------------------------
    y = sh.heading(PAD, y, T("plan.s8_all"), wfull)
    rows = [[T("plan.band"), T("plan.s8_c_driven"), T("plan.s8_c_refl"), T("plan.s8_c_spacer"),
             T("plan.s8_c_spacer_r"), T("plan.s8_c_jump"), T("plan.s8_c_total")]]
    sw = {}
    tot = 0.0
    for k, bb in enumerate(b.bands):
        jp = next((j for j in b.jumpers if j.lower == bb.name), None)
        wire = 2.0 * bb.driver_half_cut + bb.refl_cut + (2.0 * jp.cut if jp else 0.0)
        tot += wire
        rows.append([bb.name, mm(bb.driver_half_cut), mm(bb.refl_cut), mm(bb.cord_d + 0.06), mm(bb.cord_r + 0.06),
                     mm(jp.cut) if jp else "-", "%.2f" % wire])
        sw[k + 1] = ctx.cols[bb.name]
    rows.append([T("plan.s6_c_total"), "", "", "", "", "", "%.2f" % tot])
    y = sh.table(PAD, y, [0.6, 0.95, 0.9, 1.05, 1.05, 0.95, wfull - 5.5], rows, fs=6.4, row_h=0.18,
                 align=["l", "r", "r", "r", "r", "r", "r"], swatches=sw, bold_rows=[len(rows) - 1])
    y = sh.paragraph(PAD, y - 0.03, wfull, T("plan.s8_all_note") % (b.wire_total, 3), fs=6.2, color=MUTED)
    y -= 0.04
    y = sh.heading(PAD, y, T("plan.s8_notes"), wfull)
    sh.bullets(PAD, y, wfull, list(b.notes), fs=6.3)
    return sh


# ---------------------------------------------------------------------------
# Sheet: build sequence
# ---------------------------------------------------------------------------


def _ref_sheets(ctx: Ctx, nums: Sequence[object]) -> str:
    """Text 'Sheet 5' / 'Sheets 3, 4' for the sheet numbers (or '8-12' ranges) in ``nums``."""
    if len(nums) == 1 and isinstance(nums[0], int):
        return ctx.T("plan.ref_one") % nums[0]
    return ctx.T("plan.ref_many") % ", ".join(str(n) for n in nums)


def _band_range(ctx: Ctx) -> str:
    a = ctx.first_band_sheet
    b = a + len(ctx.build.bands) - 1
    return "%d" % a if a == b else "%d-%d" % (a, b)


def _mini_marks(ax, ctx: Ctx) -> None:
    L = ctx.build.spreader_len
    ax.add_patch(Rectangle((0.0, -0.09), L, 0.18, fc=SPR_IN, ec=SPR, lw=0.9, zorder=3))
    ax.add_patch(Rectangle((0.0, -0.09), ctx.st.root_insert_m, 0.18, fc="#5d6f82", ec=SPR, lw=0.9, zorder=3.5))
    for bb in ctx.build.bands:
        ax.plot([bb.marks_front] * 2, [-0.22, 0.22], color=ctx.cols[bb.name], lw=1.6, zorder=6)
    ax.plot([ctx.mark(ctx.rc)] * 2, [-0.22, 0.22], color=CORD, lw=1.6, zorder=6)


def _mini_post(ax, ctx: Ctx) -> None:
    b = ctx.build
    z0 = b.post_top - b.post_len
    ax.add_patch(Rectangle((-0.03, z0), 0.06, b.post_len, fc="#cfd8e0", ec=SPR, lw=0.8, zorder=3))
    ax.add_patch(Rectangle((-0.30, -0.012), 0.60, 0.024, fc="#2f3b49", ec="#1d2631", lw=0.7, zorder=5))
    for nm, z in b.feed_levels:
        for sg in (-1, 1):
            ax.plot([sg * 0.03, sg * 0.20], [z, z], color=ctx.cols[nm], lw=1.6, zorder=6)
            dot(ax, (sg * 0.03, z), INK, 2.6, fill=False)
    ax.plot([-0.06, 0.06], [b.post_top, b.post_top], color=CORD, lw=2.2, zorder=6)


def _mini_cords(ax, ctx: Ctx) -> None:
    R, c, rc = ctx.R, ctx.st.bow_c, ctx.rc
    b = ctx.build
    xs = np.linspace(0.0, R, 60)
    spreader_line(ax, np.column_stack([xs, c * xs ** 2]), 2.4)
    ax.add_patch(Rectangle((-0.03, b.post_top - b.post_len), 0.06, b.post_len, fc="#cfd8e0", ec=SPR, lw=0.7,
                           zorder=3))
    ax.plot([0, rc], [b.post_top, ctx.z_bow(rc)], color=CORD, lw=1.3, zorder=6)
    dot(ax, (rc, ctx.z_bow(rc)), CORD, 3.0)


def _mini_wires(ax, ctx: Ctx) -> None:
    plan_frame(ax, ctx, labels=False, ties=False, width=1.8)
    for bb in ctx.build.bands[1:]:
        plan_band(ax, ctx, bb, lw=0.6, only_color="#c4ccd4", z=3.0)
    plan_band(ax, ctx, ctx.build.bands[0], lw=1.6, z=7.0)


def _mini_feed(ax, ctx: Ctx) -> None:
    b = ctx.build
    z0 = b.post_top - b.post_len
    ax.add_patch(Rectangle((-0.03, z0), 0.06, b.post_len, fc="#cfd8e0", ec=SPR, lw=0.7, zorder=3))
    ax.add_patch(Rectangle((-0.22, -0.01), 0.44, 0.02, fc="#2f3b49", ec="#1d2631", lw=0.6, zorder=5))
    zc = b.feed_levels[0][1]
    for sg in (-1, 1):
        ax.plot([sg * 0.07, sg * 0.07], [z0 - 0.62, zc], color="#555555", lw=0.9, zorder=2)
        _coil(ax, sg * 0.07, z0 - 0.50, z0 - 0.20, 0.07, turns=6)
    for k in range(len(b.feed_levels) - 1):
        z1, z2 = b.feed_levels[k][1], b.feed_levels[k + 1][1]
        for sg in (-1, 1):
            ax.plot([sg * 0.10] * 2, [z1, z2], color="#2b3642", lw=1.4, zorder=6)
    ax.plot([0.0], [z0 - 0.64], "v", ms=4.5, color=INK, clip_on=False)


def _mini_raise(ax, ctx: Ctx) -> None:
    ax.plot([-1.0, 1.0], [0, 0], color=MUTED, lw=0.8)
    for k in range(-9, 10):
        ax.plot([k * 0.105, k * 0.105 - 0.07], [0, -0.09], color=MUTED, lw=0.5)
    ax.plot([0, 0], [0, 0.95], color=SPR, lw=2.4, zorder=3)
    xs = np.linspace(-0.62, 0.62, 40)
    ax.plot(xs, 0.95 + 0.30 * (xs / 0.62) ** 2, color=SPR_IN, lw=3.0, solid_capstyle="round", zorder=4)
    ax.plot(xs, 0.95 + 0.30 * (xs / 0.62) ** 2, color=SPR, lw=1.0, zorder=4.1)
    ax.add_patch(Rectangle((0.52, 0.12), 0.40, 0.26, fc="white", ec=INK, lw=0.9, zorder=5))
    tag(ax, (0.72, 0.25), ctx.T("fig.swr"), INK, 6.0, bold=True, bg=False)
    ax.plot([0.0, 0.52], [0.30, 0.25], color="#555555", lw=0.8)


def _sheet_sequence(ctx: Ctx, num: int) -> Sheet:
    T = ctx.T
    sh = Sheet(ctx, num, T("plan.s2_title"), T("plan.s2_sub"))
    wfull = SW - 2 * PAD
    gap = 0.14
    cw = (wfull - 2 * gap) / 3.0
    ch = (TOP - BOT - 0.16 - 2 * gap) / 3.0
    R = ctx.R
    z0 = ctx.build.post_top - ctx.build.post_len
    ztop = max(ctx.build.post_top, ctx.z_bow(R))
    band_ref = _band_range(ctx)
    last = ctx.total
    panels = [
        ("marks", _mini_marks, (-0.1, ctx.build.spreader_len + 0.1, -0.7, 0.7), [5]),
        ("hub", _mini_post, (-0.55, 0.55, z0 - 0.08, ctx.build.post_top + 0.08), [3, 4]),
        ("spreaders", None, (-1.25 * R, 1.25 * R, -1.25 * R, 1.25 * R), [3]),
        ("cords", _mini_cords, (-0.25, R + 0.25, -0.35, ztop + 0.15), [6]),
        ("frame", None, (-1.25 * R, 1.25 * R, -1.25 * R, 1.25 * R), [7]),
        ("wires", _mini_wires, (-1.25 * R, 1.25 * R, -1.25 * R, 1.25 * R), [band_ref]),
        ("tips", None, (-0.70, 1.00, -0.95, 0.95), [last]),
        ("feed", _mini_feed, (-0.50, 0.50, z0 - 0.70, ctx.build.post_top + 0.08), [4]),
        ("raise", _mini_raise, (-1.0, 1.0, -0.15, 1.35), [band_ref]),
    ]
    for i, (key, fn, ext, refs) in enumerate(panels):
        col, row = i % 3, i // 3
        x0 = PAD + col * (cw + gap)
        y1 = TOP - 0.02 - row * (ch + gap)
        sh.panel(x0, y1 - ch, x0 + cw, y1)
        sh.bg.add_patch(Circle((x0 + 0.20, y1 - 0.19), 0.115, fc=DIM, ec="none", zorder=3))
        sh.text(x0 + 0.20, y1 - 0.19, str(i + 1), 8.6, "white", bold=True, ha="center", va="center", zorder=4)
        ttl = T("plan.s2_t_" + key)
        tfs = 7.8
        while tfs > 6.2 and _tw(ttl, tfs, True) > cw - 0.50:
            tfs -= 0.2
        sh.text(x0 + 0.38, y1 - 0.19, ttl, tfs, INK, bold=True, va="center")
        ax, s = sh.view((x0 + 0.06, y1 - 0.40 - 1.55, x0 + cw - 0.06, y1 - 0.40), ext)
        if key == "spreaders":
            plan_frame(ax, ctx, labels=False, ties=False, width=2.0)
            for k, a in enumerate(SPREADER_ANGLES):
                u, v = uv(1.14 * R * math.cos(math.radians(a)), 1.14 * R * math.sin(math.radians(a)))
                tag(ax, (u, v), "S%d" % (k + 1), INK, 5.8, bold=True, bg=False)
        elif key == "frame":
            plan_frame(ax, ctx, labels=False, ties=True, width=2.0)
        elif key == "tips":
            _tip_detail(ax, s, ctx, labels=False)
        else:
            fn(ax, ctx)
        sh.paragraph(x0 + 0.10, y1 - 0.40 - 1.55 - 0.06, cw - 0.20, T("plan.s2_c_" + key), fs=6.5)
        sh.text(x0 + cw - 0.10, y1 - ch + 0.07, _ref_sheets(ctx, refs), 6.2, DIM, bold=True, ha="right",
                va="bottom")
    return sh


# ---------------------------------------------------------------------------
# Public interface
# ---------------------------------------------------------------------------


def plan_sheet_count(build: Build) -> int:
    """Number of sheets of the set: seven general sheets, one per band and the details sheet."""
    return 8 + len(build.bands)


def plan_index(build: Build, lang: str = "en") -> List[Tuple[str, str, str]]:
    """``(key, title, use)`` of every sheet in order, without drawing anything; ``use`` says what the sheet is for."""
    if not build.bands:
        return []

    def T(key: str) -> str:
        return tr(lang, key)

    rows = [("plan_%02d" % (k + 1), T("plan.s%d_title" % (k + 1)), T("plan.use_" + name))
            for k, name in enumerate(("assembly", "sequence", "hub", "post", "marks", "cords", "frame"))]
    for k, bb in enumerate(build.bands):
        rows.append(("plan_%02d" % (8 + k), T("plan.sb_title") % bb.name, T("plan.use_band")))
    total = plan_sheet_count(build)
    rows.append(("plan_%02d" % total, T("plan.s8_title"), T("plan.use_details")))
    return rows


@plot_locked
def make_plans(design: Design, build: Build, outdir: str, lang: str = "en") -> List[Tuple[str, str, str]]:
    """Draw the construction sheets and write them as PNG files into ``outdir``.

    Returns the list of ``(key, path, title)`` in sheet order; the keys are ``plan_01``, ``plan_02``, ...
    Nothing is drawn (an empty list is returned) when the build has no band."""
    if not build.bands:
        return []
    os.makedirs(outdir, exist_ok=True)
    total = plan_sheet_count(build)
    ctx = Ctx(design, build, lang, band_colors(design), total=total, first_band_sheet=8)
    makers = [_sheet_assembly, _sheet_sequence, _sheet_hub, _sheet_post, _sheet_marks, _sheet_cords, _sheet_frame]
    out: List[Tuple[str, str, str]] = []
    for k, fn in enumerate(makers):
        out.append(_save_sheet(fn(ctx, k + 1), outdir, k + 1))
    for k, bb in enumerate(build.bands):
        out.append(_save_sheet(_sheet_band(ctx, 8 + k, bb, k + 1), outdir, 8 + k))
    out.append(_save_sheet(_sheet_details(ctx, total), outdir, total))
    return out


def _save_sheet(sh: Sheet, outdir: str, num: int) -> Tuple[str, str, str]:
    key = "plan_%02d" % num
    path = sh.save(os.path.join(outdir, "hexbeam_%s.png" % key))
    return key, path, sh.title
