# Documentacion/Decisiones de diseno.md — Supuestos y decisiones del agente

Formato: fecha · qué se decidió · por qué · qué pasa si está mal.

## Fase 0 (2026-10-14)

1. **Entorno.** KiCad 10.0.6 (`kicad-cli` y Python con `pcbnew` 10.0.6) en Linux. El ejercicio de práctica del curso
   (`SNES PRO MICRO CLAUDE` copiado a `practica/`) termina en `RESULTADO: CON ERRORES` por `min_clearance` y
   `min_track_width` sin definir, tal como dice la guía: el script y el entorno funcionan.
2. **Pinout del ESP32-S3 SuperMini.** No hay foto de la serigrafía en `datasheets/`. El orden de la sección 2 sale de
   la huella comunitaria del módulo (github.com/9veedz/esp32s3supermini, solo se leyó; no se usa en el PCB) y coincide
   con los 18 pines laterales que lista el fabricante (5V, GND, 3V3, TX/43, RX/44, GPIO1–13). *Si está mal:* un
   botón responde en otro GPIO (se arregla en el firmware) o, si están cambiadas las filas, el 5V o el GND caen en un
   pin de botón. **El grupo debe fotografiar el módulo del DEC y compararlo con la tabla antes de la Fase 4.**
3. **Separación entre filas del módulo = 15.24 mm (nominal).** Falta la medida con calibre (sección 11). *Si está
   mal:* el módulo no entra en los sockets; se corrige moviendo J1 en la Fase 3.
4. **Huellas verificadas en la librería oficial de KiCad 10:**
   - `SW_PUSH_6mm`: pads "1" en (0, 0) y (6.5, 0); pads "2" en (0, 4.5) y (6.5, 4.5); pad 2.0 / taladro 1.1
     (anillo 0.45 mm). Centro del botón en (+3.25, +2.25).
   - `SW_Cherry_MX_1.00u_PCB`: pad 1 en (0, 0), pad 2 en (−6.35, 2.54), pad 2.2 / taladro 1.5 (anillo 0.35 < 0.40);
     agujero central Ø4 y dos tetones Ø1.7 sin cobre. Centro del switch en (−2.54, +5.08). Se amplía el pad a 2.4 mm
     (anillo 0.45).
   - `SW_Tactile_SPST_Angled_PTS645Vx31-2LFS`: pads 1 (0, 0) y 2 (4.5, 0), 1.75 / 0.99 (anillo 0.38 < 0.40); dos
     anclajes metalizados sin número en (−1.25, 2.49) y (5.76, 2.49). Cuerpo de y = −2.59 a 4.2 y actuador hasta
     y = −3.15 (capa F.Fab): el actuador apunta a −Y. Se amplía el pad a 1.9 mm (anillo 0.455).
   - `PinSocket_1x09_P2.54mm_Vertical`: pad 1.7 / taladro 1.0 (anillo 0.35). Se amplía a 1.9 mm, igual que en el
     mando SNES.
   - **No hay huella oficial de switches de perfil bajo** (Kailh Choc ni Redragon/Outemu) en KiCad 10. Por eso A, B,
     X e Y usan la huella Cherry MX (sección 11, primera duda).
   Las ampliaciones de pad generarán 8 avisos `lib_footprint_mismatch` en el DRC (J1, J2, SW5–SW8, SW11, SW12),
   esperados y autorizados en la sección 11.
5. **Símbolos:** `Switch:SW_Push`, `Connector_Generic:Conn_01x09`, `Mechanical:MountingHole`, copiados íntegros. No
   hay símbolo oficial del ESP32-S3 SuperMini; se representa con J1 y J2, como el Pro Micro en el mando SNES.
6. **Botones que no especificó el grupo en el chat:** L y R como gatillos en ángulo recto en el borde superior, y
   Select/Start como pulsadores 6x6. Los dejó escritos el grupo en la especificación (secciones 1 y 4).
7. **Riesgos DFM vistos:**
   - El cuerpo de L y R sobresale 1 mm del borde superior y el actuador 1.5 mm. Es a propósito (gatillo), pero JLCPCB
     solo fabrica la placa; la carcasa debe dejar la abertura.
   - Rombo ABXY con switches a 16 mm del centro: las tapas estándar de 18 mm chocarían en las esquinas. La
     especificación pide tapas redondas de Ø ≤ 14 mm impresas en 3D.
   - Los agujeros M2 quedan concéntricos con las esquinas (radio 6 mm): 4.9 mm de FR4 hasta el borde.

## Fase 0, preguntas abiertas para el grupo

1. ¿Los switches del profesor son compatibles Cherry MX? Si son Redragon de perfil bajo, hay que conseguir su huella.
2. Foto de la serigrafía del ESP32-S3 SuperMini y medida entre filas con calibre.
3. Continuidad de las patas de los pulsadores 6x6 con el multímetro.

## Fase 1 (2026-10-14)

