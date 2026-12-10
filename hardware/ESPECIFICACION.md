# ESPECIFICACION.md — Especificación de la PCB

Nombre del proyecto (sin espacios ni tildes, se usará como nombre de archivo): `ANDES_PAD`

Autor: `Grupo 2 IND 474 — Camilo Bresciani, Benjamín Canales, Joaquín Del Río, Paolo Sarri`   Fecha: `2026-10-23`   Versión de la especificación: `1.4` (corrección del profesor: rombo ABXY de radio 12 con MX a 45°, pistas de 0.4 mm a 0/45/90°, serigrafía de orientación del módulo)

---

## 0. Entorno

| Dato | Valor |
| :--- | :--- |
| Sistema operativo | Generado y verificado en Linux (Ubuntu 26.10). Se abre en los computadores del grupo con KiCad 10 |
| Versión de KiCad y ruta de `kicad-cli` | `10.0.6 — /usr/bin/kicad-cli` (en Windows: `C:\Program Files\KiCad\10.0\bin\kicad-cli.exe`) |
| Agente y modelo | `Claude (Opus 5.5)` |
| Fabricante y servicio | `JLCPCB, PCB de 2 capas, sin ensamblaje` |
| Fuentes autorizadas para descargar huellas que no estén en KiCad | `ninguna` (todo sale de la librería oficial de KiCad 10) |

## 1. Objetivo del circuito

Control de videojuegos "Andes Pad" para jugar en el PC. Un ESP32-S3 SuperMini (del laboratorio DEC) lee 12 botones y se
presenta por su USB-C como control (gamepad HID) o como teclado. La cruceta son cuatro pulsadores 6x6 bajo una sola
tapa en cruz impresa en 3D que se balancea sobre un pivote, para poder apretar en diagonal. A, B, X e Y son switches
mecánicos. Select y Start son pulsadores 6x6. L y R son pulsadores 6x6 en ángulo recto de actuador largo, en el borde
superior: el botón sale por arriba como gatillo para los dedos índices (pedido del profesor, v1.3). La placa no lleva alimentación propia ni otros componentes: solo botones, los sockets del módulo y
agujeros de montaje para la carcasa de PLA.

```
[USB-C del PC] --> [ESP32-S3 SuperMini, enchufado en J1/J2] --> 12 x [botón --> GND]
                                                                   4 cruceta (6x6) + 4 ABXY (MX) + Select/Start (6x6) + L/R (ángulo recto)
```

## 2. Microcontrolador o módulo principal

| Dato | Valor |
| :--- | :--- |
| Modelo exacto (fabricante, variante, tensión, reloj) | ESP32-S3 SuperMini (ESP32-S3, 240 MHz, 4 MB flash, 2 MB PSRAM, USB-C nativo, 3.3 V), del laboratorio DEC. 23.5 x 18 mm |
| Cómo va montado | Enchufado en dos sockets hembra 1x9, paso 2.54 mm (J1 y J2). El módulo es del DEC, se devuelve al terminar el curso y NO va en la BOM del PCB |
| Cara de la placa donde va y orientación | Cara **posterior** (los sockets van en B.Cu). El USB-C queda hacia el **borde superior** (y = 0). El módulo se enchufa con su lado de componentes hacia afuera de la placa |
| Paso de pines (pitch) | 2.54 mm |
| Separación entre filas **medida con calibre** | **Sin medir todavía.** Se usa 15.24 mm (0.6 in), confirmado con dos huellas KiCad publicadas y el ancho de 18 mm del módulo (DECISIONES 57). Antes de pagar la placa: medir con calibre (borde exterior a borde exterior de dos pines enfrentados menos el ancho de un pin) o enchufar el módulo en una protoboard sobre dos tiras 1x9 separadas 6 agujeros; si entra sin forzar, son 15.24 |
| Número de pines por fila y orden del pin 1 | 9 por fila. Pin 1 de cada fila junto al USB (arriba, y = 4.0) y pin 9 abajo (y = 24.32) |
| Fuente del pinout que verificaste | **Foto de la serigrafía de nuestro módulo** (`datasheets/foto_serigrafia_modulo_DEC.jpg`, 2026-10-16): por la cara de componentes y con el USB arriba, fila izquierda TX, RX, 1…7 y fila derecha 5V, GND, 3V3, 13…8. Coincide con la imagen del instructivo del DEC (`datasheets/esp32s3_supermini_pinout_DEC.jpg`). Visto desde arriba de la placa el módulo queda **espejado**: la fila TX…7 es **J1** y cae a la DERECHA (x = 72.62); la fila 5V…8 es **J2** y cae a la IZQUIERDA (x = 57.38) |
| Pines que SÍ se pueden usar | GPIO1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13. Los 12 botones los usan todos |
| Pines PROHIBIDOS y por qué | GPIO43/TX y GPIO44/RX (UART0: consola y programación de respaldo). GPIO3 (pin de arranque/strapping). 5V y 3V3 (alimentación, no son E/S). GPIO19/20 (USB) no salen a los costados. Los pads de la cara inferior del módulo no se usan |
| ¿El módulo ya trae regulador, USB y desacoplos? | Sí. La placa no añade nada. El LED RGB del módulo (GPIO48) se usa desde el firmware, no pasa por la placa |
| Huella KiCad conocida | No existe huella oficial del ESP32-S3 SuperMini. Usar dos `Connector_PinSocket_2.54mm:PinSocket_1x09_P2.54mm_Vertical` con el **pad ampliado a 1.9 mm** (taladro 1.0 mm, anillo 0.45 mm) para soldar a mano. Esta modificación de la huella oficial está autorizada |

