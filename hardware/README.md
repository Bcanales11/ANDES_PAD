# Hardware

| Ruta | Qué es |
| :--- | :--- |
| `ANDES_PAD/` | Proyecto KiCad 10 (abrir `ANDES_PAD.kicad_pro`) y `verificacion/` con ERC, DRC, imágenes 3D y la impresión 1:1 |
| `fabricacion/` | `ANDES_PAD_gerbers.zip` tal como se mandó a JLCPCB, Gerbers sueltos y BOM interactiva (`ANDES_PAD_ibom.html`) |
| `BOM.csv` | Lista de materiales con fabricante y MPN |
| `netlist.csv` | Qué pin va a qué red |
| `ESPECIFICACION.md` | Especificación de la placa (v1.4) |
| `datasheets/` | Pinout del módulo y fotos de los componentes |
| `bring-up/` | Puesta en marcha con mediciones y log serie |
| `scripts/` | Scripts que generaron el esquemático, el PCB y los documentos (ejecutar desde esta carpeta) |

PCB: 2 capas, 130 × 64 mm, todo THT, pistas de 0,4 mm, agujeros M2 en las cuatro esquinas.
