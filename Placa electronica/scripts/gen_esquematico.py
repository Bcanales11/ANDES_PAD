#!/usr/bin/env python3
"""Genera el proyecto KiCad ANDES_PAD: esquematico, .kicad_pro con las reglas DFM y un .kicad_pcb con solo el contorno.

Ejecutar desde la carpeta raiz del proyecto (donde esta ESPECIFICACION.md), con el Python del sistema:
    python scripts/gen_esquematico.py

Adaptado de MANDO_SNES/scripts/gen_esquematico.py (proyecto de referencia del curso). Las tablas de abajo copian las
secciones 2, 4, 5, 6 y 7 de ESPECIFICACION.md. Los simbolos se copian integros de las librerias oficiales de KiCad 10
(no se inventa geometria) y la posicion de cada pin se lee del propio simbolo. Los UUID son deterministas (uuid5 a
partir del nombre del proyecto): re-ejecutar el script regenera exactamente el mismo esquematico y el PCB conserva la
paridad.

Rutas de KiCad: variable de entorno KICAD_SYMBOL_DIR, o la instalacion por defecto de Windows, macOS o Linux.

v1.4 (correccion del profesor): J1 y J2 usan dos simbolos propios con el nombre real de cada pin del ESP32-S3
SuperMini (libreria de proyecto ANDES_PAD.kicad_sym, que tambien escribe este script con su sym-lib-table), GND es el
simbolo power:GND con un PWR_FLAG, la hoja es A4 y los botones van agrupados por bloque. Las referencias, los numeros
de pin y las huellas no cambian, asi que el PCB no cambia por esto.
"""
import json
import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sexp import Str, dumps, find, find_all, loads  # noqa: E402

PROYECTO = "ANDES_PAD"
NS = uuid.uuid5(uuid.NAMESPACE_URL, "https://uai.cl/ind474/" + PROYECTO)


def ruta_kicad(sub, variable):
    """Carpeta compartida de KiCad 10 (symbols o footprints) segun el sistema operativo."""
    candidatos = [
        os.environ.get(variable),
        os.path.join(r"C:\Program Files\KiCad\10.0\share\kicad", sub),
        os.path.join("/Applications/KiCad/KiCad.app/Contents/SharedSupport", sub),
        os.path.join("/usr/share/kicad", sub),
    ]
    for c in candidatos:
        if c and os.path.isdir(c):
            return c
    sys.exit(f"No encuentro la carpeta '{sub}' de KiCad. Define la variable de entorno {variable}.")


def uid(clave):
    return Str(str(uuid.uuid5(NS, clave)))


ROOT = uid("root")

# ---- Tablas de la especificacion -------------------------------------------------------------------------------
HUELLA_6X6 = "Button_Switch_THT:SW_PUSH_6mm"
HUELLA_ANG = "Button_Switch_THT:SW_Tactile_SPST_Angled_PTS645Vx83-2LFS"
HUELLA_MX = "Button_Switch_Keyboard:SW_Cherry_MX_1.00u_PCB"
HUELLA_J = "Connector_PinSocket_2.54mm:PinSocket_1x09_P2.54mm_Vertical"
HUELLA_H = "MountingHole:MountingHole_2.2mm_M2"

