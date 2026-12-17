"""Prepare a crop-leaf image dataset and a stratified train/val/test split.

The script tries to download the real PlantVillage dataset through TensorFlow
Datasets.  When that is unavailable (no ``tensorflow-datasets`` package, no
network, or TFDS changed its catalog) it generates a small synthetic
PlantVillage-style dataset so the whole ML pipeline can still be exercised
offline.  Synthetic results only prove the pipeline works - they are not a
claim about real-world accuracy.

Usage examples::

    python ml/data/prepare_dataset.py --source auto
    python ml/data/prepare_dataset.py --source path --raw-dir D:/PlantVillage
    python ml/data/prepare_dataset.py --source synthetic --per-class 40
"""
from __future__ import annotations

import argparse
import json
import math
import random
import re
import shutil
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

# PlantVillage-style folder names used across the project.
CLASS_FOLDERS: list[str] = [
    "Apple___Apple_scab",
    "Apple___healthy",
    "Corn___Common_rust",
    "Corn___Northern_Leaf_Blight",
    "Grape___Black_rot",
    "Grape___healthy",
    "Pepper_bell___Bacterial_spot",
    "Pepper_bell___healthy",
    "Potato___Early_blight",
    "Potato___Late_blight",
    "Potato___healthy",
    "Tomato___Early_blight",
    "Tomato___Late_blight",
    "Tomato___healthy",
]

_LEAF_BASE: dict[str, tuple[int, int, int]] = {
    "Apple": (72, 128, 64),
    "Corn": (104, 150, 58),
    "Grape": (62, 108, 54),
    "Pepper_bell": (82, 138, 62),
    "Potato": (76, 118, 58),
    "Tomato": (68, 122, 58),
}


def _crop_of(folder: str) -> str:
    return folder.split("___")[0]


def _normalize_label(label: str) -> str:
    """Lowercase and collapse non-alphanumerics so label variants can be matched."""
    return re.sub(r"[^a-z0-9]+", "_", label.lower()).strip("_")


_CANONICAL_FOLDERS: dict[str, str] = {_normalize_label(folder): folder for folder in CLASS_FOLDERS}


def canonical_folder(label: str) -> str | None:
    """Map a PlantVillage label variant to the project's canonical class folder."""
    return _CANONICAL_FOLDERS.get(_normalize_label(label))


def _disease_of(folder: str) -> str:
    return folder.split("___", 1)[1].replace("_", " ")


def _lesion(draw: ImageDraw.ImageDraw, rng: random.Random, cx: int, cy: int, disease: str) -> None:
    """Draw one class-specific lesion at (cx, cy)."""
    if disease == "Early_blight":
        r = rng.randint(12, 24)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(96, 64, 28))
        draw.ellipse((cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7), fill=(150, 108, 48))
        draw.ellipse((cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4), fill=(88, 56, 24))
        draw.ellipse((cx - r * 0.15, cy - r * 0.15, cx + r * 0.15, cy + r * 0.15), fill=(176, 140, 72))
    elif disease == "Late_blight":
        r = rng.randint(22, 42)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 44, 26))
        draw.ellipse((cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8), fill=(62, 68, 36))
        draw.ellipse((cx - r * 1.1, cy - r * 1.1, cx + r * 1.1, cy + r * 1.1), outline=(205, 208, 160), width=3)
    elif disease == "Common_rust":
        for _ in range(rng.randint(8, 16)):
            px, py = cx + rng.randint(-18, 18), cy + rng.randint(-18, 18)
            r = rng.randint(3, 7)
            draw.ellipse((px - r, py - r, px + r, py + r), fill=(186, 84, 22))
    elif disease == "Northern_Leaf_Blight":
        w, h = rng.randint(28, 48), rng.randint(8, 15)
        draw.ellipse((cx - w, cy - h, cx + w, cy + h), fill=(178, 156, 96))
        draw.ellipse((cx - w * 0.7, cy - h * 0.5, cx + w * 0.7, cy + h * 0.5), fill=(128, 106, 58))
    elif disease == "Black_rot":
        r = rng.randint(12, 22)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(78, 34, 24))
        draw.ellipse((cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6), fill=(198, 178, 136))
    elif disease == "Apple_scab":
        r = rng.randint(10, 20)
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(52, 50, 30))
        draw.ellipse((cx - r * 0.5, cy - r * 0.5, cx + r * 0.5, cy + r * 0.5), fill=(104, 98, 62))
    elif disease == "Bacterial_spot":
        r = rng.randint(5, 11)
        draw.ellipse((cx - r - 5, cy - r - 5, cx + r + 5, cy + r + 5), fill=(218, 208, 84))
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(44, 38, 22))


