# -*- coding: utf-8 -*-
"""Puente experimental entre EDIT.BIN de Winning Eleven 2010 (PS3) y Option File de PC.\n\nLa validación real documentada se hizo con BLJM60176EEDIT.BIN vanilla; no debe confundirse con la base Aoki.

Permite abrir los jugadores del BIN de PS3 con PRO EVO Editing Studio 2010 (File > Open) sin tocar el
ejecutable del editor, y devolver al BIN de PS3 solo los cambios que se pueden convertir con seguridad.

Solo biblioteca estándar de Python 3.8+. No modifica nunca los archivos de entrada.

Uso:
  python aoki_pc_bridge.py to-pc   --ps3 BLJM60176EEDIT.BIN --template PES2010_EDIT.bin --out vanilla_para_editor.bin
  python aoki_pc_bridge.py from-pc --ps3 BLJM60176EEDIT.BIN --pc vanilla_editado.bin --out BLJM60176EEDIT_nuevo.BIN
  python aoki_pc_bridge.py check   --ps3 BLJM60176EEDIT.BIN --template PES2010_EDIT.bin
  python aoki_pc_bridge.py diagnose --ps3 BLJM60224EEDIT.BIN --nationality-ini nationality.ini [--csv-out diag.csv] [--player-id 72]

Qué se convierte (ver DB_ROUTE_HALLAZGOS.md para la evidencia y el estado de cada campo):
  - ID (+0), CallName (+112): orden de bytes big-endian <-> little-endian. HairSlot/FaceSlot (+164, +166): rotación reversible de 5 bits para presentar el índice correcto al editor; inversa al exportar.
  - Nombres (+4 japonés, +50 latino, +96 camiseta): UTF-8 idéntico en ambos formatos.
  - El resto de bytes del registro se copia SIN convertir: PS3 usa otra disposición de bits
    (estadísticas, altura, peso...), así que el editor los mostrará mal y NO deben editarse.
    La edad y la nacionalidad tienen además la capa de visualización descrita más abajo.
Al exportar solo se aplican cambios en nombres y HairSlot/FaceSlot (desrotados); todo lo demás se restaura del BIN original.

Capa de visualización (solo lectura, experimental): para que el editor pueda mostrar a los jugadores, el archivo
temporal presenta la edad (+218) y la nacionalidad (+216) decodificadas:
  - Edad:         byte +218 del BIN >> 3 (el getter de PC calcula byte + 15, es decir (raw >> 3) + 15 años).
  - Nacionalidad: u16 big-endian +216 del BIN >> 3, entregado en little-endian.
Es una adaptación para el editor basada en evidencia estadística; NO demuestra cómo interpreta esos bytes el motor
de PS3. El BIN original no se modifica, el valor bruto se conserva en el diagnóstico (`diagnose`) y estos dos
campos NUNCA se exportan: la exportación parte siempre del registro PS3 original. `--no-view-conversion`
reproduce el comportamiento anterior (bytes crudos).
"""
from __future__ import print_function

import argparse
import csv
import os
import re
import struct
import sys
import zlib

# --- Formato ---------------------------------------------------------------------------------------
PC_PREFIX = 384                 # bytes antes del cuerpo en el Option File de PC
PC_TOTAL = 5260168              # tamaño exacto que exige ChargerOF1 del editor
PS3_HEADER = 0xFC               # inicio de la tabla de jugadores en el cuerpo
PC_BODY_FIRST_SLOT = 32         # el cuerpo de PC tiene un registro 0 vacío antes del primer jugador
REC = 220
MAX_PLAYERS = 8159              # 8160 registros en PC, uno es el vacío
MAGIC = b"\x01\x00\x0f\x01"

NAME_RANGE = (4, 112)           # japonés, latino y camiseta
# Campos 16 bits que se convierten de orden de bytes: (offset, tamaño)
SWAP16 = (112, 164, 166)
# Campos que se escriben de vuelta en PS3 al exportar (offset inicial, longitud)
EXPORTABLE = ((4, 108), (164, 4))


