# -*- coding: utf-8 -*-
"""Pruebas sintéticas del puente PS3 <-> Option File; no requieren BIN privados."""
# Incluye casos de detección automática del modo real de los slots durante exportación.
import struct
import unittest

import aoki_pc_bridge as bridge


def make_ps3_record(pid, name, age_raw=0, nat=0):
    r = bytearray(bridge.REC)
    struct.pack_into(">I", r, 0, pid)
    r[218] = age_raw
    struct.pack_into(">H", r, 216, nat)
    for off, size, value in ((4, 46, "JP"), (50, 46, name), (96, 16, name[:15])):
        b = value.encode("utf-8")
        r[off:off + size] = b + b"\0" * (size - len(b))
    struct.pack_into(">H", r, 164, 0x4A20 + (pid & 0x1F))
    struct.pack_into(">H", r, 166, 0x4820 + (pid & 0x1F))
    return bytes(r)


def make_ps3(ids, total_size=None, extra=None):
    # total_size es el tamaño total del BIN PS3; permite simular variantes extendidas.
    body = bytearray(total_size or (bridge.PC_TOTAL - bridge.PC_PREFIX))
    body[:4] = bridge.MAGIC
    extra = extra or {}
    records = b"".join(make_ps3_record(pid, "P%d" % pid, *extra.get(pid, (0, 0))) for pid in ids)
    start = bridge.PS3_HEADER
    body[start:start + len(records)] = records
    # El siguiente registro queda en cero y termina la tabla.
    struct.pack_into(">I", body, 4, len(body) - 32)
    body[8:12] = bridge.crc32_zeroed(body).to_bytes(4, "big")
    return bytes(body)


def make_pc_template(pc_ids):
    data = bytearray(bridge.PC_TOTAL)
    body = memoryview(data)[bridge.PC_PREFIX:]
    body[:4] = bridge.MAGIC
    struct.pack_into("<I", body, 4, len(body) - 32)
    # El primer registro de 220 bytes (offset absoluto 416) es la ranura vacía.
    for i, pid in enumerate(pc_ids):
        off = bridge._pc_slot_offset(i)
        ps3_record = make_ps3_record(pid, "PC%d" % pid)
        data[off:off + bridge.REC] = bridge.ps3_to_pc_record(ps3_record)
    return bridge.fix_pc_crc(bytes(data))


