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
hexbeam_opt.py - Dimension optimiser for the Hexbeam Studio toolkit.

Every simulation of the optimiser, the final sweep and the exported deck uses the
SAME complete antenna: all active bands, driven elements wired in parallel through
the feed bus, isolated reflectors, one segmentation basis (``Design.seg_freq``).

The flow:

  1. starting geometry: the dimensions the design already holds, plus the empirical
     starting geometry (template scaled by wavelength) for every band that has none.
     A band is *tuned* (``BandParams.tuned``) once the optimiser has optimised it together
     with the rest of the antenna.  The dimensions of a tuned band are never reset: a new
     run only improves them.  The bands that are not tuned (the first run, a band added
     later, the result of "initial dimensions") are searched from their starting geometry.
     When tuned and new bands are mixed there are two phases: first the new bands alone
     (stages A, B and C, the tuned bands are in the structure but keep their dimensions),
     then the complete antenna (stages B and C, every band starting from its current
     dimensions).  When no band is tuned there is one phase over all bands; when all are
     tuned, only the second one;
  2. stage A (free space, coarse segmentation), only for the bands that are not tuned:
     for every band, from the lowest one, a Latin-hypercube sweep followed by a compass
     search, with ALL the other bands present (focus band: full frequency sweep, the
     others: three frequencies so that damage done to the neighbours is penalised);
  3. stage B: the same "focus + context" refinement, repeated for several passes
     (over the requested ground when ``b_real`` is set, which is the default for
     every quality; free space otherwise).  A single band only goes through it when
     it moves the search onto a real ground;
  4. stage C: polish over the requested ground at the final segmentation scale
     (``Settings.final_scale``), the one used by the final sweeps and the exported
     deck, so the optimised numbers are the reported numbers;
  5. penalised score = VSWR penalty + front-to-back penalty - gain bonus;
  6. Pareto front built from the candidates of the final stage only;
  7. final full-band sweep (all bands in every nec2c run, patterns at the band
     centres) and a whole-structure segmentation convergence check against finer
     meshes (the feed-zone mesh is refined together with the rest of the structure).

Speed: every nec2c run exploits the mirror symmetry of the structure (half model
plus a GX card, identical to the full structure); candidates are scored in parallel
on a persistent thread pool, repeated candidates are served from a cache, and the
long frequency lists of the final sweeps are split into parallel chunks.