8. **Esquemático generado por script** (`scripts/gen_esquematico.py`, adaptado del mando SNES). La posición de cada
   pin se lee del símbolo oficial en vez de escribirla a mano. UUID deterministas: re-ejecutarlo da el mismo archivo.
9. **Valores para agrupar la BOM:** `TACT-6x6-THT` (cruceta, Select, Start), `SWITCH-MX` (A, B, X, Y) y
   `TACT-6x6-ANGULO` (L, R). El nombre de cada botón y su GPIO van en el campo Description y en un texto junto al
   símbolo.
10. **GND con etiquetas globales**, como en el mando SNES: no hay pines de alimentación en el circuito y el ERC queda
    limpio.
11. **Agujeros H1–H4 con `in_bom no`**, como el símbolo y la huella oficiales (si no, la paridad avisa).
12. **Tablas globales de librerías.** En un KiCad recién instalado sin `sym-lib-table`/`fp-lib-table` el ERC da 36
    avisos "la configuración no incluye la librería…". Se copiaron las tablas por defecto de KiCad 10 y el ERC quedó
    en 0 avisos. En sus computadores, KiCad las crea la primera vez que se abre.
13. **`netlist.csv` comparada con la sección 5:** coinciden las 12 señales, GND en J2.2 y los 5 pines sin uso
    (J1: 1, 2, 5; J2: 1, 3). `BOM.csv` y `netlist.csv` se regeneran con `scripts/gen_documentos.py`.
14. **`sexp.py`** ahora escapa los saltos de línea dentro de los textos (`\n`), para los textos de dos líneas bajo J1/J2.

## Fase 2 (2026-10-14)

15. **PCB construido con el API `pcbnew`** (`scripts/gen_pcb.py`, adaptado del mando SNES) a partir de la netlist del
    esquemático. Cada huella lleva FPID, Description y la ruta del símbolo; los pines sin uso reciben su red
    `unconnected-(...)`. Resultado: paridad esquemático-PCB en 0.
16. **Comprobaciones dentro del script:** pin 1 de J1/J2 en (72.62, 4.0) y (57.38, 4.0), pin 9 en y = 24.32, ambos en
    B.Cu; centro de cada botón igual al de la sección 6 (cruceta en (27, 34) ± 8 mm, ABXY en (103, 34) ± 16 mm).
17. **Pads ampliados** solo en los pads con número (señal/GND): MX a 2.4 mm, ángulo recto a 1.9 mm, sockets a 1.9 mm.
    Los anclajes metalizados de L/R (sin número, sin red) y los agujeros NPTH quedan como en la librería.
18. **Ruteo con `scripts/rutear.py`** (el A* del mando SNES, sin cambios): solo F.Cu, sin vías. Se agregó como
    obstáculo un círculo de 3 mm en el centro de la cruceta (27, 34) para dejar libre el pivote de la tapa. De 30
    soluciones comparadas se guardó la más corta: **76 segmentos, 437 mm, 0 vías** (cota inferior euclídea 410 mm).
    No hizo falta reasignar ningún pin: la asignación de la sección 5 se rutea entera en F.Cu.
19. **Pistas bajo botones.** La pista de LEFT pasa entre las dos filas de pads de RIGHT, y las de A y B pasan bajo
    el cuerpo del switch Y. Es cobre cubierto por máscara bajo un cuerpo de plástico: el DRC lo acepta y no es un
    módulo que se suelde por esa cara. Si el grupo prefiere evitarlo, se puede pedir en la Fase 3 cambiando pines.
20. **Zona GND en B.Cu** de todo el contorno (0.3 mm del borde), alivios térmicos de 0.5 mm. Plano continuo, sin
    pistas; los anclajes de L/R sin red quedan aislados dentro del plano.
21. **Serigrafía:** nombre de cada botón en F.SilkS (1.0 mm / 0.15 mm), UP a la izquierda de su pulsador para no caer
    sobre la pista de LEFT; referencias de L y R movidas junto a su nombre porque la posición de la librería cae
    sobre los pads. En B.SilkS: "USB", "1" junto al pin 1 de J1/J2 y "ESP32-S3 SuperMini", espejados para leerse
    desde atrás.
22. **Avisos DRC esperados:** 8 × `lib_footprint_mismatch` (J1, J2, SW5–SW8, SW11, SW12) por los pads ampliados
    (decisión 4 y sección 11). Ningún otro aviso.
23. **Render 3D:** los switches MX no tienen modelo 3D en la librería de KiCad 10; en `3d_top.png` se ven solo su
    serigrafía y sus agujeros. Los pulsadores 6x6, L/R y los sockets sí aparecen. El render confirma que el
    actuador de L y R sale por el borde superior.
24. **Costo:** la placa mide más de 100 x 100 mm en un eje (130 mm), así que en JLCPCB no entra en la tarifa mínima de
    placas pequeñas. Achicarla obligaría a juntar el rombo ABXY (las tapas chocarían) o a mover la cruceta.

