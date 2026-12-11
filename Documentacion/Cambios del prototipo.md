# CAMBIOS: placa armada frente al diseño

Todo lo que se cambió al armar y poner en marcha la placa. La PCB fabricada es la v1.4 de `hardware/ANDES_PAD/`.

| # | Fecha | Qué cambió | Por qué | Evidencia |
| :---: | :--- | :--- | :--- | :--- |
| 1 | Nov 2026 | Switches A/B/X/Y: Granvela HUANO Brown (MX, 3 patas) en vez de los Redragon prestados | Los Redragon no calzaban en la huella MX | DECISIONES 71 y 73 |
| 2 | Nov 2026 | Lado J2 de los sockets resoldado (el grupo y el profesor) | Al probar, DOWN, LEFT, SELECT, L, UP y RIGHT se mezclaban | Log de la prueba de botones |
| 3 | 27-11-2026 | Diagnóstico: fuga entre pines vecinos de J2 | Con LEFT apretado, DOWN bajaba a 1,37 V y SELECT a 1,85 V (deberían quedar en 3,3 V). Continuidad sin cortos: fuga resistiva | Mediciones con multímetro |
| 4 | 01-12-2026 | **Módulo ESP32-S3 reemplazado** | El módulo 1 tenía la flash dañada (`partition table error`, `invalid magic number`) y la fuga en 3 botones | Monitor Serie |
| 5 | 01-12-2026 | Del módulo nuevo se soldaron **solo 13 de 18 pines** (GND + 12 GPIO). Sin 5V, 3V3, TX, RX ni GPIO3 | No tienen conexión en la PCB; menos riesgo de puentes, sobre todo entre 5V, GND y 3V3 | `Fotos/Montaje/Pines a soldar.png` |
| 6 | 01-12-2026 | **Filtro por voltaje en el firmware** para DOWN (GPIO9) y SELECT (GPIO8) | Con el módulo nuevo quedó una fuga solo entre esos dos: apretando DOWN, SELECT quedaba en 1,32 V; apretando SELECT, DOWN quedaba en 2,0 V (zona que la entrada digital no sabe leer). Esos dos se leen con el ADC y cuentan como apretados solo bajo 0,7 V | Log serie: suelto 3174 mV; SELECT apretado = 0 mV con DOWN en 1499 mV. 12 / 12 limpios |

## Carcasa (piezas impresas)

| # | Fecha | Qué cambió | Por qué |
| :---: | :--- | :--- | :--- |
| 7 | 09-12-2026 | Botón de acción más alto: de 4 mm a 8,5 mm (Ø12 → Ø13,2 mm), en tres versiones | Quedaba muy bajo y las tapas no calzaban |
| 8 | 09-12-2026 | Soportes nuevos para Select y Start, más anchos (11,2 × 17,2 mm) | Select y Start quedaban sueltos, bailaban y se caían al poner la carcasa |

Versiones anteriores en `cad/stl/versiones_anteriores/`.

## Después de la prueba con usuarios

| # | Fecha | Qué cambió | Por qué |
| :---: | :--- | :--- | :--- |
| 9 | 11-12-2026 | Firmware: en modo mando se intercambiaron el botón de abajo (B) y el de la derecha (A) | Los usuarios buscaban la acción principal del juego en el botón de abajo (la X de PlayStation), pero estaba en el de la derecha (el círculo) |
| 10 | 11-12-2026 | Firmware: se intercambiaron el botón de arriba (X) y el de la izquierda (Y), y SELECT / START pasaron a los botones 9 y 10 | Con la persona 3: triángulo y cuadrado estaban invertidos, y Select y Start funcionaban como gatillos en los juegos |
| 11 | 11-12-2026 | Carcasa: se calentó la tapa sobre los botones de la derecha y se amoldó con el dedo | Los botones de la derecha topaban con la carcasa y se apretaban solos |

**Cables volantes:** ninguno. **Componentes de la PCB cambiados:** ninguno, aparte de los switches (#1) y el módulo (#4).

Arreglo de fondo pendiente para la fuga de DOWN–SELECT: limpiar entre los pines 8 y 9 del socket J2 con alcohol
isopropílico, o poner resistencias de pull-up de 4,7 kΩ a 3V3. Con eso se podría apagar el filtro
(`USAR_FILTRO = false` en `Programa del control/andes_pad/andes_pad.ino`).


## 2026-12-11 — Firmware de la demo y mapeo final

Por solicitud de Paolo se publica la fuente exacta cargada: ADC independiente en doce entradas, mediana de tres lecturas, histéresis 350/500 mV (derecha 100/200), antirrebote 15 ms. GPIO y hardware sin cambios. X=B0, Círculo=B1, Cuadrado=B2, Triángulo=B3, Select=B8, Start=B9, L1=B4/LB y R1=B7/RT. Sprint automático y doble RT para adelantar balón según la ayuda de Blocky League. Compilación y hashes de escritura comprobados; pendiente confirmar L1/R1 en el juego. Persiste el límite observado de izquierda transitoria al iniciar abajo+derecha. Se conservan fuente anterior y respaldo de demo10-12; documentación actual en Programa del control/README.md.
