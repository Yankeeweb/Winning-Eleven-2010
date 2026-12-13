# -*- coding: utf-8 -*-
"""Puente experimental entre EDIT.BIN de Winning Eleven 2010 (PS3) y Option File de PC.\n\nLa validación real documentada se hizo con BLJM60176EEDIT.BIN vanilla; no debe confundirse con la base Aoki.

Permite abrir los jugadores del BIN de PS3 con PRO EVO Editing Studio 2010 (File > Open) sin tocar el
ejecutable del editor, y devolver al BIN de PS3 solo los cambios que se pueden convertir con seguridad.

Solo biblioteca estándar de Python 3.8+. No modifica nunca los archivos de entrada.

Uso:
  python aoki_pc_bridge.py to-pc   --ps3 BLJM60176EEDIT.BIN --template PES2010_EDIT.bin --out vanilla_para_editor.bin
  python aoki_pc_bridge.py from-pc --ps3 BLJM60176EEDIT.BIN --pc vanilla_editado.bin --out BLJM60176EEDIT_nuevo.BIN
  python aoki_pc_bridge.py check   --ps3 BLJM60176EEDIT.BIN --template PES2010_EDIT.bin

Qué se convierte (ver DB_ROUTE_HALLAZGOS.md para la evidencia y el estado de cada campo):
  - ID (+0) y HairSlot/FaceSlot (+164, +166), CallName (+112): orden de bytes big-endian <-> little-endian.
  - Nombres (+4 japonés, +50 latino, +96 camiseta): UTF-8 idéntico en ambos formatos.
  - El resto de bytes del registro se copia SIN convertir: PS3 usa otra disposición de bits
    (estadísticas, altura, peso, edad...), así que el editor los mostrará mal y NO deben editarse.
Al exportar solo se aplican cambios en nombres y HairSlot/FaceSlot; todo lo demás se restaura del BIN original.
"""
from __future__ import print_function

import argparse
import os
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


def build_pc_file(ps3, template):
    """Devuelve (bytes del Option File de PC, cantidad de jugadores).

    La plantilla PC puede tener los jugadores en un orden distinto al BIN PS3.
    La correspondencia se hace exclusivamente por ID, nunca por posición.
    """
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
        out[po:po + REC] = ps3_to_pc_record(ps3[so:so + REC])
    result = fix_pc_crc(bytes(out))
    check_pc(result)
    return result, n


def export_to_ps3(ps3, pc_edited):
    """Aplica al BIN PS3 los cambios exportables del Option File, correlacionando por ID.

    Devuelve (bytes nuevos, informe). Si falta un ID o hay IDs duplicados en PC,
    aborta: no intenta adivinar qué jugador corresponde a cada ranura.
    """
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

    out = bytearray(ps3)
    changed, ignored_fields = [], {}
    for i, pid in enumerate(ps3_ids):
        so = _ps3_slot_offset(i)
        base = ps3_to_pc_record(ps3[so:so + REC])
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

        # HairSlot y FaceSlot se guardan big-endian en PS3. Si uno no cambió,
        # queda intacto en su orden original; nunca se copia su versión PC cruda.
        for off in (164, 166):
            if edit[off:off + 2] != base[off:off + 2]:
                new[off:off + 2] = edit[off:off + 2][::-1]
                touched = True

        # Cambios en campos no exportables: se cuentan y se descartan.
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


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    p1 = sub.add_parser("to-pc"); p1.add_argument("--ps3", required=True); p1.add_argument("--template", required=True); p1.add_argument("--out", required=True)
    p2 = sub.add_parser("from-pc"); p2.add_argument("--ps3", required=True); p2.add_argument("--pc", required=True); p2.add_argument("--out", required=True)
    p3 = sub.add_parser("check"); p3.add_argument("--ps3", required=True); p3.add_argument("--template", required=True)
    a = ap.parse_args(argv)
    try:
        if a.cmd == "to-pc":
            ps3, tpl = _read(a.ps3), _read(a.template)
            data, n = build_pc_file(ps3, tpl)
            _write_new(a.out, data, [a.ps3, a.template])
            print("Jugadores convertidos: %d. Archivo para el editor: %s (%d bytes)" % (n, a.out, len(data)))
            print("AVISO: estadísticas, altura, peso, edad, nacionalidad y demás campos no listados se muestran SIN convertir; no los edites.")
        elif a.cmd == "from-pc":
            ps3, pc = _read(a.ps3), _read(a.pc)
            new, rep = export_to_ps3(ps3, pc)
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
            data, _ = build_pc_file(ps3, tpl)
            back, rep = export_to_ps3(ps3, data)
            ok = back == ps3
            print("BIN válido: %d jugadores. Conversión de ida y vuelta idéntica byte a byte: %s" % (n, "sí" if ok else "NO"))
            return 0 if ok else 1
        else:
            ap.print_help()
            return 2
    except BridgeError as e:
        print("ERROR:", e, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