# --- Capa de visualización (solo lectura) ----------------------------------------------------------
AGE_OFFSET = 218                # byte de edad; el getter de PC devuelve byte + 15
AGE_BASE = 15
NAT_OFFSET = 216                # u16 de nacionalidad
VIEW_SHIFT = 3                  # el BIN PS3 guarda estos valores desplazados 3 bits (hipótesis con evidencia estadística)
NUD_AGE_MIN, NUD_AGE_MAX = 0, 100   # límites por defecto de NumericUpDown (auditoría NUDAge)


class BridgeError(Exception):
    pass


# --- Cabecera y CRC --------------------------------------------------------------------------------
def crc32_zeroed(body):
    """CRC32 IEEE del cuerpo con los bytes 8..11 puestos a cero."""
    b = bytearray(body)
    b[8:12] = b"\x00\x00\x00\x00"
    return zlib.crc32(bytes(b)) & 0xFFFFFFFF


def check_ps3(data):
    """Valida un EDIT.BIN de PS3 y devuelve (cantidad_de_jugadores, avisos)."""
    if len(data) < PS3_HEADER + REC or data[:4] != MAGIC:
        raise BridgeError("No parece un EDIT.BIN de PS3 (cabecera 01 00 0f 01 ausente).")
    size = struct.unpack_from(">I", data, 4)[0]
    if size != len(data) - 32:
        raise BridgeError("El tamaño guardado en +4 (%d) no es longitud-32 (%d)." % (size, len(data) - 32))
    stored = struct.unpack_from(">I", data, 8)[0]
    if stored != crc32_zeroed(data):
        raise BridgeError("El CRC32 de la cabecera no coincide: archivo dañado o variante no reconocida.")
    n = 0
    prev = 0
    while n < MAX_PLAYERS:
        off = PS3_HEADER + REC * n
        if off + REC > len(data):
            raise BridgeError("La tabla de jugadores no termina con ID 0 dentro del archivo.")
        pid = struct.unpack_from(">I", data, off)[0]
        if pid == 0:
            break
        if pid <= prev:
            raise BridgeError("IDs no crecientes en el registro %d (%d tras %d)." % (n, pid, prev))
        prev = pid
        n += 1
    else:
        raise BridgeError("Más de %d jugadores: no cabe en el Option File de PC." % MAX_PLAYERS)
    if n == 0:
        raise BridgeError("La tabla de jugadores está vacía.")
    return n


def check_pc(data):
    """Valida un Option File de PC (tamaño que acepta el editor, cabecera y CRC del cuerpo)."""
    if len(data) != PC_TOTAL:
        raise BridgeError("El Option File de PC debe medir %d bytes y mide %d." % (PC_TOTAL, len(data)))
    body = data[PC_PREFIX:]
    if body[:4] != MAGIC:
        raise BridgeError("El cuerpo del Option File de PC no empieza con 01 00 0f 01.")
    stored = struct.unpack_from("<I", body, 8)[0]
    if stored != crc32_zeroed(body):
        raise BridgeError("El CRC32 del Option File de PC no coincide.")
    if struct.unpack_from("<I", body, 4)[0] != len(body) - 32:
        raise BridgeError("El tamaño guardado en el cuerpo de PC no es longitud-32.")


def fix_pc_crc(data):
    data = bytearray(data)
    body = bytes(data[PC_PREFIX:])
    struct.pack_into("<I", data, PC_PREFIX + 8, crc32_zeroed(body))
    return bytes(data)


def fix_ps3_crc(data):
    data = bytearray(data)
    struct.pack_into(">I", data, 8, crc32_zeroed(bytes(data)))
    return bytes(data)


# --- Conversión de registros -----------------------------------------------------------------------
def _swap(rec, off, size):
    rec[off:off + size] = rec[off:off + size][::-1]


def ps3_to_pc_record(rec):
    """Registro PS3 (220 B) -> registro con la forma que lee el editor de PC. Función involutiva."""
    out = bytearray(rec)
    _swap(out, 0, 4)
    for off in SWAP16:
        _swap(out, off, 2)
    return bytes(out)


