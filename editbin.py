"""EDIT.BIN de Winning Eleven 2010 PS3.

Solo se implementa lo validado contra datos reales:
  - cabecera 0xFC; tamaño (0x04) = len(archivo) - 32; CRC32 (0x08) big-endian
  - tabla de jugadores desde 0xFC, registros de 220 bytes, ID de 32 bits big-endian
  - nombres UTF-8 terminados en NUL: japonés +4 (46 B), latino +50 (46 B),
    camiseta +96 (16 B; ver nota en SHIRT_LEN)
  - HairSlot +164 y FaceSlot +166: 16 bits big-endian; indice = slot >> 5; los 5 bits bajos se conservan
Todo lo demas (estadisticas, edad, bytes 163/215...) se expone SIN decodificar (valores crudos).
"""
from __future__ import annotations
import hashlib, shutil, time, zlib
from dataclasses import dataclass, field
from pathlib import Path

HEADER_SIZE = 0xFC
RECORD_SIZE = 0xDC
SIZE_OFF, CRC_OFF = 0x04, 0x08

OFF_ID = 0
OFF_NAME_JP, LEN_NAME_JP = 4, 46
OFF_NAME_LAT, LEN_NAME_LAT = 50, 46
# La longitud del nombre de camiseta no esta documentada: se usa 96..111 porque
# CallName empieza en 112 y el maximo observado es 15 bytes + NUL. Es una inferencia
# de los datos; ninguna escritura sobrepasa 15 bytes.
OFF_SHIRT, SHIRT_LEN = 96, 16
OFF_HAIR, OFF_FACE = 164, 166

STAT_FIELDS = [(118 + i, n) for i, n in enumerate(
    "Attack Defence BodyBalance Stamina TopSpeed Acceleration Response Agility "
    "DribbleAcc DribbleSpeed ShortPassAcc ShortPassSpeed LongPassAcc LongPassSpeed "
    "ShootAcc ShootPower ShootTechnique FKAcc Swerve Header Jump TeamWork Technique "
    "Aggression Mentality GKSkill".split())]

# offset relativo -> nombre de campo (para informes de diferencias)
_FIELD_RANGES = [(0, 4, "PlayerID"), (4, 50, "NombreJaponés"), (50, 96, "NombreLatino"),
                 (96, 112, "NombreCamiseta"), (112, 114, "CallName"), (114, 115, "Spacing"),
                 (115, 116, "ActiveCallname"), (116, 117, "StrongerFoot"), (117, 118, "Registered")] \
                + [(o, o + 1, n) for o, n in STAT_FIELDS] \
                + [(144, 146, "Lesiones/PieDebil/Condición"), (149, 150, "Reputation"),
                   (150, 151, "GrowthType"), (160, 161, "Height"), (161, 162, "Weight"),
                   (163, 164, "Byte163"), (164, 166, "HairSlot"), (166, 168, "FaceSlot"),
                   (201, 202, "SkinTexture"), (204, 206, "Boot"), (212, 213, "SkinColor"),
                   (215, 216, "Byte215"), (216, 217, "Nationality?"), (218, 219, "Age")]


# Huellas SHA-256 de variantes conocidas. Una variante estructuralmente válida pero
# no registrada NO se bloquea: solo genera una advertencia.
KNOWN_VARIANTS = {
    "6e85a6cf799e851dee8c8b6b3ad5648e6731c9afeac3279eaf278f44f68999e6":
        "DATA_166Duplicado.BIN (5.632.584 B, 6.743 jugadores, IDs 72-106567)",
}


class EditBinError(Exception):
    pass


class UnsupportedVariantError(EditBinError):
    """El archivo no coincide con ninguna variante validada: no se escribe."""


def compute_crc(data: bytes) -> int:
    """CRC32 IEEE de todo el archivo con los 4 bytes de 0x08..0x0B puestos a cero."""
    b = bytearray(data)
    b[CRC_OFF:CRC_OFF + 4] = b"\0\0\0\0"
    return zlib.crc32(bytes(b)) & 0xFFFFFFFF