## Fase 3 (2026-10-15) — corrección pedida por el grupo

Pedido del grupo: "sin los botones de L y R". Se corrigió SOLO eso (especificación v1.1):

25. **Se quitaron SW11 (L) y SW12 (R)** del esquemático, la BOM, la netlist y el PCB. Ningún otro botón, pin ni
    posición cambió. Las decisiones 4, 6, 7, 17, 20, 21 y 23 que hablaban de L/R ya no aplican.
26. **GPIO1 (J1.3) y GPIO13 (J2.4) quedan libres**, marcados como no conectados. Ahora sin uso: J1 1, 2, 3, 5 y J2 1, 3, 4.
27. **Efecto de seguridad:** con R en GPIO1, si las filas del módulo estuvieran al revés (decisión 2), el botón R
    habría quedado en el pin de 3.3 V y al apretarlo haría corto a GND. Sin L ni R, un módulo con las filas al revés
    ya no hace cortos: los botones quedan en otros GPIO o simplemente no responden. Igual hay que verificar con la
    foto, pero el error ya no rompe nada.
28. **Ruteo nuevo** con el mismo router y la misma semilla: **67 segmentos, 369 mm, 0 vías** (cota inferior 347 mm).
29. **Avisos DRC esperados:** 6 × `lib_footprint_mismatch` (J1, J2, SW5–SW8) por los pads ampliados. Ningún otro aviso.
30. **Serigrafía:** el texto de la placa pasa a `ANDES PAD v1.1 - IND474 G2 - 2026`.
31. **Pinout confirmado con la referencia del DEC** (la guía acepta "una referencia bien documentada"): la imagen del
    instructivo del ESP32-S3 SúperMini en dec.uai.cl muestra, por la cara de componentes y con el USB arriba, la fila
    TX, RX, GP1…GP7 a la izquierda y 5V, GND, 3V3, GP13…GP8 a la derecha; la vista inferior aparece espejada. Coincide
    con la sección 2 y con la huella comunitaria. Copia en `datasheets/`. Sigue pendiente la foto del módulo real.
32. **Hojas de datos en Markdown** en `datasheets/` (`ESP32-S3_SuperMini.md`, `botones.md`), como pide la guía.
33. **Prueba de impresión 1:1:** `scripts/gen_impresion.py` genera `verificacion/impresion_1a1.pdf` (F.Cu + F.SilkS +
    Edge.Cuts en A4 horizontal, con una regla de 100 mm para comprobar la escala). La foto de la prueba con los
    componentes encima la tiene que tomar el grupo.

## Fase 4 (2026-10-15)

34. **Autorización.** El grupo pidió el 2026-10-15 "cumplir con todo lo que pedía el profesor" para la entrega; se
    generaron los archivos de fabricación con ese pedido. Quedan pendientes las revisiones físicas (foto del módulo,
    calibre, impresión 1:1, visor de JLCPCB): si alguna encuentra un problema, se vuelve a la Fase 3 y se regeneran.
35. **Gerbers y taladros** con los dos comandos de la guía (`kicad-cli pcb export gerbers` y `pcb export drill` con
    PTH y NPTH separados), más los mapas de taladros en PDF. Zip: `fabricacion/ANDES_PAD_gerbers.zip`, 12 archivos.
36. **Revisión del zip con otro programa** (`scripts/revisar_gerbers.py`, librería gerbonara): 7 capas, contorno
    130 x 64 mm, 50 taladros metalizados y 16 sin cobre, como en las estadísticas de `verificar.py`. La serigrafía
    superior no está espejada; la posterior se lee al derecho desde atrás.
37. **Interactive HTML BOM** (`fabricacion/ANDES_PAD_ibom.html`), generada con el plugin oficial que recomienda la
    guía (github.com/openscopeproject/InteractiveHtmlBom, clonado y ejecutado con el Python de KiCad). Excluye H1–H4.
38. **Sin F.Paste, BOM ni CPL de ensamblaje:** la placa es solo THT y se suelda a mano.

## Revisión de ergonomía (2026-10-16)

39. **Plantilla a tamaño real** para probar la comodidad con las manos, como recomendó el profesor:
    `scripts/gen_plantilla.py` genera `verificacion/plantilla_tamano_real.pdf` (A4 horizontal, 2 páginas). Página 1:
    silueta de la placa con las tapas que toca el usuario (cruz de 26 mm, tapas Ø14 mm de A/B/X/Y, Select/Start), el
    módulo por detrás, los agujeros M2 y una carcasa sugerida de +6 mm (punteada; la carcasa aún no está diseñada).
    Página 2: la prueba 1:1 de cobre. Lo que el grupo cambie después de probarla entra como corrección de Fase 3.

## Fase 3 (2026-10-16) — L y R de vuelta, pedido del profesor

Pedido del grupo: "sí vamos a usar L y R; los botones van a ser como los 6x6 pero más largos y verticales".
Especificación v1.2. Se corrigió SOLO eso:

