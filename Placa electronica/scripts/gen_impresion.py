#!/usr/bin/env python3
"""Genera ANDES_PAD/verificacion/impresion_1a1.pdf: la "prueba de impresion 1:1" de la guia, con las medidas de cada
componente. Dos hojas horizontales, A4 por defecto o carta con --carta:

  Hoja 1: cara superior de la placa (F.Cu + F.SilkS + Edge.Cuts) a escala 1:1, con el centro de cada componente
          marcado y acotado desde la esquina superior izquierda, las cotas de la placa y de los agujeros, una tabla de
          posiciones y una regla de 100 mm para comprobar que la impresora no escalo la hoja.
  Hoja 2: ficha de medidas de cada tipo de componente (pulsador 6x6, pulsador en angulo recto, switch MX, sockets y
          modulo, agujeros M2 y tapas impresas). Cada dibujo dice su escala.

Uso: imprimir al 100 % (sin "ajustar a la pagina"), medir la regla, poner encima los botones y el modulo y
compararlos con las cotas. Las posiciones y los pads se leen del .kicad_pcb, asi que la hoja siempre coincide con la
placa. Las medidas de los cuerpos son las del dibujo F.Fab de cada huella oficial de KiCad.

Ejecutar desde la raiz del proyecto, con KiCad 10 instalado y cairosvg + pypdf (pip install cairosvg pypdf):
    python scripts/gen_impresion.py            # A4 -> verificacion/impresion_1a1.pdf
    python scripts/gen_impresion.py --carta    # carta -> verificacion/impresion_1a1_carta.pdf
"""
import io
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile

import cairosvg
from pypdf import PdfReader, PdfWriter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sexp  # noqa: E402

CANDIDATOS = [os.environ.get("KICAD_CLI"), r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe",
              "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli", shutil.which("kicad-cli")]
CLI = next((c for c in CANDIDATOS if c and os.path.exists(c)), None) or sys.exit("No encuentro kicad-cli (KICAD_CLI)")
PROYECTO = "ANDES_PAD"
VERSION = "v1.4"
CARTA = "--carta" in sys.argv          # python scripts/gen_impresion.py --carta -> hoja carta (Letter) horizontal
HOJA_W, HOJA_H = (279.4, 215.9) if CARTA else (297.0, 210.0)  # carta o A4 horizontal, mm
CELDA_W = 88.0 if CARTA else 92.0      # ancho de cada ficha de la hoja 2
ANCHO, ALTO, RADIO = 130.0, 64.0, 6.0  # placa (seccion 6)
ROJO, AZUL, GRIS = "#c0392b", "#1f5fa8", "#777"
FUENTE = 'font-family="Helvetica, Arial, sans-serif"'

# Centro del boton respecto al origen de su huella (igual que CENTRO_BOTON en gen_pcb.py)
CENTRO = {
    "SW_PUSH_6mm": (3.25, 2.25),
    "SW_Tactile_SPST_Angled_PTS645Vx83-2LFS": (2.25, 0.0),
    "SW_Cherry_MX_1.00u_PCB": (-2.54, 5.08),
    "MountingHole_2.2mm_M2": (0.0, 0.0),
    "PinSocket_1x09_P2.54mm_Vertical": (0.0, 0.0),
}
NOMBRE = {"SW1": "UP", "SW2": "DOWN", "SW3": "LEFT", "SW4": "RIGHT", "SW5": "A", "SW6": "B", "SW7": "X", "SW8": "Y",
          "SW9": "START", "SW10": "SELECT", "SW11": "L", "SW12": "R", "J1": "socket der.", "J2": "socket izq.",
          "H1": "M2", "H2": "M2", "H3": "M2", "H4": "M2"}
TIPO = {"SW_PUSH_6mm": "pulsador 6x6", "SW_Tactile_SPST_Angled_PTS645Vx83-2LFS": "6x6 en ángulo recto",
        "SW_Cherry_MX_1.00u_PCB": "switch MX", "MountingHole_2.2mm_M2": "agujero Ø2.2",
        "PinSocket_1x09_P2.54mm_Vertical": "socket 1x9 atrás"}


# ---------------------------------------------------------------------------------------------- dibujo basico
def num(v):
    """Numero en mm sin ceros de sobra: 27 -> '27', 6.35 -> '6.35'."""
    return f"{v:.2f}".rstrip("0").rstrip(".")