def diff_ranges(a: bytes, b: bytes):
    """Rangos [inicio, fin) de bytes distintos (misma longitud)."""
    if len(a) != len(b):
        raise EditBinError("longitudes distintas")
    out, start = [], None
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y and start is None:
            start = i
        elif x == y and start is not None:
            out.append((start, i)); start = None
    if start is not None:
        out.append((start, len(a)))
    return out


def field_at(abs_offset: int, table_start: int = HEADER_SIZE):
    """(indice_registro, campo) de un offset absoluto, o (None, 'cabecera'/'fuera de tabla')."""
    if abs_offset < table_start:
        return None, "cabecera"
    idx, rel = divmod(abs_offset - table_start, RECORD_SIZE)
    for s, e, n in _FIELD_RANGES:
        if s <= rel < e:
            return idx, n
    return idx, f"+{rel} (desconocido)"


@dataclass
class Validation:
    errors: list = field(default_factory=list)
    warnings: list = field(default_factory=list)
    info: dict = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        return not self.errors


@dataclass
class SaveReport:
    out_path: Path
    backup_path: Path | None
    changed_ranges: list
    crc_before: int
    crc_after: int


def _u32(b, o):
    return int.from_bytes(b[o:o + 4], "big")


def _cstr(rec, off, ln):
    f = bytes(rec[off:off + ln])
    e = f.find(b"\0")
    if e < 0:
        raise ValueError("sin terminador NUL")
    return f[:e].decode("utf-8")


def _analyze(data: bytes) -> Validation:
    v = Validation()
    n = len(data)
    v.info["size"] = n
    if n < HEADER_SIZE + RECORD_SIZE:
        v.errors.append(f"archivo demasiado pequeño ({n} bytes)")
        return v
    stored = _u32(data, SIZE_OFF)
    if stored != n - 32:
        v.errors.append(f"tamaño de cabecera {stored} != tamaño real - 32 ({n - 32})")
    crc_s, crc_c = _u32(data, CRC_OFF), compute_crc(data)
    v.info["crc_stored"], v.info["crc_computed"] = crc_s, crc_c
    if crc_s != crc_c:
        v.errors.append(f"CRC32 almacenado {crc_s:08X} != calculado {crc_c:08X}")
    # tabla: IDs no nulos y estrictamente crecientes
    count, prev, stop = 0, 0, "fin de archivo"
    bad = []
    pos = HEADER_SIZE
    while pos + RECORD_SIZE <= n:
        pid = _u32(data, pos)
        if pid == 0:
            stop = "ID 0"; break
        if pid <= prev:
            stop = f"ID no creciente ({pid} tras {prev})"; break
        rec = data[pos:pos + RECORD_SIZE]
        try:
            _cstr(rec, OFF_NAME_JP, LEN_NAME_JP); _cstr(rec, OFF_NAME_LAT, LEN_NAME_LAT)
            _cstr(rec, OFF_SHIRT, SHIRT_LEN)
        except ValueError:
            bad.append(count)
        prev, count, pos = pid, count + 1, pos + RECORD_SIZE
    v.info.update(count=count, table_end=HEADER_SIZE + count * RECORD_SIZE, table_stop=stop)
    if count == 0:
        v.errors.append("no se detectaron registros de jugador")
    if stop != "ID 0":
        v.errors.append(f"la tabla no termina en un ID 0 ({stop}): variante ambigua")
    if bad:
        v.errors.append(f"{len(bad)} registro(s) con nombres no UTF-8 o sin NUL, p. ej. índices {bad[:5]}")
    v.info["tail_blocks_30x140"] = "no verificado"
    v.info["sha1"], v.info["sha256"] = hashlib.sha1(data).hexdigest(), hashlib.sha256(data).hexdigest()
    if count:
        v.info["first_id"], v.info["last_id"] = _u32(data, HEADER_SIZE), _u32(data, HEADER_SIZE + (count - 1) * RECORD_SIZE)
    v.info["variant"] = KNOWN_VARIANTS.get(v.info["sha256"])
    if v.info["variant"] is None:
        v.warnings.append("estructura válida pero SHA-256 no registrado en KNOWN_VARIANTS (archivo editado o variante nueva)")
    return v


