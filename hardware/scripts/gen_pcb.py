#!/usr/bin/env python3
"""Construye ANDES_PAD/ANDES_PAD.kicad_pcb completo con el API pcbnew, a partir del esquematico (fuente de verdad) y
de las posiciones fijas de ESPECIFICACION.md seccion 6.

Ejecutar con el Python de KiCad 10, desde la raiz del proyecto (donde esta ESPECIFICACION.md), con KiCad cerrado:
    Windows:  & "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" scripts/gen_pcb.py
    Linux:    python3 scripts/gen_pcb.py

Adaptado de MANDO_SNES/scripts/gen_pcb.py. Pasos: netlist del esquematico (kicad-cli) -> PCB vacio con contorno ->
huellas oficiales en sus posiciones (sockets en B.Cu; pads ampliados donde lo autoriza la especificacion) -> redes ->
ruteo A* solo en F.Cu (rutear.py) -> zona GND en B.Cu rellena -> serigrafia -> guardar. Re-ejecutable: regenera el
PCB desde cero y da el mismo resultado (ruteo determinista).
Las reglas DFM viven en el .kicad_pro, que escribe gen_esquematico.py.
"""
import math
import os
import random
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcbnew  # noqa: E402

import sexp  # noqa: E402
from gen_esquematico import ALTO, ANCHO, BOTONES, PROYECTO, RADIO, pcb_vacio, ruta_kicad  # noqa: E402
import rutear  # noqa: E402
from rutear import ANCHO_PISTA, MIXTO, Router, largo  # noqa: E402

CANDIDATOS = [os.environ.get("KICAD_CLI"), r"C:\Program Files\KiCad\10.0\bin\kicad-cli.exe",
              "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli", shutil.which("kicad-cli")]
KICAD_CLI = next((c for c in CANDIDATOS if c and os.path.exists(c)), None)
HUELLAS = ruta_kicad("footprints", "KICAD_FOOTPRINT_DIR")

# Seccion 6. Botones: origen de la huella (= pad 1). Sockets: pin 1. Agujeros: centro.
POSICIONES = {
    "SW1": (23.75, 23.75), "SW2": (23.75, 39.75), "SW3": (15.75, 31.75), "SW4": (31.75, 31.75),   # cruceta
    "SW5": (113.20, 28.61), "SW6": (101.20, 40.61), "SW7": (101.20, 16.61), "SW8": (89.20, 28.61),  # A B X Y (45 grados)
    "SW9": (68.75, 44.75), "SW10": (54.75, 44.75),                                                 # START SELECT
    "SW11": (11.75, 2.6), "SW12": (113.75, 2.6),                                                   # L R (angulo recto)
    "J1": (72.62, 4.0), "J2": (57.38, 4.0),
    "H1": (6.0, 6.0), "H2": (124.0, 6.0), "H3": (6.0, 58.0), "H4": (124.0, 58.0),
}
# v1.4 (estudio ergonomico del profesor): rombo ABXY de radio 12 mm alrededor de (103, 34) con los MX girados 45 grados,
# para que los vecinos queden enfrentados por una cara y no por la esquina. Centros: A (115, 34), B (103, 46), X (103, 22),
# Y (91, 34). La rotacion es la de KiCad (antihoraria vista desde arriba).
ROTACION = {"SW5": 45, "SW6": 45, "SW7": 45, "SW8": 45}
CENTRO_ESPERADO = {  # seccion 6: centro de cada boton
    "SW1": (27, 26), "SW2": (27, 42), "SW3": (19, 34), "SW4": (35, 34),
    "SW5": (115, 34), "SW6": (103, 46), "SW7": (103, 22), "SW8": (91, 34),
    "SW9": (72, 47), "SW10": (58, 47), "SW11": (14, 2.6), "SW12": (116, 2.6),
}
CENTRO_BOTON = {  # desplazamiento del centro del boton respecto al origen de su huella (seccion 6)
    "Button_Switch_THT:SW_PUSH_6mm": (3.25, 2.25),
    "Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx83-2LFS": (2.25, 0.0),
    "Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB": (-2.54, 5.08),
}
CARA_B = {"J1", "J2"}        # sockets del ESP32-S3 en la cara posterior, pines hacia +Y
PIN1_Y, PINN_Y, PINES_SOCKET = 4.0, 24.32, "9"
PADS_AMPLIADOS = {           # seccion 11: anillo >= 0.40 mm para soldar a mano
    "Connector_PinSocket_2.54mm": 1.9,                                  # oficial 1.7 / taladro 1.0
    "SW_Cherry_MX_1.00u_PCB": 2.4,                                      # oficial 2.2 / taladro 1.5
    "SW_Tactile_SPST_Angled_PTS645Vx83-2LFS": 1.9,                      # oficial 1.75 / taladro 0.99
}
# Patas del soporte metalico de L/R segun el plano del pulsador del profesor (datasheets/pulsador_angulo_recto_plano.jpg):
# 7.2 +/- 0.5 mm entre patas, lamina de 1.0 x 0.4 mm, a 2.5 mm de la fila de pines. La huella oficial las tiene a 7.01 con
# taladro 1.3; se centran a 7.2 sobre el boton (x = 2.25) y se agranda el taladro a 1.5 para absorber la tolerancia.
SOPORTE_ANGULO = {"x": (2.25 - 3.6, 2.25 + 3.6), "y": 2.49, "taladro": 1.5, "pad": 2.3}
MODULO_SILK = (55.6, 74.4, 2.4, 26.3)  # contorno del modulo en B.SilkS: x0, x1, y0, y1 (18 x 23.5 mm con margen)
PIVOTE_CRUCETA = (27.0, 34.0, 3.0)  # seccion 6: zona libre para el pivote de la tapa en cruz (x, y, radio)
INTENTOS_RUTEO = 200
SOLUCIONES_A_COMPARAR = 30