def texto(x, y, t, tam=2.4, color="#222", ancla="start", peso="normal", rot=0):
    r = f' transform="rotate({rot} {x:.3f} {y:.3f})"' if rot else ""
    return (f'<text x="{x:.3f}" y="{y:.3f}" {FUENTE} font-size="{tam}" font-weight="{peso}" fill="{color}" '
            f'text-anchor="{ancla}"{r}>{t}</text>')


def linea(x1, y1, x2, y2, color="#222", ancho=0.2, guiones=""):
    g = f' stroke-dasharray="{guiones}"' if guiones else ""
    return (f'<line x1="{x1:.3f}" y1="{y1:.3f}" x2="{x2:.3f}" y2="{y2:.3f}" stroke="{color}" '
            f'stroke-width="{ancho}"{g}/>')


def flecha(x, y, dx, dy, color=ROJO, largo=1.1, media=0.35):
    """Punta de flecha en (x, y) apuntando en la direccion (dx, dy)."""
    nx, ny = -dy, dx
    bx, by = x - dx * largo, y - dy * largo
    return (f'<path d="M{x:.3f},{y:.3f} L{bx + nx * media:.3f},{by + ny * media:.3f} '
            f'L{bx - nx * media:.3f},{by - ny * media:.3f} Z" fill="{color}"/>')


def cota(p1, p2, off, txt, color=ROJO, tam=2.2):
    """Cota entre p1 y p2 (mm de la hoja), desplazada 'off' mm hacia la normal izquierda de p1->p2."""
    (x1, y1), (x2, y2) = p1, p2
    largo = math.hypot(x2 - x1, y2 - y1)
    dx, dy = (x2 - x1) / largo, (y2 - y1) / largo
    nx, ny = dy, -dx
    s = 1 if off >= 0 else -1
    q1 = (x1 + nx * off, y1 + ny * off)
    q2 = (x2 + nx * off, y2 + ny * off)
    out = [linea(x1 + nx * s * 0.4, y1 + ny * s * 0.4, q1[0] + nx * s * 0.8, q1[1] + ny * s * 0.8, color, 0.12),
           linea(x2 + nx * s * 0.4, y2 + ny * s * 0.4, q2[0] + nx * s * 0.8, q2[1] + ny * s * 0.8, color, 0.12),
           linea(*q1, *q2, color, 0.15)]
    if largo >= 3.0:
        out += [flecha(*q1, -dx, -dy, color), flecha(*q2, dx, dy, color)]
    else:  # cota corta: flechas por fuera
        out += [flecha(*q1, dx, dy, color), flecha(*q2, -dx, -dy, color),
                linea(q1[0] - dx * 2.2, q1[1] - dy * 2.2, *q1, color, 0.15),
                linea(*q2, q2[0] + dx * 2.2, q2[1] + dy * 2.2, color, 0.15)]
    ang = math.degrees(math.atan2(dy, dx))
    if ang > 90.1 or ang < -90.1:
        ang += 180
    mx, my = (q1[0] + q2[0]) / 2 + nx * s * 0.7, (q1[1] + q2[1]) / 2 + ny * s * 0.7
    if s < 0 and abs(dx) > 0.5:     # cota horizontal por debajo: el texto va debajo de la linea
        my += tam * 0.75
    return "".join(out) + texto(mx, my, txt, tam, color, "middle", rot=ang if abs(ang) > 0.1 else 0)


def nota(x, y, txt, color=ROJO, tam=2.2, ancla="start", punto=None):
    """Texto con una linea guia opcional hasta 'punto'."""
    s = ""
    if punto:
        s += linea(punto[0], punto[1], x, y - tam * 0.35, color, 0.12) + f'<circle cx="{punto[0]:.3f}" ' \
             f'cy="{punto[1]:.3f}" r="0.3" fill="{color}"/>'
    return s + texto(x, y, txt, tam, color, ancla)


def circulo(x, y, d, borde="#222", relleno="none", ancho=0.2):
    return f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{d / 2:.3f}" fill="{relleno}" stroke="{borde}" stroke-width="{ancho}"/>'


def rect(x, y, w, h, borde="#222", relleno="none", ancho=0.2, guiones="", rx=0):
    g = f' stroke-dasharray="{guiones}"' if guiones else ""
    return (f'<rect x="{x:.3f}" y="{y:.3f}" width="{w:.3f}" height="{h:.3f}" rx="{rx}" fill="{relleno}" '
            f'stroke="{borde}" stroke-width="{ancho}"{g}/>')