class TestBridgeMatchesById(unittest.TestCase):
    def setUp(self):
        # PS3 ordena 72, 80, 135; PC los tiene en otro orden y además contiene ID 41.
        self.ps3 = make_ps3([72, 80, 135])
        self.template = make_pc_template([135, 41, 72, 80])

    def test_to_pc_uses_id_not_position(self):
        converted, count = bridge.build_pc_file(self.ps3, self.template)
        self.assertEqual(count, 3)
        index = bridge._pc_id_index(converted)
        for i, pid in enumerate([72, 80, 135]):
            so = bridge._ps3_slot_offset(i)
            expected = bridge.ps3_to_pc_editor_record(self.ps3[so:so + bridge.REC])
            po = index[pid]
            self.assertEqual(converted[po:po + bridge.REC], expected)
        # El jugador exclusivo de la plantilla PC se conserva.
        self.assertIn(41, bridge._pc_id_index(converted))

    def test_roundtrip_without_edits_is_byte_identical(self):
        converted, _ = bridge.build_pc_file(self.ps3, self.template)
        restored, report = bridge.export_to_ps3(self.ps3, converted)
        self.assertEqual(restored, self.ps3)
        self.assertEqual(report["changed"], [])

    def test_export_uses_id_not_position(self):
        converted, _ = bridge.build_pc_file(self.ps3, self.template)
        edited = bytearray(converted)
        off = bridge._pc_id_index(converted)[80]
        text = b"Lucho Nuevo"
        edited[off + 50:off + 96] = text + b"\0" * (46 - len(text))
        edited = bridge.fix_pc_crc(bytes(edited))
        restored, report = bridge.export_to_ps3(self.ps3, edited)
        self.assertEqual(report["changed"], [80])
        ps3_index = {struct.unpack_from(">I", restored, bridge._ps3_slot_offset(i))[0]: i
                     for i in range(3)}
        rec_off = bridge._ps3_slot_offset(ps3_index[80])
        self.assertEqual(restored[rec_off + 50:rec_off + 50 + len(text)], text)
        self.assertEqual(bridge.check_ps3(restored), 3)

    def test_hair_slot_only_preserves_face_slot_big_endian(self):
        converted, _ = bridge.build_pc_file(self.ps3, self.template)
        edited = bytearray(converted)
        off = bridge._pc_id_index(converted)[80]
        old_face = struct.unpack_from(">H", self.ps3, bridge._ps3_slot_offset(1) + 166)[0]
        struct.pack_into("<H", edited, off + 164, 0x1234)
        edited = bridge.fix_pc_crc(bytes(edited))
        restored, report = bridge.export_to_ps3(self.ps3, edited)
        so = bridge._ps3_slot_offset(1)
        self.assertEqual(struct.unpack_from(">H", restored, so + 164)[0], bridge.rotate_pc_slot_to_ps3(0x1234))
        self.assertEqual(struct.unpack_from(">H", restored, so + 166)[0], old_face)
        self.assertEqual(report["changed"], [80])

    def test_face_slot_only_preserves_hair_slot_big_endian(self):
        converted, _ = bridge.build_pc_file(self.ps3, self.template)
        edited = bytearray(converted)
        off = bridge._pc_id_index(converted)[80]
        old_hair = struct.unpack_from(">H", self.ps3, bridge._ps3_slot_offset(1) + 164)[0]
        struct.pack_into("<H", edited, off + 166, 0x2345)
        edited = bridge.fix_pc_crc(bytes(edited))
        restored, report = bridge.export_to_ps3(self.ps3, edited)
        so = bridge._ps3_slot_offset(1)
        self.assertEqual(struct.unpack_from(">H", restored, so + 166)[0], bridge.rotate_pc_slot_to_ps3(0x2345))
        self.assertEqual(struct.unpack_from(">H", restored, so + 164)[0], old_hair)
        self.assertEqual(report["changed"], [80])

    def test_id_missing_after_editor_change_is_rejected(self):
        converted, _ = bridge.build_pc_file(self.ps3, self.template)
        edited = bytearray(converted)
        off = bridge._pc_id_index(converted)[72]
        struct.pack_into("<I", edited, off, 999)
        edited = bridge.fix_pc_crc(bytes(edited))
        with self.assertRaisesRegex(bridge.BridgeError, "no se puede correlacionar"):
            bridge.export_to_ps3(self.ps3, edited)

    def test_duplicate_pc_id_is_rejected(self):
        converted, _ = bridge.build_pc_file(self.ps3, self.template)
        edited = bytearray(converted)
        index = bridge._pc_id_index(converted)
        a, b = index[72], index[80]
        edited[b:b + 4] = edited[a:a + 4]
        edited = bridge.fix_pc_crc(bytes(edited))
        with self.assertRaisesRegex(bridge.BridgeError, "ID duplicado"):
            bridge.export_to_ps3(self.ps3, edited)

    def test_missing_id_in_template_uses_free_slot(self):
        template = make_pc_template([135, 41, 72])
        converted, count = bridge.build_pc_file(self.ps3, template)
        self.assertEqual(count, 3)
        index = bridge._pc_id_index(converted)
        self.assertIn(80, index)
        self.assertIn(41, index)  # el jugador exclusivo de PC se conserva
        restored, report = bridge.export_to_ps3(self.ps3, converted)
        self.assertEqual(restored, self.ps3)
        self.assertEqual(report["changed"], [])

    def test_extended_aoki_sized_bin_can_be_converted(self):
        extended = make_ps3([72, 80, 135], total_size=5632584)
        self.assertEqual(len(extended), 5632584)
        converted, count = bridge.build_pc_file(extended, self.template)
        self.assertEqual(count, 3)
        restored, _ = bridge.export_to_ps3(extended, converted)
        self.assertEqual(restored, extended)

    def test_full_pc_template_reuses_pc_only_slots(self):
        # Plantilla completa: solo ID 72 coincide con PS3; 80 y 135 deben
        # ocupar ranuras de jugadores PC ajenos, sin alterar el ID común.
        pc_ids = [72] + list(range(200000, 200000 + bridge.MAX_PLAYERS - 1))
        template = make_pc_template(pc_ids)
        converted, count = bridge.build_pc_file(self.ps3, template)
        self.assertEqual(count, 3)
        index = bridge._pc_id_index(converted)
        self.assertIn(72, index)
        self.assertIn(80, index)
        self.assertIn(135, index)
        self.assertNotIn(200000 + bridge.MAX_PLAYERS - 2, index)
        self.assertNotIn(200000 + bridge.MAX_PLAYERS - 3, index)
        restored, report = bridge.export_to_ps3(self.ps3, converted)
        self.assertEqual(restored, self.ps3)
        self.assertEqual(report["changed"], [])


