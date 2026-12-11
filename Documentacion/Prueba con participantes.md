# Experiencia de uso

Hoja para imprimir: [`hoja_prueba_usuarios.pdf`](Hoja%20de%20prueba%20con%20participantes.pdf) (prueba, hallazgos y entrevistas).

## Protocolo

Personas que no son del grupo. Se les entrega el control apagado y desconectado y **no se explica nada**: tienen que
conectarlo al computador y jugar **Blocky League** (fútbol en el navegador) en modo mando. Se observa qué hacen, qué
les cuesta y qué comentan, y se saca una foto del agarre (en [`fotos/`](../Fotos/Participantes)).

## Resultados

| Resultado | |
| :--- | :--- |
| Personas | 3 |
| Conectarlo y empezar a jugar | Las 3 lo conectaron y empezaron a jugar sin ayuda |
| Comodidad | Las 3 dijeron que era cómodo |

| Persona | Fotos | Observaciones |
| :---: | :--- | :--- |
| 1 | `persona1_agarre_frontal.jpg`, `persona1_agarre_lateral.jpg`, `persona1_jugando.jpg` | Lo conectó y jugó sin ayuda; cómodo |
| 2 | `persona2_jugando_blocky_league.jpg`, `persona2_jugando_blocky_league_2.jpg` | Lo conectó y jugó sin ayuda; cómodo |
| 3 | `persona3_jugando.jpg`, `persona3_agarre_lateral.jpg` | Notó triángulo y cuadrado invertidos y que Select y Start funcionaban como gatillos (hallazgo 2) |

Hallazgos que aparecieron en la prueba (sin persona asignada): la acción principal estaba a la derecha y no abajo,
los botones de la derecha topaban con la carcasa y la cruceta se siente áspera.

## Hallazgos y cambios aplicados

| # | Hallazgo | Requisito | Cambio aplicado | Evidencia |
| :---: | :--- | :--- | :--- | :--- |
| 1 | En los juegos buscaban la acción principal en el botón de abajo (la X de PlayStation), pero esa función estaba en el de la derecha (el círculo) | Que sirva en mis juegos | **Aplicado:** se intercambiaron esos dos botones en el firmware (`BOTON_HID` en `Programa del control/andes_pad/andes_pad.ino`) | `Documentacion/Cambios del prototipo.md` #9 |
| 2 | Persona 3: triángulo y cuadrado estaban invertidos, y Select y Start funcionaban como gatillos | Que sirva en mis juegos | **Aplicado:** botón de arriba y de la izquierda intercambiados; Select y Start pasaron a los botones 9 y 10 del mando | `Documentacion/Cambios del prototipo.md` #10 |
| 3 | Los botones de la derecha topaban con la carcasa y se apretaban solos | Que no apriete solo | **Aplicado:** se calentó la tapa sobre esos botones y se amoldó con el dedo hasta dejarles espacio | `Documentacion/Cambios del prototipo.md` #11 |
| 4 | La cruceta se siente áspera, por la impresión | Jugar sin roces | **Pendiente:** no se alcanzó a arreglar (lijar o reimprimir) | — |
| 5 | Todos lo conectaron, empezaron a jugar bien y lo encontraron cómodo | Enchufar y jugar ≤ 10 s | Se mantiene el diseño | `fotos/` |