def regla(x, y, mm=100):
    s = linea(x, y, x + mm, y, "black", 0.3)
    for i in range(mm // 10 + 1):
        s += linea(x + i * 10, y, x + i * 10, y - (4 if i % 5 == 0 else 2.5), "black", 0.25)
    return s + texto(x, y + 5, "0", 3) + texto(x + mm, y + 5, f"{mm} mm", 3, ancla="end")


def hoja_svg(contenido):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{HOJA_W}mm" height="{HOJA_H}mm" '
            f'viewBox="0 0 {HOJA_W} {HOJA_H}"><rect width="{HOJA_W}" height="{HOJA_H}" fill="white"/>'
            + contenido + "</svg>")


# ---------------------------------------------------------------------------------------------- datos del PCB
def leer_componentes(pcb):
    """Lista de (ref, huella, x_centro, y_centro, cara) leida del .kicad_pcb."""
    with open(pcb, encoding="utf-8") as f:
        arbol = sexp.loads(f.read())
    comps = []
    for fp in sexp.find_all(arbol, "footprint"):
        huella = fp[1].split(":")[1]
        ref = next(p[2] for p in sexp.find_all(fp, "property") if p[1] == "Reference")
        at = sexp.find(fp, "at")
        x, y = float(at[1]), float(at[2])
        rot = float(at[3]) if len(at) > 3 else 0.0
        dx, dy = CENTRO[huella]
        c, s = math.cos(math.radians(-rot)), math.sin(math.radians(-rot))
        comps.append((ref, huella, x + dx * c - dy * s, y + dx * s + dy * c, sexp.find(fp, "layer")[1]))
    orden = lambda r: (r[0].rstrip("0123456789"), int(r[0].lstrip("SWJH")))  # noqa: E731
    return sorted(comps, key=orden)