# Seccion 4 y 5: (boton, referencia, socket, pin del socket, pin del ESP32-S3, huella, valor, descripcion corta)
BOTONES = [
    ("UP", "SW1", "J2", 5, "GPIO12", HUELLA_6X6, "TACT-6x6-THT", "cruceta"),
    ("DOWN", "SW2", "J2", 8, "GPIO9", HUELLA_6X6, "TACT-6x6-THT", "cruceta"),
    ("LEFT", "SW3", "J2", 7, "GPIO10", HUELLA_6X6, "TACT-6x6-THT", "cruceta"),
    ("RIGHT", "SW4", "J2", 6, "GPIO11", HUELLA_6X6, "TACT-6x6-THT", "cruceta"),
    ("A", "SW5", "J1", 7, "GPIO5", HUELLA_MX, "SWITCH-MX", "switch mecanico"),
    ("B", "SW6", "J1", 8, "GPIO6", HUELLA_MX, "SWITCH-MX", "switch mecanico"),
    ("X", "SW7", "J1", 4, "GPIO2", HUELLA_MX, "SWITCH-MX", "switch mecanico"),
    ("Y", "SW8", "J1", 6, "GPIO4", HUELLA_MX, "SWITCH-MX", "switch mecanico"),
    ("START", "SW9", "J1", 9, "GPIO7", HUELLA_6X6, "TACT-6x6-THT", "pulsador"),
    ("SELECT", "SW10", "J2", 9, "GPIO8", HUELLA_6X6, "TACT-6x6-THT", "pulsador"),
    ("L", "SW11", "J2", 4, "GPIO13", HUELLA_ANG, "TACT-6x6-ANGULO", "gatillo en angulo recto"),
    ("R", "SW12", "J1", 3, "GPIO1", HUELLA_ANG, "TACT-6x6-ANGULO", "gatillo en angulo recto"),
]
GND_PINS = {"J1": [], "J2": [2]}
NOMBRES_PINES = {  # seccion 2: de pin 1 (junto al USB) a pin 9
    "J1": "TX/GPIO43 RX/GPIO44 GPIO1 GPIO2 GPIO3 GPIO4 GPIO5 GPIO6 GPIO7".split(),
    "J2": "5V GND 3V3 GPIO13 GPIO12 GPIO11 GPIO10 GPIO9 GPIO8".split(),
}
ANCHO, ALTO, RADIO = 130.0, 64.0, 6.0  # contorno, seccion 6

REGLAS_DFM = {  # seccion 7 -> board.design_settings.rules del .kicad_pro
    "min_clearance": 0.2, "min_track_width": 0.2, "min_via_diameter": 0.6, "min_via_annular_width": 0.15,
    "min_through_hole_diameter": 0.3, "min_copper_edge_clearance": 0.3, "min_hole_to_hole": 0.25,
    "min_hole_clearance": 0.25, "min_text_height": 1.0, "min_text_thickness": 0.15,
    "min_microvia_diameter": 0.2, "min_microvia_drill": 0.1, "min_connection": 0.0, "min_resolved_spokes": 2,
    "min_silk_clearance": 0.0, "max_error": 0.005, "solder_mask_to_copper_clearance": 0.0,
    "use_height_for_length_calcs": True, "min_groove_width": 0.0,
}
NET_CLASS = {
    "name": "Default", "clearance": 0.2, "track_width": 0.4, "via_diameter": 0.6, "via_drill": 0.3,
    "bus_width": 12, "wire_width": 6, "diff_pair_gap": 0.25, "diff_pair_via_gap": 0.25, "diff_pair_width": 0.2,
    "line_style": 0, "microvia_diameter": 0.3, "microvia_drill": 0.1, "priority": 2147483647,
    "pcb_color": "rgba(0, 0, 0, 0.000)", "schematic_color": "rgba(0, 0, 0, 0.000)", "tuning_profile": "",
}


def r2(v):
    return round(v, 2)


# ---- Simbolos oficiales y propios ------------------------------------------------------------------------------
_SIMBOLOS = {}
FILAS = {  # simbolo propio de cada fila del modulo: (socket, descripcion)
    "SuperMini_Fila_TX": ("J1", "ESP32-S3 SuperMini, fila TX...GPIO7 (9 pines, paso 2.54). Pines passive: el modulo "
                                "se enchufa en un socket hembra 1x9"),
    "SuperMini_Fila_5V": ("J2", "ESP32-S3 SuperMini, fila 5V...GPIO8 (9 pines, paso 2.54). Pines passive: el modulo "
                                "se enchufa en un socket hembra 1x9"),
}


def _fuente():
    return ["effects", ["font", ["size", 1.27, 1.27]]]


