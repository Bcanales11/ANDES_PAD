#!/usr/bin/env python3
"""Genera ANDES_PAD/verificacion/plantilla_tamano_real.pdf: una plantilla del control a tamano real (A4 horizontal)
para imprimir, recortar, pegar en carton y probar con las manos si es comodo.

Pagina 1: silueta de la placa con lo que toca el usuario (tapa en cruz de la cruceta, tapas redondas de A/B/X/Y,
Select y Start), el modulo ESP32-S3 por detras, los agujeros M2 y un contorno sugerido de carcasa. Regla de 100 mm.
Pagina 2: la prueba de impresion 1:1 de cobre (verificacion/impresion_1a1.pdf, de scripts/gen_impresion.py).

Las posiciones salen de ESPECIFICACION.md seccion 6 (centros de los botones). Ejecutar desde la raiz del proyecto:
    pip install cairosvg pypdf
    python scripts/gen_plantilla.py
"""
import io
import os

import cairosvg
from pypdf import PdfReader, PdfWriter

ANCHO, ALTO, RADIO = 130.0, 64.0, 6.0          # placa (seccion 6)
CARCASA = 6.0                                    # margen sugerido de la carcasa alrededor de la placa (no definido aun)
CRUCETA = (27.0, 34.0)                           # centro de la cruceta; botones a 8 mm
BRAZO, LARGO = 9.0, 24.0                         # tapa en cruz: ancho de cada brazo y largo total
ABXY = {"X": (103.0, 22.0), "Y": (91.0, 34.0), "A": (115.0, 34.0), "B": (103.0, 46.0)}  # v1.4: radio 12, MX a 45 grados
TAPA_ABXY = 14.0                                 # diametro de las tapas redondas (seccion 4)
CENTRO = {"SELECT": (58.0, 47.0), "START": (72.0, 47.0)}
GATILLOS = {"L": 14.0, "R": 116.0}                # L y R en angulo recto: centro en x, cuerpo de y = 0 a 6.8, actuador hasta -5.8
AGUJEROS = [(6.0, 6.0), (124.0, 6.0), (6.0, 58.0), (124.0, 58.0)]
MODULO = (56.0, 2.4, 18.0, 23.5)                 # ESP32-S3 por detras: x, y, ancho, alto (USB hacia arriba)
HOJA_W, HOJA_H = 297.0, 210.0
OX, OY = (HOJA_W - ANCHO) / 2, 58.0              # posicion de la placa en la hoja
FUENTE = 'font-family="Helvetica, Arial, sans-serif"'


def texto(x, y, t, tam=3.2, peso="normal", ancla="start", color="#222"):
    return (f'<text x="{x}" y="{y}" {FUENTE} font-size="{tam}" font-weight="{peso}" text-anchor="{ancla}" '
            f'fill="{color}">{t}</text>')


def rect_redondeado(x, y, w, h, r, estilo):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" ry="{r}" {estilo}/>'