class TestViewLayer(unittest.TestCase):
    """Vista del editor: edad/nacionalidad decodificadas y slots con rotación reversible."""

    def setUp(self):
        # ID 72: edad bruta 104 (28 años), nacionalidad 52 (<< 3). ID 80: edad 56 (22), nacionalidad 1040 (desconocida).
        self.extra = {72: (104, 52 << 3), 80: (56, 1040 << 3), 135: (8, 5 << 3)}
        self.ps3 = make_ps3([72, 80, 135], extra=self.extra)
        self.template = make_pc_template([72, 80, 135, 41])
        self.pc, _ = bridge.build_pc_file(self.ps3, self.template)

    def _pc_record(self, data, pid):
        po = bridge._pc_id_index(data)[pid]
        return data[po:po + bridge.REC]

    def test_age_is_decoded_for_the_editor(self):
        rec = self._pc_record(self.pc, 72)
        self.assertEqual(rec[218], 13)                 # 104 >> 3
        self.assertEqual(rec[218] + bridge.AGE_BASE, 28)   # el getter de PC calcula byte + 15

    def test_abe_age_without_view_would_break_nudage(self):
        raw = self.ps3[bridge._ps3_slot_offset(0) + 218]
        self.assertEqual(raw + bridge.AGE_BASE, 119)   # fuera de 0..100: excepción del editor
        self.assertGreater(raw + bridge.AGE_BASE, bridge.NUD_AGE_MAX)
        shown = self._pc_record(self.pc, 72)[218] + bridge.AGE_BASE
        self.assertTrue(bridge.NUD_AGE_MIN <= shown <= bridge.NUD_AGE_MAX)

    def test_nationality_is_decoded(self):
        rec = self._pc_record(self.pc, 72)
        self.assertEqual(struct.unpack_from("<H", rec, 216)[0], 52)

    def test_no_view_conversion_keeps_raw_bytes(self):
        pc, _ = bridge.build_pc_file(self.ps3, self.template, view=False)
        rec = self._pc_record(pc, 72)
        self.assertEqual(rec[218], 104)
        self.assertEqual(rec[216:218], struct.pack(">H", 52 << 3))

    def test_unknown_nationality_is_kept_and_flagged(self):
        names = {52: "JAPAN", 5: "X"}
        rows = {r["player_id"]: r for r in bridge.view_diagnostics(self.ps3, names)}
        self.assertEqual(rows[72]["nationality_name"], "JAPAN")
        self.assertEqual(rows[80]["nationality_id_shown"], 1040)
        self.assertTrue(rows[80]["nationality_name"].startswith("DESCONOCIDO"))
        rec = self._pc_record(self.pc, 80)
        self.assertEqual(struct.unpack_from("<H", rec, 216)[0], 1040)      # valor conservado, sin país inventado
        summary = bridge.summarize_diagnostics(list(rows.values()))
        self.assertEqual(summary["unknown_nationality_ids"], {1040: 1})

    def test_diagnostic_keeps_raw_value(self):
        rows = {r["player_id"]: r for r in bridge.view_diagnostics(self.ps3)}
        self.assertEqual(rows[72]["age_raw_byte"], 104)
        self.assertEqual(rows[72]["age_shown"], 28)
        self.assertEqual(rows[72]["age_without_view"], 119)
        self.assertEqual(rows[72]["nationality_raw_u16"], "0x%04X" % (52 << 3))

    def test_low_bits_are_reported_not_hidden(self):
        ps3 = make_ps3([72], extra={72: (105, (52 << 3) | 1)})
        row = bridge.view_diagnostics(ps3)[0]
        self.assertEqual(row["age_low_bits"], 1)
        self.assertEqual(row["nationality_low_bits"], 1)

    def test_inputs_are_not_modified(self):
        ps3_before, tpl_before = bytes(self.ps3), bytes(self.template)
        pc, _ = bridge.build_pc_file(self.ps3, self.template)
        bridge.export_to_ps3(self.ps3, pc)
        bridge.view_diagnostics(self.ps3)
        self.assertEqual(self.ps3, ps3_before)
        self.assertEqual(self.template, tpl_before)

    def test_roundtrip_without_edits_is_identical(self):
        back, report = bridge.export_to_ps3(self.ps3, self.pc)
        self.assertEqual(back, self.ps3)
        self.assertEqual(report["changed"], [])


    def test_slot_view_rotation_preserves_index_and_low_five_bits(self):
        ps3_slot = 0x4A20
        pc_slot = bridge.rotate_ps3_slot_to_pc(ps3_slot)
        self.assertEqual(pc_slot, 0x0251)
        self.assertEqual(pc_slot & 0x07FF, ps3_slot >> 5)
        self.assertEqual(pc_slot >> 11, ps3_slot & 0x001F)
        self.assertEqual(bridge.rotate_pc_slot_to_ps3(pc_slot), ps3_slot)

    def test_rotation_is_bijective_for_all_u16_values(self):
        for value in range(0x10000):
            self.assertEqual(bridge.rotate_pc_slot_to_ps3(bridge.rotate_ps3_slot_to_pc(value)), value)

    def test_both_slots_are_rotated_in_editor_view(self):
        raw = self.ps3[bridge._ps3_slot_offset(0):bridge._ps3_slot_offset(0) + bridge.REC]
        shown = self._pc_record(self.pc, 72)
        for off in (164, 166):
            ps3_slot = struct.unpack_from(">H", raw, off)[0]
            pc_slot = struct.unpack_from("<H", shown, off)[0]
            self.assertEqual(pc_slot, bridge.rotate_ps3_slot_to_pc(ps3_slot))

    def test_no_view_conversion_keeps_raw_slot_words(self):
        pc, _ = bridge.build_pc_file(self.ps3, self.template, view=False)
        rec = self._pc_record(pc, 72)
        raw = self.ps3[bridge._ps3_slot_offset(0):bridge._ps3_slot_offset(0) + bridge.REC]
        for off in (164, 166):
            self.assertEqual(rec[off:off + 2], raw[off:off + 2][::-1])

    def test_export_detects_raw_view_even_if_export_flag_disagrees(self):
        pc, _ = bridge.build_pc_file(self.ps3, self.template, view=False)
        edited = bytearray(pc)
        po = bridge._pc_id_index(pc)[72]
        original = struct.unpack_from(">H", self.ps3, bridge._ps3_slot_offset(0) + 164)[0]
        rotated_value = bridge.rotate_ps3_slot_to_pc(original)
        struct.pack_into("<H", edited, po + 164, rotated_value)
        edited = bridge.fix_pc_crc(bytes(edited))
        restored, report = bridge.export_to_ps3(self.ps3, edited, view=True)
        so = bridge._ps3_slot_offset(0)
        self.assertEqual(struct.unpack_from(">H", restored, so + 164)[0], rotated_value)
        self.assertEqual(report["changed"], [72])
        bridge.verify_export(self.ps3, restored, report["changed"])

    def test_export_detects_rotated_view_even_if_export_flag_disagrees(self):
        pc, _ = bridge.build_pc_file(self.ps3, self.template, view=True)
        edited = bytearray(pc)
        po = bridge._pc_id_index(pc)[72]
        original = struct.unpack_from(">H", self.ps3, bridge._ps3_slot_offset(0) + 164)[0]
        raw_value = original
        struct.pack_into("<H", edited, po + 164, raw_value)
        edited = bridge.fix_pc_crc(bytes(edited))
        restored, report = bridge.export_to_ps3(self.ps3, edited, view=False)
        so = bridge._ps3_slot_offset(0)
        self.assertEqual(struct.unpack_from(">H", restored, so + 164)[0], bridge.rotate_pc_slot_to_ps3(raw_value))
        self.assertEqual(report["changed"], [72])
        bridge.verify_export(self.ps3, restored, report["changed"])

    def test_view_false_slot_edit_exports_without_rotation(self):
        pc, _ = bridge.build_pc_file(self.ps3, self.template, view=False)
        edited = bytearray(pc)
        po = bridge._pc_id_index(pc)[72]
        hair_value, face_value = 0x1234, 0x5678
        struct.pack_into("<H", edited, po + 164, hair_value)
        struct.pack_into("<H", edited, po + 166, face_value)
        edited = bridge.fix_pc_crc(bytes(edited))
        restored, report = bridge.export_to_ps3(self.ps3, edited, view=False)
        so = bridge._ps3_slot_offset(0)
        self.assertEqual(struct.unpack_from(">H", restored, so + 164)[0], hair_value)
        self.assertEqual(struct.unpack_from(">H", restored, so + 166)[0], face_value)
        self.assertEqual(report["changed"], [72])
        bridge.verify_export(self.ps3, restored, report["changed"])

    def test_editing_both_slots_roundtrips_independently(self):
        edited = bytearray(self.pc)
        po = bridge._pc_id_index(self.pc)[72]
        struct.pack_into("<H", edited, po + 164, 0x1234)
        struct.pack_into("<H", edited, po + 166, 0x5678)
        edited = bridge.fix_pc_crc(bytes(edited))
        restored, report = bridge.export_to_ps3(self.ps3, edited)
        so = bridge._ps3_slot_offset(0)
        self.assertEqual(struct.unpack_from(">H", restored, so + 164)[0], bridge.rotate_pc_slot_to_ps3(0x1234))
        self.assertEqual(struct.unpack_from(">H", restored, so + 166)[0], bridge.rotate_pc_slot_to_ps3(0x5678))
        self.assertEqual(report["changed"], [72])
        bridge.verify_export(self.ps3, restored, report["changed"])

    def test_export_never_writes_age_or_nationality(self):
        po = bridge._pc_id_index(self.pc)[72]
        edited = bytearray(self.pc)
        edited[po + 218] = 20
        struct.pack_into("<H", edited, po + 216, 99)
        edited = bridge.fix_pc_crc(bytes(edited))
        back, report = bridge.export_to_ps3(self.ps3, edited)
        self.assertEqual(back, self.ps3)                       # 0 bytes modificados
        self.assertEqual(report["changed"], [])
        self.assertIn(218, report["ignored"])
        self.assertIn(216, report["ignored"])

    def test_name_export_keeps_original_age_and_nationality(self):
        po = bridge._pc_id_index(self.pc)[72]
        edited = bytearray(self.pc)
        edited[po + 50:po + 53] = b"ABE"
        edited = bridge.fix_pc_crc(bytes(edited))
        back, report = bridge.export_to_ps3(self.ps3, edited)
        so = bridge._ps3_slot_offset(0)
        self.assertEqual(report["changed"], [72])
        self.assertEqual(back[so + 218], 104)                  # edad cruda intacta
        self.assertEqual(back[so + 216:so + 218], self.ps3[so + 216:so + 218])
        bridge.verify_export(self.ps3, back, report["changed"])

    def test_mismatched_view_flag_is_harmless(self):
        # Si el archivo se generó con vista y se exporta con --no-view-conversion, no se escribe nada indebido.
        back, report = bridge.export_to_ps3(self.ps3, self.pc, view=False)
        self.assertEqual(back, self.ps3)
        self.assertIn(218, report["ignored"])


