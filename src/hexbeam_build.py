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
hexbeam_build.py - Construction data for the Hexbeam Studio toolkit.

Turns the optimised geometry into everything needed to BUILD the antenna:

  * wire cut lengths (driven halves, reflectors) with end allowances and the
    insulation factor, leg by leg, and the marks along every spreader;
  * lengths of every supporting element: six spreaders, the centre post,
    support cords, perimeter cords, tip spacers;
  * a purchase plan that maps the required pieces onto commercial stock
    lengths (cut optimisation, waste and number of pieces to buy).

All lengths are in metres unless the name says otherwise.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import Dict, Iterator, List, Optional, Tuple

from i18n import tr
from hexbeam_core import (Design, bow_arc, bow_z, driver_halves, feed_levels,
                          leg_lengths, reflector_path, vertex_z)


# ---------------------------------------------------------------------------
# Data classes
# ---------------------------------------------------------------------------


@dataclass
class BandBuild:
    name: str
    f_lo: float
    f_hi: float
    f_mid: float
    z: float                         # band stack offset above the bowed spreader surface
    ra: float
    rr: float
    yt_d: float
    yt_r: float
    gap: float
    driver_legs: List[float]         # tip->apex, apex->feed (NEC lengths)
    driver_half_nec: float
    driver_half_cut: float           # per half, with allowances and insulation
    refl_legs: List[float]           # tip->knee, knee->knee (or ->hub), ...
    refl_nec: float
    refl_cut: float
    spacer_len: float                # distance between the driven tip and the reflector tip (3-D)
    marks_front: float               # driver apex, distance along the spreader
    marks_side_d: float              # driver tip
    marks_side_r: float              # reflector tip
    marks_rear: float                # reflector knee
    drop_front: float                # standoff between spreader and wire plane
    drop_side_d: float
    drop_side_r: float
    drop_rear: float
    dz: float = 0.0                  # vertical distance to the band below it in the stack (0 = the lowest)
    tie_d_r: float = 0.0             # horizontal radius where the driven-tip cord meets the spreader S2/S5
    tie_r_r: float = 0.0             # same for the reflector-tip cord
    marks_tie_d: float = 0.0         # distance along the spreader (from its inner end) to that point, driven
    marks_tie_r: float = 0.0         # same for the reflector
    cord_d: float = 0.0              # straight length of the driven-tip cord (tip -> spreader)
    cord_r: float = 0.0              # straight length of the reflector-tip cord


@dataclass
class BusJumper:
    """Vertical feed-bus wire joining the feed points of two adjacent bands."""
    lower: str
    upper: str
    length: float                    # NEC length (one wire)
    cut: float                       # cut length with allowances and insulation


@dataclass
class SupportItem:
    name: str
    qty: int
    length: float
    note: str = ""
    kind: str = ""                   # spreader / post / cord / perimeter / tipcord


@dataclass
class PurchaseLine:
    item: str
    stock: str          # e.g. "6.0 m"
    qty: int
    cuts: str           # human readable cutting plan
    waste_pct: float


@dataclass
class Build:
    bands: List[BandBuild] = field(default_factory=list)
    items: List[SupportItem] = field(default_factory=list)
    purchase: List[PurchaseLine] = field(default_factory=list)
    spreader_len: float = 0.0
    r_out: float = 0.0
    post_len: float = 0.0
    post_top: float = 0.0
    turn_radius: float = 0.0
    wire_total: float = 0.0
    feed_levels: List[Tuple[str, float]] = field(default_factory=list)
    jumpers: List[BusJumper] = field(default_factory=list)
    hardware: List[Tuple[str, int, str]] = field(default_factory=list)
    notes: List[str] = field(default_factory=list)


def tip_tie(tip, prev, c: float):
    """Where the cord of a wire tip meets the side spreader.

    The cord is the straight continuation of the last leg of the conductor (``prev`` -> ``tip``) in the
    horizontal plane, up to the axis of the side spreader S2 (the plane x = 0; S5 is its mirror image).
    Returns ``(radius, length)``: the horizontal radius of the point on the spreader and the straight
    length of the cord from the tip to the spreader surface at that point (3-D).  When the leg runs
    parallel to the spreader or away from it the cord falls back to the shortest way to the spreader."""
    dx, dy = tip[0] - prev[0], tip[1] - prev[1]
    t = -tip[0] / dx if abs(dx) > 1e-9 else -1.0
    r = tip[1] + t * dy if t > 0.0 else tip[1]
    dz = tip[2] - bow_z(r, c)
    return r, math.sqrt(tip[0] ** 2 + (r - tip[1]) ** 2 + dz ** 2)


