"""Router A* minimo sobre rejilla para una sola capa (F.Cu). Sin dependencias; lo importa gen_pcb.py.

Modelo: rejilla de PASO mm. Cada celda guarda el "dueno" del cobre que la bloquea:
  LIBRE (-1), un numero de red (>= 0) o MIXTO (-2: borde, agujero o dos redes distintas).
Una red N puede pasar por celdas LIBRE o de la propia red N. Al rutear una red, sus pistas se marcan como obstaculo
para las siguientes. Movimientos en 8 direcciones (pistas a 0/45/90 grados) con una penalizacion minima por giro
para que salgan tramos largos en vez de escaleras.

    r = Router(ancho_mm, alto_mm, radio_esquina_mm)
    r.pad(x, y, radio_mm, red)            # obstaculos de cobre (red = MIXTO si el pad no tiene red)
    r.agujero(x, y, radio_mm)             # NPTH / sin cobre, pero con separacion
    r.congelar()                          # guarda el estado "solo obstaculos" para poder reintentar
    segmentos = r.rutear(red, [(x1,y1), (x2,y2), ...])   # une todos los puntos de la red; None si falla
    r.quitar(red)                         # borra la ruta de una red (para re-rutearla con las demas fijas)
    r.poner(red, segmentos)               # vuelve a marcar una ruta guardada
    r.reiniciar()                         # borra todas las pistas y vuelve al estado congelado

ponytail: sin rip-up global; gen_pcb.py hace mejora local (quitar + rutear) red a red.
"""
import heapq
import math

PASO = 0.2          # mm por celda
ANCHO_PISTA = 0.4   # mm (0.2 hasta la v1.3; el profesor pidio 0.3-0.4 para soldar y retrabajar a mano)
CLEARANCE = 0.2     # mm, cobre-cobre
BORDE = 0.3         # mm, cobre a Edge.Cuts
MARGEN = 0.05       # mm extra para que el redondeo a rejilla nunca viole el DRC
PENALIZACION_GIRO = 0.05   # en celdas; solo desempata, no cambia la longitud optima de forma apreciable
MAX_EXPANSIONES = 150_000  # corta una busqueda que no va a ninguna parte
LIBRE, MIXTO = -1, -2


