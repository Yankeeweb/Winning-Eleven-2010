import argparse, sys
from . import EditBin, EditBinError, field_at

def main(argv=None):
    ap = argparse.ArgumentParser(prog="we2010ps3", description="EDIT.BIN de Winning Eleven 2010 PS3")
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("info"); p.add_argument("bin")
    p = sub.add_parser("list"); p.add_argument("bin"); p.add_argument("--search", default="")
    p = sub.add_parser("show"); p.add_argument("bin"); p.add_argument("id", type=int)
    p = sub.add_parser("edit"); p.add_argument("bin"); p.add_argument("id", type=int)
    p.add_argument("--out", required=True)
    for k in ("name-jp", "name-latin", "shirt"): p.add_argument("--" + k)
    p.add_argument("--hair-index", type=int); p.add_argument("--face-index", type=int)
    a = ap.parse_args(argv)
    eb = EditBin.open(a.bin)
    if a.cmd == "info":
        v = eb.validation
        print(f"jugadores: {eb.count}  tabla termina en 0x{v.info.get('table_end', 0):X} ({v.info.get('table_stop')})")
        print(f"CRC almacenado {v.info.get('crc_stored', 0):08X} / calculado {v.info.get('crc_computed', 0):08X}")
        print(f"IDs {v.info.get('first_id')}..{v.info.get('last_id')} | SHA-1 {v.info.get('sha1')}\nSHA-256 {v.info.get('sha256')}")
        print("variante conocida:", v.info.get("variant") or "no registrada")
        for w in v.warnings: print("AVISO:", w)
        print("VÁLIDO" if v.ok else "NO RECONOCIDO: " + "; ".join(v.errors))
        return 0 if v.ok else 2
    if a.cmd == "list":
        for pl in eb.search(a.search) if a.search else eb.players:
            print(f"{pl.id:7d}  {pl.name_latin:<24} {pl.shirt_name:<16} {pl.name_jp}")
        return 0
    if a.cmd == "show":
        pl = eb.get(a.id)
        print(pl, "\n jp:", pl.name_jp, "| camiseta:", pl.shirt_name)
        print(f" HairSlot {pl.hair_slot:04X} ({pl.hair_slot}) índice {pl.hair_index} bits bajos {pl.hair_low_bits}")
        print(f" FaceSlot {pl.face_slot:04X} ({pl.face_slot}) índice {pl.face_index} bits bajos {pl.face_low_bits}")
        print(" estadísticas (CRUDAS, sin decodificar):", pl.stats_raw)
        print(" otros (crudos):", pl.raw_fields())
        return 0
    try:
        if a.name_jp is not None: eb.set_name_jp(a.id, a.name_jp)
        if a.name_latin is not None: eb.set_name_latin(a.id, a.name_latin)
        if a.shirt is not None: eb.set_shirt_name(a.id, a.shirt)
        if a.hair_index is not None: eb.set_hair_index(a.id, a.hair_index)
        if a.face_index is not None: eb.set_face_index(a.id, a.face_index)
        r = eb.save_as(a.out)
    except (EditBinError, FileExistsError, KeyError) as e:
        print("ERROR:", e, file=sys.stderr); return 1
    print("guardado:", r.out_path, "| copia de seguridad:", r.backup_path)
    for s, e in r.changed_ranges: print(f"  bytes {s}..{e}: {field_at(s)}")
    print(f"  CRC {r.crc_before:08X} -> {r.crc_after:08X}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
