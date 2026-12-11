# ANDES PAD

Control USB-C de doce botones para jugar en el computador. Integra un ESP32-S3 SuperMini, una placa electrónica propia y una carcasa impresa en 3D.

**IND474, Desarrollo de Productos Físicos, UAI. Grupo 02, sección 2.**
Camilo Bresciani, Benjamín Canales, Joaquín Del Río y Paolo Sarri.
Profesor: Sebastián Duarte.

## Encontrar los archivos

| Carpeta | Contenido |
|---|---|
| [Presentación](Presentacion/) | [PDF final completo de 31 diapositivas](Presentacion/Presentacion%20final.pdf) |
| [Modelos 3D](Modelos%203D/) | Carcasa, botones, gatillos y soportes para imprimir, más el STEP de la placa |
| [Fotos](Fotos/) | Fotografías de participantes, montaje y componentes |
| [Programa del control](Programa%20del%20control/) | Código vigente para cargar en el ESP32 e instrucciones |
| [Placa electrónica](Placa%20electronica/) | Proyecto KiCad, lista de materiales y archivos de fabricación |
| [Documentación](Documentacion/) | Instrucciones, pruebas con participantes, cambios y versiones anteriores |

## Probar el control

1. Conectar el USB-C al computador.
2. Abrir el [probador de mandos](https://hardwaretester.com/gamepad) en Chrome y pulsar un botón.
3. Jugar [Blocky League](https://www.crazygames.com/es/game/blocky-league).

| Botón | Acción en Blocky League |
|---|---|
| Flechas | Moverse y combinar diagonales |
| X / Círculo | Pasar / disparar |
| Cuadrado / Triángulo | Pase al espacio / poder de Blitz |
| L1 | Skill |
| R1 | Doble pulsación para adelantar el balón, con sprint automático según el juego |
| Start | Pausa |
| Select | Sin acción asignada en este juego |

El programa también dispone de modo teclado. Sus ajustes y el alcance de las pruebas se explican en [Programa del control](Programa%20del%20control/README.md).

## Versiones anteriores

Las presentaciones antiguas, modelos previos, diagnósticos y respaldos están agrupados en [Documentación / Archivo](Documentacion/Archivo/). El historial de Git conserva además todos los commits anteriores.
