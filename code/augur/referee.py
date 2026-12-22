"""The range of a gain, by resampling whole blocks (storms, weeks, days)."""
import numpy as np, pandas as pd


def blocks(a, b, block, n=4000, seed=4):
    """Share by which total loss a is below b, with a range from resampling whole blocks (storms, weeks)."""
    g = pd.DataFrame({"a": a, "b": b, "k": block}).groupby("k").sum(); ix = np.random.default_rng(seed).integers(0, len(g), (n, len(g))); q = 1 - g.a.values[ix].sum(1) / g.b.values[ix].sum(1); return [round(float(v), 4) for v in (1 - g.a.sum() / g.b.sum(), *np.quantile(q, [.025, .975]))]
