"""BB84 engine: Qiskit circuits -> sifting -> QBER -> reconciliation -> privacy amplification."""
import hashlib
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error

THRESHOLD = 0.11

def circuit(bit: int, prep: int, meas: int) -> QuantumCircuit:
    """Basis 0=Z, 1=X. X gate encodes 1; H enters/leaves the X basis; id marks the channel."""
    qc = QuantumCircuit(1, 1)
    if bit: qc.x(0)
    if prep: qc.h(0)
    qc.id(0)
    if meas: qc.h(0)
    qc.measure(0, 0)
    return qc

def simulator(depol: float = 0.0, readout: float = 0.0) -> AerSimulator:
    if not (0 <= depol <= 1 and 0 <= readout <= 1):
        raise ValueError("noise must be between 0 and 1")
    nm = NoiseModel()
    if depol: nm.add_all_qubit_quantum_error(depolarizing_error(depol, 1), ["id"])
    if readout:
        nm.add_all_qubit_readout_error(ReadoutError([[1-readout, readout], [readout, 1-readout]]))
    return AerSimulator(noise_model=nm)

def transmit(bits, prep, meas, sim, rng) -> np.ndarray:
    """Run real circuits, grouping identical ones into one multi-shot job."""
    out = np.zeros(len(bits), dtype=int)
    for b in (0, 1):
        for p in (0, 1):
            for m in (0, 1):
                idx = np.where((bits == b) & (prep == p) & (meas == m))[0]
                if len(idx):
                    qc = transpile(circuit(b, p, m), sim, optimization_level=0)
                    job = sim.run(qc, shots=len(idx), memory=True, seed_simulator=int(rng.integers(2**31)))
                    out[idx] = [int(x) for x in job.result().get_memory()]
    return out

def h2(q: float) -> float:
    return 0.0 if q <= 0 or q >= 1 else float(-q*np.log2(q) - (1-q)*np.log2(1-q))

def reconcile(a, b, q, rng):
    """Simplified Cascade: shuffled block parities + binary search. Returns (bob_key, leaked_bits)."""
    b, n, leaked = b.copy(), len(a), 0
    size = max(4, int(0.73 / max(q, 0.01)))
    clean = 0
    for _ in range(60):
        errors = 0
        order = rng.permutation(n)
        for s in range(0, n, size):
            block = order[s:s+size]; leaked += 1
            if (a[block].sum() - b[block].sum()) % 2:
                while len(block) > 1:
                    half = block[:len(block)//2]; leaked += 1
                    block = half if (a[half].sum() - b[half].sum()) % 2 else block[len(half):]
                b[block[0]] ^= 1
                errors += 1
        clean = 0 if errors else clean + 1
        if clean == 8: break  # several clean passes in a row
        size = min(size*2, max(4, n//8))
    return b, leaked

def amplify(key, length, seed_bits):
    """Toeplitz hashing: compress the key to `length` bits."""
    n = len(key)
    i, j = np.arange(length)[:, None], np.arange(n)[None, :]
    return (seed_bits[i - j + n - 1] @ key) % 2

def run_bb84(n=2048, eve=0.0, depol=0.0, readout=0.0, sample=0.25, seed=42) -> dict:
    if n < 8 or not 0 <= eve <= 1 or not 0 < sample < 1:
        raise ValueError("need n>=8, 0<=eve<=1, 0<sample<1")
    rng = np.random.default_rng(seed)  # reproducible seeded RNG
    a_bits, a_bases, b_bases, e_bases = (rng.integers(0, 2, n) for _ in range(4))
    hit = rng.random(n) < eve
    sent_bits, sent_bases = a_bits.copy(), a_bases.copy()
    if hit.any():  # intercept-resend by an ideal (noiseless) Eve
        sent_bits[hit] = transmit(a_bits[hit], a_bases[hit], e_bases[hit], simulator(), rng)
        sent_bases[hit] = e_bases[hit]
    bob = transmit(sent_bits, sent_bases, b_bases, simulator(depol, readout), rng)
    match = a_bases == b_bases
    sa, sb = a_bits[match], bob[match]
    test = np.zeros(len(sa), bool)
    test[rng.choice(len(sa), max(1, int(len(sa)*sample)), replace=False)] = True
    qber = float(np.mean(sa[test] != sb[test]))
    ka, kb = sa[~test], sb[~test]
    final, leaked, status = np.array([], int), 0, "ABORT: QBER at or above 11%"
    if qber < THRESHOLD:
        fixed, leaked = reconcile(ka, kb, qber, rng)
        tag = lambda k: hashlib.sha256(np.packbits(k).tobytes()).digest()[:4]
        leaked += 32
        length = int(len(ka)*(1 - h2(qber))) - leaked
        if tag(ka) != tag(fixed): status = "ABORT: error correction failed"
        elif length <= 0: status = "ABORT: no secure key left"
        else:
            final = amplify(ka, length, rng.integers(0, 2, len(ka)+length-1))
            status = "SECURE"
    return dict(n=n, a_bits=a_bits, a_bases=a_bases, b_bases=b_bases, b_bits=bob, match=match,
                sifted=int(match.sum()), tested=int(test.sum()), qber=qber,
                agreement=float(np.mean(sa == sb)), leaked=leaked, key=final, status=status)
