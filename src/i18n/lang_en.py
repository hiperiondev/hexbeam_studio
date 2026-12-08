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

"""English texts for Hexbeam Studio.

STRINGS: UI and report texts by key. HELP: tooltip texts (max 1024 chars each).
To add a language copy this file as lang_xx.py (xx = ISO code) and translate the values.
"""

NAME = 'English'

STRINGS = {'bld.cord': 'Support cord post top -> spreader',
 'bld.cord_note': 'attached at %.0f %% of the radius (%.2f m from the post), includes 0.30 m of knots',
 'bld.csv_band': 'band',
 'bld.csv_item': 'item',
 'bld.csv_note': 'note',
 'bld.csv_qty': 'qty',
 'bld.driven_half': 'Driven element half',
 'bld.hw_choke': 'Common-mode choke at the feed point',
 'bld.hw_choke_note': 'about 2.5 m of coax wound in 7 turns covers 20-10 m, 3 m for 40-10 m',
 'bld.hw_guides': 'Wire guides / clips on the spreaders',
 'bld.hw_guides_note': 'one per wire attachment point',
 'bld.hw_hub': 'Hub plate (hexagonal) for six spreaders',
 'bld.hw_hub_note': 'spreader root offset %.0f mm from the post axis',
 'bld.hw_terminals': 'Ring terminals / wire ties at wire ends',
 'bld.hw_terminals_note': '2 driven halves x 2 ends + reflector 2 ends per band',
 'bld.hw_ubolts': 'U-bolts or hose clamps for the spreaders',
 'bld.hw_ubolts_note': '2 per spreader',
 'bld.joined': '%.2f m (x%d joined)',
 'bld.jumper': 'Feed bus jumper',
 'bld.jumper_note': 'vertical wire between adjacent feed points, NEC length %.3f m',
 'bld.legs': 'legs %s m',
 'bld.needs_joint': 'each piece needs a joint: %.2f m',
 'bld.note_ins': 'Insulation factor applied to the cut lengths: %.3f (%s).',
 'bld.note_marks': 'Spreader marks are measured from the INNER end of the tube (the one inside the hub '
                   'clamp).',
 'bld.note_planes': "The 'standoff' values give the height of every wire above (+) or below (-) the bowed "
                    'spreader at its attachment point. The driven elements of all bands are wired in '
                    'parallel through the vertical feed-bus jumpers of the cut list; the reflectors are '
                    'floating.',
 'bld.note_trim': 'Dimensions come from a NEC-2 model of the complete structure (all bands, bare wires, feed '
                  'bus included). Real antennas need a final trim (typically 1-2 %) with an antenna '
                  'analyser.',
 'bld.one_per_bar': '1 piece %.3f m per bar',
 'bld.p_cord': 'Cord (Kevlar / dacron / polyester)',
 'bld.p_cord_note': '%.1f m needed (+10 %% spare): support %.1f m, perimeter %.1f m, tip cords %.1f m',
 'bld.p_post': 'Centre post',
 'bld.p_spreaders': 'Spreaders',
 'bld.p_wire': 'Element wire %.1f mm',
 'bld.p_wire_note': '%.1f m of cuts + 3 %% spare',
 'bld.perimeter': 'Perimeter cord between spreader tips',
 'bld.perimeter_note': 'hexagon side = outer radius + 0.25 m of knots',
 'bld.post': 'Centre post (aluminium tube)',
 'bld.post_note': '0.20 m below the hub plate, top %.2f m above it',
 'bld.reflector': 'Reflector',
 'bld.roll': '%.0f m roll',
 'bld.spacer': 'Tip spacer cord',
 'bld.spacer_note': 'tip to tip %.3f m + 0.06 m knots',
 'plan.s5_tie_note': 'A*, D*: tie of each tip cord on S2 and S5. The cord continues on the same straight line as the last leg of its wire up to the spreader (it is not perpendicular to the tube); the mark is measured as if the tube were straight, following the curve.',
 'plan.s5_tie_title': 'Tip cord ties on S2 and S5',
 'plan.sb_leg_t': 'tie: mark in mm',
 'rep.cuerda_punta_nota': 'along the wire line to the spreader; straight length %.3f m + knots',
 'rep.h_cuerda_reflector': 'Reflector tip cord: mark (m) / length (m)',
 'rep.h_cuerda_excitado': 'Driven tip cord: mark (m) / length (m)',
 'rep.marcas_cuerdas_punta': 'Tip cord ties on S2/S5 (the cord continues the wire to the spreader)',
 'plan.s5_tipcord': 'cord %s',
 'plan.sb_tie': 'cord tie',
 'plan.s8_r_r': 'reflector',
 'plan.s8_r_d': 'driven',
 'plan.s8_c_spacer_r': 'Reflector tip cord (x2)',
 'plan.sb_w_tipr': 'Reflector tip cord',
 'plan.sb_w_tipd': 'Driven tip cord',
 'bld.tipcord_note': 'continues the wire to the spreader: straight length %.3f m + 0.06 m knots; mark %.0f mm',
 'bld.tipcord_r': 'Reflector tip cord',
 'bld.tipcord_d': 'Driven tip cord',
 'bld.spreader': 'Spreader (fiberglass arm)',
 'bld.spreader_note': 'length with %.2f m inside the hub clamp and %.2f m beyond the outermost wire',
 'cli.bad_band': 'Unknown band(s): %s. Known bands: %s',
 'cli.bad_custom': 'Invalid --custom-band "%s" (expected NAME:FLO:FHI)',
 'cli.bands_ignored': '--bands and --custom-band are ignored with --load (the bands of the project are used)',
 'cli.done': 'done: %s',
 'cli.figures': 'figures...',
 'cli.load_failed': 'Cannot load %s: %s',
 'cli.no_nec': 'nec2c not found. Install it (apt install nec2c) or pass --nec2c PATH.',
 'cli.pdf': 'PDF...',
 'cli.pdf_failed': 'PDF failed: %s',
 'cli.pdf_missing': 'PDF not written (is reportlab installed? pip install reportlab)',
 'fig.imp': 'Impedance',
 'fig.pareto': 'Pareto',
 'fig.pat': 'Patterns',
 'fig.plans': 'Plans',
 'fig.side': 'Side view',
 'fig.swr': 'VSWR',
 'fig.top': 'Top view',
 'opt.cancelled': 'Cancelled by the user',
 'opt.err_geom': 'Invalid geometry: %s',
 'opt.err_nec': 'nec2c not found',
 'opt.err_sim': 'Simulation failed: %s',
 'opt.gclass.Average': 'Average',
 'opt.gclass.Good': 'Good',
 'opt.gclass.Poor': 'Poor',
 'opt.gclass.Sea water': 'Sea water',
 'opt.geom.conformal': 'Conformal (wires follow the spreaders)',
 'opt.geom.flat': 'Flat (one plane per band)',
 'opt.ground.free': 'Free space',
 'opt.ground.real': 'Real ground',
 'opt.l_bound': 'Band %s: %s is on its %s bound',
 'opt.l_bound_hint': 'Hint: the optimum is limited by the maximum radius; try a maximum radius of %.3f m '
                     'and optimise again (the current dimensions are the starting point)',
 'opt.l_conv': 'Segmentation convergence check',
 'opt.l_conv_warn': 'Band %s is NOT converged with the segmentation (dZ %.1f %%, VSWR change %.2f): treat '
                    'the result as approximate',
 'opt.l_final': 'Final sweep of the complete structure',
 'opt.l_global': 'Band %s: score %.3f  ra=%.3f rr=%.3f yt=%.3f gap=%.3f dz=%.3f',
 'opt.l_ground': 'Real ground: %s, hub at %.1f m',
 'opt.l_joint': 'Stage %s %s: score %.3f -> %.3f  ra=%.3f rr=%.3f yt=%.3f gap=%.3f dz=%.3f',
 'opt.l_kept': 'Every band was optimised before: starting from its current dimensions',
 'opt.l_phase_all': 'Phase 2: final optimisation of the complete antenna',
 'opt.l_phase_new': 'Phase 1: new bands (%s); the other bands keep their dimensions',
 'opt.l_start': 'Simulating %d bands with %d parallel jobs',
 'opt.l_sweep': 'Band %s: %.3f-%.3f MHz, %d + %d frequencies',
 'opt.lower': 'lower',
 'opt.p_conv': 'Convergence check',
 'opt.p_done': 'Done',
 'opt.p_final': 'Final sweep and convergence check',
 'opt.p_global': 'Band %s: global search (%d candidates)',
 'opt.p_joint': 'Stage %s: tuning %s',
 'opt.p_refine': 'Band %s: refinement %d/%d',
 'opt.p_sweep': 'Sweep',
 'opt.quality.fast': 'Fast',
 'opt.quality.normal': 'Normal',
 'opt.quality.thorough': 'Thorough',
 'opt.shape.U': 'U (broadband)',
 'opt.shape.W': 'W (classic)',
 'opt.upper': 'upper',
 'opt.wire.Aluminium': 'Aluminium',
 'opt.wire.Copper bare': 'Bare copper',
 'opt.wire.Copper, thick PVC / PE': 'Copper, thick PVC / PE',
 'opt.wire.Copper, thin PVC': 'Copper, thin PVC',
 'opt.wire.Copper-clad steel (CCS)': 'Copper-clad steel (CCS)',
 'opt.wire.Stainless steel': 'Stainless steel',
 'plan.band': 'Band',
 'plan.front': 'front',
 'plan.front_view': 'Front elevation (looking at the antenna from the front)',
 'plan.half_note': 'half shown: the other half is its mirror image',
 'plan.k_no': 'No.',
 'plan.k_part': 'Part',
 'plan.k_qty': 'Qty',
 'plan.k_sheet': 'Sheet',
 'plan.k_size': 'Size / cut length (mm)',
 'plan.key_title': 'Parts key',
 'plan.p_bus': 'Feed bus jumper (cut length; two between consecutive levels)',
 'plan.p_coax': 'Coax feed line with 1:1 common-mode choke',
 'plan.p_coax_sz': 'connected at the lowest feed level',
 'plan.p_cord': 'Support cord, post top to spreader (cut length)',
 'plan.p_driven': 'Driven element wire (two halves per band)',
 'plan.p_guides': 'Wire guides / clips on the spreaders',
 'plan.p_guides_sz': 'one per wire attachment point',
 'plan.p_hub': 'Hub plate with spreader clamps (2 U-bolts per spreader)',
 'plan.p_hub_sz': 'root offset %s from the post axis',
 'plan.p_perimeter': 'Perimeter cord between spreader tips (cut length)',
 'plan.p_post': 'Centre post with feed terminals and cord eyes',
 'plan.p_refl': 'Reflector wire (one per band)',
 'plan.p_spacer': 'Tip cord: continues each wire to the spreader (four per band)',
 'plan.p_spreader': 'Spreader (fibreglass arm) with wire guides',
 'plan.post': 'post',
 'plan.ref_many': 'Sheets %s',
 'plan.ref_one': 'Sheet %s',
 'plan.s1_sub': 'Plan view and front elevation of the complete antenna with every band. The balloons refer '
                'to the parts key below and the following sheets detail each part. All dimensions are in '
                'millimetres and come from the calculated design.',
 'plan.s1_title': 'General assembly and parts key',
 'plan.s2_c_cords': 'Tie a cord from the eye at the post top to each spreader, at the cord mark.',
 'plan.s2_c_feed': 'Join the levels with the bus jumpers, connect the coax and wind the choke.',
 'plan.s2_c_frame': 'Tie the perimeter cords, then check the sides and diagonals of the hexagon.',
 'plan.s2_c_hub': 'Fit the hub plate and the pairs of feed terminals on the post at the heights given.',
 'plan.s2_c_marks': 'Mark the wire positions on the six tubes from the chart before assembling anything.',
 'plan.s2_c_raise': 'Raise the antenna, measure the VSWR on each band and trim the driven wires equally.',
 'plan.s2_c_spreaders': 'Clamp the six tubes in the hub, 60° apart, with S1 and S6 to the front.',
 'plan.s2_c_tips': 'Tie the tip cords (each continues its wire to its mark on the spreader) and make the wire ends.',
 'plan.s2_c_wires': 'Fit the band wires from the lowest frequency to the highest, through the guides.',
 'plan.s2_sub': 'The nine steps in the order in which they are best done, each with the sheet that gives its '
                'dimensions. Follow the numbers: every step leaves the work ready for the next.',
 'plan.s2_t_cords': 'Support cords',
 'plan.s2_t_feed': 'Feed bus and choke',
 'plan.s2_t_frame': 'Square the frame',
 'plan.s2_t_hub': 'Hub and post',
 'plan.s2_t_marks': 'Mark the spreaders',
 'plan.s2_t_raise': 'Raise, check, trim',
 'plan.s2_t_spreaders': 'Fit the spreaders',
 'plan.s2_t_tips': 'Tip cords and ends',
 'plan.s2_t_wires': 'Wires, longest first',
 'plan.s2_title': 'Build sequence',
 'plan.s3_c_front': 'Front',
 'plan.s3_c_rear': 'Rear',
 'plan.s3_c_side': 'Side',
 'plan.s3_first': 'first wire mark at %s',
 'plan.s3_h1': 'Fix the hub plate on the post at the height shown on sheet 4.',
 'plan.s3_h2': 'Clamp every tube with two U-bolts inside its %s mm clamp length, with the inner end towards '
               'the post.',
 'plan.s3_h3': 'Set the tubes at 60° from one another with S1 and S6 pointing to the front of the antenna.',
 'plan.s3_h4': 'If your hub holds the tubes differently, keep the horizontal radii of sheet 5 as the '
               'reference and the 60° layout.',
 'plan.s3_h_chart': 'Chart (sheet 5)',
 'plan.s3_h_len': 'Tube (mm)',
 'plan.s3_h_pts': 'Wire points on the tube',
 'plan.s3_how': 'How to mount the hub',
 'plan.s3_inner': 'inner end (mark 0)',
 'plan.s3_parts': 'Hub hardware',
 'plan.s3_plan': 'Layout of the six seats, seen from above',
 'plan.s3_plan_note': 'Dotted circle: the spreader roots, %s mm from the post axis. The six tubes are 60° '
                      'apart; azimuths are measured from the front.',
 'plan.s3_r_front': 'B: apex of the driven element',
 'plan.s3_r_rear': 'E: knee of the reflector',
 'plan.s3_r_side': 'A: tip of the driven element; D: tip of the reflector',
 'plan.s3_roles': 'Which marks go on which spreader',
 'plan.s3_root': 'spreader root',
 'plan.s3_seat': 'Seat of one spreader tube (true scale along the tube)',
 'plan.s3_seat_note': 'The tube lies in the hub clamp from its inner end up to the spreader root. The post '
                      'axis falls %s mm from the inner end, the clamp is %s mm long and the root is %s mm '
                      'further along the tube than the axis. The thickness of the tube drawn is generic: use '
                      'your own tube.',
 'plan.s3_sub': 'How each spreader tube sits in the hub: clamp length, position of the post axis and of the '
                'spreader root, and the angular layout of the six seats seen from above.',
 'plan.s3_title': 'Hub plate and spreader seats',
 'plan.s3_ubolts': 'U-bolts inside the clamp',
 'plan.s4_b1': 'Fix the hub plate on the post at the height shown and mount one terminal pair per band at '
               'the heights of the table.',
 'plan.s4_b2': 'Keep the two terminals of each pair on either side of the post, %s mm apart (feed gap).',
 'plan.s4_b3': 'Join the terminals of consecutive levels with the jumpers, one on each side, so that every '
               'band is fed in parallel.',
 'plan.s4_b4': 'Connect the coax centre conductor and shield at the lowest level, one to each side.',
 'plan.s4_b5': 'Wind the common-mode choke in the coax right under the post: %s.',
 'plan.s4_build': 'How to build it',
 'plan.s4_cap': 'cord eyes',
 'plan.s4_choke': '1:1 choke (coax coil)',
 'plan.s4_coax': 'to the transceiver',
 'plan.s4_front': 'Front elevation of the post',
 'plan.s4_h_jump': 'jumper: length → cut',
 'plan.s4_h_z': 'z (mm)',
 'plan.s4_h_zb': 'from post bottom',
 'plan.s4_hubplate': 'hub plate\n(z = 0)',
 'plan.s4_levels': 'Feed levels and bus jumpers',
 'plan.s4_levels_note': 'Cut = length x %.3f (wire velocity factor) + 2 x %s mm for the terminals.',
 'plan.s4_plan': 'Feed terminals, seen from above',
 'plan.s4_plan_note': 'Enlarged and not to scale. Each driven half leaves its terminal towards the nearest '
                      'front spreader; the two terminals are separated by the feed gap.',
 'plan.s4_ruler': 'height above the hub plate',
 'plan.s4_sub': 'Front elevation of the post with one feed terminal pair per band at the height of that '
                "band's feed point. The terminals are joined by short jumpers that make a vertical bus, and "
                'the coax is connected at the lowest level. Heights are measured up from the hub plate.',
 'plan.s4_title': 'Centre post and feed bus',
 'plan.s5_axis': 'post axis',
 'plan.s5_clamp': 'in the hub clamp',
 'plan.s5_cord': 'cord',
 'plan.s5_cordnote': 'Support cord tie on every spreader: mark %s mm, at a radius of %s mm. The perimeter '
                     'cord is tied at the tip of each spreader.',
 'plan.s5_free': 'free end',
 'plan.s5_front': 'Front spreaders S1 and S6: apex of the driven element',
 'plan.s5_g_front': 'Front S1, S6',
 'plan.s5_g_rear': 'Rear S3, S4',
 'plan.s5_g_side_d': 'Side S2, S5: driven tip',
 'plan.s5_g_side_r': 'Side S2, S5: reflector tip',
 'plan.s5_h_mark': 'mark',
 'plan.s5_h_off': 'stand-off',
 'plan.s5_h_rad': 'radius',
 'plan.s5_how': 'How to read the chart',
 'plan.s5_len': 'tube %s',
 'plan.s5_n1': 'mark: distance along the tube from its inner end to the centre of the wire guide.',
 'plan.s5_n2': 'radius: horizontal distance from the post axis to that same point on the assembled antenna; '
               'use it as a cross-check when you lay out the frame (sheet 7).',
 'plan.s5_n3': 'stand-off: height of the wire above (+) or below (-) the tube at that point; use a guide or '
               'spacer of that height.',
 'plan.s5_n4': 'The post axis falls at mark %s mm (clamp length %s mm minus the %s mm between the post axis '
               'and the spreader root). If your hub holds the tubes differently, use the radius columns as '
               'the reference: they do not depend on the hub.',
 'plan.s5_rear': 'Rear spreaders S3 and S4: knees of the reflector',
 'plan.s5_side': 'Side spreaders S2 and S5: tips of the driven element (D) and the reflector (R)',
 'plan.s5_sub': 'Mark every spreader tube with the positions below before assembling anything. All distances '
                'are measured along the tube from its INNER end (the one that sits in the hub clamp). The '
                'same chart serves the spreaders of the same type on both sides of the antenna.',
 'plan.s5_table': 'Marks, check radii and stand-offs (mm)',
 'plan.s5_title': 'Spreader marking chart',
 'plan.s6_bow': 'Bow profile to check on the assembled spreader',
 'plan.s6_bow_note': 'Height = %s x radius squared (radius and height in metres). With the cords tied, '
                     'measure the height of the tube above the hub plane at these radii.',
 'plan.s6_c_perim': 'Perimeter cord',
 'plan.s6_c_support': 'Support cord',
 'plan.s6_c_total': 'Total',
 'plan.s6_cords': 'Cord cut lengths',
 'plan.s6_cut_note': 'Support cord: straight length %s mm plus %s mm for the knots. Perimeter cord: hexagon '
                     'side %s mm plus %s mm for the knots.',
 'plan.s6_eye': 'cord eye',
 'plan.s6_f1': 'Tie each support cord to an eye at the top of the post with a bowline or a round turn and '
               'two half hitches.',
 'plan.s6_f2': 'Tie the other end to the spreader at mark %s mm (the "cord" mark on sheet 5).',
 'plan.s6_f3': 'Adjust until every spreader tip is %s mm above the hub plane and the six tips are level.',
 'plan.s6_f4': 'Then tie the perimeter cord from tip to tip all round; it keeps the frame hexagonal.',
 'plan.s6_fit': 'How to fit the cords',
 'plan.s6_h_cut': 'cut (mm)',
 'plan.s6_h_m': 'mark (mm)',
 'plan.s6_h_part': 'Cord',
 'plan.s6_h_qty': 'Qty',
 'plan.s6_h_r': 'radius (mm)',
 'plan.s6_h_z': 'height (mm)',
 'plan.s6_plane': 'hub plane',
 'plan.s6_spreader': 'bowed spreader',
 'plan.s6_sub': 'Side elevation of one spreader with its support cord, the bow profile that the tube must '
                'take and the cut lengths of the support and perimeter cords. The six spreaders are '
                'identical.',
 'plan.s6_tie': 'cord tie',
 'plan.s6_tip': 'tip: perimeter cord',
 'plan.s6_title': 'Support cords and spreader bow',
 'plan.s6_view': 'Side elevation (spreader S2 or S5 in the plane of the drawing)',
 'plan.s6_view_note': 'The support cord runs from the eye at the top of the post to the spreader at %s %% of '
                      'the tip radius. Dimensions: horizontal distances are measured from the post axis, '
                      'heights from the hub plane.',
 'plan.s7_checks': 'Squaring checks (tip to tip, mm)',
 'plan.s7_ck_long': 'Long diagonal',
 'plan.s7_ck_note': 'The six sides must be equal and so must the three long diagonals: equal pairs matter '
                    'more than the absolute value. Measure the tips in the horizontal plane.',
 'plan.s7_ck_perim': 'Perimeter cord (cut)',
 'plan.s7_ck_short': 'Short diagonal',
 'plan.s7_ck_side': 'Side of the hexagon',
 'plan.s7_ck_tip': 'Tip height above hub plane',
 'plan.s7_h1': 'Assemble the frame on the ground with the post lying flat or held upright, and set the six '
               'spreaders 60° apart.',
 'plan.s7_h2': 'Measure the six sides and the three long diagonals; shift the tips until the equal pairs '
               'agree.',
 'plan.s7_h3': 'Tie the perimeter cords at that position, then check the tip heights of sheet 6.',
 'plan.s7_h_az': 'azimuth',
 'plan.s7_h_check': 'Check',
 'plan.s7_h_fx': 'front',
 'plan.s7_h_hz': 'height',
 'plan.s7_h_len': 'mm',
 'plan.s7_h_ly': 'left',
 'plan.s7_h_pairs': 'Spreaders',
 'plan.s7_h_sp': 'Spreader',
 'plan.s7_how': 'How to square the frame',
 'plan.s7_leg_cord': 'support cord tie',
 'plan.s7_leg_ring': 'dotted circles: radius of the cord ties and of the tips',
 'plan.s7_sub': 'Plan view of the frame with the six spreaders, the tie points of the support cords and the '
                'perimeter cords, and the distances to measure on the assembled frame to be sure it is a '
                'regular hexagon.',
 'plan.s7_tips': 'Tip positions from the post axis (mm)',
 'plan.s7_tips_note': 'Front is +X (up the page in the plan view) and left is +Y. Use these coordinates to '
                      'lay the frame out on the ground with the post at the origin.',
 'plan.s7_title': 'Frame layout and squaring checks',
 'plan.s7_view': 'Plan view of the frame',
 'plan.s8_all': 'Cut list of the wire of the whole antenna (mm; total in metres)',
 'plan.s8_all_note': 'Total wire to cut %.1f m; buy %d %% more to allow for waste (see the purchase list of '
                     'the report).',
 'plan.s8_c_driven': 'Driven half (x2)',
 'plan.s8_c_jump': 'Bus jumper up (x2)',
 'plan.s8_c_refl': 'Reflector (x1)',
 'plan.s8_c_spacer': 'Driven tip cord (x2)',
 'plan.s8_c_total': 'Wire (m)',
 'plan.s8_end': 'Wire end (not to scale)',
 'plan.s8_end_note': 'Every wire end goes %s mm beyond its point of the plan and is folded back round the '
                     'terminal or guide; the cut lengths already include it (model length x %.3f + 2 ends).',
 'plan.s8_h_cut': 'cut',
 'plan.s8_h_kn': 'knots',
 'plan.s8_h_l': 'straight length',
 'plan.s8_notes': 'Notes on the dimensions',
 'plan.s8_sp_note': 'Cut = straight length + 60 mm of knots, in millimetres. The mark is the distance from the inner end of the tube to the tie, measured as if the spreader were straight (following the curve).',
 'plan.s8_spacer_l': 'tip cord',
 'plan.s8_spacers': 'Tip cords (four per band)',
 'plan.s8_stack': 'Stand-offs of the wires at the front apex (true height scale)',
 'plan.s8_stack_note': 'Height of the wire of each band above (+) or below (-) the tube at point B. The '
                       'other points are in the marking chart of sheet 5. Use guides or spacers that hold '
                       'every wire at its height.',
 'plan.s8_sub': 'Close-ups of the tip cords, the stand-offs and the wire ends, with the cut list of every wire and cord of the antenna in one table.',
 'plan.s8_tail': 'folded back and tied',
 'plan.s8_tip': 'Tip of a side spreader (plan, not to scale)',
 'plan.s8_tip_note': 'Driven tip A and reflector tip D are each tied with their own cord, which follows the same straight line as the last leg of the wire up to the spreader (it is not perpendicular to the tube). At every tie point the mark in mm is given from the inner end of the tube, measured as if it were straight (following the curve).',
 'plan.s8_title': 'Details and complete cut list',
 'plan.s8_to_leg': 'to the next point',
 'plan.s8_tube': 'tube axis',
 'plan.s8_vertex': 'point of the plan',
 'plan.sb_cut': 'Cut list',
 'plan.sb_cut_note': 'Cut = model length x %.3f + 2 x %s mm. The model length is the sum of the legs drawn on the plan; the cut of each tip cord is its straight length plus 60 mm of knots.',
 'plan.sb_h_cutl': 'cut (mm)',
 'plan.sb_h_nec': 'model (mm)',
 'plan.sb_h_pt': 'Point',
 'plan.sb_h_sp': 'Spreader',
 'plan.sb_h_wire': 'Wire',
 'plan.sb_how': 'How to fit this band',
 'plan.sb_leg_d': 'driven element (two halves)',
 'plan.sb_leg_r': 'reflector',
 'plan.sb_leg_s': 'tip cord',
 'plan.sb_n1': 'Fit the bands from the lowest frequency to the highest: this is band %d of %d.',
 'plan.sb_n2': 'S2 and S5 carry the tips A and D, S1 and S6 the apexes B, S3 and S4 the reflector knees E; '
               'the wire passes through a guide at every point.',
 'plan.sb_n3': 'Cut to the list and keep the wire long: the final trim is typically 1-2 %% of a driven half '
               '(%s to %s mm). Trim both halves equally with an antenna analyser.',
 'plan.sb_n4': 'Tie the tip cords last: each one follows the line of its wire to the spreader and is tied at the mark shown on the plan.',
 'plan.sb_points': 'Points on the spreaders',
 'plan.sb_points_note': "Marks as on sheet 5 (along the tube, from its inner end, measured as if it were straight following the curve); radius is the horizontal distance from the post axis. C and C' are the feed terminals, z is their height above the hub plate; F exists on a W reflector only. Rows A* and D* are the ties of the tip cords.",
 'plan.sb_post': 'post',
 'plan.sb_sub': 'Design range %.3f-%.3f MHz. Band %d of %d in the order of installation (longest wires '
                'first). Plan view with the length of every leg, the position of each point on the spreaders '
                'and the cut lengths.',
 'plan.sb_title': 'Wire plan: %s band',
 'plan.sb_view': 'Plan view of the %s wires',
 'plan.sb_w_driven': 'Driven half (A-B-C)',
 'plan.sb_w_jump': 'Bus jumper to %s',
 'plan.sb_w_refl': "Reflector (D to D')",
 'plan.sb_w_spacer': 'Tip spacer cord',
 'plan.see_bands': 'cut lengths on the band sheets',
 'plan.see_details': 'cut lengths on the last sheet',
 'plan.tb_ref': 'Scale',
 'plan.tb_ref_value': 'true in each view (varies by sheet)',
 'plan.tb_sheet': 'Sheet',
 'plan.tb_title': 'Drawing',
 'plan.tb_units': 'Units',
 'plan.turn_r': 'turning radius',
 'plan.use_assembly': 'Overall view and parts key: check you have every part and see how they fit together.',
 'plan.use_band': 'Cut and fit the wires of this band: every leg, the points on the spreaders and the cut '
                  'lengths.',
 'plan.use_cords': 'Cut the support cords and check the bow of the spreaders.',
 'plan.use_details': 'Close-ups of the tip cords, stand-offs and wire ends, with the cut list of the whole antenna.',
 'plan.use_frame': 'Lay out the hexagon on the ground and square it with the measurements given.',
 'plan.use_hub': 'Prepare the hub plate and the six spreader seats before anything else.',
 'plan.use_marks': 'Mark every spreader tube: print this sheet and keep it on the bench.',
 'plan.use_post': 'Cut the centre post, fit the feed terminals, wire the feed bus and wind the choke.',
 'plan.use_sequence': 'Order of assembly in nine small drawings; keep it at hand while you build.',
 'plt.elev': 'elev.',
 'plt.front': 'front',
 'plt.in_segment': 'VSWR in segment min/max:',
 'plt.post': 'Post',
 'plt.side_sub': 'Bowed spreaders (z = %.2f·r²), band wires and centre post; total post height %.2f m',
 'plt.side_title': 'Side view',
 'plt.vswr': 'VSWR',
 'rep.10_notas_de_ajuste_y_referencias': '10. Tuning notes and references',
 'rep.1_rendimiento_simulado_por_banda': '1. Simulated performance per band',
 'rep.2_dimensiones_completas_del_elemento_radia': '2. Complete radiating-element dimensions',
 'rep.3_lista_de_corte_del_alambre_y_cuerdas_de_': '3. Wire and tip-cord cut list',
 'rep.4_marcas_sobre_los_spreaders': '4. Marks along the spreaders',
 'rep.5_elementos_de_soporte_y_compra': '5. Supporting elements and purchasing',
 'rep.6_construction_drawings': '6. Construction drawings (dimensions in millimetres)',
 'rep.7_impedancia_y_diagramas_de_radiacion': '7. Impedance and radiation patterns',
 'rep.8_busqueda_de_dimensiones_frente_de_pareto': '8. Dimension search (Pareto front)',
 'rep.9_verificacion_de_convergencia_de_la_segme': '9. Segmentation convergence check',
 'rep.alambre_total_cortes': 'Total wire (cuts)',
 'rep.alambre_total_de_corte_1f_m_marque_el_cent': 'Total cut wire: <b>%.1f m</b>. Mark the reflector centre '
                                                   'and every apex point with tape before assembly; tension '
                                                   'the elements until they are straight between attachment '
                                                   'points.',
 'rep.alimentacion': 'feed point',
 'rep.altura_m': 'Height (m)',
 'rep.alturas_de_los_puntos_de_alimentacion_sobr': 'Feed-point heights above the hub plate',
 'rep.antena_hexbeam_multibanda': 'Multiband Hexbeam antenna',
 'rep.azimut': 'azimuth',
 'rep.band_heading': '%s  -  %.3f to %.3f MHz',
 'rep.bandas': 'Bands',
 'rep.bounds': 'Parameters on a search bound',
 'rep.bw_vswr_lt_2_mhz': 'BW VSWR&lt;2 in segment (MHz)',
 'rep.cada_punto_es_una_geometria_simulada_con_n': 'Each dot is a geometry simulated with nec2c. Red circles '
                                                   'are non-dominated candidates (lower mean VSWR, higher '
                                                   'F/B and higher gain); the star is the final design.',
 'rep.centro_poste': 'post centre',
 'rep.conv_warn': 'WARNING: at least one band is not converged with the segmentation, so its impedance and '
                  'resonance depend on the mesh. Raise the final mesh scale (for example to 3) and optimise '
                  'again (the current dimensions are the starting point), or confirm with a second solver, and trim the '
                  'antenna on site.',
 'rep.cuerda_separadora_de_puntas': 'Tip spacer cord ',
 'rep.desde_la_base_del_poste_m': 'From the post bottom (m)',
 'rep.desperdicio': 'Waste',
 'rep.detalle': 'Detail',
 'rep.diseno_final': 'final design',
 'rep.distancias_medidas_a_lo_largo_del_spreader': 'Distances along the spreader from its INNER end (the one '
                                                   "inside the hub clamp). 'Standoff' is the height "
                                                   'difference between the wire and the bowed spreader at '
                                                   'the attachment point: positive = the wire runs above the '
                                                   'spreader, negative = below (use a short cord or a spacer '
                                                   'of that length).',
 'rep.el_plano_de_tierra_la_altura_y_los_objetos': 'Ground, height and nearby objects move the resonance; '
                                                   'the simulation uses the environment given in the '
                                                   'overview section.',
 'rep.el_vswr_se_calcula_respecto_de_0f_ohm_dire': 'VSWR is referenced to %.0f ohm directly at the common '
                                                   'feed point (all driven elements wired in parallel on the '
                                                   'centre post). Gain, take-off angle and F/B are given at '
                                                   'the segment centre; the peak is interpolated between '
                                                   'pattern samples. F/B is the mean, over the elevations '
                                                   'within 10 degrees of the take-off angle, of the main '
                                                   'lobe of each elevation cut versus the opposite '
                                                   'direction; worst F/R is the worst case within +-60 '
                                                   'degrees of the rear at any elevation.',
 'rep.elev': 'TOA (°)',
 'rep.elevacion': 'elevation',
 'rep.engine_text': 'nec2c (NEC-2, method of moments), %.0f seg/lambda x %.1f, %d simulations',
 'rep.entorno_simulado': 'Simulated environment',
 'rep.espacio_libre': 'free space',
 'rep.estado': 'Status',
 'rep.excitado': 'Driven ',
 'rep.excitado_total_por_mitad': 'Driven: total per half',
 'rep.f_r_peor_db': 'worst F/R (dB)',
 'rep.frente': 'front',
 'rep.frente_de_pareto': 'Pareto front',
 'rep.gan_dbi': 'Gain (dBi)',
 'rep.h_dv': 'dVSWR',
 'rep.h_dz': 'dZ %',
 'rep.h_swr_minmax': 'VSWR min/max',
 'rep.h_vswr': 'VSWR',
 'rep.herrajes_y_varios': 'Hardware and miscellany',
 'rep.informe_de_diseno_simulacion_y_construccio': 'Design, simulation and construction report',
 'rep.la_otra_mitad_del_excitado_s5_s6_es_la_ima': 'The other driven half (S5/S6) is the mirror image: same '
                                                   'values with the sign of Y reversed. The feed point is at '
                                                   'Y = +-%.0f mm from the post axis.',
 'rep.largo_de_cada_spreader': 'Spreader length',
 'rep.largo_de_corte_m': 'Cut length (m)',
 'rep.largo_de_corte_mm': 'Cut length (mm)',
 'rep.largo_mm': 'Length (mm)',
 'rep.largo_nec_m': 'NEC (m)',
 'rep.largo_nec_m_2': 'NEC length (m)',
 'rep.las_bandas_cercanas_12_m_y_10_m_17_m_y_15_': 'Neighbouring bands (12 m and 10 m, 17 m and 15 m) '
                                                   'interact: tune the lowest (outermost) band first, then '
                                                   'the higher ones.',
 'rep.limits': 'Not modelled: the feed line, any balun or choke, the dielectric of spreaders and cords, and '
               'nearby objects. The simulated wires are the electrical lengths: cut length = NEC length x '
               'insulation factor + 2 x end allowance, where the allowances are wrapped round terminals and '
               'are electrically inactive.',
 'rep.material': 'Material',
 'rep.material_fmt': '%s, %.1f mm, sigma %.2e S/m, insulation factor %.3f',
 'rep.mida_con_un_analizador_de_antena_en_el_con': 'Measure with an antenna analyser at the installed choke '
                                                   'connector and at operating height; trim or lengthen all '
                                                   'elements of one band by the same proportion.',
 'rep.motor': 'Engine',
 'rep.pagina': 'Page',
 'rep.plan_de_compra_largos_comerciales_configur': 'Purchase plan (configured commercial lengths)',
 'rep.plan_de_cortes': 'Cutting plan',
 'rep.plans_conv1': 'Units are millimetres unless a sheet says otherwise; the total wire is given in metres.',
 'rep.plans_conv2': 'Mark: distance along the spreader tube from its INNER end, the one inside the hub '
                    'clamp. Radius: horizontal distance from the post axis to the same point on the '
                    'assembled antenna, to cross-check the frame.',
 'rep.plans_conv3': 'Stand-off: height of the wire above (+) or below (-) the axis of the bowed tube at its '
                    'attachment point.',
 'rep.plans_conv4': 'Colours: each band keeps its colour on every sheet. Continuous lines are driven '
                    'elements, dashed lines are reflectors and brown lines are cords.',
 'rep.plans_conv5': 'Points: A tip of the driven element, B its apex, C feed terminals at the post, D tip of '
                    'the reflector, E knee of the reflector, F centre of a W reflector; the letters with a '
                    'prime belong to the mirror half.',
 'rep.plans_conv6': 'Read the numbers, do not measure the paper: the sheets are scaled to the page and the '
                    "views marked 'not to scale' are schematic. Real antennas need a final trim of about 1-2 "
                    '% with an antenna analyser.',
 'rep.plans_conv_title': 'Conventions of the drawings',
 'rep.plans_h_drawing': 'Drawing',
 'rep.plans_h_sheet': 'Sheet',
 'rep.plans_h_use': 'What it is for',
 'rep.plans_intro': 'The %d sheets that follow are the construction plans of this antenna. Every dimension '
                    'is calculated from the design of this report (the same model that was simulated), so '
                    'the sheets can be printed on A4 and used at the workbench. Work in the order of the '
                    'index: hub, post and frame first, then the wires band by band, and finish with the cut '
                    'list.',
 'rep.plans_layout': 'The sheets follow the layout of published hexbeam plans and kit manuals (overall view, '
                     'parts key, hub detail, wire plan per band and cut list), so they can be compared with '
                     "them: G3TXQ's Broadband Hexbeam, and the assembly manuals of commercial hexbeam kits.",
 'rep.punta_a_punta_3f_0_06_de_nudos': 'tip to tip %.3f + 0.06 knots',
 'rep.punta_a_punta_3f_m_nudos': 'tip to tip %.3f m + knots',
 'rep.punta_s2': 'tip (S2)',
 'rep.punta_s5': 'tip (S5)',
 'rep.punto': 'Point',
 'rep.radio_de_giro': 'Turn radius',
 'rep.reflector_2': 'Reflector',
 'rep.reflector_3': 'Reflector ',
 'rep.reflector_total': 'Reflector: total',
 'rep.refs': "Refs: G3TXQ, 'Broadband Hexbeam' (AntennaX, 2007); N1HXA, Hexbeam (Communications Quarterly, "
             '1996); W1GQL hexbeam notes; DL7IO reflected-W beam; NEC-2 (Burke and Poggio, LLNL).',
 'rep.revisar': 'CHECK',
 'rep.rodilla_s3': 'knee (S3)',
 'rep.rodilla_s4': 'knee (S4)',
 'rep.roe_medio': 'mean VSWR',
 'rep.s1_s6_30_vertice_excitado': 'S1/S6 (+-30°): driven apex',
 'rep.s2_s5_90_punta_excitado': 'S2/S5 (+-90°): driven tip',
 'rep.s2_s5_punta_reflector': 'S2/S5: reflector tip',
 'rep.s3_s4_150_rodilla_reflector': 'S3/S4 (+-150°): reflector knee',
 'rep.segmento_mhz': 'Segment (MHz)',
 'rep.separacion_de_puntas_excitado_reflector_3f': '<b>Tip spacing</b> (driven - reflector): %.3f m '
                                                   '&nbsp;|&nbsp; <b>Radii</b>: driven apex %.3f m, '
                                                   'reflector knee %.3f m, tip %.3f m &nbsp;|&nbsp; <b>Stack '
                                                   'offset</b> %.3f m.',
 'rep.sistema_de_coordenadas_m_origen_en_el_eje_': 'Coordinates (m): origin at the post axis, +X to the '
                                                   'front (main lobe), +Y to the left looking to the front, '
                                                   'Z up from the hub plate. Spreaders point to +30, +90, '
                                                   '+150, -150, -90 and -30 degrees (S1 to S6). Z is the '
                                                   'height of each vertex (spreader bow plus the band stack '
                                                   "offset). Lengths: 'NEC' is the simulated electrical "
                                                   "length; 'cut' includes the end allowance (%.0f mm per "
                                                   'end) and the insulation factor (%.3f).',
 'rep.soporte_cm': 'Standoff (cm)',
 'rep.tierra_s_eps_0f_sigma_4f_s_m_hub_a_1f_m': '%s ground (eps %.0f, sigma %.4f S/m), hub at %.1f m',
 'rep.tramo': 'Leg',
 'rep.u_banda_ancha': 'U (broadband)',
 'rep.un_cambio_pequeno_al_aumentar_los_segmento': 'The whole structure is re-simulated at 1.5 and 2 times '
                                                   'the final segmentation scale, whose results are the ones '
                                                   'reported above; the segments of the feed zone shrink '
                                                   'too. A band passes when the centre impedance changes by '
                                                   'less than 10 % (relative to the larger of |Z| and the '
                                                   'reference impedance) and the VSWR at the band edges and '
                                                   'centre by less than 0.2. A band that does not pass has a '
                                                   'mesh-dependent resonance: confirm it on site.',
 'rep.un_choke_de_modo_comun_1_1_en_el_punto_de_': 'A 1:1 common-mode choke at the feed point is essential.',
 'rep.vertice_s1': 'apex (S1)',
 'rep.vista_superior_linea_continua_excitado_tra': 'Top view (solid: driven element, dashed: reflector)',
 'rep.w_clasica': 'W (classic)',
 'rep.z_basis': 'Z (reported mesh)',
 'rep.z_seg2': 'Z (finest mesh)',
 'txt.bound_item': '  %-4s %s (%s)',
 'txt.bounds': 'Parameters on a search bound (the optimum may lie beyond):',
 'txt.check': 'CHECK',
 'txt.conv': 'Convergence %-4s dZ=%5.1f %%  dVSWR=%.2f  VSWR %.2f -> %.2f  %s',
 'txt.conv_warn': 'WARNING: at least one band is not converged with the segmentation, so its impedance and '
                  'resonance depend on the mesh. Raise the final mesh scale (for example to 3) and optimise '
                  'again (the current dimensions are the starting point), or confirm with a second solver, and trim the '
                  'antenna on site.',
 'txt.cutlist': 'CUT LIST (metres)',
 'txt.env_free': 'Environment: free space',
 'txt.env_real': 'Environment: real ground (%s: eps=%.0f, sigma=%.4f), hub height %.1f m',
 'txt.geom': 'Geometry: %s, minimum band spacing %.0f mm, feed gap %.0f mm, feed-zone segment %.0f mm',
 'txt.stack': 'Band spacing after optimisation (mm, to the next higher band): %s',
 'txt.h_band': 'Band',
 'txt.h_bw2': 'BW<2',
 'txt.h_cut': 'Cut',
 'txt.h_element': 'Element',
 'txt.h_gain': 'Gain',
 'txt.h_qty': 'Qty',
 'txt.h_segment': 'Segment MHz',
 'txt.h_swrmax': 'VSWRmax',
 'txt.h_swrmin': 'VSWRmin',
 'txt.h_toa': 'TOA',
 'txt.h_zc': 'Z centre',
 'txt.hardware': 'HARDWARE',
 'txt.notes': 'NOTES',
 'txt.purchase': 'PURCHASE PLAN',
 'txt.shape': 'Reflector shape: %s   bow c=%.3f   turn radius %.2f m',
 'txt.supports': 'SUPPORT ELEMENTS',
 'txt.title': 'HEXBEAM STUDIO - design report  (%s)',
 'txt.waste': 'waste',
 'txt.wire': 'Wire: %.2f mm, %s (sigma %.2e S/m, insulation factor %.3f)',
 'ui.abrir_carpeta': 'Open folder',
 'ui.alambre_del_elemento': 'Element wire',
 'ui.altura_del_plato_sobre_el_suelo_m': 'Hub height above ground (m)',
 'ui.arco_del_spreader_c_z_cr2': 'Spreader bow c (z = c·r²)',
 'ui.dims_kept': 'The optimised dimensions were kept, but their final evaluation failed. Simulate the current geometry to see their results.',
 'ui.fast_ground': 'Faster ground model in the optimiser search (stage B)',
 'ui.aun_no_hay_datos_para_este_grafico': 'No data for this plot yet.',
 'ui.band': 'Band',
 'ui.banda': 'Band',
 'ui.banda_no_valida': 'Invalid band.',
 'ui.banda_propia_nombre_mhz': 'Custom band (name, MHz):',
 'ui.bandas_a_cubrir': 'Bands to cover',
 'ui.calcular_dimensiones_iniciales': 'Compute starting dimensions',
 'ui.calculo_simulacion_nec2c_y_construccion': 'design, nec2c simulation and construction',
 'ui.calculo_terminado_d_simulaciones_0f_s': 'Finished: %d simulations, %.0f s.',
 'ui.calidad_de_la_busqueda': 'Search quality',
 'ui.cancelar': 'Cancel',
 'ui.cant': 'Qty',
 'ui.cargar_proyecto': 'Load project',
 'ui.construccion': 'Construction',
 'ui.conv_warn': 'Not converged with the segmentation: %s (see the convergence table)',
 'ui.corte_m': 'Cut (m)',
 'ui.cortes_detalle': 'Cuts / detail',
 'ui.cuerda_separadora_de_puntas': 'Tip spacer cord',
 'ui.desde_mhz': 'From MHz',
 'ui.desperdicio': 'Waste %',
 'ui.diametro_del_alambre_mm': 'Wire diameter (mm)',
 'ui.dimensiones': 'Dimensions',
 'ui.dimensiones_iniciales_calculadas_plantilla': 'Starting dimensions computed (scaled G3TXQ template).',
 'ui.diseno': 'Design',
 'ui.elemento': 'Element',
 'ui.elementos_de_soporte': 'Supporting elements',
 'ui.elev': 'TOA °',
 'ui.entorno': 'Environment',
 'ui.entorno_de_simulacion': 'Simulation environment',
 'ui.excitado_mitad_m': 'driven/half (m)',
 'ui.exportar': 'Export',
 'ui.f_b_objetivo_db': 'F/B target (dB)',
 'ui.feed_zone_h': 'Feed-zone segment length (m)',
 'ui.final_scale': 'Final mesh scale (1 = nominal)',
 'ui.forma_del_reflector': 'Reflector shape',
 'ui.gan_dbi': 'Gain dBi',
 'ui.generar_informe': 'Generate report',
 'ui.geometria': 'Geometry',
 'ui.graficos': 'Plots',
 'ui.guardar_proyecto': 'Save project',
 'ui.h_bw2': 'BW<2 (MHz)',
 'ui.h_swrmax': 'VSWR max',
 'ui.h_nueva': 'New',
 'ui.h_swrmin': 'VSWR min',
 'ui.hasta_mhz': 'To MHz',
 'ui.hay_un_valor_numerico_no_valido': 'There is an invalid numeric value.',
 'ui.idioma': 'Language',
 'ui.impedancia_de_referencia_ohm': 'Reference impedance (ohm)',
 'ui.informe_final_pdf_lista_de_corte_deck_nec_': 'Final report (PDF), cut list, NEC deck and project',
 'ui.informe_generado': 'Report generated.',
 'ui.item': 'Item',
 'ui.largo_comercial': 'Commercial length',
 'ui.largo_m': 'Length (m)',
 'ui.largos_comerciales_disponibles_m_separados': 'Available commercial lengths (m, comma separated)',
 'ui.lista_de_corte_m': 'Cut list (m)',
 'ui.listo': 'Ready.',
 'ui.los_segmentos_por_defecto_son_el_area_de_i': 'Default segments are the area of interest of each band.',
 'ui.los_spreaders_son_tubos_que_se_cortan_a_me': 'Spreaders are tubes that can be cut to size',
 'ui.material_y_estructura': 'Material and structure',
 'ui.mitad_excitada': 'Driven half',
 'ui.motor_nec2c': 'nec2c engine',
 'ui.no_se_encontro_nec2c_instalelo_apt_install': 'nec2c not found. Install it (apt install nec2c) or give '
                                                  'its path.',
 'ui.nucleos_de_cpu_0_auto': 'CPU workers (0 = auto)',
 'ui.objetivos_de_optimizacion': 'Optimisation targets',
 'ui.observaciones': 'Notes',
 'ui.optimizando_calidad_s_puede_tardar_varios_': 'Optimising (quality %s). This can take several minutes...',
 'ui.optimizar_dimensiones': 'Optimise dimensions',
 'ui.paso_de_apilado_entre_bandas_m': 'Minimum band spacing / stack pitch (m)',
 'ui.stack_max': 'Maximum band spacing the optimiser may use (m)',
 'ui.peso': 'Weight',
 'ui.plan_de_compra': 'Purchase plan',
 'ui.plans_busy': 'Drawing the construction sheets...',
 'ui.plans_hint': 'Construction sheets calculated from the current design; they need no simulation. They go '
                  'into the PDF report and are exported as hexbeam_plan_NN.png.',
 'ui.poste_central': 'Centre post',
 'ui.primero_simule_u_optimice': 'Simulate or optimise first.',
 'ui.stale_results': 'The inputs changed after the last simulation, so the results no longer belong to them. Simulate or optimise again before exporting.',
 'ui.proyecto_no_valido': 'The project file could not be loaded.',
 'ui.punta_m': 'tip (m)',
 'ui.radio_max_de_la_banda_mas_baja_m_0_auto': 'Max radius, lowest band (m, 0 = auto)',
 'ui.reflector_m': 'reflector (m)',
 'ui.roe_objetivo': 'Target VSWR',
 'ui.rollos_de_alambre': 'Wire rolls',
 'ui.rollos_de_cuerda': 'Cord rolls',
 'ui.scale': 'Scale',
 'ui.seleccione_al_menos_una_banda': 'Select at least one band.',
 'ui.sep_puntas_m': 'tip gap (m)',
 'ui.separacion_de_alimentacion_m': 'Feed gap (m)',
 'ui.separacion_minima_entre_planos_m': 'Min. plane spacing, flat mode (m)',
 'ui.simulacion_terminada_en_0f_s': 'Simulation finished in %.0f s.',
 'ui.simulando_la_geometria_actual': 'Simulating the current geometry...',
 'ui.simular_geometria_actual': 'Simulate current geometry',
 'ui.simular_optimizar': 'Simulate / Optimise',
 'ui.spreaders': 'Spreaders',
 'ui.tab_3d': '3D',
 'ui.terminado': 'Finished.',
 'ui.tipo_de_suelo': 'Ground class',
 'ui.tolerancia_de_punta_por_extremo_m': 'End allowance per wire end (m)',
 'ui.tramos_m': 'Legs (m)',
 'ui.usar': 'Use',
 'ui.view3d_hint': 'Left drag: rotate. Middle drag: move. Right drag or wheel: zoom.',
 'ui.view3d_antenna': 'Antenna',
 'ui.view3d_pattern': 'Pattern',
 'ui.view3d_iso': 'Perspective',
 'ui.view3d_top': 'Top',
 'ui.view3d_front': 'Front',
 'ui.view3d_side': 'Side',
 'ui.view3d_reset': 'Reset view',
 'ui.view3d_no_antenna': 'Calculate the antenna to see it in 3D',
 'ui.z_centro_ohm': 'Z centre (ohm)',
 'val.band_range': 'Band %s: the upper edge must be greater than the lower one',
 'val.bow': 'The spreader bow cannot be negative',
 'val.feed_gap': 'The feed gap must be positive',
 'val.feed_h': 'The feed-zone segment length must be between 5 mm and 200 mm',
 'val.final_scale': 'The final segmentation scale must be between 1 and 6',
 'val.geom_mode': 'Unknown geometry mode',
 'val.hub': 'The hub must be at least 1 m above ground',
 'val.dup_band': 'Band names must be unique: %s',
 'val.jobs': 'The number of CPU cores cannot be negative',
 'val.nfreq': 'The number of frequencies must be at least 1',
 'val.swr': 'The target VSWR must be at least 1',
 'val.no_band': 'Select at least one band',
 'val.pitch': 'The minimum band spacing (stack pitch) must be at least 10 mm',
 'val.stack_max': 'The maximum band spacing must not be smaller than the minimum band spacing',
 'val.rmax': 'The maximum radius cannot be negative',
 'val.seg': 'At least 10 segments per wavelength are required',
 'val.sigma': 'The wire conductivity must be positive',
 'val.ins': 'The insulation velocity factor must be between 0.5 and 1',
 'val.ground': 'The ground permittivity must be at least 1 and its conductivity positive',
 'val.end_allow': 'The extra wire per end cannot be negative',
 'val.hub_offset': 'The hub offset (post axis to spreader root) cannot be negative',
 'val.pattern_step': 'The pattern step must divide 90 degrees evenly and be at least 1 degree',
 'val.weight': 'Band %s: the weight must be positive',
 'val.wire_dia': 'The wire diameter must be positive',
 'val.z0': 'The reference impedance must be positive',
 'ui.proyecto': 'Project',
 'proj.title': 'Project',
 'proj.current': 'Current project: %s',
 'proj.none_current': '(none)',
 'proj.first_run': 'Create a project to start. Every parameter, result and setting of the program is saved in it automatically.',
 'proj.root': 'Main directory',
 'proj.new': 'New project',
 'proj.switch': 'Change project',
 'proj.no_projects': 'There are no projects in this directory yet.',
 'proj.name_title': 'New project',
 'proj.name_prompt': 'Project name (letters, digits, _ and - only, no spaces). It is the name of its folder inside the main directory:',
 'proj.name_invalid': 'Use only the letters A-Z, the digits 0-9, the underscore (_) and the hyphen (-): no spaces, accents or other symbols.',
 'proj.name_exists': 'A project or folder with that name already exists.',
 'proj.create': 'Create',
 'proj.busy': 'Wait for the running calculation to finish (or cancel it) before changing the project.',
 'proj.load_error': 'The project could not be loaded:\n%s',
 'proj.create_error': 'The project could not be created:\n%s',
 'proj.save_error': 'The project could not be saved: %s',
 'proj.no_project': 'No project is open: nothing is being saved.',
 'proj.result_warn': 'The saved result could not be read and was left out:\n%s',
 'proj.root_invalid': 'The main directory is not valid:\n%s',
 'proj.loaded': 'Project %s loaded.'}

