# Q-SECURE: BB84 key distribution and eavesdropper detection
Qiskit-based BB84 quantum key distribution simulator.

## Run (Windows, Python 3.10+)
    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py
Tests: `python -m pytest`. Reports: `python -m src.experiments`.

## How it works
- A qubit is a state a|0⟩ + b|1⟩ with |a|² + |b|² = 1; measuring gives 0 or 1 with those probabilities.
- X gate flips 0 to 1. H gate makes |±⟩ = (|0⟩ ± |1⟩)/√2 and converts back before measuring.
- Alice picks random bits and bases; Bob picks random bases. They keep only matching positions.
- Measuring in the wrong basis gives a random result and disturbs the state. Unknown states cannot be copied (no-cloning).
- Intercept-resend: Eve guesses the wrong basis half the time, then Bob errs half of those times: 1/2 × 1/2 = 25% QBER.
- QBER = mismatches / tested bits. Tested bits are thrown away. At 11% or more, abort.
- Noise: depolarizing randomises the state; readout error misreports the result. Noise and Eve cannot be told apart from one run, so all errors are treated as Eve's.
- Error correction (simplified Cascade) makes keys match; Toeplitz hashing shortens the key: length ≈ n(1 − h(QBER)) − leaked bits.
- One-Time Pad: c = m XOR k, m = c XOR k. Key at least message length, secret, never reused.
- BB84 is quantum cryptography (physics). Post-quantum cryptography is classical maths designed to resist quantum computers.

## Scope
Models an authenticated classical channel, ideal single photons, asymptotic key rates (without finite-key analysis),
and a deterministic seeded pseudo-random generator for reproducible runs.

## Layout
`src/protocol.py` engine, `src/encryption.py`, `src/experiments.py`, `app.py` dashboard, `tests/`, `results/`, `docs/`.
