"""Create Mission 1 throughput plots from saved physical measurements."""

import json
from pathlib import Path

import matplotlib.pyplot as plt


def read(name):
    return json.loads(Path(name).read_text(encoding="utf-8"))


com7 = read("mission1_com7_results.json")
com8 = read("mission1_com8_extended_results.json")

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
for data, label in ((com7, "COM7 UART bridge"), (com8, "COM8 native USB")):
    rows = data["baud_tests"]
    axes[0].plot([r["baud"] for r in rows], [r["effective_payload_bytes_per_second"] for r in rows], "o-", label=label)
    rows = data["packet_tests"]
    axes[1].plot([r["samples_per_packet"] for r in rows], [r["effective_payload_bytes_per_second"] for r in rows], "o-", label=label)

axes[0].set_xscale("log")
axes[0].set_xlabel("Configured baud rate (bit/s)")
axes[0].set_ylabel("Payload throughput (B/s)")
axes[0].set_title("Throughput versus baud")
axes[0].grid(True, which="both", alpha=0.3)
axes[0].legend()
axes[1].set_xlabel("Samples per packet")
axes[1].set_ylabel("Payload throughput (B/s)")
axes[1].set_title("Throughput versus packet size")
axes[1].grid(True, alpha=0.3)
axes[1].legend()
fig.tight_layout()
fig.savefig("mission1_throughput.png", dpi=160)
print("Wrote mission1_throughput.png")
