# Mapeo para demo — 11 de diciembre de 2026

Cambio autorizado: L1 envía LB (B4) para Skill y R1 envía RT (B7) para Sprint. El juego indica sprint automático y doble pulsación de RT para adelantar el balón. Probar con posesión y movimiento; no se promete un aumento de velocidad al mantenerlo.

Resto del mapeo: X física=B0/A, Círculo=B1/B, Cuadrado=B2/X, Triángulo=B3/Y, Select=B8, Start=B9. Select no tiene acción documentada en Blocky League. Start corresponde a pausa.

Único cambio frente a andes_pad_demo_mapeo: los dos índices L1/R1. GPIO, filtro ADC, umbrales, cruceta y modo teclado conservados. Respaldos anteriores intactos, incluido respaldo_demo_2026-12-10.

Compilación: Arduino ESP32 3.3.12; fqbn esp32:esp32:esp32s3:USBMode=default,CDCOnBoot=cdc,UploadMode=cdc,FlashSize=4M,FlashMode=dio. Los binarios corresponden a esta fuente. Carga completada el 11-12-2026 en ESP32-S3 MAC 90:da:72:73:a8:2c mediante /dev/cu.usbmodem11401. esptool verificó el hash de todos los bloques escritos y terminó con código 0. Paolo confirmó el reinicio manual. Pendiente confirmar las acciones L1/R1 en el juego.
