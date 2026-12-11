# Botones del ANDES_PAD

## Pulsador táctil 6x6 mm THT (cruceta, Select, Start)

| Dato | Valor |
| :--- | :--- |
| Huella KiCad | `Button_Switch_THT:SW_PUSH_6mm` |
| Patas | 4, en rectángulo de 6.5 x 4.5 mm; taladro 1.1 mm, pad 2.0 mm |
| Unión interna | Los dos pads "1" (fila de arriba en la huella) están unidos entre sí, y los dos "2" (fila de abajo) también |
| Uso | Par 1 = señal (GPIO), par 2 = GND |
| Altura sugerida | 5 mm para la cruceta (va bajo la tapa en cruz); la de Select/Start según la carcasa |

En el 6x6 estándar las patas salen por dos lados opuestos: 4.5 mm entre las dos patas de un mismo lado y 6.5 mm de un
lado al otro, y las patas enfrentadas (a 6.5 mm) están unidas por dentro. Es lo que supone la huella (pads "1" a
6.5 mm entre sí). Como el rectángulo es de 6.5 x 4.5 y no cuadrado, el pulsador **no entra girado 90°**: no puede
quedar siempre apretado. Igual conviene probar con el multímetro uno de la bolsa antes de soldar.

## Switch mecánico compatible Cherry MX (A, B, X, Y)

| Dato | Valor |
| :--- | :--- |
| Huella KiCad | `Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB` |
| Patas eléctricas | 2: pad 1 en (0, 0) y pad 2 en (−6.35, 2.54) respecto al origen; taladro 1.5 mm, pad ampliado a 2.4 mm |
| Agujeros sin cobre | Tetón central Ø4 mm y dos tetones de fijación Ø1.7 mm (en switches de 3 patas no se usan) |
| Centro del switch | (−2.54, +5.08) respecto al pad 1 |
| Uso | Pad 1 = señal, pad 2 = GND (el switch no tiene polaridad) |
| Tapas | Redondas, Ø ≤ 14 mm, impresas en 3D. En la v1.4 los MX van girados 45° en un rombo de radio 12 (17 mm entre vecinos): las tapas estándar cuadradas de 18 mm chocarían |

**Confirmado (2026-10-19):** el grupo indica que son switches Redragon "típicos" (los azules de
`foto_switches_mecanicos.jpg`): perfil normal, vástago en cruz, tetón central y 2 patas metálicas, es decir, MX de 3
patas. Todos los MX compatibles (Cherry, Outemu, Gateron, Redragon) usan el mismo patrón de patas, así que calzan en
esta huella; los agujeros de Ø1.7 para los tetones de 5 patas quedan vacíos. No sirven los de perfil bajo.

## Pulsador 6x6 en ángulo recto con soporte (L, R)

Fuente: link del profesor, AliExpress 1005008727916865 ("6x6mm tacto momentáneo ... ángulo recto con Stent
6*6*4,3/5/6/7/8/9/10MM", caja de 90). Plano de la publicación guardado en `pulsador_angulo_recto_plano.jpg`.

| Dato del plano | Valor | En la huella de la placa |
| :--- | :--- | :--- |
| Pines de contacto | 2, lámina 0.70 x 0.30 mm, a 4.5 mm entre sí | Taladro 0.99, pad 1.9, a 4.5 mm |
| Patas del soporte metálico | 2, lámina 1.00 x 0.40 mm, a 7.2 ± 0.5 mm entre sí | Taladro 1.5, pad 2.3, a 7.2 mm (centradas en el botón) |
| Fila de pines a fila del soporte | 2.5 mm | 2.49 mm |
| Cuerpo | 7.5 ± 0.5 de ancho, 6.8 de fondo, 7.2 de alto | Frente del cuerpo en el borde de la placa |
| Botón | Ø3.4, recorrido 0.25 mm; largo H = 4.3 a 10 mm según el modelo | No cambia la placa: solo cuánto sale del borde |

La huella oficial de KiCad (C&K PTS645Vx83) coincide en los pines; las patas del soporte se movieron a 7.2 mm y se
agrandaron (decisión 56).

