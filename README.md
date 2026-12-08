# Hexbeam Studio

**English** | [Español](README.es.md) | [Italiano](README.it.md)

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![Engine](https://img.shields.io/badge/engine-nec2c-orange.svg)

Calculation, `nec2c` simulation, optimisation and build plan for **multiband hexbeam antennas**
(G3TXQ-style hexagonal beams). Give it the bands you want to cover and it finds the wire dimensions, simulates the
complete antenna, and produces everything you need to buy the parts and build it: cut list, marks along the spreaders,
supporting elements and a PDF report.

Author: **Emiliano Gonzalez - LU3VEA** · License: **GNU GPL v3** (see [LICENSE](LICENSE)).

![Hexbeam Studio - Design tab](docs/images/en/01_design.png)

## Contents

- [Features](#features)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Guided tour of the interface](#guided-tour-of-the-interface)
- [Command line](#command-line)
- [Output files](#output-files)
- [How it works](#how-it-works)
- [Project layout](#project-layout)
- [Tests](#tests)
- [Languages](#languages)
- [Regenerating the screenshots](#regenerating-the-screenshots)
- [License](#license)

## Features

- Any combination of bands (40, 30, 20, 17, 15, 12, 10 and 6 m presets, plus custom bands such as 60 m).
- **One complete NEC-2 model** of the whole antenna: every active band, all driven elements wired in parallel
  through the vertical feed bus, floating reflectors, real or free-space ground.
- **Optimiser** that tunes, for every band, the element lengths *and* the vertical distances between the wires of the
  bands, always on the complete structure (global search, joint refinement, final polish).
- Convergence check of the segmentation: bands whose impedance still depends on the mesh are flagged.
- Construction data: wire cut list (including feed-bus jumpers), marks along each spreader, support cords, centre post,
  hardware list and a **purchase plan** that fits your commercial lengths with the least waste.
- **Construction drawings**: a set of scaled A4 sheets (assembly, build sequence, hub, post and feed bus, marking chart,
  cords, frame squaring, one wire plan per band, details) with the real dimensions calculated for your design, shown
  in the *Plots* tab, saved as PNG files and included in the PDF report.
- Graphical interface (CustomTkinter, light mode) and a full command-line interface that share the same engine.
- Interface and reports in **English, Spanish and Italian**; one tooltip (`?` icon) on every configurable element.
- UI scale selector for normal and high-DPI monitors.
- Parallel simulation, symmetry reduction and result caching for speed.

## Installation

Requirements: Python 3.9 or newer with Tk, and the `nec2c` executable.

```bash
# Debian / Ubuntu
sudo apt install nec2c python3-tk
pip install -r requirements.txt        # numpy, matplotlib, customtkinter, reportlab, pillow
```

On other systems install Python with Tk support from your package manager or python.org and build `nec2c` from source
(its path can then be given in the interface, or with `--nec2c PATH` on the command line). On Windows the
`nec2c.exe` shipped in `nec_win/` is used when no other `nec2c` is found.

```bash
git clone <your repository URL> hexbeam
cd hexbeam
python3 hexbeam_studio.py          # opens the GUI
```

## Quick start

1. Open the **Design** tab and tick the bands you want to cover.
2. Press **Compute starting dimensions** (or go straight on and optimise).
3. Go to **Simulate / Optimise** and press **Optimise dimensions**. Use quality *fast* to try things out and *normal* or
   *thorough* for the final design.
4. Review the results table and the **Plots** and **3D** tabs.
5. Open **Export** and press **Generate report** to get the PDF, cut list, NEC deck and project file.
6. Build the antenna from the **Construction** data and trim it with an antenna analyser.

## Guided tour of the interface

All screenshots below come from the real program (design: 20 m, 15 m and 10 m, real ground, hub at 10 m, quality *fast*).

### Top bar: language and scale

The top-right corner holds the **Language** selector (English, Spanish, Italian; every text, selector and report
section follows it) and the **Scale** selector (100-300 %: use 100 % on a normal monitor and 150-200 % on high-DPI
screens). The scale is detected automatically on Linux and both choices are remembered in `~/.hexbeam_gui.json`. Both
selectors are disabled while a calculation is running. The dark-orange **?** icon next to each option shows a help
tooltip (at most 1024 characters) when the mouse is over it.

### Projects

The **Project** button (left of the language selector) opens a window with:

- **Main directory**: the folder that holds all the projects; `~/hexbeam_studio` (the `hexbeam_studio` folder in the
  user's home) by default.
- **New project**: asks for the project name, which may contain only the letters A-Z, the digits 0-9, the underscore (_) and the hyphen (-) (no spaces);
  it is the name of the project's folder inside the main directory.
- **Change project**: lists the projects of the main directory; choosing one loads it.

A project is a folder with `project.json` (the design plus every state of the interface: the text of every field, even
if it was not applied yet, the bands, the open tab and figure, the 3-D camera, the logs) and `result.json` (the result
of the last simulation or optimisation). Both are written by themselves, within a second of any change in a parameter or
a result, when a calculation ends and when the program is closed. The program always starts with the last project that
was used; the first time it opens the Project window to create one. The reports of a project are exported by default to
its `export/` folder. The `nec_model/` folder of the project always holds the complete NEC model of the last antenna, with its latest dimensions: the portable deck, the decks of the simulation and of the optimiser stages, the wire table and the dimensions and settings (`model.json`); it is rewritten whenever the design changes. The project cannot be changed while a calculation is running. The language is part of the project;
the scale of the interface is a setting of the computer and stays in `~/.hexbeam_gui.json`.

### 1. Design

![Design tab](docs/images/en/01_design.png)

*Left column - **Bands to cover**.* Tick **Use** for every band the antenna must handle. **From MHz / To MHz** is the
segment the optimiser works on (by default the area of interest of each band, for example 28.0-29.0 MHz on 10 m);
narrow it to the part you really use. **Weight** tells the optimiser how much to favour one band when there are
trade-offs (1.0 = neutral). Under the table you can add a **custom band** (name, lower and upper MHz, then `+`).

*Right column - settings (scrollable).*

| Section | Options |
| --- | --- |
| **Material and structure** | Element wire (copper bare, thin or thick PVC, CCS, stainless steel, aluminium; it sets the conductivity and the insulation shortening factor), wire diameter, reflector shape (**U** broadband or **W** classic), maximum radius of the lowest band (0 = automatic), spreader bow *c* (`z = c·r²`), geometry (**conformal**: wires follow the bowed spreaders; **flat**: one plane per band), minimum and maximum spacing between bands, feed gap, feed-zone segment length, final mesh scale, end allowance per wire end |
| **Simulation environment** | Free space or real ground, ground class (poor, average, good, sea water), hub height above ground |
| **Optimisation targets** | F/B target, target VSWR, reference impedance, search quality (*fast*, *normal*, *thorough*), faster ground model in stage B, CPU workers (0 = all cores) |
| **nec2c engine** | Path of the `nec2c` executable (empty = automatic: the `NEC2C` environment variable, the program folder (`src/` or the project root), `nec_win/` on Windows, then the `PATH`) |
| **Commercial lengths** | Spreaders, centre post, wire rolls and cord rolls available in your market; whether the spreaders can be cut to size |

The three buttons at the bottom are **Compute starting dimensions** (scaled template), **Load project** and
**Save project** (`.json`). A project file with a value of the wrong type or outside its allowed choices is rejected with a message.

The dimensions of the bands are kept: only **Compute starting dimensions** resets them (for every band). A band ticked after
the dimensions exist gets starting dimensions of its own, and the bands already calculated keep theirs.

Hover over any **?** icon to read its help:

![Tooltip on a configurable element](docs/images/en/02_design_help.png)

Scrolling down shows the remaining sections:

![Design tab, lower part](docs/images/en/03_design_more.png)

### 2. Dimensions

![Dimensions tab](docs/images/en/04_dimensions.png)

The table lists, for every band: the centre frequency, `ra` (radius of the driven apex), `rr` (radius of the reflector
knees), the tip `|y|`, the tip-to-tip gap between driven element and reflector, `z` (height offset of the band wires above
the reference band, the highest-frequency one), `dz` (vertical distance to the next higher-frequency band) and the **cut length** of one driven half and of the reflector.
Below it, a top view draws the hexagon with the six spreaders (S1-S6), the driven elements (solid) and the reflectors
(dashed). It refreshes every time the dimensions change.

### 3. Simulate / Optimise

![Simulate / Optimise tab](docs/images/en/05_simulate.png)

- **Simulate current geometry** runs nec2c on the dimensions as they are (a band that has none gets the starting dimensions).
- **Optimise dimensions** runs the full optimiser with the quality chosen in *Design*. The bands optimised before start from
  their current dimensions and never go back to the template. When bands were added after an optimisation, the log shows two
  phases: phase 1 optimises only the new bands (the others stay as they are) and phase 2 optimises the complete antenna, so
  the earlier optimisations are refined, not lost. **Cancel** stops the search; the dimensions reached so far still get the final sweep (without the convergence check).
  If the final sweep fails, the optimised dimensions are kept in the project and can be evaluated with *Simulate current geometry*.
- The progress bar shows the stage and the estimated remaining time.
- The **results table** gives, per band: minimum and maximum VSWR inside the segment, bandwidth with VSWR < 2, gain
  (dBi), front-to-back ratio, take-off angle (TOA) and the impedance at the segment centre.
- The **log** shows every stage with `[elapsed | ETA]` stamps, the best parameters found, which parameters ended on
  a search bound, and the convergence check. A band that is not converged is also reported in red in the status bar.

### 4. Construction

![Construction tab](docs/images/en/06_construction.png)

Three tables with everything needed to build it:

- **Cut list**: per band, the two driven halves, the reflector (with the NEC length, the real cut length and each
  leg), the tip spacer cords and the vertical **feed-bus jumpers** between bands.
- **Supporting elements**: spreaders, centre post, support cords and perimeter cord, with lengths and notes.
- **Purchase plan**: wire rolls, spreaders, post and cord, fitted to the commercial lengths configured in *Design*,
  with the waste percentage and how the pieces are cut. Wire and cord are bought as the cheapest mix of rolls that
  really holds every piece: a piece is never spliced across two rolls.

### 5. Plots

Seven buttons switch between the figures. They are also saved in the PDF report.

| | |
| --- | --- |
| ![Top view](docs/images/en/07_plots_top.png) **Top view** - all bands on the hexagon. | ![Side view](docs/images/en/08_plots_side.png) **Side view** - orthogonal projection of the built antenna (wires, bowed spreaders, cords, post). |
| ![VSWR](docs/images/en/09_plots_swr.png) **VSWR** - extended sweep around each band (log scale), one panel per band, segment shaded, minimum marked. | ![Impedance](docs/images/en/10_plots_imp.png) **Impedance** - resistance (R) and reactance (X) around each band, one panel per band. |
| ![Patterns](docs/images/en/11_plots_pat.png) **Patterns** - continuous azimuth and elevation cuts per band (scroll for the other bands). | ![Pareto](docs/images/en/12_plots_pareto.png) **Pareto** - every geometry tried by the optimiser, one panel per band (F/B against mean VSWR, colour = gain); red circles are non-dominated, the star is the final design. |

**Plans** (seventh button) - the construction drawings. They are calculated from the current design and need no
simulation, so they are drawn on demand the first time the view is opened; the sheet selector (`<`, list, `>`) steps
through the set. Every sheet is an A4 page with the real dimensions of
your antenna (each view is drawn to true scale), and the same sheets go into section 6 of the PDF report and are
exported as `hexbeam_plan_NN.png`:

| Sheet | Content |
| --- | --- |
| 1 | General assembly and parts key |
| 2 | Build sequence in nine small drawings |
| 3 | Hub plate and spreader seats |
| 4 | Centre post and feed bus: feed terminals, bus wiring and choke |
| 5 | Spreader marking chart: every mark along each spreader and its radius |
| 6 | Support cords and spreader bow |
| 7 | Frame layout and squaring checks (sides and diagonals of the hexagon) |
| 8 ... | One wire plan per band, lowest frequency first: every leg with its cut length and the points on the spreaders |
| last | Details (tip spacers, stand-offs, wire ends) and the complete cut list |

| | | |
| --- | --- | --- |
| ![Assembly sheet](docs/images/en/16_plan_assembly.png) **Sheet 1** - assembly overview and parts key. | ![Marking chart](docs/images/en/17_plan_marks.png) **Sheet 5** - marking chart along the spreaders. | ![Wire plan](docs/images/en/18_plan_band.png) **Sheet 8** - wire plan of one band. |

The marks are measured from the **inner end of the spreader tube**, which is inserted into the hub; the marking chart
shows where the axis of the post falls on the tube. The sheets also give the **radius** of every mark (horizontal
distance from the axis of the post), which does not depend on how deep the tubes are inserted, so it is the figure to
use as a cross-check.

### 6. 3D

| | |
| --- | --- |
| ![3D antenna](docs/images/en/13_3d_antenna.png) **Antenna** - the built structure: wires per band, feed bus, bowed spreaders, cords and post, at real proportions. | ![3D pattern](docs/images/en/14_3d_pattern.png) **Pattern** - the 3D radiation pattern of the selected band (colour = dBi, red arrow = front). |

Choose the band with the selector, switch between **Antenna** and **Pattern**, and use the **Perspective / Top / Front /
Side** buttons for preset views. **Left drag** rotates, **middle drag** moves, **right drag or wheel** zooms.

### 7. Export

![Export tab](docs/images/en/15_export.png)

Choose the output folder (it is created if needed) and press **Generate report**. The log lists every file written;
**Open folder** opens it in your file manager. See [Output files](#output-files).

The report always belongs to the simulation it came from: if the bands, dimensions, ground, wire or segmentation settings
were changed after the last simulation or optimisation, the export is refused until the simulation is run again (targets,
stock lists and cut allowances may be changed freely). Only one export runs at a time.

## Command line

```bash
# optimise five bands over real ground, hub at 10 m
python3 hexbeam_studio.py --cli --bands 20m,17m,15m,12m,10m --out result --quality normal --ground real --height 10

# re-simulate a saved project without optimising
python3 hexbeam_studio.py --cli --load result/hexbeam_project.json --simulate-only --out result

# continue optimising from a saved project (its optimised dimensions are the starting point)
python3 hexbeam_studio.py --cli --load result/hexbeam_project.json --quality thorough --out result

# custom band and Italian reports
python3 hexbeam_studio.py --cli --bands 20m,15m --custom-band 60m:5.3515:5.3665 --lang it --out result
```

| Option | Meaning |
| --- | --- |
| `--cli` | Run without the GUI |
| `--bands`, `--custom-band NAME:FLO:FHI` | Bands to cover (default `20m,17m,15m,12m,10m`) and extra bands |
| `--out DIR` | Output folder (default `hexbeam_out`) |
| `--load FILE` | Load a project; its bands and values are kept, only options given explicitly override them |
| `--simulate-only` | Simulate without optimising |
| `--quality fast\|normal\|thorough` | Search effort |
| `--ground free\|real`, `--ground-class`, `--height` | Environment (`Poor`, `Average`, `Good`, `Sea water`) and hub height (m) |
| `--wire`, `--wire-dia` | Wire preset and diameter (mm) |
| `--shape U\|W`, `--rmax`, `--bow` | Reflector shape, maximum radius of the lowest band (m), spreader bow *c* |
| `--geometry conformal\|flat` | Conformal (default) or flat model |
| `--stack-pitch`, `--stack-max` | Minimum (and starting) and maximum spacing between consecutive bands (m); minimum 10 mm |
| `--feed-gap`, `--feed-zone-h` | Feed gap and feed-zone segment length (m) |
| `--final-scale` | Segmentation scale of the final polish, sweeps and deck (default 2; higher = slower and more converged) |
| `--swr-target`, `--fb-target` | Optimisation targets |
| `--fast-ground` | Stage B over the faster reflection-coefficient ground; the final results always use Sommerfeld |
| `--no-symmetry` | Simulate every wire explicitly instead of half the structure plus a mirror card |
| `--jobs N`, `--nec2c PATH`, `--lang en\|es\|it` | CPU workers (0 = all), nec2c path, language of reports and messages |

The CLI and the GUI share the same defaults (`Settings`). Unknown band names and malformed `--custom-band` values are rejected
with a message.

## Output files

| File | Content |
| --- | --- |
| `hexbeam_report.pdf` | Design report: overview, performance per band, complete dimensions leg by leg, cut list, marks along the spreaders, supporting elements and purchase plan, construction drawings (one A4 sheet per page), impedance and patterns, Pareto front, convergence check, tuning notes |
| `hexbeam_report.txt` | Text version of the report |
| `hexbeam_cutlist.csv` | Cut list for spreadsheets |
| `hexbeam_best.nec` | NEC-2 deck of the final antenna (all wires explicit, same mesh as the report) |
| `nec_model/` | Complete NEC model (decks of the simulation and of the optimiser, `wires.csv`, `model.json`, `README.txt`) |
| `hexbeam_project.json` | Project (bands, settings, dimensions) to reload in the GUI or with `--load` |
| `hexbeam_plan_NN.png` | The construction sheets, one file per sheet (`NN` = sheet number) |
| `hexbeam_*.png` | The other figures |

## How it works

**Model.** A single NEC-2 structure with all active bands: driven elements in parallel through the vertical feed bus
(wires at `y = ±feed_gap/2`), isolated reflectors, and the source in the feed gap at the lowest band level (two half-length
wires that meet on the symmetry plane). One segmentation criterion (`Design.seg_freq()`, the highest band frequency) is
shared by the optimiser, the sweeps, the convergence check and the exported deck, so the report and the deck give the same
impedance. Cut lengths include the feed-bus jumpers.

**Optimiser.** Every band has five free variables `[ra, rr, yt, gap, dz]`: radii of the driven apex and of the reflector
knees, `|y|` of the tips, tip-to-tip gap and `dz`, the vertical distance to the next higher-frequency band of the stack (the
highest-frequency band is the reference and has no `dz`). `dz` is searched between `--stack-pitch` and `--stack-max`, so element lengths and the
distances between the antennas of each band are optimised together on the complete structure. If a radial dimension of the
lowest band ends on its upper bound, the log suggests a larger maximum radius to optimise again from the current dimensions. The search runs in three
stages: A (free space, coarse mesh, band by band), B (every band together at the regular mesh over the requested ground; a single
band takes part only over a real ground) and C (polish at the final scale).

The dimensions already optimised are never reset by an optimisation. Each band carries a *tuned* mark (stored in the project)
that is set when the optimiser has tuned it together with the rest of the antenna. Bands that are not tuned (the first run,
or after *Compute starting dimensions*) go through all three stages. When tuned and new bands are mixed, phase 1 runs the three
stages for the new bands only, with the tuned bands present in the structure but unchanged, and phase 2 runs stages B and C
over every band starting from its current dimensions. Projects saved without the mark count as tuned unless their dimensions are
still the starting template.

**Feed zone and mesh.** The source gap, the tapered wires next to it and the vertical bus segments share one length
(`Settings.feed_zone_h_m`, 0.03 m by default, divided by the segmentation scale, never below 8 wire radii). Away from the feed zone, wires use the
regular segment length and are split into shorter pieces only where another unconnected wire runs close by (segment
at most twice that distance, neighbouring segments differing by at most 2x within a wire and less than 5x at junctions). No
segment of the structure is shorter than 8 wire radii (a wire piece that is itself shorter keeps one segment).

**Symmetry and speed.** The antenna is symmetric about the X-Z plane, so simulations use the half `y >= 0` plus a `GX` card
(about 2.5 times faster, identical results; verified at run time). Optimiser candidates run in parallel (`--jobs`), repeated
candidates come from a cache, invalid geometries are discarded before simulating, the fine and the extended sweeps form a
single batch of independent frequencies split into nec2c processes sized by their estimated cost (the deck is built once per batch, the Sommerfeld ground integrals count as a fixed cost per frequency, and a shared gate keeps the number of nec2c processes running at once at or below `--jobs`, however many candidates are scored together and also in the convergence check), and stages with less than 0.1 % total improvement skip their remaining passes. Candidates whose dimensions agree to a nanometre count as one.

**Final scale.** The last polish, the final sweeps, the exported deck and the convergence reference use the same
segmentation scale (`--final-scale`, default 2), so what is optimised is what is reported.

**Pattern peak.** Gain, take-off angle and azimuth are interpolated (parabola) between pattern samples; F/B is the mean over
the elevations within 10° of the take-off angle. The numerically null samples nec2c prints on the horizon over real ground
(-199 / -999.99 dB) are discarded.

**Convergence check.** The whole structure is compared at 1, 1.5 and 2 times the final scale at the band edges and centre.
A band passes when the centre impedance changes by less than 10 % (relative to the larger of |Z| and Z0) and the VSWR by less
than 0.2. Bands that do not pass are flagged in the log, the status bar, the text report and the PDF: confirm them on site.

**Limits.** The feed line, any balun or choke, the dielectric of spreaders and cords, and nearby objects are not modelled.
Cut length = NEC length × insulation factor + 2 × end allowance. Impedances of a multiband model with wires a few
centimetres apart remain sensitive to the mesh, and the optimiser does not validate against another solver. Always verify with an
analyser, start long and trim 1-2 %, and use a 1:1 common-mode choke at the feed point. A U reflector gives a larger turning
radius than a W one; W saves radius at the cost of F/B.

## Project layout

| File | Purpose |
| --- | --- |
| `hexbeam_studio.py` | Entry point in the project root: starts the GUI or the command line |
| `src/hexbeam.py` | Command-line parser and entry function |
| `src/hexbeam_core.py` | Band database, 3-D conformal geometry, NEC-2 deck, nec2c runner and parser |
| `src/hexbeam_opt.py` | Optimiser of the complete structure, sweeps, convergence check |
| `src/hexbeam_build.py` | Cut list, supports, marks on the spreaders, purchase plan |
| `src/hexbeam_pattern.py` | Smooth resampling of the radiation-pattern tables |
| `src/hexbeam_plots.py` | Side view, VSWR / impedance, patterns, 3D surface |
| `src/hexbeam_report.py` | Text, CSV and PDF exports |
| `src/hexbeam_plans.py` | Construction drawings: the A4 sheets with the calculated dimensions |
| `src/hexbeam_run.py` | Quality presets, `optimise()` and `export_all()` shared by CLI and GUI |
| `src/hexbeam_gui.py` | CustomTkinter front end |
| `src/hexbeam_project.py` | Project folders: names, atomic saving, design, interface state and result files |
| `src/i18n/` | One module per language (`lang_en.py`, `lang_es.py`, `lang_it.py`) |
| `nec_win/` | `nec2c.exe` for Windows, found automatically on that system |
| `tests/` | Unit tests |
| `tools/make_screenshots.py` | Regenerates the screenshots of this documentation |

## Tests

```bash
python3 -m unittest discover -s tests -v
xvfb-run -a python3 -m unittest discover -s tests -v    # also runs the GUI test (needs a display)
```

Tests that need `nec2c` are skipped when it is not installed.

## Languages

Each language is an independent file `src/i18n/lang_<code>.py` with `STRINGS` (interface and report texts) and `HELP` (tooltips,
at most 1024 characters each). To add a language, copy `lang_en.py` as `lang_xx.py` and translate the values; it
appears by itself in the language selector and in `--lang`. The tests check that every language has the same keys and
the same format placeholders.

## Regenerating the screenshots

```bash
xvfb-run -a -s "-screen 0 1500x950x24" python3 tools/make_screenshots.py --out docs/images
```

The script optimises a small design once per language and saves every tab to `docs/images/<lang>/`, together with three sample
construction sheets (`16_plan_assembly`, `17_plan_marks`, `18_plan_band`). To rewrite only the sample sheets, without GUI, display
or `nec2c`, from the initial dimensions of the design:

```bash
python3 tools/make_screenshots.py --out docs/images --plans-only
```

## License

Copyright (C) 2026 Emiliano Gonzalez - LU3VEA

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public
License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later
version. It is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied
warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the [LICENSE](LICENSE) file for the full text.

References: G3TXQ, *Broadband Hexbeam* (AntennaX, 2007); N1HXA, Hexbeam (Communications Quarterly, 1996); W1GQL hexbeam notes;
DL7IO reflected-W beam; NEC-2 (Burke and Poggio, LLNL).
