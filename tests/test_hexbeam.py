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

"""Unit tests of Hexbeam Studio.  The tests that need nec2c are skipped when it is missing.

Run:  python3 -m unittest discover -s tests -v
"""

import collections
import glob
import json
import math
import os
import re
import shutil
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "src")
sys.path.insert(0, SRC)

import i18n  # noqa: E402
from hexbeam_build import cutlist_rows, make_build, plan_rolls  # noqa: E402
from hexbeam import OPTIONS, apply_options, build_parser  # noqa: E402
from hexbeam_core import (C0_MM, deck_head, deck_tail, NULL_PRINT_DB, BandEval, Design, FreqResult, assign_heights, build_wires, segment_distances, simulation_key, symmetry_ok, default_bands, evaluate_multi,  # noqa: E402
                          complete_params, feed_levels, find_nec2c, freq_list, initial_params, parse_output,
                          pattern_metrics, taper_lengths, validate_geometry,
                          validate_settings, vswr_from_z, write_deck, run_nec2c, nec_timeout)
from hexbeam_run import optimise  # noqa: E402
from hexbeam_opt import (SWEEP_SHARE, Optimizer, extension_freqs, simulate_current, Candidate, ConvRow,  # noqa: E402
                         bounds_for, find_bound_hits, pareto_front, score_eval, stack_reference,
                         share_jobs, suggest_rmax, sweep_points, variant, vec_of, vswr_penalty)
from hexbeam_report import bandwidth_swr2  # noqa: E402
import hexbeam_plans  # noqa: E402

NEC = bool(find_nec2c(""))
ALL = ["20m", "17m", "15m", "12m", "10m"]


def copy_band(b):
    from dataclasses import replace
    return replace(b)


def make_design(names=None, shape="U", mode="conformal", ground="free") -> Design:
    d = Design()
    d.bands = default_bands(names or ALL)
    d.settings.refl_shape = shape
    d.settings.geometry_mode = mode
    d.settings.ground = ground
    d.settings.lang = "en"
    d.params = initial_params(d)
    return d


class GeometryTests(unittest.TestCase):
    def test_valid_for_all_variants(self):
        for shape in ("U", "W"):
            for mode in ("conformal", "flat"):
                for n in range(1, 6):
                    d = make_design(ALL[:n], shape, mode)
                    self.assertEqual(validate_geometry(d), [], (shape, mode, n))
                    self.assertEqual(validate_settings(d), [])

    def test_seg_freq_is_highest_band_edge(self):
        d = make_design(["20m", "10m"])
        self.assertAlmostEqual(d.seg_freq(), 29.0)
        d.bands[0].active = True
        for b in d.bands:
            if b.name == "10m":
                b.active = False
        self.assertAlmostEqual(d.seg_freq(), 14.35)

    def test_conformal_stack_offsets(self):
        d = make_design()
        z = sorted(p.z for p in d.params.values())
        self.assertAlmostEqual(z[0], 0.0)
        self.assertAlmostEqual(z[1] - z[0], d.settings.stack_pitch_m)

    def test_feed_levels_sorted_lowest_first(self):
        lv = feed_levels(make_design())
        self.assertEqual([z for _, z in lv], sorted(z for _, z in lv))

    def test_json_round_trip_and_unknown_keys(self):
        d = make_design()
        text = d.to_json()
        d2 = Design.from_json(text)
        self.assertEqual(d2.to_json(), text)
        raw = json.loads(text)
        raw["settings"]["obsolete_key"] = 1
        raw["params"]["20m"]["obsolete_key"] = 2
        raw["bands"][0]["obsolete_key"] = 3
        d3 = Design.from_json(json.dumps(raw))
        self.assertEqual(d3.to_json(), text)

    def test_validate_settings_reports_errors(self):
        d = make_design()
        d.settings.feed_gap_m = 0.0
        d.settings.geometry_mode = "cubic"
        keys = [k for k, _ in validate_settings(d)]
        self.assertIn("val.feed_gap", keys)
        self.assertIn("val.geom_mode", keys)


class BuildTests(unittest.TestCase):
    def test_cutlist_contains_bus_jumpers(self):
        d = make_design()
        b = make_build(d, "en")
        self.assertEqual(len(b.jumpers), len(ALL) - 1)
        rows = cutlist_rows(b, "en")
        self.assertEqual(sum(1 for r in rows if r[0] == i18n.tr("en", "bld.jumper")), len(ALL) - 1)
        lengths = [j.length for j in b.jumpers]
        self.assertAlmostEqual(sum(lengths), d.settings.stack_pitch_m * (len(ALL) - 1), places=6)

    def test_wire_total_includes_jumpers(self):
        b = make_build(make_design(), "en")
        pieces = sum(2 * x.driver_half_cut + x.refl_cut for x in b.bands)
        pieces += sum(2 * j.cut for j in b.jumpers)
        self.assertAlmostEqual(b.wire_total, pieces, places=6)


def wire_components(wires):
    """Connected components (sets of wire tags) of a NEC wire list."""
    key = lambda p: tuple(round(x, 5) for x in p)  # noqa: E731
    ends = collections.defaultdict(list)
    for w in wires:
        ends[key(w.p1)].append(w.tag)
        ends[key(w.p2)].append(w.tag)
    adj = collections.defaultdict(set)
    for tags in ends.values():
        for a in tags:
            adj[a].update(t for t in tags if t != a)
    seen, comps = set(), []
    for w in wires:
        if w.tag in seen:
            continue
        stack, comp = [w.tag], set()
        while stack:
            x = stack.pop()
            if x not in comp:
                comp.add(x)
                stack += list(adj[x] - comp)
        seen |= comp
        comps.append(comp)
    return comps


class TopologyTests(unittest.TestCase):
    def test_driven_network_and_isolated_reflectors(self):
        for ground in ("free", "real"):
            d = make_design(ground=ground)
            wires, stag, sseg = build_wires(d, d.seg_freq())
            byt = {w.tag: w for w in wires}
            comps = wire_components(wires)
            refl = [c for c in comps if {byt[t].role for t in c} == {"reflector"}]
            self.assertEqual(len(refl), len(ALL))
            main = [c for c in comps if c not in refl]
            self.assertEqual(len(main), 1)
            roles = collections.Counter(byt[t].role for t in main[0])
            self.assertEqual(roles["source"], 2)          # the two half-gap wires
            self.assertEqual(roles["feedline"], 2 * (len(ALL) - 1))
            self.assertEqual(byt[stag].role, "source")
            self.assertEqual(sseg, 1)
            self.assertAlmostEqual(byt[stag].p1[1], 0.0)  # the source sits next to the plane

    def test_structure_is_mirror_symmetric(self):
        d = make_design()
        wires, _, _ = build_wires(d, d.seg_freq())
        key = lambda p: tuple(round(x, 6) for x in p)  # noqa: E731
        got = collections.Counter(frozenset((key(w.p1), key(w.p2))) for w in wires)
        mirrored = collections.Counter(
            frozenset((key((w.p1[0], -w.p1[1], w.p1[2])), key((w.p2[0], -w.p2[1], w.p2[2]))))
            for w in wires)
        self.assertEqual(got, mirrored)

    def test_segment_distances_match_sampling(self):
        import numpy as np
        rng = np.random.default_rng(3)
        p1 = rng.normal(size=(10, 3))
        p2 = p1 + rng.normal(size=(10, 3))
        dist = segment_distances(p1, p2)
        t = np.linspace(0.0, 1.0, 401)
        for i in range(10):
            for j in range(10):
                if i == j:
                    continue
                a = p1[i] + t[:, None] * (p2[i] - p1[i])
                b = p1[j] + t[:, None] * (p2[j] - p1[j])
                brute = np.linalg.norm(a[:, None] - b[None], axis=2).min()
                self.assertLessEqual(dist[i, j], brute + 1e-9)
                self.assertLess(brute - dist[i, j], 5e-3)

    def test_feed_zone_segments_grow_gradually(self):
        d = make_design(["20m", "10m"])
        wires, _, _ = build_wires(d, d.seg_freq())
        key = lambda p: tuple(round(x, 5) for x in p)  # noqa: E731
        ends = collections.defaultdict(list)
        for w in wires:
            ends[key(w.p1)].append(w)
            ends[key(w.p2)].append(w)
        for k, ws in ends.items():
            if len(ws) > 1:
                ls = [math.dist(w.p1, w.p2) / w.segs for w in ws]
                self.assertLess(max(ls) / min(ls), 5.0, k)

    def test_taper_lengths(self):
        self.assertEqual(taper_lengths(2.0, 0.03, 0.2), [0.03, 0.06, 0.12])
        self.assertEqual(taper_lengths(0.1, 0.03, 0.2), [0.03, 0.06])
        self.assertEqual(taper_lengths(2.0, 0.5, 0.2), [])

    def test_low_and_high_bands_alone_are_valid(self):
        for names in (["40m"], ["6m"], ["40m", "30m", "20m", "17m", "15m", "12m", "10m", "6m"]):
            for shape in ("U", "W"):
                d = make_design(names, shape)
                self.assertEqual(validate_geometry(d), [], (names, shape))

    def test_small_band_spacing_is_accepted(self):
        d = make_design(["20m", "15m", "10m"])
        d.settings.stack_pitch_m = 0.02
        d.params = initial_params(d)
        self.assertEqual(validate_settings(d), [])
        self.assertEqual(validate_geometry(d), [])
        d.settings.stack_pitch_m = 0.005
        self.assertTrue(validate_settings(d))

    def test_optimiser_search_box_is_geometrically_valid(self):
        d = make_design(["10m", "6m"])
        for b in d.active_bands():
            lo, hi = bounds_for(d, b)
            for vec in (lo, hi):
                self.assertEqual(validate_geometry(variant(d, b.name, vec),
                                                   only=("close_wires",)), [], (b.name, vec))


class AdaptiveMeshTests(unittest.TestCase):
    @staticmethod
    def _segment_lengths(wires):
        return [math.dist(w.p1, w.p2) / w.segs for w in wires]

    def test_close_wires_get_shorter_segments_than_their_spacing(self):
        d = make_design(["12m", "10m"])
        wires, _, _ = build_wires(d, d.seg_freq())
        regular = (C0_MM / d.seg_freq()) / d.settings.seg_per_lambda
        free = [w for w in wires if w.role in ("driver", "reflector") and w.segs > 1]
        lens = self._segment_lengths(free)
        self.assertLess(min(lens), 0.5 * regular)          # refined where wires run close
        self.assertLessEqual(max(lens), regular * 1.45)         # at most 45 % coarser than the regular mesh

    def test_junction_segment_ratio_stays_below_five(self):
        key = lambda p: tuple(round(x, 5) for x in p)  # noqa: E731
        for names in (["20m", "15m", "10m"], ["12m", "10m"], ["40m", "30m", "20m", "17m", "15m", "12m", "10m", "6m"]):
            for shape in ("U", "W"):
                for scale in (1.0, 2.0):
                    d = make_design(names, shape)
                    d.settings.stack_pitch_m = 0.02
                    d.params = initial_params(d)
                    wires, _, _ = build_wires(d, d.seg_freq(), scale)
                    at = collections.defaultdict(list)
                    for w, ln in zip(wires, self._segment_lengths(wires)):
                        at[key(w.p1)].append(ln)
                        at[key(w.p2)].append(ln)
                    worst = max(max(v) / min(v) for v in at.values() if len(v) > 1)
                    self.assertLess(worst, 5.0, (names, shape, scale))

    def test_no_segment_is_shorter_than_the_thin_wire_limit(self):
        from hexbeam_core import THIN_WIRE_RATIO
        for dia in (1.0, 2.0, 4.0):
            for scale in (1.0, 2.0, 4.0):
                d = make_design(["20m", "15m", "10m"], "W")
                d.settings.wire_dia_mm = dia
                d.settings.stack_pitch_m = 0.02
                d.params = initial_params(d)
                floor = THIN_WIRE_RATIO * 0.0005 * dia
                wires, _, _ = build_wires(d, d.seg_freq(), scale)
                for w, ln in zip(wires, self._segment_lengths(wires)):
                    self.assertGreaterEqual(ln, floor * (1 - 1e-6), (dia, scale, w.role, w.tag))

    def test_segment_count_respects_the_shortest_length(self):
        from hexbeam_core import _seg_count
        self.assertEqual(_seg_count(0.031, 0.03), 2)
        self.assertEqual(_seg_count(0.031, 0.03, shortest=0.02), 1)
        self.assertEqual(_seg_count(0.1, 0.01, shortest=0.025), 4)
        self.assertEqual(_seg_count(0.01, 0.03, shortest=0.02), 1)
        self.assertEqual(_seg_count(0.01, 0.03, minimum=2, shortest=0.02), 2)

    def test_mesh_keeps_the_geometry_and_the_source(self):
        d = make_design(["20m", "15m", "10m"])
        wires, stag, sseg = build_wires(d, d.seg_freq())
        self.assertEqual([w.tag for w in wires], list(range(1, len(wires) + 1)))
        self.assertEqual(next(w for w in wires if w.tag == stag).role, "source")
        # the mesh only splits wires: the total conductor length does not depend on the scale
        total = lambda ws: sum(math.dist(w.p1, w.p2) for w in ws)  # noqa: E731
        fine, _, _ = build_wires(d, d.seg_freq(), 3.0)
        self.assertAlmostEqual(total(wires), total(fine), places=6)
        self.assertEqual(sseg, 1)

    @unittest.skipUnless(find_nec2c(), "nec2c not installed")
    def test_two_bands_impedance_converges_with_the_adaptive_mesh(self):
        d = make_design(["12m", "10m"])
        nec = find_nec2c()
        freqs = [b.f_mid for b in d.active_bands()]
        zs = {}
        for scale in (1.0, 2.0, 6.0):
            with tempfile.TemporaryDirectory() as tmp:
                deck, out = os.path.join(tmp, "a.nec"), os.path.join(tmp, "a.out")
                write_deck(d, deck, freqs, seg_scale=scale, symmetric=True)
                ok, msg = run_nec2c(nec, deck, out)
                self.assertTrue(ok, msg)
                with open(out, errors="replace") as fh:
                    zs[scale] = [r.z for r in parse_output(fh.read())]
        for z1, z2, zr in zip(zs[1.0], zs[2.0], zs[6.0]):
            self.assertLess(abs(z2 - zr), 0.15 * abs(zr))
            self.assertLess(abs(z1 - zr), 0.35 * abs(zr))


class TimeoutTests(unittest.TestCase):
    def test_nec_timeout_grows_with_the_model_size(self):
        self.assertEqual(nec_timeout(100, 1), 120)
        self.assertGreater(nec_timeout(4400, 46), nec_timeout(1500, 46))
        self.assertGreater(nec_timeout(4400, 46), 3600)       # a big model is not cut off at 30 s per frequency
        self.assertGreater(nec_timeout(2000, 10, False), nec_timeout(2000, 10, True))


@unittest.skipUnless(find_nec2c(), "nec2c not installed")
class ProgressTests(unittest.TestCase):
    def test_simulation_reports_progress_often_and_monotonically(self):
        d = make_design(["20m", "15m"])
        events = []
        res = simulate_current(d, lambda k, f, m: events.append((k, f, m)))
        self.assertTrue(res.conv)
        ticks = [e for e in events if e[0] == "tick"]
        self.assertGreater(len(ticks), 10)
        fr = [e[1] for e in ticks]
        sweep = [f for f in fr if f <= SWEEP_SHARE + 1e-9]
        self.assertEqual(sweep, sorted(sweep))
        self.assertTrue(all(0.0 <= f <= 1.0 for f in fr))
        self.assertEqual(events[-1][1], 1.0)

    def test_optimiser_reports_every_scored_candidate(self):
        d = make_design(["20m"])
        events = []
        optimise(d, "fast", lambda k, f, m: events.append((k, f, m)))
        ticks = [e for e in events if e[0] == "tick"]
        self.assertGreater(len(ticks), 50)
        self.assertTrue(all(0.0 <= e[1] <= 1.0 for e in ticks))


