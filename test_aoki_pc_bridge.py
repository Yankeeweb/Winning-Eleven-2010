# -*- coding: utf-8 -*-
"""Pruebas sintéticas del puente PS3 <-> Option File; no requieren BIN privados."""
import struct
import unittest

import aoki_pc_bridge as bridge


def make_ps3_record(pid, name):
    r = bytearray(bridge.REC)
    struct.pack_into(">I", r, 0, pid)
    for off, size, value in ((4, 46, "JP"), (50, 46, name), (96, 16, name[:15])):
        b = value.encode("utf-8")
        r[off:off + size] = b + b"\0" * (size - len(b))
    struct.pack_into(">H", r, 164, 0x4A20 + (pid & 0x1F))
    struct.pack_into(">H", r, 166, 0x4820 + (pid & 0x1F))
    return bytes(r)


def make_ps3(ids, total_size=None):
    # total_size es el tamaño total del BIN PS3; permite simular variantes extendidas.
    body = bytearray((total_size or bridge.PC_TOTAL) - bridge.PC_PREFIX)
    body[:4] = bridge.MAGIC
    records = b"".join(make_ps3_record(pid, "P%d" % pid) for pid in ids)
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
            expected = bridge.ps3_to_pc_record(self.ps3[so:so + bridge.REC])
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
        self.assertEqual(struct.unpack_from(">H", restored, so + 164)[0], 0x1234)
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
        self.assertEqual(struct.unpack_from(">H", restored, so + 166)[0], 0x2345)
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
        self.assertGreater(len(extended), bridge.PC_TOTAL - bridge.PC_PREFIX)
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


if __name__ == "__main__":
    unittest.main()