# ---------------------------------------------------------------------------------------------- hoja 1
def hoja_placa(interior, comps):
    x0, y0 = (HOJA_W - ANCHO) / 2, 46.0
    p = [texto(15, 13, f"ANDES PAD {VERSION} — prueba de impresión 1:1 con medidas (hoja 1 de 2: placa)", 5.5,
               peso="bold"),
         texto(15, 20, "1. Imprimir al 100 % (\"tamaño real\", sin ajustar a la página) y medir la regla de abajo: "
                       "debe dar 100 mm.", 2.9),
         texto(15, 25, "2. Medidas en mm desde la esquina superior izquierda de la placa (x hacia la derecha, y hacia "
                       "abajo). Cruz roja = centro de cada botón.", 2.9),
         texto(15, 30, "3. Poner encima cada pieza real: sus patas deben caer en los círculos. Las medidas de cada "
                       "pieza están en la hoja 2.", 2.9),
         f'<g transform="translate({x0} {y0})">{interior}</g>']

    def P(x, y):
        return x0 + x, y0 + y

    # cotas de la placa
    p.append(cota(P(0, 0), P(ANCHO, 0), 12.5, f"{num(ANCHO)} (ancho placa)", AZUL, 2.4))
    p.append(cota(P(ANCHO, 0), P(ANCHO, ALTO), 9.0, f"{num(ALTO)} (alto placa)", AZUL, 2.4))
    p.append(nota(x0 + ANCHO + 4, y0 + ALTO + 5, f"esquinas R{num(RADIO)}", AZUL, 2.2, punto=P(ANCHO - 1.8, ALTO - 1.8)))
    # centros y coordenadas
    for ref, huella, x, y, cara in comps:
        if huella.startswith("PinSocket"):
            continue
        cx, cy = P(x, y)
        color = AZUL if huella.startswith("Mounting") else ROJO
        p.append(linea(cx - 1.6, cy, cx + 1.6, cy, color, 0.18) + linea(cx, cy - 1.6, cx, cy + 1.6, color, 0.18))
    # cotas de los centros (x arriba, y a la izquierda), agrupadas para no repetir
    xs = sorted({round(x, 2) for r, h, x, y, c in comps if h.startswith("SW_")})
    for i, x in enumerate(xs):
        p.append(linea(*P(x, 0), *P(x, -2.0 - 3.2 * (i % 3)), ROJO, 0.1, "0.6 0.4"))
        p.append(texto(x0 + x, y0 - 2.6 - 3.2 * (i % 3), num(x), 2.0, ROJO, "middle"))
    ys = sorted({round(y, 2) for r, h, x, y, c in comps if h.startswith("SW_")})
    for i, y in enumerate(ys):
        p.append(linea(*P(0, y), *P(-2.0 - 6.0 * (i % 3), y), ROJO, 0.1, "0.6 0.4"))
        p.append(texto(x0 - 2.6 - 6.0 * (i % 3), y0 + y + 0.7, num(y), 2.0, ROJO, "end"))
    p.append(texto(x0 - 2, y0 - 4.2, "x de cada centro →", 2.0, ROJO, "end"))
    p.append(texto(x0 - 21, y0 + ALTO + 4, "↑ y de cada centro", 2.0, ROJO))
    # agujeros M2
    p.append(cota(P(0, 6), P(6, 6), -3.2, "6", AZUL, 2.0))
    p.append(cota(P(6, ALTO - 6), P(ANCHO - 6, ALTO - 6), -10.0, f"{num(ANCHO - 12)} entre centros de los agujeros M2 "
                  "(Ø2.2, a 6 mm de cada borde)", AZUL, 2.0))
    p.append(cota(P(ANCHO - 6, 6), P(ANCHO - 6, ALTO - 6), 3.4, f"{num(ALTO - 12)}", AZUL, 2.0))
    # sockets del modulo
    j = {r: (x, y) for r, h, x, y, c in comps if h.startswith("PinSocket")}
    (xi, yi), (xd, yd) = j["J2"], j["J1"]
    p.append(cota(P(xi, yi + 20.32), P(xd, yd + 20.32), -3.0, f"{num(xd - xi)} entre filas", ROJO, 2.0))
    p.append(nota(x0 + xd + 3.5, y0 + yd + 1.5, f"pin 1: x {num(xi)} / {num(xd)}, y {num(yi)}", ROJO, 1.9,
                  punto=P(xd, yd)))

    # tabla de posiciones
    ty = y0 + ALTO + 22
    p.append(texto(15, ty, "Centro de cada componente (mm desde la esquina superior izquierda)", 3.2, peso="bold"))
    cols = [(10, 0, 7), (96, 7, 14), (182, 14, 99)] if CARTA else [(15, 0, 7), (105, 7, 14), (192, 14, 99)]
    for cx0, a, b in cols:
        p.append(texto(cx0, ty + 6, "Ref.", 2.6, peso="bold") + texto(cx0 + 13, ty + 6, "Botón", 2.6, peso="bold")
                 + texto(cx0 + 38, ty + 6, "x", 2.6, peso="bold", ancla="end")
                 + texto(cx0 + 50, ty + 6, "y", 2.6, peso="bold", ancla="end")
                 + texto(cx0 + 54, ty + 6, "Tipo", 2.6, peso="bold"))
        for k, (ref, huella, x, y, cara) in enumerate(comps[a:b]):
            yy = ty + 10.5 + k * 4.1
            extra = (", pin 1" if huella.startswith("PinSocket") else
                     " (y = pines)" if huella.startswith("SW_Tactile") else "")
            p.append(texto(cx0, yy, ref, 2.6) + texto(cx0 + 13, yy, NOMBRE.get(ref, ""), 2.6)
                     + texto(cx0 + 38, yy, num(x), 2.6, ancla="end") + texto(cx0 + 50, yy, num(y), 2.6, ancla="end")
                     + texto(cx0 + 54, yy, TIPO[huella] + extra, 2.4, GRIS))
    p.append(regla(15, 200))
    p.append(texto(130, 199, "Si la regla no mide 100 mm, la impresora escaló la hoja: volver a imprimir al 100 %.",
                   2.8))
    p.append(texto(130, 204, "Medidas de cada tipo de componente: hoja 2.", 2.8))
    return hoja_svg("".join(p))


# ---------------------------------------------------------------------------------------------- hoja 2
def celda(x, y, w, h, titulo, sub):
    return (rect(x, y, w, h, "#bbb", ancho=0.25) + texto(x + 3, y + 6, titulo, 3.4, peso="bold")
            + texto(x + 3, y + 10.5, sub, 2.4, GRIS))


