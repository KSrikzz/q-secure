import numpy as np

def xor_otp(data: bytes, key) -> bytes:
    """One-Time Pad; the same call encrypts and decrypts."""
    need = len(data) * 8
    if len(key) < need:
        raise ValueError(f"need {need} key bits, have {len(key)}")
    pad = np.packbits(np.array(key[:need], dtype=np.uint8))
    return bytes(np.frombuffer(data, np.uint8) ^ pad)