class Player:
    """Vista de un registro de 220 bytes. Solo lectura; editar via EditBin.set_*."""
    def __init__(self, eb: "EditBin", index: int):
        self._eb, self.index = eb, index
        self.offset = HEADER_SIZE + index * RECORD_SIZE

    @property
    def raw(self) -> bytes:
        return bytes(self._eb._work[self.offset:self.offset + RECORD_SIZE])

    @property
    def id(self) -> int: return _u32(self._eb._work, self.offset + OFF_ID)
    @property
    def name_jp(self) -> str: return _cstr(self.raw, OFF_NAME_JP, LEN_NAME_JP)
    @property
    def name_latin(self) -> str: return _cstr(self.raw, OFF_NAME_LAT, LEN_NAME_LAT)
    @property
    def shirt_name(self) -> str: return _cstr(self.raw, OFF_SHIRT, SHIRT_LEN)

    def _u16(self, rel): return int.from_bytes(self.raw[rel:rel + 2], "big")
    @property
    def hair_slot(self) -> int: return self._u16(OFF_HAIR)
    @property
    def face_slot(self) -> int: return self._u16(OFF_FACE)
    @property
    def hair_index(self) -> int: return self.hair_slot >> 5
    @property
    def face_index(self) -> int: return self.face_slot >> 5
    @property
    def hair_low_bits(self) -> int: return self.hair_slot & 0x1F
    @property
    def face_low_bits(self) -> int: return self.face_slot & 0x1F

    @property
    def stats_raw(self) -> dict:
        """Bytes crudos (SIN decodificar: la codificación de PS3 no está validada)."""
        r = self.raw
        return {name: r[o] for o, name in STAT_FIELDS}

    @property
    def byte163(self) -> int: return self.raw[163]
    @property
    def byte215(self) -> int: return self.raw[215]

    def raw_fields(self) -> dict:
        r = self.raw
        return {"CallName(112-113)": r[112:114].hex(), "Spacing": r[114], "ActiveCallname": r[115],
                "StrongerFoot": r[116], "Registered": r[117], "Reputation": r[149],
                "GrowthType": r[150], "Height": r[160], "Weight": r[161], "Byte163": r[163],
                "SkinTexture": r[201], "Boot(204-205)": r[204:206].hex(), "SkinColor": r[212],
                "Byte215": r[215], "Byte216": r[216], "Age": r[218]}

    def __repr__(self):
        return f"<Player id={self.id} {self.name_latin!r}>"


