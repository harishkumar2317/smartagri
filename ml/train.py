"""Two-phase transfer-learning training for the crop disease classifier.

Phase 1 trains a new classification head on a frozen MobileNetV2 backbone.
Phase 2 unfreezes the top layers and fine-tunes them at a lower learning rate.

Usage::

    python ml/train.py --quick     # CPU-friendly pipeline check (few epochs)
    python ml/train.py             # full run once the real dataset is prepared
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import tensorflow as tf  # noqa: E402
from sklearn.metrics import classification_report, confusion_matrix  # noqa: E402
from sklearn.utils.class_weight import compute_class_weight  # noqa: E402
from tensorflow import keras  # noqa: E402

SEED = 42
IMG_SIZE = 224


def parse_args() -> argparse.Namespace:
    here = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data-dir", type=Path, default=here / "data" / "dataset")
    p.add_argument("--output-dir", type=Path, default=here / "outputs")
    p.add_argument("--epochs", type=int, default=15, help="phase-1 epochs")
    p.add_argument("--fine-tune-epochs", type=int, default=10, help="phase-2 epochs")
    p.add_argument("--fine-tune-at", type=int, default=40, help="unfreeze the top N layers")
    p.add_argument("--batch-size", type=int, default=32)
    p.add_argument("--learning-rate", type=float, default=1e-3)
    p.add_argument("--fine-tune-lr", type=float, default=1e-4)
    p.add_argument("--quick", action="store_true", help="few epochs and capped steps for a fast CPU check")
    p.add_argument("--seed", type=int, default=SEED)
    return p.parse_args()


def load_data(data_dir: Path, batch_size: int, seed: int):
    """Load train/val/test datasets, aligned on the training class order."""
    train_ds = keras.utils.image_dataset_from_directory(
        data_dir / "train", image_size=(IMG_SIZE, IMG_SIZE), batch_size=batch_size, seed=seed, label_mode="int"
    )
    class_names = train_ds.class_names
    val_ds = keras.utils.image_dataset_from_directory(
        data_dir / "val", image_size=(IMG_SIZE, IMG_SIZE), batch_size=batch_size, seed=seed,
        label_mode="int", class_names=class_names,
    )
    test_ds = keras.utils.image_dataset_from_directory(
        data_dir / "test", image_size=(IMG_SIZE, IMG_SIZE), batch_size=batch_size, seed=seed,
        label_mode="int", class_names=class_names, shuffle=False,
    )
    autotune = tf.data.AUTOTUNE
    return (
        train_ds.cache().shuffle(1000, seed=seed).prefetch(autotune),
        val_ds.cache().prefetch(autotune),
        test_ds.cache().prefetch(autotune),
        class_names,
    )


def compute_weights(train_ds) -> dict[int, float]:
    """Balanced class weights from the training labels."""
    labels = np.concatenate([y.numpy() for _, y in train_ds], axis=0)
    classes = np.unique(labels)
    weights = compute_class_weight("balanced", classes=classes, y=labels)
    return {int(c): float(w) for c, w in zip(classes, weights)}


def build_model(num_classes: int) -> tuple[keras.Model, keras.Model]:
    """Build the MobileNetV2 classifier. Returns (model, base_model)."""
    augmentation = keras.Sequential(
        [
            keras.layers.RandomFlip("horizontal"),
            keras.layers.RandomRotation(0.10),
            keras.layers.RandomZoom(0.10),
            keras.layers.RandomBrightness(0.10),
            keras.layers.RandomContrast(0.10),
        ],
        name="augmentation",
    )
    try:
        base = keras.applications.MobileNetV2(
            input_shape=(IMG_SIZE, IMG_SIZE, 3), include_top=False, weights="imagenet"
        )
    except Exception as exc:  # noqa: BLE001 - offline environments cannot fetch ImageNet weights
        print(f"[train] WARNING: ImageNet weights unavailable ({exc}); training from scratch.")
        base = keras.applications.MobileNetV2(input_shape=(IMG_SIZE, IMG_SIZE, 3), include_top=False, weights=None)
    base.trainable = False

    inputs = keras.Input(shape=(IMG_SIZE, IMG_SIZE, 3), name="leaf_image")
    x = augmentation(inputs)
    x = keras.applications.mobilenet_v2.preprocess_input(x)
    x = base(x, training=False)
    x = keras.layers.GlobalAveragePooling2D()(x)
    x = keras.layers.Dropout(0.3)(x)
    x = keras.layers.Dense(256, activation="relu")(x)
    x = keras.layers.Dropout(0.4)(x)
    outputs = keras.layers.Dense(num_classes, activation="softmax", name="predictions")(x)
    return keras.Model(inputs, outputs, name="crop_disease_mobilenetv2"), base


def callbacks_for(output_dir: Path, checkpoint: keras.callbacks.ModelCheckpoint | None = None) -> list[keras.callbacks.Callback]:
    """Training callbacks.

    A single ``ModelCheckpoint`` instance is shared between the two phases so
    fine-tuning cannot overwrite a better phase-1 checkpoint.
    """
    checkpoint = checkpoint or keras.callbacks.ModelCheckpoint(
        filepath=str(output_dir / "best_model.keras"),
        monitor="val_accuracy",
        save_best_only=True,
        verbose=1,
    )
    return [
        checkpoint,
        keras.callbacks.EarlyStopping(monitor="val_accuracy", patience=4, restore_best_weights=True, verbose=1),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=2, min_lr=1e-6, verbose=1),
    ]


def plot_curves(history_parts: list[dict], output_path: Path, boundary: int) -> None:
    """Save accuracy/loss curves with the phase boundary marked."""
    acc = [v for h in history_parts for v in h.get("accuracy", [])]
    val_acc = [v for h in history_parts for v in h.get("val_accuracy", [])]
    loss = [v for h in history_parts for v in h.get("loss", [])]
    val_loss = [v for h in history_parts for v in h.get("val_loss", [])]
    epochs = range(1, len(acc) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(13, 4.8))
    axes[0].plot(epochs, acc, label="train accuracy")
    axes[0].plot(epochs, val_acc, label="val accuracy")
    axes[0].axvline(boundary + 0.5, color="gray", linestyle="--", label="fine-tuning starts")
    axes[0].set(xlabel="Epoch", ylabel="Accuracy", title="Accuracy")
    axes[0].legend()
    axes[1].plot(epochs, loss, label="train loss")
    axes[1].plot(epochs, val_loss, label="val loss")
    axes[1].axvline(boundary + 0.5, color="gray", linestyle="--", label="fine-tuning starts")
    axes[1].set(xlabel="Epoch", ylabel="Loss", title="Loss")
    axes[1].legend()
    fig.tight_layout()
    fig.savefig(output_path, dpi=140)
    plt.close(fig)


def evaluate_and_report(model: keras.Model, test_ds, class_names: list[str], output_dir: Path) -> dict:
    """Run the test set and save classification report + confusion matrix."""
    probs = model.predict(test_ds, verbose=0)
    y_pred = np.argmax(probs, axis=1)
    y_true = np.concatenate([y.numpy() for _, y in test_ds], axis=0)
    acc = float((y_pred == y_true).mean())
    report_str = classification_report(y_true, y_pred, target_names=class_names, zero_division=0)
    report = classification_report(y_true, y_pred, target_names=class_names, zero_division=0, output_dict=True)
    (output_dir / "classification_report.txt").write_text(report_str)
    (output_dir / "classification_report.json").write_text(json.dumps(report, indent=2))

    cm = confusion_matrix(y_true, y_pred)
    fig, ax = plt.subplots(figsize=(11, 10))
    im = ax.imshow(cm, cmap="Greens")
    ax.set(xticks=range(len(class_names)), yticks=range(len(class_names)),
           xlabel="Predicted", ylabel="True", title=f"Confusion matrix (test accuracy {acc:.3f})")
    ax.set_xticklabels(class_names, rotation=90, fontsize=7)
    ax.set_yticklabels(class_names, fontsize=7)
    for i in range(cm.shape[0]):
        for j in range(cm.shape[1]):
            if cm[i, j]:
                ax.text(j, i, str(cm[i, j]), ha="center", va="center", fontsize=6,
                        color="white" if cm[i, j] > cm.max() / 2 else "black")
    fig.colorbar(im)
    fig.tight_layout()
    fig.savefig(output_dir / "confusion_matrix.png", dpi=140)
    plt.close(fig)
    return {"accuracy": acc, "macro_f1": float(report["macro avg"]["f1-score"])}


def main() -> None:
    args = parse_args()
    output_dir: Path = args.output_dir
    output_dir.mkdir(parents=True, exist_ok=True)
    keras.utils.set_random_seed(args.seed)

    if not (args.data_dir / "train").exists():
        raise SystemExit(
            f"No training data under {args.data_dir}. Run: python ml/data/prepare_dataset.py --source auto"
        )

    batch_size = 16 if args.quick else args.batch_size
    train_ds, val_ds, test_ds, class_names = load_data(args.data_dir, batch_size, args.seed)
    print(f"[train] classes ({len(class_names)}): {class_names}")

    class_weights = compute_weights(train_ds)
    print(f"[train] class weights: {class_weights}")

    model, base = build_model(len(class_names))
    model.compile(
        optimizer=keras.optimizers.Adam(args.learning_rate),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    model.summary()

    steps_per_epoch = 35 if args.quick else None
    validation_steps = 8 if args.quick else None
    phase1_epochs = 8 if args.quick else args.epochs
    phase2_epochs = 4 if args.quick else args.fine_tune_epochs
    fine_tune_at = 8 if args.quick else args.fine_tune_at
    checkpoint = keras.callbacks.ModelCheckpoint(
        filepath=str(output_dir / "best_model.keras"), monitor="val_accuracy", save_best_only=True, verbose=1
    )

    print(f"[train] phase 1: frozen backbone, {phase1_epochs} epoch(s)")
    history1 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=phase1_epochs,
        steps_per_epoch=steps_per_epoch,
        validation_steps=validation_steps,
        class_weight=class_weights,
        callbacks=callbacks_for(output_dir, checkpoint),
    )

    base.trainable = True
    for layer in base.layers[:-fine_tune_at]:
        layer.trainable = False
    for layer in base.layers:
        if isinstance(layer, keras.layers.BatchNormalization):
            layer.trainable = False
    model.compile(
        optimizer=keras.optimizers.Adam(args.fine_tune_lr),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"],
    )
    print(f"[train] phase 2: fine-tuning top {fine_tune_at} layers for {phase2_epochs} epoch(s)")
    history2 = model.fit(
        train_ds,
        validation_data=val_ds,
        epochs=phase2_epochs,
        steps_per_epoch=steps_per_epoch,
        validation_steps=validation_steps,
        class_weight=class_weights,
        callbacks=callbacks_for(output_dir, checkpoint),
    )

    best_path = output_dir / "best_model.keras"
    if best_path.exists():
        model = keras.models.load_model(best_path)
    model.save(output_dir / "crop_disease_mobilenetv2.keras")

    class_names_path = output_dir / "class_names.json"
    class_names_path.write_text(json.dumps(class_names, indent=2))
    plot_curves([history1.history, history2.history], output_dir / "training_curves.png", phase1_epochs)

    metrics = evaluate_and_report(model, test_ds, class_names, output_dir)
    summary = {
        "mode": "quick" if args.quick else "full",
        "classes": class_names,
        "num_classes": len(class_names),
        "phase1_epochs": phase1_epochs,
        "phase2_epochs": phase2_epochs,
        "fine_tune_at": fine_tune_at,
        "batch_size": batch_size,
        "test_accuracy": metrics["accuracy"],
        "test_macro_f1": metrics["macro_f1"],
        "best_val_accuracy": float(max(history1.history.get("val_accuracy", [0]) + history2.history.get("val_accuracy", [0]))),
        "note": (
            "Quick mode verifies the pipeline; these numbers are not representative of field accuracy."
            if args.quick else "Full training run."
        ),
    }
    (output_dir / "training_summary.json").write_text(json.dumps(summary, indent=2))
    print(f"[train] done. test accuracy={metrics['accuracy']:.4f} macro-F1={metrics['macro_f1']:.4f}")
    print(f"[train] artifacts in {output_dir}")


if __name__ == "__main__":
    main()
