"""Exporta la tabla de equipos de un EDIT.BIN (PS3) a Excel y CSV.
Uso: python tools/export_teams_xlsx.py EDIT.BIN [IDTeams.ini] SALIDA.xlsx
Requiere openpyxl (solo esta herramienta; el paquete we2010ps3 no tiene dependencias)."""
import csv, re, sys, unicodedata, collections
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from we2010ps3 import read_teams, find_team_table
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

NAME_LABELS = {0: "+0 Nombre (DLL: base)", 1: "+70 Francés (DLL)", 2: "+140 Alemán (DLL)", 3: "+210 Italiano (DLL)",
               4: "+280 Español (DLL)", 5: "+350 Japonés (por escritura)", 6: "+420 Coreano (por escritura)",
               7: "+490 sin etiquetar", 8: "+560 sin etiquetar", 9: "+630 sin etiquetar", 10: "+700 Portugués (DLL)",
               11: "+770 sin etiquetar", 12: "+840 Ruso (por escritura)", 13: "+910 Griego (por escritura)",
               14: "+980 sin etiquetar", 15: "+1050 sin etiquetar"}

# Clasificación INFERIDA por posición en la tabla (el BIN no guarda categorías ni visibilidad).
RANGES = [  # (slot_ini, slot_fin, categoria, visibilidad)
    (0, 80, "Selección nacional", "Visible"), (81, 87, "Selección clásica", "Visible"),
    (88, 239, "Club", "Visible"), (240, 241, "Combinado especial (PES/WE UNITED)", "Visible"),
    (242, 259, "Genérico TEAM A-R", "Oculto/sistema"), (260, 275, "Club ficticio", "Por confirmar"),
    (276, 276, "Duplicado de JAPAN", "Por confirmar"), (277, 282, "Master League (sistema)", "Oculto/sistema"),
    (283, 303, "Club alternativo (IDs 3xxx)", "Por confirmar"), (304, 314, "Genérico C01-C11", "Oculto/sistema"),
    (315, 316, "Club ficticio", "Por confirmar"), (317, 328, "Entrenamiento", "Oculto/sistema"),
    (329, 329, "Especial (FC LEGENDS)", "Por confirmar"), (330, 334, "Edit Player", "Oculto/sistema"),
    (335, 342, "Sistema ML / agentes libres", "Oculto/sistema")]


def classify(slot):
    for a, b, c, v in RANGES:
        if a <= slot <= b: return c, v
    return "Sin clasificar", "Por confirmar"


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().upper()
    return re.sub(r"[^A-Z0-9]", "", s)