Orden de pines de los sockets (de arriba, pin 1, hacia abajo, pin 9):

| Pin | J1 (fila derecha del PCB, x = 72.62) | J2 (fila izquierda del PCB, x = 57.38) |
| :--- | :--- | :--- |
| 1 | TX / GPIO43 | 5V |
| 2 | RX / GPIO44 | GND |
| 3 | GPIO1 | 3V3 |
| 4 | GPIO2 | GPIO13 |
| 5 | GPIO3 | GPIO12 |
| 6 | GPIO4 | GPIO11 |
| 7 | GPIO5 | GPIO10 |
| 8 | GPIO6 | GPIO9 |
| 9 | GPIO7 | GPIO8 |

## 3. Alimentación

| Dato | Valor |
| :--- | :--- |
| Fuente de energía y conector | USB-C del propio ESP32-S3 SuperMini (5 V). La placa no tiene conector propio |
| Tensión de entrada (rango) | 5 V USB |
| Rieles necesarios y corriente | Ninguno que rutear: solo GND. Consumo total < 150 mA (módulo con WiFi apagado) |
| ¿Hace falta regulador? | No (lo trae el módulo) |
| Protecciones | No |
| Capacitores de desacoplo | No aplica (sin CI en la placa) |

## 4. Lista de componentes

| Ref | Cant. | Descripción / valor | Encapsulado | THT/SMD | Cara | Huella KiCad | Hoja de datos / enlace | Notas |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SW1–SW4 | 4 | Cruceta: pulsador táctil 6x6 mm, 4 patas, altura 5 mm | 6x6 THT | THT | Top | `Button_Switch_THT:SW_PUSH_6mm` | genérico 6x6 | Los dos pads "1" están unidos internamente y los dos "2" también. Señal en el par 1, GND en el par 2. Van bajo una sola tapa en cruz impresa en 3D |
| SW11, SW12 | 2 | L y R: pulsador táctil 6x6 en ángulo recto con soporte metálico y actuador largo (los del grupo, foto `datasheets/foto_pulsadores.jpg`) | 6x6 THT ángulo | THT | Top | `Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx83-2LFS` con pads de 1.9 mm | C&K PTS645VL83 (equivalente) | 2 patas de señal a 4.5 mm y 2 patas del soporte a 7 mm, 2.5 mm más atrás. El actuador sale unos 5.8 mm por el borde superior |
| SW9, SW10 | 2 | Start y Select: pulsador táctil 6x6 mm, 4 patas | 6x6 THT | THT | Top | `Button_Switch_THT:SW_PUSH_6mm` | genérico 6x6 | Igual que la cruceta |
| SW5–SW8 | 4 | A, B, X, Y: switch mecánico compatible Cherry MX (3 o 5 patas) | MX THT | THT | Top | `Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB` con pads de 2.4 mm | Cherry MX | Pad 1 señal, pad 2 GND. Tapas redondas de Ø ≤ 14 mm impresas en 3D. Ver sección 11 (switches del profesor) |
| J1, J2 | 2 | Socket hembra 1x9, paso 2.54 mm (para el ESP32-S3 SuperMini) | THT | THT | **Bottom** | `Connector_PinSocket_2.54mm:PinSocket_1x09_P2.54mm_Vertical` con pads de 1.9 mm | — | Separación entre J1 y J2: 15.24 mm (nominal, por medir). Se sueldan por la cara superior |
| H1–H4 | 4 | Agujero de montaje M2, sin cobre | NPTH Ø 2.2 mm | — | — | `MountingHole:MountingHole_2.2mm_M2` | — | Tornillos a las torres de la carcasa; no van en la BOM |