def pulsador_6x6(ox, oy):
    """Celda 1: SW_PUSH_6mm a escala 4:1 y 1:1."""
    s, bx, by = 4.0, ox + 16, oy + 22
    T = lambda u, v: (bx + u * s, by + v * s)  # noqa: E731  (origen = pad 1)
    p = [celda(ox, oy, CELDA_W, 85, "Pulsador 6x6 (THT, 4 patas)",
               "SW1–SW4 cruceta, SW9 Start, SW10 Select · 6 unidades · escala 4:1")]
    p.append(rect(*T(0.25, -0.75), 6 * s, 6 * s, "#555", "#eee", 0.3))
    p.append(circulo(*T(3.25, 2.25), 3.5 * s, "#555", "#ccc", 0.25))
    pads = [(0, 0), (6.5, 0), (0, 4.5), (6.5, 4.5)]
    for u, v in pads:
        p.append(circulo(*T(u, v), 2.0 * s, "#b87333", "#e8c39e", 0.25) + circulo(*T(u, v), 1.1 * s, "#222", "white", 0.25))
    p.append(cota(T(0, 0), T(6.5, 0), 6.5, "6.5 entre patas"))
    p.append(cota(T(6.5, 0), T(6.5, 4.5), 6.0, "4.5"))
    p.append(cota(T(0.25, 5.25), T(6.25, 5.25), -5.0, "6.0 cuerpo"))
    p.append(cota(T(0.25, 5.25), T(0.25, -0.75), 9.0, "6.0"))
    p.append(nota(ox + 52, oy + 66, "agujero Ø1.1 · pad Ø2.0", punto=T(6.5, 4.5 + 0.55)))
    p.append(nota(ox + 52, oy + 70, "botón Ø3.5 · alto 5 mm", punto=T(4.2, 3.2)))
    p.append(texto(ox + 3, oy + 78, "Patas de arriba (1-1) = señal; de abajo (2-2) = GND.", 2.3))
    p.append(texto(ox + 3, oy + 82, "Comprobar con multímetro qué patas están unidas.", 2.3))
    # 1:1
    fx, fy = ox + 72, oy + 22
    p.append(texto(fx + 3.25, fy - 3, "1:1", 2.4, AZUL, "middle", "bold"))
    p.append(rect(fx + 0.25, fy - 0.75, 6, 6, AZUL, ancho=0.15))
    for u, v in pads:
        p.append(circulo(fx + u, fy + v, 1.1, AZUL, ancho=0.15))
    return "".join(p)


def pulsador_angulo(ox, oy):
    """Celda 2: PTS645Vx83 en angulo recto a escala 4:1 y 1:1."""
    s, bx, by = 3.5, ox + 32, oy + 46
    T = lambda u, v: (bx + u * s, by + v * s)  # noqa: E731
    p = [celda(ox, oy, CELDA_W, 85, "Pulsador 6x6 en ángulo recto (L, R)",
               "SW11 L, SW12 R · 2 unidades · plano del profesor · escala 3.5:1")]
    p.append(linea(*T(-8.5, -2.59), *T(8.2, -2.59), AZUL, 0.35, "1.5 0.8"))
    p.append(texto(T(-8.5, -2.59)[0], T(-8.5, -2.59)[1] - 1.2, "borde de la placa", 2.2, AZUL))
    p.append(rect(*T(0.5, -8.35), 3.5 * s, 5.76 * s, "#555", "#ccc", 0.3))
    p.append(rect(*T(-1.5, -2.59), 7.5 * s, 6.79 * s, "#555", "#eee", 0.3))
    for u, v, d, pad in [(0, 0, 0.99, 1.9), (4.5, 0, 0.99, 1.9), (-1.35, 2.49, 1.5, 2.3), (5.85, 2.49, 1.5, 2.3)]:
        p.append(circulo(*T(u, v), pad * s, "#b87333", "#e8c39e", 0.25) + circulo(*T(u, v), d * s, "#222", "white", 0.25))
    p.append(cota(T(0.5, -8.35), T(4, -8.35), 2.5, "3.5 botón"))
    p.append(cota(T(4, -2.59), T(4, -8.35), -3.0, "sale (según H)"))
    p.append(cota(T(-1.5, -2.59), T(-1.5, 4.2), -10.0, "6.79 cuerpo"))
    p.append(cota(T(-1.5, 4.2), T(6, 4.2), -3.5, "7.5 cuerpo"))
    p.append(cota(T(0, 0), T(4.5, 0), 3.0, "4.5"))
    p.append(cota(T(-1.35, 2.49), T(5.85, 2.49), -(1.71 * s + 8.5), "7.2 patas del soporte"))
    p.append(cota(T(6.0, -2.59), T(6.0, 0), 5.0, "2.6"))
    p.append(cota(T(6.0, 0), T(6.0, 2.49), 5.0, "2.49"))
    p.append(texto(ox + 3, oy + 78, "Pines Ø0.99 (pad 1.9): señal y GND. Soporte metálico Ø1.5.", 2.3))
    p.append(texto(ox + 3, oy + 82, "El frente del cuerpo queda en el borde; el botón sale 5.8 mm.", 2.3))
    # 1:1
    fx, fy = ox + 79, oy + 40
    p.append(texto(fx + 2.25, fy - 11, "1:1", 2.4, AZUL, "middle", "bold"))
    p.append(rect(fx - 1.5, fy - 2.59, 7.5, 6.79, AZUL, ancho=0.15) + rect(fx + 0.5, fy - 8.35, 3.5, 5.76, AZUL, ancho=0.15))
    for u, v, d in [(0, 0, 0.99), (4.5, 0, 0.99), (-1.35, 2.49, 1.5), (5.85, 2.49, 1.5)]:
        p.append(circulo(fx + u, fy + v, d, AZUL, ancho=0.15))
    return "".join(p)


