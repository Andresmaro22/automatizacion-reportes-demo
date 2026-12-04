import json
import unittest
from io import StringIO

from reportes import DEMO, report


class ReportTests(unittest.TestCase):
    def test_sample_and_privacy(self):
        result = report(StringIO(DEMO))
        self.assertEqual(result["calidad"], {"validas": 4, "duplicadas": 1, "rechazadas": 1})
        january_web = next(row for row in result["resumen"]
                           if (row["frecuencia"], row["periodo"], row["canal"])
                           == ("mensual", "2026-01", "web"))
        self.assertEqual(january_web["transacciones"], 2)
        self.assertEqual(january_web["ventas"], "130.00")
        self.assertNotIn("C001", json.dumps(result))

    def test_required_columns(self):
        with self.assertRaises(ValueError):
            report(StringIO("id,fecha\n1,2026-01-01\n"))

    def test_conflicting_duplicate(self):
        csv = "id,fecha,cliente,canal,importe\n1,2026-01-01,C01,web,5\n1,2026-01-01,C01,web,6\n"
        self.assertEqual(report(StringIO(csv))["calidad"],
                         {"validas": 1, "duplicadas": 0, "rechazadas": 1})
