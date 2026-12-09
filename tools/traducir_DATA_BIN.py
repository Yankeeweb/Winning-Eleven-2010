#!/usr/bin/env python3
# Traduce los nombres japoneses del DATA BIN usando el campo de nombre latino.
# Solo modifica +4..+49 de cada registro de 220 bytes; conserva todo lo demas.

from pathlib import Path
import hashlib
import sys

SOURCE_NAME = "DATA_166Duplicado.BIN"
OUTPUT_NAME = "DATA_TRADUCIDO.BIN"
EXPECTED_SIZE = 5_632_584
TABLE_START = 0xFC
RECORD_SIZE = 220
RECORD_COUNT = 6_678
NAME_JP_OFFSET = 4
NAME_LATIN_OFFSET = 50
NAME_SIZE = 46
TABLE_END = TABLE_START + RECORD_SIZE * RECORD_COUNT

def sha256(data):
    return hashlib.sha256(data).hexdigest()

def main():
    folder = Path(__file__).resolve().parent
    source = folder / SOURCE_NAME

    if not source.exists():
        print(f"No encuentro {SOURCE_NAME} junto al script.")
        print("Descargalo desde el repositorio y dejalo en esta misma carpeta.")
        input("Presiona Enter para salir...")
        return

    original = source.read_bytes()
    if len(original) != EXPECTED_SIZE:
        raise ValueError(
            f"Tamano incorrecto: {len(original):,} bytes. "
            f"Se esperaban {EXPECTED_SIZE:,}."
        )
    if TABLE_END > len(original):
        raise ValueError("La tabla calculada queda fuera del archivo.")

    # Validaciones previas: IDs unicos y campos latinos no vacios/validos.
    ids = set()
    for i in range(RECORD_COUNT):
        p = TABLE_START + i * RECORD_SIZE
        player_id = int.from_bytes(original[p:p+4], "big")
        if player_id in ids:
            raise ValueError(f"ID duplicado en el registro {i}: {player_id}")
        ids.add(player_id)

        latin = original[p+NAME_LATIN_OFFSET:p+NAME_LATIN_OFFSET+NAME_SIZE]
        if not latin or latin[0] == 0:
            raise ValueError(f"Nombre latino vacio en el registro {i}, ID {player_id}")
        # Los campos son UTF-8 y deben terminar en cero dentro de sus 46 bytes.
        if 0 not in latin:
            raise ValueError(f"Nombre latino sin terminador en registro {i}, ID {player_id}")
        latin.split(b"\0", 1)[0].decode("utf-8")

    result = bytearray(original)
    changed_bytes = 0
    for i in range(RECORD_COUNT):
        p = TABLE_START + i * RECORD_SIZE
        src = p + NAME_LATIN_OFFSET
        dst = p + NAME_JP_OFFSET
        old = result[dst:dst+NAME_SIZE]
        new = original[src:src+NAME_SIZE]
        changed_bytes += sum(a != b for a, b in zip(old, new))
        result[dst:dst+NAME_SIZE] = new

    # Verifica que no se haya alterado ningun byte fuera de los 46 bytes
    # de nombre japones de cada registro.
    for i, (a, b) in enumerate(zip(original, result)):
        if a != b:
            rel = i - TABLE_START
            if rel < 0 or rel >= RECORD_SIZE * RECORD_COUNT:
                raise RuntimeError(f"Cambio fuera de la tabla en 0x{i:X}")
            if rel % RECORD_SIZE < NAME_JP_OFFSET or rel % RECORD_SIZE >= NAME_JP_OFFSET + NAME_SIZE:
                raise RuntimeError(f"Cambio fuera del campo de nombre en 0x{i:X}")

    output = folder / OUTPUT_NAME
    output.write_bytes(result)

    print("Traduccion terminada.")
    print(f"Registros procesados: {RECORD_COUNT:,}")
    print(f"IDs unicos: {len(ids):,}")
    print(f"Bytes de nombre modificados: {changed_bytes:,}")
    print(f"Tamano de salida: {len(result):,} bytes")
    print(f"SHA-256 original: {sha256(original)}")
    print(f"SHA-256 traducido: {sha256(result)}")
    print(f"Archivo creado: {output}")
    input("Presiona Enter para cerrar...")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}")
        input("Presiona Enter para cerrar...")
        sys.exit(1)