40. **L (SW11) y R (SW12)** son pulsadores 6x6 verticales de actuador largo, huella `SW_PUSH_6mm_H13mm`. Sus pads son
    idénticos a los del `SW_PUSH_6mm` (comprobado en la librería): el alto de 13 mm solo cambia el modelo 3D, así que
    sirve cualquier 6x6 de actuador largo que encuentren. **Supuesto:** "más largos" = actuador alto, no un botón
    rectangular; si era otra cosa, se cambia la huella en la Fase 3.
41. **Posición:** esquinas superiores, centros en (14, 7) y (116, 7), simétricos respecto al centro de la placa
    (x = 65), donde descansan los índices al tomar el control. Lejos de los agujeros M2 (≥ 3 mm del cuerpo a la
    cabeza del tornillo) y fuera del courtyard del switch X.
42. **Pines:** L en GPIO13 (J2.4) y R en GPIO1 (J1.3), los mismos de la v1.0. Ya no quedan GPIO libres en los costados
    del módulo. La advertencia de la decisión 27 vuelve a aplicar: si las filas del módulo estuvieran al revés, R
    caería en 3V3. El pinout está confirmado con la imagen del DEC (decisión 31); falta la foto del módulo real.
43. **Ruteo nuevo:** **81 segmentos, 467 mm, 0 vías** (cota inferior 441 mm). DRC 0, paridad 0, mismos 6 avisos
    `lib_footprint_mismatch` (las huellas de L/R no se modifican).
44. **Serigrafía:** texto de la placa `ANDES PAD v1.2 - IND474 G2 - 2026`. La plantilla de ergonomía ahora dibuja L y R.

## Fase 4 (2026-10-16) — regenerada con L y R

45. Gerbers, taladros, zip, BOM interactiva, `impresion_1a1.pdf` y `plantilla_tamano_real.pdf` regenerados desde la
    placa v1.2 con los mismos comandos. `scripts/revisar_gerbers.py`: 7 capas, 130 x 64 mm, **58 taladros
    metalizados** (8 más por L y R) y 16 sin cobre: OK. Siguen pendientes las revisiones físicas de la decisión 34.

## Revisión con fotos de los componentes reales (2026-10-16)

46. **Pinout verificado con la foto de nuestro módulo** (`datasheets/foto_serigrafia_modulo_DEC.jpg`): con el USB
    arriba y los componentes a la vista, la fila izquierda dice TX, RX, 1, 2, 3, 4, 5, 6, 7 y la derecha 5V, GND, 3V3,
    13, 12, 11, 10, 9, 8 (la etiqueta "BAT" de arriba a la derecha es del LED de batería, no un pin). Coincide con la
    sección 2: el riesgo de las decisiones 27 y 42 (R en 3V3) queda descartado. Falta solo la medida con calibre.
47. Se guardaron también las fotos de los switches mecánicos y de los pulsadores en `datasheets/`.

## Fase 3 (2026-10-16) — L y R en ángulo recto (fotos del grupo)

El grupo mandó fotos de los pulsadores reales y confirmó que L y R son los **6x6 en ángulo recto con soporte metálico
y actuador largo** ("Sí, esos (en ángulo)"). Especificación v1.3. Esto reemplaza el supuesto de la decisión 40:

48. **Huella** `Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx83-2LFS` (oficial de KiCad, C&K PTS645 en ángulo,
    el formato más común de estos pulsadores): 2 pines de señal Ø0.99 a 2.25 mm por delante del soporte y 2 patas del
    soporte metálico Ø1.3 a 6.5 mm entre sí. **Supuesto:** los del DEC tienen ese mismo patrón; se comprueba poniendo
    un pulsador sobre `impresion_1a1.pdf`. Si no calza, se cambia solo la huella.
49. **Avisos DRC esperados: 8 × `lib_footprint_mismatch`** (J1, J2, SW5–SW8 de la decisión 29, más SW11 y SW12): a
    las huellas de L y R se les amplió el pad a 1.9 mm para tener anillo ≥ 0.40 mm al soldar a mano (el pad original
    de 1.5 mm con agujero de 1.3 deja 0.10 mm). Ningún otro aviso.
50. **Posición:** origen de la huella en (11.75, 2.6) y (113.75, 2.6), rotación 0, de modo que el frente del cuerpo
    queda en el borde superior (y = 0) y el actuador sale unos 6 mm hacia afuera, como gatillo. Centros del botón en
    x = 14 y x = 116, los mismos de la v1.2, simétricos respecto a x = 65. Ningún cobre a menos de 0.3 mm del borde
    (DRC 0). La carcasa debe dejar una ranura de ~4 mm en el borde superior para cada actuador.
51. **Pines sin cambio:** L en GPIO13 (J2.4), R en GPIO1 (J1.3); pad 1 señal, pad 2 GND (los dos pines del contacto).
52. **Ruteo nuevo:** **76 segmentos, 462 mm, 0 vías** (cota inferior 435 mm). ERC 0, DRC 0 errores, 0 sin conectar,
    paridad 0 (`verificacion/salida_verificar.txt`).
