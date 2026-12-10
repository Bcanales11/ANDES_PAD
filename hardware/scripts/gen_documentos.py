#!/usr/bin/env python3
"""Genera BOM.csv y netlist.csv del proyecto ANDES_PAD a partir del esquematico (fuente de verdad).

Ejecutar desde la carpeta raiz del proyecto, con el Python del sistema y KiCad 10 instalado:
    python scripts/gen_documentos.py

Exporta la netlist con kicad-cli (variable de entorno KICAD_CLI o rutas por defecto) y escribe:
  - BOM.csv: Seccion, Referencia, Cantidad, Valor, Descripcion, Huella, Fabricante, MPN, Proveedor, Link, Precio,
    THT/SMD, Cara, Notas (componentes, lo que no se compra, impresion 3D y hardware mecanico)
  - netlist.csv: Red, Componente, Pin, Funcion
"""
import csv
import os
import shutil
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sexp  # noqa: E402
from gen_esquematico import BOTONES, NOMBRES_PINES, PROYECTO  # noqa: E402

CANDIDATOS = [os.environ.get("KICAD_CLI"), r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe",
              "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli", shutil.which("kicad-cli")]
CLI = next((c for c in CANDIDATOS if c and os.path.exists(c)), None) or sys.exit("No encuentro kicad-cli (KICAD_CLI)")

# Datos de la seccion 4 que no estan en el esquematico. Columnas extra de la v1.4 (pedido del profesor): fabricante,
# numero de parte (MPN), proveedor y link. Los MPN de catalogo son equivalentes de referencia con el mismo patron de
# patas que la huella; hay que confirmarlos en el distribuidor antes de comprar.
GRUPOS = [  # (referencias, descripcion, THT/SMD, cara, fabricante, MPN, proveedor, link, notas)
    (["SW1", "SW2", "SW3", "SW4"], "Cruceta: pulsador tactil 6x6 mm, 4 patas, actuador 5 mm", "THT", "Top",
     "Omron (o generico 6x6x5)", "B3F-1000 (equiv. C&K PTS645SL50-2 LFS)", "Laboratorio DEC / DigiKey / LCSC", "",
     "Bajo una tapa en cruz impresa en 3D. Patas 6.5 x 4.5 mm. Pads 1-1 senal, 2-2 GND. Mismo patron si se elige "
     "actuador de 9.5 o 13 mm"),
    (["SW9", "SW10"], "Start y Select: pulsador tactil 6x6 mm, 4 patas", "THT", "Top",
     "Omron (o generico 6x6x5)", "B3F-1000 (equiv. C&K PTS645SL50-2 LFS)", "Laboratorio DEC / DigiKey / LCSC", "",
     "Pads 1-1 senal, 2-2 GND"),
    (["SW11", "SW12"], "L y R: pulsador tactil 6x6 en angulo recto con soporte metalico, largo H = 9 mm", "THT", "Top",
     "Generico (equiv. C&K)", "6x6 angulo recto H9 (equiv. C&K PTS645VL83-2 LFS)", "AliExpress (link del profesor)",
     "https://es.aliexpress.com/item/1005008727916865.html",
     "H a confirmar por el grupo (estudio ergonomico: H >= 8-9 mm para que asome de la carcasa). Pines 4.5 mm, pad "
     "1.9; soporte a 7.2 mm, taladro 1.5. Pad 1 senal, pad 2 GND"),
    (["SW5", "SW6", "SW7", "SW8"], "A, B, X, Y: switch mecanico compatible Cherry MX de PERFIL NORMAL (3 o 5 patas), girado 45 grados",
     "THT", "Top", "Cherry / Gateron / Outemu / Akko (cualquiera MX de perfil normal)", "Ej. Cherry MX1A-E1NW",
     "Compra (los Redragon prestados no calzan en la huella MX, decision 71)",
     "", "Pad ampliado a 2.4 mm. Tapas redondas de 14 mm impresas en 3D (ver seccion Impresion 3D)"),
    (["J1", "J2"], "Socket hembra 1x9 paso 2.54 mm, alto 8.5 mm, para el ESP32-S3 SuperMini", "THT", "Bottom",
     "Sullins (o generico)", "PPTC091LFBN-RC", "DigiKey / Mouser / tira hembra 1x40 cortada", "",
     "Pad ampliado a 1.9 mm. Va por la cara posterior"),
    (["H1", "H2", "H3", "H4"], "Agujero de montaje M2 sin cobre (NPTH 2.2 mm)", "-", "-", "", "", "", "",
     "No es un componente: ver Hardware mecanico"),
]
EXTRAS = [  # filas que no son simbolos del esquematico: (seccion, referencia, cantidad, valor, descripcion, fabricante,
    #          MPN, proveedor, link, notas)
    ("No se compra", "-", 1, "ESP32-S3 SuperMini", "Modulo ESP32-S3 SuperMini (USB-C, BLE 5), por detras en J1/J2",
     "Generico", "ESP32-S3 SuperMini", "Prestamo del laboratorio DEC", "https://dec.uai.cl/componentes/",
     "Chip y USB-C hacia afuera, USB hacia el borde superior"),
    ("Impresion 3D", "-", 4, "Tapa redonda D14", "Tapa redonda de 14 mm para los MX (A, B, X, Y)", "-", "-",
     "Impresion propia (PLA/PETG)", "", "Diametro maximo 14-15 mm: con el rombo de radio 12 las vecinas quedan a 3 mm"),
    ("Impresion 3D", "-", 1, "Tapa en cruz 24 mm", "Tapa en cruz de 24 mm, brazo de 9 mm, con pivote central",
     "-", "-", "Impresion propia (PLA/PETG)", "", "Antes 26 mm; el estudio ergonomico recomienda 22-24 mm"),
    ("Hardware mecanico", "H1-H4", 4, "Tornillo M2 x 6", "Tornillo M2 x 6 mm a torres de la carcasa", "-", "-",
     "Ferreteria / AliExpress", "", "Agujeros NPTH de 2.2 mm en las esquinas"),
]
COLUMNAS = ["Seccion", "Referencia", "Cantidad", "Valor", "Descripcion", "Huella KiCad", "Fabricante", "MPN",
            "Proveedor", "Codigo/Link proveedor", "Precio unit.", "THT/SMD", "Cara", "Notas"]