def switch_mx(ox, oy):
    """Celda 3: Cherry MX a escala 3:1 (origen en el centro del switch) y 1:1."""
    s, cx, cy = 3.0, ox + 38, oy + 43
    T = lambda u, v: (cx + u * s, cy + v * s)  # noqa: E731
    p = [celda(ox, oy, CELDA_W, 85, "Switch mecánico compatible Cherry MX",
               "SW5–SW8 · 4 unidades · escala 3:1 · en la placa van girados 45°")]
    p.append(rect(*T(-7, -7), 14 * s, 14 * s, "#555", "#eee", 0.3))
    p.append(circulo(*T(0, 0), 4.0 * s, "#222", "white", 0.3))
    for u in (-5.08, 5.08):
        p.append(circulo(*T(u, 0), 1.7 * s, "#222", "white", 0.25))
    for u, v in [(2.54, -5.08), (-3.81, -2.54)]:
        p.append(circulo(*T(u, v), 2.4 * s, "#b87333", "#e8c39e", 0.25) + circulo(*T(u, v), 1.5 * s, "#222", "white", 0.25))
    p.append(cota(T(-7, 7), T(7, 7), -3.0, "14.0 base"))
    p.append(cota(T(7, -7), T(7, 7), 9.0, "14.0"))
    p.append(cota(T(-5.08, 0), T(5.08, 0), -5.5, "10.16 entre guías"))
    for u, v in [(2.54, -5.08), (-3.81, -2.54)]:  # proyecciones de las patas hacia arriba y hacia la derecha
        p.append(linea(*T(u, v), *T(u, -7), ROJO, 0.1, "0.6 0.4") + linea(*T(u, v), *T(7, v), ROJO, 0.1, "0.6 0.4"))
    p.append(cota(T(-3.81, -7), T(2.54, -7), 3.0, "6.35"))
    p.append(cota(T(7, -5.08), T(7, -2.54), 3.0, "2.54"))
    p.append(texto(ox + 3, oy + 74, "Tetón central Ø4.0 · guías Ø1.7 · patas metálicas Ø1.5 (pad 2.4).", 2.3))
    p.append(texto(ox + 3, oy + 78, "Entre las 2 patas metálicas: 6.35 en x y 2.54 en y (6.84 en", 2.3))
    p.append(texto(ox + 3, oy + 82, "línea recta). Si el switch real mide eso, la huella sirve.", 2.3))
    # 1:1
    fx, fy = ox + 81, oy + 24
    p.append(texto(fx, fy - 9, "1:1", 2.4, AZUL, "middle", "bold"))
    p.append(rect(fx - 7, fy - 7, 14, 14, AZUL, ancho=0.15) + circulo(fx, fy, 4, AZUL, ancho=0.15))
    for u, v, d in [(-5.08, 0, 1.7), (5.08, 0, 1.7), (2.54, -5.08, 1.5), (-3.81, -2.54, 1.5)]:
        p.append(circulo(fx + u, fy + v, d, AZUL, ancho=0.15))
    return "".join(p)