pc_to_ps3_record = ps3_to_pc_record  # los intercambios de orden de bytes son su propia inversa


def rotate_ps3_slot_to_pc(slot):
    """Reordena los 16 bits del slot PS3 para mostrar el índice correcto en el editor PC.

    PS3: [índice de 11 bits | low5]. Vista PC: [low5 | índice de 11 bits].
    No altera el valor lógico: solo rota el campo 5 bits a la izquierda.
    """
    return ((slot & 0x001F) << 11) | (slot >> 5)


def rotate_pc_slot_to_ps3(slot):
    """Inversa exacta de rotate_ps3_slot_to_pc()."""
    return ((slot & 0x07FF) << 5) | (slot >> 11)


def ps3_to_pc_editor_record(rec):
    """Registro PS3 -> vista para el editor: orden de bytes, edad/nacionalidad y slots rotados.

    La rotación de HairSlot/FaceSlot es una permutación reversible de los 16 bits.
    La edad y nacionalidad siguen siendo transformaciones de visualización no invertibles;
    nunca se exportan. La exportación siempre parte del registro PS3 original.
    """
    out = bytearray(ps3_to_pc_record(rec))
    out[AGE_OFFSET] = rec[AGE_OFFSET] >> VIEW_SHIFT
    nat = struct.unpack_from(">H", rec, NAT_OFFSET)[0]
    struct.pack_into("<H", out, NAT_OFFSET, nat >> VIEW_SHIFT)
    for off in (164, 166):
        slot = struct.unpack_from(">H", rec, off)[0]
        struct.pack_into("<H", out, off, rotate_ps3_slot_to_pc(slot))
    return bytes(out)


def _record_view(view):
    return ps3_to_pc_editor_record if view else ps3_to_pc_record


def _pc_slot_offset(i):
    return PC_PREFIX + PC_BODY_FIRST_SLOT + REC * (i + 1)


def _ps3_slot_offset(i):
    return PS3_HEADER + REC * i


# --- Operaciones -----------------------------------------------------------------------------------
def _pc_id_index(data):
    """Devuelve ID -> offset absoluto de cada jugador PC, sin asumir el mismo orden que PS3."""
    index = {}
    for i in range(MAX_PLAYERS):
        off = _pc_slot_offset(i)
        pid = struct.unpack_from("<I", data, off)[0]
        if pid == 0:
            continue
        if pid in index:
            raise BridgeError("ID duplicado en el Option File de PC: %d." % pid)
        index[pid] = off
    return index


def _ps3_ids(data, n):
    return [struct.unpack_from(">I", data, _ps3_slot_offset(i))[0] for i in range(n)]


def build_pc_file(ps3, template, view=True):
    """Devuelve (bytes del Option File de PC, cantidad de jugadores).

    La plantilla PC puede tener los jugadores en un orden distinto al BIN PS3.
    La correspondencia se hace exclusivamente por ID, nunca por posición.
    view=True aplica la capa de visualización de edad y nacionalidad (solo en el archivo temporal).
    """
    convert = _record_view(view)
    n = check_ps3(ps3)
    check_pc(template)
    # El Option File de salida conserva siempre el tamaño fijo de PC. El BIN PS3
    # puede ser mayor (por ejemplo, la variante Aoki de 5.632.584 B): solo se
    # extrae la tabla de jugadores delimitada por ID 0.
    pc_index = _pc_id_index(template)
    ps3_ids = _ps3_ids(ps3, n)
    missing = [pid for pid in ps3_ids if pid not in pc_index]

    # Primero se usan ranuras vacías. Si la plantilla está completa, se
    # reutilizan ranuras de jugadores PC cuyo ID no aparece en el BIN PS3.
    # Se conservan todos los IDs comunes; nunca se pisa una coincidencia.
    ps3_set = set(ps3_ids)
    free_offsets = []
    for i in range(MAX_PLAYERS):
        off = _pc_slot_offset(i)
        if struct.unpack_from("<I", template, off)[0] == 0:
            free_offsets.append(off)
    replaceable_offsets = sorted(
        (off for pid, off in pc_index.items() if pid not in ps3_set),
        reverse=True)
    available_offsets = free_offsets + replaceable_offsets
    if len(missing) > len(available_offsets):
        raise BridgeError(
            "Faltan %d ID(s) PS3, pero solo hay %d ranuras vacías o de jugadores PC "
            "ajenos al BIN PS3." % (len(missing), len(available_offsets)))
    allocated = dict(zip(missing, available_offsets))

    out = bytearray(template)
    for i, pid in enumerate(ps3_ids):
        po = pc_index.get(pid, allocated.get(pid))
        so = _ps3_slot_offset(i)
        out[po:po + REC] = convert(ps3[so:so + REC])
    result = fix_pc_crc(bytes(out))
    check_pc(result)
    return result, n


