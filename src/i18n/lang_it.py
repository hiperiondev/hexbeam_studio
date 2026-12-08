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

"""Italian texts for Hexbeam Studio.

STRINGS: UI and report texts by key. HELP: tooltip texts (max 1024 chars each).
To add a language copy this file as lang_xx.py (xx = ISO code) and translate the values.
"""

NAME = "Italiano"

STRINGS = {
    "bld.cord": "Cordino di sostegno dalla cima del palo allo spreader",
    "bld.cord_note": "fissato al %.0f %% del raggio (%.2f m dal palo), include 0.30 m di nodi",
    "bld.csv_band": "banda",
    "bld.csv_item": "elemento",
    "bld.csv_note": "nota",
    "bld.csv_qty": "qtà",
    "bld.driven_half": "Metà dell'elemento alimentato",
    "bld.hw_choke": "Choke di modo comune nel punto di alimentazione",
    "bld.hw_choke_note": "circa 2.5 m di coassiale avvolti in 7 spire coprono 20-10 m, 3 m per 40-10 m",
    "bld.hw_guides": "Guidafili / clip sugli spreader",
    "bld.hw_guides_note": "uno per ogni punto di fissaggio del filo",
    "bld.hw_hub": "Piastra del mozzo (esagonale) per sei spreader",
    "bld.hw_hub_note": "radice dello spreader spostata di %.0f mm dall'asse del palo",
    "bld.hw_terminals": "Capicorda ad anello / fascette alle estremità dei fili",
    "bld.hw_terminals_note": "2 metà alimentate x 2 estremità + 2 estremità del riflettore per banda",
    "bld.hw_ubolts": "Staffe a U o fascette stringitubo per gli spreader",
    "bld.hw_ubolts_note": "2 per spreader",
    "bld.joined": "%.2f m (x%d giuntati)",
    "bld.jumper": "Ponticello del bus di alimentazione",
    "bld.jumper_note": "filo verticale tra punti di alimentazione adiacenti, lunghezza NEC %.3f m",
    "bld.legs": "tratti %s m",
    "bld.needs_joint": "ogni pezzo richiede una giunzione: %.2f m",
    "bld.note_ins": "Fattore di isolamento applicato alle lunghezze di taglio: %.3f (%s).",
    "bld.note_marks": "I segni sugli spreader sono misurati dall'estremità INTERNA del tubo (quella dentro "
                      "il morsetto del mozzo).",
    "bld.note_planes": "I valori «standoff» indicano l'altezza di ogni filo sopra (+) o sotto (-) lo spreader "
                       "arcuato nel suo punto di fissaggio. Gli elementi alimentati di tutte le bande sono "
                       "collegati in parallelo tramite i ponticelli verticali del bus di alimentazione della "
                       "lista di taglio; i riflettori sono flottanti.",
    "bld.note_trim": "Le dimensioni derivano da un modello NEC-2 della struttura completa (tutte le bande, "
                     "fili nudi, bus di alimentazione incluso). Le antenne reali richiedono una taratura "
                     "finale (tipicamente 1-2 %) con un analizzatore d'antenna.",
    "bld.one_per_bar": "1 pezzo da %.3f m per barra",
    "bld.p_cord": "Cordino (Kevlar / dacron / poliestere)",
    "bld.p_cord_note": "%.1f m necessari (+10 %% di scorta): sostegno %.1f m, perimetro %.1f m, cordini di punta %.1f m",
    "bld.p_post": "Palo centrale",
    "bld.p_spreaders": "Spreader",
    "bld.p_wire": "Filo dell'elemento %.1f mm",
    "bld.p_wire_note": "%.1f m di tagli + 3 %% di scorta",
    "bld.perimeter": "Cordino perimetrale tra le punte degli spreader",
    "bld.perimeter_note": "lato dell'esagono = raggio esterno + 0.25 m di nodi",
    "bld.post": "Palo centrale (tubo di alluminio)",
    "bld.post_note": "0.20 m sotto la piastra del mozzo, parte superiore %.2f m sopra di essa",
    "bld.reflector": "Riflettore",
    "bld.roll": "rotolo da %.0f m",
    "bld.spacer": "Cordino distanziatore delle punte",
    "bld.spacer_note": "da punta a punta %.3f m + 0.06 m di nodi",
    "plan.s5_tie_note": "A*, D*: legatura di ogni cordino di punta su S2 e S5. Il cordino continua sulla stessa retta dell'ultimo tratto del suo filo fino allo spreader (non è perpendicolare al tubo); il segno è misurato come se il tubo fosse dritto, seguendo la curva.",
    "plan.s5_tie_title": "Legature dei cordini di punta su S2 e S5",
    "plan.sb_leg_t": "legatura: segno in mm",
    "rep.cuerda_punta_nota": "lungo la retta del filo fino allo spreader; lunghezza retta %.3f m + nodi",
    "rep.h_cuerda_reflector": "Cordino punta riflettore: segno (m) / lunghezza (m)",
    "rep.h_cuerda_excitado": "Cordino punta alimentato: segno (m) / lunghezza (m)",
    "rep.marcas_cuerdas_punta": "Legature dei cordini di punta su S2/S5 (il cordino prolunga il filo fino allo spreader)",
    "plan.s5_tipcord": "cordino %s",
    "plan.sb_tie": "legatura cordino",
    "plan.s8_r_r": "riflettore",
    "plan.s8_r_d": "alimentato",
    "plan.s8_c_spacer_r": "Cordino punta riflettore (x2)",
    "plan.sb_w_tipr": "Cordino di punta del riflettore",
    "plan.sb_w_tipd": "Cordino di punta dell'alimentato",
    "bld.tipcord_note": "prolunga il filo fino allo spreader: lunghezza rettilinea %.3f m + 0.06 m di nodi; segno %.0f mm",
    "bld.tipcord_r": "Cordino di punta del riflettore",
    "bld.tipcord_d": "Cordino di punta dell'alimentato",
    "bld.spreader": "Spreader (braccio in fibra di vetro)",
    "bld.spreader_note": "lunghezza con %.2f m dentro il morsetto del mozzo e %.2f m oltre il filo più esterno",
    "cli.bad_band": "Banda/e sconosciuta/e: %s. Bande note: %s",
    "cli.bad_custom": 'Valore --custom-band "%s" non valido (atteso NOME:FLO:FHI)',
    "cli.bands_ignored": "--bands e --custom-band vengono ignorati con --load (si usano le bande del progetto)",
    "cli.done": "fatto: %s",
    "cli.figures": "figure...",
    "cli.load_failed": "Impossibile caricare %s: %s",
    "cli.no_nec": "nec2c non trovato. Installarlo (apt install nec2c) oppure indicare --nec2c PERCORSO.",
    "cli.pdf": "PDF...",
    "cli.pdf_failed": "PDF non riuscito: %s",
    "cli.pdf_missing": "PDF non scritto (reportlab è installato? pip install reportlab)",
    "fig.imp": "Impedenza",
    "fig.pareto": "Pareto",
    "fig.pat": "Diagrammi",
    "fig.plans": "Disegni",
    "fig.side": "Vista laterale",
    "fig.swr": "ROS",
    "fig.top": "Vista dall'alto",
    "opt.cancelled": "Annullato dall'utente",
    "opt.err_geom": "Geometria non valida: %s",
    "opt.err_nec": "nec2c non trovato",
    "opt.err_sim": "Simulazione non riuscita: %s",
    "opt.gclass.Average": "Media",
    "opt.gclass.Good": "Buona",
    "opt.gclass.Poor": "Scarsa",
    "opt.gclass.Sea water": "Acqua di mare",
    "opt.geom.conformal": "Conforme (i fili seguono gli spreader)",
    "opt.geom.flat": "Piana (un piano per banda)",
    "opt.ground.free": "Spazio libero",
    "opt.ground.real": "Terreno reale",
    "opt.l_bound": "Banda %s: %s è al suo limite %s",
    "opt.l_bound_hint": "Suggerimento: l'ottimo è limitato dal raggio massimo; provare un raggio massimo di "
                        "%.3f m e ottimizzare di nuovo (le dimensioni attuali sono il punto di partenza)",
    "opt.l_conv": "Verifica di convergenza della segmentazione",
    "opt.l_conv_warn": "La banda %s NON è convergente con la segmentazione (dZ %.1f %%, variazione ROS %.2f): "
                       "considerare il risultato approssimato",
    "opt.l_final": "Scansione finale della struttura completa",
    "opt.l_global": "Banda %s: punteggio %.3f  ra=%.3f rr=%.3f yt=%.3f gap=%.3f dz=%.3f",
    "opt.l_ground": "Terreno reale: %s, mozzo a %.1f m",
    "opt.l_joint": "Fase %s %s: punteggio %.3f -> %.3f  ra=%.3f rr=%.3f yt=%.3f gap=%.3f dz=%.3f",
    "opt.l_kept": "Tutte le bande sono già state ottimizzate: si parte dalle loro dimensioni attuali",
    "opt.l_phase_all": "Parte 2: ottimizzazione finale dell'antenna completa",
    "opt.l_phase_new": "Parte 1: bande nuove (%s); le altre bande mantengono le loro dimensioni",
    "opt.l_start": "Simulazione di %d bande con %d processi paralleli",
    "opt.l_sweep": "Banda %s: %.3f-%.3f MHz, %d + %d frequenze",
    "opt.lower": "inferiore",
    "opt.p_conv": "Verifica di convergenza",
    "opt.p_done": "Completato",
    "opt.p_final": "Scansione finale e verifica di convergenza",
    "opt.p_global": "Banda %s: ricerca globale (%d candidati)",
    "opt.p_joint": "Fase %s: regolazione di %s",
    "opt.p_refine": "Banda %s: affinamento %d/%d",
    "opt.p_sweep": "Scansione",
    "opt.quality.fast": "Rapida",
    "opt.quality.normal": "Normale",
    "opt.quality.thorough": "Approfondita",
    "opt.shape.U": "U (larga banda)",
    "opt.shape.W": "W (classica)",
    "opt.upper": "superiore",
    "opt.wire.Aluminium": "Alluminio",
    "opt.wire.Copper bare": "Rame nudo",
    "opt.wire.Copper, thick PVC / PE": "Rame, PVC / PE spesso",
    "opt.wire.Copper, thin PVC": "Rame, PVC sottile",
    "opt.wire.Copper-clad steel (CCS)": "Acciaio ramato (CCS)",
    "opt.wire.Stainless steel": "Acciaio inox",
    "plan.band": "Banda",
    "plan.front": "fronte",
    "plan.front_view": "Vista frontale (guardando l'antenna da davanti)",
    "plan.half_note": "è mostrata una metà: l'altra è la sua immagine speculare",
    "plan.k_no": "N.",
    "plan.k_part": "Componente",
    "plan.k_qty": "Qtà",
    "plan.k_sheet": "Foglio",
    "plan.k_size": "Misura / lunghezza di taglio (mm)",
    "plan.key_title": "Elenco dei componenti",
    "plan.p_bus": "Ponticello del bus di alimentazione (lunghezza di taglio; due tra livelli consecutivi)",
    "plan.p_coax": "Cavo coassiale di alimentazione con choke di modo comune 1:1",
    "plan.p_coax_sz": "collegato al livello di alimentazione più basso",
    "plan.p_cord": "Cordino di sostegno dalla cima del palo allo spreader (lunghezza di taglio)",
    "plan.p_driven": "Filo dell'elemento alimentato (due metà per banda)",
    "plan.p_guides": "Guidafili / clip sugli spreader",
    "plan.p_guides_sz": "uno per ogni punto di fissaggio del filo",
    "plan.p_hub": "Piastra del mozzo con morsetti per gli spreader (2 staffe a U per spreader)",
    "plan.p_hub_sz": "radice a %s dall'asse del palo",
    "plan.p_perimeter": "Cordino perimetrale tra le punte degli spreader (lunghezza di taglio)",
    "plan.p_post": "Palo centrale con morsetti di alimentazione e occhielli",
    "plan.p_refl": "Filo del riflettore (uno per banda)",
    "plan.p_spacer": "Cordino di punta: prolunga ogni filo fino allo spreader (quattro per banda)",
    "plan.p_spreader": "Spreader (braccio in fibra di vetro) con guidafili",
    "plan.post": "palo",
    "plan.ref_many": "Fogli %s",
    "plan.ref_one": "Foglio %s",
    "plan.s1_sub": "Vista in pianta e vista frontale dell'antenna completa con tutte le bande. I numeri nei "
                   "cerchi rimandano all'elenco dei componenti qui sotto e i fogli successivi dettagliano "
                   "ogni componente. Tutte le quote sono in millimetri e derivano dal progetto calcolato.",
    "plan.s1_title": "Assemblaggio generale ed elenco dei componenti",
    "plan.s2_c_cords": "Legare un cordino dall'occhiello in cima al palo a ogni spreader, al segno del "
                       "cordino.",
    "plan.s2_c_feed": "Unire i livelli con i ponticelli del bus, collegare il coassiale e avvolgere il "
                      "choke.",
    "plan.s2_c_frame": "Legare i cordini perimetrali, poi controllare i lati e le diagonali dell'esagono.",
    "plan.s2_c_hub": "Fissare la piastra e le coppie di morsetti di alimentazione sul palo alle altezze "
                     "indicate.",
    "plan.s2_c_marks": "Segnare sui sei tubi le posizioni dei fili secondo la tabella prima di montare "
                       "qualsiasi cosa.",
    "plan.s2_c_raise": "Sollevare l'antenna, misurare il ROS su ogni banda e accorciare in modo uguale i "
                       "fili alimentati.",
    "plan.s2_c_spreaders": "Bloccare i sei tubi nel mozzo, a 60° l'uno dall'altro, con S1 e S6 verso il "
                           "fronte.",
    "plan.s2_c_tips": "Legare i cordini di punta (ognuno prolunga il suo filo fino al segno sullo spreader) e realizzare le estremità dei fili.",
    "plan.s2_c_wires": "Montare i fili di ogni banda, dalla frequenza più bassa alla più alta, nei "
                       "guidafili.",
    "plan.s2_sub": "I nove passi nell'ordine in cui conviene farli, ciascuno con il foglio che ne dà le "
                   "misure. Seguire i numeri: ogni passo lascia il lavoro pronto per il successivo.",
    "plan.s2_t_cords": "Cordini di sostegno",
    "plan.s2_t_feed": "Bus di alimentazione e choke",
    "plan.s2_t_frame": "Squadrare il telaio",
    "plan.s2_t_hub": "Mozzo e palo",
    "plan.s2_t_marks": "Segnare gli spreader",
    "plan.s2_t_raise": "Sollevare, controllare, rifinire",
    "plan.s2_t_spreaders": "Montare gli spreader",
    "plan.s2_t_tips": "Cordini di punta ed estremità",
    "plan.s2_t_wires": "Fili, prima i più lunghi",
    "plan.s2_title": "Sequenza di costruzione",
    "plan.s3_c_front": "Anteriore",
    "plan.s3_c_rear": "Posteriore",
    "plan.s3_c_side": "Laterale",
    "plan.s3_first": "primo segno del filo a %s",
    "plan.s3_h1": "Fissare la piastra del mozzo al palo all'altezza indicata nel foglio 4.",
    "plan.s3_h2": "Bloccare ogni tubo con due staffe a U entro i suoi %s mm di morsetto, con l'estremità "
                  "interna verso il palo.",
    "plan.s3_h3": "Disporre i tubi a 60° l'uno dall'altro con S1 e S6 rivolti verso il fronte dell'antenna.",
    "plan.s3_h4": "Se il mozzo tiene i tubi in modo diverso, mantenere come riferimento i raggi orizzontali "
                  "del foglio 5 e la disposizione a 60°.",
    "plan.s3_h_chart": "Tabella (foglio 5)",
    "plan.s3_h_len": "Tubo (mm)",
    "plan.s3_h_pts": "Punti del filo sul tubo",
    "plan.s3_how": "Come montare il mozzo",
    "plan.s3_inner": "estremità interna (segno 0)",
    "plan.s3_parts": "Minuteria del mozzo",
    "plan.s3_plan": "Disposizione delle sei sedi, viste dall'alto",
    "plan.s3_plan_note": "Cerchio tratteggiato: le radici degli spreader, a %s mm dall'asse del palo. I sei "
                         "tubi sono a 60° l'uno dall'altro; gli azimut sono misurati dal fronte.",
    "plan.s3_r_front": "B: vertice dell'elemento alimentato",
    "plan.s3_r_rear": "E: gomito del riflettore",
    "plan.s3_r_side": "A: estremità dell'alimentato; D: estremità del riflettore",
    "plan.s3_roles": "Quali segni vanno su ogni spreader",
    "plan.s3_root": "radice dello spreader",
    "plan.s3_seat": "Sede di un tubo spreader (scala reale lungo il tubo)",
    "plan.s3_seat_note": "Il tubo poggia nel morsetto dall'estremità interna fino alla radice dello "
                         "spreader. L'asse del palo cade a %s mm dall'estremità interna, il morsetto è lungo "
                         "%s mm e la radice è %s mm più avanti dell'asse lungo il tubo. Lo spessore del tubo "
                         "disegnato è generico: usare il proprio tubo.",
    "plan.s3_sub": "Come ogni tubo spreader si appoggia al mozzo: lunghezza del morsetto, posizione "
                   "dell'asse del palo e della radice dello spreader, e la disposizione angolare delle sei "
                   "sedi vista dall'alto.",
    "plan.s3_title": "Piastra del mozzo e sedi degli spreader",
    "plan.s3_ubolts": "staffe a U dentro il morsetto",
    "plan.s4_b1": "Fissare la piastra del mozzo al palo all'altezza indicata e montare una coppia di "
                  "morsetti per banda alle altezze della tabella.",
    "plan.s4_b2": "Mantenere i due morsetti di ogni coppia ai lati opposti del palo, a %s mm di distanza "
                  "(distanza di alimentazione).",
    "plan.s4_b3": "Unire i morsetti di livelli consecutivi con i ponticelli, uno per lato, così che ogni "
                  "banda sia alimentata in parallelo.",
    "plan.s4_b4": "Collegare conduttore centrale e calza del coassiale al livello più basso, uno per lato.",
    "plan.s4_b5": "Avvolgere il choke di modo comune nel coassiale, subito sotto il palo: %s.",
    "plan.s4_build": "Come si costruisce",
    "plan.s4_cap": "occhielli dei cordini",
    "plan.s4_choke": "choke 1:1 (spire di coassiale)",
    "plan.s4_coax": "verso il ricetrasmettitore",
    "plan.s4_front": "Vista frontale del palo",
    "plan.s4_h_jump": "ponticello: lunghezza → taglio",
    "plan.s4_h_z": "z (mm)",
    "plan.s4_h_zb": "dal piede del palo",
    "plan.s4_hubplate": "piastra del mozzo\n(z = 0)",
    "plan.s4_levels": "Livelli di alimentazione e ponticelli del bus",
    "plan.s4_levels_note": "Taglio = lunghezza x %.3f (fattore di velocità del filo) + 2 x %s mm per i "
                           "morsetti.",
    "plan.s4_plan": "Morsetti di alimentazione, visti dall'alto",
    "plan.s4_plan_note": "Ingrandito e non in scala. Ogni metà alimentata parte dal proprio morsetto verso "
                         "lo spreader anteriore più vicino; i due morsetti sono separati dalla distanza di "
                         "alimentazione.",
    "plan.s4_ruler": "altezza sopra la piastra",
    "plan.s4_sub": "Vista frontale del palo con una coppia di morsetti di alimentazione per banda, "
                   "all'altezza del punto di alimentazione di quella banda. I morsetti sono uniti da brevi "
                   "ponticelli che formano un bus verticale e il coassiale si collega al livello più basso. "
                   "Le altezze sono misurate verso l'alto dalla piastra del mozzo.",
    "plan.s4_title": "Palo centrale e bus di alimentazione",
    "plan.s5_axis": "asse del palo",
    "plan.s5_clamp": "nel morsetto",
    "plan.s5_cord": "cordino",
    "plan.s5_cordnote": "Fissaggio del cordino di sostegno su ogni spreader: segno %s mm, a un raggio di %s "
                        "mm. Il cordino perimetrale si lega all'estremità di ogni spreader.",
    "plan.s5_free": "estremità libera",
    "plan.s5_front": "Spreader anteriori S1 e S6: vertice dell'elemento alimentato",
    "plan.s5_g_front": "Anteriori S1, S6",
    "plan.s5_g_rear": "Posteriori S3, S4",
    "plan.s5_g_side_d": "Laterali S2, S5: estremità alim.",
    "plan.s5_g_side_r": "Laterali S2, S5: estremità rifl.",
    "plan.s5_h_mark": "segno",
    "plan.s5_h_off": "distanz.",
    "plan.s5_h_rad": "raggio",
    "plan.s5_how": "Come leggere la tabella",
    "plan.s5_len": "tubo %s",
    "plan.s5_n1": "segno: distanza lungo il tubo dall'estremità interna al centro del guidafilo.",
    "plan.s5_n2": "raggio: distanza orizzontale dall'asse del palo a quello stesso punto sull'antenna "
                  "montata; usarlo come controllo nel montaggio del telaio (foglio 7).",
    "plan.s5_n3": "distanz.: altezza del filo sopra (+) o sotto (-) il tubo in quel punto; usare un "
                  "guidafilo o distanziale di quell'altezza.",
    "plan.s5_n4": "L'asse del palo cade al segno %s mm (lunghezza del morsetto %s mm meno i %s mm tra l'asse "
                  "del palo e la radice dello spreader). Se il mozzo tiene i tubi in modo diverso, usare le "
                  "colonne del raggio come riferimento: non dipendono dal mozzo.",
    "plan.s5_rear": "Spreader posteriori S3 e S4: gomiti del riflettore",
    "plan.s5_side": "Spreader laterali S2 e S5: estremità dell'elemento alimentato (D) e del riflettore (R)",
    "plan.s5_sub": "Segnare ogni tubo spreader con le posizioni qui sotto prima di montare qualsiasi cosa. "
                   "Tutte le distanze sono misurate lungo il tubo dall'estremità INTERNA (quella che sta nel "
                   "morsetto del mozzo). La stessa tabella vale per gli spreader dello stesso tipo sui due "
                   "lati dell'antenna.",
    "plan.s5_table": "Segni, raggi di controllo e distanziamenti (mm)",
    "plan.s5_title": "Tabella dei segni sugli spreader",
    "plan.s6_bow": "Profilo di curvatura da controllare sullo spreader montato",
    "plan.s6_bow_note": "Altezza = %s x raggio al quadrato (raggio e altezza in metri). Con i cordini "
                        "legati, misurare l'altezza del tubo sopra il piano del mozzo a questi raggi.",
    "plan.s6_c_perim": "Cordino perimetrale",
    "plan.s6_c_support": "Cordino di sostegno",
    "plan.s6_c_total": "Totale",
    "plan.s6_cords": "Lunghezze di taglio dei cordini",
    "plan.s6_cut_note": "Cordino di sostegno: lunghezza retta %s mm più %s mm per i nodi. Cordino "
                        "perimetrale: lato dell'esagono %s mm più %s mm per i nodi.",
    "plan.s6_eye": "occhiello",
    "plan.s6_f1": "Legare ogni cordino di sostegno a un occhiello in cima al palo con un nodo bulino o un "
                  "giro e due mezzi colli.",
    "plan.s6_f2": "Legare l'altra estremità allo spreader al segno %s mm (il segno \"cordino\" del foglio "
                  "5).",
    "plan.s6_f3": "Regolare finché ogni estremità di spreader è %s mm sopra il piano del mozzo e le sei "
                  "estremità sono a livello.",
    "plan.s6_f4": "Poi legare il cordino perimetrale da un'estremità all'altra su tutto il contorno; "
                  "mantiene il telaio esagonale.",
    "plan.s6_fit": "Come montare i cordini",
    "plan.s6_h_cut": "taglio (mm)",
    "plan.s6_h_m": "segno (mm)",
    "plan.s6_h_part": "Cordino",
    "plan.s6_h_qty": "Qtà",
    "plan.s6_h_r": "raggio (mm)",
    "plan.s6_h_z": "altezza (mm)",
    "plan.s6_plane": "piano del mozzo",
    "plan.s6_spreader": "spreader curvo",
    "plan.s6_sub": "Vista laterale di uno spreader con il suo cordino di sostegno, il profilo di curvatura "
                   "che il tubo deve assumere e le lunghezze di taglio dei cordini di sostegno e "
                   "perimetrale. I sei spreader sono identici.",
    "plan.s6_tie": "attacco del cordino",
    "plan.s6_tip": "estremità: cordino perimetrale",
    "plan.s6_title": "Cordini di sostegno e curvatura degli spreader",
    "plan.s6_view": "Vista laterale (spreader S2 o S5 nel piano del disegno)",
    "plan.s6_view_note": "Il cordino di sostegno va dall'occhiello in cima al palo allo spreader al %s %% "
                         "del raggio dell'estremità. Quote: le distanze orizzontali sono misurate dall'asse "
                         "del palo, le altezze dal piano del mozzo.",
    "plan.s7_checks": "Controlli di squadra (da estremità a estremità, mm)",
    "plan.s7_ck_long": "Diagonale lunga",
    "plan.s7_ck_note": "I sei lati devono essere uguali e così le tre diagonali lunghe: conta più che le "
                       "coppie siano uguali del valore assoluto. Misurare le estremità sul piano "
                       "orizzontale.",
    "plan.s7_ck_perim": "Cordino perimetrale (taglio)",
    "plan.s7_ck_short": "Diagonale corta",
    "plan.s7_ck_side": "Lato dell'esagono",
    "plan.s7_ck_tip": "Altezza dell'estremità sopra il mozzo",
    "plan.s7_h1": "Montare il telaio a terra con il palo disteso o tenuto in verticale, e disporre i sei "
                  "spreader a 60° l'uno dall'altro.",
    "plan.s7_h2": "Misurare i sei lati e le tre diagonali lunghe; spostare le estremità finché le coppie "
                  "uguali coincidono.",
    "plan.s7_h3": "Legare i cordini perimetrali in quella posizione, poi controllare le altezze delle "
                  "estremità del foglio 6.",
    "plan.s7_h_az": "azimut",
    "plan.s7_h_check": "Controllo",
    "plan.s7_h_fx": "avanti",
    "plan.s7_h_hz": "altezza",
    "plan.s7_h_len": "mm",
    "plan.s7_h_ly": "sinistra",
    "plan.s7_h_pairs": "Spreader",
    "plan.s7_h_sp": "Spreader",
    "plan.s7_how": "Come squadrare il telaio",
    "plan.s7_leg_cord": "attacco del cordino di sostegno",
    "plan.s7_leg_ring": "cerchi tratteggiati: raggio degli attacchi dei cordini e delle estremità",
    "plan.s7_sub": "Vista in pianta del telaio con i sei spreader, i punti di attacco dei cordini di "
                   "sostegno e dei cordini perimetrali, e le distanze da misurare sul telaio montato per "
                   "essere certi che sia un esagono regolare.",
    "plan.s7_tips": "Posizione delle estremità dall'asse del palo (mm)",
    "plan.s7_tips_note": "Il fronte è +X (verso l'alto nella vista in pianta) e la sinistra è +Y. Usare "
                         "queste coordinate per tracciare il telaio a terra con il palo nell'origine.",
    "plan.s7_title": "Tracciatura del telaio e controlli di squadra",
    "plan.s7_view": "Vista in pianta del telaio",
    "plan.s8_all": "Elenco di taglio del filo dell'intera antenna (mm; totale in metri)",
    "plan.s8_all_note": "Filo totale da tagliare %.1f m; acquistare il %d %% in più per gli sfridi (vedere "
                        "l'elenco d'acquisto del rapporto).",
    "plan.s8_c_driven": "Metà alimentata (x2)",
    "plan.s8_c_jump": "Ponticello del bus in su (x2)",
    "plan.s8_c_refl": "Riflettore (x1)",
    "plan.s8_c_spacer": "Cordino punta alimentato (x2)",
    "plan.s8_c_total": "Filo (m)",
    "plan.s8_end": "Estremità del filo (non in scala)",
    "plan.s8_end_note": "Ogni estremità del filo supera di %s mm il suo punto del piano e si ripiega attorno "
                        "al morsetto o al guidafilo; le lunghezze di taglio lo includono già (lunghezza del "
                        "modello x %.3f + 2 estremità).",
    "plan.s8_h_cut": "taglio",
    "plan.s8_h_kn": "nodi",
    "plan.s8_h_l": "lunghezza retta",
    "plan.s8_notes": "Note sulle quote",
    "plan.s8_sp_note": "Taglio = lunghezza retta + 60 mm di nodi, in millimetri. Il segno è la distanza dall'estremità interna del tubo al punto di legatura, misurata come se lo spreader fosse dritto (seguendo la curva).",
    "plan.s8_spacer_l": "cordino di punta",
    "plan.s8_spacers": "Cordini di punta (quattro per banda)",
    "plan.s8_stack": "Distanziamenti dei fili al vertice anteriore (scala reale delle altezze)",
    "plan.s8_stack_note": "Altezza del filo di ogni banda sopra (+) o sotto (-) il tubo nel punto B. Gli "
                          "altri punti sono nella tabella dei segni del foglio 5. Usare guidafili o "
                          "distanziali che tengano ogni filo alla sua altezza.",
    "plan.s8_sub": "Dettagli dei cordini di punta, dei distanziamenti e delle estremità del filo, con l'elenco di taglio di tutti i fili e cordini dell'antenna in un'unica tabella.",
    "plan.s8_tail": "ripiegato e legato",
    "plan.s8_tip": "Estremità di uno spreader laterale (pianta, non in scala)",
    "plan.s8_tip_note": "L'estremità A dell'alimentato e l'estremità D del riflettore sono legate ciascuna con il proprio cordino, che segue la stessa retta dell'ultimo tratto del filo fino allo spreader (non è perpendicolare al tubo). In ogni punto di legatura è indicato il segno in mm dall'estremità interna del tubo, misurato come se fosse dritto (seguendo la curva).",
    "plan.s8_title": "Dettagli ed elenco di taglio completo",
    "plan.s8_to_leg": "verso il punto successivo",
    "plan.s8_tube": "asse del tubo",
    "plan.s8_vertex": "punto del piano",
    "plan.sb_cut": "Elenco di taglio",
    "plan.sb_cut_note": "Taglio = lunghezza del modello x %.3f + 2 x %s mm. La lunghezza del modello è la somma dei tratti disegnati in pianta; il taglio di ogni cordino di punta è la sua lunghezza retta più 60 mm di nodi.",
    "plan.sb_h_cutl": "taglio (mm)",
    "plan.sb_h_nec": "modello (mm)",
    "plan.sb_h_pt": "Punto",
    "plan.sb_h_sp": "Spreader",
    "plan.sb_h_wire": "Filo",
    "plan.sb_how": "Come montare questa banda",
    "plan.sb_leg_d": "elemento alimentato (due metà)",
    "plan.sb_leg_r": "riflettore",
    "plan.sb_leg_s": "cordino di punta",
    "plan.sb_n1": "Montare le bande dalla frequenza più bassa alla più alta: questa è la banda %d di %d.",
    "plan.sb_n2": "S2 e S5 portano le estremità A e D, S1 e S6 i vertici B, S3 e S4 i gomiti E del "
                  "riflettore; il filo passa in un guidafilo in ogni punto.",
    "plan.sb_n3": "Tagliare secondo l'elenco e tenere il filo lungo: la rifinitura finale è di solito 1-2 %% "
                  "di una metà alimentata (da %s a %s mm). Accorciare entrambe le metà in modo uguale con un "
                  "analizzatore d'antenna.",
    "plan.sb_n4": "Legare per ultimi i cordini di punta: ognuno segue la retta del suo filo fino allo spreader e si lega al segno indicato in pianta.",
    "plan.sb_points": "Punti sugli spreader",
    "plan.sb_points_note": "Segni come nel foglio 5 (lungo il tubo, dall'estremità interna, misurati come se fosse dritto seguendo la curva); il raggio è la distanza orizzontale dall'asse del palo. C e C' sono i morsetti di alimentazione, z è la loro altezza sopra il mozzo; F esiste solo in un riflettore a W. Le righe A* e D* sono le legature dei cordini di punta.",
    "plan.sb_post": "palo",
    "plan.sb_sub": "Intervallo di progetto %.3f-%.3f MHz. Banda %d di %d nell'ordine di installazione (prima "
                   "i fili più lunghi). Vista in pianta con la lunghezza di ogni tratto, la posizione di "
                   "ogni punto sugli spreader e le lunghezze di taglio.",
    "plan.sb_title": "Piano dei fili: banda dei %s",
    "plan.sb_view": "Vista in pianta dei fili dei %s",
    "plan.sb_w_driven": "Metà alimentata (A-B-C)",
    "plan.sb_w_jump": "Ponticello del bus verso %s",
    "plan.sb_w_refl": "Riflettore (da D a D')",
    "plan.sb_w_spacer": "Cordino distanziatore",
    "plan.see_bands": "lunghezze di taglio nei fogli di ogni banda",
    "plan.see_details": "lunghezze di taglio nell'ultimo foglio",
    "plan.tb_ref": "Scala",
    "plan.tb_ref_value": "reale in ogni vista (varia per foglio)",
    "plan.tb_sheet": "Foglio",
    "plan.tb_title": "Disegno",
    "plan.tb_units": "Unità",
    "plan.turn_r": "raggio di rotazione",
    "plan.use_assembly": "Vista generale ed elenco dei componenti: controllare di avere tutti i pezzi e "
                         "vedere come si incastrano.",
    "plan.use_band": "Tagliare e montare i fili di questa banda: ogni tratto, i punti sugli spreader e le "
                     "lunghezze di taglio.",
    "plan.use_cords": "Tagliare i cordini di sostegno e controllare la curvatura degli spreader.",
    "plan.use_details": "Dettagli dei cordini di punta, delle distanze e dei capi dei fili, con l'elenco di taglio dell'intera antenna.",
    "plan.use_frame": "Tracciare l'esagono a terra e squadrarlo con le misure indicate.",
    "plan.use_hub": "Preparare il mozzo e le sei sedi degli spreader prima di ogni altra cosa.",
    "plan.use_marks": "Segnare ogni tubo spreader: stampare questo foglio e tenerlo sul banco di lavoro.",
    "plan.use_post": "Tagliare il palo centrale, montare i morsetti di alimentazione, cablare il bus e "
                     "avvolgere il choke.",
    "plan.use_sequence": "Ordine di montaggio in nove piccoli disegni; tenerlo a portata di mano durante la "
                         "costruzione.",
    "plt.elev": "elev.",
    "plt.front": "fronte",
    "plt.in_segment": "ROS nel segmento min/max:",
    "plt.post": "Palo",
    "plt.side_sub": "Spreader arcuati (z = %.2f·r²), fili delle bande e palo centrale; altezza totale del "
                    "palo %.2f m",
    "plt.side_title": "Vista laterale",
    "plt.vswr": "ROS",
    "rep.10_notas_de_ajuste_y_referencias": "10. Note di taratura e riferimenti",
    "rep.1_rendimiento_simulado_por_banda": "1. Prestazioni simulate per banda",
    "rep.2_dimensiones_completas_del_elemento_radia": "2. Dimensioni complete dell'elemento radiante",
    "rep.3_lista_de_corte_del_alambre_y_cuerdas_de_": "3. Lista di taglio del filo e dei cordini delle punte",
    "rep.4_marcas_sobre_los_spreaders": "4. Segni sugli spreader",
    "rep.5_elementos_de_soporte_y_compra": "5. Elementi di supporto e acquisti",
    "rep.6_construction_drawings": "6. Disegni costruttivi (quote in millimetri)",
    "rep.7_impedancia_y_diagramas_de_radiacion": "7. Impedenza e diagrammi di radiazione",
    "rep.8_busqueda_de_dimensiones_frente_de_pareto": "8. Ricerca delle dimensioni (fronte di Pareto)",
    "rep.9_verificacion_de_convergencia_de_la_segme": "9. Verifica di convergenza della segmentazione",
    "rep.alambre_total_cortes": "Filo totale (tagli)",
    "rep.alambre_total_de_corte_1f_m_marque_el_cent": "Filo totale da tagliare: <b>%.1f m</b>. Segnare con del "
                                                      "nastro il centro del riflettore e ogni punto di vertice "
                                                      "prima del montaggio; tendere gli elementi fino a "
                                                      "renderli rettilinei tra i punti di fissaggio.",
    "rep.alimentacion": "punto di alimentazione",
    "rep.altura_m": "Altezza (m)",
    "rep.alturas_de_los_puntos_de_alimentacion_sobr": "Altezze dei punti di alimentazione sopra la piastra "
                                                      "del mozzo",
    "rep.antena_hexbeam_multibanda": "Antenna Hexbeam multibanda",
    "rep.azimut": "azimut",
    "rep.band_heading": "%s  -  da %.3f a %.3f MHz",
    "rep.bandas": "Bande",
    "rep.bounds": "Parametri su un limite di ricerca",
    "rep.bw_vswr_lt_2_mhz": "BW ROS&lt;2 nel segmento (MHz)",
    "rep.cada_punto_es_una_geometria_simulada_con_n": "Ogni punto è una geometria simulata con nec2c. I cerchi "
                                                      "rossi sono candidati non dominati (ROS medio più basso, "
                                                      "F/B e guadagno più alti); la stella è il progetto "
                                                      "finale.",
    "rep.centro_poste": "centro palo",
    "rep.conv_warn": "ATTENZIONE: almeno una banda non è convergente con la segmentazione, quindi la sua "
                     "impedenza e la sua risonanza dipendono dalla mesh. Aumentare la scala finale della mesh "
                     "(per esempio a 3) e ottimizzare di nuovo (le dimensioni attuali sono il punto di partenza), "
                     "oppure confermare con un secondo risolutore, e tarare l'antenna sul posto.",
    "rep.cuerda_separadora_de_puntas": "Cordino distanziatore delle punte ",
    "rep.desde_la_base_del_poste_m": "Dalla base del palo (m)",
    "rep.desperdicio": "Scarto",
    "rep.detalle": "Dettaglio",
    "rep.diseno_final": "progetto finale",
    "rep.distancias_medidas_a_lo_largo_del_spreader": "Distanze lungo lo spreader dalla sua estremità INTERNA "
                                                      "(quella dentro il morsetto del mozzo). «Standoff» è la "
                                                      "differenza di altezza tra il filo e lo spreader "
                                                      "arcuato nel punto di fissaggio: positivo = il filo "
                                                      "passa sopra lo spreader, negativo = sotto (usare un "
                                                      "cordino corto o un distanziatore di quella "
                                                      "lunghezza).",
    "rep.el_plano_de_tierra_la_altura_y_los_objetos": "Il terreno, l'altezza e gli oggetti vicini spostano la "
                                                      "risonanza; la simulazione usa l'ambiente indicato "
                                                      "nella sezione di panoramica.",
    "rep.el_vswr_se_calcula_respecto_de_0f_ohm_dire": "Il ROS è riferito a %.0f ohm direttamente nel punto di "
                                                      "alimentazione comune (tutti gli elementi alimentati "
                                                      "collegati in parallelo sul palo centrale). Guadagno, "
                                                      "angolo di partenza e F/B sono dati al centro del "
                                                      "segmento; il picco è interpolato tra i campioni del "
                                                      "diagramma. F/B è la media, sulle elevazioni entro 10 "
                                                      "gradi dall'angolo di partenza, del lobo principale di "
                                                      "ogni taglio di elevazione rispetto alla direzione "
                                                      "opposta; il peggior F/R è il caso peggiore entro +-60 "
                                                      "gradi dal retro a qualsiasi elevazione.",
    "rep.elev": "TOA (°)",
    "rep.elevacion": "elevazione",
    "rep.engine_text": "nec2c (NEC-2, metodo dei momenti), %.0f seg/lambda x %.1f, %d simulazioni",
    "rep.entorno_simulado": "Ambiente simulato",
    "rep.espacio_libre": "spazio libero",
    "rep.estado": "Stato",
    "rep.excitado": "Alimentato ",
    "rep.excitado_total_por_mitad": "Alimentato: totale per metà",
    "rep.f_r_peor_db": "peggior F/R (dB)",
    "rep.frente": "fronte",
    "rep.frente_de_pareto": "Fronte di Pareto",
    "rep.gan_dbi": "Guadagno (dBi)",
    "rep.h_dv": "dROS",
    "rep.h_dz": "dZ %",
    "rep.h_swr_minmax": "ROS min/max",
    "rep.h_vswr": "ROS",
    "rep.herrajes_y_varios": "Minuteria e varie",
    "rep.informe_de_diseno_simulacion_y_construccio": "Rapporto di progetto, simulazione e costruzione",
    "rep.la_otra_mitad_del_excitado_s5_s6_es_la_ima": "L'altra metà dell'elemento alimentato (S5/S6) è "
                                                      "l'immagine speculare: stessi valori con il segno di Y "
                                                      "invertito. Il punto di alimentazione si trova a Y = "
                                                      "+-%.0f mm dall'asse del palo.",
    "rep.largo_de_cada_spreader": "Lunghezza dello spreader",
    "rep.largo_de_corte_m": "Lunghezza di taglio (m)",
    "rep.largo_de_corte_mm": "Lunghezza di taglio (mm)",
    "rep.largo_mm": "Lunghezza (mm)",
    "rep.largo_nec_m": "NEC (m)",
    "rep.largo_nec_m_2": "Lunghezza NEC (m)",
    "rep.las_bandas_cercanas_12_m_y_10_m_17_m_y_15_": "Le bande vicine (12 m e 10 m, 17 m e 15 m) "
                                                      "interagiscono: tarare prima la banda più bassa (la più "
                                                      "esterna), poi quelle più alte.",
    "rep.limits": "Non modellati: la linea di alimentazione, eventuali balun o choke, il dielettrico di "
                  "spreader e cordini, e gli oggetti vicini. I fili simulati sono le lunghezze elettriche: "
                  "lunghezza di taglio = lunghezza NEC x fattore di isolamento + 2 x margine di estremità, "
                  "dove i margini si avvolgono attorno ai terminali e sono elettricamente inattivi.",
    "rep.material": "Materiale",
    "rep.material_fmt": "%s, %.1f mm, sigma %.2e S/m, fattore di isolamento %.3f",
    "rep.mida_con_un_analizador_de_antena_en_el_con": "Misurare con un analizzatore d'antenna sul connettore "
                                                     "del choke installato e all'altezza di esercizio; "
                                                     "accorciare o allungare tutti gli elementi di una banda "
                                                     "nella stessa proporzione.",
    "rep.motor": "Motore",
    "rep.pagina": "Pagina",
    "rep.plan_de_compra_largos_comerciales_configur": "Piano di acquisto (lunghezze commerciali configurate)",
    "rep.plan_de_cortes": "Piano di taglio",
    "rep.plans_conv1": "Le unità sono millimetri salvo diversa indicazione del foglio; il filo totale è dato "
                       "in metri.",
    "rep.plans_conv2": "Segno: distanza lungo il tubo spreader dall'estremità INTERNA, quella dentro il "
                       "morsetto del mozzo. Raggio: distanza orizzontale dall'asse del palo allo stesso "
                       "punto dell'antenna montata, per verificare il telaio.",
    "rep.plans_conv3": "Distanza (stand-off): altezza del filo sopra (+) o sotto (-) l'asse del tubo curvato "
                       "nel suo punto di fissaggio.",
    "rep.plans_conv4": "Colori: ogni banda mantiene il suo colore su tutti i fogli. Le linee continue sono "
                       "elementi alimentati, quelle tratteggiate sono riflettori e quelle marroni sono "
                       "cordini.",
    "rep.plans_conv5": "Punti: A punta dell'elemento alimentato, B suo vertice, C morsetti di alimentazione "
                       "sul palo, D punta del riflettore, E gomito del riflettore, F centro di un riflettore "
                       "a W; le lettere con apice appartengono alla metà speculare.",
    "rep.plans_conv6": "Leggere i numeri, non misurare la carta: i fogli sono scalati alla pagina e le viste "
                       "marcate 'non in scala' sono schematiche. Le antenne reali richiedono una rifinitura "
                       "finale dell'1-2 % con un analizzatore d'antenna.",
    "rep.plans_conv_title": "Convenzioni dei disegni",
    "rep.plans_h_drawing": "Disegno",
    "rep.plans_h_sheet": "Foglio",
    "rep.plans_h_use": "A cosa serve",
    "rep.plans_intro": "I %d fogli seguenti sono i disegni costruttivi di questa antenna. Tutte le quote "
                       "sono calcolate dal progetto di questo rapporto (lo stesso modello che è stato "
                       "simulato), quindi i fogli si possono stampare in A4 e usare sul banco di lavoro. "
                       "Seguire l'ordine dell'indice: prima mozzo, palo e telaio, poi i fili banda per "
                       "banda, e finire con l'elenco di taglio.",
    "rep.plans_layout": "I fogli seguono l'impostazione dei disegni di hexbeam pubblicati e dei manuali dei "
                        "kit (vista generale, elenco dei componenti, dettaglio del mozzo, piano dei fili per "
                        "banda ed elenco di taglio), quindi si possono confrontare con essi: il Broadband "
                        "Hexbeam di G3TXQ e i manuali di montaggio dei kit commerciali.",
    "rep.punta_a_punta_3f_0_06_de_nudos": "da punta a punta %.3f + 0.06 di nodi",
    "rep.punta_a_punta_3f_m_nudos": "da punta a punta %.3f m + nodi",
    "rep.punta_s2": "punta (S2)",
    "rep.punta_s5": "punta (S5)",
    "rep.punto": "Punto",
    "rep.radio_de_giro": "Raggio di rotazione",
    "rep.reflector_2": "Riflettore",
    "rep.reflector_3": "Riflettore ",
    "rep.reflector_total": "Riflettore: totale",
    "rep.refs": "Rif.: G3TXQ, 'Broadband Hexbeam' (AntennaX, 2007); N1HXA, Hexbeam (Communications Quarterly, "
                "1996); note sull'hexbeam di W1GQL; antenna a W riflessa di DL7IO; NEC-2 (Burke e Poggio, "
                "LLNL).",
    "rep.revisar": "VERIFICARE",
    "rep.rodilla_s3": "ginocchio (S3)",
    "rep.rodilla_s4": "ginocchio (S4)",
    "rep.roe_medio": "ROS medio",
    "rep.s1_s6_30_vertice_excitado": "S1/S6 (+-30°): vertice alimentato",
    "rep.s2_s5_90_punta_excitado": "S2/S5 (+-90°): punta alimentata",
    "rep.s2_s5_punta_reflector": "S2/S5: punta del riflettore",
    "rep.s3_s4_150_rodilla_reflector": "S3/S4 (+-150°): ginocchio del riflettore",
    "rep.segmento_mhz": "Segmento (MHz)",
    "rep.separacion_de_puntas_excitado_reflector_3f": "<b>Distanza tra le punte</b> (alimentato - riflettore): "
                                                      "%.3f m &nbsp;|&nbsp; <b>Raggi</b>: vertice alimentato "
                                                      "%.3f m, ginocchio del riflettore %.3f m, punta %.3f m "
                                                      "&nbsp;|&nbsp; <b>Scostamento di impilamento</b> "
                                                      "%.3f m.",
    "rep.sistema_de_coordenadas_m_origen_en_el_eje_": "Coordinate (m): origine sull'asse del palo, +X verso "
                                                      "il fronte (lobo principale), +Y a sinistra guardando "
                                                      "verso il fronte, Z verso l'alto dalla piastra del "
                                                      "mozzo. Gli spreader puntano a +30, +90, +150, -150, "
                                                      "-90 e -30 gradi (da S1 a S6). Z è l'altezza di ogni "
                                                      "vertice (arco dello spreader più lo scostamento di "
                                                      "impilamento della banda). Lunghezze: «NEC» è la "
                                                      "lunghezza elettrica simulata; «taglio» include il "
                                                      "margine di estremità (%.0f mm per estremità) e il "
                                                      "fattore di isolamento (%.3f).",
    "rep.soporte_cm": "Standoff (cm)",
    "rep.tierra_s_eps_0f_sigma_4f_s_m_hub_a_1f_m": "Terreno %s (eps %.0f, sigma %.4f S/m), mozzo a %.1f m",
    "rep.tramo": "Tratto",
    "rep.u_banda_ancha": "U (larga banda)",
    "rep.un_cambio_pequeno_al_aumentar_los_segmento": "L'intera struttura viene simulata di nuovo a 1.5 e 2 "
                                                      "volte la scala di segmentazione finale, i cui "
                                                      "risultati sono quelli riportati sopra; anche i "
                                                      "segmenti della zona di alimentazione si riducono. Una "
                                                      "banda supera la verifica quando l'impedenza centrale "
                                                      "varia meno del 10 % (rispetto al maggiore tra |Z| e "
                                                      "l'impedenza di riferimento) e il ROS ai bordi e al "
                                                      "centro della banda meno di 0.2. Una banda che non la "
                                                      "supera ha una risonanza dipendente dalla mesh: "
                                                      "confermarla sul posto.",
    "rep.un_choke_de_modo_comun_1_1_en_el_punto_de_": "Un choke di modo comune 1:1 nel punto di alimentazione "
                                                      "è indispensabile.",
    "rep.vertice_s1": "vertice (S1)",
    "rep.vista_superior_linea_continua_excitado_tra": "Vista dall'alto (continua: elemento alimentato, "
                                                      "tratteggiata: riflettore)",
    "rep.w_clasica": "W (classica)",
    "rep.z_basis": "Z (mesh riportata)",
    "rep.z_seg2": "Z (mesh più fine)",
    "txt.bound_item": "  %-4s %s (%s)",
    "txt.bounds": "Parametri su un limite di ricerca (l'ottimo potrebbe trovarsi oltre):",
    "txt.check": "VERIFICARE",
    "txt.conv": "Convergenza %-4s dZ=%5.1f %%  dROS=%.2f  ROS %.2f -> %.2f  %s",
    "txt.conv_warn": "ATTENZIONE: almeno una banda non è convergente con la segmentazione, quindi la sua "
                     "impedenza e la sua risonanza dipendono dalla mesh. Aumentare la scala finale della mesh "
                     "(per esempio a 3) e ottimizzare di nuovo (le dimensioni attuali sono il punto di partenza), "
                     "oppure confermare con un secondo risolutore, e tarare l'antenna sul posto.",
    "txt.cutlist": "LISTA DI TAGLIO (metri)",
    "txt.env_free": "Ambiente: spazio libero",
    "txt.env_real": "Ambiente: terreno reale (%s: eps=%.0f, sigma=%.4f), altezza del mozzo %.1f m",
    "txt.geom": "Geometria: %s, distanza minima tra le bande %.0f mm, gap di alimentazione %.0f mm, segmento "
                "della zona di alimentazione %.0f mm",
    "txt.stack": "Distanza tra le bande dopo l'ottimizzazione (mm, fino alla banda superiore successiva): %s",
    "txt.h_band": "Banda",
    "txt.h_bw2": "BW<2",
    "txt.h_cut": "Taglio",
    "txt.h_element": "Elemento",
    "txt.h_gain": "Guadagno",
    "txt.h_qty": "Qtà",
    "txt.h_segment": "Segmento MHz",
    "txt.h_swrmax": "ROSmax",
    "txt.h_swrmin": "ROSmin",
    "txt.h_toa": "TOA",
    "txt.h_zc": "Z centro",
    "txt.hardware": "MINUTERIA",
    "txt.notes": "NOTE",
    "txt.purchase": "PIANO DI ACQUISTO",
    "txt.shape": "Forma del riflettore: %s   arco c=%.3f   raggio di rotazione %.2f m",
    "txt.supports": "ELEMENTI DI SUPPORTO",
    "txt.title": "HEXBEAM STUDIO - rapporto di progetto  (%s)",
    "txt.waste": "scarto",
    "txt.wire": "Filo: %.2f mm, %s (sigma %.2e S/m, fattore di isolamento %.3f)",
    "ui.abrir_carpeta": "Apri cartella",
    "ui.alambre_del_elemento": "Filo dell'elemento",
    "ui.altura_del_plato_sobre_el_suelo_m": "Altezza del mozzo dal suolo (m)",
    "ui.arco_del_spreader_c_z_cr2": "Arco dello spreader c (z = c·r²)",
    "ui.dims_kept": "Le dimensioni ottimizzate sono state conservate, ma la valutazione finale è fallita. Simulare la geometria attuale per vederne i risultati.",
    "ui.fast_ground": "Modello di terreno più rapido nella ricerca dell'ottimizzatore (fase B)",
    "ui.aun_no_hay_datos_para_este_grafico": "Non ci sono ancora dati per questo grafico.",
    "ui.band": "Banda",
    "ui.banda": "Banda",
    "ui.banda_no_valida": "Banda non valida.",
    "ui.banda_propia_nombre_mhz": "Banda personalizzata (nome, MHz):",
    "ui.bandas_a_cubrir": "Bande da coprire",
    "ui.calcular_dimensiones_iniciales": "Calcola le dimensioni iniziali",
    "ui.calculo_simulacion_nec2c_y_construccion": "progetto, simulazione nec2c e costruzione",
    "ui.calculo_terminado_d_simulaciones_0f_s": "Terminato: %d simulazioni, %.0f s.",
    "ui.calidad_de_la_busqueda": "Qualità della ricerca",
    "ui.cancelar": "Annulla",
    "ui.cant": "Qtà",
    "ui.cargar_proyecto": "Carica progetto",
    "ui.construccion": "Costruzione",
    "ui.conv_warn": "Non convergente con la segmentazione: %s (vedere la tabella di convergenza)",
    "ui.corte_m": "Taglio (m)",
    "ui.cortes_detalle": "Tagli / dettaglio",
    "ui.cuerda_separadora_de_puntas": "Cordino distanziatore delle punte",
    "ui.desde_mhz": "Da MHz",
    "ui.desperdicio": "Scarto %",
    "ui.diametro_del_alambre_mm": "Diametro del filo (mm)",
    "ui.dimensiones": "Dimensioni",
    "ui.dimensiones_iniciales_calculadas_plantilla": "Dimensioni iniziali calcolate (modello G3TXQ in scala).",
    "ui.diseno": "Progetto",
    "ui.elemento": "Elemento",
    "ui.elementos_de_soporte": "Elementi di supporto",
    "ui.elev": "TOA °",
    "ui.entorno": "Ambiente",
    "ui.entorno_de_simulacion": "Ambiente di simulazione",
    "ui.excitado_mitad_m": "alimentato/metà (m)",
    "ui.exportar": "Esporta",
    "ui.f_b_objetivo_db": "Obiettivo F/B (dB)",
    "ui.feed_zone_h": "Lunghezza del segmento della zona di alimentazione (m)",
    "ui.final_scale": "Scala finale della mesh (1 = nominale)",
    "ui.forma_del_reflector": "Forma del riflettore",
    "ui.gan_dbi": "Guadagno dBi",
    "ui.generar_informe": "Genera rapporto",
    "ui.geometria": "Geometria",
    "ui.graficos": "Grafici",
    "ui.guardar_proyecto": "Salva progetto",
    "ui.h_bw2": "BW<2 (MHz)",
    "ui.h_swrmax": "ROS max",
    "ui.h_nueva": "Nuova",
    "ui.h_swrmin": "ROS min",
    "ui.hasta_mhz": "A MHz",
    "ui.hay_un_valor_numerico_no_valido": "C'è un valore numerico non valido.",
    "ui.idioma": "Lingua",
    "ui.impedancia_de_referencia_ohm": "Impedenza di riferimento (ohm)",
    "ui.informe_final_pdf_lista_de_corte_deck_nec_": "Rapporto finale (PDF), lista di taglio, deck NEC e "
                                                     "progetto",
    "ui.informe_generado": "Rapporto generato.",
    "ui.item": "Voce",
    "ui.largo_comercial": "Lunghezza commerciale",
    "ui.largo_m": "Lunghezza (m)",
    "ui.largos_comerciales_disponibles_m_separados": "Lunghezze commerciali disponibili (m, separate da "
                                                     "virgola)",
    "ui.lista_de_corte_m": "Lista di taglio (m)",
    "ui.listo": "Pronto.",
    "ui.los_segmentos_por_defecto_son_el_area_de_i": "I segmenti predefiniti sono l'area di interesse di ogni "
                                                    "banda.",
    "ui.los_spreaders_son_tubos_que_se_cortan_a_me": "Gli spreader sono tubi che si possono tagliare su misura",
    "ui.material_y_estructura": "Materiale e struttura",
    "ui.mitad_excitada": "Metà alimentata",
    "ui.motor_nec2c": "Motore nec2c",
    "ui.no_se_encontro_nec2c_instalelo_apt_install": "nec2c non trovato. Installarlo (apt install nec2c) "
                                                     "oppure indicarne il percorso.",
    "ui.nucleos_de_cpu_0_auto": "Processi CPU (0 = auto)",
    "ui.objetivos_de_optimizacion": "Obiettivi di ottimizzazione",
    "ui.observaciones": "Note",
    "ui.optimizando_calidad_s_puede_tardar_varios_": "Ottimizzazione in corso (qualità %s). Può richiedere "
                                                     "diversi minuti...",
    "ui.optimizar_dimensiones": "Ottimizza le dimensioni",
    "ui.paso_de_apilado_entre_bandas_m": "Distanza minima tra le bande / passo di impilamento (m)",
    "ui.stack_max": "Distanza massima tra le bande utilizzabile dall'ottimizzatore (m)",
    "ui.peso": "Peso",
    "ui.plan_de_compra": "Piano di acquisto",
    "ui.plans_busy": "Disegno dei fogli costruttivi in corso...",
    "ui.plans_hint": "Fogli costruttivi calcolati con il progetto attuale; non richiedono simulazione. Vanno "
                     "nel rapporto PDF e si esportano come hexbeam_plan_NN.png.",
    "ui.poste_central": "Palo centrale",
    "ui.primero_simule_u_optimice": "Simulare o ottimizzare prima.",
    "ui.stale_results": "I dati di ingresso sono cambiati dopo l'ultima simulazione, quindi i risultati non li riguardano più. Simulare o ottimizzare di nuovo prima di esportare.",
    "ui.proyecto_no_valido": "Impossibile caricare il file di progetto.",
    "ui.punta_m": "punta (m)",
    "ui.radio_max_de_la_banda_mas_baja_m_0_auto": "Raggio max, banda più bassa (m, 0 = auto)",
    "ui.reflector_m": "riflettore (m)",
    "ui.roe_objetivo": "ROS obiettivo",
    "ui.rollos_de_alambre": "Rotoli di filo",
    "ui.rollos_de_cuerda": "Rotoli di cordino",
    "ui.scale": "Scala",
    "ui.seleccione_al_menos_una_banda": "Selezionare almeno una banda.",
    "ui.sep_puntas_m": "gap punte (m)",
    "ui.separacion_de_alimentacion_m": "Gap di alimentazione (m)",
    "ui.separacion_minima_entre_planos_m": "Distanza min. tra i piani, modo piano (m)",
    "ui.simulacion_terminada_en_0f_s": "Simulazione terminata in %.0f s.",
    "ui.simulando_la_geometria_actual": "Simulazione della geometria attuale...",
    "ui.simular_geometria_actual": "Simula la geometria attuale",
    "ui.simular_optimizar": "Simula / Ottimizza",
    "ui.spreaders": "Spreader",
    "ui.tab_3d": "3D",
    "ui.terminado": "Terminato.",
    "ui.tipo_de_suelo": "Classe di terreno",
    "ui.tolerancia_de_punta_por_extremo_m": "Margine per estremità del filo (m)",
    "ui.tramos_m": "Tratti (m)",
    "ui.usar": "Usa",
    "ui.view3d_hint": "Trascinamento sinistro: ruota. Trascinamento centrale: sposta. Trascinamento destro o "
                      "rotella: zoom.",
    "ui.view3d_antenna": "Antenna",
    "ui.view3d_pattern": "Diagramma",
    "ui.view3d_iso": "Prospettiva",
    "ui.view3d_top": "Alto",
    "ui.view3d_front": "Fronte",
    "ui.view3d_side": "Lato",
    "ui.view3d_reset": "Ripristina vista",
    "ui.view3d_no_antenna": "Calcolare l'antenna per vederla in 3D",
    "ui.z_centro_ohm": "Z centro (ohm)",
    "val.band_range": "Banda %s: il limite superiore deve essere maggiore di quello inferiore",
    "val.bow": "L'arco dello spreader non può essere negativo",
    "val.feed_gap": "Il gap di alimentazione deve essere positivo",
    "val.feed_h": "La lunghezza del segmento della zona di alimentazione deve essere tra 5 mm e 200 mm",
    "val.final_scale": "La scala di segmentazione finale deve essere tra 1 e 6",
    "val.geom_mode": "Modo di geometria sconosciuto",
    "val.hub": "Il mozzo deve trovarsi ad almeno 1 m dal suolo",
    "val.dup_band": "I nomi delle bande devono essere univoci: %s",
    "val.jobs": "Il numero di core CPU non può essere negativo",
    "val.nfreq": "Il numero di frequenze deve essere almeno 1",
    "val.swr": "Il ROS obiettivo deve essere almeno 1",
    "val.no_band": "Selezionare almeno una banda",
    "val.pitch": "La distanza minima tra le bande (passo di impilamento) deve essere di almeno 10 mm",
    "val.stack_max": "La distanza massima tra le bande non deve essere minore della distanza minima",
    "val.rmax": "Il raggio massimo non può essere negativo",
    "val.seg": "Sono richiesti almeno 10 segmenti per lunghezza d'onda",
    "val.sigma": "La conducibilità del filo deve essere positiva",
    "val.ins": "Il fattore di velocità dell'isolamento deve essere tra 0.5 e 1",
    "val.ground": "La permittività del terreno deve essere almeno 1 e la sua conducibilità positiva",
    "val.end_allow": "Il filo in più per estremità non può essere negativo",
    "val.hub_offset": "Lo scostamento del mozzo (dall'asse del palo alla radice dello spreader) non può "
                      "essere negativo",
    "val.pattern_step": "Il passo del diagramma deve dividere esattamente 90 gradi ed essere di almeno 1 "
                        "grado",
    "val.weight": "Banda %s: il peso deve essere positivo",
    "val.wire_dia": "Il diametro del filo deve essere positivo",
    "val.z0": "L'impedenza di riferimento deve essere positiva",
 'ui.proyecto': 'Progetto',
 'proj.title': 'Progetto',
 'proj.current': 'Progetto attuale: %s',
 'proj.none_current': '(nessuno)',
 'proj.first_run': 'Crea un progetto per iniziare. Tutti i parametri, i risultati e le impostazioni del programma vengono salvati al suo interno in automatico.',
 'proj.root': 'Cartella principale',
 'proj.new': 'Nuovo progetto',
 'proj.switch': 'Cambia progetto',
 'proj.no_projects': 'Non ci sono ancora progetti in questa cartella.',
 'proj.name_title': 'Nuovo progetto',
 'proj.name_prompt': 'Nome del progetto (solo lettere, cifre, _ e -, senza spazi). È il nome della sua cartella dentro la cartella principale:',
 'proj.name_invalid': 'Usa solo le lettere A-Z, le cifre 0-9, il trattino basso (_) e il trattino (-): niente spazi, accenti o altri simboli.',
 'proj.name_exists': 'Esiste già un progetto o una cartella con questo nome.',
 'proj.create': 'Crea',
 'proj.busy': 'Attendi la fine del calcolo in corso (o annullalo) prima di cambiare progetto.',
 'proj.load_error': 'Impossibile caricare il progetto:\n%s',
 'proj.create_error': 'Impossibile creare il progetto:\n%s',
 'proj.save_error': 'Impossibile salvare il progetto: %s',
 'proj.no_project': 'Nessun progetto aperto: non viene salvato nulla.',
 'proj.result_warn': 'Impossibile leggere il risultato salvato; è stato omesso:\n%s',
 'proj.root_invalid': 'La cartella principale non è valida:\n%s',
 'proj.loaded': 'Progetto %s caricato.'}