def _make_leaf_image(rng: random.Random, size: int, folder: str) -> Image.Image:
    """Render one synthetic leaf image for a PlantVillage-style class."""
    crop = _crop_of(folder)
    disease = _disease_of(folder)
    base = _LEAF_BASE.get(crop, (70, 120, 60))

    # Background: soil / other foliage, varied so the model cannot cheat on it.
    bg = Image.new("RGB", (size, size), tuple(rng.randint(58, 96) for _ in range(3)))
    bg_draw = ImageDraw.Draw(bg)
    for _ in range(rng.randint(6, 14)):
        x, y = rng.randint(0, size), rng.randint(0, size)
        r = rng.randint(10, 60)
        bg_draw.ellipse((x - r, y - r, x + r, y + r), fill=tuple(rng.randint(40, 110) for _ in range(3)))

    # Leaf on its own layer so it can be rotated cleanly.
    leaf = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(leaf)
    cx, cy = size // 2 + rng.randint(-12, 12), size // 2 + rng.randint(-12, 12)
    w = int(size * rng.uniform(0.34, 0.44))
    h = int(size * rng.uniform(0.40, 0.50))
    jitter = tuple(max(0, min(255, c + rng.randint(-18, 18))) for c in base)
    d.ellipse((cx - w, cy - h, cx + w, cy + h), fill=(*jitter, 255))
    # Pointed tip.
    d.polygon([(cx, cy - h - 20), (cx - 18, cy - h + 18), (cx + 18, cy - h + 18)], fill=(*jitter, 255))
    # Midrib + veins.
    vein = tuple(max(0, c - 35) for c in jitter)
    d.line((cx, cy - h, cx, cy + h), fill=(*vein, 255), width=2)
    for i in range(-3, 4):
        yy = cy + i * h // 4
        d.line((cx, yy, cx - w + 8, yy + 16), fill=(*vein, 180), width=1)
        d.line((cx, yy, cx + w - 8, yy + 16), fill=(*vein, 180), width=1)

    # Lesions.
    n_lesions = 0 if disease == "healthy" else rng.randint(8, 18)
    for _ in range(n_lesions):
        lx = cx + rng.randint(-w + 12, w - 12)
        ly = cy + rng.randint(-h + 12, h - 12)
        _lesion(d, rng, lx, ly, disease)

    leaf = leaf.rotate(rng.uniform(-20, 20), resample=Image.Resampling.BICUBIC, center=(cx, cy))
    bg.paste(leaf, (0, 0), leaf)

    # Sensor-like noise and soft focus.
    noise = Image.effect_noise((size, size), rng.uniform(8, 20)).convert("L")
    bg = Image.composite(bg, Image.new("RGB", (size, size), (20, 30, 15)), noise.point(lambda v: 255 if v > 128 else 30))
    bg = bg.filter(ImageFilter.GaussianBlur(rng.uniform(0.2, 0.9)))
    return bg


def generate_synthetic(out_dir: Path, per_class: int = 120, size: int = 224, seed: int = 42) -> None:
    """Write ``per_class`` synthetic images for every class into ``out_dir``."""
    rng = random.Random(seed)
    for folder in CLASS_FOLDERS:
        class_dir = out_dir / folder
        class_dir.mkdir(parents=True, exist_ok=True)
        for i in range(per_class):
            img = _make_leaf_image(rng, size, folder)
            img.save(class_dir / f"{folder}_{i:04d}.jpg", quality=90)
        print(f"  generated {per_class:3d} images -> {class_dir}")


def download_plantvillage(raw_dir: Path, keep_known: bool = False) -> bool:
    """Try to download PlantVillage via TFDS. Return True on success.

    Args:
        raw_dir: destination for extracted class folders.
        keep_known: when True, only extract the 14 classes the app supports.
    """
    try:
        import tensorflow_datasets as tfds  # type: ignore
    except ImportError:
        print("[data] tensorflow-datasets not installed; skipping real download.")
        return False
    try:
        builder = tfds.builder("plant_village")
        builder.download_and_prepare()
        names = builder.info.features["label"].names
        count = 0
        skipped = 0
        for split in builder.info.splits:
            for example in tfds.as_numpy(builder.as_dataset(split=split)):
                label = names[int(example["label"])]
                folder = canonical_folder(label) if keep_known else label.replace(" ", "_")
                if folder is None:
                    skipped += 1
                    continue
                class_dir = raw_dir / folder
                class_dir.mkdir(parents=True, exist_ok=True)
                Image.fromarray(example["image"]).save(class_dir / f"{split}_{count:06d}.jpg")
                count += 1
        print(f"[data] extracted {count} PlantVillage images into {raw_dir} (skipped {skipped} unsupported).")
        return count > 0
    except Exception as exc:  # noqa: BLE001 - any TFDS/network failure falls back
        print(f"[data] PlantVillage download failed ({exc}); falling back to synthetic data.")
        return False


