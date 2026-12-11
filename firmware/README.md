# Firmware

| Carpeta | Qué hace | USB Mode |
| :--- | :--- | :--- |
| [`andes_pad/`](andes_pad/andes_pad.ino) | **Firmware del mando.** Mando USB (gamepad) o teclado, con el filtro de DOWN/SELECT | USB-OTG (TinyUSB) |
| [`prueba_botones/`](prueba_botones/prueba_botones.ino) | Escribe en el Monitor Serie cada botón que se aprieta o se suelta. Sin filtro | Hardware CDC and JTAG |
| [`prueba_filtro/`](prueba_filtro/prueba_filtro.ino) | Igual, con el filtro, y escribe cada 1 s el voltaje de DOWN y SELECT | Hardware CDC and JTAG |

## Pines (iguales al esquemático, `hardware/netlist.csv`)

| Botón | GPIO | Botón | GPIO | Botón | GPIO |
| :--- | :---: | :--- | :---: | :--- | :---: |
| UP | 12 | A | 5 | SELECT | 8 |
| DOWN | 9 | B | 6 | START | 7 |
| LEFT | 10 | X | 2 | L | 13 |
| RIGHT | 11 | Y | 4 | R | 1 |

En el código están en la tabla `PIN[]` al principio de `andes_pad.ino`. LED RGB del módulo: GPIO48.

## Compilar y cargar

1. Arduino IDE 2. En **Boards Manager**, instalar **esp32 de Espressif** (probado con 3.3.12).
2. Abrir `andes_pad/andes_pad.ino`.
3. En **Tools**:
   - Board: **ESP32S3 Dev Module**
   - USB Mode: **USB-OTG (TinyUSB)** (si no, el código muestra un error que lo explica)
   - Upload Mode: **USB-OTG CDC (TinyUSB)**
   - USB CDC On Boot: **Enabled**
   - Flash Size: **4MB**, Flash Mode: **DIO 80MHz**
4. Conectar el control y apretar **Upload**. Si no aparece el puerto o falla: desenchufar, mantener **BOOT** apretado,
   enchufar, soltar y volver a subir. Después desenchufar y enchufar.
5. Probar en [hardwaretester.com/gamepad](https://hardwaretester.com/gamepad).

Los programas de prueba se cargan igual, pero con **USB Mode: Hardware CDC and JTAG**, y se miran en el Monitor Serie
a **115200**.

## Modos

| Modo | Cómo se elige | LED | Cruceta | A / B / X / Y | L / R | SELECT / START |
| :--- | :--- | :---: | :--- | :--- | :--- | :--- |
| Mando (por defecto) | Mantener START al enchufar | Verde | Cruceta (hat) y stick izquierdo | B = 1, A = 2, Y = 3, X = 4 | 5–6 | 9–10 |
| Teclado | Mantener SELECT al enchufar | Azul | Flechas | X / Z / S / A | Q / W | Shift der. / Enter |

El modo queda guardado al desenchufar.

En modo mando los botones siguen el orden estándar de los juegos: abajo = X de PlayStation (A de Xbox), derecha = círculo, izquierda = cuadrado, arriba = triángulo, y SELECT / START = Select / Start. Quedó así después de la prueba con usuarios (ver `experiencia/` y `CAMBIOS.md` #9 y #10).

## El filtro de DOWN y SELECT

En la placa hay una fuga entre los pines de DOWN (GPIO9) y SELECT (GPIO8): al apretar uno, el otro baja a 1,3–2,0 V,
una zona que la entrada digital lee a veces como apretado. Por eso esos dos botones se leen en voltaje con el ADC
(`analogReadMilliVolts`) y cuentan como apretados solo si están **bajo 700 mV** y cerca del más bajo de los dos
(`MARGEN_MV = 400`). Un botón apretado de verdad marca 0 mV; uno suelto, ~3170 mV.

| Ajuste en `andes_pad.ino` | Valor |
| :--- | :--- |
| `USAR_FILTRO` | `true` (poner `false` si se arregla la fuga en la placa) |
| `UMBRAL_MV` | 700 |
| `MARGEN_MV` | 400 |
| `ANALOGICO[]` | `true` solo en DOWN y SELECT |
| `ANTIRREBOTE_MS` | 15 |

Detalle y mediciones en [`CAMBIOS.md`](../CAMBIOS.md) y en [`hardware/bring-up/`](../hardware/bring-up/).