class RobustnessTests(unittest.TestCase):
    def test_duplicate_band_names_are_rejected(self):
        d = make_design(["20m", "15m"])
        d.bands.append(copy_band(d.bands[0]))
        self.assertIn("val.dup_band", [k for k, _ in validate_settings(d)])

    def test_swr_target_below_one_is_rejected(self):
        d = make_design(["20m"])
        d.settings.swr_target = 0.5
        self.assertIn("val.swr", [k for k, _ in validate_settings(d)])

    def test_plan_rolls(self):
        p = plan_rolls("w", 120.0, [50, 100, 25], 30.0)
        self.assertEqual((p.qty, p.stock), (2, "1x 25 m + 1x 100 m"))
        p = plan_rolls("w", 120.0, [50, 100, 25, 10, 5], 0.0)       # more than four sizes
        self.assertEqual(p.stock, "2x 10 m + 1x 100 m")
        p = plan_rolls("w", 60.0, [30, 40], 45.0)                   # no roll holds the longest piece
        self.assertEqual(p.qty, 2)
        self.assertIsNone(plan_rolls("w", 0.0, [50], 0.0))
        long_roll = plan_rolls("w", 60.0, [20, 100], 70.0)          # the forced roll is the 100 m one
        self.assertIn("100 m", long_roll.stock)

    def test_plan_rolls_buys_rolls_the_pieces_can_be_cut_from(self):
        # a piece cannot span two rolls: 25 + 50 m would hold 60 m of 30 m pieces on paper only
        self.assertEqual(plan_rolls("w", 60.0, [25, 50]).stock, "1x 25 m + 1x 50 m")
        p = plan_rolls("w", 60.0, [25, 50], 0.0, "", "en", [30.0, 30.0])
        self.assertEqual((p.qty, p.stock), (2, "2x 50 m"))
        p = plan_rolls("w", 40.0, [30, 20, 25], 0.0, "", "en", [25.0, 25.0])      # 20 + 25 m cannot hold 25 + 25
        self.assertEqual(p.stock, "2x 25 m")
        p = plan_rolls("w", 200.0, [25, 12.5], 0.0, "", "en", [12.0] * 16)        # half rolls hold one piece
        self.assertEqual((p.qty, p.stock), (8, "8x 25 m"))

    def test_plan_rolls_plan_is_always_a_real_cutting_plan(self):
        import random
        import re as _re

        def can_cut(pieces, free):
            if not pieces:
                return True
            head, rest = pieces[0], pieces[1:]
            for k, f in enumerate(free):
                if f + 1e-9 >= head and (f not in free[:k]):
                    left = list(free)
                    left[k] = f - head
                    if can_cut(rest, left):
                        return True
            return False

        rng = random.Random(11)
        for _ in range(60):
            sizes = sorted(rng.sample([5.0, 10.0, 12.5, 20.0, 25.0, 50.0, 100.0], rng.randint(1, 4)))
            pieces = sorted((round(rng.uniform(1.0, 30.0), 1) for _ in range(rng.randint(1, 6))), reverse=True)
            if max(pieces) > sizes[-1]:
                continue
            p = plan_rolls("w", sum(pieces) * 1.03, sizes, 0.0, "", "en", pieces)
            mix = [(int(n), float(r)) for n, r in _re.findall(r"(\d+)x ([\d.]+) m", p.stock)]
            if not mix:
                mix = [(p.qty, sizes[-1])]
            rolls = [r for n, r in mix for _ in range(n)]
            self.assertEqual(len(rolls), p.qty)
            self.assertGreaterEqual(sum(rolls) + 1e-9, sum(pieces) * 1.03, (sizes, pieces, p))
            self.assertTrue(can_cut(pieces, rolls), (sizes, pieces, p))

    def test_every_language_has_the_new_keys(self):
        for lang in i18n.available():
            for k in ("val.dup_band", "val.swr", "opt.err_sim"):
                self.assertNotEqual(i18n.tr(lang, k), k, (lang, k))

    def test_score_is_never_nan(self):
        st = make_design().settings
        for ev in (BandEval("x", freqs=[1.0], swr=[1.2], ok=True),
                   BandEval("x", freqs=[1.0], swr=[float("nan")], fb_db=10.0, gain_dbi=8.0,
                            az_peak_deg=0.0),
                   BandEval("x", freqs=[1.0], swr=[1.2], fb_db=10.0, gain_dbi=float("nan"),
                            az_peak_deg=0.0)):
            self.assertGreaterEqual(score_eval(ev, st), 1e3)

    def test_json_partial_params_and_versions(self):
        text = json.dumps({"bands": [{"name": "20m", "f_lo": 14.0, "f_hi": 14.35}],
                           "params": {"20m": {"ra": 1.0}}})
        d = Design.from_json(text)
        self.assertEqual(len(d.bands), 1)
        self.assertEqual(d.params, {})
        with self.assertRaises(ValueError):
            Design.from_json(json.dumps({"version": 999, "bands": []}))
        with self.assertRaises(ValueError):
            Design.from_json(json.dumps({"bands": [{"name": "20m"}]}))
        full = make_design()
        back = Design.from_json(full.to_json())
        self.assertEqual(back.to_json(), full.to_json())

    def test_cli_options_override_a_loaded_project_only_when_given(self):
        ap = build_parser()
        d = make_design()
        d.settings.hub_height_m = 12.0
        d.settings.refl_shape = "W"
        args = ap.parse_args(["--cli", "--ground", "free", "--feed-zone-h", "0.02"])
        apply_options(d.settings, args)
        self.assertEqual(d.settings.ground, "free")
        self.assertAlmostEqual(d.settings.feed_zone_h_m, 0.02)
        self.assertAlmostEqual(d.settings.hub_height_m, 12.0)
        self.assertEqual(d.settings.refl_shape, "W")
        self.assertTrue(all(getattr(ap.parse_args([]), a) is None for _f, _t, a, _h in OPTIONS))

    def test_suggest_rmax_only_for_the_lowest_band(self):
        d = make_design(["20m", "10m"])
        self.assertEqual(suggest_rmax(d, {"10m": [("rr", "upper")]}), 0.0)
        self.assertEqual(suggest_rmax(d, {"20m": [("gap", "upper")]}), 0.0)
        self.assertGreater(suggest_rmax(d, {"20m": [("rr", "upper")]}), 0.0)

    def test_bandwidth_is_clipped_to_the_segment(self):
        ev = BandEval("x", ext_freqs=[13.0, 14.0, 15.0, 16.0], ext_swr=[3.0, 1.2, 1.2, 3.0])
        full = bandwidth_swr2(ev)
        clipped = bandwidth_swr2(ev, 14.0, 14.5)
        self.assertGreater(full, 1.5)
        self.assertAlmostEqual(clipped, 0.5, places=6)

    def test_centre_impedance_is_taken_at_the_centre_frequency(self):
        ev = BandEval("x", freqs=[14.0, 14.1, 14.2, 14.3, 14.4],
                      z=[1 + 0j, 2 + 0j, 3 + 0j, 4 + 0j, 5 + 0j])
        self.assertEqual(ev.z_mid, 3 + 0j)
        ev = BandEval("x", freqs=[14.0, 14.1, 14.35], z=[1 + 0j, 2 + 0j, 3 + 0j])
        self.assertEqual(ev.z_mid, 2 + 0j)         # 14.1 is the nearest to 14.175
        self.assertEqual(BandEval("x").z_mid, 0j)

    def test_pareto_front_matches_brute_force(self):
        import random
        rng = random.Random(5)
        cs = [Candidate(rng.uniform(1.0, 4.0), 5.0, rng.uniform(0.0, 25.0),
                        rng.uniform(5.0, 10.0), 0.0, "C") for _ in range(300)]
        cs += [Candidate(cs[0].swr_mean, 5.0, cs[0].fb, cs[0].gain, 0.0, "C")]
        front = pareto_front(cs)
        for a in cs:
            dominated = any(b.swr_mean <= a.swr_mean and b.fb >= a.fb and b.gain >= a.gain and
                            (b.swr_mean < a.swr_mean or b.fb > a.fb or b.gain > a.gain)
                            for b in cs)
            self.assertEqual(any(a is f for f in front), not dominated)
        self.assertEqual(pareto_front([]), [])

    def test_malformed_projects_are_rejected_with_value_error(self):
        for bad in ('{"bands": [3]}', '{"bands": {"a": 1}}', '{"settings": []}',
                    '{"version": "x"}', '[1, 2]', '{"bands": [{"name": "20m", "f_lo": 14.0, "f_hi": 14.35}],'
                    ' "params": {"20m": 5}}'):
            if bad.endswith('5}}'):
                self.assertEqual(Design.from_json(bad).params, {})
            else:
                with self.assertRaises(ValueError, msg=bad):
                    Design.from_json(bad)

    def test_project_values_of_the_wrong_type_are_rejected(self):
        base = json.loads(make_design(["20m", "15m"]).to_json())

        def load(edit):
            raw = json.loads(json.dumps(base))
            edit(raw)
            return Design.from_json(json.dumps(raw))

        for edit in (lambda r: r["settings"].update(wire_dia_mm="2"),
                     lambda r: r["settings"].update(wire_dia_mm=None),
                     lambda r: r["settings"].update(jobs=1.5),
                     lambda r: r["settings"].update(symmetry=1),
                     lambda r: r["settings"].update(ground="soil"),
                     lambda r: r["settings"].update(refl_shape="V"),
                     lambda r: r["settings"].update(ground_class="Rock"),
                     lambda r: r["settings"].update(nec2c=5),
                     lambda r: r["settings"].update(stock_post_m=[1.0, "2"]),
                     lambda r: r["settings"].update(stock_post_m=3.0),
                     lambda r: r["bands"][0].update(f_lo="14.0"),
                     lambda r: r["bands"][0].update(active="yes"),
                     lambda r: r["params"]["20m"].update(ra=None)):
            with self.assertRaises(ValueError):
                load(edit)
        text = json.dumps(base).replace("NaN", "0")
        self.assertEqual(Design.from_json(text).to_json(), Design.from_json(json.dumps(base)).to_json())
        with self.assertRaises(ValueError):
            Design.from_json('{"settings": {"sigma": NaN}}')
        self.assertEqual(load(lambda r: r["settings"].update(jobs=2.0)).settings.jobs, 2)

    def test_every_project_field_has_a_type_the_loader_checks(self):
        from dataclasses import fields
        from hexbeam_core import Band, BandParams, Settings
        for cls in (Band, BandParams, Settings):
            for f in fields(cls):
                self.assertIn(str(f.type), {"float", "int", "bool", "str", "List[float]"}, (cls.__name__, f.name))

    def test_convergence_row_has_the_vswr_change(self):
        row = ConvRow("20m", 50 + 0j, 50 + 0j, 0.0, 1.0, 1.0, True)
        self.assertEqual(row.dv_max, 0.0)


