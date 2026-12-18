import unittest
from decimal import Decimal
from grocery_understanding.quantity_normalizer import (
    convert_quantity, calculate_purchase_quantity
)

class TestConversions(unittest.TestCase):
    def test_kg_to_g(self): self.assertEqual(convert_quantity(2, "kg", "g"), Decimal("2000"))
    def test_g_to_kg(self): self.assertEqual(convert_quantity(500, "g", "kg"), Decimal("0.5"))
    def test_l_to_ml(self): self.assertEqual(convert_quantity(2, "l", "ml"), Decimal("2000"))
    def test_ml_to_l(self): self.assertEqual(convert_quantity(500, "ml", "l"), Decimal("0.5"))
    def test_piece_to_piece(self): self.assertEqual(convert_quantity(6, "piece", "piece"), Decimal("6"))
    def test_mass_volume_incompatible(self):
        with self.assertRaises(ValueError): convert_quantity(1, "kg", "l")
    def test_unknown_unit(self):
        with self.assertRaises(ValueError): convert_quantity(1, "cup", "ml")
    def test_negative_conversion(self):
        with self.assertRaises(ValueError): convert_quantity(-1, "kg", "g")

class TestPurchaseCalculation(unittest.TestCase):
    def test_pantry_deduction(self):
        r = calculate_purchase_quantity(2, "kg", 500, "g")
        self.assertEqual(r["remaining_quantity"], 1.5)
    def test_pantry_exceeds_requirement(self):
        r = calculate_purchase_quantity(500, "g", 1, "kg")
        self.assertEqual(r["remaining_quantity"], 0)
    def test_zero_pantry(self):
        r = calculate_purchase_quantity(1, "kg", 0, "kg")
        self.assertEqual(r["remaining_quantity"], 1)
    def test_pack_rounding(self):
        r = calculate_purchase_quantity(2, "kg", 500, "g", 1, "kg")
        self.assertEqual(r["packs_needed"], 2)
        self.assertEqual(r["purchase_quantity"], 2)
        self.assertEqual(r["excess_quantity"], 0.5)
    def test_exact_pack(self):
        r = calculate_purchase_quantity(1, "kg", 0, "kg", 500, "g")
        self.assertEqual(r["packs_needed"], 2)
    def test_no_pack_info(self):
        r = calculate_purchase_quantity(750, "g")
        self.assertIsNone(r["packs_needed"])
        self.assertEqual(r["purchase_quantity"], 750)
    def test_negative_required(self):
        with self.assertRaises(ValueError): calculate_purchase_quantity(-1, "kg")
    def test_missing_pantry_unit(self):
        with self.assertRaises(ValueError): calculate_purchase_quantity(1, "kg", 2)
    def test_partial_pack_arguments(self):
        with self.assertRaises(ValueError):
            calculate_purchase_quantity(1, "kg", pack_quantity=500)

if __name__ == "__main__":
    unittest.main(verbosity=2)