def sockets_modulo(ox, oy, sep):
    """Celda 4: sockets 1x9 y modulo ESP32-S3 SuperMini a escala 2:1."""
    s, bx, by = 2.0, ox + 26, oy + 24
    T = lambda u, v: (bx + u * s, by + v * s)  # noqa: E731  (origen = pin 1 del socket izquierdo)
    p = [celda(ox, oy, CELDA_W, 85, "Sockets J1, J2 + ESP32-S3 SuperMini",
               "2 sockets hembra 1x9, paso 2.54, por la cara posterior · escala 2:1")]
    mw, mh = 18.0, 23.5
    p.append(rect(*T(sep / 2 - mw / 2, -2.4), mw * s, mh * s, GRIS, ancho=0.25, guiones="1.2 0.8", rx=1))
    p.append(rect(*T(sep / 2 - 4.5, -3.6), 9 * s, 3.4 * s, GRIS, "#f0f0f0", 0.2))
    p.append(texto(*T(sep / 2, -4.6), "USB-C", 2.2, GRIS, "middle"))
    p.append(texto(*T(sep / 2, 10.5), "módulo", 2.2, GRIS, "middle") + texto(*T(sep / 2, 12.3), "≈ 18 x 23.5", 2.2, GRIS, "middle"))
    for u in (0.0, sep):
        p.append(rect(*T(u - 1.27, -1.27), 2.54 * s, 22.86 * s, "#555", "#eee", 0.25))
        for k in range(9):
            p.append(circulo(*T(u, k * 2.54), 1.9 * s, "#b87333", "#e8c39e", 0.2) + circulo(*T(u, k * 2.54), 1.0 * s, "#222", "white", 0.2))
    p.append(cota(T(0, 20.32), T(sep, 20.32), -4.0, f"{num(sep)} entre filas (MEDIR)"))
    p.append(cota(T(-1.27, 0), T(-1.27, 20.32), -3.5, "20.32 = 8 × 2.54 (pin 1 a 9)"))
    p.append(cota(T(sep + 1.27, 21.59), T(sep + 1.27, -1.27), -3.5, "22.86 largo del socket"))
    p.append(cota(T(sep - 1.27, 0), T(sep - 1.27, 2.54), -3.0, "2.54"))
    p.append(texto(*T(0, -1.9), "J2  1", 2.0, ROJO, "middle") + texto(*T(sep, -1.9), "J1  1", 2.0, ROJO, "middle"))
    p.append(texto(ox + 3, oy + 78, "Agujeros Ø1.0 (pad 1.9). Vista desde arriba: J2 izquierda, J1 derecha.", 2.3))
    p.append(texto(ox + 3, oy + 82, "El módulo va por detrás, espejado, con el USB-C hacia arriba.", 2.3))
    return "".join(p)


def placa_m2(ox, oy):
    """Celda 5: contorno y agujeros M2 a escala 1:2."""
    s, bx, by = 0.5, ox + 13, oy + 25
    T = lambda u, v: (bx + u * s, by + v * s)  # noqa: E731
    p = [celda(ox, oy, CELDA_W, 85, "Placa y agujeros de montaje M2",
               "H1–H4 · 4 agujeros sin cobre Ø2.2 para tornillo M2 · escala 1:2")]
    p.append(rect(*T(0, 0), ANCHO * s, ALTO * s, "#222", "#f4f7f4", 0.3, rx=RADIO * s))
    for u, v in [(6, 6), (ANCHO - 6, 6), (6, ALTO - 6), (ANCHO - 6, ALTO - 6)]:
        p.append(circulo(*T(u, v), 2.2 * s * 2, "#222", "white", 0.2))
    p.append(cota(T(0, ALTO), T(ANCHO, ALTO), -5.0, f"{num(ANCHO)}"))
    p.append(cota(T(ANCHO, 0), T(ANCHO, ALTO), 4.0, f"{num(ALTO)}"))
    p.append(cota(T(6, 6), T(ANCHO - 6, 6), 3.5, f"{num(ANCHO - 12)}"))
    p.append(cota(T(6, ALTO - 6), T(6, 6), 3.5, f"{num(ALTO - 12)}"))
    p.append(cota(T(0, ALTO - 6), T(6, ALTO - 6), 2.0, "6", tam=1.9))
    p.append(nota(ox + 52, oy + 66, f"esquinas R{num(RADIO)}", punto=T(ANCHO - 1.8, ALTO - 1.8)))
    p.append(texto(ox + 3, oy + 74, "Placa FR-4 de 1.6 mm, 2 capas.", 2.3))
    p.append(texto(ox + 3, oy + 78, "Agujeros a 6 mm de cada borde (centro).", 2.3))
    p.append(texto(ox + 3, oy + 82, "Los círculos de los agujeros están exagerados al doble.", 2.3))
    return "".join(p)


