# ANDES PAD v1.4 — Instrucciones (IND 474, Grupo 2)

Mando de videojuegos de 12 botones sobre un ESP32-S3 SuperMini. PCB de 2 capas, 130 x 64 mm, todo THT.

| Archivo | Para qué |
| :--- | :--- |
| `1_PRODUCCION_JLCPCB.md` | Qué archivo subir a JLCPCB, qué opciones marcar y qué revisar en el visor antes de pagar |
| `2_MONTAJE_Y_PRUEBAS.md` | Lista de piezas, orden de soldadura, prueba de continuidad y primera energización |
| `3_FIRMWARE.md` | Pines de cada botón y paso a paso para cargar el firmware de prueba y el del mando |
| `firmware_prueba/firmware_prueba.ino` | Sketch de Arduino que muestra en el Monitor Serie qué botón se aprieta |
| `firmware_mando/andes_pad/andes_pad.ino` | Firmware final: el PC lo ve como control USB "ANDES PAD" (o como teclado) |
| `INSTRUCCIONES_ANDES_PAD.pdf` | Los tres documentos en un solo PDF para imprimir |

Dónde está el resto del proyecto (carpeta raíz):

| Ruta | Qué es |
| :--- | :--- |
| `ANDES_PAD/ANDES_PAD.kicad_pro` | Proyecto KiCad 10 (abrir este archivo; trae el esquemático y la placa) |
| `fabricacion/ANDES_PAD_gerbers.zip` | **Archivo para JLCPCB** (Gerbers + taladros) |
| `fabricacion/ANDES_PAD_ibom.html` | Guía interactiva de soldadura: marca en la placa dónde va cada componente |
| `BOM.csv` | Lista de materiales con número de parte y proveedor |
| `ANDES_PAD/verificacion/impresion_1a1.pdf` | Prueba de impresión 1:1 con las medidas de cada componente |
| `ANDES_PAD/verificacion/plantilla_tamano_real.pdf` | Plantilla para probar la ergonomía con las manos |
| `README.md`, `ESPECIFICACION.md`, `Documentacion/Decisiones de diseno.md` | Documentación del diseño y de cada decisión |