# ---------------------------------------------------------------------------
# Cut optimisation
# ---------------------------------------------------------------------------


def pack(pieces: List[float], stock: float, kerf: float = 0.004
         ) -> List[List[float]]:
    """First-fit-decreasing packing of pieces onto bars of length `stock`."""
    bins: List[List[float]] = []
    free: List[float] = []
    for p in sorted(pieces, reverse=True):
        for i, f in enumerate(free):
            if p + kerf <= f + 1e-9:
                bins[i].append(p)
                free[i] -= p + kerf
                break
        else:
            bins.append([p])
            free.append(stock - p - kerf)
    return bins


def plan_stock(item: str, pieces: List[float], stocks: List[float],
               cuttable: bool = True, kerf: float = 0.004, lang: str = "es"
               ) -> Optional[PurchaseLine]:
    """
    Choose the commercial length that needs the least material.  When the
    pieces cannot be cut (telescopic poles, ready-made tubes) every piece
    gets its own bar of the smallest stock length that is long enough.
    """
    if not pieces:
        return None
    stocks = sorted(s for s in stocks if s > 0)
    longest = max(pieces)
    fit = [s for s in stocks if s + 1e-9 >= longest]
    if not fit:
        # No single stock is long enough: join two bars (sleeve / overlap)
        s = stocks[-1] if stocks else longest
        n = len(pieces) * int(math.ceil(longest / s))
        return PurchaseLine(item, tr(lang, "bld.joined") % (s, int(math.ceil(longest / s))),
                            n, tr(lang, "bld.needs_joint") % longest, 0.0)
    if not cuttable:
        s = fit[0]
        n = len(pieces)
        waste = 100.0 * (n * s - sum(pieces)) / (n * s)
        return PurchaseLine(item, "%.2f m" % s, n,
                            tr(lang, "bld.one_per_bar") % longest, waste)
    best = None
    for s in fit:
        bins = pack(pieces, s, kerf)
        tot = len(bins) * s
        key = (tot, len(bins))
        if best is None or key < best[0]:
            best = (key, s, bins)
    _, s, bins = best
    n = len(bins)
    plans = []
    seen: Dict[str, int] = {}
    for b in bins:
        key = " + ".join("%.3f" % x for x in sorted(b, reverse=True))
        seen[key] = seen.get(key, 0) + 1
    for key, cnt in seen.items():
        plans.append("%dx [%s]" % (cnt, key))
    waste = 100.0 * (n * s - sum(pieces)) / (n * s)
    return PurchaseLine(item, "%.2f m" % s, n, "; ".join(plans), waste)


MAX_MIXES = 200      # roll mixes of one total length tried before moving to the next total