class ModelChecksTests(unittest.TestCase):
    """Checks that do not need nec2c."""

    def test_geometry_validation_does_not_depend_on_the_mesh_scale(self):
        import hexbeam_core as hc
        d = make_design(ALL, "W")
        self.assertEqual(validate_geometry(d), [])
        orig = hc.build_wires
        try:
            hc.build_wires = lambda design, f, seg_scale=1.0, mesh=True: orig(
                design, f, 4.0 if mesh else seg_scale, mesh=mesh)
            self.assertEqual(validate_geometry(d, only=("free_ends", "endpoint_on_wire", "close_wires")), [])
        finally:
            hc.build_wires = orig

    def test_feed_zone_never_finer_than_the_thin_wire_limit(self):
        from hexbeam_core import THIN_WIRE_RATIO, feed_zone_h
        d = make_design()
        d.settings.wire_dia_mm = 4.0
        for scale in (1.0, 2.0, 6.0):
            self.assertGreaterEqual(feed_zone_h(d.settings, scale) + 1e-12,
                                    THIN_WIRE_RATIO * 0.0005 * d.settings.wire_dia_mm)

    def test_deck_writer_returns_the_segment_count(self):
        d = make_design(["20m", "15m"])
        with tempfile.TemporaryDirectory() as tmp:
            n_sym = write_deck(d, os.path.join(tmp, "a.nec"), [14.2], [14.2], symmetric=True)
            n_full = write_deck(d, os.path.join(tmp, "b.nec"), [14.2], [14.2], symmetric=False)
            with open(os.path.join(tmp, "b.nec")) as fh:
                gw = [ln.split() for ln in fh if ln.startswith("GW")]
        self.assertEqual(n_sym, n_full)
        self.assertEqual(n_full, sum(int(w[2]) for w in gw))

    def test_settings_validation_covers_material_and_pattern_step(self):
        d = make_design(ground="real")
        d.settings.sigma = 0.0
        d.settings.ground_eps = 0.5
        d.settings.end_allow_m = -0.1
        d.settings.hub_offset_m = -0.1
        d.settings.pattern_step_deg = 7.0
        d.settings.ins_factor = 1.5
        keys = {k for k, _ in validate_settings(d)}
        self.assertTrue({"val.sigma", "val.ground", "val.end_allow", "val.hub_offset",
                         "val.pattern_step", "val.ins"} <= keys)

    def test_find_nec2c_looks_in_the_bundled_windows_folder_only_on_windows(self):
        import hexbeam_core as hc
        with tempfile.TemporaryDirectory() as tmp:
            sub = os.path.join(tmp, hc.NEC_WIN_DIR)
            os.mkdir(sub)
            exe = os.path.join(sub, "nec2c.exe")
            with open(exe, "w") as fh:
                fh.write("x")
            os.chmod(exe, 0o755)
            saved = (hc.__file__, hc.os.name, hc.os.environ.get("NEC2C"), hc.shutil.which)
            os.mkdir(os.path.join(tmp, "src"))
            hc.__file__ = os.path.join(tmp, "src", "hexbeam_core.py")
            hc.os.environ.pop("NEC2C", None)
            hc.shutil.which = lambda _name: None
            try:
                hc.os.name = "nt"
                self.assertEqual(hc.find_nec2c(""), exe)
                hc.os.name = "posix"
                self.assertNotEqual(hc.find_nec2c(""), exe)
                self.assertEqual(hc.find_nec2c(exe), exe)
            finally:
                hc.__file__, hc.os.name, hc.shutil.which = saved[0], saved[1], saved[3]
                if saved[2] is not None:
                    hc.os.environ["NEC2C"] = saved[2]

    def test_progress_from_many_threads_reaches_the_callback_in_order(self):
        import threading
        import hexbeam_opt as ho
        for use_meter in (True, False):
            seen = []
            lock = threading.Lock()

            def cb(kind, frac, msg):
                if kind != "log":
                    with lock:
                        seen.append(frac)

            if use_meter:
                meter = ho.SimMeter(cb, "x", 0.0, 1.0, 1600)
                fns = [meter.callback(k) for k in range(8)]
                work = lambda k: [fns[k](i + 1, 200) for i in range(200)]  # noqa: E731
            else:
                opt = ho.Optimizer(make_design(["20m", "15m"]), cb)
                opt._begin(0.0, 1.0, "unit", 1600)
                work = lambda k: [opt._bump() for _ in range(200)]  # noqa: E731
            threads = [threading.Thread(target=work, args=(k,)) for k in range(8)]
            interval = sys.getswitchinterval()
            sys.setswitchinterval(1e-6)          # switch threads as often as possible
            try:
                for t in threads:
                    t.start()
                for t in threads:
                    t.join()
            finally:
                sys.setswitchinterval(interval)
            self.assertGreaterEqual(len(seen), 1600)
            self.assertEqual(seen, sorted(seen), use_meter)

    def test_evaluate_multi_reports_completed_counts_one_at_a_time_in_order(self):
        import threading
        import time
        import hexbeam_core as hc
        d = make_design(["20m", "15m"])
        counts, active, peak = [], [0], [0]
        guard = threading.Lock()

        def on_done(n, total):
            with guard:
                active[0] += 1
                peak[0] = max(peak[0], active[0])
            time.sleep(0.002)
            counts.append((n, total))
            with guard:
                active[0] -= 1

        saved = (hc.find_nec2c, hc.symmetry_ok, hc._simulate_chunk)
        hc.find_nec2c, hc.symmetry_ok = (lambda *_: "nec2c"), (lambda *_: True)
        hc._simulate_chunk = lambda st, nec, head, n_seg, ch, pat, sym: (True, "", {})
        try:
            try:
                hc.evaluate_multi(d, {"20m": freq_list(14.0, 14.35, 12), "15m": freq_list(21.0, 21.45, 12)},
                                  [], 1.0, jobs=8, on_done=on_done)
            except Exception:  # noqa: BLE001  (the empty fake results are not parsed here)
                pass
        finally:
            hc.find_nec2c, hc.symmetry_ok, hc._simulate_chunk = saved
        self.assertEqual(peak[0], 1)
        self.assertEqual([n for n, _ in counts], sorted(n for n, _ in counts))
        self.assertEqual(counts[-1][0], counts[-1][1])

    def test_gate_limits_the_nec2c_processes_running_at_once(self):
        import threading
        import time
        import hexbeam_core as hc
        d = make_design(["20m", "15m"])
        active, peak, guard = [0], [0], threading.Lock()

        def fake_chunk(st, nec, head, n_seg, ch, pat, sym):
            with guard:
                active[0] += 1
                peak[0] = max(peak[0], active[0])
            time.sleep(0.02)
            with guard:
                active[0] -= 1
            return True, "", {}

        saved = (hc.find_nec2c, hc.symmetry_ok, hc._simulate_chunk)
        hc.find_nec2c, hc.symmetry_ok, hc._simulate_chunk = (lambda *_: "nec2c"), (lambda *_: True), fake_chunk
        try:
            try:
                hc.evaluate_multi(d, {"20m": freq_list(14.0, 14.35, 12), "15m": freq_list(21.0, 21.45, 12)},
                                  [], 1.0, jobs=8, on_done=lambda *_: None, gate=threading.BoundedSemaphore(2))
            except Exception:  # noqa: BLE001  (the empty fake results are not parsed here)
                pass
        finally:
            hc.find_nec2c, hc.symmetry_ok, hc._simulate_chunk = saved
        self.assertEqual(peak[0], 2)

    def test_optimiser_gate_holds_one_permit_per_job(self):
        import hexbeam_opt as ho
        opt = ho.Optimizer(make_design(["20m"]))
        got = [opt._gate.acquire(blocking=False) for _ in range(opt.jobs + 1)]
        try:
            self.assertEqual(got, [True] * opt.jobs + [False])
        finally:
            for ok in got:
                if ok:
                    opt._gate.release()

    def test_sommerfeld_ground_costs_more_per_frequency_and_splits_into_more_runs(self):
        import hexbeam_core as hc
        self.assertAlmostEqual(hc.freq_cost(200, True, hc.SOMMERFELD_SECONDS) - hc.freq_cost(200, True),
                               hc.SOMMERFELD_SECONDS)
        self.assertGreater(hc.freq_cost(200, False), hc.freq_cost(200, True))
        plan = {"20m": freq_list(14.0, 14.35, 12)}
        runs = {}
        saved = (hc.find_nec2c, hc.symmetry_ok, hc._simulate_chunk)
        hc.find_nec2c, hc.symmetry_ok = (lambda *_: "nec2c"), (lambda *_: True)
        try:
            for ground, rc in (("free", False), ("real", False), ("real", True)):
                d = make_design(["20m"], ground=ground)
                d.settings.ground_rc = rc
                calls = []
                hc._simulate_chunk = lambda st, nec, head, n_seg, ch, pat, sym, calls=calls: (
                    calls.append(len(ch)) or (True, "", {}))
                try:
                    hc.evaluate_multi(d, plan, [], 1.0, jobs=8)
                except Exception:  # noqa: BLE001  (the empty fake results are not parsed here)
                    pass
                runs[(ground, rc)] = len(calls)
        finally:
            hc.find_nec2c, hc.symmetry_ok, hc._simulate_chunk = saved
        self.assertGreater(runs[("real", False)], runs[("free", False)])
        self.assertEqual(runs[("real", True)], runs[("free", False)])

    def test_candidates_equal_to_a_nanometre_are_simulated_once(self):
        import hexbeam_opt as ho
        d = make_design(["20m"])
        calls = []

        def fake(design, plan, pattern_bands=None, seg_scale=1.0, **kw):
            calls.append(1)
            return {n: BandEval(n, freqs=list(fl), swr=[1.3] * len(fl), fb_db=12.0, gain_dbi=8.0,
                                az_peak_deg=0.0) for n, fl in plan.items()}

        saved = ho.evaluate_multi
        ho.evaluate_multi = fake
        try:
            opt = ho.Optimizer(d)
            opt._begin(0.0, 1.0, "unit", 100)
            band = d.active_bands()[0]
            v = vec_of(d.params[band.name])
            hist = []
            opt._score_vec(d, band, v, 5, 1.0, hist)
            opt._score_vec(d, band, [x + 1e-12 for x in v], 5, 1.0, hist)
            opt._score_vec(d, band, [x * 1.01 for x in v], 5, 1.0, hist)
        finally:
            ho.evaluate_multi = saved
        self.assertEqual(len(calls), 2)
        self.assertEqual(len(hist), 2)

    def test_optimised_dimensions_stay_in_the_design_when_the_final_sweep_fails(self):
        import copy
        import hexbeam_opt as ho
        d = make_design(["20m", "15m"])
        start = copy.deepcopy(d.params)

        def fake_eval(design, plan, patt, scale=1.0, **kw):
            out = {}
            for n, fl in plan.items():
                p = design.params[n.rstrip("+")]
                ev = BandEval(n.rstrip("+"), list(fl), [50 + 0j] * len(fl), [1.05 + abs(p.ra - 2.0)] * len(fl))
                ev.gain_dbi, ev.fb_db, ev.fr_worst_db = 8.0, 15.0, 15.0
                ev.takeoff_deg, ev.az_peak_deg = 20.0, 0.0
                ev.ok = not n.endswith("+")             # the display sweep fails
                out[n] = ev
            return out

        opt = ho.Optimizer(d, None, n_global=4, n_top=1, passes=1, c_rounds=1, c_budget=4)
        saved = (ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok)
        ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok = fake_eval, (lambda *_: "nec2c"), (lambda *_: True)
        try:
            with self.assertRaises(RuntimeError):
                opt.run()
        finally:
            ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok = saved
        self.assertNotEqual(d.params, start)

    def test_single_band_over_real_ground_gets_the_joint_stage(self):
        import hexbeam_opt as ho

        def stages(ground):
            d = make_design(["20m"], ground=ground)
            opt = ho.Optimizer(d, None, n_global=4, n_top=1, passes=2, c_rounds=1, c_budget=4)
            seen = []

            def fake_eval(design, plan, patt, scale=1.0, **kw):
                seen.append(opt.stage)
                out = {}
                for n, fl in plan.items():
                    ev = BandEval(n.rstrip("+"), list(fl), [50 + 0j] * len(fl), [1.2] * len(fl))
                    ev.gain_dbi, ev.fb_db, ev.fr_worst_db = 8.0, 15.0, 15.0
                    ev.takeoff_deg, ev.az_peak_deg = 20.0, 0.0
                    out[n] = ev
                return out

            saved = (ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok)
            ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok = fake_eval, (lambda *_: "nec2c"), (lambda *_: True)
            try:
                opt.run()
            finally:
                ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok = saved
            return set(seen)

        self.assertIn("B", stages("real"))
        self.assertNotIn("B", stages("free"))

    def test_progress_never_goes_backwards_and_settled_passes_stop_early(self):
        import hexbeam_opt as ho
        d = make_design(["20m", "15m"])
        d.settings.lang = "en"
        events = []
        opt = ho.Optimizer(d, lambda k, f, m: events.append(f) if k != "log" else None, n_global=4, n_top=1,
                           passes=3, c_rounds=3, c_budget=4)
        calls = []

        def fake_eval(design, plan, patt, scale=1.0, **kw):
            calls.append(scale)
            out = {}
            for n, fl in plan.items():
                ev = BandEval(n.rstrip("+"), list(fl), [50 + 0j] * len(fl), [1.2] * len(fl))
                ev.gain_dbi, ev.fb_db, ev.fr_worst_db = 8.0, 15.0, 15.0
                ev.takeoff_deg, ev.az_peak_deg = 20.0, 0.0
                out[n] = ev
                cb = kw.get("on_done")
                if cb:
                    cb(len(fl), len(fl))
            return out

        saved = (ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok)
        ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok = fake_eval, (lambda *_: "nec2c"), (lambda *_: True)
        try:
            res = opt.run()
        finally:
            ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok = saved
        self.assertEqual(events, sorted(events))
        self.assertEqual(events[-1], 1.0)
        self.assertTrue(res.evals["20m"].ext_freqs)

    def test_convergence_reuses_the_sweep_at_the_reference_scale(self):
        import hexbeam_opt as ho
        d = make_design(["20m", "15m"])
        d.settings.lang = "en"
        scales = []

        def fake_eval(design, plan, patt, scale=1.0, **kw):
            scales.append(scale)
            return {n: BandEval(n, list(fl), [50 + 0j] * len(fl), [1.1] * len(fl))
                    for n, fl in plan.items()}

        ref = {}
        for b in d.active_bands():
            fl = freq_list(b.f_lo, b.f_hi, 15)
            ref[b.name] = BandEval(b.name, fl, [50 + 0j] * len(fl), [1.1] * len(fl))
        saved = ho.evaluate_multi
        ho.evaluate_multi = fake_eval
        try:
            res = ho.OptResult(d)
            ho.convergence_check(d, res, 4, ref=ref)
        finally:
            ho.evaluate_multi = saved
        fs = d.settings.final_scale
        self.assertEqual(sorted(scales), sorted([fs * 1.5, fs * 2.0]))
        self.assertEqual([c.band for c in res.conv], ["20m", "15m"])
        self.assertTrue(all(c.ok for c in res.conv))

    def test_convergence_with_a_single_scale_has_nothing_to_compare(self):
        import hexbeam_opt as ho
        d = make_design(["20m", "15m"])
        d.settings.lang = "en"

        def fake_eval(design, plan, patt, scale=1.0, **kw):
            return {n: BandEval(n, list(fl), [50 + 0j] * len(fl), [1.1] * len(fl))
                    for n, fl in plan.items()}

        saved = ho.evaluate_multi
        ho.evaluate_multi = fake_eval
        try:
            res = ho.OptResult(d)
            ho.convergence_check(d, res, 2, scales=(d.settings.final_scale,))
        finally:
            ho.evaluate_multi = saved
        self.assertEqual([c.band for c in res.conv], ["20m", "15m"])
        self.assertTrue(all(c.ok and c.dz_pct == 0.0 and c.dv_max == 0.0 for c in res.conv))


class EtaAndViewTests(unittest.TestCase):
    def test_eta_clock_estimates_the_remaining_time_from_the_progress(self):
        import time as _t
        from hexbeam_opt import EtaClock
        c = EtaClock(_t.time() - 60.0)
        self.assertIn("ETA --:--", c.stamp())
        c.note(0.5)
        c.note(0.2)                                  # never goes back
        self.assertEqual(c.frac, 0.5)
        self.assertRegex(c.stamp(), r"^\[01:0\d \| ETA 0[01]:\d\d\]$")
        c.note(1.0)
        self.assertTrue(c.stamp().endswith("ETA 00:00]"))

    def test_cli_log_lines_carry_elapsed_time_and_eta(self):
        import contextlib
        import io
        import hexbeam
        out = io.StringIO()
        saved = hexbeam.simulate_current
        calls = []

        def fake(design, cb):
            cb("log", -1.0, "hello")
            cb("progress", 0.5, "half")
            calls.append(1)
            raise SystemExit(0)

        hexbeam.simulate_current = fake
        try:
            with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(out):
                try:
                    hexbeam.main(["--cli", "--bands", "20m", "--simulate-only", "--out", tmp])
                except SystemExit:
                    pass
        finally:
            hexbeam.simulate_current = saved
        lines = [ln for ln in out.getvalue().splitlines() if "hello" in ln or "half" in ln]
        if not NEC:
            self.skipTest("the CLI needs nec2c before it simulates")
        self.assertEqual(len(lines), 2)
        for ln in lines:
            self.assertRegex(ln, r"^\[\d\d:\d\d \| ETA [-\d:]+\] ")

    def test_structure_geometry_is_the_real_constructed_antenna(self):
        from hexbeam_plots import structure_geometry
        for shape, mode in (("U", "conformal"), ("W", "flat")):
            d = make_design(ALL[:3], shape, mode, "real")
            b = make_build(d, "en")
            g = structure_geometry(d, b)
            wires = [w for w in g["wires"] if w[0]]
            self.assertEqual({w[0] for w in wires}, set(ALL[:3]))
            zs = [q[2] for w in g["wires"] for q in (w[2], w[3])]
            self.assertGreater(min(zs), -0.1)                  # relative to the hub plane,
            self.assertLess(max(zs), b.r_out ** 2 * d.settings.bow_c + 0.3)   # not to the ground
            self.assertEqual(len(g["spreaders"]), 6)
            self.assertEqual(len(g["cords"]), 6)
            for sp in g["spreaders"]:
                self.assertAlmostEqual(math.hypot(sp[-1][0], sp[-1][1]), b.r_out, places=6)
            # every wire end of the model is in the drawing
            nec, _, _ = build_wires(d, d.seg_freq(), 1.0, mesh=False)
            self.assertEqual(len(nec), len(g["wires"]))

    def test_side_and_3d_antenna_figures_are_drawn(self):
        import matplotlib.pyplot as plt
        from hexbeam_plots import VIEWS_3D, draw_antenna3d, fig_side_view
        d = make_design(ALL[:3], "W", "conformal", "real")
        b = make_build(d, "en")
        with tempfile.TemporaryDirectory() as tmp:
            path = fig_side_view(d, b, os.path.join(tmp, "side.png"), "en")
            self.assertGreater(os.path.getsize(path), 5000)
        for view in VIEWS_3D:
            fig = plt.figure()
            ax = fig.add_subplot(111, projection="3d")
            draw_antenna3d(ax, d, b, "en", view)
            self.assertEqual((ax.elev, ax.azim), VIEWS_3D[view])
            plt.close(fig)


