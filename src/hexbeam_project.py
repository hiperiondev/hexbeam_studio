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
hexbeam_project.py - Project folders of Hexbeam Studio (no GUI code here).

A project is a folder inside the *main directory* (default ``~/hexbeam_studio``)::

    <main directory>/<name>/project.json    design + every state of the interface (small, saved often)
    <main directory>/<name>/result.json     optimisation / simulation result (saved when it changes)
    <main directory>/<name>/nec_model/      NEC model of the last antenna: complete decks of the simulation and
                                            of the optimisation with the latest dimensions (see hexbeam_necmodel)

``name`` holds only the letters A-Z / a-z and the digits 0-9.  Files are written atomically
(temporary file + ``os.replace``), so a crash or a power cut never leaves a half-written project.
"""

from __future__ import annotations

import dataclasses
import datetime
import json
import math
import os
import re
import tempfile
from typing import Any, Dict, List, Optional, Tuple

from hexbeam_core import BandEval, Design
from hexbeam_necmodel import FILES as NEC_FILES, NEC_MODEL_DIR, build_nec_model
from hexbeam_opt import Candidate, ConvRow, OptResult

PROJECT_VERSION = 1
PROJECT_FILE = "project.json"
RESULT_FILE = "result.json"
DEFAULT_ROOT_NAME = "hexbeam_studio"
NAME_RE = re.compile(r"[A-Za-z0-9_-]+")


class ProjectError(Exception):
    """A project could not be created, read or written."""


# ---------------------------------------------------------------------------
# Names and folders
# ---------------------------------------------------------------------------


def default_root() -> str:
    """``<home of the user>/hexbeam_studio``."""
    return os.path.join(os.path.expanduser("~"), DEFAULT_ROOT_NAME)


def valid_name(name: str) -> bool:
    """True for a non-empty name made only of the letters A-Z, a-z, the digits 0-9, '_' and '-'."""
    return bool(NAME_RE.fullmatch(name or ""))     # fullmatch: "$" would let a trailing newline through


def project_path(root: str, name: str) -> str:
    return os.path.join(root, name)


def is_project(path: str) -> bool:
    return os.path.isfile(os.path.join(path, PROJECT_FILE))


def list_projects(root: str) -> List[str]:
    """Names of the projects found in ``root`` (folders holding a project file), sorted."""
    try:
        entries = os.listdir(root)
    except OSError:
        return []
    return sorted((e for e in entries if is_project(os.path.join(root, e))), key=str.lower)


def name_taken(root: str, name: str) -> bool:
    """True when ``root`` already has an entry with that name; the comparison ignores the case,
    because Windows and macOS file systems do."""
    try:
        return any(e.lower() == name.lower() for e in os.listdir(root))
    except OSError:
        return False


# ---------------------------------------------------------------------------
# Atomic files
# ---------------------------------------------------------------------------


def write_atomic(path: str, text: str) -> None:
    """Write ``text`` (UTF-8) to ``path`` through a temporary file in the same folder."""
    folder = os.path.dirname(path) or "."
    os.makedirs(folder, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", suffix=".part", dir=folder)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
            fh.flush()
            try:
                os.fsync(fh.fileno())
            except OSError:
                pass
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


# ---------------------------------------------------------------------------
# JSON of the result (complex numbers and NaN are not JSON)
# ---------------------------------------------------------------------------


def _enc(o: Any) -> Any:
    if isinstance(o, complex):
        return {"__c__": [_enc(o.real), _enc(o.imag)]}
    if isinstance(o, float):
        if math.isfinite(o):
            return o
        return {"__f__": "nan" if math.isnan(o) else ("inf" if o > 0 else "-inf")}
    if dataclasses.is_dataclass(o) and not isinstance(o, type):
        return {f.name: _enc(getattr(o, f.name)) for f in dataclasses.fields(o)}
    if isinstance(o, dict):
        return {str(k): _enc(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_enc(v) for v in o]
    return o


def _dec(o: Any) -> Any:
    if isinstance(o, dict):
        if set(o) == {"__c__"}:
            re_, im = o["__c__"]
            return complex(_dec(re_), _dec(im))
        if set(o) == {"__f__"}:
            return float(o["__f__"])
        return {k: _dec(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_dec(v) for v in o]
    return o


def _only(cls, data: dict) -> dict:
    """Entries of ``data`` that are fields of the dataclass ``cls`` (a newer file may hold more)."""
    names = {f.name for f in dataclasses.fields(cls)}
    return {k: v for k, v in data.items() if k in names}


def _eval_from(d: dict) -> BandEval:
    ev = BandEval(**_only(BandEval, d))
    ev.pattern = [tuple(p) for p in ev.pattern]
    return ev


def result_to_json(res: OptResult) -> str:
    """The result without its design (the design lives in project.json)."""
    data = {f.name: _enc(getattr(res, f.name)) for f in dataclasses.fields(res) if f.name != "design"}
    return json.dumps({"version": PROJECT_VERSION, "result": data}, separators=(",", ":"))


def result_from_json(text: str, design: Design) -> OptResult:
    """Rebuild an ``OptResult``; ``design`` becomes its design (the same object the interface edits)."""
    root = json.loads(text)
    if not isinstance(root, dict) or not isinstance(root.get("result"), dict):
        raise ValueError("not a Hexbeam Studio result")
    d = _dec(root["result"])
    res = OptResult(design=design)
    res.evals = {k: _eval_from(v) for k, v in d.get("evals", {}).items()}
    res.history = {k: [Candidate(**_only(Candidate, c)) for c in v] for k, v in d.get("history", {}).items()}
    res.pareto = {k: [Candidate(**_only(Candidate, c)) for c in v] for k, v in d.get("pareto", {}).items()}
    res.conv = [ConvRow(**_only(ConvRow, c)) for c in d.get("conv", [])]
    res.log = [str(x) for x in d.get("log", [])]
    res.bound_hits = {k: [tuple(t) for t in v] for k, v in d.get("bound_hits", {}).items()}
    res.n_sims = int(d.get("n_sims", 0))
    res.elapsed = float(d.get("elapsed", 0.0))
    res.cancelled = bool(d.get("cancelled", False))
    return res


# ---------------------------------------------------------------------------
# Save / load
# ---------------------------------------------------------------------------


def now_iso() -> str:
    return datetime.datetime.now().replace(microsecond=0).isoformat()


def save_state(path: str, design: Design, ui: dict, meta: Optional[dict] = None) -> None:
    """Write project.json: the design plus the state of the interface."""
    meta = dict(meta or {})
    meta["updated"] = now_iso()
    meta.setdefault("created", meta["updated"])
    meta["name"] = os.path.basename(os.path.normpath(path))
    doc = {"version": PROJECT_VERSION, "meta": meta, "ui": ui, "design": json.loads(design.to_json())}
    try:
        write_atomic(os.path.join(path, PROJECT_FILE), json.dumps(doc, indent=1, ensure_ascii=False))
    except OSError as e:
        raise ProjectError("%s: %s" % (path, e)) from e


def save_result(path: str, result: Optional[OptResult]) -> None:
    """Write result.json; without a result the file is removed."""
    f = os.path.join(path, RESULT_FILE)
    try:
        if result is None:
            if os.path.isfile(f):
                os.unlink(f)
            return
        write_atomic(f, result_to_json(result))
    except OSError as e:
        raise ProjectError("%s: %s" % (path, e)) from e


def save_nec_model(path: str, design: Design, result_key: Optional[str] = None) -> bool:
    """Write ``<path>/nec_model/``: the complete NEC model of the antenna with the latest dimensions
    (decks of the simulation and of the optimisation, wire table, dimensions, settings).
    ``result_key``: ``simulation_key`` of the design the stored result belongs to (None: no result).

    Returns False, leaving the model written before untouched, when the geometry of the design
    cannot be built right now (a half-edited design); ``ProjectError`` when the files cannot be written."""
    try:
        files = build_nec_model(design, result_key)
    except (ValueError, KeyError, ZeroDivisionError, ArithmeticError, IndexError, TypeError):
        return False
    folder = os.path.join(path, NEC_MODEL_DIR)
    try:
        for name, text in files.items():
            write_atomic(os.path.join(folder, name), text)
        for name in NEC_FILES:                    # a file of an older model that is no longer produced
            if name not in files and os.path.isfile(os.path.join(folder, name)):
                os.unlink(os.path.join(folder, name))
    except OSError as e:
        raise ProjectError("%s: %s" % (folder, e)) from e
    return True


def load_project(path: str) -> Tuple[Design, dict, dict, Optional[OptResult], str]:
    """Read a project folder: ``(design, ui, meta, result, warning)``.

    A project file that cannot be read raises ``ProjectError``.  A result that cannot be read
    only gives ``result = None`` and a text in ``warning`` (the design and the interface state
    are still loaded)."""
    try:
        with open(os.path.join(path, PROJECT_FILE), "r", encoding="utf-8") as fh:
            doc = json.load(fh)
        if not isinstance(doc, dict):
            raise ValueError("not a Hexbeam Studio project")
        if int(doc.get("version", PROJECT_VERSION)) > PROJECT_VERSION:
            raise ValueError("project version %s is newer than supported (%d)" % (doc.get("version"), PROJECT_VERSION))
        design = Design.from_json(json.dumps(doc.get("design", {})))
        ui = doc.get("ui", {})
        meta = doc.get("meta", {})
        if not isinstance(ui, dict) or not isinstance(meta, dict):
            raise ValueError("bad project file")
    except (OSError, ValueError, TypeError, KeyError) as e:
        raise ProjectError("%s: %s" % (path, e)) from e
    result, warning = None, ""
    rf = os.path.join(path, RESULT_FILE)
    if os.path.isfile(rf):
        try:
            with open(rf, "r", encoding="utf-8") as fh:
                result = result_from_json(fh.read(), design)
        except (OSError, ValueError, TypeError, KeyError) as e:
            result, warning = None, "result.json: %s" % e
    return design, ui, meta, result, warning


def create_project(root: str, name: str, design: Design, ui: dict) -> str:
    """Create ``<root>/<name>`` with the given initial state; returns the folder."""
    if not valid_name(name):
        raise ProjectError("invalid name")
    if name_taken(root, name):
        raise ProjectError("exists")
    path = project_path(root, name)
    try:
        os.makedirs(path)
    except OSError as e:
        raise ProjectError("%s: %s" % (path, e)) from e
    save_state(path, design, ui, {"created": now_iso()})
    save_nec_model(path, design)
    return path