def simbolo_fila(nombre):
    """Simbolo propio de una fila del modulo: cuerpo a la izquierda, 9 pines saliendo a la derecha (pin 1 arriba),
    con el nombre real de cada pin. Geometria simple de rectangulo + pines, en la rejilla de 2.54 mm."""
    sock, desc = FILAS[nombre]
    pines = []
    for i, n in enumerate(NOMBRES_PINES[sock]):
        pines.append(["pin", "passive", "line", ["at", 17.78, r2(10.16 - 2.54 * i), 180], ["length", 2.54],
                      ["name", Str(n), _fuente()], ["number", Str(str(i + 1)), _fuente()]])

    def propiedad(k, v, x, y, oculta=False):
        e = _fuente() + ([["hide", "yes"]] if oculta else [])
        return ["property", Str(k), Str(v), ["at", x, y, 0], e]

    return ["symbol", Str(nombre), ["pin_names", ["offset", 1.016]], ["exclude_from_sim", "no"], ["in_bom", "yes"],
            ["on_board", "yes"],
            propiedad("Reference", "J", 7.62, 12.7), propiedad("Value", nombre, 7.62, -12.7),
            propiedad("Footprint", HUELLA_J, 0, 0, True), propiedad("Datasheet", "", 0, 0, True),
            propiedad("Description", desc, 0, 0, True),
            ["symbol", Str(nombre + "_0_1"),
             ["rectangle", ["start", 0, 11.43], ["end", 15.24, -11.43], ["stroke", ["width", 0.254], ["type", "default"]],
              ["fill", ["type", "background"]]]],
            ["symbol", Str(nombre + "_1_1"), *pines],
            ["embedded_fonts", "no"]]


def libreria_propia():
    return ["kicad_symbol_lib", ["version", 20251024], ["generator", Str("kicad_symbol_editor")],
            ["generator_version", Str("10.0")], *[simbolo_fila(n) for n in FILAS]]


def simbolo_oficial(lib, nombre):
    if lib == PROYECTO and (lib, nombre) not in _SIMBOLOS:
        copia = list(simbolo_fila(nombre))
        copia[1] = Str(f"{lib}:{nombre}")
        _SIMBOLOS[(lib, nombre)] = copia
    if (lib, nombre) not in _SIMBOLOS:
        with open(os.path.join(ruta_kicad("symbols", "KICAD_SYMBOL_DIR"), lib + ".kicad_sym"), encoding="utf-8") as f:
            arbol = loads(f.read())
        for s in find_all(arbol, "symbol"):
            if s[1] == nombre:
                if find(s, "extends"):
                    sys.exit(f"{lib}:{nombre} deriva de otro simbolo; hay que copiar tambien el padre.")
                copia = list(s)
                copia[1] = Str(f"{lib}:{nombre}")
                _SIMBOLOS[(lib, nombre)] = copia
                break
        else:
            sys.exit(f"No encuentro el simbolo {nombre} en {lib}.kicad_sym")
    return _SIMBOLOS[(lib, nombre)]


def pines_del_simbolo(lib_id):
    """{numero de pin: (dx, dy)} en coordenadas de esquematico (Y hacia abajo), leidos del simbolo oficial."""
    lib, nombre = lib_id.split(":")
    out = {}

    def recorrer(nodo):
        for hijo in nodo:
            if isinstance(hijo, list):
                if hijo and hijo[0] == "pin":
                    at, num = find(hijo, "at"), find(hijo, "number")
                    out[str(num[1])] = (float(at[1]), -float(at[2]))
                else:
                    recorrer(hijo)

    recorrer(simbolo_oficial(lib, nombre))
    return out


# ---- Constructores de elementos del esquematico ---------------------------------------------------------------
def efectos(justify=None, hide=False):
    e = ["effects", ["font", ["size", 1.27, 1.27]]]
    if justify:
        e.append(["justify", justify])
    if hide:
        e.append(["hide", "yes"])
    return e


def prop(nombre, valor, x, y, hide=False):
    return ["property", Str(nombre), Str(valor), ["at", x, y, 0], efectos(hide=hide)]


def instancia(lib_id, ref, valor, huella, x, y, pines, descripcion, alto=7.62, in_bom=True, ref_oculta=False,
              dx_texto=0.0):
    s = ["symbol", ["lib_id", Str(lib_id)], ["at", x, y, 0], ["unit", 1], ["exclude_from_sim", "no"],
         ["in_bom", "yes" if in_bom else "no"], ["on_board", "yes"], ["dnp", "no"], ["uuid", uid("sym/" + ref)],
         prop("Reference", ref, r2(x + dx_texto), r2(y - alto), ref_oculta),
         prop("Value", valor, r2(x + dx_texto), r2(y + alto)),
         prop("Footprint", huella, x, y, True), prop("Datasheet", "", x, y, True),
         prop("Description", descripcion, x, y, True)]
    for p in pines:
        s.append(["pin", Str(str(p)), ["uuid", uid(f"pin/{ref}/{p}")]])
    s.append(["instances", ["project", Str(PROYECTO),
                            ["path", Str("/" + ROOT), ["reference", Str(ref)], ["unit", 1]]]])
    return s