def _mixes(size: List[int], total: int, first: int = 0) -> Iterator[List[int]]:
    """Every way to reach `total` as a multiset of roll sizes (counts per size),
    at most MAX_MIXES of them."""
    budget = [MAX_MIXES]

    def walk(k: int, left: int, counts: List[int]) -> Iterator[List[int]]:
        if budget[0] <= 0:
            return
        if left == 0:
            budget[0] -= 1
            yield counts + [0] * (len(size) - len(counts))
            return
        if k >= len(size):
            return
        for n in range(left // size[k], -1, -1):
            yield from walk(k + 1, left - n * size[k], counts + [n])

    yield from walk(first, total, [])


def _fits_rolls(pieces: List[float], rolls: List[float]) -> bool:
    """True when every piece can be cut from the given rolls (no piece spans two rolls):
    best-fit decreasing, so a positive answer is always a real cutting plan."""
    free = sorted(rolls)
    for p in sorted(pieces, reverse=True):
        fit = [k for k, f in enumerate(free) if f + 1e-9 >= p]
        if not fit:
            return False
        k = min(fit, key=lambda i: free[i])
        free[k] -= p
    return True


def plan_rolls(item: str, need_m: float, rolls: List[float],
               longest_piece: float = 0.0, note: str = "", lang: str = "es",
               pieces: Optional[List[float]] = None) -> Optional[PurchaseLine]:
    """Cheapest combination of rolls (any mix of any number of sizes) >= need, with
    at least one roll as long as the longest piece.  Minimal total length first,
    then the fewest rolls; exact dynamic programming on a 0.1 m grid.

    With ``pieces`` (the lengths to cut) the mix must also be a real cutting plan: a
    piece cannot span two rolls, so the cheapest mix that holds every piece is chosen
    (the longest piece then sets the roll that must be long enough)."""
    rolls = sorted({r for r in rolls if r > 0})
    if not rolls or need_m <= 0:
        return None
    if pieces:
        longest_piece = max(pieces)
    grid = 10
    size = [int(round(r * grid)) for r in rolls]
    need = int(math.ceil(need_m * grid - 1e-6))
    forced = [None]
    if longest_piece:
        forced = [k for k, r in enumerate(rolls) if r + 1e-9 >= longest_piece]
        if not forced:
            n = int(math.ceil(need_m / rolls[-1]))
            return PurchaseLine(item, tr(lang, "bld.roll") % rolls[-1], n, note, 0.0)
    top = need + (2 if pieces else 1) * max(size)
    inf = 1 << 30
    cnt = [inf] * (top + 1)          # fewest rolls whose lengths add up to exactly s
    last = [-1] * (top + 1)          # last roll size index of that combination
    cnt[0] = 0
    for s in range(1, top + 1):
        for k, w in enumerate(size):
            if w <= s and cnt[s - w] + 1 < cnt[s]:
                cnt[s], last[s] = cnt[s - w] + 1, k

    def mix(total: int) -> List[int]:
        counts = [0] * len(rolls)
        while total > 0:
            counts[last[total]] += 1
            total -= size[last[total]]
        return counts

    if pieces:
        for s in range(need, top + 1):
            if cnt[s] == inf:
                continue
            tried = 0
            for counts in [mix(s)] + sorted(_mixes(size, s), key=sum):
                tried += 1
                if tried > MAX_MIXES:
                    break
                if _fits_rolls(pieces, [r for r, n in zip(rolls, counts) for _ in range(n)]):
                    desc = " + ".join("%dx %g m" % (n, r) for r, n in zip(rolls, counts) if n)
                    return PurchaseLine(item, desc, sum(counts), note, 100.0 * (s - need_m * grid) / s)
        n = len(pack(pieces, rolls[-1], 0.0))      # no mix of the allowed sizes fits: largest rolls only
        return PurchaseLine(item, tr(lang, "bld.roll") % rolls[-1], n, note, 0.0)
    best = None
    for f in forced:
        base = 0 if f is None else size[f]
        extra = max(0, need - base)
        s = next((x for x in range(extra, top + 1) if cnt[x] < inf), None)
        if s is None:
            continue
        key = (base + s, cnt[s] + (f is not None))
        if best is None or key < best[0]:
            best = (key, f, s)
    if best is None:
        n = int(math.ceil(need_m / rolls[-1]))
        return PurchaseLine(item, tr(lang, "bld.roll") % rolls[-1], n, note, 0.0)
    (total, qty), f, s = best
    counts = mix(s)
    if f is not None:
        counts[f] += 1
    desc = " + ".join("%dx %g m" % (n, r) for r, n in zip(rolls, counts) if n)
    return PurchaseLine(item, desc, qty, note, 100.0 * (total - need_m * grid) / total)


# ---------------------------------------------------------------------------
# Main builder
# ---------------------------------------------------------------------------


def make_build(design: Design, lang: str = "es") -> Build:
    st = design.settings
    out = Build()
    bands = [b for b in design.active_bands() if b.name in design.params]
    if not bands:
        return out
    c = st.bow_c
    r0 = st.hub_offset_m
    a0 = bow_arc(r0, c)

    def mark(r: float) -> float:
        """Distance from the inner end of the spreader tube to radius r."""
        return st.root_insert_m + bow_arc(r, c) - a0

    r_att_max = 0.0
    spacing: Dict[str, float] = {}               # actual vertical distance to the band below
    below = None
    for b in sorted(bands, key=lambda x: design.params[x.name].z):
        z_b = design.params[b.name].z
        spacing[b.name] = 0.0 if below is None else z_b - below
        below = z_b
    for b in bands:
        p = design.params[b.name]
        plus, _ = driver_halves(p, st)
        legs_d = leg_lengths(plus)
        half_nec = sum(legs_d)
        half_cut = half_nec * st.ins_factor + 2.0 * st.end_allow_m
        rp = reflector_path(p, st)
        legs_r = leg_lengths(rp)
        ref_nec = sum(legs_r)
        ref_cut = ref_nec * st.ins_factor + 2.0 * st.end_allow_m
        spacer = math.dist(plus[0], rp[0])      # driven tip -> reflector tip (3-D)
        tie_d, cord_d = tip_tie(plus[0], plus[1], c)      # cords continue the conductors up to the spreader
        tie_r, cord_r = tip_tie(rp[0], rp[1], c)
        bb = BandBuild(
            name=b.name, f_lo=b.f_lo, f_hi=b.f_hi, f_mid=b.f_mid, z=p.z,
            ra=p.ra, rr=p.rr, yt_d=p.yt_d, yt_r=p.yt_r, gap=p.gap,
            driver_legs=legs_d, driver_half_nec=half_nec, driver_half_cut=half_cut,
            refl_legs=legs_r, refl_nec=ref_nec, refl_cut=ref_cut,
            spacer_len=spacer,
            marks_front=mark(p.ra), marks_side_d=mark(p.yt_d),
            marks_side_r=mark(p.yt_r), marks_rear=mark(p.rr),
            drop_front=vertex_z(st, p, p.ra) - bow_z(p.ra, c),
            drop_side_d=vertex_z(st, p, p.yt_d) - bow_z(p.yt_d, c),
            drop_side_r=vertex_z(st, p, p.yt_r) - bow_z(p.yt_r, c),
            drop_rear=vertex_z(st, p, p.rr) - bow_z(p.rr, c),
            dz=spacing[b.name],
            tie_d_r=tie_d, tie_r_r=tie_r, marks_tie_d=mark(tie_d), marks_tie_r=mark(tie_r),
            cord_d=cord_d, cord_r=cord_r,
        )
        out.bands.append(bb)
        r_att_max = max(r_att_max, p.ra, p.yt_d, p.yt_r, p.rr, tie_d, tie_r)
    out.bands.sort(key=lambda x: x.f_mid)

    # ---- support structure -------------------------------------------------
    out.r_out = r_att_max + st.tip_margin_m
    out.turn_radius = out.r_out + 0.05
    s_use = bow_arc(out.r_out, c) - a0
    out.spreader_len = s_use + st.root_insert_m
    out.feed_levels = feed_levels(design)
    z_max = max(z for _, z in out.feed_levels)
    out.post_top = z_max + st.post_top_m
    out.post_len = out.post_top + 0.20            # 0.20 m below the hub plate
    for (n0, z0), (n1, z1) in zip(out.feed_levels, out.feed_levels[1:]):
        ln = z1 - z0
        out.jumpers.append(BusJumper(n0, n1, ln, ln * st.ins_factor + 2.0 * st.end_allow_m))

    rc = st.cord_frac * out.r_out
    zc = bow_z(rc, c)
    cord = math.hypot(rc, out.post_top - zc) + 0.30
    per = out.r_out + 0.25                       # hexagon side = radius (+ knots)

    T = lambda k: tr(lang, k)  # noqa: E731
    out.items = [
        SupportItem(T("bld.spreader"), 6, out.spreader_len,
                    T("bld.spreader_note") % (st.root_insert_m, st.tip_margin_m), "spreader"),
        SupportItem(T("bld.post"), 1, out.post_len, T("bld.post_note") % out.post_top, "post"),
        SupportItem(T("bld.cord"), 6, cord,
                    T("bld.cord_note") % (100 * st.cord_frac, rc), "cord"),
        SupportItem(T("bld.perimeter"), 6, per, T("bld.perimeter_note"), "perimeter"),
    ]
    for bb in out.bands:
        out.items.append(SupportItem("%s %s" % (T("bld.tipcord_d"), bb.name), 2, bb.cord_d + 0.06,
                                     T("bld.tipcord_note") % (bb.cord_d, 1000 * bb.marks_tie_d), "tipcord"))
        out.items.append(SupportItem("%s %s" % (T("bld.tipcord_r"), bb.name), 2, bb.cord_r + 0.06,
                                     T("bld.tipcord_note") % (bb.cord_r, 1000 * bb.marks_tie_r), "tipcord"))

    # ---- purchase plan -------------------------------------------------------
    wire_pieces: List[float] = []
    for bb in out.bands:
        wire_pieces += [bb.driver_half_cut, bb.driver_half_cut, bb.refl_cut]
    for j in out.jumpers:
        wire_pieces += [j.cut, j.cut]
    out.wire_total = sum(wire_pieces)
    pl = plan_rolls(T("bld.p_wire") % st.wire_dia_mm, out.wire_total * 1.03,
                    st.stock_wire_roll_m, max(wire_pieces) * 1.03,
                    T("bld.p_wire_note") % out.wire_total, lang, wire_pieces)
    if pl:
        out.purchase.append(pl)
    pl = plan_stock(T("bld.p_spreaders"), [out.spreader_len] * 6, st.stock_spreader_m,
                    st.spreader_cuttable, lang=lang)
    if pl:
        out.purchase.append(pl)
    pl = plan_stock(T("bld.p_post"), [out.post_len], st.stock_post_m, True, lang=lang)
    if pl:
        out.purchase.append(pl)
    cord_pieces = [cord] * 6 + [per] * 6 + [L + 0.06 for bb in out.bands
                                           for L in (bb.cord_d, bb.cord_d, bb.cord_r, bb.cord_r)]
    cord_total = sum(cord_pieces)
    pl = plan_rolls(T("bld.p_cord"), cord_total * 1.10,
                    st.stock_cord_roll_m, 0.0,
                    T("bld.p_cord_note") % (
                        cord_total * 1.10, 6 * cord, 6 * per,
                        sum(2 * (bb.cord_d + bb.cord_r + 0.12) for bb in out.bands)), lang, cord_pieces)
    if pl:
        out.purchase.append(pl)

    nb = len(out.bands)
    out.hardware = [
        (T("bld.hw_terminals"), 6 * nb, T("bld.hw_terminals_note")),
        (T("bld.hw_ubolts"), 12, T("bld.hw_ubolts_note")),
        (T("bld.hw_guides"), 6 * nb + 2 * nb, T("bld.hw_guides_note")),
        (T("bld.hw_choke"), 1, T("bld.hw_choke_note")),
        (T("bld.hw_hub"), 1, T("bld.hw_hub_note") % (1000 * st.hub_offset_m)),
    ]
    out.notes = [
        T("bld.note_trim"),
        T("bld.note_ins") % (st.ins_factor, T("opt.wire." + st.wire_preset)),
        T("bld.note_planes"),
        T("bld.note_marks"),
    ]
    return out


# ---------------------------------------------------------------------------
# CSV export
# ---------------------------------------------------------------------------


def cutlist_rows(build: Build, lang: str = "es") -> List[List[str]]:
    T = lambda k: tr(lang, k)  # noqa: E731
    rows = [[T("bld.csv_item"), T("bld.csv_band"), T("bld.csv_qty"), "length_m", "length_mm",
             T("bld.csv_note")]]
    for bb in build.bands:
        rows.append([T("bld.driven_half"), bb.name, "2", "%.3f" % bb.driver_half_cut,
                     "%.0f" % (1000 * bb.driver_half_cut),
                     T("bld.legs") % " + ".join("%.3f" % x for x in bb.driver_legs)])
        rows.append([T("bld.reflector"), bb.name, "1", "%.3f" % bb.refl_cut,
                     "%.0f" % (1000 * bb.refl_cut),
                     T("bld.legs") % " + ".join("%.3f" % x for x in bb.refl_legs)])
        for key, ln, mk in (("bld.tipcord_d", bb.cord_d, bb.marks_tie_d), ("bld.tipcord_r", bb.cord_r, bb.marks_tie_r)):
            rows.append([T(key), bb.name, "2", "%.3f" % (ln + 0.06), "%.0f" % (1000 * (ln + 0.06)),
                         T("bld.tipcord_note") % (ln, 1000 * mk)])
    for j in build.jumpers:
        rows.append([T("bld.jumper"), "%s-%s" % (j.lower, j.upper), "2", "%.3f" % j.cut,
                     "%.0f" % (1000 * j.cut), T("bld.jumper_note") % j.length])
    for it in build.items:
        if it.kind == "tipcord":
            continue
        rows.append([it.name, "", str(it.qty), "%.3f" % it.length,
                     "%.0f" % (1000 * it.length), it.note])
    return rows
