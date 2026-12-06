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
hexbeam_pattern.py - smooth (continuous) radiation-pattern helpers.

The nec2c RP table is a coarse (theta, phi) grid.  Here it is resampled on a
dense grid with separable Catmull-Rom interpolation of the linear power
(periodic in azimuth), so the cuts and the 3-D surface are continuous.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

import numpy as np

from hexbeam_core import NULL_DB

FLOOR_DB = 40.0     # dynamic range shown, below the peak gain


def _cr(A: np.ndarray, idx: np.ndarray, axis: int, periodic: bool) -> np.ndarray:
    """Catmull-Rom resampling of A along axis at fractional indices idx."""
    n = A.shape[axis]
    i0 = np.floor(idx).astype(int)
    t = idx - i0
    A = np.moveaxis(A, axis, 0)

    def at(k):
        k = np.mod(k, n) if periodic else np.clip(k, 0, n - 1)
        return A[k]

    p0, p1, p2, p3 = at(i0 - 1), at(i0), at(i0 + 1), at(i0 + 2)
    t = t.reshape((-1,) + (1,) * (A.ndim - 1))
    out = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2
                 + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    return np.moveaxis(out, 0, axis)


def grid_of(pattern: List[Tuple[float, float, float]]):
    """Regular (theta, phi) grid and gain matrix (dBi) from the RP triples."""
    ths = sorted({round(p[0], 4) for p in pattern})
    phs = sorted({round(p[1] % 360.0, 4) for p in pattern})
    ti = {t: i for i, t in enumerate(ths)}
    pi = {p: j for j, p in enumerate(phs)}
    G = np.full((len(ths), len(phs)), NULL_DB)
    for t, p, g in pattern:
        G[ti[round(t, 4)], pi[round(p % 360.0, 4)]] = g
    return np.array(ths), np.array(phs), G


def dense_pattern(pattern: List[Tuple[float, float, float]], step: float = 1.0
                  ) -> Optional[Dict[str, np.ndarray]]:
    """Dense grid: theta 0..tmax, phi 0..360 (inclusive), gain in dBi."""
    if not pattern:
        return None
    ths, phs, G = grid_of(pattern)
    gmax = float(G.max())
    if gmax <= NULL_DB or len(ths) < 2 or len(phs) < 4:
        return None
    G = np.where(G <= NULL_DB, gmax - 60.0, G)      # numerical zeros (horizon over ground)
    P = 10.0 ** (G / 10.0)
    dth = ths[1] - ths[0]
    dph = phs[1] - phs[0]
    t_new = np.arange(ths[0], ths[-1] + 1e-9, step)
    p_new = np.arange(0.0, 360.0 + 1e-9, step)
    Pt = _cr(P, (t_new - ths[0]) / dth, 0, False)
    Pd = _cr(Pt, p_new / dph, 1, True)
    Pd = np.maximum(Pd, 1e-9)
    return {"theta": t_new, "phi": p_new, "gain": 10.0 * np.log10(Pd)}


def cuts(dense: Dict[str, np.ndarray]) -> Dict[str, object]:
    """Azimuth cut at the peak elevation and the vertical plane through the peak."""
    th, ph, G = dense["theta"], dense["phi"], dense["gain"]
    it, ip = np.unravel_index(int(np.argmax(G)), G.shape)
    th0, ph0 = float(th[it]), float(ph[ip])
    az = G[it, :]
    step = ph[1] - ph[0]
    k = int(round(180.0 / step))
    ip_r = (ip + k) % (len(ph) - 1)
    el_f = G[:, ip]                      # theta 0..tmax along the peak azimuth
    el_r = G[:, ip_r]                    # same plane, opposite side
    return {"th0": th0, "ph0": ph0, "gmax": float(G.max()), "az": az, "el_f": el_f,
            "el_r": el_r, "theta": th, "phi": ph}