53. **Serigrafía y documentos:** texto `ANDES PAD v1.3 - IND474 G2 - 2026`; la referencia SW11/SW12 va al lado del
    cuerpo para no tapar las etiquetas. BOM, README y la plantilla de ergonomía dibujan L y R en ángulo recto, con el
    actuador fuera del borde.


## Fase 4 (2026-10-16) — regenerada con L y R en ángulo recto

54. Gerbers, taladros, zip, BOM interactiva, `impresion_1a1.pdf` y `plantilla_tamano_real.pdf` regenerados desde la
    placa v1.3 con los mismos comandos (autorización de la decisión 34). `scripts/revisar_gerbers.py`: 7 capas,
    130 x 64 mm, **58 taladros metalizados** (24 de 6x6, 18 de sockets, 8 de MX, 4 pines + 4 soportes de L/R) y 16 sin
    cobre: OK. Siguen pendientes las revisiones físicas de la decisión 34 y probar L/R sobre la impresión 1:1 (48).

## Prueba de impresión con medidas (2026-10-16)

55. A pedido del grupo, `impresion_1a1.pdf` ahora tiene dos hojas: (1) la placa 1:1 con el centro de cada componente
    marcado y acotado desde la esquina superior izquierda, cotas de placa, agujeros M2 y sockets, y una tabla de
    posiciones; (2) la ficha de medidas de cada tipo de componente (6x6, 6x6 en ángulo recto, MX, sockets + módulo,
    placa y M2, tapas impresas), con escala indicada y siluetas 1:1. Las posiciones y pads se leen del `.kicad_pcb`
    y los cuerpos del dibujo F.Fab de cada huella oficial. Corrección: entre las patas del MX hay 6.35 mm en x y
    2.54 en y (6.84 en línea recta); el README decía "6.8 en X".

## Fase 3 (2026-10-19) — ajustes con la información real de los componentes

El grupo no tiene los componentes a mano ni puede imprimir la prueba 1:1 antes del cierre del buzón (miércoles 21,
14:00). Mandó el link del profesor de los pulsadores en ángulo recto y dijo que los switches son Redragon "típicos".
Con eso se revisó cada huella contra datos publicados en vez de medidas propias:

56. **L y R:** el plano del pulsador del link del profesor (`datasheets/pulsador_angulo_recto_plano.jpg`) da pines a
    4.5 mm y 2.5 mm hasta el soporte, igual que la huella; pero las patas del soporte están a **7.2 ± 0.5 mm**, no a
    7.01. En `gen_pcb.py` (`SOPORTE_ANGULO`) se centran a 7.2 mm sobre el botón y el taladro pasa de 1.3 a **1.5 mm**
    (pad 2.3, anillo 0.4): la lámina de 1.0 x 0.4 mm entra con holgura aunque la pata venga 0.3 mm corrida. Los pines
    de contacto (lámina 0.7 x 0.3) entran en el taladro de 0.99. El largo H del botón (4.3 a 10 mm) no cambia la
    placa, solo cuánto sale del borde. Mismo ruteo (76 segmentos, 462 mm, 0 vías), ERC 0, DRC 0, paridad 0, 8 avisos
    `lib_footprint_mismatch` ya explicados (decisión 49).
57. **Separación entre filas del módulo, 15.24 mm, se mantiene** sin calibre: la confirman dos huellas KiCad
    independientes (9veedz y Olyveon, filas en ±7.62) y el ancho de 18 mm del módulo con pines en grilla de 2.54
    (`datasheets/ESP32-S3_SuperMini.md`). Si alguien la mide y da otra cosa, se cambia solo la x de J1/J2.
58. **Switches y pulsadores 6x6 sin cambios:** los Redragon de perfil normal son MX de 3 patas (mismo patrón que la
    huella; los agujeros de 1.7 para tetones quedan vacíos). El 6x6 estándar tiene patas a 6.5 x 4.5 mm con las
    enfrentadas unidas, como supone la huella, y no entra girado 90°: se elimina el riesgo de "botón siempre apretado".
59. **Prueba de impresión 1:1:** queda pendiente la foto con los componentes encima (el grupo no pudo imprimir). Lo que
    esa prueba iba a detectar (patas que no calzan) se cubrió con los planos de las decisiones 56 a 58.

## Corrección del profesor (2026-10-23) — v1.4

El profesor devolvió tres documentos (reporte de revisión con nota sugerida 6.3, sugerencias de corrección y estudio
ergonómico). El grupo pidió aplicar lo que dicen. Sin errores bloqueantes; se aplicó todo lo que se puede hacer sin los
componentes en la mano:

