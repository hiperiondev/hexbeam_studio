# Hexbeam Studio

[English](README.md) | **Español** | [Italiano](README.it.md)

[![Licencia: GPL v3](https://img.shields.io/badge/Licencia-GPLv3-blue.svg)](LICENSE)
![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)
![Motor](https://img.shields.io/badge/motor-nec2c-orange.svg)

Cálculo, simulación con `nec2c`, optimización y plan de construcción de **antenas hexbeam multibanda**
(haces hexagonales al estilo G3TXQ). Se indican las bandas que se quieren cubrir y el programa encuentra las
dimensiones de los alambres, simula la antena completa y entrega todo lo necesario para comprar los materiales y
construirla: lista de corte, marcas sobre los spreaders, elementos de soporte e informe en PDF.

Autor: **Emiliano Gonzalez - LU3VEA** · Licencia: **GNU GPL v3** (ver [LICENSE](LICENSE)).

![Hexbeam Studio - pestaña Diseño](docs/images/es/01_design.png)

## Contenido

- [Características](#características)
- [Instalación](#instalación)
- [Inicio rápido](#inicio-rápido)
- [Recorrido por la interfaz](#recorrido-por-la-interfaz)
- [Línea de comandos](#línea-de-comandos)
- [Archivos de salida](#archivos-de-salida)
- [Cómo funciona](#cómo-funciona)
- [Estructura del proyecto](#estructura-del-proyecto)
- [Pruebas](#pruebas)
- [Idiomas](#idiomas)
- [Regenerar las capturas](#regenerar-las-capturas)
- [Licencia](#licencia)

## Características

- Cualquier combinación de bandas (presets de 40, 30, 20, 17, 15, 12, 10 y 6 m, y bandas propias como 60 m).
- **Un único modelo NEC-2 completo** de toda la antena: todas las bandas activas, todos los elementos excitados en
  paralelo mediante el bus vertical de alimentación, reflectores aislados, suelo real o espacio libre.
- **Optimizador** que ajusta, para cada banda, los largos de los elementos *y* las distancias verticales entre los
  alambres de las bandas, siempre sobre la estructura completa (búsqueda global, refinamiento conjunto y pulido final).
- Verificación de convergencia de la segmentación: se marcan las bandas cuya impedancia todavía depende de la malla.
- Datos de construcción: lista de corte (incluidos los puentes del bus de alimentación), marcas sobre cada spreader,
  cuerdas de soporte, poste central, lista de herrajes y un **plan de compra** que se ajusta a los largos comerciales
  con el menor desperdicio.
- **Planos de construcción**: un juego de hojas A4 a escala (montaje, secuencia de armado, cubo, poste y bus de
  alimentación, tabla de marcado, cuerdas, escuadrado del marco, un plano de alambres por banda, detalles) con las
  dimensiones reales calculadas para su diseño, visibles en la pestaña *Gráficos*, guardadas como archivos PNG e
  incluidas en el informe PDF.
- Interfaz gráfica (CustomTkinter, modo claro) y línea de comandos completa con el mismo motor.
- Interfaz e informes en **inglés, español e italiano**; cada elemento configurable tiene una ayuda (icono `?`).
- Selector de escala de la interfaz para monitores normales y de alta densidad (high-DPI).
- Simulación en paralelo, reducción por simetría y caché de resultados para mayor velocidad.

## Instalación

Requisitos: Python 3.9 o superior con Tk y el ejecutable `nec2c`.

```bash
# Debian / Ubuntu
sudo apt install nec2c python3-tk
pip install -r requirements.txt        # numpy, matplotlib, customtkinter, reportlab, pillow
```

En otros sistemas instale Python con soporte de Tk desde su gestor de paquetes o python.org y compile `nec2c` desde las
fuentes (su ruta se puede indicar en la interfaz o con `--nec2c RUTA` en la línea de comandos). En Windows se usa el
`nec2c.exe` incluido en `nec_win/` cuando no se encuentra otro `nec2c`.

```bash
git clone <URL de su repositorio> hexbeam
cd hexbeam
python3 hexbeam_studio.py          # abre la interfaz gráfica
```

## Inicio rápido

1. Abra la pestaña **Diseño** y marque las bandas que quiere cubrir.
2. Pulse **Calcular dimensiones iniciales** (o continúe directamente con la optimización).
3. Vaya a **Simular / Optimizar** y pulse **Optimizar dimensiones**. Use la calidad *fast* para probar y *normal* o
   *thorough* para el diseño final.
4. Revise la tabla de resultados y las pestañas **Gráficos** y **3D**.
5. Abra **Exportar** y pulse **Generar informe** para obtener el PDF, la lista de corte, el deck NEC y el proyecto.
6. Construya la antena con los datos de **Construcción** y ajústela con un analizador de antenas.

## Recorrido por la interfaz

Todas las capturas provienen del programa real (diseño: 20 m, 15 m y 10 m, suelo real, plato a 10 m, calidad *fast*).

### Barra superior: idioma y escala

En la esquina superior derecha están el selector de **Idioma** (inglés, español, italiano; todos los textos, selectores
y secciones de los informes lo siguen) y el selector de **Escala** (100-300 %: use 100 % en un monitor normal y
150-200 % en pantallas de alta densidad). La escala se detecta automáticamente en Linux y ambas elecciones se recuerdan
en `~/.hexbeam_gui.json`. Los dos selectores se deshabilitan mientras corre un cálculo. El icono naranja oscuro **?** junto
a cada opción muestra una ayuda (de hasta 1024 caracteres) al pasar el mouse.

### Proyectos

El botón **Proyecto** (a la izquierda del selector de idioma) abre una ventana con:

- **Directorio principal**: la carpeta que contiene todos los proyectos; por defecto `~/hexbeam_studio` (la carpeta
  `hexbeam_studio` dentro del home del usuario).
- **Nuevo proyecto**: pide el nombre del proyecto, que solo puede tener las letras A-Z, los dígitos 0-9, el guion bajo (_) y el guion (-) (sin espacios);
  es el nombre de la carpeta del proyecto dentro del directorio principal.
- **Cambiar proyecto**: lista los proyectos del directorio principal; al elegir uno se carga.

Un proyecto es una carpeta con `project.json` (el diseño y todos los estados de la interfaz: el texto de cada campo,
aunque todavía no se haya aplicado, las bandas, la pestaña y el gráfico abiertos, la cámara 3D, los registros) y
`result.json` (el resultado de la última simulación u optimización). Ambos se escriben solos, en menos de un segundo
desde cualquier cambio de un parámetro o de un resultado, al terminar un cálculo y al cerrar el programa. El programa
siempre arranca con el último proyecto usado; la primera vez abre la ventana Proyecto para crear uno. Los informes de un
proyecto se exportan por defecto a su carpeta `export/`. La carpeta `nec_model/` del proyecto siempre contiene el modelo NEC completo de la última antena, con sus últimas dimensiones: el deck portable, los decks de la simulación y de las etapas del optimizador, la tabla de alambres y las dimensiones y ajustes (`model.json`); se reescribe cada vez que cambia el diseño. No se puede cambiar de proyecto mientras corre un cálculo. El
idioma forma parte del proyecto; la escala de la interfaz es un ajuste del equipo y queda en `~/.hexbeam_gui.json`.

### 1. Diseño

![Pestaña Diseño](docs/images/es/01_design.png)

*Columna izquierda - **Bandas a cubrir**.* Marque **Usar** en cada banda que la antena deba cubrir. **Desde MHz / Hasta
MHz** es el segmento sobre el que trabaja el optimizador (por defecto, el área de interés de cada banda, por ejemplo
28.0-29.0 MHz en 10 m); acórtelo a la parte que realmente usa. **Peso** indica cuánto debe favorecer el optimizador a una
banda cuando hay compromisos (1.0 = neutro). Debajo de la tabla se puede agregar una **banda propia** (nombre,
MHz inferior y superior, y `+`).

*Columna derecha - parámetros (con desplazamiento).*

| Sección | Opciones |
| --- | --- |
| **Material y estructura** | Alambre del elemento (cobre desnudo, PVC fino o grueso, CCS, acero inoxidable, aluminio; fija la conductividad y el factor de acortamiento por aislación), diámetro del alambre, forma del reflector (**U** banda ancha o **W** clásica), radio máximo de la banda más baja (0 = automático), arco del spreader *c* (`z = c·r²`), geometría (**conforme**: los alambres siguen los spreaders arqueados; **plana**: un plano por banda), separación mínima y máxima entre bandas, separación de alimentación, largo de segmento de la zona de alimentación, escala final de la malla, tolerancia de punta por extremo de alambre |
| **Entorno de simulación** | Espacio libre o suelo real, tipo de suelo (pobre, medio, bueno, agua de mar), altura del plato sobre el suelo |
| **Objetivos de optimización** | F/B objetivo, ROE objetivo, impedancia de referencia, calidad de la búsqueda (*fast*, *normal*, *thorough*), modelo de suelo más rápido en la etapa B, núcleos de CPU (0 = todos) |
| **Motor nec2c** | Ruta del ejecutable `nec2c` (vacío = automático: la variable de entorno `NEC2C`, la carpeta del programa (`src/` o la raíz del proyecto), `nec_win/` en Windows y luego el `PATH`) |
| **Largos comerciales** | Spreaders, poste central, rollos de alambre y de cuerda disponibles en su mercado; si los spreaders se pueden cortar a medida |

Los tres botones del final son **Calcular dimensiones iniciales** (plantilla escalada), **Cargar proyecto** y
**Guardar proyecto** (`.json`). Un archivo de proyecto con un valor de tipo incorrecto o fuera de sus opciones permitidas se rechaza con un mensaje.

Las dimensiones de las bandas se conservan: solo **Calcular dimensiones iniciales** las reinicia (todas las bandas). Una banda
marcada cuando ya existen dimensiones recibe sus propias dimensiones iniciales, y las bandas ya calculadas conservan las suyas.

Pase el mouse sobre cualquier icono **?** para leer su ayuda:

![Ayuda sobre un elemento configurable](docs/images/es/02_design_help.png)

Al desplazarse hacia abajo aparecen las demás secciones:

![Pestaña Diseño, parte inferior](docs/images/es/03_design_more.png)

### 2. Dimensiones

![Pestaña Dimensiones](docs/images/es/04_dimensions.png)

La tabla muestra, para cada banda: la frecuencia central, `ra` (radio del vértice excitado), `rr` (radio de las rodillas
del reflector), el `|y|` de la punta, la separación punta a punta entre excitado y reflector, `z` (desplazamiento
vertical de los alambres de la banda sobre la banda de referencia, la de mayor frecuencia), `dz` (distancia vertical a
la banda de frecuencia inmediatamente superior) y el **largo de corte** de una mitad excitada y del reflector. Debajo,
una vista superior dibuja el hexágono con los seis spreaders (S1-S6), los elementos excitados (línea continua) y los
reflectores (línea de trazos). Se actualiza cada vez que cambian las dimensiones.

### 3. Simular / Optimizar

![Pestaña Simular / Optimizar](docs/images/es/05_simulate.png)

- **Simular geometría actual** ejecuta nec2c sobre las dimensiones tal como están (una banda que no tiene recibe las iniciales).
- **Optimizar dimensiones** ejecuta el optimizador completo con la calidad elegida en *Diseño*. Las bandas optimizadas antes
  parten de sus dimensiones actuales y nunca vuelven a la plantilla. Si se agregaron bandas después de una optimización, el
  registro muestra dos fases: la fase 1 optimiza solo las bandas nuevas (las demás quedan como están) y la fase 2 optimiza la
  antena completa, de modo que las optimizaciones anteriores se refinan y no se pierden. **Cancelar** detiene la búsqueda; las dimensiones alcanzadas igualmente reciben el barrido final (sin la verificación de convergencia).
  Si el barrido final falla, las dimensiones optimizadas se conservan en el proyecto y se pueden evaluar con *Simular geometría actual*.
- La barra de progreso muestra la etapa y el tiempo restante estimado.
- La **tabla de resultados** da, por banda: ROE mínimo y máximo dentro del segmento, ancho de banda con ROE < 2,
  ganancia (dBi), relación frente/espalda, ángulo de salida (TOA) e impedancia en el centro del segmento.
- El **registro** muestra cada etapa con marcas `[transcurrido | ETA]`, los mejores parámetros hallados, los que
  terminaron en una cota de búsqueda y la verificación de convergencia. Una banda no convergente también se indica en
  rojo en la barra de estado.

### 4. Construcción

![Pestaña Construcción](docs/images/es/06_construction.png)

Tres tablas con todo lo necesario para construir:

- **Lista de corte**: por banda, las dos mitades excitadas, el reflector (con el largo NEC, el largo de corte real y
  cada tramo), las cuerdas separadoras de puntas y los **puentes del bus de alimentación** verticales entre bandas.
- **Elementos de soporte**: spreaders, poste central, cuerdas de soporte y cuerda perimetral, con largos y notas.
- **Plan de compra**: rollos de alambre, spreaders, poste y cuerda, ajustados a los largos comerciales configurados en
  *Diseño*, con el porcentaje de desperdicio y cómo se cortan las piezas. El alambre y la cuerda se compran como la
  combinación de rollos más barata que realmente contiene todas las piezas: una pieza nunca se empalma entre dos rollos.

### 5. Gráficos

Siete botones alternan entre las figuras. También se guardan en el informe PDF.

| | |
| --- | --- |
| ![Vista superior](docs/images/es/07_plots_top.png) **Vista superior** - todas las bandas sobre el hexágono. | ![Vista lateral](docs/images/es/08_plots_side.png) **Vista lateral** - proyección ortogonal de la antena construida (alambres, spreaders arqueados, cuerdas, poste). |
| ![ROE](docs/images/es/09_plots_swr.png) **ROE** - barrido ampliado alrededor de cada banda (escala log), un panel por banda, segmento sombreado y mínimo marcado. | ![Impedancia](docs/images/es/10_plots_imp.png) **Impedancia** - resistencia (R) y reactancia (X) alrededor de cada banda, un panel por banda. |
| ![Patrones](docs/images/es/11_plots_pat.png) **Patrones** - cortes continuos de azimut y elevación por banda (desplace para ver las demás). | ![Pareto](docs/images/es/12_plots_pareto.png) **Pareto** - cada geometría probada por el optimizador, un panel por banda (F/B frente a ROE medio, color = ganancia); los círculos rojos son no dominados y la estrella es el diseño final. |

**Planos** (séptimo botón) - los planos de construcción. Se calculan con el diseño actual y no necesitan simulación,
por lo que se dibujan a pedido la primera vez que se abre la vista; el selector de hojas (`<`, lista, `>`) recorre el
juego. Cada hoja es una página A4 con las dimensiones reales de su antena (cada vista está dibujada a escala real); las
mismas hojas van en la sección 6 del informe PDF y se exportan como `hexbeam_plan_NN.png`:

| Hoja | Contenido |
| --- | --- |
| 1 | Montaje general y lista de piezas |
| 2 | Secuencia de armado en nueve dibujos pequeños |
| 3 | Placa del cubo y asientos de los spreaders |
| 4 | Poste central y bus de alimentación: bornes, cableado del bus y choke |
| 5 | Tabla de marcado de los spreaders: cada marca y su radio |
| 6 | Cuerdas de soporte y arco de los spreaders |
| 7 | Trazado del marco y verificaciones de escuadra (lados y diagonales del hexágono) |
| 8 ... | Un plano de alambres por banda, de menor a mayor frecuencia: cada tramo con su largo de corte y los puntos sobre los spreaders |
| última | Detalles (separadores de punta, separaciones, extremos de alambre) y lista de corte completa |

| | | |
| --- | --- | --- |
| ![Hoja de montaje](docs/images/es/16_plan_assembly.png) **Hoja 1** - montaje general y lista de piezas. | ![Tabla de marcado](docs/images/es/17_plan_marks.png) **Hoja 5** - tabla de marcado de los spreaders. | ![Plano de alambres](docs/images/es/18_plan_band.png) **Hoja 8** - plano de alambres de una banda. |

Las marcas se miden desde el **extremo interno del tubo del spreader**, que se inserta en el cubo; la tabla de marcado
indica dónde cae el eje del poste sobre el tubo. Las hojas dan además el **radio** de cada marca (distancia horizontal
al eje del poste), que no depende de cuánto se inserte el tubo y es la cifra a usar como verificación cruzada.

### 6. 3D

| | |
| --- | --- |
| ![Antena 3D](docs/images/es/13_3d_antenna.png) **Antena** - la estructura construida: alambres por banda, bus de alimentación, spreaders arqueados, cuerdas y poste, con proporciones reales. | ![Diagrama 3D](docs/images/es/14_3d_pattern.png) **Diagrama** - el diagrama de radiación 3D de la banda elegida (color = dBi, flecha roja = frente). |

Elija la banda con el selector, alterne entre **Antena** y **Diagrama**, y use los botones **Perspectiva / Superior /
Frente / Lateral** para vistas predefinidas. El **arrastre izquierdo** rota, el **central** mueve y el **derecho o la
rueda** acercan o alejan.

### 7. Exportar

![Pestaña Exportar](docs/images/es/15_export.png)

Elija la carpeta de salida (se crea si no existe) y pulse **Generar informe**. El registro lista cada archivo escrito;
**Abrir carpeta** la abre en el administrador de archivos. Ver [Archivos de salida](#archivos-de-salida).

El informe siempre corresponde a la simulación de la que proviene: si después de la última simulación u optimización se
cambiaron las bandas, las dimensiones, el suelo, el alambre o la segmentación, la exportación se rechaza hasta simular de
nuevo (los objetivos, las listas de stock y los márgenes de corte pueden cambiarse libremente). Solo se ejecuta una
exportación a la vez.

## Línea de comandos

```bash
# optimizar cinco bandas sobre suelo real, plato a 10 m
python3 hexbeam_studio.py --cli --bands 20m,17m,15m,12m,10m --out resultado --quality normal --ground real --height 10

# volver a simular un proyecto guardado sin optimizar
python3 hexbeam_studio.py --cli --load resultado/hexbeam_project.json --simulate-only --out resultado

# seguir optimizando desde un proyecto guardado (sus dimensiones optimizadas son el punto de partida)
python3 hexbeam_studio.py --cli --load resultado/hexbeam_project.json --quality thorough --out resultado

# banda propia e informes en español
python3 hexbeam_studio.py --cli --bands 20m,15m --custom-band 60m:5.3515:5.3665 --lang es --out resultado
```

| Opción | Significado |
| --- | --- |
| `--cli` | Ejecutar sin interfaz gráfica |
| `--bands`, `--custom-band NOMBRE:FLO:FHI` | Bandas a cubrir (por defecto `20m,17m,15m,12m,10m`) y bandas adicionales |
| `--out DIR` | Carpeta de salida (por defecto `hexbeam_out`) |
| `--load ARCHIVO` | Cargar un proyecto; se conservan sus bandas y valores, solo las opciones indicadas explícitamente lo reemplazan |
| `--simulate-only` | Simular sin optimizar |
| `--quality fast\|normal\|thorough` | Esfuerzo de búsqueda |
| `--ground free\|real`, `--ground-class`, `--height` | Entorno, tipo de suelo (`Poor`, `Average`, `Good`, `Sea water`) y altura del plato (m) |
| `--wire`, `--wire-dia` | Preset y diámetro (mm) del alambre |
| `--shape U\|W`, `--rmax`, `--bow` | Forma del reflector, radio máximo de la banda más baja (m), arco *c* del spreader |
| `--geometry conformal\|flat` | Modelo conforme (por defecto) o plano |
| `--stack-pitch`, `--stack-max` | Separación mínima (y de partida) y máxima entre bandas consecutivas (m); mínimo 10 mm |
| `--feed-gap`, `--feed-zone-h` | Separación de alimentación y largo de segmento de la zona de alimentación (m) |
| `--final-scale` | Escala de segmentación del pulido final, los barridos y el deck (por defecto 2; mayor = más lento y más convergido) |
| `--swr-target`, `--fb-target` | Objetivos de optimización |
| `--fast-ground` | Etapa B sobre el suelo por coeficiente de reflexión, más rápido; los resultados finales siempre usan Sommerfeld |
| `--no-symmetry` | Simular todos los alambres explícitos en vez de media estructura más una tarjeta de espejo |
| `--jobs N`, `--nec2c RUTA`, `--lang en\|es\|it` | Núcleos de CPU (0 = todos), ruta de nec2c, idioma de informes y mensajes |

La CLI y la GUI comparten los mismos valores por defecto (`Settings`). Los nombres de banda desconocidos y los `--custom-band`
mal formados se rechazan con un mensaje.

## Archivos de salida

| Archivo | Contenido |
| --- | --- |
| `hexbeam_report.pdf` | Informe de diseño: resumen, rendimiento por banda, dimensiones completas tramo a tramo, lista de corte, marcas sobre los spreaders, elementos de soporte y plan de compra, planos de construcción (una hoja A4 por página), impedancia y diagramas, frente de Pareto, verificación de convergencia, notas de ajuste |
| `hexbeam_report.txt` | Versión en texto del informe |
| `hexbeam_cutlist.csv` | Lista de corte para planillas de cálculo |
| `hexbeam_best.nec` | Deck NEC-2 de la antena final (todos los alambres explícitos, misma malla que el informe) |
| `nec_model/` | Modelo NEC completo (decks de la simulación y del optimizador, `wires.csv`, `model.json`, `README.txt`) |
| `hexbeam_project.json` | Proyecto (bandas, parámetros, dimensiones) para recargar en la GUI o con `--load` |
| `hexbeam_plan_NN.png` | Las hojas de los planos de construcción, un archivo por hoja (`NN` = número de hoja) |
| `hexbeam_*.png` | Las demás figuras |

## Cómo funciona

**Modelo.** Una sola estructura NEC-2 con todas las bandas activas: elementos excitados en paralelo mediante el bus
vertical de alimentación (alambres en `y = ±feed_gap/2`), reflectores aislados y la fuente en el hueco de alimentación al
nivel de la banda más baja (dos alambres de media longitud que se unen en el plano de simetría). Un único criterio de
segmentación (`Design.seg_freq()`, la mayor frecuencia de banda) es compartido por el optimizador, los barridos, la
verificación de convergencia y el deck exportado, de modo que el informe y el deck dan la misma impedancia. Los largos de
corte incluyen los puentes del bus de alimentación.

**Optimizador.** Cada banda tiene cinco variables libres `[ra, rr, yt, gap, dz]`: radios del vértice excitado y de las
rodillas del reflector, `|y|` de las puntas, separación punta a punta y `dz`, la distancia vertical hasta la banda de
frecuencia inmediatamente superior de la pila (la de mayor frecuencia es la referencia y no tiene `dz`). `dz` se busca entre
`--stack-pitch` y `--stack-max`, de modo que los largos de los elementos y las distancias entre las antenas de cada banda se
optimizan juntos sobre la estructura completa. Si una dimensión radial de la banda más baja termina en su cota superior, el
registro sugiere un radio máximo mayor para optimizar de nuevo desde las dimensiones actuales. La búsqueda se hace en tres etapas: A (espacio libre,
malla gruesa, banda por banda), B (todas las bandas juntas con la malla regular sobre el suelo pedido; una sola banda
participa solo sobre suelo real) y C (pulido a la escala final).

Una optimización nunca reinicia las dimensiones ya optimizadas. Cada banda lleva una marca *tuned* (se guarda en el proyecto)
que se activa cuando el optimizador la ajustó junto con el resto de la antena. Las bandas sin la marca (la primera corrida, o
después de *Calcular dimensiones iniciales*) pasan por las tres etapas. Cuando se mezclan bandas con la marca y bandas nuevas,
la fase 1 ejecuta las tres etapas solo para las bandas nuevas, con las demás presentes en la estructura pero sin cambios, y la
fase 2 ejecuta las etapas B y C sobre todas las bandas partiendo de sus dimensiones actuales. Los proyectos guardados sin la
marca cuentan como optimizados salvo que sus dimensiones sigan siendo la plantilla inicial.

**Zona de alimentación y malla.** El hueco de la fuente, los alambres en cono que se acercan a él y los tramos del bus
vertical se segmentan con una misma longitud (`Settings.feed_zone_h_m`, 0.03 m por defecto, dividida por la escala de
segmentación, sin bajar de 8 radios del alambre). Fuera de esa zona cada alambre usa la longitud de segmento regular y solo se
subdivide donde otro alambre no conectado pasa cerca (segmento de como mucho el doble de esa distancia; segmentos vecinos
que difieren como máximo en un factor 2 dentro de un alambre y menos de 5 en las uniones). Ningún segmento de la estructura
mide menos de 8 radios del alambre (un tramo de alambre que ya es más corto conserva un segmento).

**Simetría y velocidad.** La antena es simétrica respecto del plano X-Z, así que las simulaciones usan la mitad `y >= 0` más
una tarjeta `GX` (unas 2.5 veces más rápido, resultados idénticos; se verifica al ejecutar). Los candidatos del optimizador se
evalúan en paralelo (`--jobs`), los repetidos salen de una caché, las geometrías inválidas se descartan antes de simular, el
barrido fino y el ampliado forman un único lote de frecuencias independientes y las etapas con una mejora total inferior al
0.1 % omiten las pasadas restantes. Ese lote se reparte en procesos nec2c dimensionados por su coste estimado (el deck se construye una vez por lote, las integrales de Sommerfeld del suelo cuentan como un coste fijo por frecuencia y una compuerta compartida mantiene el número de procesos nec2c simultáneos en `--jobs` o menos, por muchos candidatos que se puntúen a la vez y también en la verificación de convergencia). Los candidatos cuyas dimensiones coinciden hasta el nanómetro cuentan como uno.

**Escala final.** El último pulido, los barridos finales, el deck exportado y la referencia de la verificación de
convergencia usan la misma escala de segmentación (`--final-scale`, 2 por defecto), de modo que lo optimizado es lo informado.

**Pico del diagrama.** Ganancia, ángulo de salida y azimut se interpolan (parábola) entre las muestras del diagrama; el F/B es
el promedio en las elevaciones a menos de 10° del ángulo de salida. Las muestras numéricamente nulas que nec2c imprime en el
horizonte sobre suelo real (-199 / -999.99 dB) se descartan.

**Verificación de convergencia.** Se compara toda la estructura con 1, 1.5 y 2 veces la escala final en los bordes y el centro
de cada banda. Una banda aprueba si la impedancia central cambia menos del 10 % (respecto del mayor entre |Z| y Z0) y el ROE
menos de 0.2. Las bandas que no aprueban se marcan en el registro, la barra de estado, el informe de texto y el PDF:
confírmelas en el lugar.

**Límites.** No se modelan la línea de alimentación, el balun o choke, el dieléctrico de spreaders y cuerdas, ni los objetos
cercanos. Largo de corte = largo NEC × factor de aislación + 2 × tolerancia de punta. Las impedancias de un modelo multibanda
con alambres a pocos centímetros siguen siendo sensibles a la malla y el optimizador no valida contra otro solver. Verifique
siempre con un analizador, empiece largo y recorte 1-2 %, y use un choke de modo común 1:1 en el punto de alimentación. El
reflector U da mayor radio de giro que el W; el W reduce el radio a costa del F/B.

## Estructura del proyecto

| Archivo | Función |
| --- | --- |
| `hexbeam_studio.py` | Punto de entrada en la raíz del proyecto: inicia la GUI o la línea de comandos |
| `src/hexbeam.py` | Parser de la línea de comandos y función de entrada |
| `src/hexbeam_core.py` | Base de bandas, geometría 3D conforme, deck NEC-2, ejecución y lectura de nec2c |
| `src/hexbeam_opt.py` | Optimizador de la estructura completa, barridos, verificación de convergencia |
| `src/hexbeam_build.py` | Lista de corte, soportes, marcas sobre los spreaders, plan de compra |
| `src/hexbeam_pattern.py` | Remuestreo suave de las tablas del diagrama de radiación |
| `src/hexbeam_plots.py` | Vista lateral, ROE / impedancia, patrones, superficie 3D |
| `src/hexbeam_report.py` | Exportaciones de texto, CSV y PDF |
| `src/hexbeam_plans.py` | Planos de construcción: las hojas A4 con las dimensiones calculadas |
| `src/hexbeam_run.py` | Presets de calidad, `optimise()` y `export_all()` compartidos por la CLI y la GUI |
| `src/hexbeam_gui.py` | Interfaz CustomTkinter |
| `src/hexbeam_project.py` | Carpetas de proyecto: nombres, guardado atómico, archivos de diseño, estado de la interfaz y resultado |
| `src/i18n/` | Un módulo por idioma (`lang_en.py`, `lang_es.py`, `lang_it.py`) |
| `nec_win/` | `nec2c.exe` para Windows, que ese sistema encuentra automáticamente |
| `tests/` | Pruebas unitarias |
| `tools/make_screenshots.py` | Regenera las capturas de esta documentación |

## Pruebas

```bash
python3 -m unittest discover -s tests -v
xvfb-run -a python3 -m unittest discover -s tests -v    # incluye la prueba de la GUI (necesita pantalla)
```

Las pruebas que necesitan `nec2c` se omiten si no está instalado.

## Idiomas

Cada idioma es un archivo independiente `src/i18n/lang_<código>.py` con `STRINGS` (textos de la interfaz y de los informes) y
`HELP` (ayudas, de hasta 1024 caracteres cada una). Para añadir un idioma copie `lang_en.py` como `lang_xx.py` y traduzca los
valores; aparece solo en el selector de idioma y en `--lang`. Las pruebas comprueban que todos los idiomas tengan las mismas
claves y los mismos marcadores de formato.

## Regenerar las capturas

```bash
xvfb-run -a -s "-screen 0 1500x950x24" python3 tools/make_screenshots.py --out docs/images
```

El script optimiza un diseño pequeño por cada idioma y guarda cada pestaña en `docs/images/<idioma>/`, junto con tres hojas de
muestra de los planos de construcción (`16_plan_assembly`, `17_plan_marks`, `18_plan_band`). Para reescribir solo las hojas de
muestra, sin GUI, pantalla ni `nec2c`, a partir de las dimensiones iniciales del diseño:

```bash
python3 tools/make_screenshots.py --out docs/images --plans-only
```

## Licencia

Copyright (C) 2026 Emiliano Gonzalez - LU3VEA

Este programa es software libre: puede redistribuirlo y/o modificarlo bajo los términos de la Licencia Pública General de GNU
publicada por la Free Software Foundation, ya sea la versión 3 de la Licencia o (a su elección) cualquier versión posterior.
Se distribuye con la esperanza de que sea útil, pero SIN NINGUNA GARANTÍA, ni siquiera la garantía implícita de
COMERCIABILIDAD o IDONEIDAD PARA UN PROPÓSITO PARTICULAR. Consulte el archivo [LICENSE](LICENSE) para el texto completo (en
inglés).

Referencias: G3TXQ, *Broadband Hexbeam* (AntennaX, 2007); N1HXA, Hexbeam (Communications Quarterly, 1996); notas de hexbeam
de W1GQL; haz W reflejado de DL7IO; NEC-2 (Burke y Poggio, LLNL).