def codo(a, b):
    """Une a con b con 1 o 2 tramos a 0/45/90 grados: primero en diagonal y luego recto. Devuelve [a, (codo,) b].
    El codo cae dentro del rectangulo entre a y b, asi que si a esta dentro de un pad centrado en b, el codo tambien."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    if abs(dx) < 1e-9 or abs(dy) < 1e-9 or abs(abs(dx) - abs(dy)) < 1e-9:
        return [a, b]
    m = min(abs(dx), abs(dy))
    c = (round(a[0] + math.copysign(m, dx), 4), round(a[1] + math.copysign(m, dy), 4))
    return [a, c, b]


def angulo_ok(a, b):
    """True si el tramo a-b esta a 0, 45, 90 o 135 grados (tolerancia 0.01 grados)."""
    ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 45
    return min(ang, 45 - ang) < 0.01


def largo(segmentos):
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in segmentos)


class Router:
    def __init__(self, ancho, alto, radio_esquina):
        self.w, self.h, self.r = ancho, alto, radio_esquina
        self.nx, self.ny = int(round(ancho / PASO)) + 1, int(round(alto / PASO)) + 1
        self.occ = [LIBRE] * (self.nx * self.ny)
        self.pads = {}   # red -> [(x, y, radio)]
        self.rutas = {}  # red -> segmentos
        self._base = None
        margen = BORDE + ANCHO_PISTA / 2 + MARGEN
        for j in range(self.ny):
            for i in range(self.nx):
                if self._dist_al_borde(i * PASO, j * PASO) < margen:
                    self.occ[j * self.nx + i] = MIXTO

    def _dist_al_borde(self, x, y):
        """Distancia desde (x, y) al contorno (rectangulo con esquinas redondeadas); negativa si esta fuera."""
        r = self.r
        if (x < r or x > self.w - r) and (y < r or y > self.h - r):  # en una esquina redondeada
            cx = min(max(x, r), self.w - r)
            cy = min(max(y, r), self.h - r)
            return r - math.hypot(x - cx, y - cy)
        return min(x, self.w - x, y, self.h - y)

    def _marcar(self, x, y, radio, red):
        """Marca como ocupadas por `red` las celdas a menos de `radio` de (x, y)."""
        n = int(radio / PASO) + 1
        ci, cj = int(round(x / PASO)), int(round(y / PASO))
        r2 = radio * radio
        for j in range(max(0, cj - n), min(self.ny, cj + n + 1)):
            for i in range(max(0, ci - n), min(self.nx, ci + n + 1)):
                if (i * PASO - x) ** 2 + (j * PASO - y) ** 2 <= r2:
                    k = j * self.nx + i
                    if self.occ[k] == LIBRE:
                        self.occ[k] = red
                    elif self.occ[k] != red:
                        self.occ[k] = MIXTO

    def pad(self, x, y, radio, red):
        self.pads.setdefault(red, []).append((x, y, radio))
        self._marcar(x, y, radio + CLEARANCE + ANCHO_PISTA / 2 + MARGEN, red)

    def agujero(self, x, y, radio, separacion=0.25):
        self._marcar(x, y, radio + separacion + ANCHO_PISTA / 2 + MARGEN, MIXTO)

    def congelar(self):
        self._base = list(self.occ)

    def reiniciar(self):
        self.occ = list(self._base)
        self.rutas = {}

    def _marcar_segmento(self, a, b, red):
        radio = ANCHO_PISTA + CLEARANCE  # medio ancho propio + clearance + medio ancho ajeno; sin margen extra:
        # los vertices estan en la rejilla, asi que la distancia entre pistas paralelas es exacta (0.42 en diagonal)
        pasos = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) / (PASO / 2)))
        for s in range(pasos + 1):
            t = s / pasos
            self._marcar(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, radio, red)

    def poner(self, red, segmentos):
        for a, b in segmentos:
            self._marcar_segmento(a, b, red)
        self.rutas[red] = segmentos

    def quitar(self, red):
        """Reconstruye la ocupacion sin la ruta de `red` (las celdas no se pueden 'desmarcar' una a una)."""
        self.rutas.pop(red, None)
        self.occ = list(self._base)
        for otra, segs in self.rutas.items():
            for a, b in segs:
                self._marcar_segmento(a, b, otra)

    def _celdas_pad(self, x, y, radio):
        """Celdas cuyo centro cae dentro del pad (con 0.1 mm de margen hacia dentro)."""
        out = []
        n = int(radio / PASO) + 1
        ci, cj = int(round(x / PASO)), int(round(y / PASO))
        for j in range(max(0, cj - n), min(self.ny, cj + n + 1)):
            for i in range(max(0, ci - n), min(self.nx, ci + n + 1)):
                if math.hypot(i * PASO - x, j * PASO - y) <= max(radio - 0.1, PASO):
                    out.append((i, j))
        return out

    def _astar(self, red, origenes, destinos, centro_destino):
        nx, ny, occ = self.nx, self.ny, self.occ
        meta = set(destinos)
        if not meta or not origenes:
            return None
        tx, ty, tr = centro_destino[0] / PASO, centro_destino[1] / PASO, centro_destino[2] / PASO

        def h(i, j):  # octil hasta el borde del pad destino (admisible)
            a, b = abs(tx - i), abs(ty - j)
            return max(0.0, max(a, b) + 0.41421356 * min(a, b) - tr)

        g, padre, abiertos = {}, {}, []
        for o in origenes:
            g[o] = 0.0
            heapq.heappush(abiertos, (h(*o), 0.0, o, None, (0, 0)))
        vecinos = ((1, 0, 1.0), (-1, 0, 1.0), (0, 1, 1.0), (0, -1, 1.0),
                   (1, 1, 1.4142), (1, -1, 1.4142), (-1, 1, 1.4142), (-1, -1, 1.4142))
        cerrados = set()
        expansiones = 0
        while abiertos and expansiones < MAX_EXPANSIONES:
            f, gc, c, p, dir_llegada = heapq.heappop(abiertos)
            if c in cerrados:
                continue
            cerrados.add(c)
            padre[c] = p
            expansiones += 1
            if c in meta:
                camino = []
                while c is not None:
                    camino.append(c)
                    c = padre[c]
                return camino[::-1]
            i, j = c
            for di, dj, coste in vecinos:
                ni, nj = i + di, j + dj
                if not (0 <= ni < nx and 0 <= nj < ny):
                    continue
                o = occ[nj * nx + ni]
                if o != LIBRE and o != red:
                    continue
                if di and dj:  # en diagonal no se cortan esquinas ocupadas
                    o1, o2 = occ[j * nx + ni], occ[nj * nx + i]
                    if (o1 != LIBRE and o1 != red) or (o2 != LIBRE and o2 != red):
                        continue
                v = (ni, nj)
                ng = gc + coste + (PENALIZACION_GIRO if dir_llegada != (0, 0) and dir_llegada != (di, dj) else 0.0)
                if ng < g.get(v, 1e18):
                    g[v] = ng
                    heapq.heappush(abiertos, (ng + h(ni, nj), ng, v, c, (di, dj)))
        return None

    @staticmethod
    def _simplificar(camino):
        """Deja solo los vertices donde cambia la direccion."""
        if len(camino) < 3:
            return camino
        out = [camino[0]]
        for a, b, c in zip(camino, camino[1:], camino[2:]):
            if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1]):
                out.append(b)
        out.append(camino[-1])
        return out

    def rutear(self, red, puntos):
        """Une todos los puntos (centros de pad) de la red. Devuelve lista de segmentos [((x1,y1),(x2,y2)), ...]."""
        radios = {(x, y): r for x, y, r in self.pads.get(red, [])}
        conectados = [puntos[0]]
        pendientes = list(puntos[1:])
        segmentos = []
        while pendientes:
            pendientes.sort(key=lambda p: min(math.hypot(p[0] - c[0], p[1] - c[1]) for c in conectados))
            destino = pendientes.pop(0)
            rd = radios.get(destino, 1.0)
            origenes = [c for p in conectados for c in self._celdas_pad(p[0], p[1], radios.get(p, 1.0))]
            destinos = self._celdas_pad(destino[0], destino[1], rd)
            camino = self._astar(red, origenes, destinos, (destino[0], destino[1], rd))
            if camino is None:
                if segmentos:  # deja la ocupacion coherente si falla a medias
                    self.quitar(red)
                return None
            pts = [(round(i * PASO, 3), round(j * PASO, 3)) for i, j in self._simplificar(camino)]
            ini = min(conectados, key=lambda c: math.hypot(c[0] - pts[0][0], c[1] - pts[0][1]))
            # tramos hasta los centros de pad: los pads estan fuera de la rejilla, asi que el ultimo tramo se hace con
            # un codo de 0/45/90 grados que queda entero dentro del pad (antes era un tramo recto de angulo libre)
            pts = codo(ini, pts[0])[:-1] + pts + codo(pts[-1], destino)[1:]
            for a, b in zip(pts, pts[1:]):
                if a != b:
                    segmentos.append((a, b))
                    self._marcar_segmento(a, b, red)
            conectados.append(destino)
        self.rutas[red] = segmentos
        return segmentos


if __name__ == "__main__":  # autocomprobacion: dos pads con un obstaculo en medio, quitar/poner y reinicio
    r = Router(10, 10, 0.5)
    r.pad(2, 5, 1.0, 0)
    r.pad(8, 5, 1.0, 0)
    r.pad(5, 5, 1.0, 1)  # obstaculo de otra red en linea recta
    r.congelar()
    s = r.rutear(0, [(2, 5), (8, 5)])
    assert s and 3 <= len(s) <= 8, s  # con penalizacion de giro no debe salir una escalera (+2 codos en los pads)
    for a, b in s:  # ninguna pista pasa cerca del pad ajeno
        for t in (0, 0.5, 1):
            x, y = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t
            assert math.hypot(x - 5, y - 5) >= 1.0 + CLEARANCE + ANCHO_PISTA / 2 - 1e-6, (x, y)
    ocupadas = sum(1 for o in r.occ if o == 0)
    r.quitar(0)
    assert sum(1 for o in r.occ if o == 0) < ocupadas and 0 not in r.rutas
    r.poner(0, s)
    assert sum(1 for o in r.occ if o == 0) == ocupadas
    r.reiniciar()
    assert not r.rutas
    c = codo((0.0, 0.0), (0.3, 0.8))
    assert len(c) == 3 and all(angulo_ok(a, b) for a, b in zip(c, c[1:])), c
    assert all(angulo_ok(a, b) for a, b in s), s
    print("rutear OK:", len(s), "segmentos,", round(largo(s), 2), "mm")
