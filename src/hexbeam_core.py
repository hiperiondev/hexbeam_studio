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
hexbeam_core.py - Core of the Hexbeam Studio toolkit.

Contents
--------
* Band database, wire/ground presets and the project data model.
* Parametric hexbeam geometry (driven element "M", reflector "U" or "W",
  nested multi-band layout, bowed spreaders) and the NEC-2 deck generator.
  Wire vertices follow the bowed spreader surface (conformal layout) with a
  vertical stack pitch between bands; an alternative flat mode puts every band in
  one horizontal plane.
* nec2c runner and output parser (feed-point impedance and radiation pattern).
* Band evaluator (VSWR sweep, gain, front-to-back, take-off angle).

Feed-zone meshing: the source gap, the tapered wires that approach it and the
vertical feed conductors are segmented with one common, scale-aware length
(``Settings.feed_zone_h_m``, never finer than 8 wire radii, the NEC-2 thin-wire limit).
The taper segments grow geometrically away from the feed so that neighbouring
segments never differ by more than a factor of two.

Geometry validation looks at the physical conductors (``build_wires(..., mesh=False)``)
for connectivity and clearances, so its verdict does not depend on the segmentation
scale, and at the meshed wires only for the junction segment-length ratio.

Complete structure and symmetry: the antenna is mirror symmetric about the X-Z plane
(y -> -y).  ``build_half_wires`` generates the y >= 0 half, ``build_wires`` the whole
structure (half + mirror image, every wire explicit).  The feed gap is the two
half-gap wires that meet on the symmetry plane; the voltage source sits on the
segment next to the plane.  For the simulations the deck can carry only the half plus
a ``GX`` reflection card: nec2c then solves the same complete structure
(``TOTAL SEGMENTS`` is the full count) with half the unknowns, about 2.5 times faster
for identical results.  ``symmetry_ok`` verifies that on the installed nec2c.

The geometry convention (top view, units in metres):

    +X  = direction of maximum radiation (front, driven element side)
    +Y  = left, +Z = up.  The hub is at the origin.
    Six spreaders at azimuth +30, +90, +150, -150, -90, -30 degrees.

    driven element  : tip(+gap/2, +yt_d) -> apex(ra @ +30 deg) -> feed(0, +fg/2)
                      and the mirror image for the other half  ("M" shape)
    reflector (U)   : tip(-gap/2, +yt_r) -> knee(rr @ +150 deg) ->
                      knee(rr @ -150 deg) -> tip(-gap/2, -yt_r)
    reflector (W)   : same, but the two knees are joined through a vertex placed
                      behind the hub (x = -hub_offset), clear of the feed wires.

Heights: a vertex attached to a spreader at horizontal radius r sits at
z = c * r^2 + stack offset of its band (conformal mode) above the hub plane.

License: GNU GPL v3 or later.  Author: Emiliano Gonzalez - LU3VEA.
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import MISSING, dataclass, field, asdict, fields, replace
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np

C0_MM = 299.792458  # speed of light, m * MHz

# ---------------------------------------------------------------------------
# Band database (IARU Region 2 limits, MHz).  "seg" is the default segment
# of the band the optimiser tries to cover (the whole band when it is narrow).
# ---------------------------------------------------------------------------
BAND_DB: Dict[str, Dict[str, float]] = {
    "40m": {"lo": 7.000, "hi": 7.300, "seg_lo": 7.000, "seg_hi": 7.200},
    "30m": {"lo": 10.100, "hi": 10.150, "seg_lo": 10.100, "seg_hi": 10.150},
    "20m": {"lo": 14.000, "hi": 14.350, "seg_lo": 14.000, "seg_hi": 14.350},
    "17m": {"lo": 18.068, "hi": 18.168, "seg_lo": 18.068, "seg_hi": 18.168},
    "15m": {"lo": 21.000, "hi": 21.450, "seg_lo": 21.000, "seg_hi": 21.450},
    "12m": {"lo": 24.890, "hi": 24.990, "seg_lo": 24.890, "seg_hi": 24.990},
    "10m": {"lo": 28.000, "hi": 29.700, "seg_lo": 28.000, "seg_hi": 29.000},
    "6m": {"lo": 50.000, "hi": 54.000, "seg_lo": 50.000, "seg_hi": 52.000},
}

# Wire presets.  "ins" is the multiplier applied to the NEC (bare wire) length to
# obtain the physical cut length of insulated wire (insulation lowers the
# resonant frequency, so insulated wire is cut slightly shorter).
WIRE_PRESETS: Dict[str, Dict[str, float]] = {
    "Copper bare": {"sigma": 5.8e7, "ins": 1.000},
    "Copper, thin PVC": {"sigma": 5.8e7, "ins": 0.990},
    "Copper, thick PVC / PE": {"sigma": 5.8e7, "ins": 0.980},
    "Copper-clad steel (CCS)": {"sigma": 4.0e6, "ins": 0.990},
    "Stainless steel": {"sigma": 1.4e6, "ins": 1.000},
    "Aluminium": {"sigma": 3.5e7, "ins": 1.000},
}

# Ground presets (relative permittivity, conductivity S/m).
GROUND_PRESETS: Dict[str, Tuple[float, float]] = {
    "Poor": (5.0, 0.001),
    "Average": (13.0, 0.005),
    "Good": (20.0, 0.0303),
    "Sea water": (80.0, 5.0),
}

NULL_DB = -100.0        # nec2c prints numerical zeros (-199 dB, -999.99 dB) where a field vanishes
                        # (the horizon over ground): such samples are not gains and are never used
NULL_PRINT_DB = -999.99  # value stored for those samples
INTERP_SPAN_DB = 20.0   # the peak refinement ignores neighbours further below the peak than this
FEED_H_MIN_M = 0.005    # smallest feed-zone segment length ever generated
THIN_WIRE_RATIO = 8.0   # NEC-2 thin-wire kernel: segment length >= 8 wire radii, so the feed zone never
                        # gets finer than this however large the segmentation scale is
TAPER_GROWTH = 2.0      # length ratio of consecutive taper segments (away from the feed)
MESH_NEAR_FACTOR = 2.0  # segment length <= factor x distance to the nearest unconnected wire / scale
MESH_GRADE = 2.0        # length ratio between neighbouring segments of a wire (never exceeded)
SPREADER_ANGLES = (30.0, 90.0, 150.0, -150.0, -90.0, -30.0)
JSON_VERSION = 3
C30 = math.cos(math.radians(30.0))
S30 = 0.5

# ---------------------------------------------------------------------------
# Data model
# ---------------------------------------------------------------------------


@dataclass
class Band:
    """A band the antenna must cover (objective segment in MHz)."""
    name: str
    f_lo: float
    f_hi: float
    weight: float = 1.0
    active: bool = True

    @property
    def f_mid(self) -> float:
        return 0.5 * (self.f_lo + self.f_hi)

    @property
    def lam(self) -> float:
        return C0_MM / self.f_mid


@dataclass
class BandParams:
    """Free geometric parameters of one band (metres)."""
    ra: float      # radius of the driven-element apex on the +-30 deg spreaders
    yt_d: float    # |y| of the driven-element tips (side spreaders)
    rr: float      # radius of the reflector knees on the +-150 deg spreaders
    yt_r: float    # |y| of the reflector tips
    gap: float     # tip-to-tip spacing between driven and reflector tips
    z: float = 0.0  # conformal: stack offset of the band; flat: height of its plane (m)
    dz: float = 0.0  # vertical spacing to the next higher-frequency band of the stack (m);
                     # 0 = ``Settings.stack_pitch_m``.  A free variable of the optimiser, ``z`` follows
                     # from it (``assign_heights``); the highest-frequency band has none
    tuned: bool = False  # True once the optimiser has tuned the band together with the rest of the antenna;
                         # False for the empirical starting geometry.  A tuned band keeps its dimensions
                         # when the optimiser runs again; the others are searched from their starting point