HELP = {
    "band_hi": "Limite superiore del segmento da ottimizzare, in MHz. Un segmento più largo costringe "
               "l'ottimizzatore a cercare più banda a scapito del ROS minimo al centro; sui 10 m (1 MHz) "
               "coprire solo la parte che si usa davvero.",
    "band_lo": "Limite inferiore del segmento da ottimizzare, in MHz. Per impostazione predefinita è l'area "
               "di interesse della banda (per esempio CW/digitale sui 20 m). Il ROS viene valutato a diverse "
               "frequenze tra questo valore e il limite superiore.",
    "band_name": "Nome della banda (informativo). I preset includono tra le altre i 20, 17, 15, 12, 10 e 6 m; "
                 "si possono aggiungere bande personalizzate con il modulo qui sotto.",
    "band_use": "Spuntare le bande che l'antenna deve coprire. Ogni banda attiva aggiunge un elemento "
                "alimentato e un riflettore annidati sugli stessi sei spreader. Più bande significano più "
                "interazione tra gli elementi e un'ottimizzazione più lenta; con 5 o più bande usare la "
                "qualità «normale» o «approfondita». Una banda spuntata dopo un'ottimizzazione riceve le "
                "proprie dimensioni iniziali e viene ottimizzata per prima; le bande già ottimizzate mantengono "
                "le loro e alla fine si ottimizza l'intera antenna insieme. Solo «Calcola le dimensioni iniziali» "
                "le azzera.",
    "band_w": "Peso della banda nella funzione obiettivo (predefinito 1.0). Un valore più alto fa sì che "
              "l'ottimizzatore favorisca quella banda nei compromessi; 0.5 la rilassa, 2.0 la favorisce. "
              "Non modifica le dimensioni iniziali.",
    "bow": "Coefficiente c dell'arco dello spreader in fibra di vetro: l'altezza cresce come z = c·r². Gli "
           "spreader si curvano verso l'alto sotto il peso e i cordini di sostegno; 0.04 è un valore tipico. "
           "Con 0 gli spreader sono piatti. In modo conforme i fili seguono questa curva.",
    "custom_band": "Aggiungere una banda personalizzata: nome, frequenza inferiore e superiore in MHz, poi "
                   "premere «+». Utile per 60 m, 30 m, 6 m o segmenti amatoriali nazionali. La banda viene "
                   "aggiunta all'elenco, ordinata per frequenza, e diventa attiva per il calcolo.",
    "cuttable": "Spuntare se gli spreader sono tubi che si possono tagliare su misura (alluminio, fibra di "
                "vetro rigida). In caso contrario si presume che vengano acquistati interi (canne "
                "telescopiche) e non tagliati: si sceglie la lunghezza commerciale minima sufficiente e si "
                "indica l'eccedenza.",
    "endallow": "Lunghezza extra per estremità del filo, in metri, per spire di fissaggio, terminali o nodi. "
                "Viene aggiunta due volte a ogni lunghezza di taglio (una per estremità). La lunghezza "
                "elettrica simulata non cambia; cambia solo la lista di taglio.",
    "fb": "Rapporto fronte/retro obiettivo in dB. L'ottimizzatore penalizza i progetti sotto questo valore e "
          "premia leggermente quelli sopra. Un obiettivo alto compromette ROS e larghezza di banda; 12–15 dB "
          "è ragionevole per un hexbeam.",
    "feedgap": "Distanza tra i due terminali di alimentazione, in metri. Il gap è formato da due fili di "
               "mezza lunghezza che si incontrano sul piano di simmetria, con la sorgente al livello della "
               "banda più bassa; le altre bande sono unite a essi da fili verticali del bus. L'impedenza "
               "dipende da questo valore, quindi costruire lo stesso gap simulato; tipicamente 0.02–0.05 m.",
    "feedh": "Lunghezza del segmento (m) della zona di alimentazione: il gap della sorgente, i fili rastremati "
             "adiacenti e il bus verticale di alimentazione. I segmenti della rastremazione raddoppiano di "
             "lunghezza allontanandosi dall'alimentazione. Il valore si riduce insieme alla scala globale di "
             "segmentazione, quindi la verifica di convergenza affina anche la zona di alimentazione. Valori "
             "più piccoli danno un'impedenza più affidabile ma esecuzioni più lente; 0.03 m è un buon "
             "compromesso e 0.015 m è utile per una verifica finale. Intervallo ammesso 0.005-0.2 m.",
    "finalscale": "Scala di segmentazione (1 = numero nominale di segmenti per lunghezza d'onda del progetto) "
                  "usata dall'ultima rifinitura dell'ottimizzazione, dalle scansioni finali, dal deck NEC "
                  "esportato e come riferimento della verifica di convergenza. Valori più alti sono più "
                  "lenti (il costo cresce circa con il cubo del numero di segmenti) ma l'impedenza riportata "
                  "dipende meno dalla mesh. 2 è un buon compromesso; usare 3 per una conferma finale di un "
                  "progetto segnalato dalla verifica di convergenza. Ammesso 1-6.",
    "gclass": "Tipo di terreno sotto l'antenna (permittività e conducibilità): dall'acqua di mare al suolo "
              "sabbioso asciutto. Influisce su guadagno, angolo di partenza e impedenza e si usa solo con "
              "l'ambiente «reale». Nel dubbio, «Media» è un compromesso ragionevole.",
    "geom": "Geometria dei fili. Conforme: ogni vertice segue il proprio spreader arcuato (z = c·r²) più uno "
            "scostamento di impilamento fisso per banda, che è il modo in cui si costruisce un hexbeam reale "
            "e ciò che la simulazione modella. Piana: ogni banda giace su un piano orizzontale (modello "
            "precedente; i fili richiedono allora lunghi standoff dagli spreader).",
    "ground": "Ambiente di simulazione. «free» = spazio libero: rapido e indipendente dall'altezza, adatto "
              "per esplorare. «real» = terreno con le proprietà scelte: più lento ma modella guadagno, "
              "angolo di partenza e impedenza reali. La fase finale viene sempre tarata nell'ambiente "
              "scelto.",
    "hub": "Altezza del mozzo centrale dal suolo, in metri. Determina l'angolo di partenza e l'impedenza "
           "nell'ambiente «reale». Per il DX è auspicabile 0.5–1 λ della banda più bassa; sui 20 m, 10 m è "
           "una buona altezza.",
    "jobs": "Numero di processi nec2c paralleli. 0 = automatico (tutti i core disponibili). Ridurlo se serve "
            "usare il computer durante l'ottimizzazione; più core riducono il tempo di ottimizzazione "
            "(candidati e lunghe scansioni di frequenza vengono eseguiti in parallelo).",
    "lang": "Lingua dell'interfaccia e dei rapporti generati. I testi si trovano in file separati nella "
            "cartella i18n (lang_es.py, lang_en.py, lang_it.py); per aggiungere una lingua, copiarne uno come "
            "lang_xx.py e tradurne i valori.",
    "nec2c": "Percorso dell'eseguibile nec2c. Lasciare vuoto per cercarlo nel PATH. Su Debian/Ubuntu "
             "installarlo con «apt install nec2c»; altrove compilarlo dai sorgenti. Il pulsante «...» apre "
             "un selettore di file.",
    "outdir": "Cartella in cui si salvano il rapporto PDF, la lista di taglio (CSV), il rapporto di testo, il "
              "deck NEC della migliore antenna, il JSON del progetto e le immagini. Viene creata se manca e "
              "i file esistenti con lo stesso nome vengono sovrascritti.",
    "pitch": "Modo conforme: scostamento verticale tra i fili di bande consecutive, in metri (la banda più "
             "alta ha scostamento 0). È anche la lunghezza di ogni tratto del bus verticale di alimentazione "
             "che unisce gli elementi alimentati. Gli hexbeam reali tengono i fili delle bande a pochi "
             "centimetri di distanza; il minimo è 1 cm. Le risonanze si spostano molto con questo valore, "
             "quindi ottimizzare di nuovo dopo averlo cambiato. 0.03-0.05 m è tipico.",
    "stackmax": "Modo conforme: l'ottimizzatore regola la distanza verticale tra i fili di ogni coppia di "
                "bande consecutive (insieme alle lunghezze degli elementi) tra la distanza minima indicata "
                "sopra e questo valore, in metri. Una distanza maggiore accoppia meno le bande ma richiede "
                "ponticelli del bus di alimentazione più lunghi e standoff dei fili sugli spreader più alti. "
                "0.08-0.12 m è tipico. Impostarlo uguale al minimo per mantenere un impilamento fisso.",
    "quality": "Impegno di ricerca. rapida: 32 punti globali per banda, 1 passata congiunta e 1 giro finale "
               "(pochi minuti per 5 bande). normale: 64 punti, 2 passate e 2 giri finali. approfondita: 120 "
               "punti, 3 passate e 3 giri finali; può richiedere decine di minuti. Usare «rapida» per i test "
               "e «normale» o «approfondita» per il progetto finale.",
    "rmax": "Raggio massimo dell'esagono per la banda più bassa, in metri (dal centro alla punta dello "
            "spreader). 0 = automatico (0.18 × λ della banda più bassa). Ridurlo rende l'antenna più piccola "
            "ma peggiora guadagno, F/B e larghezza di banda; le altre bande scalano in proporzione.",
    "scale": "Scala dell'interfaccia. Usare 100 % su un monitor normale e 150–200 % su schermi ad alta densità "
             "(high-DPI) in modo che testo, pulsanti e grafici siano leggibili. Viene rilevata "
             "automaticamente all'avvio; il valore scelto viene ricordato per la volta successiva.",
    "shape": "Forma del riflettore. U (larga banda, stile G3TXQ) dà migliore larghezza di banda e rapporto "
             "F/B ma richiede un raggio di rotazione maggiore. W (classica) è più compatta con meno "
             "larghezza di banda e F/B. Scegliere W se il raggio di rotazione disponibile è limitato.",
    "stock_cord": "Lunghezze dei rotoli di cordino (Kevlar, dacron o poliestere) in vendita, in metri, "
                  "separate da virgola. Si usa per i cordini di sostegno dal palo agli spreader, il "
                  "perimetro tra le punte e i distanziatori delle punte; si aggiunge il 10 % di scorta.",
    "stock_post": "Lunghezze commerciali del tubo per il palo centrale, in metri, separate da virgola (per "
                  "esempio 1.5, 2, 3). Il piano sceglie la più corta che copre la lunghezza calcolata del "
                  "palo (parte sotto la piastra del mozzo più la parte superiore per i cordini di "
                  "sostegno).",
    "stock_sp": "Lunghezze commerciali degli spreader disponibili sul mercato, in metri, separate da virgola "
                "(per esempio 4.5, 5, 6). Il piano di acquisto sceglie la più piccola sufficientemente "
                "lunga per ogni braccio. Le canne telescopiche in fibra di vetro si vendono comunemente da "
                "4.5, 5, 6 e 7 m.",
    "stock_wire": "Lunghezze dei rotoli di filo in vendita, in metri, separate da virgola (per esempio 25, "
                  "50, 100). Il piano combina i rotoli per coprire tutti i tagli con il minimo scarto, più "
                  "il 3 % di scorta.",
    "swrt": "ROS sotto il quale l'ottimizzatore considera buona una frequenza. Le frequenze sopra questo "
            "valore sono penalizzate progressivamente. 1.5 è un valore esigente per un'antenna multibanda; "
            "usare 2.0 per un progetto rilassato.",
    "view3d_band": "Banda di cui si mostra il diagramma di radiazione in 3D. La superficie mostra il "
                   "guadagno in ogni direzione (il colore indica i dBi); la freccia rossa segna il fronte "
                   "dell'antenna. Trascinare con il mouse per ruotare la vista e usare la rotella per lo "
                   "zoom. Sono elencate solo le bande attive del progetto.",
    "fast_ground": "Solo terreno reale. La fase B dell'ottimizzatore (la ricerca congiunta di tutte le "
                   "bande) usa il terreno a coefficiente di riflessione (scheda NEC GN 0) invece del "
                   "terreno di Sommerfeld, che di solito è più rapido e quasi identico quando l'antenna è "
                   "più alta di circa un quarto d'onda dal suolo. La rifinitura finale (fase C), le "
                   "scansioni finali, la verifica di convergenza e il deck esportato usano sempre il "
                   "terreno di Sommerfeld, quindi ogni numero riportato è esatto. Lasciarlo disattivato per "
                   "le bande più basse su un palo basso.",
    "wire_dia": "Diametro del conduttore in mm (senza isolamento). Influisce su risonanza, larghezza di "
                "banda e perdite; 2.0 mm (≈12 AWG) è tipico. Un filo più spesso aumenta la larghezza di "
                "banda ma anche il peso sostenuto dagli spreader.",
    "wire_preset": "Materiale e isolamento del filo. Determina la conducibilità usata da nec2c (carico LD 5) "
                   "e il fattore di accorciamento dovuto all'isolamento: un filo isolato risuona più in "
                   "basso di uno nudo, quindi la lista di taglio lo compensa. Rame smaltato o PVC sottile "
                   "danno fattori vicini a 0.99.",
    "z0": "Impedenza di riferimento in ohm usata per calcolare il ROS: quella della linea di alimentazione o "
          "del balun (50 Ω tipico, 75 Ω con un trasformatore). L'ottimizzatore cerca la risonanza con "
          "un'impedenza vicina a questo valore.",
    "zstep": "Solo modo piano: distanza verticale minima tra i piani di bande consecutive, in metri. Evita "
             "che i fili di bande diverse si tocchino; tipicamente 0.05–0.15 m.",
}
