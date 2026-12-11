# ANDES PAD

Control USB-C de 12 botones para jugar en el PC. ESP32-S3 SuperMini sobre una PCB propia de 130 × 64 mm, firmware que
funciona como mando USB o como teclado, y carcasa impresa en 3D en dos mitades.

**IND474 · Desarrollo de Productos Físicos · UAI · Grupo 02, sección 2** · Prof. Sebastián Duarte
Camilo Bresciani · Benjamín Canales · Joaquín Del Río · Paolo Sarri

![Placa](hardware/ANDES_PAD/verificacion/3d_top.png)

## Firmware vigente — 11 de diciembre de 2026

Se actualizó el firmware con lectura ADC independiente en los doce botones, histéresis y mapeo corregido: X/Círculo, Cuadrado/Triángulo, Select/Start; L1=LB (skills) y R1=RT (sprint). [Controles, carga y límites de las pruebas](firmware/README.md). Se conservaron la fuente anterior y el respaldo de la demo del 10 de diciembre. Las secciones históricas de bring-up de abajo describen pruebas anteriores al filtro actual.

## Presentación completa

[Descargar el PDF final de 31 diapositivas](docs/presentacion/ANDES_PAD_presentacion_final.pdf). [Enlaces para probar el control](docs/presentacion/README.md#enlaces-de-la-demostración).

## Contenido del repositorio

| Carpeta | Qué hay |
| :--- | :--- |
| [`hardware/`](hardware/) | Proyecto KiCad 10, Gerbers para JLCPCB, BOM, netlist, verificación ERC/DRC y [bring-up](hardware/bring-up/) |
| [`firmware/`](firmware/) | Firmware del mando ([`andes_pad`](firmware/andes_pad/andes_pad.ino)), prueba de botones y prueba con el **filtro** de DOWN/SELECT. Cómo compilar y cargar |
| [`cad/`](cad/) | STL de cada pieza de la carcasa, versiones anteriores y el STEP de la placa para Fusion 360 |
| [`experiencia/`](experiencia/) | Protocolo y resultados de la prueba con usuarios, hallazgos y cambios antes / después |
| [`docs/`](docs/) | Presentación en PDF, instrucciones de producción, montaje y firmware, y el proceso de diseño con IA |
| [`DECISIONES.md`](DECISIONES.md) | Cada decisión de diseño de la PCB y del firmware, con su motivo |
| [`CAMBIOS.md`](CAMBIOS.md) | Todo lo que se cambió en la placa armada respecto del diseño |

## Perfil de usuario

**Personas que juegan en su notebook en ratos libres y no tienen un control propio.** Juegan juegos web y de PC
en el notebook. Necesitan enchufar y jugar, sin instalar nada ni cargar pilas.

Evidencia: prueba con 3 personas fuera del grupo, en [`experiencia/`](experiencia/).

## Requisitos

| Lo que dice el usuario | Requisito (métrica) | Meta | Resultado |
| :--- | :--- | :---: | :---: |
| «Enchufar y jugar al tiro» | Personas que lo conectan y empiezan a jugar sin ayuda | Todas | 3 de 3 |
| «Que sirva en mis juegos» | Juegos que lo reconocen | Mando y teclado | Blocky League (modo mando) |
| «Que sea cómodo» | Personas que lo encuentran cómodo | Todas | 3 de 3 |
| «Botones donde los espero» | Botones en el orden estándar de los juegos | 12 de 12 | 12 de 12, tras los cambios 1 y 2 |
| «Que no apriete solo» | Entradas fantasma | 0 | 0, tras el filtro y el ajuste de la carcasa |

## Trazabilidad: cada decisión apunta a un requisito

| Decisión de diseño | Requisito | Evidencia |
| :--- | :--- | :--- |
| USB-C del módulo como mando USB (HID), sin batería ni drivers | Enchufar y jugar sin ayuda | Prueba: 3 de 3 sin ayuda |
| Botones en el orden estándar de los juegos | Botones donde los espero | Prueba: cambios 1 y 2 ([experiencia](experiencia/)) |
| Cruceta de una pieza con pivote, sobre 4 pulsadores | Diagonales sin levantar el pulgar | Cruceta del control de PS4 |
| Rombo ABXY de radio 12 mm, switches a 45° | Alcanzar los botones de acción | Revisión del profesor, PCB v1.4 ([DECISIONES](DECISIONES.md)) |
| L y R como gatillos para los índices | Doce entradas conocidas | Revisión del profesor, PCB v1.3 |
| Filtro por voltaje en DOWN y SELECT | 0 entradas fantasma | Bring-up: 1,32 V y 2,0 V medidos ([CAMBIOS](CAMBIOS.md)) |
| Tapa amoldada sobre los botones de la derecha | 0 entradas fantasma | Prueba: se apretaban solos ([CAMBIOS](CAMBIOS.md) #11) |
| Ranuras para los dedos en el agarre | Que sea cómodo | Prueba: 3 de 3 cómodo |

## Pinout

El módulo va enchufado por detrás de la placa, en dos sockets 1×9 (J1 y J2). Cada botón une su GPIO con GND; el
firmware usa la resistencia interna de pull-up.

| Botón | GPIO | Botón | GPIO | Botón | GPIO |
| :--- | :---: | :--- | :---: | :--- | :---: |
| UP | 12 | A | 5 | SELECT | 8 |
| DOWN | 9 | B | 6 | START | 7 |
| LEFT | 10 | X | 2 | L | 13 |
| RIGHT | 11 | Y | 4 | R | 1 |

Del módulo solo se sueldan **13 de los 18 pines** (GND y los 12 GPIO). 5V, 3V3, TX, RX y GPIO3 no tienen conexión en la
placa. Ver [`hardware/bring-up/pines_a_soldar.png`](hardware/bring-up/pines_a_soldar.png).

## Bring-up

Resumen. El detalle, con las mediciones, está en [`hardware/bring-up/`](hardware/bring-up/).

| Paso | Resultado |
| :--- | :--- |
| Inspección de soldaduras con lupa | Sin puentes visibles |
| Continuidad sin energía, pin con pin vecino | Sin cortos |
| 12 botones a GND, medido desde el pin del módulo | 12 / 12 |
| Módulo 1 | Flash dañada y fuga en 3 botones: reemplazado |
| Módulo 2, prueba de botones con log serie | 10 / 12 limpios; DOWN y SELECT con fuga (1,32 V y 2,0 V) |
| Filtro por voltaje en el firmware | 12 / 12 limpios (suelto 3174 mV, apretado 0 mV) |
| Prueba jugando (Blocky League, modo mando) | 12 / 12, sin reinicios |
| Tensión en el pad 5V / 3V3 y consumo en reposo | Sin medir (siguiente revisión) |

## Montaje

1. Soldar en la PCB los 4 switches MX (A, B, X, Y), los 8 pulsadores 6×6 (cruceta, Select, Start), los 2 pulsadores en
   ángulo (L, R) y los dos sockets 1×9 por la cara de atrás.
2. Soldar al módulo ESP32-S3 SuperMini solo los 13 pines que se usan y enchufarlo en los sockets, con el USB-C hacia el
   borde de L/R.
3. Revisar con el multímetro antes de enchufar (ver [bring-up](hardware/bring-up/)).
4. Imprimir las piezas de [`cad/stl/`](cad/) y armar: placa dentro de la carcasa inferior, botones en la superior, cerrar
   con 4 tornillos.

Guías completas en [`docs/instrucciones/`](docs/instrucciones/).

## Cargar el firmware

Arduino IDE 2, paquete **esp32 de Espressif 3.3.x**, placa **ESP32S3 Dev Module**. Paso a paso en
[`firmware/README.md`](firmware/README.md).

| Modo | Cómo se elige | LED | Qué ve el PC |
| :--- | :--- | :---: | :--- |
| Mando (por defecto) | Mantener START al enchufar | Verde | Control de juegos: 8 botones + cruceta (abajo = acción principal) |
| Teclado | Mantener SELECT al enchufar | Azul | Flechas, X Z S A, Q W, Enter, Shift |

## Estado

- [x] PCB fabricada, armada y verificada
- [x] Firmware con filtro, 12 / 12 botones limpios en el Monitor Serie
- [x] Carcasa modelada e impresa
- [x] Mando probado jugando Blocky League
- [ ] Mediciones de 5 V, 3,3 V y consumo en reposo
- [x] Prueba con usuarios jugando Blocky League (fotos en `experiencia/fotos/`)
- [x] Cambios aplicados en el firmware: botones de abajo/derecha y arriba/izquierda intercambiados, Select y Start corregidos
- [x] Cambio aplicado en la carcasa: tapa amoldada donde los botones de la derecha topaban
- [ ] Cruceta áspera: pendiente (lijar o reimprimir)
- [ ] Arreglo físico de la fuga DOWN–SELECT (hoy la resuelve el filtro)
- [ ] Probar con más personas del perfil