def split_dataset(
    raw_dir: Path,
    out_dir: Path,
    seed: int = 42,
    train: float = 0.70,
    val: float = 0.15,
    keep_known: bool = False,
    max_per_class: int = 0,
) -> dict:
    """Stratify ``raw_dir`` into train/val/test under ``out_dir`` and return counts.

    Args:
        raw_dir: class-folder image source.
        out_dir: destination dataset root.
        seed: shuffle seed.
        train: train fraction.
        val: validation fraction (test gets the rest).
        keep_known: only keep the app's 14 supported classes, renamed canonically.
        max_per_class: cap train images per class (0 = no cap). Val/test are
            capped at ``max(10, max_per_class // 5)``.
    """
    rng = random.Random(seed)
    summary: dict[str, dict[str, int]] = {}
    for split in ("train", "val", "test"):
        (out_dir / split).mkdir(parents=True, exist_ok=True)
    caps = {
        "train": max_per_class,
        "val": max(10, max_per_class // 5) if max_per_class else 0,
        "test": max(10, max_per_class // 5) if max_per_class else 0,
    }
    for class_dir in sorted(p for p in raw_dir.iterdir() if p.is_dir()):
        canonical = canonical_folder(class_dir.name)
        if keep_known and canonical is None:
            continue
        out_name = canonical or class_dir.name
        files = sorted(class_dir.glob("*.[jJ][pP][gG]")) + sorted(class_dir.glob("*.[pP][nN][gG]"))
        if not files:
            continue
        rng.shuffle(files)
        n = len(files)
        n_train = max(1, math.floor(n * train))
        n_val = max(1, math.floor(n * val)) if n >= 3 else 0
        if n_train + n_val >= n:
            n_train, n_val = max(1, n - 2), 1
        parts = {
            "train": files[:n_train],
            "val": files[n_train : n_train + n_val],
            "test": files[n_train + n_val :],
        }
        summary[out_name] = {}
        for split, split_files in parts.items():
            if caps[split]:
                split_files = split_files[: caps[split]]
            dest = out_dir / split / out_name
            dest.mkdir(parents=True, exist_ok=True)
            for f in split_files:
                shutil.copy2(f, dest / f.name)
            summary[out_name][split] = len(split_files)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    here = Path(__file__).resolve().parent
    parser.add_argument("--source", choices=["auto", "tfds", "synthetic", "path"], default="auto")
    parser.add_argument("--raw-dir", type=Path, default=here / "raw")
    parser.add_argument("--out-dir", type=Path, default=here / "dataset")
    parser.add_argument("--per-class", type=int, default=120, help="synthetic images per class")
    parser.add_argument("--size", type=int, default=224, help="synthetic image size")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--clean", action="store_true", help="delete raw and split folders first")
    parser.add_argument(
        "--keep-known-classes", action="store_true", help="keep only the 14 classes the app supports"
    )
    parser.add_argument(
        "--max-per-class", type=int, default=0, help="cap train images per class for CPU-friendly training (0 = no cap)"
    )
    args = parser.parse_args()

    if args.clean:
        for p in (args.raw_dir, args.out_dir):
            if p.exists():
                shutil.rmtree(p)

    got_real = False
    if args.source in ("auto", "tfds"):
        got_real = download_plantvillage(args.raw_dir, keep_known=args.keep_known_classes)
    if args.source == "path":
        if not args.raw_dir.exists():
            raise SystemExit(f"--raw-dir {args.raw_dir} does not exist")
        got_real = True

    if not got_real:
        print("[data] Generating synthetic PlantVillage-style sample dataset ...")
        generate_synthetic(args.raw_dir, per_class=args.per_class, size=args.size, seed=args.seed)

    summary = split_dataset(
        args.raw_dir,
        args.out_dir,
        seed=args.seed,
        keep_known=args.keep_known_classes,
        max_per_class=args.max_per_class,
    )
    (args.out_dir / "split_summary.json").write_text(json.dumps(summary, indent=2))
    totals = {s: sum(v.get(s, 0) for v in summary.values()) for s in ("train", "val", "test")}
    print(f"[data] split complete: {len(summary)} classes, {totals}")
    print(f"[data] dataset root: {args.out_dir}")


if __name__ == "__main__":
    main()