@dataclass
class Settings:
    """Global project settings."""
    wire_dia_mm: float = 2.0
    wire_preset: str = "Copper, thin PVC"
    sigma: float = 5.8e7
    ins_factor: float = 0.990
    ground: str = "real"            # "free" | "real"
    ground_class: str = "Average"
    ground_eps: float = 13.0
    ground_sigma: float = 0.005
    hub_height_m: float = 10.0
    fast_ground_search: bool = False  # optimiser stage B over the reflection-coefficient ground (GN 0) instead
                                    # of the Sommerfeld ground: faster, the final polish and every report stay exact
    ground_rc: bool = False         # internal: write the ground as GN 0 (reflection coefficient) in the deck
    rmax_m: float = 0.0             # 0 = automatic (0.18 * lambda_lowest)
    bow_c: float = 0.04             # spreader bow: z = c * r^2
    refl_shape: str = "U"           # "U" (broadband) | "W" (classic)
    feed_gap_m: float = 0.04
    geometry_mode: str = "conformal"  # "conformal" (wires follow the bow) | "flat" (one plane per band)
    stack_pitch_m: float = 0.04     # conformal: smallest (and starting) vertical offset between consecutive
                                    # bands (= wire-to-wire spacing = length of one feed-bus section)
    stack_max_m: float = 0.10       # conformal: largest vertical offset between consecutive bands the
                                    # optimiser may use (it tunes every spacing between ``stack_pitch_m`` and this)
    feed_zone_h_m: float = 0.03     # segment length in the feed zone (source, taper, bus)
    min_z_step_m: float = 0.10      # flat mode only: minimum spacing between planes (also the starting one)
    z0: float = 50.0
    seg_per_lambda: float = 40.0
    final_scale: float = 2.0        # segmentation scale of the last polish, the final sweeps and the deck
    n_freq_opt: int = 5
    n_freq_final: int = 15
    pattern_step_deg: float = 10.0  # RP grid step (deg); the peak is refined by interpolation
    fb_target_db: float = 12.0
    swr_target: float = 1.5
    end_allow_m: float = 0.05       # extra wire per end for terminals / ties
    hub_offset_m: float = 0.06      # radial distance post axis -> spreader root
    tip_margin_m: float = 0.12      # spreader length beyond the outermost attachment
    root_insert_m: float = 0.15     # spreader length hidden inside the hub clamp
    cord_frac: float = 0.65         # support cord attaches at this fraction of the radius
    post_top_m: float = 0.40        # post height above the highest feed level
    spreader_cuttable: bool = False  # False = telescopic/fixed poles, True = tubes cut to size
    stock_spreader_m: List[float] = field(
        default_factory=lambda: [3.0, 3.5, 4.0, 4.5, 5.0, 6.0, 7.0, 8.0])
    stock_post_m: List[float] = field(
        default_factory=lambda: [1.0, 1.5, 2.0, 3.0, 4.0, 6.0])
    stock_wire_roll_m: List[float] = field(
        default_factory=lambda: [25.0, 50.0, 100.0])
    stock_cord_roll_m: List[float] = field(
        default_factory=lambda: [25.0, 50.0, 100.0])
    nec2c: str = ""
    jobs: int = 0                   # 0 = auto
    symmetry: bool = True           # simulate with the X-Z mirror (GX) card: same results, ~2.5x faster
    lang: str = "es"

    def apply_wire_preset(self, name: str) -> None:
        if name in WIRE_PRESETS:
            self.wire_preset = name
            self.sigma = WIRE_PRESETS[name]["sigma"]
            self.ins_factor = WIRE_PRESETS[name]["ins"]

    def apply_ground_class(self, name: str) -> None:
        if name in GROUND_PRESETS:
            self.ground_class = name
            self.ground_eps, self.ground_sigma = GROUND_PRESETS[name]


@dataclass
class Design:
    """A complete project: bands, per-band geometry and global settings."""
    bands: List[Band] = field(default_factory=list)
    params: Dict[str, BandParams] = field(default_factory=dict)
    settings: Settings = field(default_factory=Settings)

    def active_bands(self) -> List[Band]:
        return sorted([b for b in self.bands if b.active],
                      key=lambda b: b.f_mid)

    def seg_freq(self) -> float:
        """Frequency (MHz) that sets the NEC segment length of the whole structure:
        the highest band edge.  Every simulation of a design uses this one basis."""
        b = self.active_bands()
        return max(x.f_hi for x in b) if b else 0.0

    def to_json(self) -> str:
        settings = asdict(self.settings)
        settings.pop("ground_rc", None)          # internal flag of the optimiser, never part of a project
        data = {
            "version": JSON_VERSION,
            "bands": [asdict(b) for b in self.bands],
            "params": {k: asdict(v) for k, v in self.params.items()},
            "settings": settings,
        }
        return json.dumps(data, indent=2)

    @staticmethod
    def from_json(text: str) -> "Design":
        """Load a project.  Keys unknown to this version are ignored; band
        parameters that are incomplete are dropped (they are regenerated from the
        template).  A band saved without the ``tuned`` mark counts as tuned unless its
        dimensions are the starting geometry.  A project written by a newer version, or one
        holding a value of the wrong type or outside a closed choice, is rejected with
        ``ValueError``."""
        d = json.loads(text)
        if not isinstance(d, dict):
            raise ValueError("not a Hexbeam Studio project")
        try:
            version = int(d.get("version", JSON_VERSION))
        except (TypeError, ValueError):
            raise ValueError("bad project version %r" % (d.get("version"),)) from None
        if version > JSON_VERSION:
            raise ValueError("project version %s is newer than supported (%d)" % (
                d.get("version"), JSON_VERSION))
        for key, kind in (("bands", list), ("params", dict), ("settings", dict)):
            if not isinstance(d.get(key, kind()), kind):
                raise ValueError("project field %r is not a %s" % (key, kind.__name__))

        def number(v, what):
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                raise ValueError("project field %r is not a finite number" % what)
            return float(v)

        def typed(cls, raw):
            """The fields of ``cls`` present in ``raw``, each checked against its declared type."""
            out = {}
            for f in fields(cls):
                if f.name not in raw:
                    continue
                v, kind, what = raw[f.name], str(f.type), "%s.%s" % (cls.__name__, f.name)
                if kind == "float":
                    v = number(v, what)
                elif kind == "int":
                    if number(v, what) != int(v):
                        raise ValueError("project field %r is not an integer" % what)
                    v = int(v)
                elif kind == "bool":
                    if not isinstance(v, bool):
                        raise ValueError("project field %r is not true or false" % what)
                elif kind == "str":
                    if not isinstance(v, str):
                        raise ValueError("project field %r is not a text" % what)
                elif kind == "List[float]":
                    if not isinstance(v, list):
                        raise ValueError("project field %r is not a list" % what)
                    v = [number(x, what) for x in v]
                out[f.name] = v
            return out

        choices = {"ground": ("free", "real"), "refl_shape": ("U", "W"),
                   "ground_class": tuple(GROUND_PRESETS)}

        def required(cls):
            return {f.name for f in fields(cls)
                    if f.default is MISSING and f.default_factory is MISSING}

        des = Design()
        for b in d.get("bands", []):
            if not isinstance(b, dict):
                raise ValueError("band without name or limits")
            kb = typed(Band, b)
            if not required(Band) <= set(kb):
                raise ValueError("band without name or limits")
            des.bands.append(Band(**kb))
        for k, v in d.get("params", {}).items():
            if not isinstance(v, dict):
                continue
            kp = typed(BandParams, v)
            if required(BandParams) <= set(kp):
                des.params[k] = BandParams(**kp)
        st = Settings()
        for k, v in typed(Settings, d.get("settings", {})).items():
            if k == "ground_rc":          # set only by the optimiser on its private copy of the settings
                continue
            if k in choices and v not in choices[k]:
                raise ValueError("project field %r must be one of %s" % (k, ", ".join(choices[k])))
            setattr(st, k, v)
        des.settings = st
        untagged = [k for k, v in d.get("params", {}).items()
                    if k in des.params and isinstance(v, dict) and "tuned" not in v]
        if untagged:        # saved without the flag: the dimensions count as tuned unless they are the starting geometry
            template = initial_params(des)
            for k in untagged:
                t = template.get(k)
                des.params[k].tuned = t is None or not same_dimensions(des.params[k], t)
        return des


# Settings that shape the simulated structure, the ground, the wire, the segmentation or the
# frequency grid of a simulation.  The others (targets, stock lists, cut allowances, job
# count, language) only change how results are judged or presented.
SIMULATION_SETTINGS = (
    "wire_dia_mm", "sigma", "ground", "ground_eps", "ground_sigma", "hub_height_m", "bow_c",
    "refl_shape", "feed_gap_m", "geometry_mode", "stack_pitch_m", "min_z_step_m", "feed_zone_h_m",
    "hub_offset_m", "z0", "seg_per_lambda", "final_scale", "n_freq_final", "pattern_step_deg")
GROUND_SETTINGS = ("ground_eps", "ground_sigma", "hub_height_m")    # of no consequence in free space


def simulation_key(design: Design) -> str:
    """Text that changes whenever a result simulated from ``design`` would change: the
    limits of the active bands, their dimensions (not their ``tuned`` flag) and the settings of
    ``SIMULATION_SETTINGS``.  Two designs with the same key give the same simulation results."""
    st = asdict(design.settings)
    return json.dumps({
        "bands": [(b.name, b.f_lo, b.f_hi) for b in design.active_bands()],
        "params": {b.name: {k: v for k, v in asdict(design.params[b.name]).items() if k != "tuned"}
                   for b in design.active_bands() if b.name in design.params},
        "settings": {k: st[k] for k in SIMULATION_SETTINGS
                     if st["ground"] == "real" or k not in GROUND_SETTINGS},
    }, sort_keys=True)


def default_bands(names: List[str]) -> List[Band]:
    out = []
    for n in names:
        if n in BAND_DB:
            e = BAND_DB[n]
            out.append(Band(n, e["seg_lo"], e["seg_hi"]))
    return out


# ---------------------------------------------------------------------------
# Spreader / bow geometry helpers
# ---------------------------------------------------------------------------


def bow_z(r: float, c: float) -> float:
    """Height above the hub plane of the bowed spreader at horizontal radius r."""
    return c * r * r


def bow_arc(r: float, c: float) -> float:
    """Arc length of the parabola z = c r^2 from the hub (r=0) to radius r."""
    if c <= 1e-9:
        return r
    k = 2.0 * c
    return 0.5 * r * math.sqrt(1.0 + (k * r) ** 2) + math.asinh(k * r) / (2.0 * k)


def auto_rmax(bands: List[Band]) -> float:
    """Default maximum horizontal radius: 0.18 lambda of the lowest band
    (the U-shaped broadband reflector needs about 15 % more radius than the
    classic W shape, which fits in roughly 0.155 lambda)."""
    lam = max(b.lam for b in bands)
    return 0.180 * lam


