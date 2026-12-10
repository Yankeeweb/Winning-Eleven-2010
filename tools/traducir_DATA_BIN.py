#!/usr/bin/env python3
# Traduce los nombres japoneses del DATA BIN usando el campo de nombre latino.
# Solo modifica +4..+49 de cada registro de 220 bytes y el CRC32 de cabecera.

from pathlib import Path
import hashlib
import sys
import zlib

SOURCE_NAME = "DATA_166Duplicado.BIN"
OUTPUT_NAME = "DATA_TRADUCIDO.BIN"
EXPECTED_SIZE = 5_632_584
TABLE_START = 0xFC
RECORD_SIZE = 220
RECORD_COUNT = 6_678
NAME_JP_OFFSET = 4
NAME_LATIN_OFFSET = 50
NAME_SIZE = 46
SIZE_OFFSET = 4
CRC_OFFSET = 8
TABLE_END = TABLE_START + RECORD_SIZE * RECORD_COUNT


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def crc32_edit_bin(data):
    """CRC32 IEEE del archivo completo con el campo 0x08..0x0B temporalmente a cero."""
    work = bytearray(data)
    work[CRC_OFFSET:CRC_OFFSET + 4] = b"\x00\x00\x00\x00"
    return zlib.crc32(work) & 0xFFFFFFFF


def main():
    folder = Path(__file__).resolve().parent
    repo_root = folder.parent
    source = repo_root / SOURCE_NAME

    if not source.exists():
        raise FileNotFoundError(f"No encuentro {SOURCE_NAME} en la raiz del repositorio: {source}")

    original = source.read_bytes()
    if len(original) != EXPECTED_SIZE:
        raise ValueError(
            f"Tamano incorrecto: {len(original):,} bytes. "
            f"Se esperaban {EXPECTED_SIZE:,}."
        )
    if TABLE_END > len(original):
        raise ValueError("La tabla calculada queda fuera del archivo.")

    # Validar la cabecera antes de tocar los datos.
    stored_size = int.from_bytes(original[SIZE_OFFSET:SIZE_OFFSET + 4], "big")
    if stored_size != len(original) - 32:
        raise ValueError(
            f"Tamano de cabecera incorrecto: {stored_size:,}; "
            f"se esperaba {len(original) - 32:,}."
        )
    stored_crc = int.from_bytes(original[CRC_OFFSET:CRC_OFFSET + 4], "big")
    calculated_crc = crc32_edit_bin(original)
    if stored_crc != calculated_crc:
        raise ValueError(
            f"CRC original invalido: almacenado 0x{stored_crc:08X}, "
            f"calculado 0x{calculated_crc:08X}."
        )

    # Validaciones previas: IDs unicos y campos latinos no vacios/validos.
    ids = set()
    for i in range(RECORD_COUNT):
        p = TABLE_START + i * RECORD_SIZE
        player_id = int.from_bytes(original[p:p + 4], "big")
        if player_id in ids:
            raise ValueError(f"ID duplicado en el registro {i}: {player_id}")
        ids.add(player_id)

        latin = original[p + NAME_LATIN_OFFSET:p + NAME_LATIN_OFFSET + NAME_SIZE]
        if not latin or latin[0] == 0:
            raise ValueError(f"Nombre latino vacio en el registro {i}, ID {player_id}")
        # Los campos son UTF-8 y deben terminar en cero dentro de sus 46 bytes.
        if 0 not in latin:
            raise ValueError(f"Nombre latino sin terminador en registro {i}, ID {player_id}")
        latin.split(b"\0", 1)[0].decode("utf-8")

    result = bytearray(original)
    changed_name_bytes = 0
    for i in range(RECORD_COUNT):
        p = TABLE_START + i * RECORD_SIZE
        src = p + NAME_LATIN_OFFSET
        dst = p + NAME_JP_OFFSET
        old = result[dst:dst + NAME_SIZE]
        new = original[src:src + NAME_SIZE]
        changed_name_bytes += sum(a != b for a, b in zip(old, new))
        result[dst:dst + NAME_SIZE] = new

    # Verifica que no se haya alterado ningun byte fuera de los campos de nombre.
    # El CRC de cabecera se actualiza despues y es la unica excepcion adicional.
    for i, (a, b) in enumerate(zip(original, result)):
        if a == b or CRC_OFFSET <= i < CRC_OFFSET + 4:
            continue
        rel = i - TABLE_START
        if rel < 0 or rel >= RECORD_SIZE * RECORD_COUNT:
            raise RuntimeError(f"Cambio fuera de la tabla en 0x{i:X}")
        if rel % RECORD_SIZE < NAME_JP_OFFSET or rel % RECORD_SIZE >= NAME_JP_OFFSET + NAME_SIZE:
            raise RuntimeError(f"Cambio fuera del campo de nombre en 0x{i:X}")

    # Recalcular CRC32 IEEE despues de modificar los nombres.
    result[CRC_OFFSET:CRC_OFFSET + 4] = b"\x00\x00\x00\x00"
    output_crc = zlib.crc32(result) & 0xFFFFFFFF
    result[CRC_OFFSET:CRC_OFFSET + 4] = output_crc.to_bytes(4, "big")

    # Verificacion independiente de la salida.
    verify_crc = crc32_edit_bin(result)
    if verify_crc != output_crc:
        raise RuntimeError(
            f"CRC de salida no coincide: almacenado 0x{output_crc:08X}, "
            f"calculado 0x{verify_crc:08X}."
        )
    if len(result) != len(original):
        raise RuntimeError("La longitud de salida cambio inesperadamente.")

    output = repo_root / OUTPUT_NAME
    output.write_bytes(result)

    print("Traduccion terminada.")
    print(f"Registros procesados: {RECORD_COUNT:,}")
    print(f"IDs unicos: {len(ids):,}")
    print(f"Bytes de nombre modificados: {changed_name_bytes:,}")
    print(f"CRC original: 0x{stored_crc:08X}")
    print(f"CRC traducido: 0x{output_crc:08X}")
    print(f"Tamano de salida: {len(result):,} bytes")
    print(f"SHA-256 original: {sha256(original)}")
    print(f"SHA-256 traducido: {sha256(result)}")
    print(f"Archivo creado: {output}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}")
        sys.exit(1)
