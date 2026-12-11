import os, unittest
from pathlib import Path
from we2010ps3 import read_teams, find_team_table, EditBinError, TEAM_RECORD_SIZE

SAMPLE = Path(os.environ.get("WE2010_SAMPLE_BIN", "/mnt/user-data/uploads/DATA_166Duplicado.BIN"))
R = TEAM_RECORD_SIZE


def make_team(name, abbrev, tid, id3=None, stadium=1):
    r = bytearray(R)
    for k in range(16):
        b = name.encode(); r[k * 70:k * 70 + len(b)] = b
    r[1120:1120 + len(abbrev)] = abbrev.encode()
    for off, v in ((1124, tid), (1126, tid), (1136, id3 if id3 is not None else tid)):
        r[off:off + 2] = v.to_bytes(2, "big")
    r[1128:1130] = (0x09D1).to_bytes(2, "big"); r[1134] = stadium
    return bytes(r)


class TestSintetico(unittest.TestCase):
    def blob(self, n=30, pre=777, post=900):
        teams = [make_team(f"TEAM {i}", f"T{i:02d}", 100 + i) for i in range(n)]
        return b"\x55" * pre + b"".join(teams) + b"\0" * post, pre

    def test_detecta_inicio_y_cantidad_con_desfase_arbitrario(self):
        data, pre = self.blob()
        self.assertEqual(find_team_table(data), (pre, 30))

    def test_campos_big_endian(self):
        data, pre = self.blob()
        t = read_teams(data)[5]
        self.assertEqual((t.name, t.abbrev, t.team_id, t.logo_id, t.id3, t.stadium), ("TEAM 5", "T05", 105, 105, 105, 1))
        self.assertEqual(t.colors[0], 0x09D1); self.assertEqual(len(t.names), 16)

    def test_sin_tabla_lanza_error(self):
        with self.assertRaises(EditBinError): find_team_table(b"\0" * 20000)


@unittest.skipUnless(SAMPLE.exists(), "BIN de muestra no disponible")
class TestMuestra(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = SAMPLE.read_bytes(); cls.t = read_teams(cls.data)
        cls.by = {}
        for x in cls.t: cls.by.setdefault(x.team_id, []).append(x)

    def test_tabla(self):
        self.assertEqual(find_team_table(self.data), (0x2E11E0, 343))
        self.assertEqual((self.t[0].name, self.t[-1].name), ("AUSTRIA", "EDIT PLAYERS"))

    def test_pares_catalogo_alternativo(self):
        for cat, alt, abbr in ((109, 3009, "RMA"), (100, 3000, "MCU"), (108, 3018, "BAR")):
            a, b = self.by[cat][0], self.by[alt][0]
            self.assertEqual((a.name, a.abbrev), (b.name, b.abbrev)); self.assertEqual(a.abbrev, abbr)
            self.assertEqual(a.names[5], b.names[5])          # japonés igual
            self.assertNotEqual(a.names[6], b.names[6])       # coreano distinto
            self.assertEqual(b.names[6], b.name)                # sustituido por el nombre latino

    def test_ids_repetidos_y_id3(self):
        self.assertEqual(len(self.by[52]), 2); self.assertEqual(len(self.by[1709]), 5)
        self.assertEqual(sorted(x.id3 for x in self.by[1709]), [1709, 1710, 1711, 1712, 1713])
        self.assertEqual(len({(x.team_id, x.id3) for x in self.t}), 343)   # (ID, ID3) es único

    def test_equipos_ocultos_presentes(self):
        nombres = {x.name for x in self.t}
        for n in ("TEAM A", "TRAINING12", "MASTERLEAGUE HIDE5", "ML REBORN", "C11", "ROOKIE", "FREE AGENT"):
            self.assertIn(n, nombres)

    def test_texto_valido(self):
        for x in self.t:
            self.assertTrue(x.name and "\ufffd" not in "".join(x.names), x.slot)


if __name__ == "__main__":
    unittest.main()
