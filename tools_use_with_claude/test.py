"""
Test suite for the calculate_pi() function from main.py

This test module verifies that the pi calculation method is working correctly
by comparing calculated values against known pi values and testing various
input parameters.

Tests isn't not passing.
"""

import unittest
import math
from decimal import Decimal
from main import calculate_pi, greeting


class TestCalculatePi(unittest.TestCase):
    """Test cases for the calculate_pi function"""

    def test_calculate_pi_default_digits(self):
        """Test calculate_pi with default number of digits (5)"""
        result = calculate_pi()
        # Expected: 3.14159 (5 decimal places)
        expected = 3.14159
        self.assertEqual(result, expected, f"Expected {expected}, got {result}")

    def test_calculate_pi_1_digit(self):
        """Test calculate_pi with 1 decimal digit"""
        result = calculate_pi(digits=1)
        # Expected: 3.1
        expected = 3.1
        self.assertEqual(result, expected, f"Expected {expected}, got {result}")

    def test_calculate_pi_10_digits(self):
        """Test calculate_pi with 10 decimal digits"""
        result = calculate_pi(digits=10)
        # Expected: 3.1415926536 (10 decimal places, rounded)
        # Comparing with known value of pi
        expected_pi = 3.1415926536
        self.assertAlmostEqual(result, expected_pi, places=9, 
                              msg=f"Pi calculation with 10 digits: {result}")

    def test_calculate_pi_returns_float(self):
        """Test that calculate_pi returns a float"""
        result = calculate_pi(digits=5)
        self.assertIsInstance(result, (float, Decimal), 
                             f"Expected float or Decimal, got {type(result)}")

    def test_calculate_pi_accuracy(self):
        """Test that calculated pi is close to actual pi value"""
        result = calculate_pi(digits=5)
        actual_pi = math.pi
        # Should be within 0.001 of actual pi
        self.assertAlmostEqual(result, actual_pi, places=3,
                              msg=f"Calculated pi {result} differs from math.pi {actual_pi}")

    def test_calculate_pi_different_precisions(self):
        """Test calculate_pi with various precision levels"""
        precisions = [1, 3, 5, 7, 10]
        for precision in precisions:
            result = calculate_pi(digits=precision)
            self.assertIsNotNone(result, f"Failed for precision {precision}")
            self.assertGreater(result, 3.0, f"Pi should be > 3 (got {result})")
            self.assertLess(result, 3.3, f"Pi should be < 3.3 (got {result})")

    def test_calculate_pi_positive_result(self):
        """Test that calculate_pi always returns a positive number"""
        result = calculate_pi(digits=5)
        self.assertGreater(result, 0, "Pi should be positive")

    def test_calculate_pi_reasonable_range(self):
        """Test that calculate_pi returns a value in a reasonable range"""
        result = calculate_pi(digits=5)
        self.assertGreaterEqual(result, 3.14, "Pi should be >= 3.14")
        self.assertLessEqual(result, 3.15, "Pi should be <= 3.15")

    def test_calculate_pi_increases_with_precision(self):
        """Test that higher precision might reveal more accurate pi digits"""
        result_5 = calculate_pi(digits=5)
        result_10 = calculate_pi(digits=10)
        # Both should be close to pi
        self.assertAlmostEqual(result_5, result_10, places=4,
                              msg="Results with different precisions should be close")

    def test_greeting_function_exists(self):
        """Test that the greeting function exists and can be called"""
        try:
            greeting()  # Should not raise an exception
        except Exception as e:
            self.fail(f"greeting() raised {type(e).__name__}: {e}")


class TestPiCalculationProperties(unittest.TestCase):
    """Test mathematical properties of pi calculation"""

    def test_pi_approximation_quality(self):
        """Test that the pi calculation provides good approximations"""
        # For digits=5, we expect 3.14159
        result = calculate_pi(digits=5)
        
        # Check that it's a reasonable approximation
        # pi ≈ 3.14159265358979...
        # So with 5 digits, we should get 3.14159
        self.assertTrue(3.14158 < result < 3.14160,
                       f"Pi approximation {result} is not in expected range")

    def test_pi_matches_math_module(self):
        """Test that calculated pi is very close to math.pi"""
        result = calculate_pi(digits=5)
        expected = round(math.pi, 5)
        self.assertEqual(result, expected,
                        f"Calculated {result} != math.pi rounded {expected}")


if __name__ == '__main__':
    # Run the tests with verbose output
    unittest.main(verbosity=2)
