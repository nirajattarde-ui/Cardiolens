import numpy as np

def features(X):
    d = np.diff(X, axis=1)
    parts = [X.mean(1), X.std(1), X.min(1), X.max(1),
             *np.percentile(X, [5, 25, 50, 75, 95], axis=1),
             np.abs(d).mean(1), d.std(1), np.abs(d).max(1)]
    spec = np.abs(np.fft.rfft(X, axis=1))
    for lo, hi in [(5, 40), (40, 100), (100, 200), (200, 400)]:
        parts.append(spec[:, lo:hi].mean(1))
    return np.hstack(parts)