def initial_params(design: Design) -> Dict[str, BandParams]:
    """
    Empirical starting geometry.  Every band is a scaled copy of a template
    derived from the published G3TXQ broadband hexbeam (radius proportional to
    wavelength; lowest band uses the full radius).
    """
    bands = design.active_bands()
    st = design.settings
    if not bands:
        return {}
    rmax = st.rmax_m if st.rmax_m > 0 else auto_rmax(bands)
    lam_max = max(b.lam for b in bands)
    out: Dict[str, BandParams] = {}
    for b in bands:
        rb = rmax * b.lam / lam_max
        if st.refl_shape == "W":
            rr = 0.80 * rb
        else:
            rr = 1.00 * rb
        out[b.name] = BandParams(ra=0.87 * rb, yt_d=0.93 * rb, rr=rr,
                                 yt_r=0.93 * rb, gap=0.185 * rb, z=0.0)
    assign_heights(design, out)
    return out


def same_dimensions(a: BandParams, b: BandParams) -> bool:
    """True when two bands have the same radii, tip distances and tip gap (to rounding)."""
    return all(math.isclose(getattr(a, n), getattr(b, n), rel_tol=1e-9, abs_tol=1e-12)
               for n in ("ra", "yt_d", "rr", "yt_r", "gap"))


def complete_params(design: Design, params: Optional[Dict[str, BandParams]] = None
                    ) -> Tuple[Dict[str, BandParams], List[str]]:
    """
    Independent copy of ``params`` (default: ``design.params``) in which every active band
    that has no dimensions yet gets the empirical starting geometry of ``initial_params``
    (scaled with the whole set of active bands).  The dimensions of every other band, the
    deactivated ones included, are copied as they are; only the stack heights are computed
    again, because a new band takes its place in the stack.  Returns the completed dictionary
    and the names of the bands that were added.
    """
    out = {k: replace(v) for k, v in (design.params if params is None else params).items()}
    added = [b.name for b in design.active_bands() if b.name not in out]
    if added:
        template = initial_params(design)
        for name in added:
            out[name] = template[name]
    assign_heights(design, out)
    return out, added


def assign_heights(design: Design, params: Dict[str, BandParams]) -> None:
    """
    Vertical position of every band (writes ``params[name].z`` and the effective
    ``params[name].dz`` in place, so the caller must own the BandParams objects).

    The bands form a stack from the highest frequency to the lowest; the spacing between
    two consecutive bands is the ``dz`` of the lower-frequency one, never smaller than the
    minimum of the geometry mode (``stack_pitch_m`` / ``min_z_step_m``).  The spacings are
    free variables of the optimiser, so the distance between any two band antennas is tuned
    together with the element lengths.

    conformal : highest frequency at offset 0, then every band ``dz`` above the previous one;
                every vertex then follows the bowed spreader surface (see ``vertex_z``).
    flat      : one horizontal plane per band at z = c * R_b^2 (R_b = rms attachment radius), at
                least ``dz`` above the plane of the band below it.
    """
    st = design.settings
    bands = [b for b in design.active_bands() if b.name in params]
    least = st.stack_pitch_m if st.geometry_mode != "flat" else st.min_z_step_m
    if st.geometry_mode != "flat":
        z = 0.0
        for k, b in enumerate(sorted(bands, key=lambda x: -x.f_mid)):
            p = params[b.name]
            p.dz = max(p.dz, least)
            if k:
                z += p.dz
            p.z = z
        return
    items = []
    for b in bands:
        p = params[b.name]
        rb = math.sqrt(0.25 * (p.ra ** 2 + p.yt_d ** 2 + p.rr ** 2 + p.yt_r ** 2))
        items.append((rb, b.name))
    items.sort()
    last = None
    for rb, name in items:
        p = params[name]
        p.dz = max(p.dz, least)
        z = bow_z(rb, st.bow_c)
        if last is not None and z < last + p.dz:
            z = last + p.dz
        p.z = z
        last = z


# ---------------------------------------------------------------------------
# Element polylines (3-D, relative to the hub plane)
# ---------------------------------------------------------------------------

Pt3 = Tuple[float, float, float]


def vertex_z(st: Settings, p: BandParams, r: float) -> float:
    """Height above the hub plane of a wire vertex attached to the spreader at
    horizontal radius r."""
    if st.geometry_mode == "flat":
        return p.z
    return bow_z(r, st.bow_c) + p.z


def driver_halves(p: BandParams, st: Settings) -> Tuple[List[Pt3], List[Pt3]]:
    """The two driven-element halves as 3-D polylines tip -> apex -> feed."""
    fg = st.feed_gap_m
    zt, za, zf = (vertex_z(st, p, p.yt_d), vertex_z(st, p, p.ra),
                  vertex_z(st, p, 0.0))
    plus = [(p.gap / 2.0, p.yt_d, zt), (p.ra * C30, p.ra * S30, za), (0.0, fg / 2.0, zf)]
    minus = [(p.gap / 2.0, -p.yt_d, zt), (p.ra * C30, -p.ra * S30, za), (0.0, -fg / 2.0, zf)]
    return plus, minus


def reflector_path(p: BandParams, st: Settings) -> List[Pt3]:
    """Reflector polyline from the +y tip to the -y tip (3-D)."""
    zt, zk = vertex_z(st, p, p.yt_r), vertex_z(st, p, p.rr)
    pts = [(-p.gap / 2.0, p.yt_r, zt), (-p.rr * C30, p.rr * S30, zk)]
    if st.refl_shape == "W":
        pts.append((-st.hub_offset_m, 0.0, vertex_z(st, p, 0.0)))
    pts += [(-p.rr * C30, -p.rr * S30, zk), (-p.gap / 2.0, -p.yt_r, zt)]
    return pts


