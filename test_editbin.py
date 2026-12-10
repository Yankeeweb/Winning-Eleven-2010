import os, shutil, struct, tempfile, unittest, zlib
from pathlib import Path
from we2010ps3 import (EditBin, EditBinError, UnsupportedVariantError, compute_crc, diff_ranges,
                       field_at, HEADER_SIZE, RECORD_SIZE, STAT_FIELDS)

SAMPLE = Path(os.environ.get("WE2010_SAMPLE_BIN", "/mnt/user-data/uploads/DATA_166Duplicado.BIN"))


def make_bin(players, tail_zero=112, extra_tail=b"\x07" * 600):
    """BIN sintético: players = [(id, jp, latin, shirt, hair, face)]. Rellena bytes desconocidos con un patrón."""
    body = bytearray()
    for pid, jp, lat, shirt, hair, face in players:
        r = bytearray((pid * 31 + i * 7) % 256 for i in range(RECORD_SIZE))   # patrón detectable
        r[0:4] = pid.to_bytes(4, "big")
        for off, ln, txt in ((4, 46, jp), (50, 46, lat), (96, 16, shirt)):
            b = txt.encode("utf-8"); r[off:off + ln] = b + b"\0" * (ln - len(b))
        r[164:166] = hair.to_bytes(2, "big"); r[166:168] = face.to_bytes(2, "big")
        body += r
    data = bytearray(b"\x01\x00\x0f\x01" + b"\0" * 8 + bytes(range(HEADER_SIZE - 12)))
    data += body + b"\0" * tail_zero + extra_tail
    data[4:8] = (len(data) - 32).to_bytes(4, "big")
    data[8:12] = compute_crc(bytes(data)).to_bytes(4, "big")
    return bytes(data)


P3 = [(72, "阿部 勇樹", "ABE", "ABE", 0x4A20, 0x4A20),
      (80, "ルーチョ", "Lucho", "LUCHO", 0x0480, 0x0481),
      (135, "レオ・フランコ", "Leo Franco", "L.FRANCO", 0x04A3, 0x04A0)]


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def write(self, name, data):
        p = self.tmp / name; p.write_bytes(data); return p