class PatternTests(unittest.TestCase):
    @staticmethod
    def table(step, th_pk=77.0, ph_pk=4.0):
        rows = []
        for t in range(0, 91, int(step)):
            for p in range(0, 360, int(step)):
                dp = ((p - ph_pk + 180.0) % 360.0) - 180.0
                g = 10.0 - 0.0016 * (t - th_pk) ** 2 - 0.0009 * dp ** 2 \
                    - (14.0 if abs(dp) > 150 else 0.0)
                rows.append((float(t), float(p), g))
        return rows

    def test_peak_is_independent_of_the_grid_step(self):
        ref = pattern_metrics(self.table(1.0), True)
        for step in (10.0, 5.0, 2.0):
            m = pattern_metrics(self.table(step), True)
            self.assertAlmostEqual(m["gain"], ref["gain"], delta=0.3, msg=step)
            self.assertAlmostEqual(m["toa"], ref["toa"], delta=2.5, msg=step)
            self.assertAlmostEqual(m["az"], ref["az"], delta=2.5, msg=step)
            self.assertAlmostEqual(m["fb"], ref["fb"], delta=2.5, msg=step)

    @staticmethod
    def ground_table(null_db):
        """A 10 dBi lobe at 10 degrees elevation (theta 80) with the numerical zero that
        nec2c prints on the horizon row (theta 90) over ground."""
        rows = []
        for t in range(0, 91, 10):
            for p in range(0, 360, 10):
                dp = ((p + 180.0) % 360.0) - 180.0
                g = 10.0 - 0.0016 * (t - 80.0) ** 2 - 0.0009 * dp ** 2 if t < 90 else null_db
                rows.append((float(t), float(p), g))
        return rows

    def test_horizon_numerical_zeros_are_not_gains(self):
        for null_db in (-199.5, NULL_PRINT_DB):
            m = pattern_metrics(self.ground_table(null_db), True)
            self.assertAlmostEqual(m["gain"], 10.0, delta=0.15, msg=null_db)
            self.assertAlmostEqual(m["toa"], 10.0, delta=1.0, msg=null_db)
            # the horizon row must not enter the F/B average (rear lobe is 29.2 dB down)
            self.assertAlmostEqual(m["fb"], 29.16, delta=0.2, msg=null_db)

    def test_peak_refinement_needs_close_neighbours(self):
        from hexbeam_core import _parabolic_peak
        self.assertEqual(_parabolic_peak(8.5, 9.0, -199.5), (0.0, 9.0))
        off, pk = _parabolic_peak(8.0, 9.0, 8.0)
        self.assertEqual(off, 0.0)
        off, pk = _parabolic_peak(8.0, 9.0, 8.5)
        self.assertGreater(pk, 9.0)
        self.assertLess(pk, 9.1)

    def test_free_space_ignores_polar_lobes(self):
        rows = self.table(10.0) + [(0.0, 0.0, 50.0)]
        m = pattern_metrics(rows, False)
        self.assertLess(m["gain"], 11.0)


class ParserTests(unittest.TestCase):
    @staticmethod
    def block(freq, z, rows=""):
        return ("                               --------- FREQUENCY --------\n"
                "                                FREQUENCY : %.4E MHz\n\n"
                "                        --------- ANTENNA INPUT PARAMETERS ---------\n"
                "  TAG   SEG       VOLTAGE (VOLTS)         CURRENT (AMPS)         IMPEDANCE (OHMS)"
                "        ADMITTANCE (MHOS)     POWER\n"
                "  No:   No:     REAL      IMAGINARY     REAL      IMAGINARY     REAL      IMAGINARY"
                "    REAL       IMAGINARY   (WATTS)\n"
                "    1     3  1.0000E+00  0.0000E+00  9.6592E-03  7.1788E-03  %.4E %.4E"
                "  9.6592E-03  7.1788E-03  4.8296E-03\n\n%s") % (freq, z.real, z.imag, rows)

    def test_parse_replaces_numerical_zeros_of_the_pattern(self):
        pat = ("                             ---------- RADIATION PATTERNS -----------\n\n"
               "  THETA      PHI       VERTC    HORIZ    TOTAL       AXIAL      TILT  SENSE\n"
               "   80.00      0.00      9.01  -999.99     9.01      0.0000     -0.00 LINEAR  4.5E-01\n"
               "   90.00      0.00   -199.50  -199.50  -199.50      0.0000     -0.00 LINEAR  0.0E+00\n")
        res = parse_output(self.block(14.175, complex(50.0, 0.0), pat))
        self.assertEqual([p[2] for p in res[0].pattern], [9.01, NULL_PRINT_DB])

    def test_parse_five_digit_frequencies_and_negative_reactance(self):
        pat = ("                             ---------- RADIATION PATTERNS -----------\n\n"
               " ---- ANGLES -----     ----- POWER GAINS -----\n"
               "  THETA      PHI       VERTC    HORIZ    TOTAL       AXIAL      TILT  SENSE\n"
               " DEGREES   DEGREES        DB       DB       DB       RATIO   DEGREES\n"
               "   45.00      0.00     -1.89  -999.99    -1.89      0.0000     -0.00 LINEAR  4.5E-01\n"
               "   90.00      0.00      2.06  -999.99     2.06      0.0000     -0.00 LINEAR  7.2E-01\n")
        text = self.block(14.0875, complex(66.691, -49.565)) + self.block(14.175, complex(50.0, 12.5), pat)
        res = parse_output(text)
        self.assertEqual(len(res), 2)
        self.assertAlmostEqual(res[0].freq, 14.088, places=3)
        self.assertAlmostEqual(res[0].z.imag, -49.565, places=3)
        self.assertEqual(res[0].pattern, [])
        self.assertEqual(len(res[1].pattern), 2)
        self.assertAlmostEqual(res[1].pattern[1][2], 2.06)


class DeckSplitAndJobsTests(unittest.TestCase):
    def test_write_deck_is_head_plus_tail(self):
        d = make_design(["20m", "15m"])
        freqs = freq_list(14.0, 14.35, 3)
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "x.nec")
            n = write_deck(d, path, freqs, [freqs[1]], comment="t", seg_scale=1.5)
            with open(path) as fh:
                text = fh.read().splitlines()
        head, n_head = deck_head(d, d.seg_freq(), 1.5, False, "t")
        self.assertEqual(n, n_head)
        self.assertEqual(text, head + deck_tail(d.settings, freqs, [freqs[1]]))

    def test_share_jobs_never_exceeds_jobs(self):
        self.assertEqual(share_jobs([27, 64], 1), [1, 1])
        self.assertEqual(sum(share_jobs([27, 64], 8)), 8)
        self.assertEqual(share_jobs([5], 3), [3])
        a, b = share_jobs([8, 27], 8)
        self.assertGreater(b, a)


class OptimiserHelpersTests(unittest.TestCase):
    def test_variant_does_not_touch_original(self):
        d = make_design(mode="flat")
        before = d.to_json()
        v = vec_of(d.params["15m"])
        v[0] *= 0.9
        d2 = variant(d, "15m", v)
        self.assertEqual(d.to_json(), before)
        self.assertAlmostEqual(d2.params["15m"].ra, v[0])

    def test_penalty_is_monotonic(self):
        xs = [1.0, 1.4, 1.6, 2.0, 3.0, 5.0, 9.0, 40.0]
        ps = [vswr_penalty(x, 1.5) for x in xs]
        self.assertEqual(ps, sorted(ps))
        self.assertEqual(vswr_penalty(1.5, 1.5), 0.0)

    def test_score_prefers_better_design(self):
        st = make_design().settings
        good = BandEval("x", freqs=[1.0], swr=[1.2], fb_db=15.0, gain_dbi=9.0, az_peak_deg=0.0)
        bad = BandEval("x", freqs=[1.0], swr=[4.0], fb_db=3.0, gain_dbi=9.0, az_peak_deg=0.0)
        self.assertLess(score_eval(good, st), score_eval(bad, st))
        self.assertGreater(score_eval(BandEval("x", ok=False), st), 100.0)

    def test_pareto_uses_last_stage_only(self):
        a = Candidate(2.0, 3.0, 5.0, 8.0, 1.0, "A")
        b = Candidate(1.5, 2.0, 12.0, 9.0, 0.5, "C")
        c = Candidate(1.8, 2.5, 10.0, 8.5, 0.6, "C")
        front = pareto_front([a, b, c])
        self.assertNotIn(a, front)
        self.assertIn(b, front)

    def test_bound_hits(self):
        d = make_design()
        b = d.active_bands()[0]
        lo, _ = bounds_for(d, b)
        p = d.params[b.name]
        p.gap = lo[3]
        hits = find_bound_hits(d)
        self.assertIn((("gap"), "lower"), hits[b.name])


class BandSpacingTests(unittest.TestCase):
    """The distance between the band antennas is a free variable of the optimiser."""

    def test_heights_follow_the_spacings(self):
        d = make_design()
        order = [b.name for b in sorted(d.active_bands(), key=lambda b: -b.f_mid)]
        for k, n in enumerate(order[1:], 1):
            d.params[n].dz = 0.05 + 0.01 * k
        assign = assign_heights
        assign(d, d.params)
        z = [d.params[n].z for n in order]
        self.assertAlmostEqual(z[0], 0.0)
        for k in range(1, len(order)):
            self.assertAlmostEqual(z[k] - z[k - 1], 0.05 + 0.01 * k)
        d.params[order[1]].dz = 0.001                        # never below the minimum spacing
        assign(d, d.params)
        self.assertAlmostEqual(d.params[order[1]].z, d.settings.stack_pitch_m)

    def test_build_reports_the_actual_spacings(self):
        d = make_design()
        order = [b.name for b in sorted(d.active_bands(), key=lambda b: -b.f_mid)]
        d.params[order[2]].dz = 0.09
        assign_heights(d, d.params)
        b = make_build(d, "en")
        by = {x.name: x for x in b.bands}
        self.assertEqual(by[order[0]].dz, 0.0)
        self.assertAlmostEqual(by[order[2]].dz, 0.09)
        self.assertAlmostEqual(sum(x.dz for x in b.bands), d.params[order[-1]].z)
        self.assertAlmostEqual(sorted(j.length for j in b.jumpers)[-1], 0.09)

    def test_vector_bounds_and_variant_carry_the_spacing(self):
        d = make_design()
        ref = stack_reference(d)
        self.assertEqual(ref, "10m")
        for b in d.active_bands():
            lo, hi = bounds_for(d, b)
            self.assertEqual(len(lo), 5)
            self.assertAlmostEqual(lo[4], d.settings.stack_pitch_m)
            if b.name == ref:
                self.assertAlmostEqual(hi[4], lo[4])           # the reference of the stack is fixed
            else:
                self.assertAlmostEqual(hi[4], d.settings.stack_max_m)
        v = vec_of(d.params["15m"])
        self.assertEqual(len(v), 5)
        v[4] = 0.08
        d2 = variant(d, "15m", v)
        self.assertAlmostEqual(d2.params["15m"].dz, 0.08)
        self.assertAlmostEqual(d2.params["15m"].z - d2.params["12m"].z, 0.08)
        self.assertAlmostEqual(d2.params["20m"].z - d2.params["17m"].z, d.settings.stack_pitch_m)
        self.assertAlmostEqual(d.params["15m"].dz, d.settings.stack_pitch_m)    # the original is untouched

    def test_fixed_spacing_is_not_a_bound_hit_and_a_free_one_is(self):
        d = make_design()
        self.assertNotIn(("dz", "lower"), find_bound_hits(d).get("10m", []))     # the stack reference
        self.assertIn(("dz", "lower"), find_bound_hits(d)["20m"])      # starts on the minimum spacing
        d.params["20m"].dz = 0.07
        self.assertNotIn(("dz", "lower"), find_bound_hits(d).get("20m", []))

    def test_old_projects_without_spacing_load(self):
        d = make_design()
        data = json.loads(d.to_json())
        for p in data["params"].values():
            del p["dz"]
        del data["settings"]["stack_max_m"]
        back = Design.from_json(json.dumps(data))
        self.assertEqual(back.params["20m"].dz, 0.0)
        assign_heights(back, back.params)
        self.assertAlmostEqual(back.params["20m"].dz, back.settings.stack_pitch_m)
        self.assertEqual(validate_settings(back), [])

    def test_maximum_spacing_must_not_be_below_the_minimum(self):
        d = make_design()
        d.settings.stack_max_m = d.settings.stack_pitch_m / 2
        self.assertIn("val.stack_max", [k for k, _ in validate_settings(d)])

    def test_every_vector_of_the_box_keeps_the_structure_connected(self):
        import random
        rng = random.Random(3)
        for mode in ("conformal", "flat"):
            d = make_design(mode=mode)
            for _ in range(40):
                b = rng.choice(d.active_bands())
                lo, hi = bounds_for(d, b)
                dd = variant(d, b.name, [rng.uniform(a, c) for a, c in zip(lo, hi)])
                if validate_geometry(dd, only=("close_wires",)):
                    continue
                self.assertEqual(validate_geometry(dd, only=("free_ends", "endpoint_on_wire")), [])
                wires, _, _ = build_wires(dd, dd.seg_freq(), mesh=False)
                comps = wire_components(wires)
                byt = {w.tag: w for w in wires}
                main = [c for c in comps if any(byt[t].role == "source" for t in c)]
                self.assertEqual(len(main), 1)
                self.assertEqual(sum(1 for c in comps if c is not main[0]), len(ALL))   # isolated reflectors

    def test_valid_sampling_returns_only_clear_candidates(self):
        import random
        d = make_design()
        opt = Optimizer(d)
        opt.work.params = {k: v for k, v in d.params.items()}
        band = d.active_bands()[2]
        lo, hi = bounds_for(opt.work, band)
        vecs = opt._lhs_valid(opt.work, band, lo, hi, 24, random.Random(1))
        self.assertEqual(len(vecs), 24)
        for v in vecs:
            self.assertEqual(validate_geometry(variant(opt.work, band.name, v), only=("close_wires",)), [])


class SweepPlanTests(unittest.TestCase):
    def test_fine_sweep_always_contains_the_centre(self):
        d = make_design()
        for b in d.active_bands():
            for n in (3, 4, 10, 15, 16):
                k = sweep_points(b, n)
                self.assertEqual(k % 2, 1)
                fl = freq_list(b.f_lo, b.f_hi, k)
                self.assertTrue(any(abs(f - b.f_mid) < 1e-9 for f in fl))
        narrow = [b for b in d.active_bands() if (b.f_hi - b.f_lo) < 0.01 * b.f_mid]
        self.assertTrue(narrow)
        for b in narrow:
            self.assertLessEqual(sweep_points(b, 15), 7)
        wide = [b for b in d.active_bands() if (b.f_hi - b.f_lo) >= 0.01 * b.f_mid]
        for b in wide:
            self.assertEqual(sweep_points(b, 15), 15)

    def test_display_extension_lies_outside_the_segment(self):
        from hexbeam_opt import display_range
        for b in make_design().active_bands():
            ext = extension_freqs(b, 31)
            lo, hi = display_range(b)
            self.assertTrue(all(lo - 1e-9 <= f < b.f_lo - 1e-9 or b.f_hi + 1e-9 < f <= hi + 1e-9 for f in ext))
            self.assertEqual(len(ext) % 2, 0)
            self.assertAlmostEqual(min(ext), lo)
            self.assertAlmostEqual(max(ext), hi)
            self.assertLess(len(ext) + sweep_points(b, 15), 46)           # fewer runs than 15 + 31


class GroundModelTests(unittest.TestCase):
    def test_reflection_coefficient_ground_only_when_requested(self):
        d = make_design(["20m"], ground="real")
        with tempfile.TemporaryDirectory() as tmp:
            for rc, card in ((False, "GN 2"), (True, "GN 0")):
                d.settings.ground_rc = rc
                path = os.path.join(tmp, "d.nec")
                write_deck(d, path, [14.175], [14.175], symmetric=True)
                with open(path) as fh:
                    lines = fh.read().splitlines()
                self.assertTrue(any(ln.startswith(card + " 0 0 0 ") for ln in lines), card)

    def test_only_stage_b_uses_the_fast_ground(self):
        d = make_design(["20m", "15m"], ground="real")
        d.settings.fast_ground_search = True
        opt = Optimizer(d)
        self.assertTrue(opt.b_st.ground_rc)
        self.assertFalse(opt.st.ground_rc)
        self.assertFalse(Optimizer(make_design(["20m"], ground="real")).b_st.ground_rc)