60. **Rombo ABXY de radio 12 con los MX girados 45°** (estudio ergonómico, propuesta principal). Centros nuevos A (115,
    34), B (103, 46), X (103, 22), Y (91, 34), mismo centro (103, 34). Con los MX alineados a los ejes, r = 16 era el
    mínimo para que no chocaran las carcasas de 15.6 mm; girados, los vecinos quedan enfrentados por una cara: paso
    vecino 22.6 → 17 mm, opuestos 32 → 24 mm, X entra en el alcance del pulgar (42.6 mm de la base) y B sale de la
    zona de reposo. Tapas redondas de Ø14 (quedan 3 mm entre vecinas). `gen_pcb.py` tiene ahora `ROTACION` y comprueba
    cada centro con la rotación. Se descartó la alternativa (tapas de Ø18 sin tocar la placa) porque no acorta el
    alcance a X. Especificación v1.4. Si el grupo prefiere la alternativa, se vuelve a la v1.3 cambiando
    `POSICIONES`/`ROTACION`.
61. **Pistas de 0.4 mm** (antes 0.2), `ANCHO_PISTA` en `rutear.py` y net class Default. El mínimo del DRC sigue en 0.2.
    Separación mínima real entre pistas: 0.6 mm.
62. **Todos los tramos a 0/45/90°.** El último tramo de cada ruta iba recto desde la rejilla de 0.2 mm al centro del
    pad (que está fuera de la rejilla) con ángulo libre: 36 de 76 tramos. Ahora `rutear.py` (`codo`) lo hace con 1 o 2
    tramos a 0/45/90° que quedan dentro del pad. Comprobado: 111/111 tramos a 0/45/90/135°. El router también se
    corrigió para que el margen al borde se mida bien fuera de las esquinas redondeadas.
63. **Serigrafía de orientación del módulo:** en B.SilkS, contorno del módulo de 18 x 23.5 mm, flecha hacia el borde
    del USB-C y `CHIP Y USB-C HACIA AFUERA`; en F.SilkS, `MODULO POR DETRAS: COMPONENTES AFUERA, USB ARRIBA`. La
    ventana del USB-C en la carcasa (≥ 13 x 8 mm en x = 65) impide además enchufarlo girado 180°. DRC sin avisos de
    serigrafía.
64. **Esquemático autodescriptivo:** J1 y J2 usan dos símbolos propios (`ANDES_PAD.kicad_sym`: `SuperMini_Fila_TX` y
    `SuperMini_Fila_5V`) con el nombre real de cada pin, pines `passive`, misma numeración y huella; GND es `power:GND`
    con un `PWR_FLAG`; hoja A4 con los botones agrupados por bloque. Las redes, referencias y pines no cambian (ERC
    0/0, paridad 0); en `netlist.csv` solo cambia el nombre automático de los pines sin uso.
65. **BOM por secciones con fabricante, MPN y proveedor:** Componentes (los MX marcados como préstamo del profesor),
    No se compra (módulo del DEC), Impresión 3D (tapas) y Hardware mecánico (tornillos M2; H1–H4 ya no van como
    componente). Los MPN de
    catálogo (Omron B3F-1000 / C&K PTS645SL50-2 LFS, C&K PTS645VL83-2 LFS, Cherry MX1A-E1NW, Sullins PPTC091LFBN-RC)
    son equivalentes de referencia con el mismo patrón de patas; hay que confirmarlos antes de comprar. Precios sin
    completar.
66. **Decisiones que el estudio deja al grupo, con la opción tomada por defecto:** largo H de L/R = **9 mm** (la caja
    del link del profesor trae de 4.3 a 10 mm; el que midió el grupo asoma 6.5 mm y quedaría casi a ras de una carcasa
    de +6 mm); tapa en cruz de **24 mm** (antes 26; referencia 22–24); 6x6 de 5 mm en la cruceta y Select/Start (se
    pueden usar de 9.5 o 13 mm con la misma huella si la carcasa queda alta). Ninguna cambia la placa.
67. **No aplicado (opcional en la revisión):** patas del soporte de L/R a GND. Son pads sin número; para darles red
    habría que modificar el símbolo y la huella, y el profesor lo marca como opcional. Siguen como islas aisladas.
    Tampoco se asignó un modelo 3D a los MX (solo afecta el render).
68. **Sigue pendiente (físico, lo tiene que hacer el grupo):** medir con calibre la separación entre filas, la foto
    de la prueba 1:1, Update PCB from Schematic en la GUI, el visor de JLCPCB y, al recibir la placa, continuidad y
    primera energización (README, Montaje). Verificación de la v1.4: ERC 0/0, DRC 0 errores, 0 sin conectar, paridad
    0, los mismos 8 avisos `lib_footprint_mismatch` (decisión 49); `revisar_gerbers.py` OK (58 PTH, 16 NPTH).
69. **Pistas bajo cuerpos en la v1.4 (actualiza la decisión 19):** LEFT sigue pasando entre las filas de pads de RIGHT;
    A pasa bajo los cuerpos de X e Y, y B bajo el de Y (comprobado contra el cuadrado de 14 mm de cada MX girado). Es
    cobre bajo máscara y bajo plástico, en la cara donde no se suelda: el DRC lo acepta, igual que antes.

