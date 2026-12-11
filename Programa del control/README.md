# Programa del control

Abrir [andes_pad.ino](andes_pad/andes_pad.ino), el programa vigente cargado en el control. Los [binarios de esta versión](../Documentacion/Archivo/Programa/andes_pad_demo_final/) y los [respaldos anteriores](../Documentacion/Archivo/Programa/) están separados en el archivo del proyecto.

## Controles en modo mando

Los índices B empiezan en cero. Las letras A/B/X/Y de Xbox no son las etiquetas de la PCB.

| Botón físico | GPIO | Índice HID | Equivalente | Blocky League |
|---|---:|---:|---|---|
| X | 6 | B0 | A | Pasar / cambiar jugador |
| Círculo | 5 | B1 | B | Disparar / entrada |
| Cuadrado | 4 | B2 | X | Pase al espacio / centro |
| Triángulo | 2 | B3 | Y | Poder en Blitz |
| L1 | 13 | B4 | LB | Skill / portero |
| R1 | 1 | B7 | RT | Sprint; doble pulsación para adelantar balón |
| Select | 8 | B8 | Back | Sin acción documentada en este juego |
| Start | 7 | B9 | Start | Pausa |

Cruceta: arriba GPIO12, abajo GPIO9, izquierda GPIO10 y derecha GPIO11. Envía hat y stick izquierdo; permite diagonales. El juego describe sprint automático: mantener R1 no garantiza un aumento visible de velocidad.

## Filtro de voltaje

Lectura ADC independiente en los 12 botones, mediana de tres muestras e histéresis: activar por debajo de 350 mV y soltar desde 500 mV. Derecha usa 100/200 mV por la interferencia observada al pulsar arriba+izquierda. Antirrebote de 15 ms. No se comparan mínimos entre botones, para conservar combinaciones. No cambia ningún GPIO.

Es una compensación temporal del comportamiento eléctrico observado. Los doce botones individuales, las cuatro diagonales y cinco alternancias izquierda/derecha se probaron; apareció una activación transitoria de izquierda al iniciar abajo+derecha. Paolo confirmó buena respuesta jugando antes del último cambio de hombros. La última asignación L1/R1 se compiló y cargó con hashes de escritura comprobados; falta confirmar esas acciones en el juego. No se midió latencia precisa ni se validaron todas las combinaciones o una hora de funcionamiento.

## Compilar y cargar

Arduino IDE 2, paquete **esp32 de Espressif 3.3.12**, placa **ESP32S3 Dev Module**:

- USB Mode: USB-OTG (TinyUSB).
- USB CDC On Boot: Enabled.
- Upload Mode: USB-OTG CDC (TinyUSB).
- Flash Size: 4MB; Flash Mode: DIO 80MHz.
- Abrir `andes_pad/andes_pad.ino` y elegir el puerto del control.

Con Arduino CLI, desde la raíz del repositorio:

```sh
arduino-cli compile --fqbn esp32:esp32:esp32s3:USBMode=default,CDCOnBoot=cdc,UploadMode=cdc,FlashSize=4M,FlashMode=dio "Programa del control/andes_pad"
```

Si aparece “No serial data received”: mantener BOOT, pulsar y soltar RST, esperar un segundo y soltar BOOT. Elegir el nuevo puerto y cargar. Pulsar solo RST **después de finalizar la carga**. Cerrar el monitor serie antes de cargar.

Compilación realizada: 386646 bytes de programa y 55296 bytes de RAM estática. Escritura del 11-12: hashes comprobados por esptool, salida 0. Los binarios y su fuente exacta están en [archivo de la versión final](../Documentacion/Archivo/Programa/andes_pad_demo_final/); los archivos flash_args/build.options contienen rutas del equipo de compilación y no se deben ejecutar sin adaptarlas. Para restaurar, preferir recompilar la fuente elegida con estos ajustes.

## Modos y prueba

START al conectar selecciona mando (verde); SELECT selecciona teclado (azul). El modo queda guardado. En teclado se conserva la tabla anterior: flechas; PCB A/B/X/Y = x/z/s/a; L/R = q/w; Select = Shift derecho y Start = Enter. El nuevo mapeo de símbolos corresponde al modo mando.

Probar en Chrome con https://hardwaretester.com/gamepad y después en el juego. El dispositivo puede aparecer como ESP32S3_DEV, aunque el código solicita ANDES PAD. El registro serie a 115200 muestra voltajes y reportes HID; las conversiones ADC no sustituyen al multímetro. Safari no reconoció este control durante estas pruebas. Si el juego queda negro, probar cargarlo antes de conectar el control.

Los programas `prueba_botones/` y `prueba_filtro/` del archivo de programas son diagnósticos anteriores; el filtro vigente es el del firmware principal. Esta actualización no cambia KiCad ni los archivos de fabricación.