class CompleteParamsTests(unittest.TestCase):
    """Dimensions are never reset by anything but the explicit 'initial dimensions'."""

    def test_only_the_bands_without_dimensions_get_the_starting_geometry(self):
        d = make_design(["20m", "15m", "10m"])
        d.params["20m"].ra *= 0.9
        d.params["20m"].tuned = True
        kept = {n: (p.ra, p.rr, p.yt_d, p.yt_r, p.gap, p.dz, p.tuned) for n, p in d.params.items()}
        d.bands.append(copy_band(default_bands(["17m"])[0]))
        out, added = complete_params(d)
        self.assertEqual(added, ["17m"])
        for n, v in kept.items():
            p = out[n]
            self.assertEqual((p.ra, p.rr, p.yt_d, p.yt_r, p.gap, p.dz, p.tuned), v, n)
        template = initial_params(d)["17m"]
        self.assertEqual((out["17m"].ra, out["17m"].gap), (template.ra, template.gap))
        self.assertFalse(out["17m"].tuned)
        self.assertEqual(validate_geometry(Design(d.bands, out, d.settings)), [])

    def test_the_result_shares_nothing_with_its_input(self):
        d = make_design(["20m", "15m"])
        out, added = complete_params(d)
        self.assertEqual(added, [])
        out["20m"].ra += 1.0
        self.assertNotEqual(out["20m"].ra, d.params["20m"].ra)

    def test_a_deactivated_band_keeps_its_dimensions_and_a_reactivated_one_gets_them_back(self):
        d = make_design(["20m", "15m", "10m"])
        d.params["15m"].ra *= 0.9
        ra = d.params["15m"].ra
        d.bands[1].active = False
        out, added = complete_params(d)
        self.assertEqual((added, out["15m"].ra), ([], ra))
        d.bands[1].active = True
        self.assertEqual(complete_params(d)[0]["15m"].ra, ra)

    def test_the_stack_follows_the_geometry_options(self):
        d = make_design(["20m", "15m"])
        d.settings.stack_pitch_m = 0.2
        out, _ = complete_params(d)
        z = sorted(p.z for p in out.values())
        self.assertAlmostEqual(z[1] - z[0], 0.2)

    def test_the_tuned_flag_is_stored_and_does_not_change_the_simulation_key(self):
        d = make_design(["20m", "15m"])
        key = simulation_key(d)
        d.params["20m"].tuned = True
        self.assertEqual(simulation_key(d), key)
        self.assertTrue(Design.from_json(d.to_json()).params["20m"].tuned)
        self.assertFalse(Design.from_json(d.to_json()).params["15m"].tuned)

    def test_a_project_saved_without_the_flag_counts_as_tuned_unless_it_holds_the_starting_geometry(self):
        d = make_design(["20m", "15m"])
        d.params["20m"].ra *= 0.9                      # an optimised band next to one still at the template
        raw = json.loads(d.to_json())
        for v in raw["params"].values():
            v.pop("tuned")
        back = Design.from_json(json.dumps(raw))
        self.assertTrue(back.params["20m"].tuned)
        self.assertFalse(back.params["15m"].tuned)
        raw["params"]["15m"]["tuned"] = True            # an explicit flag is always respected
        self.assertTrue(Design.from_json(json.dumps(raw)).params["15m"].tuned)

    def test_variant_keeps_the_flag(self):
        d = make_design(["20m", "15m"])
        d.params["20m"].tuned = True
        v = variant(d, "20m", vec_of(d.params["20m"]))
        self.assertTrue(v.params["20m"].tuned)
        self.assertFalse(variant(d, "15m", vec_of(d.params["15m"])).params["15m"].tuned)

    def test_simulating_uses_the_dimensions_it_holds_and_completes_the_missing_band(self):
        import hexbeam_opt as ho
        d = make_design(["20m", "15m"])
        d.params["20m"].ra *= 0.9
        ra = d.params["20m"].ra
        d.bands.append(copy_band(default_bands(["10m"])[0]))
        seen = []

        def stop(design, res, *a, **kw):
            seen.append({n: p.ra for n, p in design.params.items()})
            raise RuntimeError("stop")

        saved = ho.full_sweep
        ho.full_sweep = stop
        try:
            with self.assertRaises(RuntimeError):
                simulate_current(d)
        finally:
            ho.full_sweep = saved
        self.assertEqual(seen[0]["20m"], ra)
        self.assertIn("10m", seen[0])
        self.assertEqual(d.params["20m"].ra, ra)


class IncrementalOptimisationTests(unittest.TestCase):
    """Optimised bands keep their dimensions; new bands are optimised first, then the whole antenna.
    The simulator is replaced by a function whose best ``ra`` of every band is known."""

    NAMES = ["20m", "17m", "15m"]

    def setUp(self):
        self.d = make_design(self.NAMES)
        self.d.settings.jobs = 1
        self.target = {n: 1.1 * p.ra for n, p in self.d.params.items()}
        self.state = {"phase": 0}
        self.violations = []
        self.phase1_evals = 0
        self.stages = set()
        self.frozen = {}                 # band -> dimensions that must not change during phase 1

    def run_opt(self, cancel_after_global=False):
        import hexbeam_opt as ho
        st = self.state
        events, msgs = [], []

        def progress(kind, frac, msg):
            if kind == "log":
                msgs.append(msg)
                if msg.startswith(tr_en("opt.l_phase_new").split("%")[0]):
                    st["phase"] = 1
                elif msg == tr_en("opt.l_phase_all"):
                    st["phase"] = 2
            else:
                events.append(frac)

        cancel = ho.threading.Event()
        opt = ho.Optimizer(self.d, progress, cancel, n_global=4, n_top=1, passes=2, c_rounds=1, c_budget=6)
        calls = {"global": [], "joint": []}
        orig_global, orig_joint = opt.global_search, opt.joint

        def global_search(band, f0, f1):
            calls["global"].append(band.name)
            orig_global(band, f0, f1)
            if cancel_after_global:
                cancel.set()

        def joint(band, f0, f1, tag, *a):
            calls["joint"].append((st["phase"], band.name))
            return orig_joint(band, f0, f1, tag, *a)

        opt.global_search, opt.joint = global_search, joint

        def fake_eval(design, plan, patt, scale=1.0, **kw):
            self.stages.add(opt.stage)
            if st["phase"] == 1:
                self.phase1_evals += 1
                for n, vec in self.frozen.items():
                    if vec_of(design.params[n]) != vec:
                        self.violations.append(n)
            out = {}
            for n, fl in plan.items():
                name = n.rstrip("+")
                p = design.params[name]
                swr = 1.05 + 40.0 * abs(p.ra - self.target[name])
                ev = BandEval(name, list(fl), [50 + 0j] * len(fl), [swr] * len(fl))
                ev.gain_dbi, ev.fb_db, ev.fr_worst_db = 8.0, 15.0, 15.0
                ev.takeoff_deg, ev.az_peak_deg = 20.0, 0.0
                out[n] = ev
                cb = kw.get("on_done")
                if cb:
                    cb(len(fl), len(fl))
            return out

        saved = (ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok)
        ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok = fake_eval, (lambda *_: "nec2c"), (lambda *_: True)
        try:
            res = opt.run()
        finally:
            ho.evaluate_multi, ho.find_nec2c, ho.symmetry_ok = saved
        return res, calls, events, msgs

    def tune(self, names, factor=0.95):
        """Mark ``names`` as optimised before, at a distance of the best ``ra``."""
        for n in names:
            self.d.params[n].ra = factor * self.target[n]
            self.d.params[n].tuned = True

    def test_new_band_first_then_the_complete_antenna(self):
        self.tune(["20m", "15m"])
        start = {n: p.ra for n, p in self.d.params.items()}
        del self.d.params["17m"]                                   # the band was added after the optimisation
        self.frozen = {n: vec_of(p) for n, p in complete_params(self.d)[0].items() if n != "17m"}
        res, calls, events, msgs = self.run_opt()
        self.assertGreater(self.phase1_evals, 0)
        self.assertEqual(self.violations, [])
        self.assertEqual(calls["global"], ["17m"])
        self.assertEqual({b for ph, b in calls["joint"] if ph == 1}, {"17m"})
        self.assertEqual({b for ph, b in calls["joint"] if ph == 2}, set(self.NAMES))
        self.assertLess(msgs.index(tr_en("opt.l_phase_new") % "17m"), msgs.index(tr_en("opt.l_phase_all")))
        self.assertTrue(all(self.d.params[n].tuned for n in self.NAMES))
        for n in ("20m", "15m"):                                   # kept, and only ever improved
            self.assertLessEqual(abs(self.d.params[n].ra - self.target[n]), abs(start[n] - self.target[n]) + 1e-12, n)
        template = complete_params(make_design(self.NAMES))[0]["17m"].ra
        self.assertLess(abs(self.d.params["17m"].ra - self.target["17m"]), abs(template - self.target["17m"]))
        self.assertEqual(events, sorted(events))
        self.assertEqual(events[-1], 1.0)
        self.assertFalse(res.cancelled)

    def test_nothing_is_searched_from_scratch_when_every_band_was_optimised(self):
        self.tune(self.NAMES)
        res, calls, _events, msgs = self.run_opt()
        self.assertEqual(calls["global"], [])
        self.assertNotIn("A", self.stages)
        self.assertIn(tr_en("opt.l_kept"), msgs)
        self.assertNotIn(tr_en("opt.l_phase_all"), msgs)
        self.assertTrue(all(self.d.params[n].tuned for n in self.NAMES))

    def test_a_first_run_is_a_single_phase_over_every_band(self):
        res, calls, events, msgs = self.run_opt()
        self.assertEqual(calls["global"], self.NAMES)
        self.assertEqual({ph for ph, _b in calls["joint"]}, {0})
        self.assertFalse(any(m.startswith("Phase") for m in msgs))
        self.assertTrue(all(self.d.params[n].tuned for n in self.NAMES))
        self.assertEqual(events[-1], 1.0)

    def test_the_candidates_of_the_pareto_front_are_those_of_the_last_phase(self):
        self.tune(["20m", "15m"])
        del self.d.params["17m"]
        res, _calls, _events, _msgs = self.run_opt()
        self.assertEqual(set(res.history), set(self.NAMES))

    def test_cancelling_the_first_phase_keeps_the_dimensions_and_leaves_the_new_band_untuned(self):
        self.tune(["20m", "15m"])
        del self.d.params["17m"]
        before = {n: vec_of(p) for n, p in complete_params(self.d)[0].items() if n != "17m"}
        res, calls, _events, _msgs = self.run_opt(cancel_after_global=True)
        self.assertTrue(res.cancelled)
        self.assertFalse(self.d.params["17m"].tuned)
        self.assertTrue(self.d.params["20m"].tuned and self.d.params["15m"].tuned)
        self.assertEqual(calls["joint"], [])                       # the second phase did not start
        for n, vec in before.items():
            self.assertEqual(vec_of(self.d.params[n]), vec, n)

    def test_the_initial_dimensions_make_every_band_new_again(self):
        self.tune(self.NAMES)
        self.d.params = initial_params(self.d)
        self.assertFalse(any(p.tuned for p in self.d.params.values()))
        _res, calls, _events, _msgs = self.run_opt()
        self.assertEqual(calls["global"], self.NAMES)


def tr_en(key):
    return i18n.tr("en", key)


class I18nTests(unittest.TestCase):
    def test_languages_have_the_same_keys(self):
        langs = i18n.available()
        self.assertIn("en", langs)
        self.assertIn("es", langs)
        self.assertIn("it", langs)
        ref = importlib_module("en")
        for code in langs:
            m = importlib_module(code)
            self.assertEqual(set(m.STRINGS), set(ref.STRINGS), code)
            self.assertEqual(set(m.HELP), set(ref.HELP), code)

    def test_every_gui_widget_has_a_help_text_in_every_language(self):
        with open(os.path.join(SRC, "hexbeam_gui.py"), encoding="utf-8") as fh:
            src = fh.read()
        keys = set(re.findall(r'(?:entry|menu)\("(\w+)"', src)) | set(re.findall(r'_help\(\w+, "(\w+)"\)', src))
        self.assertGreater(len(keys), 20)
        for code in i18n.available():
            for k in keys:
                self.assertTrue(i18n.help_text(code, k), (code, k))

    def test_help_length(self):
        for code in i18n.available():
            for k, v in importlib_module(code).HELP.items():
                self.assertLessEqual(len(v), i18n.MAX_HELP, (code, k))

    def test_format_placeholders_match(self):
        ref = importlib_module("en")
        for code in i18n.available():
            m = importlib_module(code)
            for k, v in ref.STRINGS.items():
                a = sorted(re.findall(r"%[-+#0]*\d*(?:\.\d+)?[sdfegx]", v.replace("%%", "")))
                b = sorted(re.findall(r"%[-+#0]*\d*(?:\.\d+)?[sdfegx]", m.STRINGS[k].replace("%%", "")))
                self.assertEqual(a, b, (code, k))

    def test_every_key_used_in_the_code_exists(self):
        ref = importlib_module("en")
        pat = re.compile(r"""(?:\btr\(\w+,\s*|\bL\(lang,\s*|\bT\(|\bself\.t\(|\b_t\(lang,\s*|\bself\._t\()\s*["']([\w.]+)["']\s*[,)]""")
        for f in glob.glob(os.path.join(SRC, "*.py")):
            with open(f, encoding="utf-8") as fh:
                for k in pat.findall(fh.read()):
                    self.assertIn(k, ref.STRINGS, (os.path.basename(f), k))


