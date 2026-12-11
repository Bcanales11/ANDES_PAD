# ANDES PAD — Contexto del proyecto para un asistente de IA

> **Para el asistente (ChatGPT, Claude u otro):** este archivo resume todo el proyecto al 13 de noviembre de 2026.
> Léelo completo antes de responder. Las fuentes de verdad son `ESPECIFICACION.md` (qué se pidió), `Documentacion/Decisiones de diseño.md`
> (por qué se hizo cada cosa, numeradas del 1 al 71) y `README.md`. Si algo de este resumen contradice esos archivos,
> mandan esos archivos. No inventes medidas: si un dato no está, pregunta.
>
> **Para el compañero:** sube este archivo (y si puedes, el zip completo) al chat de tu IA y pregúntale lo que
> necesites. Si tu IA no abre zips, sube por lo menos este archivo, `README.md`, `Documentacion/Decisiones de diseño.md` y `BOM.csv`.

## 1. Qué es

- Ramo **IND 474 (UAI), Grupo 2**: Camilo Bresciani, Benjamín Canales, Joaquín Del Río, Paolo Sarri.
- **ANDES PAD**: control de videojuegos de 12 botones sobre un **ESP32-S3 SuperMini** (préstamo del laboratorio
  DEC, https://dec.uai.cl/componentes/). Se conecta por USB-C al PC (gamepad HID o teclado). El módulo tiene
  Bluetooth 5 LE y puntos para batería LiPo, pero eso es opcional y no cambia la placa.
- PCB de 2 capas, **130 x 64 mm**, todo THT, diseñada en **KiCad 10** siguiendo la guía del profesor
  (`TUTORIAL_PCB_CLI_LLM/GUIA.md`: agente + kicad-cli + `scripts/verificar.py` + JLCPCB).

## 2. Estado actual (13-11-2026)

| Tema | Estado |
| :--- | :--- |
| PCB v1.4 | **Fabricada y recibida.** Incluye la corrección del profesor (rombo ABXY de radio 12 con switches a 45°, pistas de 0.4 mm a 0/45/90°, serigrafía de orientación del módulo). Verificación: ERC 0, DRC 0 errores, paridad 0, 8 avisos esperados (`lib_footprint_mismatch`, pads agrandados a propósito) |
| Switches A/B/X/Y | **Los Redragon prestados NO calzan** (parecen de perfil bajo). Hay que **comprar 4 switches MX de perfil normal** (Gateron, Outemu, Cherry, Akko…; 3 o 5 patas). La placa no se cambia (decisión 71) |
| Soldadura y pruebas | Por hacer. Prueba de continuidad antes de enchufar el módulo (sección 5) |
| Firmware | Hay un sketch de prueba (`instrucciones/firmware_prueba/firmware_prueba.ino`) que muestra cada botón en el Monitor Serie. Firmware final en `instrucciones/firmware_mando/andes_pad/andes_pad.ino`: USB HID mando (cruceta como hat + stick) o teclado (SELECT al enchufar), LED GPIO48; requiere USB Mode = USB-OTG (TinyUSB). BLE opcional, no hecho |
| Carcasa 3D | **v1 lista para imprimir** en `carcasa/final/` (STL orientados, STEP para Fusion, `GUIA_IMPRESION.pdf`): tapa + bandeja + mangos atornillables + gatillos L/R tipo bumper (4 variantes) + cruceta, Select/Start y tapas A/B/X/Y. Primero imprimir las piezas de prueba. Switches A/B/X/Y: HUANO Brown 3 pines (MX, perfil normal), entregados por el profesor |

## 3. Componentes

| Ref. | Cant. | Pieza | Notas |
| :--- | :---: | :--- | :--- |
| SW1–SW4 | 4 | Pulsador 6x6 THT 4 patas (cruceta) | Patas a 6.5 x 4.5 mm; solo entran en un sentido |
| SW9, SW10 | 2 | Pulsador 6x6 THT (Start, Select) | Igual que la cruceta |
| SW11, SW12 | 2 | Pulsador 6x6 en **ángulo recto** con soporte metálico (L, R) | Del link del profesor (AliExpress 1005008727916865). Pines a 4.5 mm, soporte a 7.2 mm. El grupo tiene los de botón de 6.5 mm |
| SW5–SW8 | 4 | Switch mecánico **MX de perfil normal** (A, B, X, Y), girados 45° | Comprar (ver estado) |
| J1, J2 | 2 | Socket hembra 1x9, paso 2.54, alto 8.5 mm | El módulo se enchufa **por detrás** |
| — | 1 | ESP32-S3 SuperMini | Préstamo DEC |
| H1–H4 | 4 | Agujeros M2 en (6,6), (124,6), (6,58), (124,58) | Tornillos M2 a la carcasa |
| Tapas 3D | 4 + 1 + 2 | Tapas redondas Ø14 (A/B/X/Y), cruz de 24 mm (cruceta), Select/Start | Impresas en 3D |

Detalle con números de parte: `BOM.csv`.

## 4. Posiciones (mm desde la esquina superior izquierda de la placa, x a la derecha, y hacia abajo)

| Qué | Centro |
| :--- | :--- |
| Cruceta | (27, 34); sus 4 pulsadores a 8 mm del centro: UP (27,26), DOWN (27,42), LEFT (19,34), RIGHT (35,34) |
| A / B / X / Y | A (115,34), B (103,46), X (103,22), Y (91,34) — rombo de radio 12 centrado en (103,34), switches a 45° |
| Select / Start | (58,47) / (72,47) |
| L / R | x = 14 / x = 116, en el borde superior (y = 0); el botón sale hacia afuera |
| Módulo (por detrás) | Sockets en x = 57.38 (J2) y 72.62 (J1), pin 1 en y = 4, separación entre filas 15.24 mm; USB-C hacia el borde superior, en x = 65 |

## 5. Pines, tierra y prueba de continuidad

Cada botón une su GPIO con GND: `pinMode(pin, INPUT_PULLUP)`, apretado = `LOW`.

| Botón | GPIO | Pin socket | Botón | GPIO | Pin socket | Botón | GPIO | Pin socket |
| :--- | :---: | :--- | :--- | :---: | :--- | :--- | :---: | :--- |
| UP | 12 | J2.5 | A | 5 | J1.7 | SELECT | 8 | J2.9 |
| DOWN | 9 | J2.8 | B | 6 | J1.8 | START | 7 | J1.9 |
| LEFT | 10 | J2.7 | X | 2 | J1.4 | L | 13 | J2.4 |
| RIGHT | 11 | J2.6 | Y | 4 | J1.6 | R | 1 | J1.3 |

- **GND = J2.2**: mirando la placa por la cara de los botones, fila izquierda de los sockets, segundo agujero desde
  arriba. J2 = 5V, GND, 3V3, GPIO13…8; J1 = TX, RX, GPIO1…7 (ambos contados desde arriba).
- La cara posterior es un plano de GND bajo la máscara: medir siempre en la soldadura de J2.2.
- Continuidad (multímetro, sin el módulo): J2.2 contra el pin de cada botón debe pitar **solo con el botón
  apretado**. J2.1 (5V) y J2.3 (3V3) contra J2.2 no deben pitar nunca.
- **Orientación del módulo:** por detrás, chip y USB-C hacia afuera, USB-C hacia el borde superior (lo indica la
  serigrafía posterior). Girado 180° mete 5 V en la red de START.
- Primera energización: con USB conectado, J2.3–J2.2 debe dar 3.3 V antes de tocar botones.

## 6. Alturas que importan para la carcasa

- PCB 1.6 mm. Detrás: socket 8.5 mm + módulo → la carcasa necesita **13–15.5 mm libres detrás de la placa**
  (medir con el módulo enchufado).
- Pulsadores 6x6: 5 mm sobre la placa. Switch MX: carcasa ~11.6 mm sobre la placa, vástago ~15 mm.
- L/R: cuerpo en el borde superior; el botón de 6.5 mm asoma ~1.5 mm de una pared de 2 mm.
- Ventana USB-C en la pared superior: ≥ 13 x 8 mm en x = 65.

## 7. Carcasa: lo decidido y lo pendiente

- Modelos de concepto en **OpenSCAD** en `carcasa/propuestas/` (`comun.scad`, `piezas_caja.scad`,
  `C_empunaduras.scad`, `C2_empunaduras_gatillos.scad`; A y B son las propuestas descartadas). Imágenes en
  `carcasa/propuestas/imagenes/`. **No son para imprimir todavía.**
- Estructura: **tapa superior** (sujeta la tapa en cruz por un ala, deja asomar los botones) + **bandeja inferior**
  (espacio para el módulo, torres M2 que llegan a la cara inferior de la placa, ranuras de L/R y ventana USB-C),
  unidas con 4 tornillos M2 que atraviesan la placa.
- **Gatillos L/R tipo bumper:** barra impresa de ~40 mm que recorre el borde y se curva en la esquina; pivote vertical
  cerca del centro (x ≈ 42 para L) con eje de filamento de 1.75 mm; empuja el botón del pulsador en ángulo recto. Medida
  crítica: juego de ~0.5 mm entre la barra y el botón (muy pegada = botón siempre apretado). Plan: imprimir primero una
  esquina de prueba y barras en 3 versiones (distinto juego) antes de la carcasa completa.
- **Dos colores**, una pieza = un color: color 1 = tapa superior y letras; color 2 = bandeja con mangos, cruceta,
  tapas A/B/X/Y, Select/Start y gatillos. Letras A/B/X/Y en relieve de 0.8 mm con cambio de filamento en esa capa (o
  grabadas, de un color). Ejemplos: gris + morado, negro + rojo, blanco + azul (`carcasa_dos_colores.png`).
- Mangos: el concepto actual es un boceto (esferas unidas). Para la versión final se recomienda **mangos
  atornillables** (pieza aparte por lado, menos soportes, se reimprime solo un mango si queda incómodo), unión gruesa
  y forma inclinada hacia afuera y más delgada en la punta. Imprimir un mango de prueba en baja calidad antes.
- Colores definidos: gris (tapa) y naranjo (resto), los que hay en el laboratorio. Falta saber: **la impresora y su cama** (la C mide ~165 x 110 mm; cabe en 220 x 220).

## 8. Archivos

| Ruta | Qué es |
| :--- | :--- |
| `ANDES_PAD/ANDES_PAD.kicad_pro` | Proyecto KiCad 10 (esquemático + placa). KiCad 9 no lo abre |
| `fabricacion/ANDES_PAD_gerbers.zip`, `fabricacion/ANDES_PAD_ibom.html` | Gerbers enviados a JLCPCB; guía interactiva de soldadura |
| `instrucciones/` | Producción, montaje y pruebas, firmware, sketch de prueba y PDF |
| `ESPECIFICACION.md`, `Documentacion/Decisiones de diseño.md`, `README.md` | Especificación v1.4, las 71 decisiones, documentación general |
| `BOM.csv`, `netlist.csv` | Lista de materiales y conexiones |
| `scripts/` | Generadores (esquemático, PCB con el API `pcbnew`, router, BOM, impresión 1:1, plantillas, revisión de Gerbers) |
| `ANDES_PAD/verificacion/` | Salida de `verificar.py`, imágenes 3D, `impresion_1a1.pdf` (A4) e `impresion_1a1_carta.pdf`, plantilla de ergonomía |
| `datasheets/` | Pinout del módulo, plano de los pulsadores en ángulo recto, fotos de los componentes |
| `carcasa/propuestas/` | Modelos OpenSCAD de concepto de la carcasa e imágenes |
| `AGENTS.md`, `CLAUDE.md` | Reglas del profesor para el agente que diseña la placa (fases, verificación, no inventar datos) |

## 9. Próximos pasos

1. Comprar 4 switches MX de perfil normal.
2. Soldar (orden: sockets por detrás, 6x6, L/R, MX), prueba de continuidad, enchufar el módulo, primera energización y
   sketch de prueba.
3. Elegir los dos colores y confirmar la impresora; hacer los STL finales de la carcasa (con mangos atornillables y
   gatillos bumper), imprimir la esquina de prueba y un mango de prueba, y después todo.
4. ~~Firmware final del mando~~ hecho (falta cargarlo y probarlo en el módulo real). BLE opcional con ESP32-BLE-Gamepad.
