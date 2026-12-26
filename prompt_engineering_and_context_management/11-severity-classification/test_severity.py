import unittest
from severity import build_classification, validate_classification


class SeverityTests(unittest.TestCase):
    def valid(self, severity="low", needs_review=False):
        return build_classification(severity, "Example finding", "Concrete evidence", "Evidence meets the stated criteria.", needs_review)

    def test_all_severity_levels(self):
        for level in ("critical", "high", "medium", "low"):
            with self.subTest(level=level):
                self.assertEqual(self.valid(level)["severity"], level)

    def test_needs_review_case(self):
        self.assertTrue(self.valid("high", True)["needs_review"])

    def test_invalid_severity(self):
        with self.assertRaises(ValueError): self.valid("urgent")

    def test_missing_required_field(self):
        with self.assertRaises(ValueError):
            validate_classification({"severity": "high", "finding": "Mismatch", "evidence": "Evidence", "rationale": "Reason"})

    def test_empty_finding(self):
        with self.assertRaises(ValueError):
            build_classification("low", "", "Evidence", "Reason")

    def test_extra_property(self):
        result = self.valid()
        result["confidence"] = 0.99
        with self.assertRaises(ValueError): validate_classification(result)

    def test_wrong_review_type(self):
        result = self.valid()
        result["needs_review"] = "yes"
        with self.assertRaises(ValueError): validate_classification(result)


if __name__ == "__main__":
    unittest.main(verbosity=2)