class PlansTests(unittest.TestCase):
    """Construction drawings: sheet set, numbers taken from the build, text inside the frame, report section."""

    _cache = {}

    @classmethod
    def drawn(cls, design, lang="en", dpi=40):
        """Draw the sheets into a temporary folder.  Returns (build, sheets, sizes, texts, problems): texts maps
        the file name of every sheet to the set of strings drawn on it and problems lists the strings that
        leave the sheet frame.  Results are kept, since several tests look at the same design."""
        key = (design.to_json(), lang)
        if key not in cls._cache:
            cls._cache[key] = cls._draw(design, lang, dpi)
        return cls._cache[key]

    @staticmethod
    def _draw(design, lang, dpi):
        import matplotlib.text
        build = make_build(design, lang)
        texts, problems = {}, []
        orig_save, orig_dpi = hexbeam_plans.Sheet.save, hexbeam_plans.DPI

        def save(sheet, path):
            fig = sheet.fig
            fig.set_dpi(dpi)
            fig.canvas.draw()
            renderer = fig.canvas.get_renderer()
            lo = hexbeam_plans.EDGE * fig.dpi
            hi_x = (hexbeam_plans.SW - hexbeam_plans.EDGE) * fig.dpi
            hi_y = (hexbeam_plans.SH - hexbeam_plans.EDGE) * fig.dpi
            found = set()
            for t in fig.findobj(matplotlib.text.Text):
                s = t.get_text()
                if not s.strip() or not t.get_visible():
                    continue
                found.add(s)
                bb = t.get_window_extent(renderer)
                if bb.x0 < lo - 1 or bb.x1 > hi_x + 1 or bb.y0 < lo - 1 or bb.y1 > hi_y + 1:
                    problems.append((lang, os.path.basename(path), s[:40]))
            texts[os.path.basename(path)] = found
            return orig_save(sheet, path)

        hexbeam_plans.Sheet.save = save
        hexbeam_plans.DPI = dpi
        try:
            with tempfile.TemporaryDirectory() as tmp:
                sheets = hexbeam_plans.make_plans(design, build, tmp, lang)
                sizes = []
                from PIL import Image
                for _key, path, _title in sheets:
                    self_exists = os.path.isfile(path)
                    with Image.open(path) as im:
                        sizes.append((self_exists, im.size))
        finally:
            hexbeam_plans.Sheet.save = orig_save
            hexbeam_plans.DPI = orig_dpi
        return build, sheets, sizes, texts, problems

    def test_one_sheet_per_band_plus_eight(self):
        for names, shape, mode in ((ALL, "U", "conformal"), (["40m", "20m", "15m"], "W", "flat"), (["20m"], "U", "conformal")):
            d = make_design(names, shape, mode)
            build, sheets, sizes, _texts, _problems = self.drawn(d)
            self.assertEqual(len(sheets), 8 + len(names), (names, shape, mode))
            self.assertEqual(len(sheets), hexbeam_plans.plan_sheet_count(build))
            self.assertEqual([s[0] for s in sheets], ["plan_%02d" % (k + 1) for k in range(len(sheets))])
            for exists, (w, h) in sizes:
                self.assertTrue(exists)
                self.assertAlmostEqual(w / h, hexbeam_plans.SW / hexbeam_plans.SH, places=2)

    def test_no_band_no_sheet(self):
        from hexbeam_build import Build
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(hexbeam_plans.make_plans(make_design(), Build(), tmp), [])
            self.assertEqual(os.listdir(tmp), [])
        self.assertEqual(hexbeam_plans.plan_index(Build()), [])

    def test_index_matches_the_drawn_sheets_in_every_language(self):
        d = make_design(["20m"])
        for lang in i18n.available():
            build, sheets, _sizes, _texts, _problems = self.drawn(d, lang)
            index = hexbeam_plans.plan_index(build, lang)
            self.assertEqual([(k, t) for k, _p, t in sheets], [(k, t) for k, t, _u in index], lang)
            for _k, title, use in index:
                self.assertTrue(title.strip() and use.strip(), lang)
                self.assertNotIn("plan.", title + use)

    def test_sheets_carry_the_numbers_of_the_build(self):
        mm = hexbeam_plans.mm

        def has(texts, value):
            """True when some text of the sheet holds ``value`` (in millimetres) as a whole number."""
            return any(re.search(r"(?<![\d.])%s(?![\d.])" % re.escape(value), s) for s in texts)

        d = make_design()
        build, sheets, _sizes, texts, _problems = self.drawn(d)
        by_key = {k: texts[os.path.basename(p)] for k, p, _t in sheets}
        marks, details = by_key["plan_05"], by_key["plan_%02d" % len(sheets)]
        self.assertTrue(has(details, "%.2f" % build.wire_total))
        for k, bb in enumerate(build.bands):
            band = by_key["plan_%02d" % (8 + k)]
            for v in (bb.driver_half_cut, bb.refl_cut, bb.cord_d + 0.06, bb.cord_r + 0.06, bb.driver_half_nec,
                      bb.refl_nec, bb.cord_d, bb.cord_r, bb.marks_tie_d, bb.marks_tie_r, bb.tie_d_r, bb.tie_r_r):
                self.assertTrue(has(band, mm(v)), (bb.name, v))
            for leg in list(bb.driver_legs) + list(bb.refl_legs):
                self.assertTrue(has(band, mm(leg)), (bb.name, leg))
            for v in (bb.marks_front, bb.marks_side_d, bb.marks_side_r, bb.marks_rear, bb.ra, bb.rr,
                      bb.marks_tie_d, bb.marks_tie_r):
                self.assertTrue(has(marks, mm(v)), (bb.name, v))
            self.assertTrue(has(details, mm(bb.driver_half_cut)), bb.name)
            self.assertTrue(has(details, mm(bb.refl_cut)), bb.name)
        ctx = hexbeam_plans.Ctx(d, build, "en", {}, len(sheets), 8)
        self.assertTrue(has(marks, mm(build.spreader_len)))
        self.assertTrue(has(by_key["plan_06"], mm(ctx.cord_len)))
        self.assertTrue(has(by_key["plan_07"], mm(ctx.perimeter_len)))
        self.assertTrue(has(by_key["plan_01"], mm(build.post_len)))

    def test_tip_cords_continue_the_conductors_up_to_the_spreader(self):
        """The cord of a wire tip is the straight continuation of the last leg of that wire (not a cord across
        the spreader): it is collinear with the leg, ends on the axis of the side spreader and the mark is the
        distance along the bowed tube from its inner end."""
        from hexbeam_core import bow_arc, driver_halves, reflector_path
        for shape in ("U", "W"):
            for mode in ("conformal", "flat"):
                d = make_design(["20m", "15m", "10m"], shape, mode)
                build = make_build(d, "en")
                st = d.settings
                ctx = hexbeam_plans.Ctx(d, build, "en", {n.name: "#000000" for n in build.bands}, 0, 8)
                for bb in build.bands:
                    p = d.params[bb.name]
                    plus, minus = driver_halves(p, st)
                    rp = reflector_path(p, st)
                    legs = {"d": (plus[1], plus[0]), "r": (rp[1], rp[0])}
                    cords = hexbeam_plans.tip_cords(ctx, bb)
                    self.assertEqual(len(cords), 4)
                    for tc in cords:
                        prev, tip = legs[tc["role"]]
                        sg = 1.0 if tc["tie"][1] > 0 else -1.0
                        # collinear with the leg (plan view): mirror the -Y half onto +Y first
                        tx, ty = tc["tip"][0], sg * tc["tip"][1]
                        self.assertAlmostEqual(tx, tip[0], 6)
                        ex, ey = tc["tie"][0], sg * tc["tie"][1]
                        cross = (tip[0] - prev[0]) * (ey - ty) - (tip[1] - prev[1]) * (ex - tx)
                        self.assertAlmostEqual(cross, 0.0, 6, (shape, mode, bb.name, tc["name"]))
                        self.assertAlmostEqual(ex, 0.0, 9)                         # on the axis of S2 / S5
                        # it is not the old cord across the spreader (perpendicular to it)
                        self.assertGreater(abs(ey - ty), 1e-3)
                        # the cord runs on from the tip away from the rest of the wire
                        self.assertGreater((ex - tx) * (tip[0] - prev[0]) + (ey - ty) * (tip[1] - prev[1]), 0.0)
                    r_d, r_r = bb.tie_d_r, bb.tie_r_r
                    self.assertAlmostEqual(bb.marks_tie_d, st.root_insert_m + bow_arc(r_d, st.bow_c)
                                           - bow_arc(st.hub_offset_m, st.bow_c), 9)
                    self.assertAlmostEqual(bb.marks_tie_r, st.root_insert_m + bow_arc(r_r, st.bow_c)
                                           - bow_arc(st.hub_offset_m, st.bow_c), 9)
                    self.assertGreater(bb.cord_d, 0.0)
                    self.assertGreater(bb.cord_r, 0.0)
                    self.assertLessEqual(max(r_d, r_r), build.r_out + 1e-9)          # the spreader reaches the ties
                    self.assertLessEqual(max(bb.marks_tie_d, bb.marks_tie_r), build.spreader_len + 1e-9)

    def test_cut_list_has_the_tip_cords(self):
        build = make_build(make_design(["20m", "10m"]), "en")
        rows = cutlist_rows(build, "en")
        names = [r[0] for r in rows]
        self.assertEqual(names.count(i18n.tr("en", "bld.tipcord_d")), 2)
        self.assertEqual(names.count(i18n.tr("en", "bld.tipcord_r")), 2)
        self.assertFalse([it for it in build.items if it.kind == "spacer"])
        self.assertEqual(len([it for it in build.items if it.kind == "tipcord"]), 4)
        for bb in build.bands:
            self.assertTrue(any(r[1] == bb.name and r[3] == "%.3f" % (bb.cord_d + 0.06) for r in rows))

    def test_text_stays_inside_the_frame_in_every_language(self):
        for lang in i18n.available():
            for names, shape, mode in ((ALL, "U", "conformal"), (["40m", "20m", "15m"], "W", "flat")):
                if mode == "flat" and lang != "en":
                    continue
                *_rest, problems = self.drawn(make_design(names, shape, mode), lang)
                self.assertEqual(problems, [], (lang, names, shape, mode))

    def test_sheet_texts_exist_in_every_language(self):
        keys = ["plan.s%d_title" % k for k in range(1, 9)] + ["plan.sb_title", "plan.fig_none"]
        keys += ["plan.use_" + n for n in ("assembly", "sequence", "hub", "post", "marks", "cords", "frame", "band",
                                           "details")]
        keys += ["rep.plans_conv%d" % k for k in range(1, 7)]
        for lang in i18n.available():
            for k in keys:
                if k == "plan.fig_none":
                    continue
                self.assertNotEqual(i18n.tr(lang, k), k, (lang, k))

    def test_flat_and_conformal_stand_offs_on_the_marks_sheet(self):
        smm = hexbeam_plans.smm
        for mode in ("conformal", "flat"):
            d = make_design(["40m", "20m", "15m"], "W", mode)
            build, sheets, _sizes, texts, _problems = self.drawn(d)
            marks = texts[os.path.basename(sheets[4][1])]
            for bb in build.bands:
                for v in (bb.drop_front, bb.drop_side_d, bb.drop_side_r, bb.drop_rear):
                    self.assertIn(smm(v), marks, (mode, bb.name, v))

    def test_report_has_a_page_per_sheet(self):
        try:
            import reportlab  # noqa: F401
        except ImportError:
            self.skipTest("reportlab not installed")
        from hexbeam_opt import OptResult
        from hexbeam_report import make_figures, write_pdf
        d = make_design(["20m", "15m", "10m"])
        res = OptResult(d)
        for b in d.active_bands():
            fl = freq_list(b.f_lo, b.f_hi, 5)
            pat = [(float(t), float(f), 6.0 * math.cos(math.radians(t)) - 8.0)
                   for t in range(0, 91, 15) for f in range(0, 360, 15)]
            res.evals[b.name] = BandEval(b.name, fl, [50 + 0j] * len(fl), [1.2] * len(fl), gain_dbi=7.0, fb_db=10.0,
                                         takeoff_deg=20.0, pattern=pat, ext_freqs=fl, ext_swr=[1.3] * len(fl),
                                         ext_z=[50 + 0j] * len(fl))
        build = make_build(d, "en")

        def pages(path):
            with open(path, "rb") as fh:
                return len(re.findall(rb"/Type\s*/Page[^s]", fh.read()))

        with tempfile.TemporaryDirectory() as tmp:
            figs = make_figures(d, res, build, tmp, "en")
            self.assertEqual(sum(k.startswith("plan_") for k in figs), hexbeam_plans.plan_sheet_count(build))
            self.assertFalse(any(k.startswith("band_") for k in figs))
            with_plans = os.path.join(tmp, "with.pdf")
            self.assertTrue(write_pdf(d, res, build, figs, with_plans, "en"))
            bare = {k: v for k, v in figs.items() if not k.startswith("plan_")}
            without = os.path.join(tmp, "without.pdf")
            self.assertTrue(write_pdf(d, res, build, bare, without, "en"))
            # an index page plus one full page for each sheet
            self.assertEqual(pages(with_plans) - pages(without), 1 + hexbeam_plans.plan_sheet_count(build))
            self.assertEqual(len(make_figures(d, None, build, tmp, "en", plans=False)), 2)


class ProjectTests(unittest.TestCase):
    """Project folders: names, atomic files, design + interface state and result round trip."""

    def setUp(self):
        import hexbeam_project
        self.hp = hexbeam_project
        self.tmp = tempfile.mkdtemp(prefix="hbproj_")

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def make_result(self, design):
        ev = BandEval("20m", freqs=[14.0, 14.2], z=[complex(48.5, -3.2), complex(51.0, 1.5)], swr=[1.1, 1.05],
                      gain_dbi=7.5, fb_db=float("nan"), takeoff_deg=18.0, pattern=[(0.0, 0.0, -3.5), (10.0, 90.0, 1.25)],
                      ext_freqs=[13.9], ext_swr=[1.8], ext_z=[complex(30, 20)], note="x")
        res = hexbeam_opt_module().OptResult(design=design, evals={"20m": ev})
        res.history = {"20m": [Candidate(1.2, 1.5, 12.0, 7.0, 0.3, "A")]}
        res.pareto = {"20m": [Candidate(1.1, 1.4, 13.0, 7.2, 0.2, "C")]}
        res.conv = [ConvRow("20m", complex(50, 1), complex(49, 2), 2.0, 1.1, 1.2, True, 0.05)]
        res.log = ["one", "two"]
        res.bound_hits = {"20m": [("ra", "max")]}
        res.n_sims, res.elapsed = 123, 4.5
        return res

    def test_names(self):
        hp = self.hp
        for good in ("a", "Hex2026", "ABC", "9", "a-b", "a_b", "my-proj_1", "-", "_"):
            self.assertTrue(hp.valid_name(good), good)
        for bad in ("", "my project", "dise\u00f1o", "a.b", "a/b", "..", "a\n", " a"):
            self.assertFalse(hp.valid_name(bad), repr(bad))

    def test_default_root_is_hexbeam_studio_in_the_home(self):
        self.assertEqual(self.hp.default_root(), os.path.join(os.path.expanduser("~"), "hexbeam_studio"))

    def test_create_list_and_name_clash_ignores_case(self):
        hp = self.hp
        root = os.path.join(self.tmp, "main")                  # the main directory does not exist yet
        self.assertEqual(hp.list_projects(root), [])
        d = default_design(["20m"])
        os.makedirs(root)
        hp.create_project(root, "Beta", d, {})
        hp.create_project(root, "alpha", d, {})
        os.makedirs(os.path.join(root, "notaproject"))         # a folder without project.json is not listed
        self.assertEqual(hp.list_projects(root), ["alpha", "Beta"])
        self.assertTrue(hp.name_taken(root, "BETA"))
        with self.assertRaises(hp.ProjectError):
            hp.create_project(root, "beta", d, {})
        with self.assertRaises(hp.ProjectError):
            hp.create_project(root, "bad name", d, {})

    def test_state_round_trip_and_no_temporary_files(self):
        hp = self.hp
        d = default_design(["20m", "15m"])
        d.params = initial_params(d)
        ui = {"tab": 3, "settings": {"hub": "not a number yet"}, "log": ["a", "b"]}
        path = hp.create_project(self.tmp, "P1", d, ui)
        hp.save_state(path, d, dict(ui, tab=4), {"created": "2026-01-01T00:00:00"})
        d2, ui2, meta, res, warn = hp.load_project(path)
        self.assertEqual(d2.to_json(), d.to_json())
        self.assertEqual(ui2["tab"], 4)
        self.assertEqual(ui2["settings"]["hub"], "not a number yet")        # raw text, even when it is not valid
        self.assertEqual(meta["created"], "2026-01-01T00:00:00")
        self.assertEqual(meta["name"], "P1")
        self.assertIsNone(res)
        self.assertEqual(warn, "")
        self.assertEqual(sorted(os.listdir(path)), ["nec_model", "project.json"])

    def nec_design(self):
        d = Design(bands=default_bands(["20m", "15m", "10m"]))
        d.params = complete_params(d)[0]
        assign_heights(d, d.params)
        return d

    def test_nec_model_is_written_with_the_project_and_every_deck(self):
        hp = self.hp
        d = self.nec_design()
        path = hp.create_project(self.tmp, "Nec1", d, {})
        folder = os.path.join(path, "nec_model")
        self.assertEqual(sorted(os.listdir(folder)),
                         sorted(["antenna.nec", "antenna_sim.nec", "antenna_opt_A_free.nec",
                                 "antenna_opt_B_ground.nec", "wires.csv", "model.json", "README.txt"]))
        with open(os.path.join(folder, "antenna.nec")) as fh:
            deck = fh.read().splitlines()
        self.assertTrue(deck[-1] == "EN" and not any(x.startswith("GX") for x in deck))   # portable: explicit
        with open(os.path.join(folder, "antenna_sim.nec")) as fh:
            self.assertTrue(any(x.startswith("GX") for x in fh.read().splitlines()))
        with open(os.path.join(folder, "model.json")) as fh:
            meta = json.load(fh)
        self.assertEqual(set(meta["dimensions_m"]), {"20m", "15m", "10m"})
        self.assertEqual(meta["dimensions_m"]["20m"]["ra"], d.params["20m"].ra)

    def test_nec_model_follows_the_latest_dimensions_and_survives_a_broken_design(self):
        hp = self.hp
        d = self.nec_design()
        path = hp.create_project(self.tmp, "Nec2", d, {})
        deck = os.path.join(path, "nec_model", "antenna.nec")
        with open(deck) as fh:
            before = fh.read()
        d.params["20m"].ra *= 1.05
        self.assertTrue(hp.save_nec_model(path, d))
        with open(deck) as fh:
            after = fh.read()
        self.assertNotEqual(before, after)
        with open(os.path.join(path, "nec_model", "model.json")) as fh:
            self.assertEqual(json.load(fh)["dimensions_m"]["20m"]["ra"], d.params["20m"].ra)
        del d.params["15m"]                       # a half-edited design: the last model stays
        self.assertFalse(hp.save_nec_model(path, d))
        with open(deck) as fh:
            self.assertEqual(fh.read(), after)

    def test_nec_model_free_space_has_no_ground_stage_and_drops_the_old_file(self):
        hp = self.hp
        d = self.nec_design()
        path = hp.create_project(self.tmp, "Nec3", d, {})
        stage_b = os.path.join(path, "nec_model", "antenna_opt_B_ground.nec")
        self.assertTrue(os.path.isfile(stage_b))
        d.settings.ground = "free"
        self.assertTrue(hp.save_nec_model(path, d))
        self.assertFalse(os.path.isfile(stage_b))

    def test_nec_model_agrees_with_the_construction_in_every_geometry_mode(self):
        import hexbeam_necmodel
        for mode, shape in (("conformal", "U"), ("conformal", "W"), ("flat", "U")):
            d = self.nec_design()
            d.settings.geometry_mode, d.settings.refl_shape = mode, shape
            assign_heights(d, d.params)
            cons = hexbeam_necmodel.consistency(d)
            self.assertEqual(set(cons), {"20m", "15m", "10m"})
            for band, c in cons.items():
                self.assertTrue(c["ok"], (mode, shape, band, c))

    def test_nec_model_says_whether_the_result_matches_the_design(self):
        hp = self.hp
        d = self.nec_design()
        path = hp.create_project(self.tmp, "Nec5", d, {})
        meta_file = os.path.join(path, "nec_model", "model.json")

        def result_info():
            with open(meta_file) as fh:
                return json.load(fh)["result"]
        self.assertFalse(result_info()["present"])
        hp.save_nec_model(path, d, simulation_key(d))
        self.assertTrue(result_info()["matches_design"])
        d.params["10m"].ra *= 1.02                 # edited after the simulation: the plots are outdated
        hp.save_nec_model(path, d, simulation_key(self.nec_design()))
        self.assertFalse(result_info()["matches_design"])
        with open(meta_file) as fh:
            construction = json.load(fh)["construction"]
        self.assertEqual(set(construction), {"20m", "15m", "10m"})

    def test_best_deck_is_the_final_deck_of_the_nec_model(self):
        import hexbeam_report
        d = self.nec_design()
        out = os.path.join(self.tmp, "best.nec")
        hexbeam_report.write_best_deck(d, out)
        path = self.hp.create_project(self.tmp, "Nec4", d, {})
        with open(out) as a, open(os.path.join(path, "nec_model", "antenna.nec")) as b:
            self.assertEqual(a.read(), b.read())

    def test_result_round_trip_keeps_complex_nan_and_tuples(self):
        hp = self.hp
        d = default_design(["20m"])
        d.params = initial_params(d)
        res = self.make_result(d)
        path = hp.create_project(self.tmp, "P2", d, {})
        hp.save_result(path, res)
        d2, _ui, _meta, res2, warn = hp.load_project(path)
        self.assertEqual(warn, "")
        self.assertIs(res2.design, d2)
        ev, ev2 = res.evals["20m"], res2.evals["20m"]
        self.assertEqual(ev2.z, ev.z)
        self.assertEqual(ev2.ext_z, ev.ext_z)
        self.assertTrue(math.isnan(ev2.fb_db))
        self.assertEqual(ev2.pattern, ev.pattern)
        self.assertIsInstance(ev2.pattern[0], tuple)
        self.assertAlmostEqual(ev2.swr_mean, ev.swr_mean)
        self.assertEqual(res2.history["20m"], res.history["20m"])
        self.assertEqual(res2.pareto["20m"], res.pareto["20m"])
        self.assertEqual(res2.conv, res.conv)
        self.assertEqual(res2.bound_hits, {"20m": [("ra", "max")]})
        self.assertEqual((res2.log, res2.n_sims, res2.elapsed, res2.cancelled), (["one", "two"], 123, 4.5, False))
        hp.save_result(path, None)                                          # no result: the file goes away
        self.assertFalse(os.path.exists(os.path.join(path, "result.json")))

    def test_unreadable_files(self):
        hp = self.hp
        d = default_design(["20m"])
        path = hp.create_project(self.tmp, "P3", d, {})
        with open(os.path.join(path, "result.json"), "w") as fh:
            fh.write("{broken")
        _d, _ui, _meta, res, warn = hp.load_project(path)                  # the design survives a broken result
        self.assertIsNone(res)
        self.assertTrue(warn.startswith("result.json"))
        with open(os.path.join(path, "project.json"), "w") as fh:
            fh.write("[1, 2")
        with self.assertRaises(hp.ProjectError):
            hp.load_project(path)
        with open(os.path.join(path, "project.json"), "w") as fh:
            fh.write(json.dumps({"version": 999}))
        with self.assertRaises(hp.ProjectError):
            hp.load_project(path)

    def test_a_failed_write_keeps_the_previous_file(self):
        hp = self.hp
        f = os.path.join(self.tmp, "x.json")
        hp.write_atomic(f, "old")

        class Boom:
            def __str__(self):
                raise RuntimeError("boom")

        real = os.replace
        os.replace = lambda *a: (_ for _ in ()).throw(OSError("disk"))
        try:
            with self.assertRaises(OSError):
                hp.write_atomic(f, "new")
        finally:
            os.replace = real
        with open(f) as fh:
            self.assertEqual(fh.read(), "old")
        self.assertEqual(os.listdir(self.tmp), ["x.json"])                  # the temporary file was removed


