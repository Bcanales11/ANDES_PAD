# CAD de la carcasa

Modelado en Fusion 360 a partir del STEP de la placa ([`placa_referencia/`](placa_referencia/)). Carcasa en dos mitades;
botones, cruceta y gatillos como piezas separadas.

## Piezas para imprimir (`stl/`)

| Archivo | Pieza | Medidas (mm) | Copias | Archivo original |
| :--- | :--- | :--- | :---: | :--- |
| `carcasa_superior.stl` | Mitad superior | 157 × 112 × 28 | 1 | `SD_PS_202_11` |
| `carcasa_inferior.stl` | Mitad inferior | 157 × 112 × 31 | 1 | `SD_PS_202_21` |
| `cruceta.stl` | Cruceta de una pieza | 28 × 28 × 17 | 1 | `SD_PS_202_51` |
| `gatillo_1.stl`, `gatillo_2.stl` | L1 y R1 (geometrías distintas) | 23 × 6,5 × 12 | 1 + 1 | `SD_PS_202_61`, `_71` |
| `boton_accion_x4.stl` | Botón de acción A/B/X/Y | Ø13,2 × 8,5 | 4 | `Boton Accion 4 Copias` |
| `boton_select_start_x2.stl` | Select / Start | 9,2 × 15,2 × 7 | 2 | `Select:Start 2 Copias` |
| `soporte_select.stl`, `soporte_start.stl` | Soporte de Select y de Start | 11,2 × 17,2 × 3,7 | 1 + 1 | `Soporte Select/Start 1 Copia` |

Material: PLA, impresión FDM. Tornillos: 4, reutilizados de un control de PS4.

> La identificación de cada pieza se hizo por sus medidas. Paolo debe confirmar que los nombres calzan.
> `carcasa_superior.stl` no es un sólido cerrado según trimesh: revisarlo en el programa de impresión si se reimprime.

## Versiones anteriores (`stl/versiones_anteriores/`)

Los botones cambiaron entre el 3 y el 9 de diciembre. Sirven como evidencia de iteración:

| Archivo | Cambio |
| :--- | :--- |
| `2026-12-03_boton_accion_a/b.stl` | Primer botón de acción: Ø12 × 4 mm |
| `2026-12-09a_boton_accion_alto6mm.stl` | Ø13,2 × 6 mm |
| `2026-12-09b_boton_accion_alto8.5mm.stl` | Ø13,2 × 8,5 mm (la que quedó) |
| `2026-12-09a/b_boton_select_start.stl` | 10 × 16 mm; luego pasó a 9,2 × 15,2 mm con soporte aparte |

> Completar el motivo de cada cambio (por ejemplo: el botón no llegaba al switch, quedaba suelto, rozaba).

## Pendiente

- Subir el archivo fuente de Fusion 360 (`.f3d`) o un STEP del conjunto.
- Probeta de holguras y ficha CMF con muestra de 30 × 30 mm.