def export_to_ps3(ps3, pc_edited, view=True):
    """Aplica al BIN PS3 los cambios exportables del Option File, correlacionando por ID.

    Devuelve (bytes nuevos, informe). Si falta un ID o hay IDs duplicados en PC,
    aborta: no intenta adivinar qué jugador corresponde a cada ranura.
    """
    convert = _record_view(view)
    n = check_ps3(ps3)
    check_pc(pc_edited)
    pc_index = _pc_id_index(pc_edited)
    ps3_ids = _ps3_ids(ps3, n)
    missing = [pid for pid in ps3_ids if pid not in pc_index]
    if missing:
        raise BridgeError(
            "El Option File editado ya no contiene %d ID(s) del BIN PS3; "
            "no se puede correlacionar con seguridad. Primeros faltantes: %s."
            % (len(missing), missing[:20]))

    # El Option File PC no guarda una marca del modo de vista. Inferimos cómo
    # están representados los slots intactos comparándolos con el BIN de origen.
    # Esto evita confundir una edición legítima cuyo valor coincida con la otra
    # representación. Si no hay votos (p. ej. todos los slots fueron editados),
    # se usa el modo indicado por el usuario como fallback.
    raw_votes = rotated_votes = 0
    for i, pid in enumerate(ps3_ids):
        so = _ps3_slot_offset(i)
        po = pc_index[pid]
        for off in (164, 166):
            original_slot = struct.unpack_from(">H", ps3[so:so + REC], off)[0]
            raw_pc = struct.pack("<H", original_slot)
            rotated_pc = struct.pack("<H", rotate_ps3_slot_to_pc(original_slot))
            current = pc_edited[po + off:po + off + 2]
            if raw_pc == rotated_pc:
                continue
            if current == raw_pc:
                raw_votes += 1
            elif current == rotated_pc:
                rotated_votes += 1
    slot_view = rotated_votes > raw_votes if raw_votes != rotated_votes else view

    out = bytearray(ps3)
    changed, ignored_fields = [], {}
    for i, pid in enumerate(ps3_ids):
        so = _ps3_slot_offset(i)
        base = convert(ps3[so:so + REC])   # lo que se le mostró al editor
        po = pc_index[pid]
        edit = pc_edited[po:po + REC]
        if edit == base:
            continue

        new = bytearray(ps3[so:so + REC])
        touched = False
        # Los nombres son UTF-8 idéntico en ambos formatos. Los slots se tratan
        # aparte porque cada palabra debe volver individualmente a big-endian.
        if edit[4:112] != base[4:112]:
            new[4:112] = edit[4:112]
            touched = True

        # HairSlot y FaceSlot llegan al editor con los 16 bits rotados.
        # Al detectar una edición, aplicar la rotación inversa y guardar big-endian.
        # Si el slot no cambió, el valor PS3 original queda intacto.
        for off in (164, 166):
            original_slot = struct.unpack_from(">H", ps3[so:so + REC], off)[0]
            raw_pc_slot = struct.pack("<H", original_slot)
            rotated_pc_slot = struct.pack("<H", rotate_ps3_slot_to_pc(original_slot))
            expected_pc_slot = rotated_pc_slot if slot_view else raw_pc_slot
            if edit[off:off + 2] != expected_pc_slot:
                pc_slot = struct.unpack_from("<H", edit, off)[0]
                ps3_slot = rotate_pc_slot_to_ps3(pc_slot) if slot_view else pc_slot
                struct.pack_into(">H", new, off, ps3_slot)
                touched = True

        # Cambios en campos no exportables (incluidas edad +218 y nacionalidad +216..217): se cuentan y se descartan.
        # `new` parte del registro PS3 original: la vista de edad/nacionalidad nunca llega al BIN.
        for o in range(REC):
            in_export = any(s <= o < s + length for s, length in EXPORTABLE)
            if not in_export and o not in (164, 165, 166, 167) and edit[o] != base[o]:
                ignored_fields.setdefault(o, []).append(pid)

        if touched and bytes(new) != ps3[so:so + REC]:
            out[so:so + REC] = new
            changed.append(pid)

    result = fix_ps3_crc(bytes(out)) if changed else bytes(ps3)
    return result, {"players": n, "changed": changed, "ignored": ignored_fields,
                    "id_changed": []}