## Entrega para producción (2026-10-28)

70. El profesor pide para la entrega final una carpeta comprimida con el diseño KiCad, los Gerbers y una **carpeta de
    instrucciones**. Se agregó `instrucciones/` con producción en JLCPCB (archivo, opciones y revisión del visor),
    montaje y pruebas (piezas, orden de soldadura, continuidad, orientación del módulo, primera energización y notas
    para la carcasa), firmware (pines y cómo cargarlo) y un sketch de prueba que muestra cada botón en el Monitor Serie
    (usa solo funciones básicas de Arduino; se compiló contra un encabezado de prueba, falta cargarlo en el módulo
    real). Los tres documentos van también en un PDF. La placa no cambia respecto de la v1.4.

## Placa recibida (2026-11-13)

71. **Los switches Redragon prestados no entran en la huella MX.** El grupo lo comprobó con la placa fabricada. La
    decisión 58 los dio por compatibles MX a partir de una foto y de la descripción "Redragon típicos", sin medir las
    patas: era un supuesto equivocado (en la foto parecen de perfil bajo). La placa no se cambia: se compran 4
    switches **MX de perfil normal** (Cherry, Gateron, Outemu, Akko; 3 o 5 patas; patas a 6.35 mm en x y 2.54 en y
    respecto de la otra). La BOM queda así. Prueba de continuidad: GND del módulo en J2.2 (README, Montaje).


## Carcasa para imprimir v1 (2026-11-20)

72. Carcasa final en `carcasa/final/` (CadQuery, `carcasa_andes_pad.py`): tapa superior (color 1) por encima de los
    switches MX con huecos Ø15 para las tapas; bandeja inferior (color 2) con 16.5 mm libres bajo la PCB, tubos para
    4 tornillos M2 x 12 y ventana USB-C de 13 x 8; mangos atornillables (2 M2 x 10 c/u); gatillos L/R tipo bumper con
    pivote de filamento y tope contra la pared, en 4 variantes según cuánto sobresale el botón (1.5, 3, 4.5, 6 mm);
    cruceta con ala, pivote y 4 empujadores; Select/Start; tapas A/B/X/Y Ø14 con encaje MX girado 45° y letra grabada.
    Intersección de volúmenes con la placa y entre piezas = 0 (salvo `p1.5` contra el botón largo del modelo KiCad, a
    propósito). **Supuestos a confirmar:** altura de los switches MX nuevos que entregó el profesor (cuerpo 11.6 mm,
    vástago 15.2 mm sobre la PCB), encaje en cruz 4.2 x 1.4, eje del botón de L/R a 3.5 mm sobre la PCB, pulsadores
    6x6 de 5 mm. Se pidieron fotos de los switches; primero se imprimen las piezas de prueba (guía, sección 0).
73. **Switches A/B/X/Y definitivos (2026-11-20):** los que entregó el profesor son HUANO Brown (táctiles, sin clic),
    MX de perfil normal y 3 patas, equivalentes a Cherry MX Brown según la publicación (Granvela HUANO Brown, Amazon
    B092YZ1J6W). Las fotos del grupo coinciden con la publicación: carcasa superior transparente, base negra,
    vástago en cruz café, 2 patas metálicas y tetón central. Calzan en la huella MX de la placa (los agujeros de las
    patitas plásticas quedan vacíos) y en las tapas A/B/X/Y de la carcasa. Falta solo la prueba física: poner uno en la
    placa sin soldar e imprimir `tapa_A`.
74. **Una sola impresión (2026-11-20):** el grupo tiene una única oportunidad de imprimir, sin pruebas previas. Reemplaza
    lo de "primero se imprimen las piezas de prueba" de la decisión 72 (se quitó `prueba_esquina_L`). Las piezas chicas
    salen en variantes en la placa 3 (color 2) y se elige al armar: gatillos L/R `p1.5/3/4.5/6`, cruceta y Select/Start
    para pulsadores de `h4.3/5/6` mm, tapas A/B/X/Y con encaje normal (4.2 x 1.4), `_apretada` (4.1 x 1.3) y `_suelta`
    (4.3 x 1.5). Cada variante va marcada: número grabado en los gatillos, 1-3 puntitos bajo el ala de cruceta y
    Select/Start, 0-2 puntitos bajo el disco de las tapas. Más margen en lo que no se puede corregir: bandeja más honda
    (base en z = -21.5, ~4 mm libres bajo el módulo), ventana USB-C de 13 x 11 mm, ranuras L/R de 5 x 6 mm, agujeros del
    pivote de 1.9 (orejas) y 2.2 mm (gatillo), columna de las tapas de Ø5.3. Si mangos o gatillos fallan, el control
    funciona sin ellos. Comprobado: 33 STL + 3 placas cerrados, intersecciones = 0 (salvo `p1.5`, a propósito).
