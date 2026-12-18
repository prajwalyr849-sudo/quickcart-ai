#!/usr/bin/env python
"""Integration tests for the Grocery Understanding module."""
import sys
sys.path.insert(0, r"C:\Users\prajw\Projects\quickcart-ai\backend")

from app.grocery_understanding.schemas import NormalizeRequest, NormalizeResponse
from app.grocery_understanding.quantity_normalizer import calculate_purchase_quantity, convert_quantity


# Test 1: Unit conversions
def test_unit_conversions_kg_to_g():
    assert convert_quantity(2, "kg", "g") == 2000


def test_unit_conversions_g_to_kg():
    assert convert_quantity(500, "g", "kg") == 0.5


def test_unit_conversions_l_to_ml():
    assert convert_quantity(2, "l", "ml") == 2000


def test_unit_conversions_ml_to_l():
    assert convert_quantity(500, "ml", "l") == 0.5


def test_unit_conversions_piece_to_piece():
    assert convert_quantity(6, "piece", "piece") == 6


# Test 2: Pantry stock deduction
def test_pantry_deduction_full():
    r = calculate_purchase_quantity(2, "kg", 500, "g")
    assert r["remaining_quantity"] == 1.5
    assert r["pantry_quantity"] == 0.5


def test_pantry_deduction_exceeds():
    r = calculate_purchase_quantity(500, "g", 1, "kg")
    assert r["remaining_quantity"] == 0


def test_pantry_deduction_zero():
    r = calculate_purchase_quantity(1, "kg", 0, "kg")
    assert r["remaining_quantity"] == 1


# Test 3: Pack rounding
def test_pack_rounding_basic():
    r = calculate_purchase_quantity(2, "kg", 500, "g", 1, "kg")
    assert r["packs_needed"] == 2
    assert r["purchase_quantity"] == 2.0
    assert r["excess_quantity"] == 0.5


def test_pack_rounding_no_pantry():
    r = calculate_purchase_quantity(1, "kg", 0, "kg", 500, "g")
    assert r["packs_needed"] == 2


def test_pack_rounding_no_packs():
    r = calculate_purchase_quantity(750, "g")
    assert r["packs_needed"] is None
    assert r["purchase_quantity"] == 750


# Test 4: Error handling
def test_error_negative_quantity():
    try:
        calculate_purchase_quantity(-1, "kg")
        assert False
    except ValueError:
        pass


def test_error_missing_pantry_unit():
    try:
        calculate_purchase_quantity(1, "kg", 2)
        assert False
    except ValueError:
        pass


def test_error_missing_pack_unit():
    try:
        calculate_purchase_quantity(1, "kg", pack_quantity=500)
        assert False
    except ValueError:
        pass


def test_error_zero_pack():
    try:
        calculate_purchase_quantity(1, "kg", pack_quantity=0)
        assert False
    except ValueError:
        pass


# Test 5: Schema validation
def test_schema_valid_request():
    req = NormalizeRequest(
        item_name="Rice",
        required_quantity=2,
        required_unit="kg",
        pantry_quantity=500,
        pantry_unit="g",
        pack_quantity=1,
        pack_unit="kg",
    )
    assert req.item_name == "Rice"


def test_schema_pack_quantity_without_unit():
    try:
        NormalizeRequest(
            item_name="Rice",
            required_quantity=2,
            required_unit="kg",
            pack_quantity=1,
        )
        assert False
    except Exception:
        pass


def test_schema_incompatible_units():
    try:
        calculate_purchase_quantity(1, "kg", pantry_quantity=1, pantry_unit="l")
        assert False
    except ValueError:
        pass


if __name__ == "__main__":
    import unittest
    loader = unittest.TestLoader()
    suite = loader.loadTestsFromModule(__import__(__name__))
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)