def wire(x1, y1, x2, y2, k):
    return ["wire", ["pts", ["xy", x1, y1], ["xy", x2, y2]], ["stroke", ["width", 0], ["type", "default"]],
            ["uuid", uid("wire/" + k)]]


def label(texto, x, y, k, justify):
    return ["label", Str(texto), ["at", x, y, 0], ["fields_autoplaced", "yes"], efectos(justify),
            ["uuid", uid("label/" + k)]]


def glabel(texto, x, y, k, angulo):
    # angulo 180 = la bandera apunta a la izquierda del anclaje; 0 = a la derecha
    return ["global_label", Str(texto), ["shape", "passive"], ["at", x, y, angulo], ["fields_autoplaced", "yes"],
            efectos("right" if angulo == 180 else "left"), ["uuid", uid("glabel/" + k)]]


def no_connect(x, y, k):
    return ["no_connect", ["at", x, y], ["uuid", uid("nc/" + k)]]


def texto(t, x, y, k):
    return ["text", Str(t), ["exclude_from_sim", "no"], ["at", x, y, 0], efectos("left"), ["uuid", uid("text/" + k)]]


# ---- Esquematico -----------------------------------------------------------------------------------------------
def esquematico():
    items = []
    senal_por_socket = {(b[2], b[3]): f"SIG_{b[0]}" for b in BOTONES}
    pines_sw = pines_del_simbolo("Switch:SW_Push")
    n_pwr = [0]

    def gnd(x, y, k):
        """Simbolo power:GND con su punto de conexion en (x, y); el triangulo cuelga hacia abajo."""
        n_pwr[0] += 1
        ref = f"#PWR{n_pwr[0]:02d}"
        return instancia("power:GND", ref, "GND", "", x, y, (1,), "Tierra comun (plano GND en B.Cu)",
                         alto=3.81, ref_oculta=True)

    # Modulo: dos simbolos propios, uno por fila, con los pines saliendo a la derecha
    for nombre, (sx, sy) in (("SuperMini_Fila_TX", (20.32, 53.34)), ("SuperMini_Fila_5V", (20.32, 109.22))):
        ref = FILAS[nombre][0]
        lib_id = f"{PROYECTO}:{nombre}"
        items.append(instancia(lib_id, ref, "PinSocket_1x09_P2.54mm", HUELLA_J, sx, sy, range(1, 10),
                               FILAS[nombre][1] + f" ({ref})", alto=13.97, dx_texto=7.62))
        pines = pines_del_simbolo(lib_id)
        for pin in range(1, 10):
            dx, dy = pines[str(pin)]
            px, py = r2(sx + dx), r2(sy + dy)
            k = f"{ref}/{pin}"
            if pin in GND_PINS[ref]:
                items += [wire(px, py, r2(px + 30.48), py, k), gnd(r2(px + 30.48), py, k),
                          instancia("power:PWR_FLAG", "#FLG01", "PWR_FLAG", "", r2(px + 30.48), py, (1,),
                                    "El modulo entrega GND por este pin", alto=-3.81, ref_oculta=True)]
            elif (ref, pin) in senal_por_socket:
                items += [wire(px, py, r2(px + 7.62), py, k),
                          label(senal_por_socket[(ref, pin)], r2(px + 7.62), py, k, "left")]
            else:
                items.append(no_connect(px, py, k))
    items.append(texto("ESP32-S3 SuperMini (por detras, chip y USB-C hacia afuera).\n"
                       "J1 = fila TX...7: visto desde arriba de la placa queda a la DERECHA.\n"
                       "J2 = fila 5V...8: queda a la IZQUIERDA. Pin 1 de ambas junto al USB.",
                       12.7, 132.08, "modulo"))

    # Botones agrupados: pin 1 = senal (etiqueta), pin 2 = GND (simbolo)
    bloques = {"cruceta": ("CRUCETA (4 pulsadores 6x6 bajo una tapa en cruz)", 76.2, 33.02),
               "abxy": ("A / B / X / Y (switches mecanicos MX)", 190.5, 33.02),
               "centro": ("SELECT / START (pulsadores 6x6)", 76.2, 99.06),
               "gatillos": ("GATILLOS L / R (6x6 en angulo recto)", 190.5, 99.06)}
    lugar = {"UP": ("cruceta", 0, 0), "DOWN": ("cruceta", 0, 1), "LEFT": ("cruceta", 1, 0), "RIGHT": ("cruceta", 1, 1),
             "A": ("abxy", 0, 0), "B": ("abxy", 0, 1), "X": ("abxy", 1, 0), "Y": ("abxy", 1, 1),
             "SELECT": ("centro", 0, 0), "START": ("centro", 1, 0), "L": ("gatillos", 0, 0), "R": ("gatillos", 1, 0)}
    for clave, (titulo, tx, ty) in bloques.items():
        items.append(texto(titulo, tx, ty, "bloque/" + clave))
    for boton, ref, sock, pin, gpio, huella, valor, tipo in BOTONES:
        bloque, col, fila = lugar[boton]
        _, tx, ty = bloques[bloque]
        x, y = r2(tx + 25.4 + col * 50.8), r2(ty + 15.24 + fila * 27.94)
        (x1, y1), (x2, y2) = pines_sw["1"], pines_sw["2"]
        items.append(instancia("Switch:SW_Push", ref, valor, huella, x, y, (1, 2),
                               f"Boton {boton} ({tipo}) -> {sock}.{pin} ({gpio}); pin 1 senal, pin 2 GND", alto=6.35))
        items += [wire(r2(x + x1), r2(y + y1), r2(x + x1 - 5.08), r2(y + y1), ref + "/1"),
                  label(f"SIG_{boton}", r2(x + x1 - 5.08), r2(y + y1), ref + "/1", "right"),
                  wire(r2(x + x2), r2(y + y2), r2(x + x2 + 5.08), r2(y + y2), ref + "/2"),
                  gnd(r2(x + x2 + 5.08), r2(y + y2), ref + "/2"),
                  texto(f"{boton}  ({gpio}, {sock}.{pin})", r2(x - 10.16), r2(y - 10.16), ref)]

    # Agujeros de montaje
    items.append(texto("Agujeros M2 en las esquinas (sin cobre)", 76.2, 152.4, "agujeros"))
    for i in range(4):
        ref = f"H{i + 1}"
        items.append(instancia("Mechanical:MountingHole", ref, "M2", HUELLA_H, r2(86.36 + i * 20.32), 165.1, (),
                               "Agujero M2 NPTH 2.2 mm, concentrico con el arco de la esquina", in_bom=False))

    items.append(texto("ANDES PAD - control de 12 botones. Cada boton une su GPIO con GND; firmware con INPUT_PULLUP "
                       "(pulsado = LOW). Sin resistencias externas.", 12.7, 17.78, "nota"))

    return ["kicad_sch", ["version", 20260306], ["generator", Str("eeschema")], ["generator_version", Str("10.0")],
            ["uuid", ROOT], ["paper", Str("A4")],
            ["title_block", ["title", Str("ANDES PAD - mando de 12 botones (ESP32-S3)")],
             ["date", Str("2026-10-23")], ["rev", Str("1.4")], ["company", Str("IND 474 UAI - Grupo 2")]],
            ["lib_symbols", simbolo_oficial(PROYECTO, "SuperMini_Fila_TX"), simbolo_oficial(PROYECTO, "SuperMini_Fila_5V"),
             simbolo_oficial("Switch", "SW_Push"), simbolo_oficial("power", "GND"), simbolo_oficial("power", "PWR_FLAG"),
             simbolo_oficial("Mechanical", "MountingHole")],
            *items,
            ["sheet_instances", ["path", Str("/"), ["page", Str("1")]]],
            ["embedded_fonts", "no"]]


