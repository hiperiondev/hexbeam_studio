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

"""Español texts for Hexbeam Studio.

STRINGS: UI and report texts by key. HELP: tooltip texts (max 1024 chars each).
To add a language copy this file as lang_xx.py (xx = ISO code) and translate the values.
"""

NAME = 'Español'

STRINGS = {'bld.cord': 'Tirante del extremo superior del poste al spreader',
 'bld.cord_note': 'atado al %.0f %% del radio (%.2f m desde el poste), incluye 0.30 m de nudos',
 'bld.csv_band': 'banda',
 'bld.csv_item': 'elemento',
 'bld.csv_note': 'nota',
 'bld.csv_qty': 'cant.',
 'bld.driven_half': 'Mitad del elemento excitado',
 'bld.hw_choke': 'Choque de modo común en el punto de alimentación',
 'bld.hw_choke_note': 'unos 2.5 m de coaxial en 7 vueltas cubren 20-10 m; 3 m para 40-10 m',
 'bld.hw_guides': 'Guías / clips de hilo en los spreaders',
 'bld.hw_guides_note': 'uno por punto de sujeción del hilo',
 'bld.hw_hub': 'Plato hexagonal para seis spreaders',
 'bld.hw_hub_note': 'raíz del spreader desplazada %.0f mm del eje del poste',
 'bld.hw_terminals': 'Terminales de anillo / precintos en los extremos del hilo',
 'bld.hw_terminals_note': '2 mitades excitadas x 2 extremos + 2 extremos del reflector por banda',
 'bld.hw_ubolts': 'Grampas en U o abrazaderas para los spreaders',
 'bld.hw_ubolts_note': '2 por spreader',
 'bld.joined': '%.2f m (%d unidos)',
 'bld.jumper': 'Puente del bus de alimentación',
 'bld.jumper_note': 'alambre vertical entre puntos de alimentación contiguos, largo NEC %.3f m',
 'bld.legs': 'tramos %s m',
 'bld.needs_joint': 'cada pieza necesita una unión: %.2f m',
 'bld.note_ins': 'Factor de aislación aplicado a los largos de corte: %.3f (%s).',
 'bld.note_marks': 'Las marcas en los spreaders se miden desde el extremo INTERIOR del tubo (el que va '
                   'dentro de la abrazadera del plato).',
 'bld.note_planes': 'Los valores de «separación» dan la altura de cada alambre sobre (+) o bajo (-) el '
                    'spreader arqueado en su punto de sujeción. Los elementos excitados de todas las bandas '
                    'se conectan en paralelo mediante los puentes verticales del bus de alimentación de la '
                    'lista de corte; los reflectores quedan flotantes.',
 'bld.note_trim': 'Las dimensiones salen de un modelo NEC-2 de la estructura completa (todas las bandas, '
                  'hilos desnudos, con el bus de alimentación). Una antena real necesita un recorte final '
                  '(típicamente 1-2 %) con un analizador de antenas.',
 'bld.one_per_bar': '1 pieza de %.3f m por barra',
 'bld.p_cord': 'Cuerda (Kevlar / dacrón / poliéster)',
 'bld.p_cord_note': '%.1f m necesarios (+10 %% de reserva): tirantes %.1f m, perímetro %.1f m, cuerdas de punta %.1f m',
 'bld.p_post': 'Poste central',
 'bld.p_spreaders': 'Spreaders',
 'bld.p_wire': 'Alambre del elemento %.1f mm',
 'bld.p_wire_note': '%.1f m de cortes + 3 %% de reserva',
 'bld.perimeter': 'Cuerda perimetral entre puntas de spreaders',
 'bld.perimeter_note': 'lado del hexágono = radio exterior + 0.25 m de nudos',
 'bld.post': 'Poste central (tubo de aluminio)',
 'bld.post_note': '0.20 m bajo el plato, extremo superior %.2f m sobre él',
 'bld.reflector': 'Reflector',
 'bld.roll': 'rollo de %.0f m',
 'bld.spacer': 'Cuerda separadora de puntas',
 'bld.spacer_note': 'de punta a punta %.3f m + 0.06 m de nudos',
 'plan.s5_tie_note': 'A*, D*: amarre de cada cuerda de punta en S2 y S5. La cuerda continúa en la misma recta del último tramo de su hilo hasta el spreader (no es perpendicular al tubo); la marca se mide como si el tubo fuese recto, siguiendo la curva.',
 'plan.s5_tie_title': 'Amarres de las cuerdas de punta en S2 y S5',
 'plan.sb_leg_t': 'amarre: marca en mm',
 'rep.cuerda_punta_nota': 'recta del hilo hasta el spreader; largo recto %.3f m + nudos',
 'rep.h_cuerda_reflector': 'Cuerda punta reflector: marca (m) / largo (m)',
 'rep.h_cuerda_excitado': 'Cuerda punta excitado: marca (m) / largo (m)',
 'rep.marcas_cuerdas_punta': 'Amarres de las cuerdas de punta en S2/S5 (la cuerda prolonga el hilo hasta el spreader)',
 'plan.s5_tipcord': 'cuerda %s',
 'plan.sb_tie': 'amarre cuerda',
 'plan.s8_r_r': 'reflector',
 'plan.s8_r_d': 'excitado',
 'plan.s8_c_spacer_r': 'Cuerda punta reflector (x2)',
 'plan.sb_w_tipr': 'Cuerda de punta del reflector',
 'plan.sb_w_tipd': 'Cuerda de punta del excitado',
 'bld.tipcord_note': 'prolonga el hilo hasta el spreader: largo recto %.3f m + 0.06 m de nudos; marca %.0f mm',
 'bld.tipcord_r': 'Cuerda de punta del reflector',
 'bld.tipcord_d': 'Cuerda de punta del excitado',
 'bld.spreader': 'Spreader (brazo de fibra de vidrio)',
 'bld.spreader_note': 'largo con %.2f m dentro de la abrazadera del plato y %.2f m más allá del hilo más '
                      'externo',
 'cli.bad_band': 'Banda(s) desconocida(s): %s. Bandas conocidas: %s',
 'cli.bad_custom': '--custom-band "%s" no válida (se espera NOMBRE:FLO:FHI)',
 'cli.bands_ignored': '--bands y --custom-band se ignoran con --load (se usan las bandas del proyecto)',
 'cli.done': 'listo: %s',
 'cli.figures': 'figuras...',
 'cli.load_failed': 'No se puede cargar %s: %s',
 'cli.no_nec': 'No se encontró nec2c. Instálelo (apt install nec2c) o use --nec2c RUTA.',
 'cli.pdf': 'PDF...',
 'cli.pdf_failed': 'falló el PDF: %s',
 'cli.pdf_missing': 'PDF no escrito (¿está instalado reportlab? pip install reportlab)',
 'fig.imp': 'Impedancia',
 'fig.pareto': 'Pareto',
 'fig.pat': 'Patrones',
 'fig.plans': 'Planos',
 'fig.side': 'Vista lateral',
 'fig.swr': 'ROE',
 'fig.top': 'Vista superior',
 'opt.cancelled': 'Cancelado por el usuario',
 'opt.err_geom': 'Geometría no válida: %s',
 'opt.err_nec': 'No se encontró nec2c',
 'opt.err_sim': 'La simulación falló: %s',
 'opt.gclass.Average': 'Medio',
 'opt.gclass.Good': 'Bueno',
 'opt.gclass.Poor': 'Pobre',
 'opt.gclass.Sea water': 'Agua de mar',
 'opt.geom.conformal': 'Conforme (los alambres siguen a los spreaders)',
 'opt.geom.flat': 'Plana (un plano por banda)',
 'opt.ground.free': 'Espacio libre',
 'opt.ground.real': 'Suelo real',
 'opt.l_bound': 'Banda %s: %s está en su cota %s',
 'opt.l_bound_hint': 'Sugerencia: el óptimo está limitado por el radio máximo; pruebe un radio máximo de '
                     '%.3f m y optimice de nuevo (las dimensiones actuales son el punto de partida)',
 'opt.l_conv': 'Verificación de convergencia de la segmentación',
 'opt.l_conv_warn': 'La banda %s NO converge con la segmentación (dZ %.1f %%, cambio de ROE %.2f): tome el '
                    'resultado como aproximado',
 'opt.l_final': 'Barrido final de la estructura completa',
 'opt.l_global': 'Banda %s: puntaje %.3f  ra=%.3f rr=%.3f yt=%.3f gap=%.3f dz=%.3f',
 'opt.l_ground': 'Suelo real: %s, plato a %.1f m',
 'opt.l_joint': 'Etapa %s %s: puntaje %.3f -> %.3f  ra=%.3f rr=%.3f yt=%.3f gap=%.3f dz=%.3f',
 'opt.l_kept': 'Todas las bandas ya fueron optimizadas: se parte de sus dimensiones actuales',
 'opt.l_phase_all': 'Fase 2: optimización final de la antena completa',
 'opt.l_phase_new': 'Fase 1: bandas nuevas (%s); las demás bandas conservan sus dimensiones',
 'opt.l_start': 'Simulando %d bandas con %d procesos en paralelo',
 'opt.l_sweep': 'Banda %s: %.3f-%.3f MHz, %d + %d frecuencias',
 'opt.lower': 'inferior',
 'opt.p_conv': 'Verificación de convergencia',
 'opt.p_done': 'Terminado',
 'opt.p_final': 'Barrido final y verificación de convergencia',
 'opt.p_global': 'Banda %s: búsqueda global (%d candidatos)',
 'opt.p_joint': 'Etapa %s: ajuste de %s',
 'opt.p_refine': 'Banda %s: refinamiento %d/%d',
 'opt.p_sweep': 'Barrido',
 'opt.quality.fast': 'Rápida',
 'opt.quality.normal': 'Normal',
 'opt.quality.thorough': 'Exhaustiva',
 'opt.shape.U': 'U (banda ancha)',
 'opt.shape.W': 'W (clásica)',
 'opt.upper': 'superior',
 'opt.wire.Aluminium': 'Aluminio',
 'opt.wire.Copper bare': 'Cobre desnudo',
 'opt.wire.Copper, thick PVC / PE': 'Cobre, PVC grueso / PE',
 'opt.wire.Copper, thin PVC': 'Cobre, PVC fino',
 'opt.wire.Copper-clad steel (CCS)': 'Acero cobreado (CCS)',
 'opt.wire.Stainless steel': 'Acero inoxidable',
 'plan.band': 'Banda',
 'plan.front': 'frente',
 'plan.front_view': 'Vista frontal (mirando la antena desde el frente)',
 'plan.half_note': 'se muestra la mitad: la otra es su imagen especular',
 'plan.k_no': 'N.º',
 'plan.k_part': 'Pieza',
 'plan.k_qty': 'Cant.',
 'plan.k_sheet': 'Hoja',
 'plan.k_size': 'Medida / largo de corte (mm)',
 'plan.key_title': 'Lista de piezas',
 'plan.p_bus': 'Puente del bus de alimentación (largo de corte; dos entre niveles consecutivos)',
 'plan.p_coax': 'Coaxial de alimentación con choque de modo común 1:1',
 'plan.p_coax_sz': 'conectado en el nivel de alimentación más bajo',
 'plan.p_cord': 'Tirante del extremo del poste al spreader (largo de corte)',
 'plan.p_driven': 'Hilo del elemento excitado (dos mitades por banda)',
 'plan.p_guides': 'Guías / clips de hilo en los spreaders',
 'plan.p_guides_sz': 'uno por punto de sujeción del hilo',
 'plan.p_hub': 'Plato con abrazaderas de spreaders (2 grampas en U por spreader)',
 'plan.p_hub_sz': 'raíz a %s del eje del poste',
 'plan.p_perimeter': 'Cuerda perimetral entre puntas de spreaders (largo de corte)',
 'plan.p_post': 'Poste central con terminales de alimentación y ojales',
 'plan.p_refl': 'Hilo del reflector (uno por banda)',
 'plan.p_spacer': 'Cuerda de punta: prolonga cada hilo hasta el spreader (cuatro por banda)',
 'plan.p_spreader': 'Spreader (brazo de fibra de vidrio) con guías de hilo',
 'plan.post': 'poste',
 'plan.ref_many': 'Hojas %s',
 'plan.ref_one': 'Hoja %s',
 'plan.s1_sub': 'Vista en planta y vista frontal de la antena completa con todas las bandas. Los globos '
                'remiten a la lista de piezas de abajo y las hojas siguientes detallan cada pieza. Todas las '
                'cotas están en milímetros y salen del diseño calculado.',
 'plan.s1_title': 'Montaje general y lista de piezas',
 'plan.s2_c_cords': 'Ate un tirante desde el ojal de la parte alta del poste a cada spreader, en la marca '
                    'del tirante.',
 'plan.s2_c_feed': 'Una los niveles con los puentes del bus, conecte el coaxial y bobine el choque.',
 'plan.s2_c_frame': 'Ate las cuerdas perimetrales y compruebe los lados y las diagonales del hexágono.',
 'plan.s2_c_hub': 'Fije el plato y los pares de terminales de alimentación en el poste a las alturas '
                  'indicadas.',
 'plan.s2_c_marks': 'Marque en los seis tubos las posiciones de los hilos según la tabla antes de armar '
                    'nada.',
 'plan.s2_c_raise': 'Levante la antena, mida la ROE en cada banda y recorte por igual los hilos excitados.',
 'plan.s2_c_spreaders': 'Sujete los seis tubos en el plato, a 60° entre sí, con S1 y S6 hacia el frente.',
 'plan.s2_c_tips': 'Ate las cuerdas de punta (prolongan cada hilo hasta su marca en el spreader) y haga los extremos de los hilos.',
 'plan.s2_c_wires': 'Coloque los hilos de cada banda, de la frecuencia más baja a la más alta, por las '
                    'guías.',
 'plan.s2_sub': 'Los nueve pasos en el orden en que conviene hacerlos, cada uno con la hoja que da sus '
                'medidas. Siga los números: cada paso deja el trabajo listo para el siguiente.',
 'plan.s2_t_cords': 'Tirantes de sostén',
 'plan.s2_t_feed': 'Bus de alimentación y choque',
 'plan.s2_t_frame': 'Escuadre el marco',
 'plan.s2_t_hub': 'Plato y poste',
 'plan.s2_t_marks': 'Marque los spreaders',
 'plan.s2_t_raise': 'Levante, controle, ajuste',
 'plan.s2_t_spreaders': 'Coloque los spreaders',
 'plan.s2_t_tips': 'Cuerdas de punta y extremos',
 'plan.s2_t_wires': 'Hilos, primero los largos',
 'plan.s2_title': 'Secuencia de construcción',
 'plan.s3_c_front': 'Delantero',
 'plan.s3_c_rear': 'Trasero',
 'plan.s3_c_side': 'Lateral',
 'plan.s3_first': 'primera marca de hilo en %s',
 'plan.s3_h1': 'Fije el plato al poste a la altura indicada en la hoja 4.',
 'plan.s3_h2': 'Sujete cada tubo con dos grampas en U dentro de sus %s mm de abrazadera, con el extremo '
               'interior hacia el poste.',
 'plan.s3_h3': 'Coloque los tubos a 60° entre sí con S1 y S6 apuntando al frente de la antena.',
 'plan.s3_h4': 'Si su plato sujeta los tubos de otra forma, conserve como referencia los radios horizontales '
               'de la hoja 5 y la disposición a 60°.',
 'plan.s3_h_chart': 'Tabla (hoja 5)',
 'plan.s3_h_len': 'Tubo (mm)',
 'plan.s3_h_pts': 'Puntos de hilo en el tubo',
 'plan.s3_how': 'Cómo montar el plato',
 'plan.s3_inner': 'extremo interior (marca 0)',
 'plan.s3_parts': 'Herrajes del plato',
 'plan.s3_plan': 'Disposición de los seis asientos, vista desde arriba',
 'plan.s3_plan_note': 'Círculo de puntos: las raíces de los spreaders, a %s mm del eje del poste. Los seis '
                      'tubos están a 60° entre sí; los acimuts se miden desde el frente.',
 'plan.s3_r_front': 'B: vértice del elemento excitado',
 'plan.s3_r_rear': 'E: codo del reflector',
 'plan.s3_r_side': 'A: punta del excitado; D: punta del reflector',
 'plan.s3_roles': 'Qué marcas van en cada spreader',
 'plan.s3_root': 'raíz del spreader',
 'plan.s3_seat': 'Asiento de un tubo spreader (escala real a lo largo del tubo)',
 'plan.s3_seat_note': 'El tubo descansa en la abrazadera desde su extremo interior hasta la raíz del '
                      'spreader. El eje del poste cae a %s mm del extremo interior, la abrazadera mide %s mm '
                      'y la raíz está %s mm más adelante que el eje a lo largo del tubo. El grosor del tubo '
                      'dibujado es genérico: use su propio tubo.',
 'plan.s3_sub': 'Cómo se asienta cada tubo spreader en el plato: largo de la abrazadera, posición del eje '
                'del poste y de la raíz del spreader, y la disposición angular de los seis asientos vista '
                'desde arriba.',
 'plan.s3_title': 'Plato central y asientos de los spreaders',
 'plan.s3_ubolts': 'grampas en U dentro de la abrazadera',
 'plan.s4_b1': 'Fije el plato al poste a la altura indicada y monte un par de terminales por banda a las '
               'alturas de la tabla.',
 'plan.s4_b2': 'Mantenga los dos terminales de cada par a ambos lados del poste, separados %s mm (espacio de '
               'alimentación).',
 'plan.s4_b3': 'Una los terminales de niveles consecutivos con los puentes, uno de cada lado, de modo que '
               'cada banda quede alimentada en paralelo.',
 'plan.s4_b4': 'Conecte el vivo y la malla del coaxial en el nivel más bajo, cada uno a un lado.',
 'plan.s4_b5': 'Bobine el choque de modo común en el coaxial, justo debajo del poste: %s.',
 'plan.s4_build': 'Cómo se construye',
 'plan.s4_cap': 'ojales de tirantes',
 'plan.s4_choke': 'choque 1:1 (espiras de coaxial)',
 'plan.s4_coax': 'hacia el equipo',
 'plan.s4_front': 'Vista frontal del poste',
 'plan.s4_h_jump': 'puente: largo → corte',
 'plan.s4_h_z': 'z (mm)',
 'plan.s4_h_zb': 'desde el pie del poste',
 'plan.s4_hubplate': 'plato\n(z = 0)',
 'plan.s4_levels': 'Niveles de alimentación y puentes del bus',
 'plan.s4_levels_note': 'Corte = largo x %.3f (factor de velocidad del hilo) + 2 x %s mm para los '
                        'terminales.',
 'plan.s4_plan': 'Terminales de alimentación, vistos desde arriba',
 'plan.s4_plan_note': 'Ampliado y sin escala. Cada mitad excitada sale de su terminal hacia el spreader '
                      'delantero más cercano; los dos terminales están separados por el espacio de '
                      'alimentación.',
 'plan.s4_ruler': 'altura sobre el plato',
 'plan.s4_sub': 'Vista frontal del poste con un par de terminales de alimentación por banda, a la altura del '
                'punto de alimentación de esa banda. Los terminales se unen con puentes cortos que forman un '
                'bus vertical y el coaxial se conecta en el nivel más bajo. Las alturas se miden hacia '
                'arriba desde el plato.',
 'plan.s4_title': 'Poste central y bus de alimentación',
 'plan.s5_axis': 'eje del poste',
 'plan.s5_clamp': 'en la abrazadera',
 'plan.s5_cord': 'tirante',
 'plan.s5_cordnote': 'Amarre del tirante de sostén en cada spreader: marca %s mm, a un radio de %s mm. La '
                     'cuerda perimetral se ata en la punta de cada spreader.',
 'plan.s5_free': 'extremo libre',
 'plan.s5_front': 'Spreaders delanteros S1 y S6: vértice del elemento excitado',
 'plan.s5_g_front': 'Delanteros S1, S6',
 'plan.s5_g_rear': 'Traseros S3, S4',
 'plan.s5_g_side_d': 'Laterales S2, S5: punta excitado',
 'plan.s5_g_side_r': 'Laterales S2, S5: punta reflector',
 'plan.s5_h_mark': 'marca',
 'plan.s5_h_off': 'separ.',
 'plan.s5_h_rad': 'radio',
 'plan.s5_how': 'Cómo leer la tabla',
 'plan.s5_len': 'tubo %s',
 'plan.s5_n1': 'marca: distancia a lo largo del tubo, desde su extremo interior hasta el centro de la guía '
               'del hilo.',
 'plan.s5_n2': 'radio: distancia horizontal desde el eje del poste hasta ese mismo punto en la antena '
               'armada; úsela como control al armar el marco (hoja 7).',
 'plan.s5_n3': 'separ.: altura del hilo sobre (+) o bajo (-) el tubo en ese punto; use una guía o separador '
               'de esa altura.',
 'plan.s5_n4': 'El eje del poste cae en la marca %s mm (largo de abrazadera %s mm menos los %s mm entre el '
               'eje del poste y la raíz del spreader). Si su plato sujeta los tubos de otra forma, use las '
               'columnas de radio como referencia: no dependen del plato.',
 'plan.s5_rear': 'Spreaders traseros S3 y S4: codos del reflector',
 'plan.s5_side': 'Spreaders laterales S2 y S5: puntas del elemento excitado (D) y del reflector (R)',
 'plan.s5_sub': 'Marque cada tubo spreader con las posiciones de abajo antes de armar nada. Todas las '
                'distancias se miden a lo largo del tubo desde su extremo INTERIOR (el que va en la '
                'abrazadera del plato). La misma tabla sirve para los spreaders del mismo tipo a ambos lados '
                'de la antena.',
 'plan.s5_table': 'Marcas, radios de control y separaciones (mm)',
 'plan.s5_title': 'Tabla de marcas en los spreaders',
 'plan.s6_bow': 'Perfil de curvatura para controlar en el spreader armado',
 'plan.s6_bow_note': 'Altura = %s x radio al cuadrado (radio y altura en metros). Con los tirantes atados, '
                     'mida la altura del tubo sobre el plano del plato en estos radios.',
 'plan.s6_c_perim': 'Cuerda perimetral',
 'plan.s6_c_support': 'Tirante de sostén',
 'plan.s6_c_total': 'Total',
 'plan.s6_cords': 'Largos de corte de las cuerdas',
 'plan.s6_cut_note': 'Tirante: largo recto %s mm más %s mm de nudos. Cuerda perimetral: lado del hexágono %s '
                     'mm más %s mm de nudos.',
 'plan.s6_eye': 'ojal',
 'plan.s6_f1': 'Ate cada tirante a un ojal en la parte superior del poste con un as de guía o una vuelta y '
               'dos medios cotes.',
 'plan.s6_f2': 'Ate el otro extremo al spreader en la marca %s mm (la marca "tirante" de la hoja 5).',
 'plan.s6_f3': 'Ajuste hasta que cada punta de spreader quede %s mm sobre el plano del plato y las seis '
               'puntas estén a nivel.',
 'plan.s6_f4': 'Después ate la cuerda perimetral de punta a punta en todo el contorno; mantiene el marco '
               'hexagonal.',
 'plan.s6_fit': 'Cómo colocar las cuerdas',
 'plan.s6_h_cut': 'corte (mm)',
 'plan.s6_h_m': 'marca (mm)',
 'plan.s6_h_part': 'Cuerda',
 'plan.s6_h_qty': 'Cant.',
 'plan.s6_h_r': 'radio (mm)',
 'plan.s6_h_z': 'altura (mm)',
 'plan.s6_plane': 'plano del plato',
 'plan.s6_spreader': 'spreader curvado',
 'plan.s6_sub': 'Vista lateral de un spreader con su tirante, el perfil de curvatura que debe tomar el tubo '
                'y los largos de corte de los tirantes y de la cuerda perimetral. Los seis spreaders son '
                'idénticos.',
 'plan.s6_tie': 'amarre del tirante',
 'plan.s6_tip': 'punta: cuerda perimetral',
 'plan.s6_title': 'Tirantes de sostén y curvatura de los spreaders',
 'plan.s6_view': 'Vista lateral (spreader S2 o S5 en el plano del dibujo)',
 'plan.s6_view_note': 'El tirante va desde el ojal en la parte superior del poste hasta el spreader al %s %% '
                      'del radio de la punta. Cotas: las distancias horizontales se miden desde el eje del '
                      'poste, las alturas desde el plano del plato.',
 'plan.s7_checks': 'Controles de escuadra (de punta a punta, mm)',
 'plan.s7_ck_long': 'Diagonal larga',
 'plan.s7_ck_note': 'Los seis lados deben ser iguales, y también las tres diagonales largas: importa más que '
                    'los pares sean iguales que el valor absoluto. Mida las puntas en el plano horizontal.',
 'plan.s7_ck_perim': 'Cuerda perimetral (corte)',
 'plan.s7_ck_short': 'Diagonal corta',
 'plan.s7_ck_side': 'Lado del hexágono',
 'plan.s7_ck_tip': 'Altura de la punta sobre el plato',
 'plan.s7_h1': 'Arme el marco en el suelo con el poste acostado o sostenido en vertical, y coloque los seis '
               'spreaders a 60° entre sí.',
 'plan.s7_h2': 'Mida los seis lados y las tres diagonales largas; mueva las puntas hasta que los pares '
               'iguales coincidan.',
 'plan.s7_h3': 'Ate las cuerdas perimetrales en esa posición y compruebe las alturas de las puntas de la '
               'hoja 6.',
 'plan.s7_h_az': 'acimut',
 'plan.s7_h_check': 'Control',
 'plan.s7_h_fx': 'frente',
 'plan.s7_h_hz': 'altura',
 'plan.s7_h_len': 'mm',
 'plan.s7_h_ly': 'izquierda',
 'plan.s7_h_pairs': 'Spreaders',
 'plan.s7_h_sp': 'Spreader',
 'plan.s7_how': 'Cómo escuadrar el marco',
 'plan.s7_leg_cord': 'amarre del tirante',
 'plan.s7_leg_ring': 'círculos de puntos: radio de los amarres y de las puntas',
 'plan.s7_sub': 'Vista en planta del marco con los seis spreaders, los puntos de amarre de los tirantes y '
                'las cuerdas perimetrales, y las distancias a medir en el marco armado para asegurar que es '
                'un hexágono regular.',
 'plan.s7_tips': 'Posición de las puntas desde el eje del poste (mm)',
 'plan.s7_tips_note': 'El frente es +X (hacia arriba en la vista en planta) y la izquierda es +Y. Use estas '
                      'coordenadas para trazar el marco en el suelo con el poste en el origen.',
 'plan.s7_title': 'Trazado del marco y controles de escuadra',
 'plan.s7_view': 'Vista en planta del marco',
 'plan.s8_all': 'Lista de corte del hilo de toda la antena (mm; total en metros)',
 'plan.s8_all_note': 'Hilo total a cortar %.1f m; compre %d %% más para cubrir los desperdicios (vea la '
                     'lista de compra del informe).',
 'plan.s8_c_driven': 'Mitad excitada (x2)',
 'plan.s8_c_jump': 'Puente de bus hacia arriba (x2)',
 'plan.s8_c_refl': 'Reflector (x1)',
 'plan.s8_c_spacer': 'Cuerda punta excitado (x2)',
 'plan.s8_c_total': 'Hilo (m)',
 'plan.s8_end': 'Extremo del hilo (sin escala)',
 'plan.s8_end_note': 'Cada extremo del hilo pasa %s mm más allá de su punto del plano y se dobla alrededor '
                     'del terminal o de la guía; los largos de corte ya lo incluyen (largo del modelo x %.3f '
                     '+ 2 extremos).',
 'plan.s8_h_cut': 'corte',
 'plan.s8_h_kn': 'nudos',
 'plan.s8_h_l': 'largo recto',
 'plan.s8_notes': 'Notas sobre las cotas',
 'plan.s8_sp_note': 'Corte = largo recto + 60 mm de nudos, en milímetros. La marca es la distancia desde el extremo interior del tubo hasta el amarre, medida como si el spreader fuese recto (siguiendo la curva).',
 'plan.s8_spacer_l': 'cuerda de punta',
 'plan.s8_spacers': 'Cuerdas de punta (cuatro por banda)',
 'plan.s8_stack': 'Separaciones de los hilos en el vértice delantero (escala real de alturas)',
 'plan.s8_stack_note': 'Altura del hilo de cada banda sobre (+) o bajo (-) el tubo en el punto B. Los demás '
                       'puntos están en la tabla de marcas de la hoja 5. Use guías o separadores que '
                       'mantengan cada hilo a su altura.',
 'plan.s8_sub': 'Detalles de las cuerdas de punta, de las separaciones y de los extremos del hilo, con la lista de corte de todos los hilos y cuerdas de la antena en una sola tabla.',
 'plan.s8_tail': 'doblado y atado',
 'plan.s8_tip': 'Punta de un spreader lateral (planta, sin escala)',
 'plan.s8_tip_note': 'La punta A del excitado y la punta D del reflector se atan cada una con su propia cuerda, que sigue la misma recta del último tramo del hilo hasta llegar al spreader (no es perpendicular al tubo). En cada punto de amarre se indica la marca en mm desde el extremo interior del tubo, medida como si fuese recto (siguiendo la curva).',
 'plan.s8_title': 'Detalles y lista de corte completa',
 'plan.s8_to_leg': 'hacia el siguiente punto',
 'plan.s8_tube': 'eje del tubo',
 'plan.s8_vertex': 'punto del plano',
 'plan.sb_cut': 'Lista de corte',
 'plan.sb_cut_note': 'Corte = largo del modelo x %.3f + 2 x %s mm. El largo del modelo es la suma de los tramos dibujados en la planta; el corte de cada cuerda de punta es su largo recto más 60 mm de nudos.',
 'plan.sb_h_cutl': 'corte (mm)',
 'plan.sb_h_nec': 'modelo (mm)',
 'plan.sb_h_pt': 'Punto',
 'plan.sb_h_sp': 'Spreader',
 'plan.sb_h_wire': 'Hilo',
 'plan.sb_how': 'Cómo colocar esta banda',
 'plan.sb_leg_d': 'elemento excitado (dos mitades)',
 'plan.sb_leg_r': 'reflector',
 'plan.sb_leg_s': 'cuerda de punta',
 'plan.sb_n1': 'Coloque las bandas de la frecuencia más baja a la más alta: ésta es la banda %d de %d.',
 'plan.sb_n2': 'S2 y S5 llevan las puntas A y D, S1 y S6 los vértices B, S3 y S4 los codos E del reflector; '
               'el hilo pasa por una guía en cada punto.',
 'plan.sb_n3': 'Corte según la lista y deje el hilo largo: el ajuste final suele ser de 1-2 %% de una mitad '
               'excitada (%s a %s mm). Recorte ambas mitades por igual con un analizador de antenas.',
 'plan.sb_n4': 'Ate al final las cuerdas de punta: cada una sigue la recta de su hilo hasta el spreader y se amarra en la marca indicada en la planta.',
 'plan.sb_points': 'Puntos en los spreaders',
 'plan.sb_points_note': "Marcas como en la hoja 5 (a lo largo del tubo, desde su extremo interior, medidas como si fuese recto siguiendo la curva); el radio es la distancia horizontal desde el eje del poste. C y C' son los terminales de alimentación, z es su altura sobre el plato; F existe solo en un reflector en W. Las filas A* y D* son los amarres de las cuerdas de punta.",
 'plan.sb_post': 'poste',
 'plan.sb_sub': 'Rango de diseño %.3f-%.3f MHz. Banda %d de %d en el orden de instalación (primero los hilos '
                'más largos). Vista en planta con el largo de cada tramo, la posición de cada punto en los '
                'spreaders y los largos de corte.',
 'plan.sb_title': 'Plano de hilos: banda de %s',
 'plan.sb_view': 'Vista en planta de los hilos de %s',
 'plan.sb_w_driven': 'Mitad excitada (A-B-C)',
 'plan.sb_w_jump': 'Puente de bus a %s',
 'plan.sb_w_refl': "Reflector (D a D')",
 'plan.sb_w_spacer': 'Cuerda separadora',
 'plan.see_bands': 'largos de corte en las hojas de cada banda',
 'plan.see_details': 'largos de corte en la última hoja',
 'plan.tb_ref': 'Escala',
 'plan.tb_ref_value': 'real en cada vista (varía según la hoja)',
 'plan.tb_sheet': 'Hoja',
 'plan.tb_title': 'Plano',
 'plan.tb_units': 'Unidades',
 'plan.turn_r': 'radio de giro',
 'plan.use_assembly': 'Vista general y lista de piezas: compruebe que tiene todas las piezas y vea cómo '
                      'encajan.',
 'plan.use_band': 'Corte y coloque los hilos de esta banda: cada tramo, los puntos en los spreaders y los '
                  'largos de corte.',
 'plan.use_cords': 'Corte los tirantes de sostén y compruebe la curvatura de los spreaders.',
 'plan.use_details': 'Detalles de las cuerdas de punta, las separaciones y los extremos de hilo, con la lista de corte de toda la antena.',
 'plan.use_frame': 'Trace el hexágono en el suelo y escuádrelo con las medidas indicadas.',
 'plan.use_hub': 'Prepare el plato central y los seis asientos de los spreaders antes que nada.',
 'plan.use_marks': 'Marque cada tubo spreader: imprima esta hoja y téngala en el banco de trabajo.',
 'plan.use_post': 'Corte el poste central, coloque los bornes de alimentación, cablee el bus y arrolle el '
                  'choke.',
 'plan.use_sequence': 'Orden de armado en nueve dibujos pequeños; téngalo a mano mientras construye.',
 'plt.elev': 'elev.',
 'plt.front': 'frente',
 'plt.in_segment': 'ROE en el segmento mín/máx:',
 'plt.post': 'Poste',
 'plt.side_sub': 'Brazos arqueados (z = %.2f·r²), alambres de cada banda y poste central; altura total del '
                 'poste %.2f m',
 'plt.side_title': 'Vista lateral',
 'plt.vswr': 'ROE',
 'rep.10_notas_de_ajuste_y_referencias': '10. Notas de ajuste y referencias',
 'rep.1_rendimiento_simulado_por_banda': '1. Rendimiento simulado por banda',
 'rep.2_dimensiones_completas_del_elemento_radia': '2. Dimensiones completas del elemento radiante',
 'rep.3_lista_de_corte_del_alambre_y_cuerdas_de_': '3. Lista de corte del alambre y cuerdas de punta',
 'rep.4_marcas_sobre_los_spreaders': '4. Marcas sobre los spreaders',
 'rep.5_elementos_de_soporte_y_compra': '5. Elementos de soporte y compra',
 'rep.6_construction_drawings': '6. Planos de construcción (cotas en milímetros)',
 'rep.7_impedancia_y_diagramas_de_radiacion': '7. Impedancia y diagramas de radiación',
 'rep.8_busqueda_de_dimensiones_frente_de_pareto': '8. Búsqueda de dimensiones (frente de Pareto)',
 'rep.9_verificacion_de_convergencia_de_la_segme': '9. Verificación de convergencia de la segmentación',
 'rep.alambre_total_cortes': 'Alambre total (cortes)',
 'rep.alambre_total_de_corte_1f_m_marque_el_cent': 'Alambre total de corte: <b>%.1f m</b>. Marque el centro '
                                                   'del reflector y el punto de cada vértice con cinta antes '
                                                   'de armar; tense los elementos hasta que queden rectos '
                                                   'entre puntos de fijación.',
 'rep.alimentacion': 'alimentación',
 'rep.altura_m': 'Altura (m)',
 'rep.alturas_de_los_puntos_de_alimentacion_sobr': 'Alturas de los puntos de alimentación sobre el plato',
 'rep.antena_hexbeam_multibanda': 'Antena Hexbeam multibanda',
 'rep.azimut': 'azimut',
 'rep.band_heading': '%s  -  %.3f a %.3f MHz',
 'rep.bandas': 'Bandas',
 'rep.bounds': 'Parámetros en una cota de búsqueda',
 'rep.bw_vswr_lt_2_mhz': 'BW ROE&lt;2 en el segmento (MHz)',
 'rep.cada_punto_es_una_geometria_simulada_con_n': 'Cada punto es una geometría simulada con nec2c. Los '
                                                   'círculos rojos son los candidatos no dominados (menor '
                                                   'ROE medio, mayor F/B y mayor ganancia); la estrella es '
                                                   'el diseño final.',
 'rep.centro_poste': 'centro poste',
 'rep.conv_warn': 'AVISO: al menos una banda no converge con la segmentación, por lo que su impedancia y su '
                  'resonancia dependen de la malla. Suba la escala final de la malla (por ejemplo a 3) y '
                  'optimice de nuevo (las dimensiones actuales son el punto de partida), o confirme con '
                  'otro solver, y ajuste la antena en el lugar.',
 'rep.cuerda_separadora_de_puntas': 'Cuerda separadora de puntas ',
 'rep.desde_la_base_del_poste_m': 'Desde la base del poste (m)',
 'rep.desperdicio': 'Desperdicio',
 'rep.detalle': 'Detalle',
 'rep.diseno_final': 'diseño final',
 'rep.distancias_medidas_a_lo_largo_del_spreader': 'Distancias medidas a lo largo del spreader desde su '
                                                   'extremo INTERIOR (el que entra en la abrazadera del '
                                                   "plato). 'Soporte' es la diferencia de altura entre el "
                                                   'alambre y el spreader arqueado en el punto de sujeción: '
                                                   'positivo = el alambre pasa por encima del spreader, '
                                                   'negativo = por debajo (use una cuerda corta o un '
                                                   'separador de esa longitud).',
 'rep.el_plano_de_tierra_la_altura_y_los_objetos': 'El plano de tierra, la altura y los objetos cercanos '
                                                   'corren la resonancia; la simulación usa el entorno '
                                                   'indicado en la sección de resumen.',
 'rep.el_vswr_se_calcula_respecto_de_0f_ohm_dire': 'El ROE se calcula respecto de %.0f ohm directo sobre el '
                                                   'punto de alimentación común (todos los elementos '
                                                   'excitados en paralelo en el poste central). Ganancia, '
                                                   'ángulo de salida y F/B se dan en el centro del segmento; '
                                                   'el pico se interpola entre muestras del diagrama. F/B es '
                                                   'el promedio, en las elevaciones a menos de 10 grados del '
                                                   'ángulo de salida, del lóbulo principal de cada corte de '
                                                   'elevación frente a la dirección opuesta; F/R peor es el '
                                                   'peor caso en ±60° de la parte trasera a cualquier '
                                                   'elevación.',
 'rep.elev': 'Elev. (°)',
 'rep.elevacion': 'elevación',
 'rep.engine_text': 'nec2c (NEC-2, método de momentos), %.0f seg/lambda x %.1f, %d simulaciones',
 'rep.entorno_simulado': 'Entorno simulado',
 'rep.espacio_libre': 'espacio libre',
 'rep.estado': 'Estado',
 'rep.excitado': 'Excitado ',
 'rep.excitado_total_por_mitad': 'Excitado: total por mitad',
 'rep.f_r_peor_db': 'F/R peor (dB)',
 'rep.frente': 'frente',
 'rep.frente_de_pareto': 'frente de Pareto',
 'rep.gan_dbi': 'Gan. (dBi)',
 'rep.h_dv': 'dROE',
 'rep.h_dz': 'dZ %',
 'rep.h_swr_minmax': 'ROE mín/máx',
 'rep.h_vswr': 'ROE',
 'rep.herrajes_y_varios': 'Herrajes y varios',
 'rep.informe_de_diseno_simulacion_y_construccio': 'Informe de diseño, simulación y construcción',
 'rep.la_otra_mitad_del_excitado_s5_s6_es_la_ima': 'La otra mitad del excitado (S5/S6) es la imagen '
                                                   'especular: mismas cotas con el signo de Y invertido. El '
                                                   'punto de alimentación está a Y = +-%.0f mm del eje del '
                                                   'poste.',
 'rep.largo_de_cada_spreader': 'Largo de cada spreader',
 'rep.largo_de_corte_m': 'Largo de corte (m)',
 'rep.largo_de_corte_mm': 'Largo de corte (mm)',
 'rep.largo_mm': 'Largo (mm)',
 'rep.largo_nec_m': 'Largo NEC (m)',
 'rep.largo_nec_m_2': 'Largo NEC (m)',
 'rep.las_bandas_cercanas_12_m_y_10_m_17_m_y_15_': 'Las bandas cercanas (12 m y 10 m, 17 m y 15 m) '
                                                   'interactúan: ajuste primero la banda más baja (más '
                                                   'externa) y después las más altas.',
 'rep.limits': 'No se modelan: la línea de alimentación, el balun o choke, el dieléctrico de spreaders y '
               'cuerdas ni los objetos cercanos. Los alambres simulados son las longitudes eléctricas: largo '
               'de corte = largo NEC x factor de aislación + 2 x tolerancia de punta, donde las tolerancias '
               'se enrollan en los terminales y no son eléctricamente activas.',
 'rep.material': 'Material',
 'rep.material_fmt': '%s, %.1f mm, sigma %.2e S/m, factor de aislación %.3f',
 'rep.mida_con_un_analizador_de_antena_en_el_con': 'Mida con un analizador de antena en el conector del '
                                                   'choke ya instalado y a la altura de operación; recorte o '
                                                   'alargue todos los elementos de una banda en la misma '
                                                   'proporción.',
 'rep.motor': 'Motor',
 'rep.pagina': 'Página',
 'rep.plan_de_compra_largos_comerciales_configur': 'Plan de compra (largos comerciales configurados)',
 'rep.plan_de_cortes': 'Plan de cortes',
 'rep.plans_conv1': 'Las unidades son milímetros salvo que una hoja indique otra cosa; el alambre total se '
                    'da en metros.',
 'rep.plans_conv2': 'Marca: distancia a lo largo del tubo spreader desde su extremo INTERIOR, el que va '
                    'dentro de la abrazadera del plato. Radio: distancia horizontal desde el eje del poste '
                    'al mismo punto de la antena armada, para verificar el marco.',
 'rep.plans_conv3': 'Separación (stand-off): altura del hilo sobre (+) o bajo (-) el eje del tubo curvado en '
                    'su punto de sujeción.',
 'rep.plans_conv4': 'Colores: cada banda conserva su color en todas las hojas. Las líneas continuas son '
                    'elementos excitados, las discontinuas son reflectores y las marrones son cuerdas.',
 'rep.plans_conv5': 'Puntos: A punta del elemento excitado, B su vértice, C bornes de alimentación en el '
                    'poste, D punta del reflector, E codo del reflector, F centro de un reflector en W; las '
                    'letras con apóstrofo son de la mitad simétrica.',
 'rep.plans_conv6': 'Lea los números, no mida el papel: las hojas están escaladas a la página y las vistas '
                    "marcadas 'sin escala' son esquemáticas. Las antenas reales necesitan un ajuste final de "
                    '1-2 % con un analizador de antenas.',
 'rep.plans_conv_title': 'Convenciones de los planos',
 'rep.plans_h_drawing': 'Plano',
 'rep.plans_h_sheet': 'Hoja',
 'rep.plans_h_use': 'Para qué sirve',
 'rep.plans_intro': 'Las %d hojas siguientes son los planos de construcción de esta antena. Todas las cotas '
                    'se calculan a partir del diseño de este informe (el mismo modelo que se simuló), de '
                    'modo que las hojas pueden imprimirse en A4 y usarse en el banco de trabajo. Siga el '
                    'orden del índice: primero plato, poste y marco, luego los hilos banda por banda, y '
                    'termine con la lista de corte.',
 'rep.plans_layout': 'Las hojas siguen la organización de los planos de hexbeam publicados y de los manuales '
                     'de kits (vista general, lista de piezas, detalle del plato, plano de hilos por banda y '
                     'lista de corte), de modo que se pueden comparar con ellos: el Broadband Hexbeam de '
                     'G3TXQ y los manuales de montaje de kits comerciales.',
 'rep.punta_a_punta_3f_0_06_de_nudos': 'punta a punta %.3f + 0.06 de nudos',
 'rep.punta_a_punta_3f_m_nudos': 'punta a punta %.3f m + nudos',
 'rep.punta_s2': 'punta (S2)',
 'rep.punta_s5': 'punta (S5)',
 'rep.punto': 'Punto',
 'rep.radio_de_giro': 'Radio de giro',
 'rep.reflector_2': 'Reflector',
 'rep.reflector_3': 'Reflector ',
 'rep.reflector_total': 'Reflector: total',
 'rep.refs': "Refs: G3TXQ, 'Broadband Hexbeam' (AntennaX, 2007); N1HXA, Hexbeam (Communications Quarterly, "
             '1996); notas de hexbeam de W1GQL; reflector en W de DL7IO; NEC-2 (Burke y Poggio, LLNL).',
 'rep.revisar': 'REVISAR',
 'rep.rodilla_s3': 'rodilla (S3)',
 'rep.rodilla_s4': 'rodilla (S4)',
 'rep.roe_medio': 'ROE medio',
 'rep.s1_s6_30_vertice_excitado': 'S1/S6 (+-30°): vértice excitado',
 'rep.s2_s5_90_punta_excitado': 'S2/S5 (+-90°): punta excitado',
 'rep.s2_s5_punta_reflector': 'S2/S5: punta reflector',
 'rep.s3_s4_150_rodilla_reflector': 'S3/S4 (+-150°): rodilla reflector',
 'rep.segmento_mhz': 'Segmento (MHz)',
 'rep.separacion_de_puntas_excitado_reflector_3f': '<b>Separación de puntas</b> (excitado - reflector): %.3f '
                                                   'm &nbsp;|&nbsp; <b>Radio de vértice</b> excitado %.3f m, '
                                                   'rodilla del reflector %.3f m, punta %.3f m &nbsp;|&nbsp; '
                                                   '<b>Desplazamiento de apilado</b> %.3f m.',
 'rep.sistema_de_coordenadas_m_origen_en_el_eje_': 'Sistema de coordenadas (m): origen en el eje del poste, '
                                                   '+X hacia el frente (lóbulo principal), +Y a la izquierda '
                                                   'mirando al frente, Z hacia arriba medida desde el plano '
                                                   'del plato. Los spreaders salen a +30°, +90°, +150°, '
                                                   '-150°, -90° y -30° (S1 a S6). Z es la altura de cada '
                                                   'vértice (arco del spreader más el desplazamiento de '
                                                   "apilado de la banda). Longitudes: 'NEC' es el largo "
                                                   "eléctrico simulado; 'corte' incluye la tolerancia de "
                                                   'puntas (%.0f mm por extremo) y el factor de aislación '
                                                   '(%.3f).',
 'rep.soporte_cm': 'Soporte (cm)',
 'rep.tierra_s_eps_0f_sigma_4f_s_m_hub_a_1f_m': 'suelo %s (eps %.0f, sigma %.4f S/m), plato a %.1f m',
 'rep.tramo': 'Tramo',
 'rep.u_banda_ancha': 'U (banda ancha)',
 'rep.un_cambio_pequeno_al_aumentar_los_segmento': 'Se vuelve a simular toda la estructura con 1.5 y 2 veces '
                                                   'la escala final de segmentación, cuyos resultados son '
                                                   'los informados arriba; los segmentos de la zona de '
                                                   'alimentación también se achican. Una banda aprueba '
                                                   'cuando la impedancia central cambia menos del 10 % '
                                                   '(respecto del mayor entre |Z| y la impedancia de '
                                                   'referencia) y el ROE en los bordes y el centro de la '
                                                   'banda menos de 0.2. Una banda que no aprueba tiene una '
                                                   'resonancia que depende de la malla: verifíquela en el '
                                                   'lugar.',
 'rep.un_choke_de_modo_comun_1_1_en_el_punto_de_': 'Un choke de modo común 1:1 en el punto de alimentación '
                                                   'es imprescindible.',
 'rep.vertice_s1': 'vértice (S1)',
 'rep.vista_superior_linea_continua_excitado_tra': 'Vista superior (línea continua: excitado, trazos: '
                                                   'reflector)',
 'rep.w_clasica': 'W (clásica)',
 'rep.z_basis': 'Z (malla del informe)',
 'rep.z_seg2': 'Z (malla más fina)',
 'txt.bound_item': '  %-4s %s (%s)',
 'txt.bounds': 'Parámetros en una cota de búsqueda (el óptimo puede estar más allá):',
 'txt.check': 'REVISAR',
 'txt.conv': 'Convergencia %-4s dZ=%5.1f %%  dROE=%.2f  ROE %.2f -> %.2f  %s',
 'txt.conv_warn': 'AVISO: al menos una banda no converge con la segmentación, por lo que su impedancia y su '
                  'resonancia dependen de la malla. Suba la escala final de la malla (por ejemplo a 3) y '
                  'optimice de nuevo (las dimensiones actuales son el punto de partida), o confirme con '
                  'otro solver, y ajuste la antena en el lugar.',
 'txt.cutlist': 'LISTA DE CORTE (metros)',
 'txt.env_free': 'Entorno: espacio libre',
 'txt.env_real': 'Entorno: suelo real (%s: eps=%.0f, sigma=%.4f), altura del plato %.1f m',
 'txt.geom': 'Geometría: %s, separación mínima entre bandas %.0f mm, separación de alimentación %.0f mm, segmento '
             'de la zona de alimentación %.0f mm',
 'txt.stack': 'Separación entre bandas tras optimizar (mm, hasta la banda superior de frecuencia): %s',
 'txt.h_band': 'Banda',
 'txt.h_bw2': 'BW<2',
 'txt.h_cut': 'Corte',
 'txt.h_element': 'Elemento',
 'txt.h_gain': 'Gan.',
 'txt.h_qty': 'Cant.',
 'txt.h_segment': 'Segmento MHz',
 'txt.h_swrmax': 'ROEmax',
 'txt.h_swrmin': 'ROEmin',
 'txt.h_toa': 'Elev.',
 'txt.h_zc': 'Z centro',
 'txt.hardware': 'HERRAJES',
 'txt.notes': 'NOTAS',
 'txt.purchase': 'PLAN DE COMPRA',
 'txt.shape': 'Forma del reflector: %s   arco c=%.3f   radio de giro %.2f m',
 'txt.supports': 'ELEMENTOS DE SOPORTE',
 'txt.title': 'HEXBEAM STUDIO - informe de diseño  (%s)',
 'txt.waste': 'desperdicio',
 'txt.wire': 'Alambre: %.2f mm, %s (sigma %.2e S/m, factor de aislación %.3f)',
 'ui.abrir_carpeta': 'Abrir carpeta',
 'ui.alambre_del_elemento': 'Alambre del elemento',
 'ui.altura_del_plato_sobre_el_suelo_m': 'Altura del plato sobre el suelo (m)',
 'ui.arco_del_spreader_c_z_cr2': 'Arco del spreader c (z = c·r²)',
 'ui.dims_kept': 'Se conservaron las dimensiones optimizadas, pero falló su evaluación final. Simule la geometría actual para ver sus resultados.',
 'ui.fast_ground': 'Modelo de suelo más rápido en la búsqueda del optimizador (etapa B)',
 'ui.aun_no_hay_datos_para_este_grafico': 'Aún no hay datos para este gráfico.',
 'ui.band': 'Banda',
 'ui.banda': 'Banda',
 'ui.banda_no_valida': 'Banda no válida.',
 'ui.banda_propia_nombre_mhz': 'Banda propia (nombre, MHz):',
 'ui.bandas_a_cubrir': 'Bandas a cubrir',
 'ui.calcular_dimensiones_iniciales': 'Calcular dimensiones iniciales',
 'ui.calculo_simulacion_nec2c_y_construccion': 'cálculo, simulación nec2c y construcción',
 'ui.calculo_terminado_d_simulaciones_0f_s': 'Cálculo terminado: %d simulaciones, %.0f s.',
 'ui.calidad_de_la_busqueda': 'Calidad de la búsqueda',
 'ui.cancelar': 'Cancelar',
 'ui.cant': 'Cant.',
 'ui.cargar_proyecto': 'Cargar proyecto',
 'ui.construccion': 'Construcción',
 'ui.conv_warn': 'Sin convergencia con la segmentación: %s (vea la tabla de convergencia)',
 'ui.corte_m': 'Corte (m)',
 'ui.cortes_detalle': 'Cortes / detalle',
 'ui.cuerda_separadora_de_puntas': 'Cuerda separadora de puntas',
 'ui.desde_mhz': 'Desde MHz',
 'ui.desperdicio': 'Desperdicio %',
 'ui.diametro_del_alambre_mm': 'Diámetro del alambre (mm)',
 'ui.dimensiones': 'Dimensiones',
 'ui.dimensiones_iniciales_calculadas_plantilla': 'Dimensiones iniciales calculadas (plantilla G3TXQ '
                                                  'escalada).',
 'ui.diseno': 'Diseño',
 'ui.elemento': 'Elemento',
 'ui.elementos_de_soporte': 'Elementos de soporte',
 'ui.elev': 'Elev.°',
 'ui.entorno': 'Entorno',
 'ui.entorno_de_simulacion': 'Entorno de simulación',
 'ui.excitado_mitad_m': 'excitado/mitad (m)',
 'ui.exportar': 'Exportar',
 'ui.f_b_objetivo_db': 'F/B objetivo (dB)',
 'ui.feed_zone_h': 'Longitud de segmento en la zona de alimentación (m)',
 'ui.final_scale': 'Escala final de la malla (1 = nominal)',
 'ui.forma_del_reflector': 'Forma del reflector',
 'ui.gan_dbi': 'Gan. dBi',
 'ui.generar_informe': 'Generar informe',
 'ui.geometria': 'Geometría',
 'ui.graficos': 'Gráficos',
 'ui.guardar_proyecto': 'Guardar proyecto',
 'ui.h_bw2': 'BW<2 (MHz)',
 'ui.h_swrmax': 'ROE max',
 'ui.h_nueva': 'Nueva',
 'ui.h_swrmin': 'ROE min',
 'ui.hasta_mhz': 'Hasta MHz',
 'ui.hay_un_valor_numerico_no_valido': 'Hay un valor numérico no válido.',
 'ui.idioma': 'Idioma',
 'ui.impedancia_de_referencia_ohm': 'Impedancia de referencia (ohm)',
 'ui.informe_final_pdf_lista_de_corte_deck_nec_': 'Informe final (PDF), lista de corte, deck NEC y proyecto',
 'ui.informe_generado': 'Informe generado.',
 'ui.item': 'Ítem',
 'ui.largo_comercial': 'Largo comercial',
 'ui.largo_m': 'Largo (m)',
 'ui.largos_comerciales_disponibles_m_separados': 'Largos comerciales disponibles (m, separados por coma)',
 'ui.lista_de_corte_m': 'Lista de corte (m)',
 'ui.listo': 'Listo.',
 'ui.los_segmentos_por_defecto_son_el_area_de_i': 'Los segmentos por defecto son el área de interés de cada '
                                                  'banda.',
 'ui.los_spreaders_son_tubos_que_se_cortan_a_me': 'Los spreaders son tubos que se cortan a medida',
 'ui.material_y_estructura': 'Material y estructura',
 'ui.mitad_excitada': 'Mitad excitada',
 'ui.motor_nec2c': 'Motor nec2c',
 'ui.no_se_encontro_nec2c_instalelo_apt_install': 'No se encontró nec2c. Instálelo (apt install nec2c) o '
                                                  'indique la ruta.',
 'ui.nucleos_de_cpu_0_auto': 'Núcleos de CPU (0 = auto)',
 'ui.objetivos_de_optimizacion': 'Objetivos de optimización',
 'ui.observaciones': 'Observaciones',
 'ui.optimizando_calidad_s_puede_tardar_varios_': 'Optimizando (calidad %s). Puede tardar varios minutos...',
 'ui.optimizar_dimensiones': 'Optimizar dimensiones',
 'ui.paso_de_apilado_entre_bandas_m': 'Separación mínima / paso de apilado entre bandas (m)',
 'ui.stack_max': 'Separación máxima entre bandas que puede usar el optimizador (m)',
 'ui.peso': 'Peso',
 'ui.plan_de_compra': 'Plan de compra',
 'ui.plans_busy': 'Dibujando las hojas de construcción...',
 'ui.plans_hint': 'Hojas de construcción calculadas con el diseño actual; no necesitan simulación. Van al '
                  'informe PDF y se exportan como hexbeam_plan_NN.png.',
 'ui.poste_central': 'Poste central',
 'ui.primero_simule_u_optimice': 'Primero simule u optimice.',
 'ui.stale_results': 'Los datos de entrada cambiaron después de la última simulación, por lo que los resultados ya no les corresponden. Simule u optimice de nuevo antes de exportar.',
 'ui.proyecto_no_valido': 'No se pudo cargar el archivo de proyecto.',
 'ui.punta_m': 'punta (m)',
 'ui.radio_max_de_la_banda_mas_baja_m_0_auto': 'Radio máx. de la banda más baja (m, 0 = auto)',
 'ui.reflector_m': 'reflector (m)',
 'ui.roe_objetivo': 'ROE objetivo',
 'ui.rollos_de_alambre': 'Rollos de alambre',
 'ui.rollos_de_cuerda': 'Rollos de cuerda',
 'ui.scale': 'Escala',
 'ui.seleccione_al_menos_una_banda': 'Seleccione al menos una banda.',
 'ui.sep_puntas_m': 'sep. puntas (m)',
 'ui.separacion_de_alimentacion_m': 'Separación de alimentación (m)',
 'ui.separacion_minima_entre_planos_m': 'Separación mínima entre planos, modo plano (m)',
 'ui.simulacion_terminada_en_0f_s': 'Simulación terminada en %.0f s.',
 'ui.simulando_la_geometria_actual': 'Simulando la geometría actual...',
 'ui.simular_geometria_actual': 'Simular geometría actual',
 'ui.simular_optimizar': 'Simular / Optimizar',
 'ui.spreaders': 'Spreaders',
 'ui.tab_3d': '3D',
 'ui.terminado': 'Terminado.',
 'ui.tipo_de_suelo': 'Tipo de suelo',
 'ui.tolerancia_de_punta_por_extremo_m': 'Tolerancia de punta por extremo (m)',
 'ui.tramos_m': 'Tramos (m)',
 'ui.usar': 'Usar',
 'ui.view3d_hint': 'Arrastre izquierdo: rotar. Arrastre central: mover. Arrastre derecho o rueda: acercar.',
 'ui.view3d_antenna': 'Antena',
 'ui.view3d_pattern': 'Diagrama',
 'ui.view3d_iso': 'Perspectiva',
 'ui.view3d_top': 'Superior',
 'ui.view3d_front': 'Frente',
 'ui.view3d_side': 'Lateral',
 'ui.view3d_reset': 'Restablecer vista',
 'ui.view3d_no_antenna': 'Calcule la antena para verla en 3D',
 'ui.z_centro_ohm': 'Z centro (ohm)',
 'val.band_range': 'Banda %s: el extremo superior debe ser mayor que el inferior',
 'val.bow': 'El arco del spreader no puede ser negativo',
 'val.feed_gap': 'La separación de alimentación debe ser positiva',
 'val.feed_h': 'La longitud de segmento de la zona de alimentación debe estar entre 5 mm y 200 mm',
 'val.final_scale': 'La escala final de segmentación debe estar entre 1 y 6',
 'val.geom_mode': 'Modo de geometría desconocido',
 'val.hub': 'El plato debe estar al menos 1 m sobre el suelo',
 'val.dup_band': 'Los nombres de banda deben ser únicos: %s',
 'val.jobs': 'El número de núcleos no puede ser negativo',
 'val.nfreq': 'La cantidad de frecuencias debe ser al menos 1',
 'val.swr': 'La ROE objetivo debe ser al menos 1',
 'val.no_band': 'Seleccione al menos una banda',
 'val.pitch': 'La separación mínima (paso de apilado) entre bandas debe ser de al menos 10 mm',
 'val.stack_max': 'La separación máxima entre bandas no puede ser menor que la separación mínima',
 'val.rmax': 'El radio máximo no puede ser negativo',
 'val.seg': 'Se requieren al menos 10 segmentos por longitud de onda',
 'val.sigma': 'La conductividad del alambre debe ser positiva',
 'val.ins': 'El factor de velocidad del aislante debe estar entre 0,5 y 1',
 'val.ground': 'La permitividad del suelo debe ser al menos 1 y su conductividad positiva',
 'val.end_allow': 'El alambre extra por extremo no puede ser negativo',
 'val.hub_offset': 'El desplazamiento del plato (eje del poste a raíz del travesaño) no puede ser negativo',
 'val.pattern_step': 'El paso del diagrama debe dividir 90 grados de forma exacta y ser al menos 1 grado',
 'val.weight': 'Banda %s: el peso debe ser positivo',
 'val.wire_dia': 'El diámetro del alambre debe ser positivo',
 'val.z0': 'La impedancia de referencia debe ser positiva',
 'ui.proyecto': 'Proyecto',
 'proj.title': 'Proyecto',
 'proj.current': 'Proyecto actual: %s',
 'proj.none_current': '(ninguno)',
 'proj.first_run': 'Cree un proyecto para empezar. Todos los parámetros, resultados y ajustes del programa se guardan en él automáticamente.',
 'proj.root': 'Directorio principal',
 'proj.new': 'Nuevo proyecto',
 'proj.switch': 'Cambiar proyecto',
 'proj.no_projects': 'Todavía no hay proyectos en este directorio.',
 'proj.name_title': 'Nuevo proyecto',
 'proj.name_prompt': 'Nombre del proyecto (solo letras, números, _ y -, sin espacios). Es el nombre de su carpeta dentro del directorio principal:',
 'proj.name_invalid': 'Use solo las letras A-Z, los dígitos 0-9, el guion bajo (_) y el guion (-): sin espacios, tildes ni otros símbolos.',
 'proj.name_exists': 'Ya existe un proyecto o una carpeta con ese nombre.',
 'proj.create': 'Crear',
 'proj.busy': 'Espere a que termine el cálculo en curso (o cancélelo) antes de cambiar de proyecto.',
 'proj.load_error': 'No se pudo cargar el proyecto:\n%s',
 'proj.create_error': 'No se pudo crear el proyecto:\n%s',
 'proj.save_error': 'No se pudo guardar el proyecto: %s',
 'proj.no_project': 'No hay ningún proyecto abierto: no se está guardando nada.',
 'proj.result_warn': 'No se pudo leer el resultado guardado y se omitió:\n%s',
 'proj.root_invalid': 'El directorio principal no es válido:\n%s',
 'proj.loaded': 'Proyecto %s cargado.'}