Regla para SMD: **no hay componentes SMD en esta placa.**

## 5. Conexiones (netlist funcional)

Cada botón une su pin del microcontrolador con GND. El firmware usa `INPUT_PULLUP` (pulsado = LOW). No hay
resistencias externas. Los botones del lado izquierdo van a J2 y los del lado derecho a J1, para que las pistas no se
crucen. El agente puede proponer otra asignación entre los pines permitidos si lo justifica, avisando y actualizando
`netlist.csv`:

| Red | Desde (ref.pin) | Hasta (ref.pin) | Pin del ESP32-S3 | Tipo | Requisito |
| :--- | :--- | :--- | :--- | :--- | :--- |
| SIG_UP | SW1.1 | J2.5 | GPIO12 | señal | — |
| SIG_DOWN | SW2.1 | J2.8 | GPIO9 | señal | — |
| SIG_LEFT | SW3.1 | J2.7 | GPIO10 | señal | — |
| SIG_RIGHT | SW4.1 | J2.6 | GPIO11 | señal | — |
| SIG_A | SW5.1 | J1.7 | GPIO5 | señal | — |
| SIG_B | SW6.1 | J1.8 | GPIO6 | señal | — |
| SIG_X | SW7.1 | J1.4 | GPIO2 | señal | — |
| SIG_Y | SW8.1 | J1.6 | GPIO4 | señal | — |
| SIG_START | SW9.1 | J1.9 | GPIO7 | señal | — |
| SIG_SELECT | SW10.1 | J2.9 | GPIO8 | señal | — |
| SIG_L | SW11.1 | J2.4 | GPIO13 | señal | — |
| SIG_R | SW12.1 | J1.3 | GPIO1 | señal | — |
| GND | SW1.2 … SW12.2 | J2.2 | GND | GND | plano continuo en B.Cu |

Pines de J1/J2 sin uso (J1: 1, 2, 5; J2: 1, 3): marcarlos como no conectados en el esquemático.

## 6. Mecánica y posiciones

| Dato | Valor |
| :--- | :--- |
| Dimensiones exteriores | 130 x 64 mm |
| Forma | Rectángulo con esquinas redondeadas. Sin DXF. La carcasa de PLA (dos mitades) rodea la placa |
| Radio de esquinas | 6 mm |
| Origen de coordenadas | Esquina superior izquierda = (0, 0); X hacia la derecha, Y hacia abajo (convención de KiCad) |
| Agujeros de montaje | 4 x NPTH Ø 2.2 mm (M2), concéntricos con los arcos de las esquinas: (6, 6), (124, 6), (6, 58), (124, 58) |
| Altura máxima de componentes | Cara superior: switch MX 11.6 mm sobre la placa. Cara posterior: socket 8.5 mm + módulo, 13 a 15.5 mm según si el separador plástico de los pines del módulo queda sobre el socket (medir con el módulo enchufado). La carcasa debe dejar ese espacio y una ventana para el USB-C de ≥ 13 x 8 mm en x = 65 |
| Zonas prohibidas | Centro de la cruceta (27, 34), radio 3 mm: libre para el pivote de la tapa en cruz (lo pone la carcasa) |
| Espesor de placa | 1.6 mm |

Posiciones fijas. Las coordenadas son las del **origen de cada huella** (en `SW_PUSH_6mm` es el pad 1 superior
izquierdo y el centro del botón queda en (+3.25, +2.25); en `SW_Cherry_MX_1.00u_PCB` es el pad 1 y el centro del switch
queda en (−2.54, +5.08) antes de girar la huella). Las de J1/J2 son las del
**pin 1** del socket. Nada de esto se mueve. En la v1.4 (estudio ergonómico del profesor, 2026-10-22) el rombo ABXY se
cerró de radio 16 a radio 12 mm alrededor de (103, 34), con los cuatro switches MX girados 45°: los vecinos quedan
enfrentados por una cara y a 17 mm entre centros (antes 22.6), X entra en el alcance del pulgar y B sale de la zona de
reposo:

