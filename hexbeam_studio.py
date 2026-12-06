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
hexbeam_studio.py - Starts Hexbeam Studio.

All modules of the program live in the src folder; this file puts that folder on the
import path and runs the entry function of src/hexbeam.py.

Usage
-----
  python3 hexbeam_studio.py                # opens the GUI (CustomTkinter, light mode)
  python3 hexbeam_studio.py --cli --bands 20m,15m,10m --out result_dir

License: GNU GPL v3 or later.  Author: Emiliano Gonzalez - LU3VEA.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "src"))

from hexbeam import main  # noqa: E402

if __name__ == "__main__":
    sys.exit(main())