def verify_export(original, new, changed_ids):
    """Reabre el resultado y comprueba que solo cambiaron campos exportables y CRC."""
    n = check_ps3(new)
    if len(new) != len(original) or n != check_ps3(original):
        raise BridgeError("Verificación: el tamaño o la cantidad de jugadores cambió.")
    changed_set = set(changed_ids)
    allowed = set(range(8, 12))
    for i in range(n):
        so = _ps3_slot_offset(i)
        pid = struct.unpack_from(">I", original, so)[0]
        if pid in changed_set:
            for start, length in EXPORTABLE:
                allowed.update(range(so + start, so + start + length))
    diffs = [i for i in range(len(original)) if original[i] != new[i]]
    bad = [d for d in diffs if d not in allowed]
    if bad:
        raise BridgeError(
            "Verificación: %d bytes cambiaron fuera de los campos permitidos (primero: 0x%X)."
            % (len(bad), bad[0]))
    return len(diffs)


# --- Diagnóstico de la vista (solo lectura) ---------------------------------------------------------
def load_nationality_names(path):
    """Lee nationality.ini (líneas `id=NOMBRE`). No inventa nombres: lo que no esté, queda sin nombre."""
    names = {}
    with open(path, encoding="utf-8-sig", errors="replace") as f:
        for line in f:
            m = re.match(r"(\d+)=(.*)", line.strip())
            if m:
                names[int(m.group(1))] = m.group(2).strip()
    return names


def view_diagnostics(ps3, nationality_names=None):
    """Compara, jugador a jugador, el valor bruto del BIN con lo que se muestra al editor. No modifica nada."""
    n = check_ps3(ps3)
    rows = []
    for i in range(n):
        so = _ps3_slot_offset(i)
        rec = ps3[so:so + REC]
        age_raw = rec[AGE_OFFSET]
        age_view = (age_raw >> VIEW_SHIFT) + AGE_BASE
        age_plain = age_raw + AGE_BASE
        nat_raw = struct.unpack_from(">H", rec, NAT_OFFSET)[0]
        nat_id = nat_raw >> VIEW_SHIFT
        if nationality_names is None:
            nat_name = ""
        else:
            nat_name = nationality_names.get(nat_id, "DESCONOCIDO (id %d)" % nat_id)
        rows.append({
            "player_id": struct.unpack_from(">I", rec, 0)[0],
            "name_latin": rec[50:96].split(b"\x00")[0].decode("utf-8", "replace"),
            "age_raw_byte": age_raw,
            "age_low_bits": age_raw & ((1 << VIEW_SHIFT) - 1),
            "age_shown": age_view,
            "age_without_view": age_plain,
            "age_shown_in_nud_range": NUD_AGE_MIN <= age_view <= NUD_AGE_MAX,
            "age_without_view_in_nud_range": NUD_AGE_MIN <= age_plain <= NUD_AGE_MAX,
            "nationality_raw_u16": "0x%04X" % nat_raw,
            "nationality_low_bits": nat_raw & ((1 << VIEW_SHIFT) - 1),
            "nationality_id_shown": nat_id,
            "nationality_name": nat_name,
        })
    return rows