class TestViewRealFiles(unittest.TestCase):
    """Con los archivos reales del repositorio (se omiten si faltan)."""

    @classmethod
    def setUpClass(cls):
        import hashlib
        import os
        here = os.path.dirname(os.path.abspath(__file__))
        cls.bin_path = os.environ.get("WE2010_AOKI_BIN", os.path.join(here, "BLJM60224EEDIT.BIN"))
        cls.tpl_path = os.path.join(here, "PES2010_EDIT.bin")
        cls.ini_path = os.path.join(here, "nationality.ini")
        if not all(os.path.exists(x) for x in (cls.bin_path, cls.tpl_path, cls.ini_path)):
            raise unittest.SkipTest("faltan BLJM60224EEDIT.BIN, PES2010_EDIT.bin o nationality.ini")
        with open(cls.bin_path, "rb") as f:
            cls.ps3 = f.read()
        with open(cls.tpl_path, "rb") as f:
            cls.tpl = f.read()
        cls.names = bridge.load_nationality_names(cls.ini_path)
        cls.sha_before = (hashlib.sha256(cls.ps3).hexdigest(), hashlib.sha256(cls.tpl).hexdigest())
        cls.rows = bridge.view_diagnostics(cls.ps3, cls.names)
        cls.pc, cls.n = bridge.build_pc_file(cls.ps3, cls.tpl)

    def test_age_range_16_44_and_inside_nudage(self):
        s = bridge.summarize_diagnostics(self.rows)
        self.assertEqual((s["age_shown_min"], s["age_shown_max"]), (16, 44))
        self.assertEqual(s["out_of_range_with_view"], 0)
        self.assertGreater(s["out_of_range_without_view"], 0)     # sin la vista, el editor fallaría
        self.assertEqual(s["age_low_bits_nonzero"], 0)

    def test_abe_is_28_and_japan(self):
        row = {r["player_id"]: r for r in self.rows}[72]
        self.assertEqual(row["age_shown"], 28)
        self.assertEqual(row["nationality_name"], "JAPAN")
        po = bridge._pc_id_index(self.pc)[72]
        self.assertEqual(self.pc[po + 218] + bridge.AGE_BASE, 28)
        self.assertEqual(struct.unpack_from("<H", self.pc, po + 216)[0], 52)

    def test_unknown_nationalities_are_identified_and_kept(self):
        s = bridge.summarize_diagnostics(self.rows)
        self.assertEqual(s["unknown_nationality_ids"], {1040: 27, 1141: 23})
        po = bridge._pc_id_index(self.pc)
        for r in self.rows:
            if r["nationality_name"].startswith("DESCONOCIDO"):
                off = po[r["player_id"]]
                self.assertEqual(struct.unpack_from("<H", self.pc, off + 216)[0], r["nationality_id_shown"])

    def test_zero_bytes_modified_and_inputs_untouched(self):
        import hashlib
        back, report = bridge.export_to_ps3(self.ps3, self.pc)
        self.assertEqual(back, self.ps3)
        self.assertEqual(report["changed"], [])
        self.assertEqual((hashlib.sha256(self.ps3).hexdigest(), hashlib.sha256(self.tpl).hexdigest()), self.sha_before)


if __name__ == "__main__":
    unittest.main()
