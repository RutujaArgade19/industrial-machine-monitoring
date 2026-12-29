import unittest
from model import metrics, validate


class Checks(unittest.TestCase):
    def test_validation(self):
        row = dict(ts=100, temperature=70, power=10, vibration=2, running=1, units=5, rejects=1)
        self.assertIsNone(validate("CNC-001", row, 100, 0))
        for change in (dict(ts=1), dict(temperature=999), dict(units=None),
                       dict(power=float("nan")), dict(running=0), dict(rejects=6)):
            self.assertTrue(validate("CNC-001", row | change, 100, 0))
        self.assertTrue(validate("CNC-001", row, 100, 100))
        self.assertTrue(validate("unknown", row, 100, 0))

    def test_kpis(self):
        rows = [dict(units=5, rejects=1, running=1), dict(units=0, rejects=0, running=0)]
        self.assertEqual(metrics(rows, 5), dict(oee=40, availability=50, downtime=5, output=5, defect=20))