class EditBin:
    def __init__(self, data: bytes, path=None):
        self.path = Path(path) if path else None
        self.original = bytes(data)
        self._work = bytearray(data)
        self._touched: list = []
        self.validation = _analyze(self.original)
        self._by_id = None

    @classmethod
    def open(cls, path):
        return cls(Path(path).read_bytes(), path)

    # ---- lectura
    @property
    def count(self) -> int: return self.validation.info.get("count", 0)
    @property
    def players(self): return [Player(self, i) for i in range(self.count)]

    def get(self, player_id: int) -> Player:
        if self._by_id is None:
            self._by_id = {_u32(self.original, HEADER_SIZE + i * RECORD_SIZE): i for i in range(self.count)}
        if player_id not in self._by_id:
            raise KeyError(f"ID {player_id} no existe")
        return Player(self, self._by_id[player_id])

    def search(self, text: str):
        t = text.lower()
        return [p for p in self.players if t in p.name_latin.lower() or t in p.name_jp.lower()
                or t in p.shirt_name.lower()]

    # ---- edición (en memoria)
    def _require_writable(self):
        if not self.validation.ok:
            raise UnsupportedVariantError("variante no reconocida, escritura bloqueada: "
                                          + "; ".join(self.validation.errors))

    def _set_cstr(self, pid, off, ln, text, label, max_bytes=None):
        self._require_writable()
        if "\0" in text:
            raise EditBinError("el texto no puede contener NUL")
        raw = text.encode("utf-8")
        limit = (max_bytes if max_bytes is not None else ln - 1)
        if len(raw) > limit:
            raise EditBinError(f"{label}: {len(raw)} bytes > máximo {limit}")
        p = self.get(pid); a = p.offset + off
        self._work[a:a + ln] = raw + b"\0" * (ln - len(raw))
        self._touched.append((a, a + ln, label))

    def set_name_jp(self, pid, text): self._set_cstr(pid, OFF_NAME_JP, LEN_NAME_JP, text, "NombreJaponés")
    def set_name_latin(self, pid, text): self._set_cstr(pid, OFF_NAME_LAT, LEN_NAME_LAT, text, "NombreLatino")
    def set_shirt_name(self, pid, text): self._set_cstr(pid, OFF_SHIRT, SHIRT_LEN, text, "NombreCamiseta", 15)

    def _set_slot(self, pid, off, index, label, allowed):
        self._require_writable()
        if not 0 <= index <= 0x7FF:
            raise EditBinError(f"{label}: índice {index} fuera de 0..2047")
        if allowed is not None and index not in allowed:
            raise EditBinError(f"{label}: índice {index} no está en la lista de modelos permitidos")
        p = self.get(pid); a = p.offset + off
        old = int.from_bytes(self._work[a:a + 2], "big")
        new = (index << 5) | (old & 0x1F)          # los 5 bits bajos se conservan
        self._work[a:a + 2] = new.to_bytes(2, "big")
        self._touched.append((a, a + 2, label))

    def set_hair_index(self, pid, index, allowed=None): self._set_slot(pid, OFF_HAIR, index, "HairSlot", allowed)
    def set_face_index(self, pid, index, allowed=None): self._set_slot(pid, OFF_FACE, index, "FaceSlot", allowed)

    # ---- guardado
    def build_output(self) -> bytes:
        self._require_writable()
        out = bytearray(self._work)
        out[SIZE_OFF:SIZE_OFF + 4] = (len(out) - 32).to_bytes(4, "big")
        out[CRC_OFF:CRC_OFF + 4] = compute_crc(bytes(out)).to_bytes(4, "big")
        return bytes(out)

    def _verify(self, new: bytes):
        chk = _analyze(new)
        if not chk.ok:
            raise EditBinError("verificación fallida: " + "; ".join(chk.errors))
        if len(new) != len(self.original):
            raise EditBinError("la longitud cambió")
        if chk.info["count"] != self.count:
            raise EditBinError("cambió la cantidad de jugadores")
        allowed = [(s, e) for s, e, _ in self._touched] + [(CRC_OFF, CRC_OFF + 4)]
        for s, e in diff_ranges(self.original, new):
            if not any(s >= a and e <= b for a, b in allowed):
                raise EditBinError(f"cambio inesperado en bytes {s}..{e} {field_at(s)}")

    def save_as(self, out_path, *, backup=True, backup_dir=None) -> SaveReport:
        """Escribe SIEMPRE en un archivo nuevo. Nunca sobrescribe el original ni otro archivo existente."""
        self._require_writable()
        out = Path(out_path)
        if self.path is not None and out.resolve() == self.path.resolve():
            raise EditBinError("no se permite sobrescribir el archivo original")
        if out.exists():
            raise FileExistsError(f"{out} ya existe; elige otro nombre")
        new = self.build_output()
        self._verify(new)
        bpath = None
        if backup and self.path is not None:
            bdir = Path(backup_dir) if backup_dir else self.path.parent
            bpath = bdir / f"{self.path.name}.bak_{time.strftime('%Y%m%d_%H%M%S')}"
            if bpath.exists():
                raise FileExistsError(f"{bpath} ya existe")
            shutil.copy2(self.path, bpath)
        tmp = out.with_name(out.name + ".tmp")
        tmp.write_bytes(new)
        try:
            self._verify(tmp.read_bytes())
        except Exception:
            tmp.unlink(missing_ok=True); raise
        tmp.rename(out)
        return SaveReport(out, bpath, diff_ranges(self.original, new),
                          self.validation.info["crc_stored"], _u32(new, CRC_OFF))
