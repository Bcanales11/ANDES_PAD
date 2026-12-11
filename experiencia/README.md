# Experiencia de uso

Hoja para imprimir: [`hoja_prueba_usuarios.pdf`](hoja_prueba_usuarios.pdf) (prueba, hallazgos y entrevistas).

## Entrevistas para el perfil (mínimo 3, fuera del grupo)

| # | Persona (inicial, carrera) | Cómo juega hoy | Qué dijo que necesita |
| :---: | :--- | :--- | :--- |
| 1 | | | |
| 2 | | | |
| 3 | | | |

## Protocolo

5 personas del perfil que no son del grupo. Se entrega el control apagado y desconectado y **no se explica nada**.
Tres tareas: sacarlo de la mochila, conectarlo hasta que el PC lo reconozca y jugar un minuto. Se anota tiempo y
errores por tarea y se saca una foto de cada agarre (en [`fotos/`](fotos/)).

## Prueba realizada

Juego: **Blocky League** (fútbol en el navegador), en modo mando. Fotos en [`fotos/`](fotos/).

| Resultado | |
| :--- | :--- |
| Personas | 3 (fotos en `fotos/`) |
| Conectarlo y empezar a jugar | Todos lo conectaron y empezaron a jugar bien, sin ayuda |
| Comodidad | Todos dijeron que era cómodo |

## Resultados por persona

| # | Persona | Mochila (s / errores) | Conectar (s / errores) | Jugar 1 min (errores / roces) | Qué dijo al verlo | Qué le costó |
| :---: | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | | | | | | |
| 2 | | | | | | |
| 3 | | | | | | |
| 4 | | | | | | |
| 5 | | | | | | |

## Hallazgos y cambios aplicados

| # | Hallazgo | Requisito | Cambio aplicado | Evidencia |
| :---: | :--- | :--- | :--- | :--- |
| 1 | En los juegos buscaban la acción principal en el botón de abajo (la X de PlayStation), pero esa función estaba en el de la derecha (el círculo) | Que sirva en mis juegos | **Aplicado:** se intercambiaron esos dos botones en el firmware (`BOTON_HID` en `firmware/andes_pad/andes_pad.ino`) | `CAMBIOS.md` #9 |
| 2 | Persona 3: triángulo y cuadrado estaban invertidos, y Select y Start funcionaban como gatillos | Que sirva en mis juegos | **Aplicado:** botón de arriba y de la izquierda intercambiados; Select y Start pasaron a los botones 9 y 10 del mando | `CAMBIOS.md` #10 |
| 3 | Los botones de la derecha topaban con la carcasa y se apretaban solos | Que no apriete solo | **Aplicado:** se calentó la tapa sobre esos botones y se amoldó con el dedo hasta dejarles espacio | `CAMBIOS.md` #11 |
| 4 | La cruceta se siente áspera, por la impresión | Jugar sin roces | **Pendiente:** no se alcanzó a arreglar (lijar o reimprimir) | — |
| 5 | Todos lo conectaron, empezaron a jugar bien y lo encontraron cómodo | Enchufar y jugar ≤ 10 s | Se mantiene el diseño | `fotos/` |
