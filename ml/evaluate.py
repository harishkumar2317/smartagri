"""Evaluate a trained model on the test split: accuracy, precision, recall, F1, confusion matrix.

Usage::

    python ml/evaluate.py --model ml/outputs/crop_disease_mobilenetv2.keras
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from sklearn.metrics import classification_report, confusion_matrix  # noqa: E402
from tensorflow import keras  # noqa: E402

IMG_SIZE = 224


def main() -> None:
    here = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", type=Path, default=here / "outputs" / "crop_disease_mobilenetv2.keras")
    p.add_argument("--data-dir", type=Path, default=here / "data" / "dataset")
    p.add_argument("--output-dir", type=Path, default=here / "outputs" / "evaluation")
    p.add_argument("--batch-size", type=int, default=32)
    args = p.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)

    class_names = json.loads((args.model.parent / "class_names.json").read_text())
    test_ds = keras.utils.image_dataset_from_directory(
        args.data_dir / "test",
        image_size=(IMG_SIZE, IMG_SIZE),
        batch_size=args.batch_size,
        label_mode="int",
        class_names=class_names,
        shuffle=False,
    )
    model = keras.models.load_model(args.model)
    probs = model.predict(test_ds, verbose=0)
    y_pred = np.argmax(probs, axis=1)
    y_true = np.concatenate([y.numpy() for _, y in test_ds], axis=0)

    acc = float((y_pred == y_true).mean())
    report_txt = classification_report(y_true, y_pred, target_names=class_names, zero_division=0)
    report = classification_report(y_true, y_pred, target_names=class_names, zero_division=0, output_dict=True)
    (args.output_dir / "classification_report.txt").write_text(report_txt)
    (args.output_dir / "metrics.json").write_text(json.dumps({"accuracy": acc, "report": report}, indent=2))

    cm = confusion_matrix(y_true, y_pred)
    fig, ax = plt.subplots(figsize=(11, 10))
    im = ax.imshow(cm, cmap="Greens")
    ax.set(xticks=range(len(class_names)), yticks=range(len(class_names)),
           xlabel="Predicted", ylabel="True", title=f"Confusion matrix (accuracy {acc:.3f})")
    ax.set_xticklabels(class_names, rotation=90, fontsize=7)
    ax.set_yticklabels(class_names, fontsize=7)
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            if cm[i, j]:
                ax.text(j, i, str(cm[i, j]), ha="center", va="center", fontsize=6)
    fig.colorbar(im)
    fig.tight_layout()
    fig.savefig(args.output_dir / "confusion_matrix.png", dpi=140)
    plt.close(fig)

    print(f"Test accuracy: {acc:.4f}  macro-F1: {report['macro avg']['f1-score']:.4f}")
    print(f"Reports written to {args.output_dir}")


if __name__ == "__main__":
    main()