75. **Colores (2026-11-20):** el profesor indicó que solo hay filamento gris y naranjo. Color 1 = **gris** (tapa
    superior); color 2 = **naranjo** (bandeja, mangos, gatillos, cruceta, Select/Start y tapas A/B/X/Y), para que los
    botones resalten sobre la tapa. Las placas se renombraron `1_GRIS_...`, `2_NARANJO_...`, `3_NARANJO_...`. La
    geometría no cambia; invertir los colores es solo cambiar el filamento.
76. **Firmware del mando (2026-11-20):** `instrucciones/firmware_mando/andes_pad/andes_pad.ino`, solo con las librerías
    del paquete esp32 de Espressif (USB, USBHIDGamepad, USBHIDKeyboard, Preferences), sin librerías externas. Modo
    mando (por defecto): A/B/X/Y = botones 1-4, L/R = 5-6, SELECT/START = 7-8, cruceta como hat y stick izquierdo a la
    vez (`MODO_CRUCETA`). Modo teclado (SELECT al enchufar; START vuelve a mando; queda guardado): flechas, X/Z/S/A,
    Q/W, Shift der./Enter (teclas de RetroArch). Antirrebote 5 ms, LED GPIO48 verde/azul. **No se compiló con el
    paquete real** (no está instalado aquí): se revisó contra los encabezados oficiales de arduino-esp32 y con una
    revisión de sintaxis de g++. Si al compilar sale un error, corregirlo con el mensaje exacto.
77. **Filtro por fuga en J2 (2026-11-27):** con el control enchufado, al apretar LEFT la patita de DOWN baja a 1.37 V y la
    de SELECT a 1.85 V (deberían quedar en 3.3 V): fuga resistiva de ~30-60 kΩ entre patitas vecinas del lado J2
    (probable flux), que el pitido del multímetro no detecta. Pedido del profesor: filtrar en el código. Los 6 botones
    de J2 (UP, DOWN, LEFT, RIGHT, SELECT, L) se leen con `analogReadMilliVolts` + pull-up reactivado con
    `gpio_pullup_en`: apretado si < 700 mV y a < 400 mV del más bajo de ese lado; antirrebote 15 ms (30 ms en la
    prueba). Se puede apagar con `USAR_FILTRO = false`. Arreglo de fondo: limpiar con alcohol isopropílico o poner
    pull-ups de 4.7 kΩ a 3V3. No probado en el hardware real.
78. **Módulo ESP32-S3 nuevo y filtro solo en DOWN/SELECT (2026-12-01):** se reemplazó el módulo (Mercado Libre) soldando
    solo 13 pines (GND + 12 GPIO; sin 5V, 3V3, TX, RX ni GPIO3, que no tienen conexión en la PCB). Con `firmware_prueba`
    10 botones salen limpios; DOWN (GPIO9) y SELECT (GPIO8) se activan juntos. Medido: apretando DOWN, SELECT queda en
    1.32 V; apretando SELECT, DOWN queda en 2.0 V (fuga resistiva, zona indefinida de la entrada digital). Como las
    pistas de esas redes están a ≥1.79 mm en todo el diseño, la fuga está en las patitas 8-9 del socket J2 (el par ya
    fallaba con el módulo anterior). El filtro por voltaje queda solo en DOWN y SELECT (`ANALOGICO`). Arreglo de fondo:
    limpiar entre esas dos patitas. Probado en el hardware con `firmware_prueba_filtro` (01-12-2026): sueltos
    3174 mV; SELECT apretado = 0 mV con DOWN en ~1500 mV y solo se informa SELECT. Filtro OK.


## 2026-12-11 — Firmware de la demo y mapeo final

Por solicitud de Paolo se publica la fuente exacta cargada: ADC independiente en doce entradas, mediana de tres lecturas, histéresis 350/500 mV (derecha 100/200), antirrebote 15 ms. GPIO y hardware sin cambios. X=B0, Círculo=B1, Cuadrado=B2, Triángulo=B3, Select=B8, Start=B9, L1=B4/LB y R1=B7/RT. Sprint automático y doble RT para adelantar balón según la ayuda de Blocky League. Compilación y hashes de escritura comprobados; pendiente confirmar L1/R1 en el juego. Persiste el límite observado de izquierda transitoria al iniciar abajo+derecha. Se conservan fuente anterior y respaldo de demo10-12; documentación actual en Programa del control/README.md.


## 2026-12-11 — Organización para la entrega

A petición de Paolo se simplifica el repositorio en seis carpetas con nombres descriptivos: Modelos 3D, Fotos, Presentacion, Placa electronica, Programa del control y Documentacion. Los archivos anteriores quedan en Documentacion/Archivo. Se actualizan los enlaces de navegación. No se modifican el programa, los modelos, KiCad, los PDF ni los archivos de fabricación. No se elimina ningún archivo original.
