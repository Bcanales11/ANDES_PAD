#!/usr/bin/env python3
"""Lee fabricacion/ANDES_PAD_gerbers.zip con un programa distinto de KiCad (gerbonara) y comprueba lo mismo que hay
que mirar en el visor de JLCPCB: que estan las 7 capas, el contorno mide 130 x 64 mm y los taladros son los esperados.

Ejecutar desde la raiz del proyecto (pip install gerbonara):
    python scripts/revisar_gerbers.py
No reemplaza mirar el zip en el visor de JLCPCB antes de pagar.
"""
import sys
import tempfile
import warnings
import zipfile

from gerbonara import LayerStack
from gerbonara.utils import MM

ZIP = "fabricacion/ANDES_PAD_gerbers.zip"
CAPAS = {"top copper", "bottom copper", "top mask", "bottom mask", "top silk", "bottom silk", "mechanical outline"}
TALADROS = {"PTH": 58, "NPTH": 16}  # 24 (6x6) + 8 (L/R: 4 pines + 4 soporte) + 18 (sockets) + 8 (MX) metalizados; 8 + 4 (MX) + 4 (M2) sin cobre

warnings.simplefilter("ignore")
with tempfile.TemporaryDirectory() as tmp:
    zipfile.ZipFile(ZIP).extractall(tmp)
    pila = LayerStack.open(tmp)
    capas = {f"{a} {b}" for a, b in pila.graphic_layers}
    (x0, y0), (x1, y1) = pila.board_bounds(unit=MM)
    taladros = {("NPTH" if "NPTH" in str(d) else "PTH"): sum(1 for _ in d.drills()) for d in pila.drill_layers}

errores = []
print("Capas:", ", ".join(sorted(capas)))
if CAPAS - capas:
    errores.append(f"faltan capas: {CAPAS - capas}")
print(f"Contorno: {x1 - x0:.2f} x {y1 - y0:.2f} mm (incluye el ancho de la linea de 0.05 mm)")
if abs((x1 - x0) - 130.05) > 0.1 or abs((y1 - y0) - 64.05) > 0.1:
    errores.append("el contorno no mide 130 x 64 mm")
print("Taladros:", taladros)
if taladros != TALADROS:
    errores.append(f"taladros {taladros}, esperaba {TALADROS}")
print("RESULTADO:", "CON ERRORES " + "; ".join(errores) if errores else "OK")
sys.exit(1 if errores else 0)
