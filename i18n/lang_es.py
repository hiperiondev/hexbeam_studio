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
 'bld.p_cord_note': '%.1f m necesarios (+10 %% de reserva): tirantes %.1f m, perímetro %.1f m, separadores '
                    '%.1f m',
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
                     '%.3f m con arranque desde las dimensiones actuales',
 'opt.l_conv': 'Verificación de convergencia de la segmentación',
 'opt.l_conv_warn': 'La banda %s NO converge con la segmentación (dZ %.1f %%, cambio de ROE %.2f): tome el '
                    'resultado como aproximado',
 'opt.l_final': 'Barrido final de la estructura completa',
 'opt.l_global': 'Banda %s: puntaje %.3f  ra=%.3f rr=%.3f yt=%.3f gap=%.3f dz=%.3f',
 'opt.l_ground': 'Suelo real: %s, plato a %.1f m',
 'opt.l_joint': 'Etapa %s %s: puntaje %.3f -> %.3f  ra=%.3f rr=%.3f yt=%.3f gap=%.3f dz=%.3f',
 'opt.l_start': 'Simulando %d bandas con %d procesos en paralelo',
 'opt.l_sweep': 'Banda %s: %.3f-%.3f MHz, %d + %d frecuencias',
 'opt.l_warm': 'Arranque desde las dimensiones actuales',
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
 'rep.6_planos_por_banda_cotas_en_metros': '6. Planos por banda (cotas en metros)',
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
                  'optimice de nuevo con arranque desde las dimensiones actuales, o confirme con otro '
                  'solver, y ajuste la antena en el lugar.',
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
 'rep.excitado_cada_mitad': 'excitado (cada mitad)',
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
 'rep.punta_a_punta_3f_0_06_de_nudos': 'punta a punta %.3f + 0.06 de nudos',
 'rep.punta_a_punta_3f_m_nudos': 'punta a punta %.3f m + nudos',
 'rep.punta_s2': 'punta (S2)',
 'rep.punta_s5': 'punta (S5)',
 'rep.punto': 'Punto',
 'rep.radio_de_giro': 'Radio de giro',
 'rep.reflector': 'reflector',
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
                  'optimice de nuevo con arranque desde las dimensiones actuales, o confirme con otro '
                  'solver, y ajuste la antena en el lugar.',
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
 'ui.arranque_desde_dimensiones_actuales': 'Partir de las dimensiones actuales',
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
 'val.z0': 'La impedancia de referencia debe ser positiva'}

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
             '«thorough».',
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
 'warm': 'Inicia la optimización con las dimensiones actuales del proyecto (por ejemplo tras cargar un '
         'diseño guardado) en lugar de la plantilla empírica. Se omite la búsqueda global y solo se hace el '
         'refinamiento local.',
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
