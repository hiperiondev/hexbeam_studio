# Hexbeam Studio

[English](README.md) | [Español](README.es.md) | **Italiano**

[![Licenza: GPL v3](https://img.shields.io/badge/Licenza-GPLv3-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![Motore](https://img.shields.io/badge/motore-nec2c-orange.svg)

Calcolo, simulazione con `nec2c`, ottimizzazione e piano di costruzione di **antenne hexbeam multibanda**
(fasci esagonali in stile G3TXQ). Si indicano le bande da coprire e il programma trova le dimensioni dei fili, simula
l'antenna completa e fornisce tutto il necessario per acquistare i materiali e costruirla: lista di taglio, segni sugli
spreader, elementi di supporto e rapporto in PDF.

Autore: **Emiliano Gonzalez - LU3VEA** · Licenza: **GNU GPL v3** (vedere [LICENSE](LICENSE)).

![Hexbeam Studio - scheda Progetto](docs/images/it/01_design.png)

## Indice

- [Caratteristiche](#caratteristiche)
- [Installazione](#installazione)
- [Avvio rapido](#avvio-rapido)
- [Tour dell'interfaccia](#tour-dellinterfaccia)
- [Riga di comando](#riga-di-comando)
- [File di uscita](#file-di-uscita)
- [Come funziona](#come-funziona)
- [Struttura del progetto](#struttura-del-progetto)
- [Test](#test)
- [Lingue](#lingue)
- [Rigenerare gli screenshot](#rigenerare-gli-screenshot)
- [Licenza](#licenza)

## Caratteristiche

- Qualsiasi combinazione di bande (preset per 40, 30, 20, 17, 15, 12, 10 e 6 m, più bande personalizzate come i 60 m).
- **Un unico modello NEC-2 completo** di tutta l'antenna: tutte le bande attive, tutti gli elementi alimentati collegati
  in parallelo tramite il bus verticale di alimentazione, riflettori flottanti, terreno reale o spazio libero.
- **Ottimizzatore** che regola, per ogni banda, le lunghezze degli elementi *e* le distanze verticali tra i fili delle
  bande, sempre sulla struttura completa (ricerca globale, affinamento congiunto e rifinitura finale).
- Verifica di convergenza della segmentazione: le bande la cui impedenza dipende ancora dalla mesh vengono segnalate.
- Dati di costruzione: lista di taglio (compresi i ponticelli del bus di alimentazione), segni su ogni spreader,
  cordini di sostegno, palo centrale, elenco della minuteria e un **piano di acquisto** che si adatta alle lunghezze
  commerciali con il minimo scarto.
- **Disegni di costruzione**: un set di fogli A4 in scala (montaggio, sequenza di montaggio, mozzo, palo e bus di
  alimentazione, tabella di marcatura, cordini, squadratura del telaio, un disegno dei fili per banda, dettagli) con le
  dimensioni reali calcolate per il vostro progetto, mostrati nella scheda *Grafici*, salvati come file PNG e inclusi
  nel rapporto PDF.
- Interfaccia grafica (CustomTkinter, modo chiaro) e riga di comando completa che condividono lo stesso motore.
- Interfaccia e rapporti in **inglese, spagnolo e italiano**; ogni elemento configurabile ha un aiuto (icona `?`).
- Selettore di scala dell'interfaccia per monitor normali e ad alta densità (high-DPI).
- Simulazione parallela, riduzione per simmetria e cache dei risultati per maggiore velocità.

## Installazione

Requisiti: Python 3.9 o superiore con Tk e l'eseguibile `nec2c`.

```bash
# Debian / Ubuntu
sudo apt install nec2c python3-tk
pip install -r requirements.txt        # numpy, matplotlib, customtkinter, reportlab, pillow
```

Su altri sistemi installare Python con supporto Tk dal gestore di pacchetti o da python.org e compilare `nec2c` dai
sorgenti (il percorso si può indicare nell'interfaccia o con `--nec2c PERCORSO` sulla riga di comando). Su Windows si usa
il `nec2c.exe` incluso in `nec_win/` quando non si trova un altro `nec2c`.

```bash
git clone <URL del proprio repository> hexbeam
cd hexbeam
python3 hexbeam_studio.py          # apre l'interfaccia grafica
```

## Avvio rapido

1. Aprire la scheda **Progetto** e spuntare le bande da coprire.
2. Premere **Calcola le dimensioni iniziali** (oppure passare direttamente all'ottimizzazione).
3. Andare in **Simula / Ottimizza** e premere **Ottimizza le dimensioni**. Usare la qualità *fast* per provare e
   *normal* o *thorough* per il progetto finale.
4. Controllare la tabella dei risultati e le schede **Grafici** e **3D**.
5. Aprire **Esporta** e premere **Genera rapporto** per ottenere il PDF, la lista di taglio, il deck NEC e il progetto.
6. Costruire l'antenna con i dati di **Costruzione** e tararla con un analizzatore d'antenna.

## Tour dell'interfaccia

Tutti gli screenshot provengono dal programma reale (progetto: 20 m, 15 m e 10 m, terreno reale, mozzo a 10 m, qualità
*fast*).

### Barra superiore: lingua e scala

In alto a destra si trovano il selettore **Lingua** (inglese, spagnolo, italiano; tutti i testi, i selettori e le
sezioni dei rapporti lo seguono) e il selettore **Scala** (100-300 %: usare 100 % su un monitor normale e 150-200 % su
schermi ad alta densità). La scala viene rilevata automaticamente su Linux ed entrambe le scelte vengono ricordate in
`~/.hexbeam_gui.json`. I due selettori sono disabilitati mentre è in corso un calcolo. L'icona arancione scuro **?**
accanto a ogni opzione mostra un aiuto (fino a 1024 caratteri) quando si passa il mouse.

### Progetti

Il pulsante **Progetto** (a sinistra del selettore della lingua) apre una finestra con:

- **Cartella principale**: la cartella che contiene tutti i progetti; per impostazione predefinita `~/hexbeam_studio`
  (la cartella `hexbeam_studio` nella home dell'utente).
- **Nuovo progetto**: chiede il nome del progetto, che può contenere solo le lettere A-Z, le cifre 0-9, il trattino basso (_) e il trattino (-) (senza spazi);
  è il nome della cartella del progetto dentro la cartella principale.
- **Cambia progetto**: elenca i progetti della cartella principale; sceglierne uno lo carica.

Un progetto è una cartella con `project.json` (il progetto di calcolo e tutti gli stati dell'interfaccia: il testo di
ogni campo, anche se non ancora applicato, le bande, la scheda e il grafico aperti, la camera 3D, i registri) e
`result.json` (il risultato dell'ultima simulazione o ottimizzazione). Entrambi vengono scritti da soli, entro un secondo
da qualsiasi modifica di un parametro o di un risultato, al termine di un calcolo e alla chiusura del programma. Il
programma parte sempre con l'ultimo progetto usato; la prima volta apre la finestra Progetto per crearne uno. I rapporti
di un progetto vengono esportati per impostazione predefinita nella sua cartella `export/`. La cartella `nec_model/` del progetto contiene sempre il modello NEC completo dell'ultima antenna, con le sue ultime dimensioni: il deck portabile, i deck della simulazione e delle fasi dell'ottimizzatore, la tabella dei fili e le dimensioni e impostazioni (`model.json`); viene riscritta ogni volta che cambia il progetto. Non si può cambiare progetto
mentre è in corso un calcolo. La lingua fa parte del progetto; la scala dell'interfaccia è un'impostazione del computer e
resta in `~/.hexbeam_gui.json`.

### 1. Progetto

![Scheda Progetto](docs/images/it/01_design.png)

*Colonna sinistra - **Bande da coprire**.* Spuntare **Usa** per ogni banda che l'antenna deve coprire. **Da MHz / A MHz**
è il segmento su cui lavora l'ottimizzatore (per impostazione predefinita l'area di interesse di ogni banda, per esempio
28.0-29.0 MHz sui 10 m); restringerlo alla parte che si usa davvero. **Peso** indica quanto l'ottimizzatore deve favorire
una banda nei compromessi (1.0 = neutro). Sotto la tabella si può aggiungere una **banda personalizzata** (nome, MHz
inferiore e superiore, poi `+`).

*Colonna destra - impostazioni (scorrevole).*

| Sezione | Opzioni |
| --- | --- |
| **Materiale e struttura** | Filo dell'elemento (rame nudo, PVC sottile o spesso, CCS, acciaio inox, alluminio; determina la conducibilità e il fattore di accorciamento dovuto all'isolamento), diametro del filo, forma del riflettore (**U** larga banda o **W** classica), raggio massimo della banda più bassa (0 = automatico), arco dello spreader *c* (`z = c·r²`), geometria (**conforme**: i fili seguono gli spreader arcuati; **piana**: un piano per banda), distanza minima e massima tra le bande, gap di alimentazione, lunghezza del segmento della zona di alimentazione, scala finale della mesh, margine per estremità del filo |
| **Ambiente di simulazione** | Spazio libero o terreno reale, classe di terreno (scarsa, media, buona, acqua di mare), altezza del mozzo dal suolo |
| **Obiettivi di ottimizzazione** | Obiettivo F/B, ROS obiettivo, impedenza di riferimento, qualità della ricerca (*fast*, *normal*, *thorough*), modello di terreno più rapido nella fase B, processi CPU (0 = tutti) |
| **Motore nec2c** | Percorso dell'eseguibile `nec2c` (vuoto = automatico: la variabile d'ambiente `NEC2C`, la cartella del programma (`src/` o la radice del progetto), `nec_win/` su Windows e poi il `PATH`) |
| **Lunghezze commerciali** | Spreader, palo centrale, rotoli di filo e di cordino disponibili sul proprio mercato; se gli spreader si possono tagliare su misura |

I tre pulsanti in fondo sono **Calcola le dimensioni iniziali** (modello in scala), **Carica progetto** e
**Salva progetto** (`.json`). Un file di progetto con un valore di tipo errato o fuori dalle scelte consentite viene rifiutato con un messaggio.

Le dimensioni delle bande vengono mantenute: solo **Calcola le dimensioni iniziali** le azzera (per tutte le bande). Una banda
spuntata quando le dimensioni esistono già riceve le proprie dimensioni iniziali, e le bande già calcolate mantengono le loro.

Passare il mouse su qualsiasi icona **?** per leggerne l'aiuto:

![Aiuto su un elemento configurabile](docs/images/it/02_design_help.png)

Scorrendo verso il basso compaiono le altre sezioni:

![Scheda Progetto, parte inferiore](docs/images/it/03_design_more.png)

### 2. Dimensioni

![Scheda Dimensioni](docs/images/it/04_dimensions.png)

La tabella elenca, per ogni banda: la frequenza centrale, `ra` (raggio del vertice alimentato), `rr` (raggio dei
ginocchi del riflettore), il `|y|` della punta, il gap punta a punta tra elemento alimentato e riflettore, `z`
(scostamento verticale dei fili della banda rispetto alla banda di riferimento, quella a frequenza più alta), `dz`
(distanza verticale dalla banda a frequenza immediatamente superiore) e la **lunghezza di taglio** di una metà
alimentata e del riflettore. Sotto, una vista dall'alto disegna l'esagono con i sei spreader (S1-S6), gli elementi
alimentati (linea continua) e i riflettori (tratteggiati). Si aggiorna a ogni modifica delle dimensioni.

### 3. Simula / Ottimizza

![Scheda Simula / Ottimizza](docs/images/it/05_simulate.png)

- **Simula la geometria attuale** esegue nec2c sulle dimensioni così come sono (una banda che non ne ha riceve quelle iniziali).
- **Ottimizza le dimensioni** esegue l'ottimizzatore completo con la qualità scelta in *Progetto*. Le bande ottimizzate in
  precedenza partono dalle loro dimensioni attuali e non tornano mai al modello. Se dopo un'ottimizzazione sono state aggiunte
  delle bande, il registro mostra due parti: la parte 1 ottimizza solo le bande nuove (le altre restano come sono) e la parte 2
  ottimizza l'antenna completa, così le ottimizzazioni precedenti vengono affinate e non perse. **Annulla** ferma la ricerca; le dimensioni raggiunte ricevono comunque la scansione finale (senza la verifica di convergenza).
  Se la scansione finale fallisce, le dimensioni ottimizzate restano nel progetto e si possono valutare con *Simula la geometria attuale*.
- La barra di avanzamento mostra la fase e il tempo residuo stimato.
- La **tabella dei risultati** riporta, per banda: ROS minimo e massimo nel segmento, larghezza di banda con ROS < 2,
  guadagno (dBi), rapporto avanti/indietro, angolo di partenza (TOA) e impedenza al centro del segmento.
- Il **registro** mostra ogni fase con i tempi `[trascorso | ETA]`, i migliori parametri trovati, quelli finiti su un
  limite di ricerca e la verifica di convergenza. Una banda non convergente viene segnalata anche in rosso nella barra di
  stato.

### 4. Costruzione

![Scheda Costruzione](docs/images/it/06_construction.png)

Tre tabelle con tutto il necessario per costruire:

- **Lista di taglio**: per banda, le due metà alimentate, il riflettore (con la lunghezza NEC, la lunghezza di taglio
  reale e ogni tratto), i cordini distanziatori delle punte e i **ponticelli del bus di alimentazione** verticali tra le
  bande.
- **Elementi di supporto**: spreader, palo centrale, cordini di sostegno e cordino perimetrale, con lunghezze e note.
- **Piano di acquisto**: rotoli di filo, spreader, palo e cordino, adattati alle lunghezze commerciali configurate in
  *Progetto*, con la percentuale di scarto e il modo in cui si tagliano i pezzi. Il filo e il cordino si acquistano come
  la combinazione di rotoli più economica che contiene davvero tutti i pezzi: un pezzo non viene mai giuntato tra due rotoli.

### 5. Grafici

Sette pulsanti alternano le figure. Vengono salvate anche nel rapporto PDF.

| | |
| --- | --- |
| ![Vista dall'alto](docs/images/it/07_plots_top.png) **Vista dall'alto** - tutte le bande sull'esagono. | ![Vista laterale](docs/images/it/08_plots_side.png) **Vista laterale** - proiezione ortogonale dell'antenna costruita (fili, spreader arcuati, cordini, palo). |
| ![ROS](docs/images/it/09_plots_swr.png) **ROS** - scansione estesa attorno a ogni banda (scala log), un pannello per banda, segmento evidenziato e minimo indicato. | ![Impedenza](docs/images/it/10_plots_imp.png) **Impedenza** - resistenza (R) e reattanza (X) attorno a ogni banda, un pannello per banda. |
| ![Diagrammi](docs/images/it/11_plots_pat.png) **Diagrammi** - tagli continui di azimut ed elevazione per banda (scorrere per le altre). | ![Pareto](docs/images/it/12_plots_pareto.png) **Pareto** - ogni geometria provata dall'ottimizzatore, un pannello per banda (F/B rispetto al ROS medio, colore = guadagno); i cerchi rossi sono non dominati e la stella è il progetto finale. |

**Disegni** (settimo pulsante) - i disegni di costruzione. Vengono calcolati dal progetto corrente e non richiedono
simulazione, quindi si disegnano su richiesta la prima volta che si apre la vista; il selettore dei fogli (`<`, elenco,
`>`) scorre l'intero set. Ogni foglio è una pagina A4 con le dimensioni reali della vostra antenna (ogni vista è
disegnata in scala reale); gli stessi fogli entrano nella sezione 6 del rapporto PDF e vengono esportati come
`hexbeam_plan_NN.png`:

| Foglio | Contenuto |
| --- | --- |
| 1 | Montaggio generale ed elenco dei pezzi |
| 2 | Sequenza di montaggio in nove piccoli disegni |
| 3 | Piastra del mozzo e sedi degli spreader |
| 4 | Palo centrale e bus di alimentazione: morsetti, cablaggio del bus e choke |
| 5 | Tabella di marcatura degli spreader: ogni segno e il suo raggio |
| 6 | Cordini di sostegno e arco degli spreader |
| 7 | Tracciato del telaio e verifiche di squadra (lati e diagonali dell'esagono) |
| 8 ... | Un disegno dei fili per banda, dalla frequenza più bassa alla più alta: ogni tratto con la sua lunghezza di taglio e i punti sugli spreader |
| ultimo | Dettagli (distanziatori di punta, distanze, estremità dei fili) ed elenco di taglio completo |

| | | |
| --- | --- | --- |
| ![Foglio di montaggio](docs/images/it/16_plan_assembly.png) **Foglio 1** - montaggio generale ed elenco dei pezzi. | ![Tabella di marcatura](docs/images/it/17_plan_marks.png) **Foglio 5** - tabella di marcatura degli spreader. | ![Disegno dei fili](docs/images/it/18_plan_band.png) **Foglio 8** - disegno dei fili di una banda. |

I segni si misurano dall'**estremità interna del tubo dello spreader**, che si inserisce nel mozzo; la tabella di
marcatura indica dove cade l'asse del palo sul tubo. I fogli riportano anche il **raggio** di ogni segno (distanza
orizzontale dall'asse del palo), che non dipende da quanto si inserisce il tubo ed è il valore da usare come verifica
incrociata.

### 6. 3D

| | |
| --- | --- |
| ![Antenna 3D](docs/images/it/13_3d_antenna.png) **Antenna** - la struttura costruita: fili per banda, bus di alimentazione, spreader arcuati, cordini e palo, in proporzioni reali. | ![Diagramma 3D](docs/images/it/14_3d_pattern.png) **Diagramma** - il diagramma di radiazione 3D della banda scelta (colore = dBi, freccia rossa = fronte). |

Scegliere la banda con il selettore, alternare tra **Antenna** e **Diagramma** e usare i pulsanti **Prospettiva / Alto /
Fronte / Lato** per le viste predefinite. Il **trascinamento sinistro** ruota, quello **centrale** sposta e quello
**destro o la rotella** fanno lo zoom.

### 7. Esporta

![Scheda Esporta](docs/images/it/15_export.png)

Scegliere la cartella di uscita (viene creata se necessario) e premere **Genera rapporto**. Il registro elenca ogni file
scritto; **Apri cartella** la apre nel gestore di file. Vedere [File di uscita](#file-di-uscita).

Il rapporto appartiene sempre alla simulazione da cui deriva: se dopo l'ultima simulazione o ottimizzazione sono state
cambiate le bande, le dimensioni, il terreno, il filo o la segmentazione, l'esportazione viene rifiutata finché non si
simula di nuovo (obiettivi, liste di stock e margini di taglio si possono cambiare liberamente). Si esegue una sola
esportazione alla volta.

## Riga di comando

```bash
# ottimizzare cinque bande su terreno reale, mozzo a 10 m
python3 hexbeam_studio.py --cli --bands 20m,17m,15m,12m,10m --out risultato --quality normal --ground real --height 10

# simulare di nuovo un progetto salvato senza ottimizzare
python3 hexbeam_studio.py --cli --load risultato/hexbeam_project.json --simulate-only --out risultato

# continuare a ottimizzare da un progetto salvato (le sue dimensioni ottimizzate sono il punto di partenza)
python3 hexbeam_studio.py --cli --load risultato/hexbeam_project.json --quality thorough --out risultato

# banda personalizzata e rapporti in italiano
python3 hexbeam_studio.py --cli --bands 20m,15m --custom-band 60m:5.3515:5.3665 --lang it --out risultato
```

| Opzione | Significato |
| --- | --- |
| `--cli` | Eseguire senza interfaccia grafica |
| `--bands`, `--custom-band NOME:FLO:FHI` | Bande da coprire (predefinite `20m,17m,15m,12m,10m`) e bande aggiuntive |
| `--out DIR` | Cartella di uscita (predefinita `hexbeam_out`) |
| `--load FILE` | Caricare un progetto; ne vengono mantenute bande e valori, solo le opzioni indicate esplicitamente li sostituiscono |
| `--simulate-only` | Simulare senza ottimizzare |
| `--quality fast\|normal\|thorough` | Impegno di ricerca |
| `--ground free\|real`, `--ground-class`, `--height` | Ambiente, classe di terreno (`Poor`, `Average`, `Good`, `Sea water`) e altezza del mozzo (m) |
| `--wire`, `--wire-dia` | Preset e diametro (mm) del filo |
| `--shape U\|W`, `--rmax`, `--bow` | Forma del riflettore, raggio massimo della banda più bassa (m), arco *c* dello spreader |
| `--geometry conformal\|flat` | Modello conforme (predefinito) o piano |
| `--stack-pitch`, `--stack-max` | Distanza minima (e di partenza) e massima tra bande consecutive (m); minimo 10 mm |
| `--feed-gap`, `--feed-zone-h` | Gap di alimentazione e lunghezza del segmento della zona di alimentazione (m) |
| `--final-scale` | Scala di segmentazione della rifinitura finale, delle scansioni e del deck (predefinita 2; maggiore = più lento e più convergente) |
| `--swr-target`, `--fb-target` | Obiettivi di ottimizzazione |
| `--fast-ground` | Fase B sul terreno a coefficiente di riflessione, più rapido; i risultati finali usano sempre Sommerfeld |
| `--no-symmetry` | Simulare tutti i fili in modo esplicito invece di mezza struttura più una scheda di specchio |
| `--jobs N`, `--nec2c PERCORSO`, `--lang en\|es\|it` | Processi CPU (0 = tutti), percorso di nec2c, lingua di rapporti e messaggi |

La CLI e la GUI condividono gli stessi valori predefiniti (`Settings`). I nomi di banda sconosciuti e i `--custom-band`
malformati vengono rifiutati con un messaggio.

## File di uscita

| File | Contenuto |
| --- | --- |
| `hexbeam_report.pdf` | Rapporto di progetto: panoramica, prestazioni per banda, dimensioni complete tratto per tratto, lista di taglio, segni sugli spreader, elementi di supporto e piano di acquisto, disegni di costruzione (un foglio A4 per pagina), impedenza e diagrammi, fronte di Pareto, verifica di convergenza, note di taratura |
| `hexbeam_report.txt` | Versione testuale del rapporto |
| `hexbeam_cutlist.csv` | Lista di taglio per fogli di calcolo |
| `hexbeam_best.nec` | Deck NEC-2 dell'antenna finale (tutti i fili espliciti, stessa mesh del rapporto) |
| `nec_model/` | Modello NEC completo (deck di simulazione e ottimizzatore, `wires.csv`, `model.json`, `README.txt`) |
| `hexbeam_project.json` | Progetto (bande, impostazioni, dimensioni) da ricaricare nella GUI o con `--load` |
| `hexbeam_plan_NN.png` | I fogli dei disegni di costruzione, un file per foglio (`NN` = numero del foglio) |
| `hexbeam_*.png` | Le altre figure |

## Come funziona

**Modello.** Un'unica struttura NEC-2 con tutte le bande attive: elementi alimentati in parallelo tramite il bus
verticale di alimentazione (fili in `y = ±feed_gap/2`), riflettori isolati e la sorgente nel gap di alimentazione al
livello della banda più bassa (due fili di mezza lunghezza che si incontrano sul piano di simmetria). Un unico criterio di
segmentazione (`Design.seg_freq()`, la massima frequenza di banda) è condiviso da ottimizzatore, scansioni, verifica di
convergenza e deck esportato, così il rapporto e il deck forniscono la stessa impedenza. Le lunghezze di taglio
includono i ponticelli del bus di alimentazione.

**Ottimizzatore.** Ogni banda ha cinque variabili libere `[ra, rr, yt, gap, dz]`: raggi del vertice alimentato e dei
ginocchi del riflettore, `|y|` delle punte, gap punta a punta e `dz`, la distanza verticale dalla banda a frequenza
immediatamente superiore della pila (la banda a frequenza più alta è il riferimento e non ha `dz`). `dz` viene cercato tra
`--stack-pitch` e `--stack-max`, così le lunghezze degli elementi e le distanze tra le antenne di ogni banda si ottimizzano
insieme sulla struttura completa. Se una dimensione radiale della banda più bassa finisce sul limite superiore, il
registro suggerisce un raggio massimo maggiore per ottimizzare di nuovo dalle dimensioni attuali. La ricerca avviene in tre fasi: A (spazio libero,
mesh grossolana, banda per banda), B (tutte le bande insieme con la mesh regolare sul terreno richiesto; una sola banda
partecipa solo su terreno reale) e C (rifinitura alla scala finale).

Un'ottimizzazione non azzera mai le dimensioni già ottimizzate. Ogni banda porta un contrassegno *tuned* (salvato nel
progetto) che si attiva quando l'ottimizzatore l'ha regolata insieme al resto dell'antenna. Le bande senza contrassegno (la
prima esecuzione, o dopo *Calcola le dimensioni iniziali*) attraversano tutte e tre le fasi. Quando bande con contrassegno e
bande nuove sono mescolate, la parte 1 esegue le tre fasi solo per le bande nuove, con le altre presenti nella struttura ma
invariate, e la parte 2 esegue le fasi B e C su tutte le bande partendo dalle loro dimensioni attuali. I progetti salvati senza
contrassegno contano come ottimizzati, a meno che le loro dimensioni siano ancora il modello iniziale.

**Zona di alimentazione e mesh.** Il gap della sorgente, i fili rastremati adiacenti e i tratti del bus verticale sono
segmentati con la stessa lunghezza (`Settings.feed_zone_h_m`, 0.03 m per impostazione predefinita, divisa per la scala di
segmentazione, mai sotto 8 raggi del filo). Fuori da questa zona ogni filo usa la lunghezza di segmento regolare e viene
suddiviso in pezzi più corti solo dove un altro filo non collegato passa vicino (segmento al massimo il doppio di quella
distanza; segmenti vicini che differiscono al massimo di un fattore 2 all'interno di un filo e meno di 5 nelle giunzioni).
Nessun segmento della struttura è più corto di 8 raggi del filo (un tratto di filo già più corto mantiene un segmento).

**Simmetria e velocità.** L'antenna è simmetrica rispetto al piano X-Z, quindi le simulazioni usano la metà `y >= 0` più una
scheda `GX` (circa 2.5 volte più veloce, risultati identici; verificato in esecuzione). I candidati dell'ottimizzatore
vengono valutati in parallelo (`--jobs`), quelli ripetuti provengono da una cache, le geometrie non valide vengono scartate
prima di simulare, la scansione fine e quella estesa formano un unico lotto di frequenze indipendenti e le fasi con un
miglioramento totale inferiore allo 0.1 % saltano le passate restanti. Il lotto è suddiviso in processi nec2c dimensionati in base al costo stimato (il deck viene costruito una volta per lotto, gli integrali di Sommerfeld del terreno contano come un costo fisso per frequenza e un cancello condiviso mantiene il numero di processi nec2c simultanei a `--jobs` o meno, per quanti candidati vengano valutati insieme e anche nella verifica di convergenza). I candidati le cui dimensioni coincidono fino al nanometro contano come uno.

**Scala finale.** L'ultima rifinitura, le scansioni finali, il deck esportato e il riferimento della verifica di
convergenza usano la stessa scala di segmentazione (`--final-scale`, 2 per impostazione predefinita), così ciò che si
ottimizza è ciò che si riporta.

**Picco del diagramma.** Guadagno, angolo di partenza e azimut sono interpolati (parabola) tra i campioni del diagramma; il
F/B è la media sulle elevazioni entro 10° dall'angolo di partenza. I campioni numericamente nulli che nec2c stampa
all'orizzonte su terreno reale (-199 / -999.99 dB) vengono scartati.

**Verifica di convergenza.** L'intera struttura viene confrontata a 1, 1.5 e 2 volte la scala finale ai bordi e al centro
di ogni banda. Una banda è approvata se l'impedenza centrale cambia meno del 10 % (rispetto al maggiore tra |Z| e Z0) e il
ROS meno di 0.2. Le bande non approvate sono segnalate nel registro, nella barra di stato, nel rapporto di testo e nel PDF:
confermarle sul posto.

**Limiti.** Non sono modellati la linea di alimentazione, eventuali balun o choke, il dielettrico di spreader e cordini, né
gli oggetti vicini. Lunghezza di taglio = lunghezza NEC × fattore di isolamento + 2 × margine di estremità. Le impedenze di
un modello multibanda con fili a pochi centimetri restano sensibili alla mesh e l'ottimizzatore non valida con un altro
risolutore. Verificare sempre con un analizzatore, partire lunghi e accorciare dell'1-2 %, e usare un choke di modo comune
1:1 nel punto di alimentazione. Il riflettore U dà un raggio di rotazione maggiore del W; il W riduce il raggio a scapito
del F/B.

## Struttura del progetto

| File | Funzione |
| --- | --- |
| `hexbeam_studio.py` | Punto di ingresso nella radice del progetto: avvia la GUI o la riga di comando |
| `src/hexbeam.py` | Parser della riga di comando e funzione di ingresso |
| `src/hexbeam_core.py` | Database delle bande, geometria 3D conforme, deck NEC-2, esecuzione e lettura di nec2c |
| `src/hexbeam_opt.py` | Ottimizzatore della struttura completa, scansioni, verifica di convergenza |
| `src/hexbeam_build.py` | Lista di taglio, supporti, segni sugli spreader, piano di acquisto |
| `src/hexbeam_pattern.py` | Ricampionamento morbido delle tabelle del diagramma di radiazione |
| `src/hexbeam_plots.py` | Vista laterale, ROS / impedenza, diagrammi, superficie 3D |
| `src/hexbeam_report.py` | Esportazioni di testo, CSV e PDF |
| `src/hexbeam_plans.py` | Disegni di costruzione: i fogli A4 con le dimensioni calcolate |
| `src/hexbeam_run.py` | Preset di qualità, `optimise()` ed `export_all()` condivisi da CLI e GUI |
| `src/hexbeam_gui.py` | Interfaccia CustomTkinter |
| `src/hexbeam_project.py` | Cartelle di progetto: nomi, salvataggio atomico, file di progetto, stato dell'interfaccia e risultato |
| `src/i18n/` | Un modulo per lingua (`lang_en.py`, `lang_es.py`, `lang_it.py`) |
| `nec_win/` | `nec2c.exe` per Windows, trovato automaticamente su quel sistema |
| `tests/` | Test unitari |
| `tools/make_screenshots.py` | Rigenera gli screenshot di questa documentazione |

## Test

```bash
python3 -m unittest discover -s tests -v
xvfb-run -a python3 -m unittest discover -s tests -v    # esegue anche il test della GUI (richiede uno schermo)
```

I test che richiedono `nec2c` vengono saltati se non è installato.

## Lingue

Ogni lingua è un file indipendente `src/i18n/lang_<codice>.py` con `STRINGS` (testi dell'interfaccia e dei rapporti) e `HELP`
(aiuti, fino a 1024 caratteri ciascuno). Per aggiungere una lingua copiare `lang_en.py` come `lang_xx.py` e tradurne i
valori; compare da sola nel selettore della lingua e in `--lang`. I test verificano che tutte le lingue abbiano le stesse
chiavi e gli stessi segnaposto di formato.

## Rigenerare gli screenshot

```bash
xvfb-run -a -s "-screen 0 1500x950x24" python3 tools/make_screenshots.py --out docs/images
```

Lo script ottimizza un piccolo progetto per ogni lingua e salva ogni scheda in `docs/images/<lingua>/`, insieme a tre fogli di
esempio dei disegni di costruzione (`16_plan_assembly`, `17_plan_marks`, `18_plan_band`). Per riscrivere solo i fogli di
esempio, senza GUI, display né `nec2c`, dalle dimensioni iniziali del progetto:

```bash
python3 tools/make_screenshots.py --out docs/images --plans-only
```

## Licenza

Copyright (C) 2026 Emiliano Gonzalez - LU3VEA

Questo programma è software libero: è possibile ridistribuirlo e/o modificarlo secondo i termini della GNU General Public
License pubblicata dalla Free Software Foundation, nella versione 3 della Licenza o (a propria scelta) in una versione
successiva. È distribuito nella speranza che sia utile, ma SENZA ALCUNA GARANZIA, nemmeno la garanzia implicita di
COMMERCIABILITÀ o IDONEITÀ A UNO SCOPO PARTICOLARE. Vedere il file [LICENSE](LICENSE) per il testo completo (in inglese).

Riferimenti: G3TXQ, *Broadband Hexbeam* (AntennaX, 2007); N1HXA, Hexbeam (Communications Quarterly, 1996); note sull'hexbeam
di W1GQL; fascio a W riflessa di DL7IO; NEC-2 (Burke e Poggio, LLNL).