| Ref | Botón | x (mm) | y (mm) | Rotación (°) | Cara | Centro del botón | Por qué es fija |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| SW1 | UP | 23.75 | 23.75 | 0 | Top | (27, 26) | Cruceta centrada en (27, 34), botones a 8 mm del centro |
| SW2 | DOWN | 23.75 | 39.75 | 0 | Top | (27, 42) | Cruceta |
| SW3 | LEFT | 15.75 | 31.75 | 0 | Top | (19, 34) | Cruceta |
| SW4 | RIGHT | 31.75 | 31.75 | 0 | Top | (35, 34) | Cruceta |
| SW5 | A | 113.20 | 28.61 | 45 | Top | (115, 34) | Rombo ABXY centrado en (103, 34), switches a 12 mm del centro, girados 45° |
| SW6 | B | 101.20 | 40.61 | 45 | Top | (103, 46) | Rombo ABXY |
| SW7 | X | 101.20 | 16.61 | 45 | Top | (103, 22) | Rombo ABXY |
| SW8 | Y | 89.20 | 28.61 | 45 | Top | (91, 34) | Rombo ABXY |
| SW9 | START | 68.75 | 44.75 | 0 | Top | (72, 47) | Centro inferior |
| SW10 | SELECT | 54.75 | 44.75 | 0 | Top | (58, 47) | Centro inferior |
| SW11 | L | 11.75 | 2.6 | 0 | Top | (14, borde superior) | Gatillo izquierdo: el frente del cuerpo queda en el borde (y = 0) y el actuador sale hacia arriba |
| SW12 | R | 113.75 | 2.6 | 0 | Top | (116, borde superior) | Gatillo derecho, simétrico a L respecto a x = 65 |
| J1 | — | 72.62 | 4.0 (pin 1) → 24.32 (pin 9) | pines hacia +Y | **Bottom** | — | Socket del ESP32-S3, fila derecha |
| J2 | — | 57.38 | 4.0 (pin 1) → 24.32 (pin 9) | pines hacia +Y | **Bottom** | — | Socket del ESP32-S3, fila izquierda |

## 7. Fabricante y reglas de diseño (DFM)

| Parámetro | Mi valor | Mínimo del fabricante (JLCPCB 2 capas) |
| :--- | :--- | :--- |
| Número de capas | 2 | — |
| Ancho mínimo de pista (señal) | 0.20 mm (regla del DRC). Las pistas reales son de 0.40 mm (sección 8) | 0.127 mm |
| Ancho de pistas de potencia | No aplica (solo GND, por plano) | — |
| Separación mínima cobre-cobre | 0.20 mm | 0.127 mm |
| Vía: diámetro / taladro | 0.60 / 0.30 mm (no se espera usar vías) | 0.45 / 0.20 mm |
| Anillo anular THT (soldadura manual) | ≥ 0.40 mm (6x6: pad 2.0 / taladro 1.1; MX: pad 2.4 / taladro 1.5; L/R en ángulo: pad 1.9 / taladro 0.99; sockets: pad 1.9 / taladro 1.0) | 0.15 mm |
| Cobre a borde de placa | 0.30 mm | 0.20 mm |
| Agujero a agujero | 0.25 mm | — |
| Serigrafía: trazo / alto de texto | 0.15 / 1.0 mm | 0.15 mm |
| Acabado superficial | HASL sin plomo | — |
| Color de máscara | Negro | — |
| ¿Ensamblaje SMT por el fabricante? | No | — |

## 8. Estrategia de ruteo

