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

"""Translation registry: every language lives in its own module i18n/lang_<code>.py."""

import importlib
import os
import pkgutil
from typing import Dict, List

MAX_HELP = 1024
DEFAULT = "en"
_cache: Dict[str, object] = {}


def available() -> List[str]:
    """Language codes found as i18n/lang_<code>.py files."""
    here = os.path.dirname(os.path.abspath(__file__))
    return sorted(m.name[5:] for m in pkgutil.iter_modules([here]) if m.name.startswith("lang_"))


def _mod(code: str):
    if code not in _cache:
        try:
            _cache[code] = importlib.import_module("i18n.lang_" + code)
        except ImportError:
            _cache[code] = None
    return _cache[code]


def tr(lang: str, key: str) -> str:
    """Return the text for key; falls back to English, then to the key itself."""
    for c in (lang, DEFAULT):
        m = _mod(c)
        if m is not None and key in m.STRINGS:
            return m.STRINGS[key]
    return key


def help_text(lang: str, key: str) -> str:
    """Tooltip text (truncated to 1024 characters)."""
    for c in (lang, DEFAULT):
        m = _mod(c)
        if m is not None and key in m.HELP:
            return m.HELP[key][:MAX_HELP]
    return ""


def language_name(code: str) -> str:
    m = _mod(code)
    return getattr(m, "NAME", code) if m else code