def leg_lengths(pts: List[Pt3]) -> List[float]:
    return [math.dist(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]


def feed_levels(design: Design) -> List[Tuple[str, float]]:
    """(band, height of the feed point above the hub plane), lowest first."""
    st = design.settings
    out = [(b.name, vertex_z(st, design.params[b.name], 0.0))
           for b in design.active_bands() if b.name in design.params]
    return sorted(out, key=lambda t: t[1])


# ---------------------------------------------------------------------------
# NEC-2 deck
# ---------------------------------------------------------------------------


@dataclass
class NecWire:
    tag: int
    segs: int
    p1: Tuple[float, float, float]
    p2: Tuple[float, float, float]
    radius: float
    role: str = ""
    band: str = ""


def thin_wire_floor(st: Settings) -> float:
    """Shortest segment (m) the NEC-2 thin-wire kernel accepts: ``THIN_WIRE_RATIO`` wire radii."""
    return THIN_WIRE_RATIO * 0.0005 * st.wire_dia_mm


def _seg_count(length: float, seg_len: float, minimum: int = 1, shortest: float = 0.0) -> int:
    """Segments of a wire of ``length``: at least ``minimum`` and as many as keep each one
    within ``seg_len``, but no more than keep each one at least ``shortest`` long (a wire
    shorter than that gets ``minimum`` segments)."""
    n = max(minimum, int(math.ceil(length / seg_len - 1e-9)))
    if shortest > 0.0:
        n = min(n, max(minimum, int(math.floor(length / shortest + 1e-9))))
    return n


def feed_zone_h(st: Settings, seg_scale: float = 1.0) -> float:
    """Segment length (m) used for the source gap, the taper and the feed bus.
    It shrinks with the global segmentation scale, so every refinement of the
    structure also refines the feed zone, but never below ``thin_wire_floor`` (the
    validity limit of the NEC-2 thin-wire kernel) or ``FEED_H_MIN_M``."""
    floor = max(FEED_H_MIN_M, thin_wire_floor(st))
    return max(floor, st.feed_zone_h_m / max(0.25, seg_scale))


def taper_lengths(total: float, h: float, seg_len: float) -> List[float]:
    """Lengths of the single-segment wires that approach a feed point, nearest
    first: h, 2h, 4h ... until they reach the regular segment length ``seg_len``.
    The sum never exceeds 90 % of ``total``; the rest of the run is meshed with
    the regular segment length (see ``build_wires``)."""
    out: List[float] = []
    acc, ln = 0.0, h
    while ln < seg_len and acc + ln <= 0.9 * total:
        out.append(ln)
        acc += ln
        ln *= TAPER_GROWTH
    return out


def _half_reflector(rp: List[Pt3]) -> List[Pt3]:
    """The y >= 0 half of a reflector polyline that is mirror symmetric about y = 0:
    the vertices with y > 0 followed by the point where the path reaches the plane."""
    half = [rp[0]]
    for a, b in zip(rp, rp[1:]):
        if b[1] > 1e-9:
            half.append(b)
            continue
        t = a[1] / (a[1] - b[1]) if a[1] - b[1] > 1e-12 else 1.0
        half.append((a[0] + t * (b[0] - a[0]), 0.0, a[2] + t * (b[2] - a[2])))
        break
    return half


def _grade_mesh(wires: List[NecWire], fixed: set, source_tag: int, seg_len: float,
                h_min: float, seg_scale: float) -> Tuple[List[NecWire], int]:
    """
    Local mesh refinement of the half structure.  A wire is split into pieces of
    uniform segment length such that, at every point, the segment length is at most
    ``MESH_NEAR_FACTOR`` times the distance to the nearest wire that is not
    connected to it (divided by the segmentation scale), with that wanted length
    limited to [``h_min``, ``seg_len``]; neighbouring segments differ by at most
    ``MESH_GRADE``.  No segment is shorter than ``THIN_WIRE_RATIO`` wire radii (a
    wire piece that is itself shorter keeps one segment).
    Closely spaced parallel wires then keep segments shorter than their spacing,
    which is what makes their coupling (and so the impedance) converge, without
    refining the free parts of the structure.  Wires with a prescribed segmentation
    (source, feed taper, feed conductors) are kept.  Tags are renumbered from 1;
    the new tag of the source wire is returned.
    """
    n = len(wires)
    full = wires + mirror_wires(wires)
    A = np.array([w.p1 for w in full], dtype=float)
    B = np.array([w.p2 for w in full], dtype=float)
    AB = B - A
    den = np.maximum(np.einsum("ij,ij->i", AB, AB), 1e-18)
    ids: Dict[Tuple, int] = {}
    key = lambda p: tuple(round(x, 5) for x in p)  # noqa: E731
    e1 = np.array([ids.setdefault(key(w.p1), len(ids)) for w in full])
    e2 = np.array([ids.setdefault(key(w.p2), len(ids)) for w in full])
    out: List[NecWire] = []
    new_source = source_tag
    log_g = math.log(MESH_GRADE)
    floor = THIN_WIRE_RATIO * max(w.radius for w in wires)
    top_level = max(int(math.floor(math.log(seg_len / floor) / log_g + 1e-9)), 0) if seg_len > floor else 0

    def emit(w: NecWire, p1, p2, segs: int) -> None:
        out.append(NecWire(len(out) + 1, segs, tuple(p1), tuple(p2), w.radius, w.role, w.band))

    def step_of(level: int) -> float:
        return seg_len / MESH_GRADE ** level

    def level_of(length: float) -> int:
        """Level whose segment length is at most ``length`` (never above ``top_level``)."""
        lv = int(math.ceil(math.log(seg_len / max(length, 1e-9)) / log_g - 1e-9))
        return min(max(lv, 0), top_level)

    # refinement level of every sample of every free wire (segment length seg_len / grade**level)
    levels: Dict[int, np.ndarray] = {}
    for i, w in enumerate(wires):
        length = math.dist(w.p1, w.p2)
        if w.tag in fixed or length <= 1.5 * h_min:
            continue
        ns = int(min(400, max(3, math.ceil(length / (0.5 * h_min)) + 1)))
        t = np.linspace(0.0, 1.0, ns)
        pts = A[i][None, :] + t[:, None] * AB[i][None, :]
        other = ~((e1 == e1[i]) | (e1 == e2[i]) | (e2 == e1[i]) | (e2 == e2[i]))
        other[i] = False
        if other.any():
            ap = pts[:, None, :] - A[other][None, :, :]
            u = np.clip(np.einsum("pjk,jk->pj", ap, AB[other]) / den[other][None, :], 0.0, 1.0)
            near = np.linalg.norm(ap - u[..., None] * AB[other][None, :, :], axis=2).min(axis=1)
            want = np.clip(MESH_NEAR_FACTOR * near / seg_scale, h_min, seg_len)
            levels[i] = np.clip(np.ceil(np.log(seg_len / want) / log_g - 1e-9), 0, top_level).astype(int)
        else:
            levels[i] = np.zeros(ns, dtype=int)
    # next to a wire of prescribed segmentation the level may not exceed the level of that
    # wire's own segment length (and then grows away from the junction), which bounds the
    # length ratio of the segments that meet there
    cap_node: Dict[int, int] = {}
    for j, w in enumerate(full):
        if (j % n) not in levels:
            c = level_of(math.dist(w.p1, w.p2) / w.segs)
            for node in (e1[j], e2[j]):
                cap_node[node] = min(cap_node.get(node, c), c)

    def ladder(node: int, dist: float) -> float:
        """Highest level allowed at ``dist`` from a junction node."""
        if node not in cap_node:
            return 1e9
        return cap_node[node] + math.floor(math.log(1.0 + max(dist, 0.0) * MESH_GRADE ** cap_node[node]
                                                    / seg_len) / log_g + 1e-9)

    # every wire meeting at a junction takes the finest level found there, so that
    # the segments on both sides of a junction have (nearly) the same length
    node_level: Dict[int, int] = {}
    for j, w in enumerate(full):
        i = j % n
        if i in levels:
            lv = (int(levels[i][0]), int(levels[i][-1]))
        else:
            lv = (level_of(math.dist(w.p1, w.p2) / w.segs),) * 2
        for node, v in ((e1[j], lv[0]), (e2[j], lv[1])):
            node_level[node] = max(node_level.get(node, 0), v)

    def plan_wire(i: int) -> List[List[float]]:
        """Steps ``[level, length]`` along free wire ``i`` for the current junction levels.
        The walk looks two steps ahead, so a finer region is approached gradually."""
        length = math.dist(wires[i].p1, wires[i].p2)
        lev = levels[i].copy()
        ns = len(lev)
        reach = int(math.ceil(2.0 * seg_len / MESH_GRADE ** node_level[e1[i]] / length * (ns - 1))) + 1
        lev[:reach] = np.maximum(lev[:reach], node_level[e1[i]])
        reach = int(math.ceil(2.0 * seg_len / MESH_GRADE ** node_level[e2[i]] / length * (ns - 1))) + 1
        lo = max(0, ns - reach)
        lev[lo:] = np.maximum(lev[lo:], node_level[e2[i]])
        steps: List[List[float]] = []
        pos, prev = 0.0, 0
        while length - pos > 1e-9:
            level = max(prev - 1, 0)
            while True:
                step = step_of(level)
                i0 = int(pos / length * (ns - 1))
                i1 = int(math.ceil(min(1.0, (pos + 2.0 * step) / length) * (ns - 1)))
                if int(lev[i0:i1 + 1].max()) <= level:
                    break
                level += 1
            while level > 0 and level > min(ladder(e1[i], pos), ladder(e2[i], length - pos - step)):
                level -= 1                           # coarser next to a wire of prescribed segmentation
                step = step_of(level)
            step = min(step, length - pos)
            steps.append([level, step])
            pos += step
            prev = level
        if len(steps) > 1 and steps[-1][1] < 0.5 * step_of(int(steps[-1][0])):
            tail = steps.pop()                       # a short remainder stretches the previous step
            steps[-1][1] += tail[1]
        return steps

    # The look-ahead can start a wire finer than the level sampled at its end point (a
    # parallel wire close to its first stretch).  The junction levels are therefore raised to
    # the levels the walks actually start and end with, and the wires re-planned, until every
    # junction is stable (levels only grow and are bounded, so a few rounds suffice).
    plans = {i: plan_wire(i) for i in levels}
    for _ in range(8):
        grew = False
        for i, steps in plans.items():
            for node, lv in ((e1[i], int(steps[0][0])), (e2[i], int(steps[-1][0]))):
                if lv > node_level.get(node, 0):
                    node_level[node] = lv
                    grew = True
        if not grew:
            break
        plans = {i: plan_wire(i) for i in levels}

    for i, w in enumerate(wires):
        length = math.dist(w.p1, w.p2)
        if i not in levels:
            if w.tag == source_tag:
                new_source = len(out) + 1
            emit(w, w.p1, w.p2, w.segs)
            continue
        # consecutive steps of one level form one wire of uniform segment length
        groups: List[List[float]] = []               # [level, count, length]
        for level, step in plans[i]:
            if groups and groups[-1][0] == level:
                groups[-1][1] += 1
                groups[-1][2] += step
            else:
                groups.append([level, 1, step])
        d = np.array(w.p2) - np.array(w.p1)
        start = 0.0
        for level, _, glen in groups:
            end = min(length, start + glen)
            count = _seg_count(end - start - 0.45 * step_of(level), step_of(level), shortest=floor)
            emit(w, np.array(w.p1) + d * (start / length), np.array(w.p1) + d * (end / length), count)
            start = end
    for i, w in enumerate(out):
        w.tag = i + 1
    return out, new_source


def build_half_wires(design: Design, f_max_mhz: float, seg_scale: float = 1.0,
                     mesh: bool = True) -> Tuple[List[NecWire], int, int]:
    """
    Wires of the y >= 0 half of the complete multi-band antenna (reference cell of
    the X-Z mirror symmetry; tags 1..n).

    Returns (wires, source_tag, source_seg).  The driven elements of all bands are
    wired in parallel through two short vertical feed conductors (the centre post).
    The feed gap of the lowest element level is the pair of half-gap wires that meet
    on the symmetry plane; the voltage source sits on the segment of the +y half-gap
    wire next to the plane.  The reflectors are electrically isolated, as in the
    real antenna.  The feed zone (half-gap wire, taper, vertical feed conductors)
    uses the common segment length of ``feed_zone_h``.  Every other wire is meshed
    with the regular segment length where it is far from the rest of the structure
    and with shorter segments where an unconnected wire runs close to it
    (``_grade_mesh``).  With ``mesh`` false the local refinement is skipped: the wires
    are the physical conductors (feed taper pieces included) with their regular
    segment counts, which is all the geometric checks of ``validate_geometry`` need.
    """
    st = design.settings
    bands = design.active_bands()
    if not bands:
        raise ValueError("No bands")
    missing = [b.name for b in bands if b.name not in design.params]
    if missing:        # never simulate a partial antenna
        raise ValueError("no geometry for band(s): " + ", ".join(missing))
    rad = st.wire_dia_mm / 2000.0
    seg_len = (C0_MM / f_max_mhz) / (st.seg_per_lambda * seg_scale)
    h_fz = feed_zone_h(st, seg_scale)
    floor = thin_wire_floor(st)
    zbase = st.hub_height_m if st.ground == "real" else 10.0

    ordered = sorted(bands, key=lambda b: design.params[b.name].z)
    wires: List[NecWire] = []
    fixed: set = set()                           # tags whose segmentation is prescribed

    def add(p1, p2, role, band, segs=None):
        tag = len(wires) + 1
        n = segs if segs else _seg_count(math.dist(p1, p2), seg_len, shortest=floor)
        if segs:
            fixed.add(tag)
        wires.append(NecWire(tag, n, p1, p2, rad, role, band))
        return tag

    def lift(pts):
        return [(x, y, z + zbase) for (x, y, z) in pts]

    source_tag = 0
    feeds: List[Pt3] = []                        # +y feed point of every level
    for idx, b in enumerate(ordered):
        p = design.params[b.name]
        plus, _ = driver_halves(p, st)
        pts = lift(plus)
        add(pts[0], pts[1], "driver", b.name)              # tip -> apex
        apex, feed = pts[1], pts[2]
        # graded taper at the feed point: single-segment wires whose length doubles
        # with the distance from the feed, then the regular mesh
        d = math.dist(apex, feed)
        ux = [(feed[i] - apex[i]) / d for i in range(3)]
        lens = taper_lengths(d, h_fz, seg_len)
        if lens and d - sum(lens) < 0.5 * lens[-1]:       # fold a tiny remainder into the last piece
            lens.pop()
        marks = []
        acc = 0.0
        for ln in lens:
            acc += ln
            marks.append(tuple(feed[i] - ux[i] * acc for i in range(3)))
        first = marks[-1] if marks else feed
        add(apex, first, "driver", b.name)
        chain = list(reversed(marks)) + [feed]
        for k in range(len(chain) - 1):
            add(chain[k], chain[k + 1], "driver", b.name, segs=1)
        feeds.append(feed)
        rp = _half_reflector(lift(reflector_path(p, st)))
        for i in range(len(rp) - 1):
            add(rp[i], rp[i + 1], "reflector", b.name)
        if idx == 0:                                       # half gap: symmetry plane -> +y feed point
            n_half = _seg_count(0.5 * st.feed_gap_m, h_fz, shortest=floor)
            source_tag = add((0.0, 0.0, feed[2]), feed, "source", b.name, segs=n_half)
    # vertical feed conductors between consecutive levels (all drivers in parallel)
    for a, c in zip(feeds, feeds[1:]):
        add(a, c, "feedline", "", segs=_seg_count(math.dist(a, c), min(seg_len, h_fz), shortest=floor))
    if mesh:
        wires, source_tag = _grade_mesh(wires, fixed, source_tag, seg_len, h_fz, seg_scale)
    return wires, source_tag, 1


def mirror_wires(wires: List[NecWire]) -> List[NecWire]:
    """Mirror image (y -> -y) of the half structure.  Tags continue after the half
    (tag + n), the same numbering the ``GX`` card produces."""
    n = len(wires)
    return [NecWire(w.tag + n, w.segs, (w.p1[0], 0.0 - w.p1[1], w.p1[2]),
                    (w.p2[0], 0.0 - w.p2[1], w.p2[2]), w.radius, w.role, w.band)
            for w in wires]


def build_wires(design: Design, f_max_mhz: float, seg_scale: float = 1.0,
                mesh: bool = True) -> Tuple[List[NecWire], int, int]:
    """Every NEC wire of the complete multi-band antenna: the y >= 0 half
    (``build_half_wires``) followed by its mirror image.  Returns (wires,
    source_tag, source_seg); the source is a voltage source on that segment."""
    half, stag, sseg = build_half_wires(design, f_max_mhz, seg_scale, mesh)
    return half + mirror_wires(half), stag, sseg


def segment_distances(p1, p2) -> np.ndarray:
    """Matrix of the minimum 3-D distances between every pair of the segments
    p1[i]-p2[i] (arrays of shape n x 3); vectorised closest-point computation."""
    p1 = np.asarray(p1, dtype=float)
    p2 = np.asarray(p2, dtype=float)
    d = p2 - p1
    a = np.einsum("ij,ij->i", d, d)
    r = p1[:, None, :] - p1[None, :, :]               # a1 - b1
    A, E = a[:, None], a[None, :]
    B = d @ d.T
    C = np.einsum("ijk,ik->ij", r, d)                 # d1 . r
    F = np.einsum("ijk,jk->ij", r, d)                 # d2 . r
    safe = lambda x: np.where(x > 1e-18, x, 1.0)      # noqa: E731
    den = A * E - B * B
    s = np.where(den > 1e-18, np.clip((B * F - C * E) / safe(den), 0.0, 1.0), 0.0)
    t = (B * s + F) / safe(E)
    s = np.where(t < 0.0, np.clip(-C / safe(A), 0.0, 1.0), s)
    s = np.where(t > 1.0, np.clip((B - C) / safe(A), 0.0, 1.0), s)
    t = np.clip(t, 0.0, 1.0)
    pa = p1[:, None, :] + s[..., None] * d[:, None, :]
    pb = p1[None, :, :] + t[..., None] * d[None, :, :]
    return np.linalg.norm(pa - pb, axis=2)


def close_wire_threshold(st: Settings) -> float:
    """Smallest allowed distance (m) between two wires that are not connected:
    90 % of the smaller of 5 cm, the feed gap, the smallest band spacing
    (``stack_pitch_m``; the optimiser never goes below it) and the feed-zone segment
    length (closer wires make the impedance of the model meaningless)."""
    return 0.9 * min(0.05, st.feed_gap_m, st.stack_pitch_m, st.feed_zone_h_m)


def _wire_nodes(wires: List[NecWire]):
    """Node index of both end points of every wire (end points that coincide within
    10 micrometres are one node) and the number of wires that meet at every node."""
    key = lambda p: tuple(round(x, 5) for x in p)  # noqa: E731
    ids: Dict[Tuple, int] = {}
    e1 = np.array([ids.setdefault(key(w.p1), len(ids)) for w in wires])
    e2 = np.array([ids.setdefault(key(w.p2), len(ids)) for w in wires])
    count = np.bincount(np.concatenate([e1, e2]), minlength=len(ids))
    return ids, e1, e2, count


def validate_geometry(design: Design, f_max_mhz: Optional[float] = None,
                      min_clear_radii: float = 3.0,
                      only: Optional[Tuple[str, ...]] = None) -> List[Tuple]:
    """
    Check the complete NEC wire set before simulating.  Returns a list of problems
    (empty = valid):
      ("free_ends", n)             free wire ends other than the 4 tips per band
      ("endpoint_on_wire", a, b, d) an endpoint closer than ``min_clear_radii``
                                   radii to a wire it is not connected to
      ("seg_ratio", point, ratio)  adjacent segments differing by more than 5x
      ("close_wires", a, b, d)     two unconnected wires closer than ``close_wire_threshold``
                                   (the impedance of such a model does not converge); the
                                   wires next to a feed-gap wire are exempt from the
                                   gap's own length
    The first three checks look at the physical conductors of the base feed taper (no
    local mesh refinement, so their result does not depend on the segmentation scale);
    ``seg_ratio`` needs the meshed wires of scale 1.  ``only`` restricts the checks to
    the named kinds (a cheap candidate filter).
    """
    st = design.settings
    f_max = f_max_mhz or design.seg_freq()
    want = lambda kind: only is None or kind in only  # noqa: E731
    errors: List[Tuple] = []
    if want("free_ends") or want("endpoint_on_wire") or want("close_wires"):
        wires, _, _ = build_wires(design, f_max, 1.0, mesh=False)
        ids, e1, e2, count = _wire_nodes(wires)
        if want("free_ends") and int((count == 1).sum()) != 4 * len(design.active_bands()):
            errors.append(("free_ends", int((count == 1).sum())))
        P1 = np.array([w.p1 for w in wires])
        P2 = np.array([w.p2 for w in wires])
        tags = [w.tag for w in wires]
        # connected[i, j]: wires i and j share an end point
        connected = ((e1[:, None] == e1[None, :]) | (e1[:, None] == e2[None, :]) |
                     (e2[:, None] == e1[None, :]) | (e2[:, None] == e2[None, :]))
        if want("endpoint_on_wire"):
            ab = P2 - P1
            den = np.maximum(np.einsum("ij,ij->i", ab, ab), 1e-18)
            radius = np.array([w.radius for w in wires])
            for pts, ids_ in ((P1, e1), (P2, e2)):
                ap = pts[:, None, :] - P1[None, :, :]                   # end point i vs wire j
                u = np.clip(np.einsum("ijk,jk->ij", ap, ab) / den[None, :], 0.0, 1.0)
                dist = np.linalg.norm(ap - u[..., None] * ab[None, :, :], axis=2)
                hit = (dist < min_clear_radii * radius[None, :]) & (ids_[:, None] != e1[None, :]) \
                    & (ids_[:, None] != e2[None, :])
                np.fill_diagonal(hit, False)
                for i, j in zip(*np.nonzero(hit)):
                    errors.append(("endpoint_on_wire", tags[i], tags[j], float(dist[i, j])))
        if want("close_wires"):
            dist = segment_distances(P1, P2)
            # the wires on either side of a half-gap wire are only that wire's length apart
            src = np.array([w.role == "source" for w in wires])
            link = connected.astype(np.int8)
            near = connected | (((link @ link) > 0) & (src[:, None] | src[None, :]))
            bad = (dist < close_wire_threshold(st)) & ~near
            for i, j in zip(*np.nonzero(np.triu(bad, 1))):
                errors.append(("close_wires", tags[i], tags[j], float(dist[i, j])))
    if want("seg_ratio"):
        wires, _, _ = build_wires(design, f_max)
        ids, e1, e2, _ = _wire_nodes(wires)
        seg = {w.tag: math.dist(w.p1, w.p2) / w.segs for w in wires}
        at: Dict[int, List[int]] = {}
        for w, a, b in zip(wires, e1, e2):
            at.setdefault(int(a), []).append(w.tag)
            at.setdefault(int(b), []).append(w.tag)
        inv = {v: k for k, v in ids.items()}
        for k, ts in at.items():
            if len(ts) > 1:
                ls = [seg[t] for t in ts]
                if max(ls) / min(ls) > 5.0:
                    errors.append(("seg_ratio", inv[k], max(ls) / min(ls)))
    return errors


def validate_settings(design: Design) -> List[Tuple[str, tuple]]:
    """User-input validation.  Returns (i18n key 'val.*', format args) pairs."""
    st = design.settings
    out: List[Tuple[str, tuple]] = []
    act = design.active_bands()
    if not act:
        out.append(("val.no_band", ()))
    names = [b.name for b in act]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        out.append(("val.dup_band", (", ".join(dup),)))
    for b in act:
        if b.f_lo <= 0 or b.f_hi <= b.f_lo:
            out.append(("val.band_range", (b.name,)))
        if b.weight <= 0:
            out.append(("val.weight", (b.name,)))
    checks = [
        (st.wire_dia_mm > 0, "val.wire_dia", ()),
        (st.z0 > 0, "val.z0", ()),
        (st.swr_target >= 1.0, "val.swr", ()),
        (st.bow_c >= 0, "val.bow", ()),
        (st.rmax_m >= 0, "val.rmax", ()),
        (st.feed_gap_m > 0, "val.feed_gap", ()),
        (st.stack_pitch_m >= 0.01, "val.pitch", ()),
        (st.stack_max_m >= st.stack_pitch_m, "val.stack_max", ()),
        (FEED_H_MIN_M <= st.feed_zone_h_m <= 0.2, "val.feed_h", ()),
        (st.seg_per_lambda >= 10, "val.seg", ()),
        (1.0 <= st.final_scale <= 6.0, "val.final_scale", ()),
        (st.jobs >= 0, "val.jobs", ()),
        (st.n_freq_opt >= 1 and st.n_freq_final >= 1, "val.nfreq", ()),
        (st.geometry_mode in ("conformal", "flat"), "val.geom_mode", ()),
        (st.hub_height_m >= 1.0 or st.ground != "real", "val.hub", ()),
        (st.sigma > 0, "val.sigma", ()),
        (0.5 <= st.ins_factor <= 1.0, "val.ins", ()),
        (st.ground != "real" or (st.ground_eps >= 1.0 and st.ground_sigma > 0), "val.ground", ()),
        (st.end_allow_m >= 0, "val.end_allow", ()),
        (st.hub_offset_m >= 0, "val.hub_offset", ()),
        (st.pattern_step_deg >= 1.0 and abs(90.0 / st.pattern_step_deg -
                                            round(90.0 / st.pattern_step_deg)) < 1e-9,
         "val.pattern_step", ()),
    ]
    out += [(k, a) for ok, k, a in checks if not ok]
    return out


def freq_list(f_lo: float, f_hi: float, n: int) -> List[float]:
    if n <= 1 or f_hi <= f_lo:
        return [0.5 * (f_lo + f_hi)]
    step = (f_hi - f_lo) / (n - 1)
    return [f_lo + i * step for i in range(n)]


def deck_head(design: Design, basis: float, seg_scale: float = 1.0, symmetric: bool = False,
              comment: str = "") -> Tuple[List[str], int]:
    """Lines of a NEC-2 deck from the comments up to and including the source card
    (geometry, ground, wire loading, excitation) and the number of segments of the
    complete structure.  Nothing in it depends on the frequencies of the run, so a
    sweep split over several nec2c processes builds it once.

    The segment length is set by ``basis`` (MHz), see ``Design.seg_freq``.  With
    ``symmetric`` the deck holds the y >= 0 half plus a ``GX`` card that adds its mirror
    image (the same complete structure and the same results, half the unknowns);
    otherwise every wire of the complete structure is written out, which is the portable
    form used for the exported deck."""
    st = design.settings
    half, stag, sseg = build_half_wires(design, basis, seg_scale)
    lines = ["CM Hexbeam Studio deck",
             "CM segmentation: %.0f seg/lambda x %.2f at %.3f MHz" % (
                 st.seg_per_lambda, seg_scale, basis),
             "CM complete structure: " + ("y >= 0 half + GX mirror" if symmetric
                                          else "every wire explicit")]
    for c in (comment or "").splitlines():
        lines.append("CM " + c[:70])
    lines.append("CE")
    for w in (half if symmetric else half + mirror_wires(half)):
        lines.append("GW %d %d %.5f %.5f %.5f %.5f %.5f %.5f %.6f" % (
            w.tag, w.segs, w.p1[0], w.p1[1], w.p1[2],
            w.p2[0], w.p2[1], w.p2[2], w.radius))
    if symmetric:
        lines.append("GX %d 010" % len(half))
    lines.append("GE 1" if st.ground == "real" else "GE 0")
    lines.append("LD 5 0 0 0 %.4e" % st.sigma)
    if st.ground == "real":
        lines.append("GN %d 0 0 0 %.3f %.5f" % (0 if st.ground_rc else 2, st.ground_eps, st.ground_sigma))
    else:
        lines.append("GN -1")
    lines.append("PT -1 0 0 0")
    lines.append("EX 0 %d %d 0 1.0 0.0" % (stag, sseg))
    return lines, 2 * sum(w.segs for w in half)


def deck_tail(st: Settings, freqs: List[float], rp_freqs: Optional[List[float]] = None) -> List[str]:
    """Frequency cards of a deck: one ``FR`` per frequency followed by an ``RP`` (radiation
    pattern, on the grid of ``Settings.pattern_step_deg``) at the frequencies of
    ``rp_freqs`` and by ``XQ`` at the others; the closing ``EN`` card is included."""
    step = max(1.0, st.pattern_step_deg)
    rp_set = {round(f, 5) for f in (rp_freqs or [])}
    nth = int(round((90.0 if st.ground == "real" else 180.0) / step)) + 1
    nph = int(round(360.0 / step))
    lines: List[str] = []
    for f in freqs:
        lines.append("FR 0 1 0 0 %.5f 0" % f)
        if round(f, 5) in rp_set:
            lines.append("RP 0 %d %d 1000 0.0 0.0 %.3f %.3f" % (nth, nph, step, step))
        else:
            lines.append("XQ")
    lines.append("EN")
    return lines


def write_deck(design: Design, path: str, freqs: List[float],
               rp_freqs: Optional[List[float]] = None,
               comment: str = "", seg_scale: float = 1.0,
               seg_freq: Optional[float] = None, symmetric: bool = False) -> int:
    """Write a complete NEC-2 deck: geometry, ground, source, frequency steps.  Returns
    the number of segments of the complete structure.

    The segment length is set by ``seg_freq`` (default: the highest band edge of
    the design, see ``Design.seg_freq``), never by the frequencies of the run.  See
    ``deck_head`` for ``symmetric``.  The ``PT -1`` card keeps the segment currents out of
    the output file."""
    basis = seg_freq or design.seg_freq() or max(list(freqs) + list(rp_freqs or []))
    head, n_seg = deck_head(design, basis, seg_scale, symmetric, comment)
    with open(path, "w") as fh:
        fh.write("\n".join(head + deck_tail(design.settings, freqs, rp_freqs)) + "\n")
    return n_seg


# ---------------------------------------------------------------------------
# nec2c runner and parser
# ---------------------------------------------------------------------------


NEC_WIN_DIR = "nec_win"  # folder in the project root that holds the bundled Windows nec2c.exe


def find_nec2c(explicit: str = "") -> str:
    """Locate the nec2c binary ('' when it cannot be found).

    Search order: the explicit path, the NEC2C environment variable, the
    source folder and the project root (and, on Windows, the bundled nec_win folder of the project root) and the PATH.
    """
    cands = []
    if explicit:
        cands.append(explicit)
    env = os.environ.get("NEC2C")
    if env:
        cands.append(env)
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    for d in (here, root):
        cands += [os.path.join(d, "nec2c"), os.path.join(d, "nec2c.exe")]
    if os.name == "nt":
        cands.append(os.path.join(root, NEC_WIN_DIR, "nec2c.exe"))
    for c in cands:
        if c and os.path.isfile(c) and os.access(c, os.X_OK):
            return c
    for name in ("nec2c", "nec2c.exe"):
        w = shutil.which(name)
        if w:
            return w
    for c in ("/usr/bin/nec2c", "/usr/local/bin/nec2c"):
        if os.path.isfile(c):
            return c
    return ""


# Keeps nec2c from opening a console window per run when the GUI is started without one.
_NO_CONSOLE = getattr(subprocess, "CREATE_NO_WINDOW", 0) if os.name == "nt" else 0


def _nec_diagnostic(out: str, stderr: str) -> str:
    """Reason of a failed nec2c run.  nec2c writes its complaint (a faulty data card, a
    geometry error) as the last line of the output file, so that line is preferred; the
    tail of the standard error is the fallback."""
    try:
        with open(out, "rb") as fh:
            fh.seek(0, os.SEEK_END)
            fh.seek(max(0, fh.tell() - 4096))
            lines = [ln.strip() for ln in fh.read().decode("utf-8", "replace").splitlines() if ln.strip()]
        if lines:
            return lines[-1][:120]
    except OSError:
        pass
    return (stderr or "").strip()[-120:]


def run_nec2c(binary: str, deck: str, out: str, timeout: int = 120) -> Tuple[bool, str]:
    """Run nec2c on a deck.  Returns (ok, message); the message of a failed run holds the
    return code and nec2c's own diagnostic."""
    try:
        r = subprocess.run([binary, "-i", deck, "-o", out], capture_output=True,
                           text=True, timeout=timeout, check=False,
                           creationflags=_NO_CONSOLE)
    except subprocess.TimeoutExpired:
        return False, "timeout"
    except OSError as e:
        return False, str(e)
    if r.returncode != 0 or not os.path.isfile(out) or os.path.getsize(out) == 0:
        return False, "nec2c failed (rc=%s) %s" % (r.returncode, _nec_diagnostic(out, r.stderr))
    return True, ""


@dataclass
class FreqResult:
    freq: float
    z: complex
    pattern: List[Tuple[float, float, float]] = field(default_factory=list)  # theta, phi, dB total


_FLOAT = r"[-+]?\d+\.?\d*(?:[Ee][-+]?\d+)?"
_RE_FREQ = re.compile(r"FREQUENCY\s*[:=]?\s*(" + _FLOAT + r")\s*MHZ", re.I)
_RE_PAT = re.compile(r"^\s*(" + _FLOAT + r")\s+(" + _FLOAT + r")\s+(" + _FLOAT + r")\s+(" +
                     _FLOAT + r")\s+(" + _FLOAT + r")\s+")


def parse_output(text: str) -> List[FreqResult]:
    """Parse a nec2c output file into per-frequency impedance and pattern."""
    text = text.replace("\r", "")
    marks = [(m.start(), float(m.group(1))) for m in _RE_FREQ.finditer(text)]
    results: List[FreqResult] = []
    if not marks:
        return results
    marks.append((len(text), 0.0))
    for i in range(len(marks) - 1):
        block = text[marks[i][0]:marks[i + 1][0]]
        f = marks[i][1]
        z = None
        k = block.find("ANTENNA INPUT PARAMETERS")
        if k >= 0:
            lines = block[k:].splitlines()
            for ln in lines[1:12]:
                nums = re.findall(_FLOAT, ln)
                if len(nums) >= 10 and re.match(r"^\s*\d+\s+\d+\s", ln):
                    # TAG SEG V_re V_im I_re I_im Z_re Z_im Y_re Y_im P
                    z = complex(float(nums[6]), float(nums[7]))
                    break
        if z is None:
            continue
        fr = FreqResult(f, z)
        k = block.find("RADIATION PATTERNS")
        if k >= 0:
            for ln in block[k:].splitlines():
                m = _RE_PAT.match(ln)
                if m:
                    g = float(m.group(5))
                    fr.pattern.append((float(m.group(1)), float(m.group(2)),
                                       g if g > NULL_DB else NULL_PRINT_DB))
        results.append(fr)
    return results


def vswr_from_z(z: complex, z0: float = 50.0) -> float:
    if abs(z + z0) < 1e-9:
        return 999.0
    g = abs((z - z0) / (z + z0))
    if not g < 0.9999:                  # also catches NaN
        return 999.0
    return (1.0 + g) / (1.0 - g)


# ---------------------------------------------------------------------------
# Band evaluation
# ---------------------------------------------------------------------------


@dataclass
class BandEval:
    band: str
    freqs: List[float] = field(default_factory=list)
    z: List[complex] = field(default_factory=list)
    swr: List[float] = field(default_factory=list)
    gain_dbi: float = float("nan")
    fb_db: float = float("nan")
    fr_worst_db: float = float("nan")
    takeoff_deg: float = float("nan")
    az_peak_deg: float = float("nan")
    pattern: List[Tuple[float, float, float]] = field(default_factory=list)
    ext_freqs: List[float] = field(default_factory=list)   # wide display sweep
    ext_swr: List[float] = field(default_factory=list)
    ext_z: List[complex] = field(default_factory=list)
    ok: bool = True
    note: str = ""

    @property
    def swr_mean(self) -> float:
        return sum(self.swr) / len(self.swr) if self.swr else 999.0

    @property
    def swr_max(self) -> float:
        return max(self.swr) if self.swr else 999.0

    @property
    def swr_min(self) -> float:
        return min(self.swr) if self.swr else 999.0

    @property
    def z_mid(self) -> complex:
        """Impedance at the simulated frequency closest to the centre of the sweep."""
        if not self.z:
            return complex(0, 0)
        fc = 0.5 * (self.freqs[0] + self.freqs[-1])
        return self.z[min(range(len(self.z)), key=lambda k: abs(self.freqs[k] - fc))]


def _parabolic_peak(gm: float, g0: float, gp: float) -> Tuple[float, float]:
    """Vertex of the parabola through three equally spaced samples around the
    maximum g0: returns (offset in grid steps, peak value).  The refinement is
    refused (offset 0) when it is not a local maximum, when a neighbour is more
    than ``INTERP_SPAN_DB`` below the peak (a parabola is meaningless that far from
    it) or when the vertex lies more than half a step away."""
    if gm < g0 - INTERP_SPAN_DB or gp < g0 - INTERP_SPAN_DB:
        return 0.0, g0
    den = gm - 2.0 * g0 + gp
    if den >= -1e-9:
        return 0.0, g0
    off = 0.5 * (gm - gp) / den
    if abs(off) > 0.5:
        return 0.0, g0
    return off, g0 - 0.25 * (gm - gp) * off


def pattern_metrics(pattern: List[Tuple[float, float, float]],
                    ground: bool, fb_window_deg: float = 10.0) -> Dict[str, float]:
    """Gain, F/B, worst-case F/R and take-off angle from an RP table.

    Samples at or below ``NULL_DB`` (the numerical zeros nec2c prints at the horizon
    over ground) are not gains: they are ignored by every step, including the peak
    refinement and the F/B average.

    Over real ground the whole upper hemisphere is searched.  In free space the
    search is limited to elevations within 30 degrees of the horizon, so a lobe
    pointing at the zenith or nadir is not mistaken for the main beam.

    The peak (gain, take-off angle, azimuth) is refined by parabolic interpolation
    between the grid samples, so the result hardly depends on the grid step.  F/B
    is the mean, over the elevations within ``fb_window_deg`` of the take-off
    angle, of (peak of that elevation cut - gain 180 degrees away from it)."""
    valid = [p for p in pattern if p[2] > NULL_DB]
    good = valid
    if not ground:
        good = [p for p in valid if 60.0 <= p[0] <= 120.0] or valid
    if not good:
        return {}
    grid = {(round(t, 3), round(ph % 360.0, 3)): g for t, ph, g in valid}
    th0, ph0, g0 = max(good, key=lambda p: p[2])
    ph0 %= 360.0
    ths = sorted({k[0] for k in grid})
    phs = sorted({k[1] for k in grid})
    dth = min((b - a for a, b in zip(ths, ths[1:])), default=0.0)
    dph = min((b - a for a, b in zip(phs, phs[1:])), default=0.0)
    gpk, th_pk, ph_pk = g0, th0, ph0
    if dth > 0:
        gm = grid.get((round(th0 - dth, 3), round(ph0, 3)))
        gp = grid.get((round(th0 + dth, 3), round(ph0, 3)))
        if gm is not None and gp is not None:
            off, pk = _parabolic_peak(gm, g0, gp)
            th_pk, gpk = th0 + off * dth, gpk + (pk - g0)
    if dph > 0:
        gm = grid.get((round(th0, 3), round((ph0 - dph) % 360.0, 3)))
        gp = grid.get((round(th0, 3), round((ph0 + dph) % 360.0, 3)))
        if gm is not None and gp is not None:
            off, pk = _parabolic_peak(gm, g0, gp)
            ph_pk, gpk = ph0 + off * dph, gpk + (pk - g0)
    opp = (ph0 + 180.0) % 360.0
    allowed = {round(p[0], 3) for p in good}
    rows: Dict[float, List[Tuple[float, float]]] = {}
    for (t, ph), g in grid.items():
        if t in allowed and abs(t - th0) <= fb_window_deg + 1e-6:
            rows.setdefault(t, []).append((ph, g))
    fbs = []
    for t, row in rows.items():
        ph_r, g_r = max(row, key=lambda q: q[1])
        ph_back = min(phs, key=lambda q: abs(((q - (ph_r + 180.0)) + 180.0) % 360.0 - 180.0))
        rear_r = grid.get((t, ph_back))
        if rear_r is not None:
            fbs.append(g_r - rear_r)
    fb = sum(fbs) / len(fbs) if fbs else float("nan")
    worst = max((g for t, ph, g in good
                 if abs(((ph - opp + 180.0) % 360.0) - 180.0) <= 60.0), default=None)
    fr = gpk - worst if worst is not None else float("nan")
    return {"gain": gpk, "fb": fb, "fr": fr, "toa": 90.0 - th_pk, "az": ph_pk % 360.0}


_SYMMETRY_OK: Dict[str, bool] = {}
_SYMMETRY_LOCK = threading.Lock()


def symmetry_ok(binary: str) -> bool:
    """True when the installed nec2c gives the same impedance and gain for the
    half-structure + ``GX`` deck as for the explicit complete structure (checked once
    per binary, on a small test antenna with the Sommerfeld ground).  Thread safe:
    concurrent first calls run the check once."""
    with _SYMMETRY_LOCK:
        if binary not in _SYMMETRY_OK:
            _SYMMETRY_OK[binary] = _check_symmetry(binary)
        return _SYMMETRY_OK[binary]


def _check_symmetry(binary: str) -> bool:
    d = Design()
    d.bands = default_bands(["20m", "10m"])
    d.settings.ground = "real"
    d.params = initial_params(d)
    f = d.active_bands()[0].f_mid
    res = []
    try:
        with tempfile.TemporaryDirectory(prefix="hexb_sym_") as tmp:
            for sym in (False, True):
                deck, out = os.path.join(tmp, "d.nec"), os.path.join(tmp, "d.out")
                write_deck(d, deck, [f], [f], seg_scale=0.75, symmetric=sym)
                ok, _ = run_nec2c(binary, deck, out, 60)
                if not ok:
                    return False
                with open(out, "r", errors="replace") as fh:
                    r = parse_output(fh.read())
                if len(r) != 1 or not r[0].pattern:
                    return False
                res.append(r[0])
    except (OSError, ValueError):
        return False
    pairs = [(p[2], q[2]) for p, q in zip(res[0].pattern, res[1].pattern)
             if p[2] > NULL_DB and q[2] > NULL_DB]
    return (abs(res[0].z - res[1].z) <= 1e-3 * abs(res[0].z) and bool(pairs)
            and max(abs(a - b) for a, b in pairs) < 0.05)


NEC_SECONDS_PER_SEG3 = 1e-9   # nec2c time of one frequency is about this times n_seg**3 (slow core)
NO_SYMMETRY_COST = 3.0        # cost factor of a structure simulated without the mirror card
SOMMERFELD_SECONDS = 0.03     # fixed extra time (s) per frequency of the Sommerfeld ground integrals (GN 2)
MIN_RUN_S = 0.1               # least work worth one nec2c process (its start-up costs a few ms)
FREQ_ECHO_TOL = 1e-4          # nec2c prints the frequency with 5 significant digits (<= 5e-5 relative)


def freq_cost(n_seg: int, symmetric: bool = True, ground_s: float = 0.0) -> float:
    """Estimated nec2c time (s) of one frequency of a structure of ``n_seg`` segments;
    ``ground_s`` is the size-independent time of the ground model of that frequency
    (``SOMMERFELD_SECONDS`` for the Sommerfeld ground, 0 otherwise)."""
    return NEC_SECONDS_PER_SEG3 * float(n_seg) ** 3 * (1.0 if symmetric else NO_SYMMETRY_COST) + ground_s


def nec_timeout(n_seg: int, n_freq: int, symmetric: bool = True) -> int:
    """Time limit (s) of one nec2c run.  The cost of a frequency grows with the cube of
    the number of segments (``freq_cost``); the limit is several times that estimate and
    never below 120 s."""
    return int(max(120.0, 60.0 + 4.0 * freq_cost(n_seg, symmetric) * max(1, n_freq)))


def _simulate_chunk(st: Settings, nec: str, head: List[str], n_seg: int, freqs: List[float],
                    rp: List[float], symmetric: bool) -> Tuple[bool, str, List[FreqResult]]:
    """One nec2c run over ``freqs`` (RP at ``rp``) of the structure whose deck lines up to
    the source card are ``head``.  Returns (ok, message, results in the order of ``freqs``)."""
    with tempfile.TemporaryDirectory(prefix="hexb_") as tmp:
        deck, resf = os.path.join(tmp, "d.nec"), os.path.join(tmp, "d.out")
        with open(deck, "w") as fh:
            fh.write("\n".join(head + deck_tail(st, freqs, rp)) + "\n")
        ok, msg = run_nec2c(nec, deck, resf, timeout=nec_timeout(n_seg, len(freqs), symmetric))
        if not ok:
            return False, msg, []
        with open(resf, "r", errors="replace") as fh:
            res = parse_output(fh.read())
    if len(res) != len(freqs):
        return False, "parse: %d of %d frequencies" % (len(res), len(freqs)), []
    for f, r in zip(freqs, res):          # every block must belong to the frequency asked for
        if abs(r.freq - f) > FREQ_ECHO_TOL * f + 1e-5:
            return False, "parse: %.5f MHz reported as %.5f MHz" % (f, r.freq), []
    return True, "", res


def evaluate_multi(design: Design, plan: Dict[str, List[float]],
                   pattern_bands: Optional[List[str]] = None,
                   seg_scale: float = 1.0,
                   seg_freq: Optional[float] = None,
                   jobs: int = 1, keep_pattern: bool = True,
                   on_done: Optional[Callable[[int, int], None]] = None,
                   gate: Optional[threading.Semaphore] = None) -> Dict[str, BandEval]:
    """
    Simulate several bands of the SAME complete structure with nec2c.

    plan           band name -> list of frequencies (MHz) to simulate
    pattern_bands  bands whose radiation pattern is computed at the band centre
    jobs           with more than one job a long frequency list is split into
                   interleaved chunks that run in parallel nec2c processes (every
                   frequency of NEC-2 is independent); the results are the same.  A
                   chunk holds enough work to pay for its process: a large structure
                   gets one process per job, a small one fewer, longer runs
    keep_pattern   False drops the RP table after the metrics are taken from it (the
                   optimiser only needs the metrics; this saves memory)
    on_done        called as ``on_done(frequencies_done, frequencies_total)`` whenever a
                   nec2c run finishes (from the worker threads); with it the frequency
                   list is split into one run per frequency so the calls are frequent
    gate           semaphore shared by concurrent callers: a nec2c process only runs while it
                   holds one of its permits, so that however many threads are simulating, no
                   more than the permits of the gate (the CPU workers) run at the same time

    The deck of the structure is built once and shared by every chunk.
    """
    st = design.settings
    nec = find_nec2c(st.nec2c)
    bands = {b.name: b for b in design.active_bands()}
    out: Dict[str, BandEval] = {n: BandEval(n) for n in plan}
    if not nec:
        for ev in out.values():
            ev.ok, ev.note = False, "nec2c not found"
        return out
    pat_f = {n: b.f_mid for n, b in bands.items() if n in plan and n in (pattern_bands or [])}
    key = lambda f: round(f, 5)  # noqa: E731
    allf = sorted({key(f) for fl in plan.values() for f in fl} | {key(f) for f in pat_f.values()})
    rp = {key(f) for f in pat_f.values()}
    symmetric = bool(st.symmetry) and symmetry_ok(nec)
    head, n_seg = deck_head(design, seg_freq or design.seg_freq() or max(allf), seg_scale, symmetric)
    if on_done is not None:
        n_chunks = len(allf)                       # one nec2c run per frequency
    else:
        ground_s = SOMMERFELD_SECONDS if (st.ground == "real" and not st.ground_rc) else 0.0
        per_chunk = max(1, int(math.ceil(MIN_RUN_S / max(freq_cost(n_seg, symmetric, ground_s), 1e-9))))
        n_chunks = max(1, min(int(jobs), len(allf) // per_chunk))
    chunks = [allf[i::n_chunks] for i in range(n_chunks)]
    args = [(st, nec, head, n_seg, ch, [f for f in ch if f in rp], symmetric) for ch in chunks]
    count = [0]
    count_lock = threading.Lock()

    def run(a):
        if gate is None:
            part = _simulate_chunk(*a)
        else:
            with gate:
                part = _simulate_chunk(*a)
        if on_done is not None:
            with count_lock:         # callbacks arrive in the order of their counts
                count[0] += len(a[4])
                on_done(count[0], len(allf))
        return part

    if n_chunks > 1:
        with ThreadPoolExecutor(max_workers=max(1, min(int(jobs), n_chunks))) as ex:
            parts = list(ex.map(run, args))
    else:
        parts = [run(args[0])]
    by_f: Dict[float, FreqResult] = {}
    for ch, (ok, msg, res) in zip(chunks, parts):
        if not ok:
            for ev in out.values():
                ev.ok, ev.note = False, msg
            return out
        by_f.update(zip(ch, res))
    ground = st.ground == "real"
    for n, fl in plan.items():
        ev = out[n]
        for f in fl:
            r = by_f[key(f)]
            ev.freqs.append(f)
            ev.z.append(r.z)
            ev.swr.append(vswr_from_z(r.z, st.z0))
        if n in pat_f:
            pattern = by_f[key(pat_f[n])].pattern
            m = pattern_metrics(pattern, ground)
            if keep_pattern:
                ev.pattern = pattern
            if m:
                ev.gain_dbi, ev.fb_db, ev.fr_worst_db = m["gain"], m["fb"], m["fr"]
                ev.takeoff_deg, ev.az_peak_deg = m["toa"], m["az"]
            else:
                ev.ok, ev.note = False, "no radiation pattern"
    return out
