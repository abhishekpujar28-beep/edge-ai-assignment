"""Generate the six required Mission 3 plots after the student reference passes."""

import argparse
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from mission3_reference_template import features
from team_audio import CLASSES, clip_list, get_clip


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--team", type=int, default=18)
    ap.add_argument("--out", default="mission3_plots")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(exist_ok=True)

    first_by_label = {}
    for clip_id, label in clip_list(args.team):
        first_by_label.setdefault(label, clip_id)

    for label in CLASSES:
        x = get_clip(args.team, first_by_label[label], fs=16000, antialias=True)
        logmel = features(np.rint(x * 127).clip(-128, 127).astype(np.int8).astype(np.float32) / 127.0)
        fig, ax = plt.subplots(figsize=(8, 4))
        image = ax.imshow(logmel.T, origin="lower", aspect="auto", interpolation="nearest")
        ax.set(title=f"Team {args.team}: {label}", xlabel="Frame", ylabel="Mel band")
        fig.colorbar(image, ax=ax, label="dB")
        fig.tight_layout()
        fig.savefig(out / f"team{args.team}_{label}_logmel.png", dpi=150)
        plt.close(fig)
    print(f"Wrote {len(CLASSES)} plots to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