def main(bin_path, ini_path, out):
    data = Path(bin_path).read_bytes()
    start, n = find_team_table(data)
    teams = read_teams(data, start, n)
    ini = collections.defaultdict(list)
    if ini_path:
        for l in open(ini_path, encoding="utf-8", errors="replace"):
            m = re.match(r"(\d+)=(.*)", l.strip())
            if m: ini[int(m.group(1))].append(m.group(2).strip())
    seen = collections.Counter()
    rows = []
    for t in teams:
        cat, vis = classify(t.slot)
        k = seen[t.team_id]; seen[t.team_id] += 1
        iname = ini[t.team_id][k] if t.team_id in ini and k < len(ini[t.team_id]) else ""
        if not iname: match = "No está en .ini"
        else:
            a, b = norm(t.name), norm(iname.split("\ufffd")[0])
            match = "Sí" if a == norm(iname) or (b and a.startswith(b)) else "No coincide"
        rows.append([t.slot, f"0x{t.offset:X}", t.team_id, t.id3, f"{t.team_id}/{t.id3}", t.abbrev, t.name, t.names[5],
                     cat, vis, iname, match, t.logo_id, *[f"{c:04X}" for c in t.colors], t.stadium, t.chant_raw, f"{t.tail_u16:04X}"])
    hdr = ["Slot", "Offset", "ID equipo", "ID3 (+1136)", "Clave ID/ID3", "Abrev.", "Nombre", "Nombre japonés",
           "Categoría (inferida)", "Visibilidad (inferida)", "Nombre en IDTeams.ini", "Coincide con .ini",
           "ID logo", "Color1", "Color2", "Color3", "Estadio (byte)", "Cántico (byte crudo)", "u16 +1138 (sin identificar)"]
    F = "Arial"; head = PatternFill("solid", fgColor="1F3864"); hf = Font(name=F, bold=True, color="FFFFFF")
    wb = Workbook()
    # --- Léeme
    ws = wb.active; ws.title = "Leeme"
    txt = [("Base de datos de equipos — Winning Eleven 2010 PS3", True),
           (f"Origen: {Path(bin_path).name}. Tabla de equipos: 0x{start:X} a 0x{start + n * 1140:X}, {n} registros de 1.140 bytes.", False),
           ("Los valores de 16 bits son big-endian. Abreviatura en +1120; nombres en 16 campos de 70 bytes.", False),
           ("Columnas «inferida»: la categoría y la visibilidad NO están en el BIN; se deducen de la posición y el nombre. Hay que confirmarlas en el juego.", False),
           ("Visibilidad: Visible = selección o club normal; Oculto/sistema = equipos internos (TEAM A-R, TRAINING, MASTERLEAGUE, EDIT PLAYER, ML...); Por confirmar = ficticios, alternativos 3xxx, duplicados.", False),
           ("ID3 (+1136) coincide con el ID salvo en JAPAN (2.º registro) y EDIT PLAYER 2-5: ahí la clave única es ID/ID3.", False),
           ("Color1-3, logo, estadio y cántico se muestran crudos; su significado no está validado en PS3.", False),
           ("No incluye plantillas (jugadores por equipo) ni la tabla de catálogo de 1.896 bytes.", False),
           ("Nada de esto ha sido probado dentro del juego.", True)]
    for i, (t_, b_) in enumerate(txt, 1):
        c = ws.cell(i, 1, t_); c.font = Font(name=F, bold=b_, size=14 if i == 1 else 11); c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.column_dimensions["A"].width = 120
    # --- Equipos
    we = wb.create_sheet("Equipos")
    we.append(hdr)
    for r in rows: we.append(r)
    for c in we[1]: c.font = hf; c.fill = head; c.alignment = Alignment(wrap_text=True, vertical="center")
    for row in we.iter_rows(min_row=2):
        for c in row: c.font = Font(name=F)
    for i, w in enumerate([6, 11, 10, 11, 13, 8, 30, 26, 32, 20, 30, 17, 9, 8, 8, 8, 11, 12, 14], 1):
        we.column_dimensions[get_column_letter(i)].width = w
    we.freeze_panes = "H2"; we.auto_filter.ref = f"A1:{get_column_letter(len(hdr))}{n + 1}"
    # --- Nombres
    wn = wb.create_sheet("Nombres")
    wn.append(["Slot", "ID/ID3"] + [NAME_LABELS[k] for k in range(16)])
    for t in teams: wn.append([t.slot, f"{t.team_id}/{t.id3}"] + t.names)
    for c in wn[1]: c.font = hf; c.fill = head; c.alignment = Alignment(wrap_text=True, vertical="center")
    for row in wn.iter_rows(min_row=2):
        for c in row: c.font = Font(name=F)
    for i in range(1, 19): wn.column_dimensions[get_column_letter(i)].width = 6 if i == 1 else 12 if i == 2 else 26
    wn.freeze_panes = "C2"
    # --- Conciliación
    wc = wb.create_sheet("Conciliacion_ini")
    wc.append(["Tipo", "ID", "Nombre", "Detalle"])
    bin_ids = collections.Counter(t.team_id for t in teams)
    for t in teams:
        if t.team_id not in ini: wc.append(["En el BIN, no en IDTeams.ini", t.team_id, t.name, f"slot {t.slot}"])
    for i, names in ini.items():
        if i not in bin_ids: wc.append(["En IDTeams.ini, no en el BIN", i, names[0], ""])
    for i, c_ in bin_ids.items():
        if c_ > 1: wc.append(["ID repetido en el BIN", i, ", ".join(t.name for t in teams if t.team_id == i), f"{c_} registros; se distinguen por ID3"])
    for r in rows:
        if r[11] == "No coincide": wc.append(["Nombre distinto al .ini", r[2], r[6], f".ini: {r[10]} (acentos o variante)"])
    for c in wc[1]: c.font = hf; c.fill = head
    for row in wc.iter_rows(min_row=2):
        for c in row: c.font = Font(name=F)
    for col, w in zip("ABCD", (34, 8, 44, 48)): wc.column_dimensions[col].width = w
    # --- Resumen con fórmulas
    wr = wb.create_sheet("Resumen", 1)
    wr["A1"] = "Resumen"; wr["A1"].font = Font(name=F, bold=True, size=14)
    last = n + 1
    wr["A3"] = "Total de equipos"; wr["B3"] = f"=COUNTA(Equipos!A2:A{last})"
    wr["A4"] = "Claves ID/ID3 distintas"; wr["B4"] = f"=SUMPRODUCT(1/COUNTIF(Equipos!E2:E{last},Equipos!E2:E{last}))"
    wr["A6"] = "Por visibilidad (inferida)"; wr["A6"].font = Font(name=F, bold=True)
    for i, v in enumerate(["Visible", "Oculto/sistema", "Por confirmar"], 7):
        wr[f"A{i}"] = v; wr[f"B{i}"] = f'=COUNTIF(Equipos!J2:J{last},A{i})'
    wr["A11"] = "Por categoría (inferida)"; wr["A11"].font = Font(name=F, bold=True)
    cats = []
    for _, _, c, _ in RANGES:
        if c not in cats: cats.append(c)
    for i, c in enumerate(cats, 12):
        wr[f"A{i}"] = c; wr[f"B{i}"] = f'=COUNTIF(Equipos!I2:I{last},A{i})'
    r_end = 12 + len(cats)
    wr[f"A{r_end}"] = "Suma de categorías (debe igualar el total)"; wr[f"B{r_end}"] = f"=SUM(B12:B{r_end - 1})"
    for row in wr.iter_rows():
        for c in row:
            if c.value is not None and not c.font.bold: c.font = Font(name=F)
    wr.column_dimensions["A"].width = 44; wr.column_dimensions["B"].width = 12
    wb.save(out)
    csv_path = Path(out).with_suffix(".csv")
    with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(hdr); w.writerows(rows)
    print(f"{n} equipos -> {out} y {csv_path}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 2: main(a[0], None, a[1])
    elif len(a) == 3: main(a[0], a[1], a[2])
    else: sys.exit(__doc__)
