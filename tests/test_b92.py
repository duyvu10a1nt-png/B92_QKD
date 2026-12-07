# tests/test_b92.py
import os
import sys

sys.path.insert(0, os.path.abspath("."))
from src.qkd_core import simulate_b92, simulate_bb84


def test_b92_ideal_channel():
    res = simulate_b92(num_bits=2000, f_eve=0.0, p_depol=0.0, seed=1)
    assert res["qber"] == 0.0
    assert 21.0 <= res["sift_rate"] <= 29.0  # Lý thuyết 25%


def test_bb84_ideal_channel():
    res = simulate_bb84(num_bits=2000, f_eve=0.0, p_depol=0.0, seed=2)
    assert res["qber"] == 0.0
    assert 46.0 <= res["sift_rate"] <= 54.0  # Lý thuyết 50%


def test_b92_full_intercept_resend():
    res = simulate_b92(num_bits=3000, f_eve=1.0, p_depol=0.0, seed=3)
    assert 34.0 <= res["sift_rate"] <= 41.0  # Lý thuyết 37.5%
    assert 29.0 <= res["qber"] <= 37.5       # Lý thuyết 33.33%


def test_bb84_full_intercept_resend():
    res = simulate_bb84(num_bits=3000, f_eve=1.0, p_depol=0.0, seed=4)
    assert 46.0 <= res["sift_rate"] <= 54.0  # Lý thuyết 50.0%
    assert 21.0 <= res["qber"] <= 29.0       # Lý thuyết 25.0%


def test_b92_depolarizing_noise():
    p = 0.06
    res = simulate_b92(num_bits=4000, f_eve=0.0, p_depol=p, seed=5)
    expected_qber = (p / (1 + p)) * 100.0    # ~5.66%
    assert abs(res["qber"] - expected_qber) < 2.5