class TestSynthetic(Base):
    def test_lee_jugador_e_id_big_endian(self):
        eb = EditBin(make_bin(P3))
        self.assertTrue(eb.validation.ok, eb.validation.errors)
        p = eb.get(72)
        self.assertEqual((p.id, p.name_latin, p.name_jp, p.shirt_name), (72, "ABE", "阿部 勇樹", "ABE"))
        self.assertEqual(eb.players[0].raw[0:4], b"\x00\x00\x00\x48")

    def test_cantidad_variable_no_fija(self):
        for n in (1, 3, 40):
            pl = [(10 + i, "あ", f"P{i}", f"P{i}", 0x20, 0x20) for i in range(n)]
            eb = EditBin(make_bin(pl))
            self.assertTrue(eb.validation.ok); self.assertEqual(eb.count, n)

    def test_hair_face_big_endian_y_bits_bajos(self):
        eb = EditBin(make_bin(P3))
        lf = eb.get(135)
        self.assertEqual((lf.hair_slot, lf.face_slot), (0x04A3, 0x04A0))
        self.assertEqual((lf.hair_index, lf.hair_low_bits), (0x04A3 >> 5, 3))
        self.assertEqual((lf.face_index, lf.face_low_bits), (0x04A0 >> 5, 0))
        self.assertEqual(eb.get(72).hair_slot, 0x4A20)

    def test_estadisticas_crudas(self):
        p = EditBin(make_bin(P3)).get(72)
        self.assertEqual(len(p.stats_raw), 26)
        self.assertEqual(p.stats_raw["Attack"], p.raw[118]); self.assertEqual(p.stats_raw["GKSkill"], p.raw[143])
        self.assertEqual(STAT_FIELDS[0], (118, "Attack")); self.assertEqual(STAT_FIELDS[-1], (143, "GKSkill"))

    def test_cambia_nombre_solo_ese_campo_y_crc(self):
        src = self.write("EDIT.BIN", make_bin(P3))
        eb = EditBin.open(src)
        eb.set_name_latin(80, "Lucho Gonzalez")
        r = eb.save_as(self.tmp / "salida.BIN", backup_dir=self.tmp)
        new = (self.tmp / "salida.BIN").read_bytes(); old = src.read_bytes()
        # reabrir y validar
        eb2 = EditBin(new); self.assertTrue(eb2.validation.ok)
        self.assertEqual(eb2.get(80).name_latin, "Lucho Gonzalez")
        self.assertEqual(eb2.get(80).shirt_name, "LUCHO")                  # camiseta intacta
        # CRC recalculado y correcto
        self.assertEqual(struct.unpack(">I", new[8:12])[0], compute_crc(new))
        self.assertNotEqual(old[8:12], new[8:12])
        # solo cambió el campo + CRC
        off = HEADER_SIZE + 1 * RECORD_SIZE + 50
        rangos = diff_ranges(old, new)
        for s, e in rangos:
            self.assertTrue((off <= s and e <= off + 46) or (s >= 8 and e <= 12), (s, e))
        # otros jugadores idénticos byte a byte
        for pid in (72, 135):
            self.assertEqual(EditBin(old).get(pid).raw, eb2.get(pid).raw)
        self.assertEqual(old[:8], new[:8]); self.assertEqual(old[12:HEADER_SIZE], new[12:HEADER_SIZE])
        self.assertEqual(r.crc_after, compute_crc(new))

    def test_cambiar_nombre_completo_no_toca_camiseta(self):
        eb = EditBin(make_bin(P3)); eb.set_name_jp(72, "安倍"); eb.set_name_latin(72, "Abe Y.")
        self.assertEqual(eb.get(72).shirt_name, "ABE")

    def test_cola_y_bytes_desconocidos_intactos(self):
        data = make_bin(P3); eb = EditBin(data)
        end = eb.validation.info["table_end"]; eb.set_name_latin(72, "X")
        out = eb.build_output()
        self.assertEqual(out[end:], data[end:])                            # todo lo posterior a la tabla
        a, b = data[HEADER_SIZE:HEADER_SIZE + RECORD_SIZE], out[HEADER_SIZE:HEADER_SIZE + RECORD_SIZE]
        for i in range(RECORD_SIZE):
            if not 50 <= i < 96: self.assertEqual(a[i], b[i], i)

    def test_hair_face_conserva_bits_bajos(self):
        eb = EditBin(make_bin(P3)); eb.set_hair_index(135, 600); eb.set_face_index(135, 601)
        p = eb.get(135)
        self.assertEqual(p.hair_slot, (600 << 5) | 3); self.assertEqual(p.face_slot, (601 << 5) | 0)
        out = EditBin(eb.build_output()); self.assertTrue(out.validation.ok)
        self.assertEqual(out.get(135).hair_slot & 0x1F, 3)

    def test_indice_fuera_de_lista_o_rango(self):
        eb = EditBin(make_bin(P3))
        with self.assertRaises(EditBinError): eb.set_hair_index(72, 5000)
        with self.assertRaises(EditBinError): eb.set_face_index(72, 10, allowed={1, 2, 3})

    def test_validaciones_de_texto(self):
        eb = EditBin(make_bin(P3))
        with self.assertRaises(EditBinError): eb.set_name_latin(72, "A" * 46)   # 46 B no cabe con NUL
        eb.set_name_latin(72, "A" * 45)
        with self.assertRaises(EditBinError): eb.set_shirt_name(72, "B" * 16)
        with self.assertRaises(EditBinError): eb.set_name_jp(72, "a\0b")
        with self.assertRaises(KeyError): eb.get(999999)

    def test_variantes_no_reconocidas_bloquean_escritura(self):
        good = make_bin(P3)
        casos = {}
        b = bytearray(good); b[10] ^= 1; casos["crc"] = bytes(b)
        b = bytearray(good); b[7] ^= 1; casos["tamaño"] = bytes(b)
        casos["truncado"] = good[:HEADER_SIZE + 100]
        casos["sin_jugadores"] = good[:HEADER_SIZE] + b"\0" * 500
        for nombre, data in casos.items():
            with self.subTest(nombre):
                eb = EditBin(data); self.assertFalse(eb.validation.ok)
                with self.assertRaises(UnsupportedVariantError): eb.set_name_latin(72, "X") if nombre != "sin_jugadores" else eb._require_writable()
                with self.assertRaises(UnsupportedVariantError): eb.save_as(self.tmp / f"{nombre}.BIN")
                self.assertFalse((self.tmp / f"{nombre}.BIN").exists())

    def test_tabla_ambigua_se_rechaza(self):
        d = bytearray(make_bin(P3)); pos = HEADER_SIZE + 3 * RECORD_SIZE
        d[pos:pos + 4] = (5).to_bytes(4, "big")                              # ID menor que el anterior
        d[4:8] = (len(d) - 32).to_bytes(4, "big"); d[8:12] = compute_crc(bytes(d)).to_bytes(4, "big")
        self.assertFalse(EditBin(bytes(d)).validation.ok)

    def test_nunca_sobrescribe_original(self):
        src = self.write("EDIT.BIN", make_bin(P3)); orig = src.read_bytes()
        eb = EditBin.open(src); eb.set_name_latin(72, "Z")
        with self.assertRaises(EditBinError): eb.save_as(src)
        existente = self.write("ya.BIN", b"x")
        with self.assertRaises(FileExistsError): eb.save_as(existente)
        self.assertEqual(src.read_bytes(), orig); self.assertEqual(existente.read_bytes(), b"x")

    def test_copia_de_seguridad(self):
        src = self.write("EDIT.BIN", make_bin(P3)); eb = EditBin.open(src); eb.set_name_latin(72, "Q")
        r = eb.save_as(self.tmp / "out.BIN", backup_dir=self.tmp)
        self.assertTrue(r.backup_path.exists()); self.assertEqual(r.backup_path.read_bytes(), src.read_bytes())

    def test_crc_independiente(self):
        data = make_bin(P3); z = bytearray(data); z[8:12] = b"\0\0\0\0"
        self.assertEqual(compute_crc(data), zlib.crc32(bytes(z)) & 0xFFFFFFFF)
        self.assertEqual(struct.unpack(">I", data[4:8])[0], len(data) - 32)

    def test_field_at(self):
        self.assertEqual(field_at(HEADER_SIZE + 2 * RECORD_SIZE + 164), (2, "HairSlot"))
        self.assertEqual(field_at(8), (None, "cabecera"))