def summarize_diagnostics(rows):
    ages = [r["age_shown"] for r in rows]
    unknown = {}
    for r in rows:
        if r["nationality_name"].startswith("DESCONOCIDO"):
            unknown[r["nationality_id_shown"]] = unknown.get(r["nationality_id_shown"], 0) + 1
    return {
        "players": len(rows),
        "age_shown_min": min(ages), "age_shown_max": max(ages),
        "out_of_range_without_view": sum(not r["age_without_view_in_nud_range"] for r in rows),
        "out_of_range_with_view": sum(not r["age_shown_in_nud_range"] for r in rows),
        "age_low_bits_nonzero": sum(r["age_low_bits"] != 0 for r in rows),
        "nationality_low_bits_nonzero": sum(r["nationality_low_bits"] != 0 for r in rows),
        "unknown_nationality_players": sum(unknown.values()),
        "unknown_nationality_ids": dict(sorted(unknown.items())),
    }


# --- Línea de comandos -----------------------------------------------------------------------------
def _read(path):
    with open(path, "rb") as f:
        return f.read()


def _write_new(path, data, originals):
    ap = os.path.abspath(path)
    if os.path.exists(ap):
        raise BridgeError("La salida ya existe; no se sobrescribe: " + path)
    if any(ap == os.path.abspath(o) for o in originals):
        raise BridgeError("La salida no puede ser uno de los archivos de entrada.")
    with open(ap, "wb") as f:
        f.write(data)