def pagina_plantilla():
    p = []
    p.append(f'<rect width="{HOJA_W}" height="{HOJA_H}" fill="white"/>')
    p.append(texto(18, 16, "ANDES PAD v1.4 — plantilla a tamaño real", 6.5, "bold"))
    p.append(texto(18, 24, "1. Imprimir al 100 % (\"tamaño real\", sin ajustar a la página) y medir la regla: debe dar 100 mm.", 3.4))
    p.append(texto(18, 29.5, "2. Pegar en cartón o cartulina gruesa y recortar por la línea continua (placa) o la punteada (carcasa).", 3.4))
    p.append(texto(18, 35, "3. Tomarla con las dos manos: los pulgares deben llegar cómodos a la cruceta y a A/B/X/Y sin estirarse,", 3.4))
    p.append(texto(18, 40.5, "    y alcanzar Select/Start y L/R con los índices. Anotar qué cambiarían (distancias, tamaño, forma) para la Fase 3.", 3.4))

    g = [f'<g transform="translate({OX} {OY})">']
    # carcasa sugerida (punteada) y placa (continua, linea de corte)
    g.append(rect_redondeado(-CARCASA, -CARCASA, ANCHO + 2 * CARCASA, ALTO + 2 * CARCASA, RADIO + CARCASA,
                             'fill="none" stroke="#888" stroke-width="0.35" stroke-dasharray="2 1.5"'))
    g.append(rect_redondeado(0, 0, ANCHO, ALTO, RADIO, 'fill="#f4f7f4" stroke="black" stroke-width="0.5"'))
    # modulo por detras
    mx, my, mw, mh = MODULO
    g.append(f'<rect x="{mx}" y="{my}" width="{mw}" height="{mh}" fill="none" stroke="#b0b0b0" '
             f'stroke-width="0.3" stroke-dasharray="1 1"/>')
    g.append(texto(mx + mw / 2, my + mh / 2 - 1, "ESP32-S3", 2.6, ancla="middle", color="#999"))
    g.append(texto(mx + mw / 2, my + mh / 2 + 2.6, "(por detrás)", 2.2, ancla="middle", color="#999"))
    g.append(texto(mx + mw / 2, -1.2, "USB-C ↑", 2.6, ancla="middle", color="#666"))
    # agujeros M2
    for x, y in AGUJEROS:
        g.append(f'<circle cx="{x}" cy="{y}" r="1.1" fill="white" stroke="#555" stroke-width="0.25"/>')
    # cruceta: tapa en cruz + los 4 pulsadores debajo
    cx, cy = CRUCETA
    a, l = BRAZO / 2, LARGO / 2
    cruz = (f"M{cx - a},{cy - l} H{cx + a} V{cy - a} H{cx + l} V{cy + a} H{cx + a} V{cy + l} H{cx - a} "
            f"V{cy + a} H{cx - l} V{cy - a} H{cx - a} Z")
    g.append(f'<path d="{cruz}" fill="#3d4b5c" stroke="black" stroke-width="0.4"/>')
    for dx, dy in ((0, -8), (0, 8), (-8, 0), (8, 0)):
        g.append(f'<rect x="{cx + dx - 3}" y="{cy + dy - 3}" width="6" height="6" fill="none" stroke="#9fb0c4" '
                 f'stroke-width="0.25"/>')
    g.append(f'<circle cx="{cx}" cy="{cy}" r="1.2" fill="#9fb0c4"/>')
    g.append(texto(cx, cy + l + 4.5, "Cruceta (tapa en cruz 24 mm)", 2.6, ancla="middle"))
    # L y R: pulsadores en angulo recto en el borde superior; el actuador sale por arriba de la placa
    for nombre, x in GATILLOS.items():
        g.append(f'<rect x="{x - 3.75}" y="0" width="7.5" height="6.8" fill="#ddd" stroke="black" stroke-width="0.3"/>')
        g.append(f'<rect x="{x - 1.75}" y="-5.8" width="3.5" height="5.8" fill="#555" stroke="black" stroke-width="0.3"/>')
        g.append(texto(x, 10.5, nombre, 2.8, "bold", "middle"))
    g.append(texto(65, -7.5, "L y R salen por el borde superior (gatillos)", 2.4, ancla="middle", color="#666"))
    # ABXY: tapas redondas de 14 mm sobre switches MX
    for letra, (x, y) in ABXY.items():
        g.append(f'<rect x="{x - 7.8}" y="{y - 7.8}" width="15.6" height="15.6" fill="none" stroke="#c9b9a0" '
                 f'stroke-width="0.25" transform="rotate(45 {x} {y})"/>')
        g.append(f'<circle cx="{x}" cy="{y}" r="{TAPA_ABXY / 2}" fill="#e8643a" stroke="black" stroke-width="0.4"/>')
        g.append(texto(x, y + 2.2, letra, 6, "bold", "middle", "white"))
    g.append(texto(103, 62.2, "A/B/X/Y: tapas Ø14 mm", 2.6, ancla="middle"))
    # Select y Start
    for nombre, (x, y) in CENTRO.items():
        g.append(f'<rect x="{x - 3}" y="{y - 3}" width="6" height="6" rx="0.6" fill="#ddd" stroke="black" '
                 f'stroke-width="0.3"/>')
        g.append(f'<circle cx="{x}" cy="{y}" r="1.75" fill="#555"/>')
        g.append(texto(x, y + 6.5, nombre, 2.8, ancla="middle"))
    g.append(texto(ANCHO / 2, ALTO - 3, "ANDES PAD v1.4", 2.6, ancla="middle", color="#666"))
    # cotas
    g.append(f'<line x1="0" y1="{ALTO + 11}" x2="{ANCHO}" y2="{ALTO + 11}" stroke="#444" stroke-width="0.25"/>')
    for x in (0, ANCHO):
        g.append(f'<line x1="{x}" y1="{ALTO + 9}" x2="{x}" y2="{ALTO + 13}" stroke="#444" stroke-width="0.25"/>')
    g.append(texto(ANCHO / 2, ALTO + 10, f"placa {ANCHO:.0f} mm", 2.8, ancla="middle", color="#444"))
    g.append(f'<line x1="{ANCHO + 11}" y1="0" x2="{ANCHO + 11}" y2="{ALTO}" stroke="#444" stroke-width="0.25"/>')
    for y in (0, ALTO):
        g.append(f'<line x1="{ANCHO + 9}" y1="{y}" x2="{ANCHO + 13}" y2="{y}" stroke="#444" stroke-width="0.25"/>')
    g.append(f'<text x="{ANCHO + 15}" y="{ALTO / 2}" {FUENTE} font-size="2.8" fill="#444" '
             f'transform="rotate(90 {ANCHO + 15} {ALTO / 2})" text-anchor="middle">{ALTO:.0f} mm</text>')
    g.append("</g>")
    p += g

    # regla de 100 mm y leyenda
    ry = 196
    p.append(f'<line x1="18" y1="{ry}" x2="118" y2="{ry}" stroke="black" stroke-width="0.35"/>')
    for i in range(11):
        p.append(f'<line x1="{18 + i * 10}" y1="{ry}" x2="{18 + i * 10}" y2="{ry - (4 if i % 5 == 0 else 2.5)}" '
                 f'stroke="black" stroke-width="0.25"/>')
    p.append(texto(18, ry + 5, "0", 3))
    p.append(texto(118, ry + 5, "100 mm", 3, ancla="end"))
    p.append(texto(140, ry - 5, "Línea continua: borde de la PCB (130 x 64 mm).", 3))
    p.append(texto(140, ry, f"Línea punteada: carcasa sugerida (+{CARCASA:.0f} mm), aún no diseñada.", 3))
    p.append(texto(140, ry + 5, "Cuadros claros: cuerpo de cada pulsador o switch bajo su tapa.", 3))

    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{HOJA_W}mm" height="{HOJA_H}mm" '
           f'viewBox="0 0 {HOJA_W} {HOJA_H}">' + "".join(p) + "</svg>")
    return cairosvg.svg2pdf(bytestring=svg.encode("utf-8"))


def main():
    salida = os.path.join("ANDES_PAD", "verificacion", "plantilla_tamano_real.pdf")
    cobre = os.path.join("ANDES_PAD", "verificacion", "impresion_1a1.pdf")
    w = PdfWriter()
    for page in PdfReader(io.BytesIO(pagina_plantilla())).pages:
        w.add_page(page)
    if os.path.exists(cobre):
        for page in PdfReader(cobre).pages:
            w.add_page(page)
    with open(salida, "wb") as f:
        w.write(f)
    print(f"Generado {salida} ({len(w.pages)} paginas)")


if __name__ == "__main__":
    main()