@unittest.skipUnless(SAMPLE.exists(), "BIN de muestra no disponible")
class TestMuestraReal(Base):
    def test_valida_y_lee_abe(self):
        eb = EditBin.open(SAMPLE)
        self.assertTrue(eb.validation.ok, eb.validation.errors)
        self.assertEqual(eb.count, 6743)
        self.assertEqual(eb.validation.info["crc_stored"], eb.validation.info["crc_computed"])
        p = eb.players[0]
        self.assertEqual((p.id, p.name_latin, p.name_jp), (72, "ABE", "阿部 勇樹"))
        self.assertEqual((p.hair_slot, p.face_slot), (0x4A20, 0x4A20))
        ids = [q.id for q in eb.players]; self.assertEqual(ids, sorted(set(ids)))

    def test_huella_de_variante_y_ultimos_ids(self):
        v = EditBin.open(SAMPLE).validation
        self.assertEqual((v.info["first_id"], v.info["last_id"]), (72, 106567))
        if v.info["sha256"].startswith("6e85a6cf"):
            self.assertIn("DATA_166Duplicado", v.info["variant"])

    def test_registros_6679_a_6743_son_jugadores_validos(self):
        """Conciliación 6.678 / 6.743: los 65 registros tras 0x166BE4 son jugadores distintos con IDs crecientes."""
        eb = EditBin.open(SAMPLE); ps = eb.players
        self.assertEqual(HEADER_SIZE + 6678 * RECORD_SIZE, 0x166BE4)
        extra = ps[6678:]
        self.assertEqual(len(extra), 65)
        self.assertEqual(len({p.raw for p in ps}), len(ps))                 # ninguno duplicado byte a byte
        self.assertGreater(extra[0].id, ps[6677].id)

    def test_edicion_real_sobre_copia(self):
        src = self.tmp / "DATA_166.BIN"; shutil.copy(SAMPLE, src); original = src.read_bytes()
        eb = EditBin.open(src)
        eb.set_name_latin(72, "ABE Yuki"); eb.set_hair_index(72, 700)
        r = eb.save_as(self.tmp / "salida.BIN", backup_dir=self.tmp)
        new = (self.tmp / "salida.BIN").read_bytes()
        eb2 = EditBin(new); self.assertTrue(eb2.validation.ok); self.assertEqual(eb2.count, 6743)
        self.assertEqual(eb2.get(72).name_latin, "ABE Yuki")
        self.assertEqual(eb2.get(72).hair_slot, (700 << 5) | 0); self.assertEqual(eb2.get(72).face_slot, 0x4A20)
        campos = {field_at(s)[1] for s, e in diff_ranges(original, new)}
        self.assertEqual(campos, {"cabecera", "NombreLatino", "HairSlot"})
        self.assertEqual(src.read_bytes(), original)
        end = eb.validation.info["table_end"]; self.assertEqual(new[end:], original[end:])
        # todos los demás jugadores idénticos
        a = EditBin(original)
        for pa, pb in zip(a.players[1:], eb2.players[1:]): self.assertEqual(pa.raw, pb.raw)

    def test_todos_los_registros_decodifican(self):
        eb = EditBin.open(SAMPLE)
        for p in eb.players: p.name_jp, p.name_latin, p.shirt_name        # no debe lanzar
        self.assertEqual(max(len(p.name_latin.encode()) for p in eb.players) <= 45, True)


if __name__ == "__main__":
    unittest.main()