mm = pcbnew.FromMM
V = pcbnew.VECTOR2I_MM


def centro(ref, huella):
    """Centro del boton en la placa: origen de la huella + desplazamiento de la libreria, girado como la huella.
    En KiCad (y hacia abajo) un giro antihorario de a grados lleva (u, v) a (u cos a + v sen a, -u sen a + v cos a)."""
    x, y = POSICIONES[ref]
    u, v = CENTRO_BOTON[huella]
    a = math.radians(ROTACION.get(ref, 0))
    return x + u * math.cos(a) + v * math.sin(a), y - u * math.sin(a) + v * math.cos(a)


def pad_num(fp, numero):
    return [p for p in fp.Pads() if p.GetNumber() == numero]


def main():
    sys.stdout.reconfigure(line_buffering=True)
    if not KICAD_CLI:
        sys.exit("No encuentro kicad-cli. Define KICAD_CLI.")
    raiz = os.getcwd()
    carpeta = os.path.join(raiz, PROYECTO)
    base = os.path.join(carpeta, PROYECTO)
    os.makedirs(os.path.join(carpeta, "verificacion"), exist_ok=True)

    # 1. Netlist del esquematico -------------------------------------------------------------------------------
    netfile = os.path.join(carpeta, "verificacion", "netlist.net")
    subprocess.run([KICAD_CLI, "sch", "export", "netlist", "--format", "kicadsexpr", "-o", netfile,
                    base + ".kicad_sch"], check=True, capture_output=True)
    with open(netfile, encoding="utf-8") as f:
        net = sexp.loads(f.read())
    componentes = []
    for c in sexp.find_all(sexp.find(net, "components"), "comp"):
        lib, nombre = sexp.find(c, "footprint")[1].split(":")
        ts = sexp.find(c, "tstamps")[1]
        props = {sexp.find(p, "name")[1]: sexp.find(p, "value")[1] for p in sexp.find_all(c, "property")
                 if sexp.find(p, "name") and sexp.find(p, "value")}
        desc = props.get("Description") or (sexp.find(c, "description") or ["", ""])[1]
        componentes.append((sexp.find(c, "ref")[1], sexp.find(c, "value")[1], lib, nombre,
                            ts if ts.startswith("/") else "/" + ts, desc))
    redes = {}  # incluye las redes "unconnected-..." de los pines sin uso: la paridad con el esquematico las exige
    for n in sexp.find_all(sexp.find(net, "nets"), "net"):
        nombre = sexp.find(n, "name")[1]
        redes[nombre] = [(sexp.find(x, "ref")[1], sexp.find(x, "pin")[1]) for x in sexp.find_all(n, "node")]
    print(f"Netlist: {len(componentes)} componentes, {len(redes)} redes")

    # 2. PCB vacio con contorno ---------------------------------------------------------------------------------
    with open(base + ".kicad_pcb", "w", encoding="utf-8", newline="\n") as f:
        f.write(sexp.dumps(pcb_vacio()) + "\n")
    board = pcbnew.LoadBoard(base + ".kicad_pcb")

    # 3. Huellas oficiales en sus posiciones --------------------------------------------------------------------
    fps = {}
    for ref, val, lib, nombre, path, desc in componentes:
        fp = pcbnew.FootprintLoad(os.path.join(HUELLAS, lib + ".pretty"), nombre)
        if fp is None:
            sys.exit(f"No existe la huella {lib}:{nombre} en la libreria oficial")
        fp.SetFPIDAsString(f"{lib}:{nombre}")  # enlace a la libreria (paridad y aviso si se modifica la huella)
        fp.SetReference(ref)
        fp.SetValue(val)
        fp.SetField("Description", desc)
        fp.SetPath(pcbnew.KIID_PATH(path))  # enlaza con el simbolo: paridad esquematico-PCB
        board.Add(fp)
        ampliar = PADS_AMPLIADOS.get(lib) or PADS_AMPLIADOS.get(nombre)
        if ampliar:
            for p in fp.Pads():
                if p.GetNumber():  # solo los pads con numero; los anclajes y agujeros quedan como en la libreria
                    p.SetSize(pcbnew.VECTOR2I(mm(ampliar), mm(ampliar)))
        if nombre == "SW_Tactile_SPST_Angled_PTS645Vx83-2LFS":
            soporte = sorted((p for p in fp.Pads() if not p.GetNumber()), key=lambda p: p.GetFPRelativePosition().x)
            for p, x_pata in zip(soporte, SOPORTE_ANGULO["x"]):
                p.SetFPRelativePosition(V(x_pata, SOPORTE_ANGULO["y"]))
                p.SetDrillSize(pcbnew.VECTOR2I(mm(SOPORTE_ANGULO["taladro"]), mm(SOPORTE_ANGULO["taladro"])))
                p.SetSize(pcbnew.VECTOR2I(mm(SOPORTE_ANGULO["pad"]), mm(SOPORTE_ANGULO["pad"])))
        x, y = POSICIONES[ref]
        if ref in CARA_B:
            fp.SetLayerAndFlip(pcbnew.B_Cu)
            if pad_num(fp, PINES_SOCKET)[0].GetPosition().y < pad_num(fp, "1")[0].GetPosition().y:
                fp.SetOrientationDegrees(fp.GetOrientationDegrees() + 180)
        fp.SetPosition(V(x, y))
        if ref in ROTACION:
            fp.SetOrientationDegrees(ROTACION[ref])
        fp.SetLocked(True)
        fps[ref] = fp
    for ref in CARA_B:  # comprobacion: pin 1 en (x, 4.0), pin 9 en (x, 24.32), ambos en B.Cu
        p1, pn = pad_num(fps[ref], "1")[0].GetPosition(), pad_num(fps[ref], PINES_SOCKET)[0].GetPosition()
        got = (pcbnew.ToMM(p1.x), pcbnew.ToMM(p1.y), pcbnew.ToMM(pn.x), pcbnew.ToMM(pn.y))
        esperado = (POSICIONES[ref][0], PIN1_Y, POSICIONES[ref][0], PINN_Y)
        if any(abs(a - b) > 0.01 for a, b in zip(got, esperado)) or fps[ref].GetLayer() != pcbnew.B_Cu:
            sys.exit(f"{ref}: pines en {got}, esperaba {esperado}; capa {fps[ref].GetLayerName()}")
        print(f"{ref}: pin 1 ({got[0]}, {got[1]}) pin 9 ({got[2]}, {got[3]}) en {fps[ref].GetLayerName()}  OK")
    for boton, ref, sock, pin, gpio, huella, *_ in BOTONES:  # comprobacion: centro de cada boton (seccion 6)
        cx, cy = centro(ref, huella)
        ex, ey = CENTRO_ESPERADO[ref]
        if abs(cx - ex) > 0.02 or abs(cy - ey) > 0.02:
            sys.exit(f"{ref}: centro ({cx:.2f}, {cy:.2f}), la especificacion dice ({ex}, {ey})")
        print(f"{ref:4} {boton:6} centro ({cx:.2f}, {cy:.2f})  OK")

    # 4. Redes -------------------------------------------------------------------------------------------------
    netinfo = {}
    for nombre, nodos in redes.items():
        ni = pcbnew.NETINFO_ITEM(board, nombre)
        board.Add(ni)
        netinfo[nombre] = ni
        for ref, pin in nodos:
            for p in pad_num(fps[ref], pin):
                p.SetNet(ni)

    # 5. Ruteo en F.Cu -------------------------------------------------------------------------------------------
    red_id = {n: i for i, n in enumerate(redes)}
    obstaculos, puntos = [], {}
    for ref, fp in fps.items():
        for p in fp.Pads():
            x, y = pcbnew.ToMM(p.GetPosition().x), pcbnew.ToMM(p.GetPosition().y)
            if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                obstaculos.append(("agujero", x, y, pcbnew.ToMM(p.GetDrillSize().x) / 2))
                continue
            radio = pcbnew.ToMM(max(p.GetSize().x, p.GetSize().y)) / 2
            if p.GetShape() != pcbnew.PAD_SHAPE_CIRCLE:
                radio *= 1.4143  # media diagonal de un pad cuadrado
            nombre = p.GetNetname()
            obstaculos.append(("pad", x, y, radio, red_id.get(nombre, MIXTO)))
            if nombre.startswith("/SIG_"):  # solo las senales se rutean en F.Cu; GND va por el plano
                puntos.setdefault(nombre, []).append((x, y))

    router = Router(ANCHO, ALTO, RADIO)
    for o in obstaculos:
        if o[0] == "agujero":
            router.agujero(*o[1:])
        else:
            router.pad(*o[1:])
    px, py, pr = PIVOTE_CRUCETA
    router.agujero(px, py, pr, separacion=0.0)  # zona libre del pivote: ninguna pista pasa por ahi
    router.congelar()

    def intentar(orden):
        router.reiniciar()
        segs = {}
        for red in orden:
            s = router.rutear(red_id[red], puntos[red])
            if s is None:
                return None, red
            segs[red] = s
        return segs, None

    def total_mm(segs):
        return sum(largo(s) for s in segs.values())

    def largo_estimado(red):
        """Arbol de expansion minimo (Prim) de los pads de la red: cota inferior euclidea de su ruteo."""
        pts = list(puntos[red])
        dentro, total = [pts.pop(0)], 0.0
        while pts:
            p = min(pts, key=lambda q: min(math.hypot(q[0] - d[0], q[1] - d[1]) for d in dentro))
            total += min(math.hypot(p[0] - d[0], p[1] - d[1]) for d in dentro)
            dentro.append(p)
            pts.remove(p)
        return total

    orden = sorted(puntos, key=largo_estimado)
    azar = random.Random(1)  # semilla fija: resultado reproducible
    mejor, vistos, completas = None, set(), 0
    for intento in range(INTENTOS_RUTEO):
        vistos.add(tuple(orden))
        segmentos, fallo = intentar(orden)
        if segmentos is None:
            orden.remove(fallo)
            orden.insert(0, fallo)
            if tuple(orden) in vistos:
                azar.shuffle(orden)
            continue
        completas += 1
        exceso = {r: largo(segmentos[r]) - largo_estimado(r) for r in segmentos}
        peor = max(exceso, key=exceso.get)
        print(f"  solucion {completas} (intento {intento + 1}): {total_mm(segmentos):.0f} mm; "
              f"peor red {peor} +{exceso[peor]:.0f} mm")
        if mejor is None or total_mm(segmentos) < total_mm(mejor):
            mejor = segmentos
        if completas >= SOLUCIONES_A_COMPARAR or exceso[peor] < 2.0:
            break
        # rip-up por orden: la red con mas desvio se rutea primero en la siguiente vuelta
        orden.remove(peor)
        orden.insert(0, peor)
        if tuple(orden) in vistos:
            orden = sorted(segmentos, key=lambda r: -exceso[r])
        if tuple(orden) in vistos:
            azar.shuffle(orden)
    if not mejor:
        sys.exit("No se pudo rutear todo en F.Cu. Opciones: mover pulsadores no fijos, reasignar pines, permitir vias.")
    segmentos = mejor
    print(f"Ruteo elegido: {total_mm(segmentos):.0f} mm (cota inferior euclidea "
          f"{sum(largo_estimado(r) for r in puntos):.0f} mm)")

    total = 0.0
    for red, segs in segmentos.items():
        for a, b in segs:
            t = pcbnew.PCB_TRACK(board)
            t.SetStart(V(*a))
            t.SetEnd(V(*b))
            t.SetWidth(mm(ANCHO_PISTA))
            t.SetLayer(pcbnew.F_Cu)
            t.SetNet(netinfo[red])
            board.Add(t)
            total += math.hypot(b[0] - a[0], b[1] - a[1])
    print(f"Pistas: {sum(len(s) for s in segmentos.values())} segmentos, {total:.0f} mm, 0 vias")

    # 6. Zona GND en B.Cu ----------------------------------------------------------------------------------------
    z = pcbnew.ZONE(board)
    z.SetLayer(pcbnew.B_Cu)
    z.SetNet(netinfo["GND"])
    z.SetLocalClearance(mm(0.2))
    z.SetMinThickness(mm(0.2))
    z.SetPadConnection(pcbnew.ZONE_CONNECTION_THERMAL)
    z.SetThermalReliefGap(mm(0.5))
    z.SetThermalReliefSpokeWidth(mm(0.5))
    poly = z.Outline()
    poly.NewOutline()
    for x, y in ((0.3, 0.3), (ANCHO - 0.3, 0.3), (ANCHO - 0.3, ALTO - 0.3), (0.3, ALTO - 0.3)):
        poly.Append(mm(x), mm(y))
    board.Add(z)
    pcbnew.ZONE_FILLER(board).Fill(board.Zones())

    # 7. Serigrafia ----------------------------------------------------------------------------------------------
    def texto(s, x, y, capa, espejo=False):
        t = pcbnew.PCB_TEXT(board)
        t.SetText(s)
        t.SetPosition(V(x, y))
        t.SetLayer(capa)
        t.SetTextSize(pcbnew.VECTOR2I(mm(1.0), mm(1.0)))
        t.SetTextThickness(mm(0.15))
        t.SetMirrored(espejo)
        board.Add(t)

    def linea(a, b, capa):
        sh = pcbnew.PCB_SHAPE(board)
        sh.SetShape(pcbnew.SHAPE_T_SEGMENT)
        sh.SetStart(V(*a))
        sh.SetEnd(V(*b))
        sh.SetLayer(capa)
        sh.SetWidth(mm(0.15))
        board.Add(sh)

    bajo_el_boton = {  # posicion del nombre respecto al centro del boton
        "Button_Switch_THT:SW_PUSH_6mm": (0.0, 4.75),
        "Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx83-2LFS": (0.0, 6.4),
        "Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB": (0.0, 9.0),
    }
    a_un_lado = {"SW1": (-5.6, 0.0),  # UP: a la izquierda, para no quedar sobre la pista de LEFT
                 # MX girados: nombre hacia afuera del rombo, pasada la punta del courtyard (9.3 mm del centro)
                 "SW5": (10.8, 0.0), "SW6": (0.0, 10.8), "SW7": (0.0, -10.8), "SW8": (-10.8, 0.0)}
    for boton, ref, sock, pin, gpio, huella, *_ in BOTONES:
        cx, cy = centro(ref, huella)
        ox, oy = a_un_lado.get(ref, bajo_el_boton[huella])
        texto(boton, cx + ox, cy + oy, pcbnew.F_SilkS)
        if ref in ROTACION:  # la referencia (SWn) va derecha, junto al nombre
            fps[ref].Reference().SetTextAngleDegrees(0)
            fps[ref].Reference().SetPosition(V(cx + ox * 1.0, cy + oy + (1.8 if oy >= 0 else -1.8)))
    for ref in ("SW11", "SW12"):  # la referencia de la huella en angulo cae sobre sus pads: se pone junto a "L"/"R"
        x, y = POSICIONES[ref]
        fps[ref].Reference().SetPosition(V(x + 2.25 + 4.5, y + 6.4))
    texto("ANDES PAD v1.4 - IND474 G2 - 2026", ANCHO / 2, ALTO - 3.5, pcbnew.F_SilkS)
    texto("MODULO POR DETRAS: COMPONENTES AFUERA, USB ARRIBA", ANCHO / 2, ALTO - 6.0, pcbnew.F_SilkS)
    # Orientacion del ESP32-S3 en la cara posterior (v1.4, pedido del profesor): contorno del modulo de 18 x 23.5 mm,
    # flecha hacia el borde del USB-C y aviso de que el chip y el USB-C van hacia afuera.
    x0, x1, y0, y1 = MODULO_SILK
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        linea(a, b, pcbnew.B_SilkS)
    for a, b in (((65.0, 4.0), (65.0, 8.5)), ((65.0, 4.0), (63.8, 5.4)), ((65.0, 4.0), (66.2, 5.4))):
        linea(a, b, pcbnew.B_SilkS)
    for i, renglon in enumerate(("CHIP Y USB-C", "HACIA AFUERA")):
        texto(renglon, ANCHO / 2, 12.0 + i * 2.0, pcbnew.B_SilkS, espejo=True)
    texto("USB", ANCHO / 2, 1.2, pcbnew.B_SilkS, espejo=True)
    for ref in CARA_B:
        x, y = POSICIONES[ref]
        texto("1", x + (2.6 if ref == "J1" else -2.6), y, pcbnew.B_SilkS, espejo=True)
    texto("ESP32-S3 SuperMini", ANCHO / 2, 27.5, pcbnew.B_SilkS, espejo=True)

    # 8. Guardar -------------------------------------------------------------------------------------------------
    pcbnew.SaveBoard(base + ".kicad_pcb", board)
    print(f"Guardado {base}.kicad_pcb")


if __name__ == "__main__":
    main()
