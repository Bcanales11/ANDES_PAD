# ESP32-S3 SuperMini (módulo del laboratorio DEC)

Fuente: instructivo "ESP32-S3 SúperMini" del DEC (dec.uai.cl/componentes, sección Instrucciones), imagen
`Instructivo_ESP32-S3_SuperMini__image1.png` copiada en `esp32s3_supermini_pinout_DEC.jpg` (ficha de producto).

## Datos

| Dato | Valor | Fuente |
| :--- | :--- | :--- |
| Chip | ESP32-S3, doble núcleo Xtensa LX7 240 MHz, WiFi 2.4 GHz, Bluetooth 5 LE | Instructivo DEC |
| Memoria | 4 MB flash, 2 MB PSRAM | Instructivo DEC |
| Tamaño | 22 x 18 mm según el DEC; 23.5 x 18 mm según espboards.dev y las dos huellas KiCad | Instructivo DEC / espboards.dev |
| USB | USB-C nativo (USB-CDC), sin chip puente ni driver | Instructivo DEC |
| Pines laterales | 2 filas de 9, paso 2.54 mm | Imagen del DEC |
| Separación entre filas | 15.24 mm (0.6"). Coinciden dos huellas KiCad independientes y el ancho de 18 mm (ver abajo). Medir con calibre si se puede | github.com/9veedz/esp32s3supermini, github.com/Olyveon/esp32s3sminiTHT |
| LED integrado | RGB WS2812 en GPIO48 | Instructivo DEC |
| Arduino IDE | Placa "ESP32S3 Dev Module", USB CDC On Boot = Enabled, PSRAM = QSPI | Instructivo DEC |

## Pinout de los pines laterales

Vista de la cara de componentes (chip visible), USB-C arriba, según la imagen del DEC:

| Posición (desde el USB) | Fila izquierda | Fila derecha |
| :--- | :--- | :--- |
| 1 | TX (GPIO43) | 5V |
| 2 | RX (GPIO44) | GND |
| 3 | GPIO1 | 3V3 (salida) |
| 4 | GPIO2 | GPIO13 |
| 5 | GPIO3 | GPIO12 |
| 6 | GPIO4 | GPIO11 |
| 7 | GPIO5 | GPIO10 |
| 8 | GPIO6 | GPIO9 |
| 9 | GPIO7 | GPIO8 |

La vista inferior de la misma imagen muestra las filas espejadas (TX y RX a la derecha), lo que confirma que la
tabla de arriba es la cara de componentes. En la placa ANDES_PAD el módulo va por detrás con los componentes hacia
afuera, así que visto desde arriba de la PCB la fila TX…7 cae en J1 (derecha) y la fila 5V…8 en J2 (izquierda).

## Pines que no se usan como botón

- GPIO43/44 (TX/RX): consola UART0.
- GPIO3: pin de arranque (strapping).
- 5V, 3V3: alimentación.
- GPIO19/20 (USB D-/D+) no salen a los costados.

## Pendiente del grupo

- [x] Foto de la serigrafía del módulo que entregó el DEC, comparada con esta tabla (`foto_serigrafia_modulo_DEC.jpg`, coincide).
- [ ] Separación entre filas medida con calibre.

## Separación entre filas (revisado 2026-10-19, sin calibre)

- Las dos huellas KiCad publicadas para este módulo (9veedz y Olyveon, hechas por separado) ponen las filas en
  x = ±7.62 mm: **15.24 mm** entre centros, y el contorno en 18 x 23.5 mm.
- Los pines van en una grilla de 2.54 mm (el módulo se usa en protoboard), así que la separación es un múltiplo de
  2.54. En una placa de 18 mm de ancho, 15.24 deja los pines a 1.38 mm del borde; 17.78 los dejaría a 0.11 mm, que
  no es posible con agujeros de 1 mm.
- Si al final midieran otra cosa, se cambia solo `x` de J1/J2 en `scripts/gen_pcb.py` y se regenera.

