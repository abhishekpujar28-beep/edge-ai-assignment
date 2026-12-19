"""Plot the focused f32 loss diagnosis from saved physical results."""
import json
from pathlib import Path
import matplotlib.pyplot as plt

d = json.loads(Path("mission1_f32_diagnosis_com8.json").read_text(encoding="utf-8"))
rows = d["tests"]
labels = [r["name"].replace("speed0_", "0/").replace("speed1_", "1/") for r in rows]
crc = [r["board"]["bad_crc"] for r in rows]
samples = [r["board"]["samples"] for r in rows]

fig, ax = plt.subplots(1, 2, figsize=(10, 4))
ax[0].bar(labels, crc, color=["tab:red", "tab:red", "tab:red", "tab:green"])
ax[0].set_ylabel("Board-reported bad CRC frames")
ax[0].set_title("f32 loss versus pacing/packet size")
ax[0].tick_params(axis="x", rotation=25)
ax[0].grid(axis="y", alpha=0.3)
ax[1].bar(labels, samples, color=["tab:red", "tab:red", "tab:red", "tab:green"])
ax[1].axhline(16000, color="black", linestyle="--", label="expected samples")
ax[1].set_ylabel("Samples accepted by board")
ax[1].set_title("Accepted samples")
ax[1].tick_params(axis="x", rotation=25)
ax[1].legend()
ax[1].grid(axis="y", alpha=0.3)
fig.tight_layout()
fig.savefig("mission1_f32_diagnosis.png", dpi=160)
print("Wrote mission1_f32_diagnosis.png")