def hexbeam_opt_module():
    import hexbeam_opt
    return hexbeam_opt


def default_design(names):
    d = Design()
    d.bands = default_bands(names)
    return d


def importlib_module(code):
    import importlib
    return importlib.import_module("i18n.lang_" + code)


@unittest.skipUnless(NEC, "nec2c not installed")
class SimulationTests(unittest.TestCase):
    def test_deck_reproduces_report_impedance(self):
        """The exported deck uses the same segmentation as the reported numbers."""
        d = make_design(["20m", "15m", "10m"], ground="real")
        plan = {b.name: [b.f_mid] for b in d.active_bands()}
        ref = evaluate_multi(d, plan)
        with tempfile.TemporaryDirectory() as tmp:
            deck = os.path.join(tmp, "d.nec")
            out = os.path.join(tmp, "d.out")
            write_deck(d, deck, sorted({b.f_mid for b in d.active_bands()}), [])
            from hexbeam_core import parse_output, run_nec2c
            ok, msg = run_nec2c(find_nec2c(""), deck, out)
            self.assertTrue(ok, msg)
            with open(out, errors="replace") as fh:
                res = {round(r.freq, 3): r for r in parse_output(fh.read())}
        for b in d.active_bands():
            z = res[round(b.f_mid, 3)].z
            zr = ref[b.name].z[0]
            self.assertLess(abs(z - zr), 0.5, b.name)
            self.assertLess(abs(vswr_from_z(z) - ref[b.name].swr[0]), 0.02, b.name)

    def test_pattern_and_impedance_are_returned(self):
        d = make_design(["20m"], ground="free")
        b = d.active_bands()[0]
        ev = evaluate_multi(d, {b.name: freq_list(b.f_lo, b.f_hi, 3)}, [b.name])[b.name]
        self.assertTrue(ev.ok)
        self.assertEqual(len(ev.swr), 3)
        self.assertTrue(ev.pattern)
        self.assertGreater(ev.gain_dbi, 3.0)

    def test_ground_gain_is_a_real_gain(self):
        """Over real ground the peak gain of a hexbeam stays within physical limits
        (the horizon row of the pattern must not inflate the interpolated peak)."""
        d = make_design(["20m", "15m", "10m"], ground="real")
        names = [b.name for b in d.active_bands()]
        plan = {b.name: [b.f_mid] for b in d.active_bands()}
        full = evaluate_multi(d, plan, names)
        light = evaluate_multi(d, plan, names, keep_pattern=False)
        for n in names:
            raw = max(p[2] for p in full[n].pattern)
            self.assertLess(full[n].gain_dbi, raw + 0.6, n)
            self.assertGreater(full[n].gain_dbi, raw - 0.01, n)
            self.assertEqual(light[n].pattern, [])
            self.assertAlmostEqual(light[n].gain_dbi, full[n].gain_dbi, places=9)
            self.assertAlmostEqual(light[n].fb_db, full[n].fb_db, places=9)

    def test_segmentation_scale_changes_the_deck_only_in_segments(self):
        d = make_design(["15m"])
        with tempfile.TemporaryDirectory() as tmp:
            a, b = os.path.join(tmp, "a.nec"), os.path.join(tmp, "b.nec")
            write_deck(d, a, [21.2], [], seg_scale=1.0)
            write_deck(d, b, [21.2], [], seg_scale=2.0)
            with open(a) as fa, open(b) as fb:
                ga = [ln for ln in fa if ln.startswith("GW")]
                gb = [ln for ln in fb if ln.startswith("GW")]
        self.assertGreaterEqual(len(gb), len(ga))     # a finer feed zone may add taper wires
        self.assertNotEqual(ga, gb)
        self.assertEqual([ln.split()[2:] for ln in ga][0][1:], [ln.split()[2:] for ln in gb][0][1:])


@unittest.skipUnless(NEC, "nec2c not installed")
class SymmetryAndSpeedTests(unittest.TestCase):
    def test_symmetry_check_passes(self):
        self.assertTrue(symmetry_ok(find_nec2c("")))

    def test_half_structure_equals_full_structure(self):
        for ground in ("free", "real"):
            d = make_design(["20m", "15m", "10m"], ground=ground)
            plan = {b.name: freq_list(b.f_lo, b.f_hi, 3) for b in d.active_bands()}
            names = [b.name for b in d.active_bands()]
            d.settings.symmetry = True
            a = evaluate_multi(d, plan, names)
            d.settings.symmetry = False
            b = evaluate_multi(d, plan, names)
            for n in plan:
                for za, zb in zip(a[n].z, b[n].z):
                    self.assertLess(abs(za - zb), 0.05, (ground, n))
                self.assertAlmostEqual(a[n].gain_dbi, b[n].gain_dbi, delta=0.02)
                self.assertAlmostEqual(a[n].fb_db, b[n].fb_db, delta=0.05)

    def test_chunked_sweep_equals_serial_sweep(self):
        d = make_design(["20m", "10m"])
        plan = {b.name: freq_list(b.f_lo, b.f_hi, 9) for b in d.active_bands()}
        a = evaluate_multi(d, plan, ["20m"])
        b = evaluate_multi(d, plan, ["20m"], jobs=3)
        for n in plan:
            self.assertEqual(a[n].freqs, b[n].freqs)
            for za, zb in zip(a[n].z, b[n].z):
                self.assertLess(abs(za - zb), 1e-6)
        self.assertAlmostEqual(a["20m"].gain_dbi, b["20m"].gain_dbi, places=6)

    def test_full_sweep_reports_a_failed_simulation(self):
        import hexbeam_opt
        d = make_design(["20m"])
        real = hexbeam_opt.evaluate_multi
        hexbeam_opt.evaluate_multi = lambda dd, plan, *a, **k: {
            n: BandEval(n, ok=False, note="boom") for n in plan}
        try:
            with self.assertRaises(RuntimeError):
                hexbeam_opt.full_sweep(d, hexbeam_opt.OptResult(d), 2, lang="en")
        finally:
            hexbeam_opt.evaluate_multi = real


@unittest.skipUnless(NEC, "nec2c not installed")
class FeedZoneConvergenceTests(unittest.TestCase):
    @staticmethod
    def centre_z(names, scale):
        d = make_design(names)
        plan = {b.name: [b.f_mid] for b in d.active_bands()}
        r = evaluate_multi(d, plan, [], scale)
        return {n: r[n].z[0] for n in plan}

    def test_single_band_impedance_is_mesh_independent(self):
        z = {sc: self.centre_z(["20m"], sc)["20m"] for sc in (1.0, 2.0, 4.0)}
        for sc in (1.0, 2.0):
            self.assertLess(abs(z[sc] - z[4.0]) / abs(z[4.0]), 0.03, (sc, z))

    def test_feed_zone_refinement_changes_little_for_two_bands(self):
        z2 = self.centre_z(["20m", "10m"], 3.0)
        z3 = self.centre_z(["20m", "10m"], 4.0)
        for n in z2:
            self.assertLess(abs(z2[n] - z3[n]) / abs(z3[n]), 0.05, (n, z2[n], z3[n]))

    def test_convergence_check_reports_every_band(self):
        from hexbeam_opt import OptResult, convergence_check
        d = make_design(["20m", "15m"], ground="free")
        res = OptResult(d)
        convergence_check(d, res, 2)
        self.assertEqual([c.band for c in res.conv], ["20m", "15m"])
        for c in res.conv:
            self.assertTrue(math.isfinite(c.dz_pct) and math.isfinite(c.dv_max))

    def test_optimiser_smoke_and_export(self):
        from hexbeam_run import export_all
        from hexbeam_opt import Optimizer
        d = make_design(["20m"], ground="free")
        opt = Optimizer(d, n_global=6, n_top=1, passes=1, c_rounds=1, c_budget=8)
        opt.jobs = 2
        res = opt.run()
        ev = res.evals["20m"]
        self.assertTrue(ev.ok)
        self.assertTrue(all(math.isfinite(x) for x in ev.swr))
        self.assertTrue(math.isfinite(ev.gain_dbi) and math.isfinite(ev.fb_db))
        self.assertEqual(validate_geometry(d), [])
        with tempfile.TemporaryDirectory() as tmp:
            files = export_all(d, res, tmp, "en")
            for k in ("txt", "csv", "nec", "json"):
                self.assertTrue(os.path.getsize(files[k]) > 100, k)
            with open(files["json"]) as fh:
                back = Design.from_json(fh.read())
            self.assertEqual(set(back.params), {"20m"})
            if "pdf" in files:                  # written only when reportlab is installed
                self.assertTrue(os.path.getsize(files["pdf"]) > 10000)


class Nec2cRunTests(unittest.TestCase):
    @unittest.skipUnless(NEC, "nec2c not installed")
    def test_a_faulty_deck_reports_the_nec2c_diagnostic(self):
        deck_text = ("CM faulty\nCE\nGW 1 5 0 0 10 1 0 10 0.001\nGE 0\nEX 0 1 3 0 1.0 0.0\n"
                     "FR 0 1 0 0 14.0 0\nXX\nEN\n")
        with tempfile.TemporaryDirectory() as tmp:
            deck, out = os.path.join(tmp, "bad.nec"), os.path.join(tmp, "bad.out")
            with open(deck, "w") as fh:
                fh.write(deck_text)
            ok, msg = run_nec2c(find_nec2c(""), deck, out, 30)
        self.assertFalse(ok)
        self.assertIn("rc=", msg)
        self.assertIn("FAULTY DATA CARD", msg)

    @unittest.skipUnless(NEC, "nec2c not installed")
    def test_results_of_another_frequency_are_rejected(self):
        import hexbeam_core
        d = make_design(["20m"])
        head, n_seg = deck_head(d, d.seg_freq(), 0.75, True)
        freqs = [14.0, 14.2]
        ok, msg, res = hexbeam_core._simulate_chunk(d.settings, find_nec2c(""), head, n_seg, freqs, [], True)
        self.assertTrue(ok, msg)
        self.assertEqual([round(r.freq, 3) for r in res], freqs)
        saved = hexbeam_core.parse_output
        hexbeam_core.parse_output = lambda text: [FreqResult(f, r.z) for f, r in zip(reversed(freqs), saved(text))]
        try:
            ok, msg, res = hexbeam_core._simulate_chunk(d.settings, find_nec2c(""), head, n_seg, freqs, [], True)
        finally:
            hexbeam_core.parse_output = saved
        self.assertFalse(ok)
        self.assertEqual(res, [])
        self.assertIn("reported as", msg)


