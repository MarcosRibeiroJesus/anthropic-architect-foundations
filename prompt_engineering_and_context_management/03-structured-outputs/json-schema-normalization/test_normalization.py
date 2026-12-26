import json
import unittest
from pathlib import Path
from normalization import normalize_invoice, validate_invoice

HERE = Path(__file__).resolve().parent
SCHEMA = json.loads((HERE / "schema.json").read_text(encoding="utf-8"))


class InvoiceTests(unittest.TestCase):
    def process(self, payload):
        result = normalize_invoice(payload)
        validate_invoice(result, SCHEMA)
        return result

    def test_success_brazilian_formats(self):
        self.assertEqual(self.process({"invoice_date": "26/12/2026", "email": " CUSTOMER@EXAMPLE.COM ", "total": "R$ 1.234,56"}), {"invoice_date": "2026-12-26", "email": "customer@example.com", "total": 1234.56})

    def test_missing_values_are_null(self):
        self.assertEqual(self.process({}), {"invoice_date": None, "email": None, "total": None})

    def test_blank_values_are_null(self):
        self.assertTrue(all(v is None for v in self.process({"invoice_date": " ", "email": "", "total": " "}).values()))

    def test_zero_total_is_valid(self):
        self.assertEqual(self.process({"invoice_date": None, "email": None, "total": 0})["total"], 0)

    def test_invalid_calendar_date(self):
        with self.assertRaises(ValueError): self.process({"invoice_date": "31/02/2026", "email": "a@example.com", "total": 10})

    def test_invalid_email(self):
        with self.assertRaises(ValueError): self.process({"invoice_date": None, "email": "bad-email", "total": 10})

    def test_negative_total(self):
        with self.assertRaises(ValueError): self.process({"invoice_date": None, "email": None, "total": -1})

    def test_boolean_total(self):
        with self.assertRaises(ValueError): self.process({"invoice_date": None, "email": None, "total": True})

    def test_nan_total(self):
        with self.assertRaises(ValueError): self.process({"invoice_date": None, "email": None, "total": float("nan")})

    def test_unexpected_property(self):
        with self.assertRaises(ValueError): self.process({"invoice_date": None, "email": None, "total": None, "currency": "BRL"})

    def test_non_object_input(self):
        with self.assertRaises(ValueError): self.process("not an object")


if __name__ == "__main__":
    unittest.main(verbosity=2)
