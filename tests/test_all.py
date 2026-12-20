import numpy as np, pytest
from streamlit.testing.v1 import AppTest
from src.protocol import run_bb84, transmit, simulator
from src.encryption import xor_otp

def test_states_same_and_wrong_basis():
    rng = np.random.default_rng(1); bits = rng.integers(0, 2, 2000)
    for basis in (0, 1):
        b = np.full(2000, basis)
        assert (transmit(bits, b, b, simulator(), rng) == bits).all()
        assert .45 < np.mean(transmit(bits, b, 1-b, simulator(), rng) == bits) < .55

def test_ideal():
    r = run_bb84()
    assert r["qber"] == 0 and r["agreement"] == 1 and len(r["key"]) > 0
    assert r["sifted"] == r["match"].sum()

def test_full_eve_aborts():
    r = run_bb84(4096, eve=1)
    assert .21 < r["qber"] < .29 and len(r["key"]) == 0 and r["status"].startswith("ABORT")

def test_noise_is_corrected():
    r = run_bb84(depol=.02, readout=.02)
    assert 0 < r["qber"] < .11 and len(r["key"]) > 0

def test_otp():
    key = np.random.default_rng(0).integers(0, 2, 80)
    assert xor_otp(xor_otp(b"hi there", key), key) == b"hi there"
    with pytest.raises(ValueError): xor_otp(b"a much longer message", key)

@pytest.mark.parametrize("bad", [dict(n=2), dict(eve=2), dict(sample=0), dict(depol=-1)])
def test_invalid(bad):
    with pytest.raises(ValueError): run_bb84(**bad)

def test_app_loads():
    at = AppTest.from_file("../app.py", default_timeout=60).run()
    assert not at.exception