class ProjectStateTests(unittest.TestCase):
    def test_the_internal_ground_flag_is_never_stored_or_loaded(self):
        d = make_design(["20m"], ground="real")
        d.settings.ground_rc = True
        self.assertNotIn("ground_rc", json.loads(d.to_json())["settings"])
        raw = json.loads(d.to_json())
        raw["settings"]["ground_rc"] = True
        self.assertFalse(Design.from_json(json.dumps(raw)).settings.ground_rc)

    def test_simulation_key_follows_what_a_simulation_depends_on(self):
        d = make_design(["20m", "15m"], ground="real")
        key = simulation_key(d)
        for attr, value in (("swr_target", 1.3), ("fb_target_db", 20.0), ("lang", "es"), ("jobs", 3),
                            ("end_allow_m", 0.1), ("stock_wire_roll_m", [10.0]), ("rmax_m", 3.0)):
            setattr(d.settings, attr, value)
        self.assertEqual(simulation_key(d), key)
        for attr, value in (("hub_height_m", 12.0), ("ground_sigma", 0.01), ("wire_dia_mm", 3.0),
                            ("feed_gap_m", 0.05), ("final_scale", 3.0), ("bow_c", 0.05)):
            e = Design.from_json(d.to_json())
            setattr(e.settings, attr, value)
            self.assertNotEqual(simulation_key(e), key, attr)
        free = Design.from_json(d.to_json())
        free.settings.ground = "free"
        free_key = simulation_key(free)
        self.assertNotEqual(free_key, key)
        free.settings.hub_height_m = 20.0           # the ground does not exist in free space
        free.settings.ground_eps = 5.0
        self.assertEqual(simulation_key(free), free_key)
        e = Design.from_json(d.to_json())
        e.params["20m"].ra += 0.01
        self.assertNotEqual(simulation_key(e), key)
        e = Design.from_json(d.to_json())
        e.bands[0].f_hi += 0.01
        self.assertNotEqual(simulation_key(e), key)
        e = Design.from_json(d.to_json())
        e.bands[1].active = False
        self.assertNotEqual(simulation_key(e), key)


@unittest.skipUnless(os.environ.get("DISPLAY"), "needs a display (run under xvfb-run)")
class GuiSmokeTests(unittest.TestCase):
    def test_language_switch_keeps_cancel_enabled_while_busy(self):
        try:
            import hexbeam_gui
        except ImportError:
            self.skipTest("customtkinter missing")
        app = hexbeam_gui.App(use_projects=False)
        try:
            app.update()
            app._set_lang("en")
            app._set_scale("100%")
            app._set_busy(True)
            self.assertEqual(str(app.btn_cancel.cget("state")), "normal")
            self.assertEqual(str(app.lang_menu.cget("state")), "disabled")
            app._build_ui()
            self.assertEqual(str(app.btn_cancel.cget("state")), "disabled")   # no worker is alive
        finally:
            app.destroy()

    def test_reading_the_settings_refreshes_the_stack_heights(self):
        try:
            import hexbeam_gui
        except ImportError:
            self.skipTest("customtkinter missing")
        app = hexbeam_gui.App(use_projects=False)
        try:
            app.update()
            app._set_lang("en")
            app._calc_initial()
            upper, lower = sorted(app.design.params, key=lambda n: app.design.params[n].z)[:2]
            app.sv["pitch"].set("0.5")
            app._read()
            self.assertGreaterEqual(app.design.params[lower].z - app.design.params[upper].z, 0.5 - 1e-9)
        finally:
            app.destroy()

    def test_ticking_a_band_after_the_dimensions_exist_gives_only_that_band_starting_dimensions(self):
        try:
            import hexbeam_gui
        except ImportError:
            self.skipTest("customtkinter missing")
        app = hexbeam_gui.App(use_projects=False)
        try:
            app.update()
            app._set_lang("en")
            app._calc_initial()
            kept = app.design.params["20m"]
            kept.ra *= 0.9
            kept.tuned = True
            ra = kept.ra
            self.assertNotIn("40m", app.design.params)
            app.bv["40m"]["a"].set(True)
            app._on_bands()
            self.assertFalse(app.design.params["40m"].tuned)
            self.assertEqual((app.design.params["20m"].ra, app.design.params["20m"].tuned), (ra, True))
        finally:
            app.destroy()

    def test_only_the_initial_dimensions_button_resets_the_dimensions(self):
        try:
            import hexbeam_gui
        except ImportError:
            self.skipTest("customtkinter missing")
        app = hexbeam_gui.App(use_projects=False)
        try:
            app.update()
            app._set_lang("en")
            app._calc_initial()
            app.design.params["20m"].ra *= 0.9
            app.design.params["20m"].tuned = True
            ra = app.design.params["20m"].ra
            app._read()
            app._set_lang("es")                              # rebuilding the interface keeps them
            self.assertEqual(app.design.params["20m"].ra, ra)
            app._calc_initial()
            self.assertFalse(app.design.params["20m"].tuned)
            self.assertEqual(app.design.params["20m"].ra, initial_params(app.design)["20m"].ra)
        finally:
            app.destroy()

    def test_a_failed_save_is_reported(self):
        try:
            import hexbeam_gui
        except ImportError:
            self.skipTest("customtkinter missing")
        app = hexbeam_gui.App(use_projects=False)
        shown = []
        saved = (hexbeam_gui.filedialog.asksaveasfilename, hexbeam_gui.messagebox.showerror)
        hexbeam_gui.filedialog.asksaveasfilename = lambda **kw: os.path.join(tempfile.gettempdir(), "no_dir_x", "a.json")
        hexbeam_gui.messagebox.showerror = lambda *a, **kw: shown.append(a)
        try:
            app.update()
            app._save()
        finally:
            hexbeam_gui.filedialog.asksaveasfilename, hexbeam_gui.messagebox.showerror = saved
            app.destroy()
        self.assertEqual(len(shown), 1)

    def test_dense_pattern_grid_is_built_once_per_evaluation(self):
        try:
            import hexbeam_gui
        except ImportError:
            self.skipTest("customtkinter missing")
        import types
        app = hexbeam_gui.App(use_projects=False)
        built = []
        saved = hexbeam_gui.dense_pattern
        hexbeam_gui.dense_pattern = lambda pattern, step=1.0: built.append(1) or {"grid": len(built)}
        try:
            ev1, ev2 = types.SimpleNamespace(pattern=[(0.0, 0.0, 1.0)]), types.SimpleNamespace(pattern=[(0.0, 0.0, 2.0)])
            first = app._dense_of(ev1)
            self.assertIs(app._dense_of(ev1), first)
            self.assertEqual(len(built), 1)
            second = app._dense_of(ev2)
            self.assertIsNot(second, first)
            self.assertIs(app._dense_of(ev2), second)
            self.assertEqual(len(built), 2)
            self.assertIsNone(app._dense_of(types.SimpleNamespace(pattern=[])))
            self.assertIsNone(app._dense_of(None))
        finally:
            hexbeam_gui.dense_pattern = saved
            app.destroy()

    def test_export_refuses_results_of_changed_inputs_and_overlapping_exports(self):
        try:
            import hexbeam_gui
        except ImportError:
            self.skipTest("customtkinter missing")
        import types
        app = hexbeam_gui.App(use_projects=False)
        shown, started = [], []
        saved = (hexbeam_gui.messagebox.showwarning, hexbeam_gui.export_all)
        hexbeam_gui.messagebox.showwarning = lambda *a, **kw: shown.append(a)
        hexbeam_gui.export_all = lambda *a, **kw: started.append(a) or {}
        try:
            app.update()
            app._set_lang("en")
            app._calc_initial()
            app.result = types.SimpleNamespace(design=app.design)
            app.result_key = hexbeam_gui.simulation_key(app.design)
            app.sv["hub"].set("17.5")                          # the ground height changes after the simulation
            app._export()
            self.assertEqual(len(shown), 1)
            self.assertEqual(started, [])
            app.result_key = hexbeam_gui.simulation_key(app._read())
            app.out_dir.set(tempfile.mkdtemp(prefix="hexbeam_test_"))
            app._export()
            self.assertTrue(app.exporting)
            app._export()                                      # a second click while the first runs
            for _ in range(100):
                app.update()
                if not app.exporting:
                    break
                time.sleep(0.05)
            self.assertEqual(len(started), 1)
            self.assertFalse(app.exporting)
        finally:
            hexbeam_gui.messagebox.showwarning, hexbeam_gui.export_all = saved
            shutil.rmtree(app.out_dir.get(), ignore_errors=True)
            app.destroy()

    def test_closing_the_window_removes_the_temporary_figures(self):
        try:
            import hexbeam_gui
        except ImportError:
            self.skipTest("customtkinter missing")
        app = hexbeam_gui.App(use_projects=False)
        fig_dir = app.fig_dir
        self.assertTrue(os.path.isdir(fig_dir))
        app.destroy()
        self.assertFalse(os.path.exists(fig_dir))


@unittest.skipUnless(os.environ.get("DISPLAY"), "needs a display (run under xvfb-run)")
class GuiProjectTests(unittest.TestCase):
    """The Project button: first start, new project, automatic saving, change of project."""

    def setUp(self):
        try:
            import hexbeam_gui
        except ImportError:
            self.skipTest("customtkinter missing")
        self.g = hexbeam_gui
        self.home = tempfile.mkdtemp(prefix="hbhome_")
        self.old_home, self.old_prefs = os.environ.get("HOME"), hexbeam_gui.PREFS_PATH
        os.environ["HOME"] = self.home
        hexbeam_gui.PREFS_PATH = os.path.join(self.home, ".hexbeam_gui.json")
        self.msgs = []
        self.saved_boxes = (hexbeam_gui.messagebox.showerror, hexbeam_gui.messagebox.showinfo,
                            hexbeam_gui.messagebox.showwarning)
        for name in ("showerror", "showinfo", "showwarning"):
            setattr(hexbeam_gui.messagebox, name, lambda *a, **kw: self.msgs.append(a))
        self.apps = []

    def tearDown(self):
        for app in self.apps:
            try:
                app.destroy()
            except Exception:       # noqa: BLE001
                pass
        (self.g.messagebox.showerror, self.g.messagebox.showinfo,
         self.g.messagebox.showwarning) = self.saved_boxes
        self.g.PREFS_PATH = self.old_prefs
        if self.old_home is None:
            os.environ.pop("HOME", None)
        else:
            os.environ["HOME"] = self.old_home
        shutil.rmtree(self.home, ignore_errors=True)

    def start(self, wait=0.6):
        app = self.g.App()
        self.apps.append(app)
        end = time.time() + wait
        while time.time() < end:
            app.update()
            time.sleep(0.02)
        return app

    def close(self, app):
        app.destroy()
        self.apps.remove(app)

    def project_file(self, app):
        with open(os.path.join(app.project_dir, "project.json"), encoding="utf-8") as fh:
            return json.load(fh)

    def test_first_start_opens_the_project_window_and_creates_nothing(self):
        app = self.start()
        self.assertEqual(app.project_dir, "")
        self.assertTrue(app.proj_win is not None and app.proj_win.winfo_exists())
        self.assertEqual(app.project_root, os.path.join(self.home, "hexbeam_studio"))
        self.assertFalse(os.path.exists(app.project_root))

    def test_new_project_names_are_validated(self):
        app = self.start()
        for bad in ("my project", "a.b", "", "dise\u00f1o"):
            self.assertFalse(app.new_project(bad), bad)
        self.assertEqual(app.project_dir, "")
        self.assertTrue(app.new_project("Hex1"))
        self.assertEqual(app.project_dir, os.path.join(app.project_root, "Hex1"))
        self.assertFalse(app.new_project("hex1"))               # the name is taken (case ignored)
        self.assertTrue(os.path.isfile(os.path.join(app.project_dir, "project.json")))
        self.assertEqual(app.title(), "Hexbeam Studio - Hex1")

    def test_changes_are_saved_by_themselves_and_the_last_project_opens_at_start(self):
        app = self.start()
        app.proj_win.destroy()
        self.assertTrue(app.new_project("Main"))
        app.sv["hub"].set("12.5")
        app.sv["ground"].set("free")
        app.bv["20m"]["w"].set("2.5")
        app.bv["10m"]["a"].set(False)
        app.cb_name.set("30m")
        app.tabs.set(app.tab_names[2])
        app._calc_initial()
        app.update()
        app._autosave()                         # what the timer does every second
        doc = self.project_file(app)
        self.assertEqual(doc["ui"]["settings"]["hub"], "12.5")
        self.assertEqual(doc["ui"]["bands"]["20m"]["w"], "2.5")
        self.assertIn("20m", doc["design"]["params"])
        self.close(app)
        app = self.start()                      # the next start opens the last project
        self.assertEqual(os.path.basename(app.project_dir), "Main")
        self.assertIsNone(app.proj_win)
        self.assertEqual(app.sv["hub"].get(), "12.5")
        self.assertEqual(app.sv["ground"].get(), "free")
        self.assertEqual(app.bv["20m"]["w"].get(), "2.5")
        self.assertFalse(app.bv["10m"]["a"].get())
        self.assertEqual(app.cb_name.get(), "30m")
        self.assertIn("20m", app.design.params)
        self.assertEqual(app.title(), "Hexbeam Studio - Main")

    def test_the_timer_saves_without_anybody_asking(self):
        app = self.start()
        app.proj_win.destroy()
        app.new_project("Timer")
        app.sv["swrt"].set("1.3")
        end = time.time() + self.g.AUTOSAVE_MS / 1000.0 * 2.5
        while time.time() < end:
            app.update()
            time.sleep(0.02)
        self.assertEqual(self.project_file(app)["ui"]["settings"]["swrt"], "1.3")

    def test_switching_projects_keeps_the_state_of_each_one(self):
        app = self.start()
        app.proj_win.destroy()
        app.new_project("One")
        app.sv["hub"].set("11")
        app.new_project("Two")                  # a new project starts from the defaults
        self.assertEqual(app.sv["hub"].get(), "10.0")
        app.sv["hub"].set("22")
        self.assertTrue(app.switch_project("One"))
        self.assertEqual(app.sv["hub"].get(), "11")
        self.assertEqual(app.title(), "Hexbeam Studio - One")
        self.assertTrue(app.switch_project("Two"))
        self.assertEqual(app.sv["hub"].get(), "22")
        self.assertEqual(hp_list(app), ["One", "Two"])
        with open(self.g.PREFS_PATH, encoding="utf-8") as fh:
            self.assertEqual(json.load(fh)["last_project"], os.path.join(app.project_root, "Two"))

    def test_the_project_cannot_change_while_a_calculation_runs(self):
        app = self.start()
        app.proj_win.destroy()
        app.new_project("Busy")
        app._busy = lambda: True
        self.msgs.clear()
        self.assertFalse(app.new_project("Other"))
        self.assertFalse(app.switch_project("Other"))
        self.assertEqual(len(self.msgs), 2)
        self.assertEqual(os.path.basename(app.project_dir), "Busy")

    def test_a_missing_last_project_opens_the_window_again(self):
        app = self.start()
        app.proj_win.destroy()
        app.new_project("Gone")
        path = app.project_dir
        self.close(app)
        shutil.rmtree(path)
        app = self.start()
        self.assertEqual(app.project_dir, "")
        self.assertTrue(app.proj_win is not None and app.proj_win.winfo_exists())

    def test_main_directory_can_be_changed(self):
        app = self.start()
        app.proj_win.destroy()
        other = os.path.join(self.home, "elsewhere")
        self.assertTrue(app.set_project_root(other))
        self.assertTrue(app.new_project("Moved"))
        self.assertEqual(app.project_dir, os.path.join(other, "Moved"))
        self.close(app)
        app = self.start()
        self.assertEqual(app.project_root, other)
        self.assertEqual(os.path.basename(app.project_dir), "Moved")


def hp_list(app):
    import hexbeam_project
    return hexbeam_project.list_projects(app.project_root)


if __name__ == "__main__":
    unittest.main()
