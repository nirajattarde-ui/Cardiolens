import io
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageFilter

NAMES = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
GRIDS = {"pink": ("#f7cccc", "#e89494"), "grey": ("#dddddd", "#a8a8a8"),
         "green": ("#d3ead3", "#8fc78f"), "none": None}
LAYOUTS = {"3x4": (3, 4), "6x2": (6, 2), "12x1": (12, 1)}  # rows, columns


class StylePainter:
    def __init__(self, layout="3x4", grid="pink", ink="black", width=0.7, rhythm=True):
        self.rows, self.cols = LAYOUTS[layout]
        self.rhythm = rhythm
        total = self.rows + (1 if rhythm else 0)
        height = 3 * total
        self.fig = plt.figure(figsize=(10, 0.4 * height), dpi=100)
        ax = self.fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(0, 10)
        ax.set_ylim(0, height)
        ax.axis("off")
        if GRIDS[grid]:
            thin, thick = GRIDS[grid]
            for step_x, step_y, color, lw in [(0.04, 0.1, thin, 0.3), (0.2, 0.5, thick, 0.6)]:
                ax.vlines(np.arange(0, 10.001, step_x), 0, height, color=color, lw=lw)
                ax.hlines(np.arange(0, height + 0.001, step_y), 0, 10, color=color, lw=lw)
        self.base = [height - 1.5 - 3 * r for r in range(total)]
        count = self.rows * self.cols + (1 if rhythm else 0)
        self.lines = [ax.plot([], [], color=ink, lw=width)[0] for _ in range(count)]
        for c in range(self.cols):
            for r in range(self.rows):
                ax.text(c * 10 / self.cols + 0.05, self.base[r] + 0.9, NAMES[c * self.rows + r], fontsize=8)
        if rhythm:
            ax.text(0.05, self.base[-1] + 0.9, "II", fontsize=8)

    def draw(self, signal):
        s = signal - np.median(signal, axis=0)
        t = np.arange(5000) / 500
        length = 5000 // self.cols
        n = 0
        for c in range(self.cols):
            part = slice(c * length, (c + 1) * length)
            for r in range(self.rows):
                self.lines[n].set_data(t[part], self.base[r] + s[part, c * self.rows + r])
                n += 1
        if self.rhythm:
            self.lines[n].set_data(t, self.base[-1] + s[:, 1])
        buffer = io.BytesIO()
        self.fig.savefig(buffer, format="jpg")
        return Image.open(buffer).convert("RGB")


def photo(image, seed):
    """Make a clean picture look like a phone photo: tilt, shadow, blur, compression."""
    rng = np.random.default_rng(seed)
    image = image.rotate(rng.uniform(-4, 4), resample=Image.BICUBIC, fillcolor=(150, 140, 130))
    pixels = np.asarray(image, dtype=np.float32)
    shade = np.linspace(1.0, rng.uniform(0.6, 0.85), pixels.shape[1])
    if rng.random() < 0.5:
        shade = shade[::-1]
    image = Image.fromarray((pixels * shade[None, :, None]).clip(0, 255).astype(np.uint8))
    image = image.filter(ImageFilter.GaussianBlur(rng.uniform(0.5, 1.0)))
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=50)
    return Image.open(buffer).convert("RGB")