# Respaldo de demo — 10 de diciembre de 2026

Versión conservada por petición de Paolo tras probar Project Platformer en Chrome. No modificar esta copia; las variantes futuras deben ir en otra carpeta.

## Resultado comunicado por Paolo

Movimiento a izquierda y derecha inmediato y salto con Círculo, sin los bloqueos anteriores durante esta prueba de juego. En Chrome fue necesario cargar primero el juego sin el control conectado y conectarlo después. Safari no detectó el mando en esta sesión. No se confirma que Círculo sea el mapeo universal de salto: depende del juego.

## Qué contiene

Fuente exacta, binarios de la última compilación cargada y registros de pruebas. Código original del equipo conservado aparte en firmware/andes_pad/andes_pad.ino.

- Paquete Espressif esp32 3.3.12; Arduino IDE 2.3.11 en macOS arm64.
- FQBN: esp32:esp32:esp32s3:USBMode=default,CDCOnBoot=cdc,UploadMode=cdc,FlashSize=4M,FlashMode=dio
- GPIO y mapeo HID originales. ADC por botón, mediana3, antirrebote15ms, activación350mV/liberación500mV; RIGHT100/200mV.
- Firmware386646bytes; RAM estática55296bytes. Compilación y hash de escritura comprobados.
- La causa eléctrica sigue sin reparar. Se observó LEFT transitorio al iniciar DOWN+RIGHT en la prueba final; no se garantiza ausencia de todas las activaciones falsas ni todas las combinaciones.
- ADC2 mostró conversiones de reposo por encima de la tensión real: estos registros no sustituyen una medición con multímetro.

## Restaurar desde Arduino IDE

Abrir andes_pad_filtro_voltaje/andes_pad_filtro_voltaje.ino en esta carpeta. Usar los ajustes de arriba: placa ESP32S3 Dev Module; USB-OTG TinyUSB; CDC On Boot Enabled; Flash4MB; DIO80MHz. Seleccionar el puerto USB y cargar. Si no conecta: mantener BOOT, pulsar/soltar RST y soltar BOOT, seleccionar el puerto nuevo y cargar; después pulsar solo RST si sigue en programación.

## Restaurar binarios con Arduino CLI

Desde la raíz del proyecto, usar la herramienta arduino-cli del IDE con upload, el FQBN de arriba, --port PUERTO_ACTUAL y --input-dir firmware/respaldo_demo_2026-12-10/binarios, indicando como sketch firmware/respaldo_demo_2026-12-10/andes_pad_filtro_voltaje. En modo BOOT manual cambiar UploadMode=cdc a UploadMode=default. No requiere recompilar. flash_args se conserva como evidencia del build y contiene rutas temporales: no ejecutarlo directamente.

## Pendiente antes de la presentación

Probar este mismo ordenador y navegador, reconexión y funcionamiento una vez ensamblada la carcasa. Los tornillos o la presión pueden afectar contactos; desconectar USB al ensamblar y repetir la prueba después.
