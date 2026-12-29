import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

# lead numbers in the standard paper layout: 3 rows x 4 columns
LAYOUT = [[0, 3, 6, 9], [1, 4, 7, 10], [2, 5, 8, 11]]
NAMES = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
BASE = [10.5, 7.5, 4.5, 1.5]  # height of each row

class Painter:
    def __init__(self, dpi=150):
        self.fig = plt.figure(figsize=(10, 4.8), dpi=dpi)
        ax = self.fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 12)
        ax.axis("off")
        for step_x, step_y, color, width in [(0.04, 0.1, "#f7cccc", 0.3),
                                             (0.2, 0.5, "#e89494", 0.6)]:
            ax.vlines(np.arange(0, 10.001, step_x), 0, 12, color=color, lw=width)
            ax.hlines(np.arange(0, 12.001, step_y), 0, 10, color=color, lw=width)
        self.lines = [ax.plot([], [], color="black", lw=0.7)[0] for _ in range(13)]
        for r, row in enumerate(LAYOUT):
            for c, lead in enumerate(row):
                ax.text(c * 2.5 + 0.05, BASE[r] + 0.9, NAMES[lead], fontsize=8)
        ax.text(0.05, BASE[3] + 0.9, "II", fontsize=8)

    def draw(self, signal, path):
        s = signal - np.median(signal, axis=0)
        t = np.arange(5000) / 500
        n = 0
        for r, row in enumerate(LAYOUT):
            for c, lead in enumerate(row):
                part = slice(c * 1250, (c + 1) * 1250)
                self.lines[n].set_data(t[part], BASE[r] + s[part, lead])
                n += 1
        self.lines[n].set_data(t, BASE[3] + s[:, 1])
        self.fig.savefig(path)