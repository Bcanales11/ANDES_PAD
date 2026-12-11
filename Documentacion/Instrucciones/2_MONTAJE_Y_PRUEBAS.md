# 2. Montaje y pruebas

## Piezas

| Ref. | Cant. | Pieza | Origen |
| :--- | :---: | :--- | :--- |
| SW1–SW4 | 4 | Pulsador 6x6 mm THT de 4 patas (cruceta) | Laboratorio DEC / compra |
| SW9, SW10 | 2 | Pulsador 6x6 mm THT de 4 patas (Start, Select) | Laboratorio DEC / compra |
| SW11, SW12 | 2 | Pulsador 6x6 en ángulo recto con soporte metálico, largo H = 9 mm (L, R) | Caja del link del profesor |
| SW5–SW8 | 4 | Switch mecánico compatible Cherry MX de **perfil normal**, 3 o 5 patas (A, B, X, Y) | Compra (los Redragon prestados no calzan) |
| J1, J2 | 2 | Socket hembra 1x9, paso 2.54 mm, 8.5 mm de alto | Compra (o tira 1x40 cortada) |
| — | 1 | ESP32-S3 SuperMini | Préstamo del laboratorio DEC |
| — | 4 + 1 | Tapas impresas en 3D: 4 redondas de Ø14 mm (A/B/X/Y) y 1 cruz de 24 mm | Impresión propia |
| H1–H4 | 4 | Tornillo M2 x 6 mm a la carcasa | Ferretería |

Detalle con números de parte: `BOM.csv`. Guía visual de dónde va cada pieza: `fabricacion/ANDES_PAD_ibom.html`.

## Orden de soldadura

1. **Sockets J1 y J2** por la **cara posterior**, pines hacia arriba a través de la placa; se sueldan por la cara
   superior. El pin 1 de cada socket está marcado con "1", junto a `USB`, dentro del contorno del módulo.
2. **Pulsadores 6x6** (cruceta, Select, Start) en la cara superior. Solo entran en un sentido (patas a 6.5 x 4.5 mm).
3. **L y R** en ángulo recto, con el botón hacia el borde superior: el frente del cuerpo queda en el borde y el botón
   sale hacia afuera. Las 2 patas del soporte metálico van en los agujeros grandes.
4. **Switches A, B, X, Y** (MX) en la cara superior, girados 45°: entran en un solo sentido por el tetón central.

## Prueba de continuidad (antes de enchufar el módulo)

Multímetro en modo continuidad, desde la cara superior. J2.2 es el único pin GND del módulo (segundo pin de J2 desde
el USB).

1. J2.2 contra el plano de masa: debe pitar.
2. Cada botón: una punta en su pin del socket y la otra en J2.2. Debe pitar **solo con el botón apretado**.
3. J2.1 (5V) y J2.3 (3V3) contra J2.2: **no deben pitar nunca**, aunque se aprieten todos los botones.

| Botón | Pin | OK | Botón | Pin | OK | Botón | Pin | OK |
| :--- | :--- | :---: | :--- | :--- | :---: | :--- | :--- | :---: |
| UP | J2.5 | ☐ | A | J1.7 | ☐ | SELECT | J2.9 | ☐ |
| DOWN | J2.8 | ☐ | B | J1.8 | ☐ | START | J1.9 | ☐ |
| LEFT | J2.7 | ☐ | X | J1.4 | ☐ | L | J2.4 | ☐ |
| RIGHT | J2.6 | ☐ | Y | J1.6 | ☐ | R | J1.3 | ☐ |

## Enchufar el módulo

El ESP32-S3 SuperMini va **por detrás**, con el **chip y el USB-C hacia afuera** y el USB-C hacia el **borde
superior**, del lado de la flecha. Visto desde arriba queda espejado: su fila TX…7 cae en J1 (derecha) y 5V…8 en J2
(izquierda).

**Cuidado:** si se enchufa girado 180°, el 5V cae en la red de START y al apretarlo se meten 5 V en un GPIO de 3.3 V
(se puede dañar el módulo). Si se enchufa con los componentes hacia la placa, el 3V3 cae en la red de R.

## Primera energización

1. Conectar el USB-C y, **antes de tocar un botón**, medir entre J2.3 (3V3) y J2.2 (GND) desde la cara superior:
   debe dar **3.3 V**. Si no, desenchufar y revisar la orientación del módulo.
2. Cargar `firmware_prueba/firmware_prueba.ino` (ver `3_FIRMWARE.md`) y apretar cada botón: el Monitor Serie debe
   mostrar su nombre.

## Carcasa (aún no diseñada)

- Ventana para el USB-C de al menos 13 x 8 mm en el centro del borde superior (x = 65 mm).
- Ranuras en el borde superior para los botones de L y R; pared delgada ahí (≈ 2 mm) para que asomen.
- Espacio detrás de la placa: 13 a 15.5 mm (socket + módulo). Medirlo con el módulo enchufado.
- 4 torres para tornillos M2 en (6, 6), (124, 6), (6, 58) y (124, 58) mm desde la esquina superior izquierda.