# ---- PCB con solo el contorno (gen_pcb.py lo carga y le anade todo lo demas) ----------------------------------
CAPAS = [(0, "F.Cu", "signal"), (2, "B.Cu", "signal"), (9, "F.Adhes", "user", "F.Adhesive"),
         (11, "B.Adhes", "user", "B.Adhesive"), (13, "F.Paste", "user"), (15, "B.Paste", "user"),
         (5, "F.SilkS", "user", "F.Silkscreen"), (7, "B.SilkS", "user", "B.Silkscreen"), (1, "F.Mask", "user"),
         (3, "B.Mask", "user"), (17, "Dwgs.User", "user", "User.Drawings"), (19, "Cmts.User", "user", "User.Comments"),
         (21, "Eco1.User", "user", "User.Eco1"), (23, "Eco2.User", "user", "User.Eco2"), (25, "Edge.Cuts", "user"),
         (27, "Margin", "user"), (31, "F.CrtYd", "user", "F.Courtyard"), (29, "B.CrtYd", "user", "B.Courtyard"),
         (35, "F.Fab", "user"), (33, "B.Fab", "user")]


def contorno():
    """Rectangulo ANCHO x ALTO con esquinas de radio RADIO: 4 lineas + 4 arcos (start, mid, end)."""
    w, h, r, c = ANCHO, ALTO, RADIO, RADIO * (1 - 0.5 ** 0.5)
    tramos = [
        ("gr_line", (r, 0), None, (w - r, 0)), ("gr_arc", (w - r, 0), (w - c, c), (w, r)),
        ("gr_line", (w, r), None, (w, h - r)), ("gr_arc", (w, h - r), (w - c, h - c), (w - r, h)),
        ("gr_line", (w - r, h), None, (r, h)), ("gr_arc", (r, h), (c, h - c), (0, h - r)),
        ("gr_line", (0, h - r), None, (0, r)), ("gr_arc", (0, r), (c, c), (r, 0)),
    ]
    out = []
    for i, (tipo, a, m, b) in enumerate(tramos):
        g = [tipo, ["start", round(a[0], 6), round(a[1], 6)]]
        if m:
            g.append(["mid", round(m[0], 6), round(m[1], 6)])
        g += [["end", round(b[0], 6), round(b[1], 6)], ["stroke", ["width", 0.05], ["type", "default"]],
              ["layer", Str("Edge.Cuts")], ["uuid", uid(f"edge/{i}")]]
        out.append(g)
    return out