The free parameters of a band are [ra, rr, yt, gap, dz]; the driven-element tips and
the reflector tips share the same |y| (``yt``) and ``dz`` is the vertical distance to the
next higher-frequency band of the stack, so the element lengths AND the spacing between
the band antennas are tuned together (the highest-frequency band is the reference of the
stack and has no ``dz``).  All the numerical work is done by nec2c (method of moments).
"""

from __future__ import annotations

import math
import os
import random
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field, replace
from typing import Callable, Dict, List, Optional, Tuple

import numpy as np

from hexbeam_core import (Band, BandEval, BandParams, Design, assign_heights, auto_rmax,
                          close_wire_threshold, complete_params, evaluate_multi, find_nec2c,
                          freq_list, symmetry_ok, validate_geometry, validate_settings)
from i18n import tr

ProgressCb = Optional[Callable[[str, float, str], None]]

PARAM_NAMES = ("ra", "rr", "yt", "gap", "dz")


# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------


def vswr_penalty(v: float, target: float = 1.5) -> float:
    """<=t -> 0, <=2t -> linear 0..1, <=4t -> linear 1..3, >4t -> 3 + 5 log10(v/4t)."""
    if v <= target:
        return 0.0
    if v <= 2.0 * target:
        return (v - target) / target
    if v <= 4.0 * target:
        return 1.0 + (v - 2.0 * target) / target
    return 3.0 + math.log10(v / (4.0 * target)) * 5.0


def score_eval(ev: BandEval, st) -> float:
    """Lower is better.  Failed simulations, and simulations whose results are not
    finite numbers, get a huge score."""
    if not ev.ok or not ev.swr:
        return 1e3
    if not all(math.isfinite(x) for x in ev.swr):
        return 1e3
    if not (math.isfinite(ev.gain_dbi) and math.isfinite(ev.az_peak_deg)):
        return 1e3
    t = st.swr_target
    s = sum(vswr_penalty(x, t) for x in ev.swr) / len(ev.swr)
    s += 0.5 * vswr_penalty(max(ev.swr), t)
    fb = ev.fb_db
    if not math.isfinite(fb):
        s += 5.0
    else:
        deficit = max(0.0, st.fb_target_db - fb) / 3.0
        s += 0.6 * deficit + 0.1 * deficit * deficit
    az = abs(((ev.az_peak_deg + 180.0) % 360.0) - 180.0)
    if az > 25.0:           # the beam must point to the front (+X)
        s += 5.0
    if st.ground != "real" and math.isfinite(ev.takeoff_deg):
        s += 0.05 * max(0.0, abs(ev.takeoff_deg) - 10.0) / 5.0   # beam near the horizon
    s -= 0.03 * ev.gain_dbi
    return s


@dataclass
class Candidate:
    """Summary of one scored candidate (focus-band metrics of its simulation)."""
    swr_mean: float
    swr_max: float
    fb: float
    gain: float
    score: float
    stage: str = ""


def pareto_front(cands: List[Candidate]) -> List[Candidate]:
    """Non-dominated set: minimise mean VSWR, maximise F/B and gain.  Only the
    candidates of the last stage that produced any are compared, because the
    stages differ in environment and segmentation."""
    stages = {c.stage for c in cands}
    for s in ("C", "B", "A"):
        if s in stages:
            cands = [c for c in cands if c.stage == s]
            break
    good = [c for c in cands if c.fb == c.fb and c.swr_mean < 50]
    if not good:
        return []
    m = np.array([[c.swr_mean, -c.fb, -c.gain] for c in good])      # all three minimised
    keep = np.ones(len(good), dtype=bool)
    for lo in range(0, len(good), 256):                             # blocks bound the memory
        blk = m[lo:lo + 256, None, :]
        dominated = ((m[None, :, :] <= blk).all(axis=2) & (m[None, :, :] < blk).any(axis=2)).any(axis=1)
        keep[lo:lo + 256] = ~dominated
    front = [c for c, k in zip(good, keep) if k]
    front.sort(key=lambda c: (c.swr_mean, c.score))
    return front


@dataclass
class ConvRow:
    band: str
    z_ref: complex
    z_fine: complex
    dz_pct: float
    swr_ref: float
    swr_fine: float
    ok: bool
    dv_max: float = 0.0      # largest VSWR change over the segment (lo, mid, hi)


@dataclass
class OptResult:
    design: Design
    evals: Dict[str, BandEval] = field(default_factory=dict)
    history: Dict[str, List[Candidate]] = field(default_factory=dict)
    pareto: Dict[str, List[Candidate]] = field(default_factory=dict)
    conv: List[ConvRow] = field(default_factory=list)
    log: List[str] = field(default_factory=list)
    bound_hits: Dict[str, List[Tuple[str, str]]] = field(default_factory=dict)
    n_sims: int = 0
    elapsed: float = 0.0
    cancelled: bool = False


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def variant(design: Design, name: str, vec: List[float]) -> Design:
    """Independent copy of the design with the parameters of one band replaced.
    The BandParams are copied, so nothing is shared with the original (the
    candidates are evaluated by concurrent threads)."""
    d = Design(design.bands, {k: replace(v) for k, v in design.params.items()},
               design.settings)
    old = d.params[name]
    d.params[name] = BandParams(vec[0], vec[2], vec[1], vec[2], vec[3], old.z,
                                vec[4] if len(vec) > 4 else old.dz, old.tuned)
    assign_heights(d, d.params)
    return d


def vec_of(p: BandParams) -> List[float]:
    """Optimisation vector [ra, rr, yt, gap, dz] (tips tied: yt_r = yt_d; dz = vertical
    distance to the next higher-frequency band)."""
    return [p.ra, p.rr, 0.5 * (p.yt_d + p.yt_r), p.gap, p.dz]


def stack_reference(design: Design) -> Optional[str]:
    """Band at the bottom of the stack (highest frequency): its height is the origin of
    the stack, so it has no spacing of its own to optimise."""
    bands = design.active_bands()
    return max(bands, key=lambda b: b.f_mid).name if bands else None


def band_radius(design: Design, band: Band) -> float:
    st = design.settings
    bands = design.active_bands()
    rmax = st.rmax_m if st.rmax_m > 0 else auto_rmax(bands)
    lam_max = max(b.lam for b in bands)
    return rmax * band.lam / lam_max


def bounds_for(design: Design, band: Band) -> Tuple[List[float], List[float]]:
    """Search box [ra, rr, yt, gap, dz] of a band.  A higher band may use up to 1.25 times its
    proportional radius, but never more than the radius of the lowest band.  The spacing
    to the next higher band runs from the minimum of the geometry mode to ``stack_max_m``
    (the reference band of the stack has none: its box is a point)."""
    st = design.settings
    rb = band_radius(design, band)
    rmax = st.rmax_m if st.rmax_m > 0 else auto_rmax(design.active_bands())
    rh = min(1.25 * rb, rmax)
    gap_lo = min(max(0.03 * rb, 1.2 * close_wire_threshold(st)), 0.5 * 0.45 * rb)
    least = st.min_z_step_m if st.geometry_mode == "flat" else st.stack_pitch_m
    most = max(least, st.stack_max_m)
    if band.name == stack_reference(design):
        most = least
    lo = [0.30 * rb, 0.30 * rb, 0.45 * rb, gap_lo, least]
    hi = [rh, rh, rh, 0.45 * rb, most]
    return lo, hi


def find_bound_hits(design: Design) -> Dict[str, List[Tuple[str, str]]]:
    """Parameters of every band that ended on one of their search bounds."""
    out: Dict[str, List[Tuple[str, str]]] = {}
    for b in design.active_bands():
        if b.name not in design.params:
            continue
        lo, hi = bounds_for(design, b)
        rb = band_radius(design, b)
        v = vec_of(design.params[b.name])
        hits = []
        for n, x, l, h in zip(PARAM_NAMES, v, lo, hi):
            if h - l < 1e-9:                    # fixed (reference band spacing, fixed stack)
                continue
            tol = min(2e-3 * rb, 0.02 * (h - l))      # the spacing range is far smaller than a radius
            if abs(x - l) < tol:
                hits.append((n, "lower"))
            elif abs(x - h) < tol:
                hits.append((n, "upper"))
        if hits:
            out[b.name] = hits
    return out


def suggest_rmax(design: Design, hits: Dict[str, List[Tuple[str, str]]]) -> float:
    """Larger ``rmax_m`` (m) worth trying when a radius of the lowest band ended on
    its upper bound (the box is limited by the maximum radius); 0 when none did."""
    act = design.active_bands()
    if not act or not hits:
        return 0.0
    lowest = max(act, key=lambda b: b.lam).name
    radial = [p for p, side in hits.get(lowest, []) if side == "upper" and p in ("ra", "rr", "yt")]
    if not radial:
        return 0.0
    st = design.settings
    rmax = st.rmax_m if st.rmax_m > 0 else auto_rmax(act)
    return round(1.1 * rmax, 3)


def default_jobs(st) -> int:
    if st.jobs and st.jobs > 0:
        return st.jobs
    try:
        n = len(os.sched_getaffinity(0))        # cores this process may use (containers, taskset)
    except (AttributeError, OSError):
        n = os.cpu_count() or 2
    return max(1, min(16, n))


NARROW_BAND = 0.01      # bands narrower than this fraction of their centre frequency need few frequencies


def context_freqs(b: Band, narrow: float = NARROW_BAND) -> List[float]:
    """Frequencies at which a band that is not being tuned is checked: its edges and
    centre, or only the centre when the band is narrower than ``narrow`` times its
    centre frequency (its VSWR hardly changes across it)."""
    if b.f_hi > b.f_lo and (b.f_hi - b.f_lo) >= narrow * b.f_mid:
        return [b.f_lo, b.f_mid, b.f_hi]
    return [b.f_mid]


def focus_freqs(b: Band, n: int) -> List[float]:
    """Frequencies of the full sweep of the band being tuned; a narrow band (see
    ``context_freqs``) needs at most three."""
    if (b.f_hi - b.f_lo) < NARROW_BAND * b.f_mid:
        n = min(n, 3)
    return freq_list(b.f_lo, b.f_hi, n)


# ---------------------------------------------------------------------------
# Optimiser
# ---------------------------------------------------------------------------

COARSE = 0.75   # segmentation scale of the global search (faster, small bias)
CONV_FACTORS = (1.0, 1.5, 2.0)   # the convergence check runs at final_scale x these factors
CONV_DZ_PCT = 10.0     # largest accepted impedance change (percent; about +-5 ohm at 50 ohm)
SWEEP_SHARE = 0.55     # share of the final-stage progress bar taken by the final sweep
SETTLED = 1e-3         # summed relative score gain of a pass below which later passes are skipped
CONV_DV = 0.20         # largest accepted VSWR change (at VSWR <= 1.5; proportional above)


class Optimizer:
    """
    Multi-stage optimiser of the complete multi-band structure (see module doc).

    The caller's design is never modified while running: the search works on a
    private view of it and the result is stored in ``design.params`` at the end.
    """

    def __init__(self, design: Design, progress: ProgressCb = None,
                 cancel: Optional[threading.Event] = None,
                 n_global: int = 96, n_top: int = 3, passes: int = 2,
                 refine_min_step: float = 0.004, c_rounds: int = 2,
                 c_budget: int = 96, b_real: bool = True):
        self.design = design
        self.st = design.settings
        self.lang = design.settings.lang
        self.progress = progress
        self.cancel = cancel or threading.Event()
        self.n_global = n_global
        self.n_top = n_top
        self.passes = passes
        self.refine_min_step = refine_min_step
        self.c_rounds = c_rounds
        self.c_budget = c_budget
        self.b_real = b_real
        self.jobs = default_jobs(self.st)
        self._gate = threading.BoundedSemaphore(self.jobs)   # nec2c processes running at once <= jobs
        self.result = OptResult(design)
        self.n_sims = 0
        self.stage = ""
        self._lock = threading.Lock()
        self._emit_lock = threading.Lock()   # serialises the progress messages (see ``_emit``)
        self._pool: Optional[ThreadPoolExecutor] = None
        self._cache: Dict[tuple, Tuple[float, BandEval]] = {}
        self._t0 = time.time()
        self._unit = (0.0, 0.0, "", 1)
        self._final_span = (0.0, 1.0)
        self._unit_done = 0
        self._high = 0.0                # highest progress fraction reported so far
        self.real = self.st.ground == "real"
        self.free_st = replace(self.st, ground="free") if self.real else self.st
        self.b_st = (replace(self.st, ground_rc=True)
                     if self.real and self.st.fast_ground_search else self.st)
        self.work = Design(design.bands, {}, self.free_st)

    # -- plumbing ----------------------------------------------------------
    def _t(self, key: str, *args) -> str:
        s = tr(self.lang, key)
        return s % args if args else s

    def _log(self, msg: str) -> None:
        self.result.log.append(msg)
        if self.progress:
            self.progress("log", -1.0, msg)

    def _mono(self, frac: float) -> float:
        """``frac`` limited to [0, 1] and never below what was already reported, so the
        progress bar only moves forward."""
        with self._lock:
            self._high = max(self._high, max(0.0, min(1.0, frac)))
            return self._high

    def _emit(self, kind: str, frac: float, msg: str) -> None:
        """Send a progress message.  The fraction is fixed and the message delivered under
        one lock, so worker threads cannot hand the callback a smaller fraction after a
        larger one."""
        if self.progress:
            with self._emit_lock:
                self.progress(kind, self._mono(frac), msg)

    def _prog(self, frac: float, msg: str) -> None:
        self._emit("progress", frac, msg)

    def _begin(self, frac0: float, frac1: float, msg: str, expected: int) -> None:
        """Start a unit of work (a search of one band): the bar then advances with
        every scored candidate between ``frac0`` and ``frac1``."""
        with self._lock:
            self._unit = (frac0, frac1, msg, max(1, expected))
            self._unit_done = 0
        self._prog(frac0, msg)

    def _bump(self) -> None:
        if not self.progress:
            return
        with self._emit_lock:
            with self._lock:
                f0, f1, msg, expected = self._unit
                self._unit_done += 1
                n = self._unit_done
            if f1 > f0:
                frac = f0 + (f1 - f0) * min(0.98, n / expected)
                self.progress("tick", self._mono(frac), "%s  [%d, %s]" % (
                    msg, n, format_elapsed(time.time() - self._t0)))

    def _map(self, fn, items):
        if self.jobs > 1 and len(items) > 1:
            if self._pool is None:
                self._pool = ThreadPoolExecutor(max_workers=self.jobs)
            return list(self._pool.map(fn, items))
        return [fn(x) for x in items]

    # -- objective -----------------------------------------------------------
    def _objective(self, design: Design, focus: Band, n_freq: int, scale: float,
                   jobs: int = 1) -> Tuple[float, BandEval, bool]:
        """Score of a candidate structure (lower is better): the focus band gets a
        full sweep, every other band three frequencies; patterns at band centres.
        Identical candidates (same ground, focus, sweep size, scale and dimensions of
        every band) are evaluated once.  The last item tells whether the score was just
        computed (False: served from the cache)."""
        bands = design.active_bands()
        key = (design.settings.ground, design.settings.ground_rc, focus.name, n_freq, scale,
               tuple((b.name, tuple(round(x, 9) for x in vec_of(design.params[b.name])))
                     for b in bands))        # dimensions that differ below a nanometre are one candidate
        with self._lock:
            hit = self._cache.get(key)
        if hit is not None:
            return hit[0], hit[1], False
        plan = {b.name: (focus_freqs(b, n_freq) if b.name == focus.name
                         else context_freqs(b)) for b in bands}
        res = evaluate_multi(design, plan, [b.name for b in bands], scale, jobs=jobs,
                             keep_pattern=False, gate=self._gate)
        ev = res[focus.name]
        total = score_eval(ev, design.settings) * focus.weight
        worst = total
        for b in bands:
            if b.name != focus.name and b.name in res:
                sb = score_eval(res[b.name], design.settings) * b.weight
                total += 0.7 * sb
                worst = max(worst, sb)
        if len(bands) > 1:
            total += 0.3 * worst
        with self._lock:
            self.n_sims += 1
            if ev.ok:
                self._cache[key] = (total, ev)
        return total, ev, True

    def _score_vec(self, design: Design, band: Band, vec: List[float],
                   n_freq: int, scale: float, hist: List[Candidate],
                   jobs: int = 1) -> Tuple[float, BandEval]:
        if self.cancel.is_set():
            return 1e3, BandEval(band.name, ok=False)
        d = variant(design, band.name, vec)
        if validate_geometry(d, only=("close_wires",)):
            return 1e3, BandEval(band.name, ok=False, note="geometry")
        s, ev, fresh = self._objective(d, band, n_freq, scale, jobs)
        self._bump()
        if fresh and ev.ok and ev.fb_db == ev.fb_db:       # a repeated candidate is recorded once
            with self._lock:
                hist.append(Candidate(ev.swr_mean, ev.swr_max, ev.fb_db, ev.gain_dbi, s, self.stage))
        return s, ev

    def _batch(self, design: Design, band: Band, vecs: List[List[float]],
               n_freq: int, scale: float,
               hist: List[Candidate]) -> List[Tuple[float, List[float]]]:
        """Score several candidates at once.  The cores are shared between them: when there
        are fewer candidates than cores (the neighbours of a compass step, a handful of
        top candidates) every candidate also splits its frequency list over the spare
        cores (rounded up, so none of them stays idle), while the gate keeps the number
        of nec2c processes running at once at ``jobs``; the numbers are the same."""
        spare = max(1, -(-self.jobs // max(1, len(vecs))))
        return self._map(lambda v: (self._score_vec(design, band, v, n_freq, scale,
                                                    hist, spare)[0], v), vecs)

    # -- search primitives -----------------------------------------------------
    def _lhs_valid(self, design: Design, band: Band, lo: List[float], hi: List[float],
                   n: int, rng: random.Random) -> List[List[float]]:
        """Up to ``n`` Latin-hypercube candidates that pass the geometric clearance check.
        Rejecting a candidate costs a millisecond while simulating it costs seconds, and a
        large part of the box (wires of neighbouring bands too close) is invalid, so the
        sample is drawn again until ``n`` valid points exist (at most 6 rounds)."""
        out: List[List[float]] = []
        for _ in range(6):
            for v in self._lhs(lo, hi, n, rng):
                if not validate_geometry(variant(design, band.name, v), only=("close_wires",)):
                    out.append(v)
            if len(out) >= n:
                break
        return out[:n]

    def _lhs(self, lo: List[float], hi: List[float], n: int,
             rng: random.Random) -> List[List[float]]:
        dims = len(lo)
        cols = []
        for k in range(dims):
            idx = list(range(n))
            rng.shuffle(idx)
            cols.append([(i + rng.random()) / n for i in idx])
        return [[lo[k] + cols[k][j] * (hi[k] - lo[k]) for k in range(dims)]
                for j in range(n)]

    def _local(self, design: Design, band: Band, v0: List[float], s0: float,
               lo: List[float], hi: List[float], hist: List[Candidate],
               n_freq: int, scale: float,
               step0: float = 0.06, budget: int = 500) -> Tuple[List[float], float]:
        """Compass search: all 2n neighbours per iteration; the step halves when none
        improves.  The step of every parameter is proportional to its search range
        (``step0`` * rb for the radii), and the search stops when every step is
        below ``refine_min_step`` of that scale or ``budget`` neighbours were scored."""
        span = [(hi[i] - lo[i]) / 0.95 if hi[i] - lo[i] > 1e-9 else 0.0 for i in range(len(v0))]
        step = [step0 * x for x in span]
        floor = [self.refine_min_step * x for x in span]
        v, best, used = list(v0), s0, 0
        while any(step[i] > floor[i] for i in range(len(step))) and used < budget:
            if self.cancel.is_set():
                break
            neigh = []
            for i in range(len(v)):
                for sg in (+1.0, -1.0):
                    w = list(v)
                    w[i] = min(hi[i], max(lo[i], w[i] + sg * step[i]))
                    if w != v:
                        neigh.append(w)
            res = self._batch(design, band, neigh, n_freq, scale, hist)
            used += len(neigh)
            if res:
                s, w = min(res, key=lambda t: t[0])
                if s < best - 1e-9:
                    best, v = s, w
                    continue
            step = [x * 0.5 for x in step]
        return v, best

    # -- stage A ---------------------------------------------------------------
    def global_search(self, band: Band, frac0: float, frac1: float) -> None:
        """Latin-hypercube sweep + compass refinement of one band, all bands present."""
        name = band.name
        rb = band_radius(self.work, band)
        lo, hi = bounds_for(self.work, band)
        hist = self.result.history.setdefault(name, [])
        cur = [min(hi[i], max(lo[i], x)) for i, x in enumerate(vec_of(self.work.params[name]))]
        rng = random.Random(1234 + int(band.f_mid * 100))
        vecs = [cur] + self._lhs_valid(self.work, band, lo, hi, self.n_global, rng)
        self._begin(frac0, frac1, self._t("opt.p_global", name, len(vecs)),
                    len(vecs) + 100 * self.n_top)
        res = self._batch(self.work, band, vecs, 3, COARSE, hist)
        if self.cancel.is_set() or not res:
            return
        res.sort(key=lambda t: t[0])
        tops = []
        for s, v in res:
            if all(max(abs(v[k] - t[1][k]) for k in range(len(v))) > 0.04 * rb
                   for t in tops):
                tops.append((s, v))
            if len(tops) >= self.n_top:
                break
        tops = [(self._score_vec(self.work, band, v, self.st.n_freq_opt, COARSE,
                                 hist, self.jobs)[0], v) for _, v in tops]
        best_v, best_s = tops[0][1], 1e9
        for k, (s, v) in enumerate(tops):
            if self.cancel.is_set():
                return
            self._prog(frac0 + (frac1 - frac0) * (0.4 + 0.6 * k / len(tops)),
                       self._t("opt.p_refine", name, k + 1, len(tops)))
            with self._lock:
                self._unit = (self._unit[0], self._unit[1], self._t("opt.p_refine", name, k + 1, len(tops)),
                              self._unit[3])
            v2, s2 = self._local(self.work, band, v, s, lo, hi, hist,
                                 self.st.n_freq_opt, COARSE)
            if s2 < best_s:
                best_s, best_v = s2, v2
        self.work.params = variant(self.work, name, best_v).params
        self._log(self._t("opt.l_global", name, best_s, *best_v))

    # -- stages B and C ---------------------------------------------------------
    def joint(self, band: Band, frac0: float, frac1: float, tag: str,
              scale: float, step0: float, budget: int) -> float:
        """Joint search of one band over the complete structure.  Returns the relative
        improvement of the score."""
        name = band.name
        lo, hi = bounds_for(self.work, band)
        hist = self.result.history.setdefault(name, [])
        cur = vec_of(self.work.params[name])
        cur = [min(hi[i], max(lo[i], cur[i])) for i in range(len(cur))]
        self._begin(frac0, frac1, self._t("opt.p_joint", tag, name), min(budget, 120) + 1)
        s0, _ = self._score_vec(self.work, band, cur, self.st.n_freq_opt, scale, hist,
                                self.jobs)
        v, s = self._local(self.work, band, cur, s0, lo, hi, hist,
                           self.st.n_freq_opt, scale, step0, budget)
        self.work.params = variant(self.work, name, v).params
        self._log(self._t("opt.l_joint", tag, name, s0, s, *v))
        return (s0 - s) / max(abs(s0), 1e-9)

    # -- full run --------------------------------------------------------------
    def run(self) -> OptResult:
        try:
            return self._run()
        finally:
            if self._pool is not None:
                self._pool.shutdown(wait=True)
                self._pool = None

    def _phase_units(self, targets: int, cold: bool, joint: bool) -> int:
        """Progress units of one phase: a global search per band that is not tuned, ``passes``
        joint searches per band (stage B) and ``c_rounds`` of them again (stage C)."""
        return (targets if cold else 0) + (self.passes * targets if joint else 0) + targets * self.c_rounds

    def _tune(self, targets: List[Band], cold: bool, joint: bool, done: int, units: int) -> int:
        """One phase over ``targets``: the other active bands are part of the structure and keep
        their dimensions.  Stage A (global search) runs only when ``cold``; stage B when ``joint``;
        stage C always.  ``done`` is the number of progress units used so far, out of ``units``;
        returns the new count."""
        nt = len(targets)
        if cold:
            self.stage = "A"
            self.work.settings = self.free_st
            for b in targets:                        # stage A (lowest band first)
                if self.cancel.is_set():
                    break
                self.global_search(b, done / units, (done + 1) / units)
                done += 1
            assign_heights(self.work, self.work.params)
        if joint:
            self.stage = "B"
            self.work.settings = self.b_st if (self.b_real and self.real) else self.free_st
            for ps in range(self.passes):            # stage B
                order = list(reversed(targets)) if ps % 2 == 0 else list(targets)
                gain = 0.0
                for b in order:
                    if self.cancel.is_set():
                        break
                    gain += self.joint(b, done / units, (done + 1) / units, "B%d" % (ps + 1),
                                       1.0, 0.05, 260)
                    done += 1
                if gain < SETTLED and ps < self.passes - 1:
                    done += (self.passes - 1 - ps) * nt      # settled: later passes would not move
                    break
        self.stage = "C"
        self.work.settings = self.st
        if self.real:
            self._log(self._t("opt.l_ground", self.st.ground_class, self.st.hub_height_m))
        for rd in range(self.c_rounds):              # stage C: full resolution polish
            order = list(targets) if rd % 2 == 0 else list(reversed(targets))
            gain = 0.0
            for b in order:
                if self.cancel.is_set():
                    break
                gain += self.joint(b, done / units, (done + 1) / units, "C%d" % (rd + 1),
                                   self.st.final_scale, 0.025, self.c_budget)
                done += 1
            if gain < SETTLED and rd < self.c_rounds - 1:
                done += (self.c_rounds - 1 - rd) * nt
                break
        return done

    def _run(self) -> OptResult:
        d = self.design
        if not find_nec2c(self.st.nec2c):
            raise RuntimeError(tr(self.lang, "opt.err_nec"))
        errs = validate_settings(d)
        if errs:
            raise ValueError("; ".join(tr(self.lang, k) % a if a else tr(self.lang, k)
                                       for k, a in errs))
        if self.st.symmetry:
            symmetry_ok(find_nec2c(self.st.nec2c))      # one check before the worker threads start
        bands = d.active_bands()
        self.work.params = complete_params(d)[0]    # the bands without dimensions get the starting geometry
        bad = validate_geometry(self.work)
        if bad:
            raise ValueError(self._t("opt.err_geom", bad[0]))
        probe = evaluate_multi(self.work, {b.name: [b.f_mid] for b in bands}, [], COARSE)
        if not all(e.ok for e in probe.values()):
            raise RuntimeError(self._t("opt.err_sim") % next(
                (e.note for e in probe.values() if e.note), "nec2c"))
        fresh = [b for b in bands if not self.work.params[b.name].tuned]
        if fresh and len(fresh) < len(bands):
            phases = [(fresh, True), (bands, False)]    # the new bands first, then the whole antenna
        else:
            if not fresh:
                self._log(self._t("opt.l_kept"))
            phases = [(bands, bool(fresh))]
        # stage B couples the bands, and moves the search onto the real ground before the polish
        joint_stage = len(bands) > 1 or (self.b_real and self.real)
        units = 1 + sum(self._phase_units(len(t), cold, joint_stage) for t, cold in phases)
        done = 0
        for k, (targets, cold) in enumerate(phases):
            if self.cancel.is_set():
                break
            if len(phases) > 1:
                self._log(self._t("opt.l_phase_new", ", ".join(b.name for b in targets)) if k == 0
                          else self._t("opt.l_phase_all"))
            if k > 0:
                self.result.history.clear()        # the candidates and the Pareto fronts are those of the last phase
            done = self._tune(targets, cold, joint_stage, done, units)
            if not self.cancel.is_set():
                for b in targets:
                    self.work.params[b.name].tuned = True
        d.params = self.work.params
        self.result.cancelled = self.cancel.is_set()
        self._final_span = (done / units, 1.0)
        self._prog(done / units, self._t("opt.p_final"))
        self.finalise()
        self.result.n_sims = self.n_sims
        self.result.elapsed = time.time() - self._t0
        for name, h in self.result.history.items():
            self.result.pareto[name] = pareto_front(h)
        self.result.bound_hits = find_bound_hits(d)
        for name, hits in self.result.bound_hits.items():
            for p, side in hits:
                self._log(self._t("opt.l_bound", name, p, self._t("opt." + side)))
        hint = suggest_rmax(d, self.result.bound_hits)
        if hint:
            self._log(self._t("opt.l_bound_hint", hint))
        if self.result.cancelled:
            self._log(self._t("opt.cancelled"))
        self._prog(1.0, self._t("opt.p_done"))
        return self.result

    def finalise(self) -> None:
        self._log(self._t("opt.l_final"))
        f0, f1 = self._final_span
        split = f0 + SWEEP_SHARE * (f1 - f0)
        full_sweep(self.design, self.result, self.jobs, self.progress, lang=self.lang,
                   span=(f0, split))
        if self.cancel.is_set():
            return
        convergence_check(self.design, self.result, self.jobs, progress=self.progress,
                          span=(split, f1), ref=self.result.evals)
        for row in self.result.conv:
            if not row.ok:
                self._log(self._t("opt.l_conv_warn", row.band, row.dz_pct, row.dv_max))


# ---------------------------------------------------------------------------
# Final sweep and convergence
# ---------------------------------------------------------------------------


def format_elapsed(sec: float) -> str:
    """mm:ss (h:mm:ss from one hour) of a duration."""
    sec = int(max(0, sec))
    h, rem = divmod(sec, 3600)
    return "%d:%02d:%02d" % (h, rem // 60, rem % 60) if h else "%02d:%02d" % (rem // 60, rem % 60)


class EtaClock:
    """Elapsed time and estimated time to completion of a run, from its progress
    fraction.  ``note`` records the fractions of the progress messages (the highest one
    wins); ``stamp`` is the prefix of a log line: ``[mm:ss | ETA mm:ss]``."""

    def __init__(self, t0: Optional[float] = None):
        self.t0 = time.time() if t0 is None else t0
        self.frac = 0.0
        self._lock = threading.Lock()

    def note(self, frac: float) -> None:
        if frac >= 0.0:
            with self._lock:
                self.frac = max(self.frac, min(1.0, frac))

    def elapsed(self) -> float:
        return time.time() - self.t0

    def remaining(self) -> str:
        """Estimated time left, '--:--' until 1 % is done."""
        with self._lock:
            f = self.frac
        if f >= 1.0:
            return format_elapsed(0)
        if f < 0.01:
            return "--:--"
        return format_elapsed(self.elapsed() * (1.0 - f) / f)

    def stamp(self) -> str:
        return "[%s | ETA %s]" % (format_elapsed(self.elapsed()), self.remaining())


class SimMeter:
    """Progress of several consecutive ``evaluate_multi`` calls: every finished nec2c
    run advances the bar between ``lo`` and ``hi`` and sends a "tick" message with
    the number of frequencies done.  ``callback(k)`` gives the ``on_done`` function
    of the k-th call."""

    def __init__(self, progress: ProgressCb, label: str, lo: float, hi: float,
                 total: int, t0: Optional[float] = None):
        self.progress, self.label, self.lo, self.hi = progress, label, lo, hi
        self.total = max(1, total)
        self.t0 = time.time() if t0 is None else t0
        self.done: Dict[int, int] = {}
        self.lock = threading.Lock()

    def callback(self, k: int):
        def on_done(done: int, _total: int) -> None:
            with self.lock:          # the count and its message stay in step across threads
                self.done[k] = max(self.done.get(k, 0), done)
                n = sum(self.done.values())
                if self.progress:
                    self.progress("tick", self.lo + (self.hi - self.lo) * min(1.0, n / self.total),
                                  "%s  [%d/%d, %s]" % (self.label, n, self.total,
                                                       format_elapsed(time.time() - self.t0)))
        return on_done


def freq_count(plan: Dict[str, List[float]], centres: Dict[str, float]) -> int:
    """Number of distinct frequencies ``evaluate_multi`` simulates for ``plan``."""
    return len({round(f, 5) for fl in plan.values() for f in fl} |
               {round(f, 5) for f in centres.values()})


def display_range(b: Band) -> Tuple[float, float]:
    """Frequency range of the wide display sweep (segment plus a margin)."""
    m = max(0.6 * (b.f_hi - b.f_lo), 0.04 * b.f_mid)
    return b.f_lo - m, b.f_hi + m


def sweep_points(b: Band, n: int) -> int:
    """Number of frequencies of the fine sweep of a band.  The centre frequency is always
    one of them (odd count: the pattern and the convergence check then reuse its run),
    and a band narrower than ``NARROW_BAND`` of its centre frequency, whose VSWR hardly
    changes across it, needs at most 7."""
    if n >= 3 and n % 2 == 0:
        n += 1
    if (b.f_hi - b.f_lo) < NARROW_BAND * b.f_mid:
        n = min(n, 7)
    return max(1, n)


def extension_freqs(b: Band, n: int) -> List[float]:
    """Frequencies of the wide display sweep that lie OUTSIDE the segment.  The ones inside
    it are already simulated by the fine sweep, so the display sweep only adds the two
    margins, with the spacing that ``n`` points over the whole display range would have."""
    lo, hi = display_range(b)
    k = max(2, int(round((b.f_lo - lo) * max(1, n - 1) / (hi - lo))))
    left = [lo + i * (b.f_lo - lo) / k for i in range(k)]
    right = [b.f_hi + (i + 1) * (hi - b.f_hi) / k for i in range(k)]
    return left + right


def full_sweep(design: Design, result: OptResult, jobs: int = 2,
               progress: ProgressCb = None, n_ext: int = 31, lang: str = "es",
               span: Tuple[float, float] = (0.0, 1.0)) -> None:
    """Fine VSWR sweep of every segment (patterns every 5 degrees at the band
    centre) plus a wide display sweep.  The display sweep only simulates the margins
    outside the segment (the fine sweep already holds the frequencies inside it) and is
    stored merged with the fine sweep in ``ext_*``.  The complete structure is simulated
    for ALL bands at once, with the design's single segmentation basis; the frequency
    lists are one batch of independent runs spread over ``jobs`` processes.
    The progress bar covers ``span`` and advances with every finished nec2c run.
    Raises RuntimeError when nec2c cannot simulate the structure."""
    st = design.settings
    bands = design.active_bands()
    names = [b.name for b in bands]
    fine = Design(design.bands, design.params, replace(st, pattern_step_deg=5.0))
    plan_f = {b.name: freq_list(b.f_lo, b.f_hi, sweep_points(b, st.n_freq_final)) for b in bands}
    plan_x = {b.name: extension_freqs(b, n_ext) for b in bands}
    # both sweeps are one batch of independent frequencies, so every core stays busy
    # until the last frequency is done; the display sweep (the fine sweep plus the margins
    # outside the segment) is stored under "<band>+"
    plan = dict(plan_f)
    plan.update({n + "+": fl for n, fl in plan_x.items()})
    meter = SimMeter(progress, tr(lang, "opt.p_sweep"), span[0], span[1],
                     freq_count(plan, {b.name: b.f_mid for b in bands}))
    evs = evaluate_multi(fine, plan, names, st.final_scale, jobs=jobs,
                         on_done=meter.callback(0))
    for b in bands:
        if not (evs[b.name].ok and evs[b.name + "+"].ok):
            note = evs[b.name].note or evs[b.name + "+"].note or "nec2c"
            raise RuntimeError(tr(st.lang, "opt.err_sim") % note)
    for k, b in enumerate(bands):
        ev, ex_ev = evs[b.name], evs[b.name + "+"]
        rows = sorted(zip(ev.freqs + ex_ev.freqs, ev.swr + ex_ev.swr, ev.z + ex_ev.z),
                      key=lambda t: t[0])
        ev.ext_freqs = [r[0] for r in rows]
        ev.ext_swr = [r[1] for r in rows]
        ev.ext_z = [r[2] for r in rows]
        result.evals[b.name] = ev
        if progress:
            progress("log", -1.0, tr(lang, "opt.l_sweep") % (
                b.name, b.f_lo, b.f_hi, len(ev.freqs), len(ex_ev.freqs)))
    if progress:
        progress("progress", span[1], tr(lang, "opt.p_sweep"))


def share_jobs(weights: List[float], jobs: int) -> List[int]:
    """Split ``jobs`` workers over tasks of the given relative cost: every task gets at
    least one and the workers beyond that go, one at a time, to the task with the most
    cost per worker (the shares add up to ``jobs`` when there are at least as many jobs as
    tasks)."""
    share = [1] * len(weights)
    for _ in range(max(0, jobs - len(weights))):
        k = max(range(len(weights)), key=lambda i: weights[i] / share[i])
        share[k] += 1
    return share


def convergence_check(design: Design, result: OptResult, jobs: int = 2,
                      scales: Optional[Tuple[float, ...]] = None,
                      progress: ProgressCb = None,
                      span: Tuple[float, float] = (0.0, 1.0),
                      ref: Optional[Dict[str, BandEval]] = None) -> None:
    """Whole-structure segmentation study.  The structure (feed zone included, whose
    segments shrink with the scale) is re-simulated with every scale of ``scales``
    (default: ``Settings.final_scale`` times ``CONV_FACTORS``) at the band edges
    and centre.  The first scale is the reference, i.e. the mesh of the reported
    numbers.  A band passes when, for every finer scale, the centre impedance changes by less than
    ``CONV_DZ_PCT`` percent (relative to the larger of |Z| and Z0, so reactive
    points with a small |Z| are not judged leniently) and the VSWR at the three
    frequencies changes by less than ``CONV_DV``, a bound that grows in proportion to
    the VSWR itself above 1.5 (an absolute VSWR change is meaningless for a badly
    mismatched antenna).  ``ref`` holds the final sweep of the structure at the first
    scale: the band's results at the checked frequencies are taken from it when it
    holds them, and only the finer scales are simulated.  The progress bar covers
    ``span`` and advances with every finished nec2c run.  With a single scale there
    is no finer mesh to compare with and every band passes with zero differences."""
    bands = design.active_bands()
    z0 = design.settings.z0
    scales = scales or tuple(design.settings.final_scale * k for k in CONV_FACTORS)
    plan = {b.name: context_freqs(b, 0.0) for b in bands}
    first: Dict[str, BandEval] = {}
    if ref and abs(scales[0] - design.settings.final_scale) < 1e-9:
        for b in bands:
            e = ref.get(b.name)
            at = {round(f, 5): i for i, f in enumerate(e.freqs)} if e and e.ok else {}
            idx = [at.get(round(f, 5)) for f in plan[b.name]]
            if idx and None not in idx:
                first[b.name] = BandEval(b.name, [e.freqs[i] for i in idx],
                                         [e.z[i] for i in idx], [e.swr[i] for i in idx])
    reuse = len(first) == len(bands) and len(scales) > 1
    todo = list(enumerate(scales))[1:] if reuse else list(enumerate(scales))
    # nec2c time grows with the cube of the segment count, so the cores are shared in
    # proportion to scale^3 and never more processes than ``jobs`` run at once
    share = share_jobs([ks[1] ** 3 for ks in todo], jobs)
    meter = SimMeter(progress, tr(design.settings.lang, "opt.p_conv"), span[0], span[1],
                     len(todo) * freq_count(plan, {}))
    with ThreadPoolExecutor(max_workers=max(1, min(len(todo), jobs))) as ex:
        runs = list(ex.map(lambda a: evaluate_multi(design, plan, [], a[0][1], jobs=a[1],
                                                    on_done=meter.callback(a[0][0])),
                           list(zip(todo, share))))
    if reuse:
        runs.insert(0, first)
    rows = []
    for b in bands:
        evs = [r[b.name] for r in runs]
        if not all(e.ok and e.z for e in evs):
            rows.append(ConvRow(b.name, 0j, 0j, 999.0, 999.0, 999.0, False, 999.0))
            continue
        mid = len(evs[0].z) // 2
        zr = evs[0].z[mid]
        dz = max((abs(e.z[mid] - zr) for e in evs[1:]), default=0.0) / max(abs(zr), z0) * 100.0
        dv = max((abs(e.swr[i] - evs[0].swr[i]) for e in evs[1:] for i in range(len(e.swr))),
                 default=0.0)
        dv_ok = all(abs(e.swr[i] - evs[0].swr[i]) < CONV_DV * max(1.0, evs[0].swr[i] / 1.5)
                    for e in evs[1:] for i in range(len(e.swr)))
        rows.append(ConvRow(b.name, zr, evs[-1].z[mid], dz, evs[0].swr[mid],
                            evs[-1].swr[mid], dz < CONV_DZ_PCT and dv_ok, dv))
    result.conv = rows


def simulate_current(design: Design, progress: ProgressCb = None) -> OptResult:
    """Simulate the design as it is (no optimisation).  The dimensions it holds are used as they
    are; a band without dimensions gets the starting geometry."""
    lang = design.settings.lang
    errs = validate_settings(design)
    if errs:
        raise ValueError("; ".join(tr(lang, k) % a if a else tr(lang, k) for k, a in errs))
    res = OptResult(design)
    design.params = complete_params(design)[0]      # only the bands without dimensions get the starting geometry
    bad = validate_geometry(design)
    if bad:
        raise ValueError(tr(lang, "opt.err_geom") % (bad[0],))
    jobs = default_jobs(design.settings)
    if progress:
        progress("log", -1.0, tr(lang, "opt.l_start") % (len(design.active_bands()), jobs))
    full_sweep(design, res, jobs, progress, lang=lang, span=(0.0, SWEEP_SHARE))
    if progress:
        progress("log", -1.0, tr(lang, "opt.l_conv"))
    convergence_check(design, res, jobs, progress=progress, span=(SWEEP_SHARE, 1.0),
                      ref=res.evals)
    if progress:
        for row in res.conv:
            if not row.ok:
                progress("log", -1.0, tr(lang, "opt.l_conv_warn") % (row.band, row.dz_pct, row.dv_max))
        progress("progress", 1.0, tr(lang, "opt.p_done"))
    return res
