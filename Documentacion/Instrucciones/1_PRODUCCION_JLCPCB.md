# 1. Producción en JLCPCB

## Antes de pedir (obligatorio según la corrección del profesor)

1. **Medir con calibre** la separación entre las dos filas de pines del ESP32-S3 SuperMini: debe dar **15.24 mm**
   (borde exterior a borde exterior de dos pines enfrentados, menos el ancho de un pin, ≈ 0.64 mm). Sin calibre:
   enchufar el módulo en una protoboard sobre dos tiras hembra 1x9 separadas 6 agujeros; si entra sin forzar, son
   15.24. Si da otra cosa, **no pedir**: hay que mover J1 en `scripts/gen_pcb.py` y regenerar.
2. **Prueba de impresión 1:1:** imprimir `ANDES_PAD/verificacion/impresion_1a1.pdf` al 100 % ("tamaño real"),
   comprobar que la regla mide 100 mm y poner encima los componentes reales: las patas deben caer en sus círculos.

## Archivo a subir

`fabricacion/ANDES_PAD_gerbers.zip` (7 capas Gerber + `PTH.drl` + `NPTH.drl` + mapas de taladros + job). Se sube tal
cual, sin descomprimir.

## Opciones del pedido

Los nombres de las opciones pueden cambiar un poco en la web de JLCPCB; lo importante es el valor.

| Opción | Valor |
| :--- | :--- |
| Base Material | FR-4 |
| Layers | 2 |
| Dimensions | 130 x 64 mm (la web lo detecta del zip) |
| PCB Qty | 5 (mínimo) |
| PCB Thickness | 1.6 mm |
| PCB Color | Negro (serigrafía blanca); cualquier color sirve |
| Surface Finish | HASL lead free (sin plomo) |
| Outer Copper Weight | 1 oz |
| Ensamblaje (PCB Assembly) | **No**: todo es THT y se suelda a mano |
| Stencil | No (no hay componentes SMD) |

## Qué revisar en el visor de Gerbers antes de pagar

- [ ] Contorno de **130 x 64 mm** con las 4 esquinas redondeadas.
- [ ] 4 agujeros de tornillo M2 en las esquinas.
- [ ] Dos columnas de 9 pads arriba al centro (sockets del módulo).
- [ ] 4 agujeros grandes (Ø4) de los switches A/B/X/Y, en rombo y girados 45°.
- [ ] Serigrafía superior con los nombres de los botones y `ANDES PAD v1.4 - IND474 G2 - 2026`.
- [ ] Serigrafía posterior legible (no espejada): contorno del módulo, flecha, `USB`, `CHIP Y USB-C HACIA AFUERA`,
      los "1" de los sockets y `ESP32-S3 SuperMini`.
- [ ] Pistas en la cara superior y la cara inferior cubierta por el plano de masa.

Guardar una captura del visor en `ANDES_PAD/verificacion/`.

## Verificación ya hecha (kicad-cli 10.0.6)

ERC 0 errores / 0 avisos; DRC 0 errores, 0 sin conectar, paridad esquemático-PCB 0; 8 avisos
`lib_footprint_mismatch` esperados (pads agrandados a propósito para soldar a mano, `Documentacion/Decisiones de diseño.md` 49). El zip se
revisó con otro programa (`scripts/revisar_gerbers.py`): 7 capas, 130 x 64 mm, 58 taladros metalizados y 16 sin cobre.