HELP = {'band_hi': 'Frecuencia superior del segmento a optimizar, en MHz. Un segmento más ancho obliga al '
            'optimizador a buscar mayor ancho de banda a costa de ROE mínima en el centro; en 10 m (1 MHz) '
            'conviene cubrir solo la parte que se usa.',
 'band_lo': 'Frecuencia inferior del segmento a optimizar, en MHz. Por defecto es el área de interés de la '
            'banda (por ejemplo CW/digital en 20 m). La ROE se evalúa en varias frecuencias entre este valor '
            'y el superior.',
 'band_name': 'Nombre de la banda (solo informativo). Las bandas predefinidas son 20, 17, 15, 12, 10 y 6 m, '
              'entre otras; se pueden agregar bandas propias con el formulario inferior.',
 'band_use': 'Marca las bandas que la antena debe cubrir. Cada banda activa añade un elemento excitado y un '
             'reflector anidados en los mismos seis brazos. Más bandas implican más interacción entre '
             'elementos y una optimización más lenta; con 5 o más bandas conviene usar calidad «normal» o '
             '«thorough». Una banda marcada después de una optimización recibe sus propias dimensiones '
             'iniciales y se optimiza primero; las bandas ya optimizadas conservan las suyas y al final se '
             'optimiza toda la antena en conjunto. Solo «Calcular dimensiones iniciales» las reinicia.',
 'band_w': 'Peso de la banda en la función objetivo (por defecto 1.0). Un valor mayor hace que el '
           'optimizador priorice esa banda cuando hay compromisos; 0.5 la relaja, 2.0 la privilegia. No '
           'cambia las dimensiones iniciales.',
 'bow': 'Coeficiente c del arco de los brazos de fibra: la altura sube como z = c·r². Los brazos se curvan '
        'hacia arriba por el peso y los tirantes; 0.04 es un valor típico. Con 0 los brazos son rectos. En '
        'modo conforme los alambres siguen esta curva.',
 'custom_band': 'Agrega una banda propia: nombre, frecuencia inferior y superior en MHz, y pulse «+». Útil '
                'para 60 m, 30 m, 6 m o segmentos de aficionado nacionales. La banda se incorpora a la '
                'lista, ordenada por frecuencia, y queda activa para el cálculo.',
 'cuttable': 'Marque si los brazos son tubos que se pueden cortar a medida (aluminio, fibra rígida). Si no, '
             'se supone que se compran enteros (cañas telescópicas) y no se cortan: se elige el largo '
             'comercial mínimo suficiente y se informa el sobrante.',
 'endallow': 'Largo extra por extremo de cada alambre, en metros, para vueltas de fijación, terminales o '
             'nudos. Se suma dos veces al largo de corte de cada tramo (uno por extremo). El largo eléctrico '
             'simulado no cambia; solo la lista de corte.',
 'fb': 'Relación frente/espalda objetivo en dB. El optimizador penaliza los diseños por debajo de este valor '
       'y premia levemente los que lo superan. Un objetivo alto compromete la ROE y el ancho de banda; 12–15 '
       'dB es razonable para un hexbeam.',
 'feedgap': 'Distancia entre los dos terminales de alimentación, en metros. El hueco son dos alambres de '
            'media longitud que se unen en el plano de simetría, con la fuente en el nivel de la banda más '
            'baja; las otras bandas se unen a ellos con alambres verticales del bus. La impedancia depende de este valor: construya la misma separación que se '
            'simuló; típico 0.02–0.05 m.',
 'feedh': 'Longitud de segmento (m) de la zona de alimentación: el hueco de la fuente, los alambres en cono '
          'junto a él y el bus de alimentación vertical. Los segmentos del cono duplican su largo al '
          'alejarse de la alimentación. El valor se reduce junto con la escala de segmentación global, de '
          'modo que la verificación de convergencia también refina la zona de alimentación. Valores menores '
          'dan una impedancia más confiable pero corridas más lentas; 0.03 m es un buen compromiso y 0.015 m '
          'sirve para una verificación final. Rango permitido 0.005-0.2 m.',
 'finalscale': 'Escala de segmentación (1 = nominal) usada por el último pulido de la optimización, los '
               'barridos finales, el deck NEC exportado y como referencia de la verificación de '
               'convergencia. Valores mayores son más lentos (el costo crece aproximadamente con el cubo de '
               'la cantidad de segmentos) pero la impedancia informada depende menos de la malla. 2 es un '
               'buen compromiso; use 3 para confirmar un diseño que la verificación de convergencia marca. '
               'Permitido 1-6.',
 'gclass': 'Tipo de suelo bajo la antena (permitividad y conductividad): desde agua de mar hasta suelo '
           'arenoso seco. Afecta ganancia, ángulo de salida e impedancia, y solo se usa con entorno «real». '
           'Si no lo conoce, «Average» es un compromiso razonable.',
 'geom': 'Geometría de los alambres. Conforme: cada vértice sigue a su spreader arqueado (z = c·r²) más un '
         'desplazamiento de apilado fijo por banda; así se construye un hexbeam real y es lo que simula el '
         'programa. Plana: cada banda queda en un plano horizontal (los alambres necesitan entonces '
         'separadores largos hacia los spreaders).',
 'ground': 'Entorno de simulación. «free» = espacio libre: rápido y sin dependencia de la altura, bueno para '
           'explorar. «real» = suelo con las propiedades elegidas: más lento pero modela ganancia, ángulo de '
           'salida e impedancia reales. La etapa final siempre se afina en el entorno elegido.',
 'hub': 'Altura del plato central sobre el suelo, en metros. Determina el ángulo de salida y la impedancia '
        'en entorno «real». Para DX conviene 0.5–1 λ de la banda más baja; en 20 m, 10 m es una buena '
        'altura.',
 'jobs': 'Cantidad de procesos nec2c en paralelo. 0 = automático (todos los núcleos disponibles). Reduzca el '
         'valor si necesita usar el equipo mientras optimiza; más núcleos acortan el tiempo '
         'de optimización (los candidatos y los barridos largos se ejecutan en paralelo).',
 'lang': 'Idioma de la interfaz y de los informes generados. Los textos están en archivos independientes '
         'dentro de la carpeta i18n (lang_es.py, lang_en.py, lang_it.py); para añadir un idioma, copie uno de ellos como '
         'lang_xx.py y traduzca los valores.',
 'nec2c': 'Ruta del ejecutable nec2c. Déjela vacía para buscarlo en el PATH. En Debian/Ubuntu se instala con '
          '«apt install nec2c»; en otros sistemas se compila desde las fuentes. El botón «...» abre un '
          'selector de archivos.',
 'outdir': 'Carpeta donde se guardan el informe PDF, la lista de corte (CSV), el texto, el deck NEC de la '
           'mejor antena, el proyecto JSON y las imágenes. Se crea si no existe y los archivos existentes '
           'con el mismo nombre se sobrescriben.',
 'pitch': 'Modo conforme: desplazamiento vertical entre los alambres de bandas consecutivas, en metros (la '
          'banda más alta tiene desplazamiento 0). También es el largo de cada tramo del bus de alimentación '
          'vertical que une los elementos excitados. Los hexbeam reales mantienen los alambres de las bandas '
          'a pocos centímetros; el mínimo es 1 cm. Las resonancias cambian mucho con este valor, por eso '
          'conviene volver a optimizar al cambiarlo. Típico 0.03-0.05 m.',
 'stackmax': 'Modo conforme: el optimizador ajusta la separación vertical entre los alambres de cada par de bandas '
              'consecutivas (junto con los largos de los elementos) entre la separación mínima de arriba y este valor, en '
              'metros. Una separación mayor acopla menos las bandas, pero exige puentes de alimentación más largos y '
              'separadores de alambre más altos en los spreaders. Típico 0.08-0.12 m. Igual a la mínima = pila fija.',
 'quality': 'Esfuerzo de búsqueda. fast: 32 puntos globales por banda, 1 pasada conjunta y 1 ronda final '
            '(pocos minutos con 5 bandas). normal: 64 puntos, 2 pasadas y 2 rondas finales. thorough: 120 '
            'puntos, 3 pasadas y 3 rondas finales; puede tardar decenas de minutos. Use «fast» para pruebas '
            'y «normal» o «thorough» para el diseño final.',
 'rmax': 'Radio máximo del hexágono para la banda más baja, en metros (distancia del centro a la punta de '
         'los brazos). 0 = automático (0.18 × λ de la banda más baja). Reducirlo achica la antena pero '
         'degrada ganancia, F/B y ancho de banda; las demás bandas se escalan en proporción.',
 'scale': 'Escala de la interfaz. Use 100 % en un monitor normal y 150–200 % en pantallas de alta densidad '
          '(high-DPI) para que textos, botones y gráficos tengan tamaño legible. Se detecta automáticamente '
          'al iniciar; el valor elegido se recuerda para la próxima vez.',
 'shape': 'Forma del reflector. U (banda ancha, estilo G3TXQ) da mejor ancho de banda y relación F/B pero '
          'requiere mayor radio de giro. W (clásica) es más compacta, con menor ancho de banda y F/B. Elija '
          'W si el radio de giro disponible es limitado.',
 'stock_cord': 'Largos de los rollos de cuerda (Kevlar, dacron o poliéster) que se venden, en metros, '
               'separados por coma. Se usa para los tirantes del poste a los brazos, el perímetro entre '
               'puntas y los separadores de punta; se agrega un 10 % de reserva.',
 'stock_post': 'Largos comerciales del tubo para el poste central, en metros, separados por coma (por '
               'ejemplo 1.5, 2, 3). El plan elige el más corto que cubra el largo calculado del poste (parte '
               'bajo el plato más la parte superior para los tirantes).',
 'stock_sp': 'Largos comerciales de los brazos (spreaders) disponibles en el mercado, en metros, separados '
             'por coma (por ejemplo 4.5, 5, 6). El plan de compra elige el menor que alcance para cada '
             'brazo. Las cañas de fibra telescópicas suelen venderse en 4.5, 5, 6 y 7 m.',
 'stock_wire': 'Largos de los rollos de alambre que se venden, en metros, separados por coma (por ejemplo '
               '25, 50, 100). El plan combina rollos para cubrir todos los cortes con el menor desperdicio '
               'posible, más un 3 % de reserva.',
 'swrt': 'ROE por debajo de la cual el optimizador considera buena una frecuencia. Las que la superan se '
         'penalizan progresivamente. 1.5 es exigente para un haz multibanda; use 2.0 para un diseño más '
         'relajado.',
 'view3d_band': 'Banda cuyo diagrama de radiación se muestra en 3D. La superficie representa la ganancia en '
                'cada dirección (el color indica dBi); la flecha roja marca el frente de la antena. Con el '
                'mouse puede rotar la vista arrastrando y acercar con la rueda. Solo aparecen las bandas '
                'activas del diseño.',
 'fast_ground': 'Solo con suelo real. La etapa B del optimizador (búsqueda conjunta de todas las bandas) usa el '
                'suelo por coeficiente de reflexión (tarjeta NEC GN 0) en lugar del suelo de Sommerfeld: es normalmente más '
                'rápido y casi idéntico si la antena está a más de un cuarto de onda sobre el suelo. El pulido final (etapa C), '
                'los barridos finales, la verificación de convergencia y el deck exportado usan siempre Sommerfeld, así que '
                'todos los números del informe son exactos. Déjelo apagado para las bandas más bajas en un mástil bajo.',
 'wire_dia': 'Diámetro del conductor en mm (sin aislación). Afecta la resonancia, el ancho de banda y las '
             'pérdidas; 2.0 mm (≈12 AWG) es un valor habitual. Un alambre más grueso aumenta el ancho de '
             'banda pero también el peso colgado de los brazos.',
 'wire_preset': 'Material y aislación del alambre. Fija la conductividad usada por nec2c (carga LD 5) y el '
                'factor de acortamiento por aislante: un cable aislado resuena más corto que uno desnudo, '
                'por eso la lista de corte lo compensa. Cobre esmaltado o PVC delgado dan factores cercanos '
                'a 0.99.',
 'z0': 'Impedancia de referencia en ohmios para calcular la ROE: la del cable o del balun (50 Ω típico, 75 Ω '
       'si alimenta con un transformador). El optimizador buscará la resonancia con impedancia cercana a '
       'este valor.',
 'zstep': 'Solo modo plano: separación vertical mínima entre los planos de bandas consecutivas, en metros. '
          'Evita que los alambres de bandas distintas se toquen; típico 0.05–0.15 m.'}
