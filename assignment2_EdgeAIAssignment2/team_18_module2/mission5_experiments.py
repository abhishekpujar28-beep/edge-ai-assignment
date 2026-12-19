"""Mission 5 laptop/board comparison and nearest-centroid evaluation.

This script writes only new Mission 5 evidence files; Mission 4 datasets are read-only.
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from mission3_reference_template import features
from team_audio import CLASSES, clip_list, get_clip


TEAM = 18
FS16 = 16000
FS8 = 8000
WIN = 480
HOP = 320
NFFT = 512
MELS = 40
TOTAL_CLIPS = 144
ROOT = Path(__file__).resolve().parent


def quantize(x: np.ndarray, scale: float) -> tuple[np.ndarray, np.ndarray]:
    q = np.clip(np.rint(x / scale * 127.0), -128, 127).astype(np.int8)
    return q, q.astype(np.float32) / 127.0 * scale


def make_clips(fs: int, antialias: bool) -> tuple[list[tuple[int, str]], np.ndarray]:
    ids = clip_list(TEAM)
    return ids, np.stack([get_clip(TEAM, cid, fs=fs, antialias=antialias) for cid, _ in ids])


def continuous_features(x: np.ndarray, fs: int) -> tuple[np.ndarray, np.ndarray]:
    flat = x.reshape(-1).astype(np.float32)
    f = features(flat, fs=fs, win=WIN, hop=HOP, nfft=NFFT, mels=MELS, mfcc=0)
    starts = np.arange(len(f), dtype=np.int64) * HOP
    return f, starts


def aggregate(f: np.ndarray, starts: np.ndarray, fs: int, ids: list[tuple[int, str]]) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    clip_index = np.minimum(starts // fs, len(ids) - 1).astype(np.int32)
    vectors = []
    for i in range(len(ids)):
        rows = f[clip_index == i]
        if len(rows) == 0:
            raise RuntimeError(f"clip {i} has no frames")
        vectors.append(np.r_[rows.mean(axis=0), rows.std(axis=0)])
    return np.asarray(vectors, dtype=np.float32), clip_index, np.asarray([ids[i][1] for i in clip_index])


def boundary_safe_starts(starts: np.ndarray, fs: int) -> np.ndarray:
    """Mask frames whose complete window remains inside one clip."""
    return ((starts % fs) + WIN <= fs)


def metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    labels = list(CLASSES)
    cm = np.zeros((len(labels), len(labels)), dtype=np.int32)
    lut = {x: i for i, x in enumerate(labels)}
    for a, b in zip(y_true, y_pred):
        cm[lut[str(a)], lut[str(b)]] += 1
    rows = {}
    for i, lab in enumerate(labels):
        tp = int(cm[i, i]); fp = int(cm[:, i].sum() - tp); fn = int(cm[i, :].sum() - tp)
        precision = tp / (tp + fp) if tp + fp else 0.0
        recall = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
        rows[lab] = {"precision": precision, "recall": recall, "f1": f1, "support": int(cm[i].sum())}
    return {"accuracy": float(np.mean(y_true == y_pred)), "confusion_matrix": cm.tolist(), "per_class": rows}


def nearest_centroid(train_x: np.ndarray, train_y: np.ndarray, test_x: np.ndarray, test_y: np.ndarray, seed: int) -> tuple[dict, np.ndarray]:
    mu = train_x.mean(axis=0)
    sd = train_x.std(axis=0)
    sd[sd < 1e-12] = 1.0
    ztrain = (train_x - mu) / sd
    ztest = (test_x - mu) / sd
    centroids = np.stack([ztrain[train_y == lab].mean(axis=0) for lab in CLASSES])
    pred = np.asarray([CLASSES[int(np.argmin(((z[None, :] - centroids) ** 2).sum(axis=1)))] for z in ztest])
    out = metrics(test_y, pred)
    out["seed"] = seed
    out["train_clips"] = int(len(train_y))
    out["test_clips"] = int(len(test_y))
    return out, pred


def comparison(a: np.ndarray, b: np.ndarray, labels: np.ndarray, starts: np.ndarray) -> dict:
    d = np.abs(a - b)
    class_rows = {}
    for lab in CLASSES:
        m = labels == lab
        class_rows[lab] = {"mean_abs_db": float(d[m].mean()), "max_abs_db": float(d[m].max()), "rmse_db": float(np.sqrt(np.mean((a[m] - b[m]) ** 2)))}
    return {
        "aligned_frames": int(len(a)), "unmatched_frames": 0,
        "max_abs_db": float(d.max()), "mean_abs_db": float(d.mean()),
        "rmse_db": float(np.sqrt(np.mean((a - b) ** 2))),
        "per_band_mean_abs_db": d.mean(axis=0).tolist(),
        "per_band_max_abs_db": d.max(axis=0).tolist(),
        "per_class": class_rows,
        "tolerance_db": 0.05,
        "within_tolerance": bool(d.max() <= 0.05),
        "first_sample_start": int(starts[0]), "last_sample_start": int(starts[-1]),
    }


def heatmap(diff: np.ndarray, title: str, path: Path) -> None:
    plt.figure(figsize=(10, 4))
    plt.imshow(diff.T, aspect="auto", origin="lower", interpolation="nearest", cmap="magma")
    plt.colorbar(label="absolute difference (dB)")
    plt.xlabel("feature frame"); plt.ylabel("mel band"); plt.title(title)
    plt.tight_layout(); plt.savefig(path, dpi=150); plt.close()


def main() -> int:
    ids, clips16 = make_clips(FS16, True)
    labels_clip = np.asarray([lab for _, lab in ids])
    flat16 = clips16.reshape(-1)
    q1, rec1 = quantize(clips16, 1.0)
    q05, rec05 = quantize(clips16, 0.5)
    ids8, clips8_filtered = make_clips(FS8, True)
    _, clips8_unfiltered = make_clips(FS8, False)

    laptop = {}
    for name, arr, fs in (
        ("float32_16k_filtered", clips16, FS16),
        ("int8_s1_16k_filtered", rec1, FS16),
        ("int8_s05_16k_filtered", rec05, FS16),
        ("float32_8k_filtered", clips8_filtered, FS8),
        ("int8_s1_8k_filtered", quantize(clips8_filtered, 1.0)[1], FS8),
        ("float32_8k_unfiltered", clips8_unfiltered, FS8),
        ("int8_s1_8k_unfiltered", quantize(clips8_unfiltered, 1.0)[1], FS8),
    ):
        f, starts = continuous_features(arr, fs)
        vec, clip_index, _ = aggregate(f, starts, fs, ids)
        laptop[name] = {"features": f, "starts": starts, "vectors": vec, "clip_index": clip_index}

    board = {}
    for port in ("com7", "com8"):
        d = np.load(ROOT / f"mission4_{port}_dataset.npz")
        board[port] = {k: d[k] for k in ("features", "first_sample", "clip_id", "label", "frame_numbers")}

    comparisons = {}
    for port in ("com7", "com8"):
        bd = board[port]
        labels = bd["label"].astype(str)
        starts = bd["first_sample"].astype(np.int64)
        comparisons[f"{port}_vs_float32_original"] = comparison(laptop["float32_16k_filtered"]["features"], bd["features"], labels, starts)
        comparisons[f"{port}_vs_int8_s1_same_samples"] = comparison(laptop["int8_s1_16k_filtered"]["features"], bd["features"], labels, starts)
        for key, title in (("float32_16k_filtered", f"{port}: board vs original float32 laptop"), ("int8_s1_16k_filtered", f"{port}: board vs same quantised laptop")):
            diff = np.abs(laptop[key]["features"] - bd["features"])
            heatmap(diff, title, ROOT / f"mission5_{port}_{key}_difference.png")
        for lab in CLASSES:
            m = labels == lab
            np.savetxt(ROOT / f"mission5_{port}_{lab}_per_band.csv", np.c_[np.arange(MELS), np.abs(laptop["float32_16k_filtered"]["features"][m] - bd["features"][m]).mean(axis=0)], delimiter=",", header="mel_band,mean_abs_db", comments="")

    # Required setting-specific laptop difference heatmaps.
    heatmap(np.abs(laptop["float32_16k_filtered"]["features"] - laptop["int8_s1_16k_filtered"]["features"]), "Laptop quantisation: float32 vs int8 S=1, 16 kHz", ROOT / "mission5_laptop_float_vs_i8s1_16k_difference.png")
    heatmap(np.abs(laptop["int8_s1_16k_filtered"]["features"] - laptop["int8_s05_16k_filtered"]["features"]), "Laptop scale: int8 S=1 vs int8 S=0.5, 16 kHz", ROOT / "mission5_laptop_i8s1_vs_i8s05_16k_difference.png")
    heatmap(np.abs(laptop["float32_8k_filtered"]["features"] - laptop["float32_8k_unfiltered"]["features"]), "Laptop anti-aliasing: filtered vs unfiltered, 8 kHz", ROOT / "mission5_laptop_8k_filter_difference.png")

    # Add reliable alternate board runs when available. They are generated separately
    # so the original Mission 4 datasets remain untouched.
    alt_path = ROOT / "mission5_board_alt_results.json"
    alt_com7 = {}
    if alt_path.exists():
        alt_results = json.loads(alt_path.read_text(encoding="utf-8"))
        for item in alt_results:
            key = item["name"]
            ad = np.load(ROOT / f"mission5_{key}_board.npz")
            fs = int(item["fs"])
            starts = ad["first_sample"].astype(np.int64)
            labels = labels_clip[np.minimum(starts // fs, len(labels_clip) - 1)]
            board[key] = {"features": ad["features"], "first_sample": starts, "label": labels}
            source_key = "int8_s05_16k_filtered" if key == "int8_s05_16k_filtered" else "int8_s1_8k_unfiltered"
            comparisons[f"com8_vs_{key}_same_source"] = comparison(laptop[source_key]["features"], ad["features"], labels, starts)
            if key == "int8_s1_8k_unfiltered":
                comparisons["com8_vs_8k_filtered_laptop"] = comparison(laptop["float32_8k_filtered"]["features"], ad["features"], labels, starts)
            heatmap(np.abs(laptop[source_key]["features"] - ad["features"]), f"COM8 board vs {source_key}", ROOT / f"mission5_com8_{key}_difference.png")

    alt_com7_path = ROOT / "mission5_board_alt_com7_results.json"
    if alt_com7_path.exists():
        for item in json.loads(alt_com7_path.read_text(encoding="utf-8")):
            key = item["name"]
            ad = np.load(ROOT / f"mission5_com7_{key}_board.npz")
            fs = int(item["fs"])
            starts = ad["first_sample"].astype(np.int64)
            labels = labels_clip[np.minimum(starts // fs, len(labels_clip) - 1)]
            source_key = "int8_s05_16k_filtered" if key == "int8_s05_16k_filtered" else "int8_s1_8k_unfiltered"
            alt_com7[key] = {"features": ad["features"], "first_sample": starts, "fs": fs}
            comparisons[f"com7_vs_{key}_same_source"] = comparison(laptop[source_key]["features"], ad["features"], labels, starts)
            if key == "int8_s1_8k_unfiltered":
                comparisons["com7_vs_8k_filtered_laptop"] = comparison(laptop["float32_8k_filtered"]["features"], ad["features"], labels, starts)
            heatmap(np.abs(laptop[source_key]["features"] - ad["features"]), f"COM7 board vs {source_key}", ROOT / f"mission5_com7_{key}_difference.png")

    seed = 20261128
    rng = np.random.default_rng(seed)
    train_ids = []
    test_ids = []
    for lab in CLASSES:
        choices = np.flatnonzero(labels_clip == lab)
        test_ids.extend(sorted(rng.choice(choices, size=8, replace=False).tolist()))
        train_ids.extend(sorted(set(choices.tolist()) - set(test_ids[-8:])))
    train_ids = np.asarray(sorted(train_ids), dtype=np.int32)
    test_ids = np.asarray(sorted(test_ids), dtype=np.int32)
    np.savez(ROOT / "mission5_clip_split.npz", train_clip_id=train_ids, test_clip_id=test_ids)

    classification = {}
    for key, obj in laptop.items():
        vec = obj["vectors"]
        result, pred = nearest_centroid(vec[train_ids], labels_clip[train_ids], vec[test_ids], labels_clip[test_ids], seed)
        result["test_clip_ids"] = test_ids.tolist()
        result["true_labels"] = labels_clip[test_ids].tolist()
        result["predicted_labels"] = pred.tolist()
        result["misclassified_clip_ids"] = test_ids[pred != labels_clip[test_ids]].tolist()
        classification[f"laptop_{key}"] = result
    for port in ("com7", "com8"):
        bd = board[port]
        vec, _, _ = aggregate(bd["features"], bd["first_sample"], FS16, ids)
        result, pred = nearest_centroid(vec[train_ids], labels_clip[train_ids], vec[test_ids], labels_clip[test_ids], seed)
        result["test_clip_ids"] = test_ids.tolist()
        result["true_labels"] = labels_clip[test_ids].tolist()
        result["predicted_labels"] = pred.tolist()
        result["misclassified_clip_ids"] = test_ids[pred != labels_clip[test_ids]].tolist()
        classification[f"{port}_board_16k_i8_s1"] = result
    if "int8_s05_16k_filtered" in board:
        vec, _, _ = aggregate(board["int8_s05_16k_filtered"]["features"], board["int8_s05_16k_filtered"]["first_sample"], FS16, ids)
        result, pred = nearest_centroid(vec[train_ids], labels_clip[train_ids], vec[test_ids], labels_clip[test_ids], seed)
        result["test_clip_ids"] = test_ids.tolist(); result["true_labels"] = labels_clip[test_ids].tolist(); result["predicted_labels"] = pred.tolist(); result["misclassified_clip_ids"] = test_ids[pred != labels_clip[test_ids]].tolist()
        classification["com8_board_int8_s05_16k"] = result
    if "int8_s1_8k_unfiltered" in board:
        vec, _, _ = aggregate(board["int8_s1_8k_unfiltered"]["features"], board["int8_s1_8k_unfiltered"]["first_sample"], FS8, ids)
        result, pred = nearest_centroid(vec[train_ids], labels_clip[train_ids], vec[test_ids], labels_clip[test_ids], seed)
        result["test_clip_ids"] = test_ids.tolist(); result["true_labels"] = labels_clip[test_ids].tolist(); result["predicted_labels"] = pred.tolist(); result["misclassified_clip_ids"] = test_ids[pred != labels_clip[test_ids]].tolist()
        classification["com8_board_int8_s1_8k_unfiltered"] = result
    for key, obj in alt_com7.items():
        vec, _, _ = aggregate(obj["features"], obj["first_sample"], obj["fs"], ids)
        result, pred = nearest_centroid(vec[train_ids], labels_clip[train_ids], vec[test_ids], labels_clip[test_ids], seed)
        result["test_clip_ids"] = test_ids.tolist(); result["true_labels"] = labels_clip[test_ids].tolist(); result["predicted_labels"] = pred.tolist(); result["misclassified_clip_ids"] = test_ids[pred != labels_clip[test_ids]].tolist()
        classification[f"com7_board_{key}"] = result

    boundary_safe = {"total_frames": int(len(laptop["int8_s1_16k_filtered"]["starts"])),
                     "excluded_frames": 0, "classification": {}}
    base = laptop["int8_s1_16k_filtered"]
    valid = boundary_safe_starts(base["starts"], FS16)
    boundary_safe["excluded_frames"] = int((~valid).sum())
    safe_vec, _, _ = aggregate(base["features"][valid], base["starts"][valid], FS16, ids)
    result, pred = nearest_centroid(safe_vec[train_ids], labels_clip[train_ids], safe_vec[test_ids], labels_clip[test_ids], seed)
    result["test_clip_ids"] = test_ids.tolist(); result["true_labels"] = labels_clip[test_ids].tolist(); result["predicted_labels"] = pred.tolist(); result["misclassified_clip_ids"] = test_ids[pred != labels_clip[test_ids]].tolist()
    boundary_safe["classification"]["laptop_int8_s1_16k_filtered"] = result
    for port in ("com7", "com8"):
        bd = board[port]
        valid = boundary_safe_starts(bd["first_sample"], FS16)
        safe_vec, _, _ = aggregate(bd["features"][valid], bd["first_sample"][valid], FS16, ids)
        result, pred = nearest_centroid(safe_vec[train_ids], labels_clip[train_ids], safe_vec[test_ids], labels_clip[test_ids], seed)
        result["test_clip_ids"] = test_ids.tolist(); result["true_labels"] = labels_clip[test_ids].tolist(); result["predicted_labels"] = pred.tolist(); result["misclassified_clip_ids"] = test_ids[pred != labels_clip[test_ids]].tolist()
        boundary_safe["classification"][f"{port}_board_16k_i8_s1"] = result

    for key, result in classification.items():
        cm = np.asarray(result["confusion_matrix"])
        plt.figure(figsize=(5, 4))
        plt.imshow(cm, cmap="Blues", vmin=0)
        plt.colorbar(label="clips")
        plt.xticks(range(len(CLASSES)), CLASSES, rotation=45, ha="right")
        plt.yticks(range(len(CLASSES)), CLASSES)
        plt.xlabel("predicted"); plt.ylabel("true"); plt.title(key)
        for i in range(len(CLASSES)):
            for j in range(len(CLASSES)):
                plt.text(j, i, int(cm[i, j]), ha="center", va="center")
        plt.tight_layout(); plt.savefig(ROOT / f"mission5_{key}_confusion.png", dpi=150); plt.close()

    summary_rows = []
    for key, result in comparisons.items():
        summary_rows.append([key, result["aligned_frames"], result["unmatched_frames"], result["max_abs_db"], result["mean_abs_db"], result["rmse_db"], result["within_tolerance"]])
    np.savetxt(ROOT / "mission5_comparison_summary.csv", np.asarray(summary_rows, dtype=object), fmt="%s", delimiter=",", header="comparison,aligned_frames,unmatched_frames,max_abs_db,mean_abs_db,rmse_db,within_tolerance", comments="")
    np.savetxt(ROOT / "mission5_classifier_summary.csv", np.asarray([[k, v["accuracy"]] for k, v in classification.items()], dtype=object), fmt="%s", delimiter=",", header="configuration,accuracy", comments="")

    out = {
        "team": TEAM, "classes": CLASSES, "clip_count": TOTAL_CLIPS,
        "parameters": {"fs16": FS16, "fs8": FS8, "win": WIN, "hop": HOP, "nfft": NFFT, "mels": MELS, "log_floor": 1e-10},
        "split": {"seed": seed, "train_per_class": 16, "test_per_class": 8, "train_clip_ids": train_ids.tolist(), "test_clip_ids": test_ids.tolist()},
        "comparisons": comparisons, "classification": classification,
        "boundary_safe_evaluation": boundary_safe,
        "board_settings_available": ["16k_i8_s1", "16k_i8_s05", "8k_i8_no_filter_on_COM7_and_COM8"],
        "board_settings_missing": [],
        "notes": ["Mission 4 source datasets were not modified.", "Board features are aligned by first_sample; frame-start clip policy is retained.", "The deliberately skipped stream is excluded from classification.", "Boundary-safe evaluation excludes frames whose 480-sample window crosses a one-second clip boundary."],
    }
    (ROOT / "mission5_results.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    np.savez(ROOT / "mission5_laptop_features.npz", **{f"{k}_features": v["features"] for k, v in laptop.items()}, **{f"{k}_starts": v["starts"] for k, v in laptop.items()})
    print(json.dumps({"comparisons": comparisons, "classification": classification}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