HELP = {'band_hi': 'Upper edge of the segment to optimise, in MHz. A wider segment forces the optimiser to seek '
            'more bandwidth at the cost of minimum VSWR at the centre; on 10 m (1 MHz) cover only the part '
            'you actually use.',
 'band_lo': 'Lower edge of the segment to optimise, in MHz. By default it is the area of interest of the '
            'band (for example CW/digital on 20 m). VSWR is evaluated at several frequencies between this '
            'value and the upper edge.',
 'band_name': 'Band name (informational). Presets include 20, 17, 15, 12, 10 and 6 m among others; custom '
              'bands can be added with the form below.',
 'band_use': 'Tick the bands the antenna must cover. Each active band adds one driven element and one '
             'reflector nested on the same six spreaders. More bands mean more interaction between elements '
             "and a slower optimisation; with 5 or more bands use quality 'normal' or 'thorough'. A band ticked "
             "after an optimisation gets its own starting dimensions and is optimised first; the bands already "
             "optimised keep theirs, and the whole antenna is optimised together at the end. Only 'Compute "
             "starting dimensions' resets them.",
 'band_w': 'Weight of the band in the objective function (default 1.0). A higher value makes the optimiser '
           'favour that band when trade-offs arise; 0.5 relaxes it, 2.0 favours it. It does not change the '
           'starting dimensions.',
 'bow': 'Coefficient c of the fibreglass spreader bow: height grows as z = c·r². Spreaders curve upward '
        'under the weight and support cords; 0.04 is typical. With 0 the spreaders are flat. In conformal '
        'mode the wires follow this curve.',
 'custom_band': "Add a custom band: name, lower and upper frequency in MHz, then press '+'. Useful for 60 m, "
                '30 m, 6 m or national amateur segments. The band is added to the list, sorted by frequency, '
                'and becomes active for the calculation.',
 'cuttable': 'Tick if the spreaders are tubes that can be cut to size (aluminium, rigid fibreglass). If not, '
             'they are assumed to be bought whole (telescopic poles) and not cut: the minimum sufficient '
             'commercial length is chosen and the excess is reported.',
 'endallow': 'Extra length per wire end, in metres, for fixing turns, terminals or knots. It is added twice '
             'to each cut length (one per end). The simulated electrical length does not change; only the '
             'cut list does.',
 'fb': 'Target front-to-back ratio in dB. The optimiser penalises designs below this value and slightly '
       'rewards those above it. A high target compromises VSWR and bandwidth; 12–15 dB is reasonable for a '
       'hexbeam.',
 'feedgap': 'Distance between the two feed terminals, in metres. The gap is two half-length wires that meet '
            'on the symmetry plane, with the source on the lowest band level; the other bands are joined to '
            'them by vertical bus wires. The '
            'impedance depends on it, so build the same gap that was simulated; typically 0.02–0.05 m.',
 'feedh': 'Segment length (m) of the feed zone: the source gap, the tapered wires next to it and the '
          'vertical feed bus. The taper segments double in length away from the feed. The value shrinks '
          'together with the global segmentation scale, so the convergence check refines the feed zone too. '
          'Smaller values give a more reliable impedance but slower runs; 0.03 m is a good compromise and '
          '0.015 m is useful for a final check. Allowed range 0.005-0.2 m.',
 'finalscale': 'Segmentation scale (1 = the nominal number of segments per wavelength of the project) used '
               'by the last optimisation polish, the final sweeps, the exported NEC deck and as the '
               'reference of the convergence check. Higher values are slower (the cost grows roughly with '
               'the cube of the number of segments) but the reported impedance depends less on the mesh. 2 '
               'is a good compromise; use 3 for a final confirmation of a design the convergence check '
               'flags. Allowed 1-6.',
 'gclass': 'Ground type under the antenna (permittivity and conductivity): from sea water to dry sandy soil. '
           "It affects gain, take-off angle and impedance and is only used with the 'real' environment. If "
           "unsure, 'Average' is a reasonable compromise.",
 'geom': 'Wire geometry. Conformal: every vertex follows its bowed spreader (z = c·r²) plus a fixed stack '
         'offset per band, which is how a real hexbeam is built and what the simulation models. Flat: each '
         'band lies in one horizontal plane (legacy model; the wires then need long standoffs to the '
         'spreaders).',
 'ground': "Simulation environment. 'free' = free space: fast and height-independent, good for exploring. "
           "'real' = ground with the chosen properties: slower but models real gain, take-off angle and "
           'impedance. The final stage is always tuned in the chosen environment.',
 'hub': 'Height of the central hub above ground, in metres. It sets the take-off angle and impedance in the '
        "'real' environment. For DX, 0.5–1 λ of the lowest band is desirable; on 20 m, 10 m is a good "
        'height.',
 'jobs': 'Number of parallel nec2c processes. 0 = automatic (all available cores). Reduce it if you need to '
         'use the computer while optimising; more cores shorten the optimisation time (candidates and long frequency sweeps run in parallel).',
 'lang': 'Language of the interface and generated reports. The texts live in separate files inside the i18n '
         'folder (lang_es.py, lang_en.py, lang_it.py); to add a language, copy one as lang_xx.py and translate the '
         'values.',
 'nec2c': 'Path of the nec2c executable. Leave empty to search the PATH. On Debian/Ubuntu install it with '
          "'apt install nec2c'; elsewhere build it from source. The '...' button opens a file picker.",
 'outdir': 'Folder where the PDF report, cut list (CSV), text report, best-antenna NEC deck, project JSON '
           'and images are saved. It is created if missing and existing files of the same name are '
           'overwritten.',
 'pitch': 'Conformal mode: vertical offset between the wires of consecutive bands, in metres (the highest '
          'band has offset 0). It is also the length of each section of the vertical feed bus that joins the '
          'driven elements. Real hexbeams keep the band wires a few centimetres apart; the minimum is 1 cm. '
          'The resonances move a lot with this value, so re-optimise after changing it. 0.03-0.05 m is '
          'typical.',
 'stackmax': 'Conformal mode: the optimiser tunes the vertical spacing between the wires of every pair of consecutive '
              'bands (together with the element lengths) between the minimum spacing above and this value, in metres. '
              'A larger spacing couples the bands less but needs longer feed-bus jumpers and taller wire stand-offs on '
              'the spreaders. 0.08-0.12 m is typical. Set it equal to the minimum to keep a fixed stack.',
 'quality': 'Search effort. fast: 32 global points per band, 1 joint pass and 1 final round (a few minutes '
            'for 5 bands). normal: 64 points, 2 passes and 2 final rounds. thorough: 120 points, 3 passes '
            "and 3 final rounds; may take tens of minutes. Use 'fast' for tests and 'normal' or 'thorough' "
            'for the final design.',
 'rmax': 'Maximum radius of the hexagon for the lowest band, in metres (centre to spreader tip). 0 = '
         'automatic (0.18 × λ of the lowest band). Reducing it makes the antenna smaller but degrades gain, '
         'F/B and bandwidth; the other bands scale in proportion.',
 'scale': 'Interface scale. Use 100 % on a normal monitor and 150–200 % on high-density (high-DPI) displays '
          'so that text, buttons and plots are legible. It is detected automatically at start; the chosen '
          'value is remembered for next time.',
 'shape': 'Reflector shape. U (broadband, G3TXQ style) gives better bandwidth and F/B ratio but needs a '
          'larger turning radius. W (classic) is more compact with less bandwidth and F/B. Choose W if the '
          'available turning radius is limited.',
 'stock_cord': 'Lengths of the cord rolls (Kevlar, dacron or polyester) on sale, in metres, comma separated. '
               'It is used for the post-to-spreader support cords, the perimeter between tips and the tip '
               'spacers; a 10 % spare is added.',
 'stock_post': 'Commercial lengths of the tube for the centre post, in metres, comma separated (for example '
               '1.5, 2, 3). The plan picks the shortest that covers the computed post length (part below the '
               'hub plus the top part for the support cords).',
 'stock_sp': 'Commercial lengths of the spreaders available on the market, in metres, comma separated (for '
             'example 4.5, 5, 6). The purchase plan picks the smallest that is long enough for each arm. '
             'Telescopic fibreglass poles are commonly sold at 4.5, 5, 6 and 7 m.',
 'stock_wire': 'Lengths of the wire rolls on sale, in metres, comma separated (for example 25, 50, 100). The '
               'plan combines rolls to cover all cuts with the least waste, plus a 3 % spare.',
 'swrt': 'VSWR below which the optimiser considers a frequency good. Frequencies above it are penalised '
         'progressively. 1.5 is a demanding value for a multiband beam; use 2.0 for a relaxed design.',
 'view3d_band': 'Band whose radiation pattern is shown in 3D. The surface shows the gain in every direction '
                '(colour indicates dBi); the red arrow marks the front of the antenna. Drag with the mouse '
                'to rotate the view and use the wheel to zoom. Only the active bands of the design are '
                'listed.',
 'fast_ground': 'Real ground only. Stage B of the optimiser (the joint search of all bands) uses the '
                'reflection-coefficient ground (NEC card GN 0) instead of the Sommerfeld ground, which is usually faster '
                'and nearly identical when the antenna is higher than about a quarter wavelength above the ground. The final '
                'polish (stage C), the final sweeps, the convergence check and the exported deck always use the Sommerfeld '
                'ground, so every reported number is exact. Leave it off for the lowest bands on a low mast.',
 'wire_dia': 'Conductor diameter in mm (without insulation). It affects resonance, bandwidth and loss; 2.0 '
             'mm (≈12 AWG) is typical. Thicker wire increases bandwidth but also the weight carried by the '
             'spreaders.',
 'wire_preset': 'Wire material and insulation. It sets the conductivity used by nec2c (LD 5 loading) and the '
                'insulation shortening factor: an insulated wire resonates lower than a bare one, so the cut '
                'list compensates for it. Enamelled copper or thin PVC give factors near 0.99.',
 'z0': 'Reference impedance in ohms used to compute VSWR: that of the feed line or balun (50 Ω typical, 75 Ω '
       'with a transformer). The optimiser seeks resonance with an impedance close to this value.',
 'zstep': 'Flat mode only: minimum vertical spacing between the planes of consecutive bands, in metres. It '
          'keeps wires of different bands from touching; typically 0.05–0.15 m.'}
