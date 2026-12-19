import pandas as pd
from src.protocol import run_bb84

SCENARIOS = {"Ideal": (0, 0), "Eve 50%": (.5, 0), "Eve 100%": (1, 0),
             "Noise only": (0, .02), "Eve 100% + noise": (1, .02)}

def sweep(sizes=(32, 128, 256, 512, 1024), trials=10, seed=42) -> pd.DataFrame:
    rows = []
    for name, (eve, noise) in SCENARIOS.items():
        for n in sizes:
            for t in range(trials):
                r = run_bb84(n, eve, noise, noise, seed=seed+t)
                rows.append(dict(scenario=name, qubits=n, trial=t, sifted=r["sifted"], tested=r["tested"],
                                 qber=round(100*r["qber"], 2), final_key=len(r["key"]), status=r["status"]))
    return pd.DataFrame(rows)

if __name__ == "__main__":
    df = sweep(); df.to_csv("results/experiments.csv", index=False)
    print(df[df.qubits == 1024].groupby("scenario")[["qber", "final_key"]].mean().round(2))