def pcb_vacio():
    capas = ["layers"] + [[n, Str(nom), tipo] + ([Str(alias[0])] if alias else []) for n, nom, tipo, *alias in CAPAS]
    return ["kicad_pcb", ["version", 20260206], ["generator", Str("pcbnew")], ["generator_version", Str("10.0")],
            ["general", ["thickness", 1.6], ["legacy_teardrops", "no"]], ["paper", Str("A4")], capas,
            ["setup", ["pad_to_mask_clearance", 0]], ["net", 0, Str("")], *contorno()]


def proyecto():
    return {
        "board": {"design_settings": {"rules": REGLAS_DFM, "defaults": {"silk_text_size_h": 1.0, "silk_text_size_v": 1.0,
                                                                        "silk_text_thickness": 0.15}}},
        "meta": {"filename": f"{PROYECTO}.kicad_pro", "version": 3},
        "net_settings": {"classes": [NET_CLASS], "meta": {"version": 4}},
        "schematic": {"legacy_lib_dir": "", "legacy_lib_list": []},
        "sheets": [[str(ROOT), "Root"]],
        "text_variables": {},
    }


if __name__ == "__main__":
    carpeta = os.path.join(os.getcwd(), PROYECTO)
    os.makedirs(carpeta, exist_ok=True)
    base = os.path.join(carpeta, PROYECTO)
    with open(base + ".kicad_sch", "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(esquematico()) + "\n")
    with open(base + ".kicad_sym", "w", encoding="utf-8", newline="\n") as f:  # libreria de proyecto (J1/J2)
        f.write(dumps(libreria_propia()) + "\n")
    with open(os.path.join(carpeta, "sym-lib-table"), "w", encoding="utf-8", newline="\n") as f:
        f.write(dumps(["sym_lib_table", ["version", 7],
                       ["lib", ["name", Str(PROYECTO)], ["type", Str("KiCad")], ["uri", Str("${KIPRJMOD}/" + PROYECTO + ".kicad_sym")],
                        ["options", Str("")], ["descr", Str("Simbolos propios del ANDES PAD (filas del ESP32-S3 SuperMini)")]]]) + "\n")
    with open(base + ".kicad_pro", "w", encoding="utf-8", newline="\n") as f:
        json.dump(proyecto(), f, indent=2)
    nuevo_pcb = not os.path.exists(base + ".kicad_pcb")
    if nuevo_pcb:  # no pisar un PCB ya ruteado
        with open(base + ".kicad_pcb", "w", encoding="utf-8", newline="\n") as f:
            f.write(dumps(pcb_vacio()) + "\n")
    print(f"Generado {base}.kicad_sch / .kicad_pro" + (" / .kicad_pcb (solo contorno)" if nuevo_pcb else ""))