def rango(refs):
    return f"{refs[0]}-{refs[-1]}" if len(refs) > 2 else ",".join(refs)


def main():
    carpeta = os.path.join(os.getcwd(), PROYECTO)
    with tempfile.TemporaryDirectory() as tmp:
        netfile = os.path.join(tmp, "netlist.net")
        subprocess.run([CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", netfile,
                        os.path.join(carpeta, PROYECTO + ".kicad_sch")], check=True, capture_output=True)
        with open(netfile, encoding="utf-8") as f:
            net = sexp.loads(f.read())

    comps = {}
    for c in sexp.find_all(sexp.find(net, "components"), "comp"):
        comps[sexp.find(c, "ref")[1]] = (sexp.find(c, "value")[1], sexp.find(c, "footprint")[1])

    with open("BOM.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL)
        w.writerow(COLUMNAS)
        vistos = set()
        for refs, desc, tipo, cara, fab, mpn, prov, link, notas in GRUPOS:
            valores = {comps[r] for r in refs}
            if len(valores) != 1:
                sys.exit(f"{refs}: el esquematico tiene valores o huellas distintos {valores}")
            valor, huella = valores.pop()
            vistos.update(refs)
            if refs[0].startswith("H"):  # los agujeros no se compran: van como tornillos en Hardware mecanico
                continue
            w.writerow(["Componentes", rango(refs), len(refs), valor, desc, huella, fab, mpn, prov, link, "", tipo,
                        cara, notas])
        if vistos != set(comps):
            sys.exit(f"Componentes sin fila en la BOM: {set(comps) - vistos}")
        for sec, ref, cant, valor, desc, fab, mpn, prov, link, notas in EXTRAS:
            w.writerow([sec, ref, cant, valor, desc, "", fab, mpn, prov, link, "", "-", "-", notas])

    funcion = {}
    for boton, ref, sock, pin, gpio, *_ in BOTONES:
        funcion[(ref, "1")] = f"boton {boton} senal"
        funcion[(ref, "2")] = f"boton {boton} GND"
        funcion[(sock, str(pin))] = f"ESP32-S3 {gpio}"
    for sock, nombres in NOMBRES_PINES.items():
        for i, n in enumerate(nombres, start=1):
            funcion.setdefault((sock, str(i)), f"ESP32-S3 {n}")

    filas = []
    for n in sexp.find_all(sexp.find(net, "nets"), "net"):
        nombre = sexp.find(n, "name")[1].lstrip("/")
        for x in sexp.find_all(n, "node"):
            ref, pin = sexp.find(x, "ref")[1], sexp.find(x, "pin")[1]
            filas.append((nombre, ref, pin, funcion.get((ref, pin), "")))
    filas.sort(key=lambda r: (r[0], r[1].rstrip("0123456789"), int(r[1].lstrip("SWJH") or 0), int(r[2])))
    with open("netlist.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["Red", "Componente", "Pin", "Funcion"])
        w.writerows(filas)
    print(f"BOM.csv: {len(comps)} componentes. netlist.csv: {len(filas)} conexiones")


if __name__ == "__main__":
    main()
