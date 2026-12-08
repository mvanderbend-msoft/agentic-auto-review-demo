import pytest

from src.pricing import apply_discount, subtotal


def test_subtotal():
    assert subtotal([(2.5, 2), (1.0, 3)]) == 8.0


def test_subtotal_empty():
    assert subtotal([]) == 0


def test_apply_discount():
    assert apply_discount(100, 15) == 85.0


def test_apply_discount_rejects_invalid_percent():
    with pytest.raises(ValueError):
        apply_discount(100, 120)


def test_apply_discount_zero_percent():
    assert apply_discount(80, 0) == 80.0