def tapas(ox, oy):
    """Celda 6: tapas impresas en 3D a escala 1:1."""
    p = [celda(ox, oy, CELDA_W, 85, "Tapas impresas en 3D",
               "Cruceta (1) y A/B/X/Y (4) · escala 1:1: se pueden recortar")]
    cx, cy, a, l = ox + 22, oy + 38, 4.5, 12.0
    cruz = (f"M{cx - a},{cy - l} H{cx + a} V{cy - a} H{cx + l} V{cy + a} H{cx + a} V{cy + l} H{cx - a} "
            f"V{cy + a} H{cx - l} V{cy - a} H{cx - a} Z")
    p.append(f'<path d="{cruz}" fill="#dfe5ec" stroke="#222" stroke-width="0.3"/>')
    for dx, dy in ((0, -8), (0, 8), (-8, 0), (8, 0)):
        p.append(circulo(cx + dx, cy + dy, 0.8, GRIS, GRIS, 0.1))
    p.append(cota((cx - l, cy + l), (cx + l, cy + l), -3.5, "24 largo"))
    p.append(cota((cx + a, cy - l), (cx - a, cy - l), -2.5, "9 brazo"))
    p.append(nota(ox + 3, oy + 63, "Punto gris = botón 6x6 debajo, a 8 mm del centro.", GRIS, 2.2))
    tx, ty = ox + 68, oy + 36
    p.append(circulo(tx, ty, 14, "#222", "#f6d5c8", 0.3))
    p.append(cota((tx - 7, ty + 7.5), (tx + 7, ty + 7.5), -2.8, "Ø14"))
    p.append(texto(tx, ty + 1, "A/B/X/Y", 2.4, "#222", "middle", "bold"))
    p.append(texto(ox + 3, oy + 70, "A/B/X/Y a 12 mm del centro (103, 34): vecinos a 17 mm", 2.3))
    p.append(texto(ox + 3, oy + 74, "(rombo: X arriba, B abajo, Y izquierda, A derecha).", 2.3))
    p.append(texto(ox + 3, oy + 78, "Cruceta: 4 botones a 8 mm del centro (27, 34).", 2.3))
    p.append(texto(ox + 3, oy + 82, "Medidas sugeridas; la carcasa aún no está diseñada.", 2.3))
    return "".join(p)


def hoja_componentes(sep):
    p = [texto(15, 13, f"ANDES PAD {VERSION} — medidas de cada componente (hoja 2 de 2)", 5.5, peso="bold"),
         texto(15, 20, "Cotas en mm (rojo). Cada dibujo dice su escala; los recuadros azules \"1:1\" son del tamaño "
                       "real para apoyar la pieza encima. Datos de las huellas oficiales de KiCad usadas en la placa.",
               2.8)]
    m = (HOJA_W - 3 * CELDA_W - 5.0) / 2
    x = [m, m + CELDA_W + 2.5, m + 2 * (CELDA_W + 2.5)]
    p += [pulsador_6x6(x[0], 24), pulsador_angulo(x[1], 24), switch_mx(x[2], 24),
          sockets_modulo(x[0], 112, sep), placa_m2(x[1], 112), tapas(x[2], 112)]
    p.append(regla(8, 205, 50).replace('font-size="3"', 'font-size="2.4"'))
    p.append(texto(64, 204.5, "regla de 50 mm para comprobar la escala", 2.4, GRIS))
    return hoja_svg("".join(p))


# ---------------------------------------------------------------------------------------------- principal
def main():
    pcb = os.path.join(PROYECTO, PROYECTO + ".kicad_pcb")
    with tempfile.TemporaryDirectory() as tmp:
        svg = os.path.join(tmp, "f.svg")
        subprocess.run([CLI, "pcb", "export", "svg", "--mode-single", "--page-size-mode", "2", "--exclude-drawing-sheet",
                        "--black-and-white", "--layers", "F.Cu,F.SilkS,Edge.Cuts", "-o", svg, pcb],
                       check=True, capture_output=True)
        with open(svg, encoding="utf-8") as f:
            placa = f.read()
    m = re.search(r'width="([\d.]+)mm" height="([\d.]+)mm"', placa)
    w, h = float(m.group(1)), float(m.group(2))
    if abs(w - ANCHO) > 0.1 or abs(h - ALTO) > 0.1:
        sys.exit(f"El SVG mide {w} x {h} mm, esperaba {ANCHO} x {ALTO}")
    interior = placa[placa.index(">", placa.index("<svg")) + 1:placa.rindex("</svg>")]
    comps = leer_componentes(pcb)
    j = {r: x for r, hu, x, y, c in comps if hu.startswith("PinSocket")}
    salida = os.path.join(PROYECTO, "verificacion", "impresion_1a1_carta.pdf" if CARTA else "impresion_1a1.pdf")
    escritor = PdfWriter()
    for svg_hoja in (hoja_placa(interior, comps), hoja_componentes(j["J1"] - j["J2"])):
        for pagina in PdfReader(io.BytesIO(cairosvg.svg2pdf(bytestring=svg_hoja.encode("utf-8")))).pages:
            escritor.add_page(pagina)
    with open(salida, "wb") as f:
        escritor.write(f)
    print(f"Generado {salida} (placa {w:.2f} x {h:.2f} mm, {len(comps)} componentes, 2 hojas {'carta' if CARTA else 'A4'} horizontales)")


if __name__ == "__main__":
    main()
