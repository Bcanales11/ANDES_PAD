# 3. Firmware

## Pines

Cada botón une su pin con GND: `pinMode(pin, INPUT_PULLUP)`, apretado = `LOW`. No hay resistencias externas.

| Botón | GPIO | Botón | GPIO | Botón | GPIO |
| :--- | :---: | :--- | :---: | :--- | :---: |
| UP | 12 | A | 5 | SELECT | 8 |
| DOWN | 9 | B | 6 | START | 7 |
| LEFT | 10 | X | 2 | L | 13 |
| RIGHT | 11 | Y | 4 | R | 1 |

El LED RGB del módulo está en el GPIO48 (no pasa por la placa).

## Cargar el firmware de prueba

1. Arduino IDE con el paquete de placas **esp32** de Espressif.
2. Placa: **ESP32S3 Dev Module**. Opción **USB CDC On Boot: Enabled** (para que el Monitor Serie funcione por el
   USB-C nativo).
3. Abrir `firmware_prueba/firmware_prueba.ino`, subirlo y abrir el Monitor Serie a **115200** baudios.
4. Apretar cada botón: debe aparecer `UP apretado`, `UP suelto`, etc. Si un botón no aparece, revisar su soldadura y
   la tabla de continuidad de `2_MONTAJE_Y_PRUEBAS.md`.
5. Si la placa no aparece en el puerto: mantener apretado el botón BOOT del módulo mientras se conecta el USB.

## Firmware del mando (`firmware_mando/andes_pad/andes_pad.ino`)

El PC lo reconoce como **"ANDES PAD"**, sin instalar drivers (Windows, Mac y Linux). Tiene dos modos, que se eligen
al enchufar y quedan guardados:

| Modo | Cómo se activa | LED | Qué ve el PC |
| :--- | :--- | :---: | :--- |
| **Mando** (por defecto) | Mantener **START** apretado al enchufar | Verde | Control de juegos: botones 1 a 8 + cruceta |
| **Teclado** | Mantener **SELECT** apretado al enchufar | Azul | Teclas (para juegos o emuladores que no leen controles) |

| Botón | Modo mando | Modo teclado |
| :--- | :--- | :--- |
| Cruceta | Cruceta (hat) y stick izquierdo | Flechas |
| A / B / X / Y | Botones 1 / 2 / 3 / 4 | X / Z / S / A |
| L / R | Botones 5 / 6 | Q / W |
| SELECT / START | Botones 7 / 8 | Shift derecho / Enter |

Las teclas son las que usa RetroArch por defecto. El LED se pone más brillante mientras se aprieta un botón.

### Paso a paso

1. **Instalar Arduino IDE 2** desde arduino.cc/en/software.
2. **Agregar las placas ESP32:** Archivo > Preferencias > "URLs adicionales del gestor de placas", pegar
   `https://espressif.github.io/arduino-esp32/package_esp32_index.json` y aceptar. Luego Herramientas > Placa >
   Gestor de placas, buscar **esp32** e instalar **"esp32 by Espressif Systems"** (no "Arduino ESP32 Boards").
3. **Probar los botones primero** con `firmware_prueba/firmware_prueba.ino` (sección anterior). Si los 12 responden,
   seguir.
4. **Abrir** `firmware_mando/andes_pad/andes_pad.ino` (la carpeta y el archivo deben llamarse igual, `andes_pad`).
5. **Ajustes en el menú Herramientas:**

   | Opción | Valor |
   | :--- | :--- |
   | Placa | **ESP32S3 Dev Module** |
   | USB Mode | **USB-OTG (TinyUSB)** (obligatorio; si no, sale un error que lo dice) |
   | USB CDC On Boot | **Enabled** |
   | Upload Mode | **USB-OTG CDC (TinyUSB)** |
   | Flash Size | **4MB (32Mb)** |
   | Puerto | El COM (Windows) o `/dev/cu.usbmodem...` (Mac) que aparece al enchufar el módulo |

6. **Subir** (flecha →). Al terminar, desenchufar y volver a enchufar el USB-C. El LED parpadea 3 veces en verde.
7. **Comprobar en el PC:**
   - Cualquier sistema: abrir **hardwaretester.com/gamepad** (o gamepad-tester.com) en Chrome y apretar un botón;
     aparece "ANDES PAD" y se marca cada botón y la cruceta.
   - Windows: tecla Windows + R, escribir `joy.cpl`, elegir ANDES PAD > Propiedades.
   - Modo teclado: enchufar con SELECT apretado (LED azul), abrir el Bloc de notas y apretar A: escribe "x".

### Si algo falla

| Problema | Solución |
| :--- | :--- |
| Error "Falta un ajuste: USB Mode" | Herramientas > USB Mode > USB-OTG (TinyUSB) |
| No sube ("No serial data received", no hay puerto) | Modo de carga a mano: mantener **BOOT**, apretar y soltar **RESET** (o desenchufar y enchufar), soltar BOOT. Elegir el puerto nuevo que aparece y subir otra vez. Al terminar, apretar RESET |
| Después de subir cambió el número de COM | Es normal: con USB-OTG el módulo aparece con otro puerto. Elegir el nuevo |
| Un botón no responde | Cargar de nuevo el firmware de prueba y revisar la soldadura de ese botón |
| El juego no mueve con la cruceta | En el código, `MODO_CRUCETA` en `CRUCETA_AMBOS` (ya viene así) o probar el modo teclado |
| Una dirección se mueve al revés o un botón quedó cambiado | Corregir la tabla `PIN[]` al principio del código (no hay que tocar la placa) |

Bluetooth: el ESP32-S3 lo tiene, pero sin batería no tiene sentido; se puede agregar después con la librería
ESP32-BLE-Gamepad sin cambiar la placa.
