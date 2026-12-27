import unittest
from pkg.calculator import Calculator

class ArithmeticChecks(unittest.TestCase):
    def setUp(self):
        self.engine = Calculator()
    def test_plus(self): self.assertEqual(self.engine.evaluate("12 + 7"),19)
    def test_minus(self): self.assertEqual(self.engine.evaluate("11 - 6"),5)
    def test_times(self): self.assertEqual(self.engine.evaluate("4 * 8"),32)
    def test_division(self): self.assertEqual(self.engine.evaluate("15 / 6"),2.5)
    def test_precedence(self): self.assertEqual(self.engine.evaluate("3 + 7 * 2"),17)
    def test_left_association(self): self.assertEqual(self.engine.evaluate("20 - 4 - 6"),10)
    def test_empty(self): self.assertIsNone(self.engine.evaluate(" "))
    def test_nonoperator(self):
        with self.assertRaises(ValueError): self.engine.evaluate("1 ? 2")
    def test_missing_operand(self):
        with self.assertRaises(ValueError): self.engine.evaluate("7 *")
if __name__ == "__main__":
    unittest.main()