def _write_diagnostic_csv(path, rows, originals):
    ap = os.path.abspath(path)
    if os.path.exists(ap):
        raise BridgeError("La salida ya existe; no se sobrescribe: " + path)
    if any(ap == os.path.abspath(o) for o in originals):
        raise BridgeError("La salida no puede ser uno de los archivos de entrada.")
    with open(ap, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    p1 = sub.add_parser("to-pc"); p1.add_argument("--ps3", required=True); p1.add_argument("--template", required=True); p1.add_argument("--out", required=True)
    p1.add_argument("--no-view-conversion", action="store_true", help="no decodificar edad ni nacionalidad (bytes crudos)")
    p1.add_argument("--diagnostic-csv", help="escribe un CSV nuevo con el valor bruto y el valor mostrado de edad y nacionalidad")
    p1.add_argument("--nationality-ini", help="nationality.ini para nombrar las nacionalidades en el diagnóstico")
    p2 = sub.add_parser("from-pc"); p2.add_argument("--ps3", required=True); p2.add_argument("--pc", required=True); p2.add_argument("--out", required=True)
    p2.add_argument("--no-view-conversion", action="store_true", help="el archivo se generó sin la vista de edad/nacionalidad")
    p3 = sub.add_parser("check"); p3.add_argument("--ps3", required=True); p3.add_argument("--template", required=True)
    p3.add_argument("--no-view-conversion", action="store_true")
    p4 = sub.add_parser("diagnose", help="solo lectura: valor bruto frente a valor mostrado de edad y nacionalidad")
    p4.add_argument("--ps3", required=True); p4.add_argument("--nationality-ini"); p4.add_argument("--csv-out")
    p4.add_argument("--player-id", type=int, action="append", default=[], help="muestra el detalle de un jugador (repetible)")
    a = ap.parse_args(argv)
    try:
        if a.cmd == "to-pc":
            ps3, tpl = _read(a.ps3), _read(a.template)
            view = not a.no_view_conversion
            data, n = build_pc_file(ps3, tpl, view=view)
            _write_new(a.out, data, [a.ps3, a.template])
            print("Jugadores convertidos: %d. Archivo para el editor: %s (%d bytes)" % (n, a.out, len(data)))
            if view:
                print("Vista de solo lectura: edad (+218) y nacionalidad (+216) decodificadas (>> 3) solo en este archivo temporal; no se exportan.")
            if a.diagnostic_csv:
                names = load_nationality_names(a.nationality_ini) if a.nationality_ini else None
                _write_diagnostic_csv(a.diagnostic_csv, view_diagnostics(ps3, names), [a.ps3, a.template, a.out])
                print("Diagnóstico escrito en", a.diagnostic_csv)
            print("AVISO: estadísticas, altura, peso y demás campos no listados se muestran SIN convertir; no los edites.")
        elif a.cmd == "from-pc":
            ps3, pc = _read(a.ps3), _read(a.pc)
            new, rep = export_to_ps3(ps3, pc, view=not a.no_view_conversion)
            n_diff = verify_export(ps3, new, rep["changed"])
            _write_new(a.out, new, [a.ps3, a.pc])
            print("Jugadores en el BIN: %d. Modificados: %d %s" % (rep["players"], len(rep["changed"]), rep["changed"][:20]))
            if rep["ignored"]:
                print("Cambios ignorados (campo no exportable) por offset del registro:")
                for o in sorted(rep["ignored"]):
                    print("  +%d: %d jugador(es)" % (o, len(rep["ignored"][o])))
            if rep["id_changed"]:
                print("Registros con ID cambiado (descartados):", rep["id_changed"][:20])
            print("Verificación correcta: %d bytes distintos del original (incluye el CRC). Salida: %s" % (n_diff, a.out))
        elif a.cmd == "check":
            ps3, tpl = _read(a.ps3), _read(a.template)
            n = check_ps3(ps3)
            view = not a.no_view_conversion
            data, _ = build_pc_file(ps3, tpl, view=view)
            back, rep = export_to_ps3(ps3, data, view=view)
            ok = back == ps3
            print("BIN válido: %d jugadores. Conversión de ida y vuelta idéntica byte a byte: %s" % (n, "sí" if ok else "NO"))
            if view:
                s = summarize_diagnostics(view_diagnostics(ps3))
                print("Vista de edad: %d..%d años; fuera de 0..100 sin vista: %d, con vista: %d." % (
                    s["age_shown_min"], s["age_shown_max"], s["out_of_range_without_view"], s["out_of_range_with_view"]))
            return 0 if ok else 1
        elif a.cmd == "diagnose":
            ps3 = _read(a.ps3)
            names = load_nationality_names(a.nationality_ini) if a.nationality_ini else None
            rows = view_diagnostics(ps3, names)
            s = summarize_diagnostics(rows)
            print("Jugadores: %d" % s["players"])
            print("Edad mostrada: %d..%d años (getter de PC sobre el byte decodificado)" % (s["age_shown_min"], s["age_shown_max"]))
            print("Fuera del rango 0..100 del control NUDAge: sin vista %d, con vista %d" % (s["out_of_range_without_view"], s["out_of_range_with_view"]))
            print("Bits bajos distintos de cero: edad %d, nacionalidad %d" % (s["age_low_bits_nonzero"], s["nationality_low_bits_nonzero"]))
            if names is not None:
                print("Nacionalidades sin nombre en el .ini: %d jugador(es), ids %s (se conservan sin asignar país)" % (s["unknown_nationality_players"], s["unknown_nationality_ids"]))
            by_id = {r["player_id"]: r for r in rows}
            for pid in a.player_id:
                r = by_id.get(pid)
                print("ID %d: %s" % (pid, "no está en el BIN" if r is None else
                      "%s | byte +218 bruto %d -> edad mostrada %d (sin vista %d) | +216 %s -> id %d %s" % (
                          r["name_latin"], r["age_raw_byte"], r["age_shown"], r["age_without_view"],
                          r["nationality_raw_u16"], r["nationality_id_shown"], r["nationality_name"])))
            if a.csv_out:
                _write_diagnostic_csv(a.csv_out, rows, [a.ps3])
                print("CSV escrito en", a.csv_out)
        else:
            ap.print_help()
            return 2
    except BridgeError as e:
        print("ERROR:", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