| Dato | Valor |
| :--- | :--- |
| Capa de señales preferente | F.Cu (todas las señales) |
| Plano de masa | B.Cu continuo, sin pistas de señal. Los pads de GND (THT) se unen al plano directamente |
| ¿Se permiten vías? | Evitarlas. Solo si es imposible rutear en F.Cu, y avisando |
| Ancho de pistas | 0.40 mm para todas las señales (v1.4: más robustas al soldar y desoldar a mano; con 0.2 mm sobraba espacio) |
| Redes críticas | Ninguna (botones, señales lentas) |
| ¿Se permite autorouter (Freerouting)? | Sí, solo en F.Cu, dejando B.Cu reservada al plano. Se prefiere el router A* de `scripts/` del mando SNES |
| ¿Puede el agente reasignar pines libres? | Sí, entre los pines permitidos de la sección 2, avisando y actualizando `netlist.csv` y `DECISIONES.md` |
| Ángulos permitidos | 0°, 45° y 90° en todos los tramos, incluido el último tramo hasta el centro de cada pad (v1.4) |
| Observación | Dentro de cada pulsador 6x6, los dos pads "1" deben unirse con una pista corta en F.Cu (son la misma red pero KiCad no sabe que están unidos internamente) |

## 9. Serigrafía y marcas

- F.SilkS: nombre de cada botón (UP, DOWN, LEFT, RIGHT, A, B, X, Y, START, SELECT, L, R) junto a su botón, 1.0 mm de alto, 0.15 mm de trazo.
- B.SilkS: marcar el pin 1 de J1 y J2 y la posición del USB del módulo ("USB"), el contorno del módulo con una flecha hacia el borde del USB-C y el texto `CHIP Y USB-C HACIA AFUERA`, para no enchufarlo al revés ni girado (v1.4).
- F.SilkS, sobre el texto de la placa: `MODULO POR DETRAS: COMPONENTES AFUERA, USB ARRIBA`.
- F.SilkS, borde inferior centrado: `ANDES PAD v1.4 - IND474 G2 - 2026`.

## 10. Entregables que espero del agente

- [x] Proyecto KiCad completo (`.kicad_pro`, `.kicad_sch`, `.kicad_pcb`) que abre sin errores en KiCad 10.0.
- [x] ERC y DRC con 0 errores, con los mínimos DFM de la sección 7 escritos en el proyecto.
- [x] `BOM.csv`, `netlist.csv`, `DECISIONES.md`, `README.md` del proyecto.
- [x] Imágenes de verificación (`verificacion/`).
- [x] Paquete de fabricación (`fabricacion/*.zip`) **solo cuando lo aprobemos**.
- [x] Scripts reproducibles en `scripts/` para generar esquemático y PCB.

## 11. Decisiones ya tomadas y preguntas abiertas

Decisiones que ya tomamos y no queremos discutir:

- Cero componentes SMD. Pedido a JLCPCB solo de PCB desnudo.
- La cruceta es un solo botón en cruz (tapa impresa en 3D sobre 4 pulsadores 6x6), no cuatro switches mecánicos: así se puede apretar en diagonal.
- A, B, X e Y son switches mecánicos.
- El módulo va en sockets para poder devolverlo al DEC al final del curso.
- L y R son pulsadores 6x6 en ángulo recto de actuador largo en el borde superior, como gatillos (v1.3).
- Rombo ABXY de radio 12 mm con los MX girados 45° y tapas redondas de Ø ≤ 14 mm (v1.4, estudio ergonómico del profesor).
- Se amplían los pads de J1/J2, de los switches MX y de L/R para tener anillo ≥ 0.40 mm (modificación autorizada de las huellas oficiales; generará avisos `lib_footprint_mismatch` esperados).

Dudas abiertas (no bloquean la Fase 2, sí la fabricación):

- Switches: son Redragon de perfil normal, MX de 3 patas (resuelto, DECISIONES 58).
- Serigrafía del módulo fotografiada y comparada (resuelto, DECISIONES 46). Falta medir con calibre la separación entre filas (sección 2).
- Largo H de L/R: se propone H = 9 mm para que asome de la carcasa (estudio ergonómico). Falta que el grupo lo confirme.
- Pruebas físicas antes y después de fabricar: impresión 1:1 con foto, continuidad y primera energización (README).

## 12. Restricciones adicionales para el agente

- No usar componentes SMD. No cambiar las posiciones de la sección 6 (las de la v1.4).
- No descargar huellas de internet. Todo sale de las librerías oficiales de KiCad 10.
- No modificar ninguna huella oficial salvo la ampliación de pads ya autorizada en la sección 11.
- Los scripts que generen el esquemático y el PCB deben poder ejecutarse de nuevo y dar el mismo resultado.
