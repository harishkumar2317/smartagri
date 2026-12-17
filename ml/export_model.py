"""Export the trained model and class names for the backend.

Produces ``ml/outputs/export/model.keras``, ``class_names.json`` and
``metadata.json``.  The backend loads these artifacts at startup.

Usage::

    python ml/export_model.py --model ml/outputs/crop_disease_mobilenetv2.keras
"""
from __future__ import annotations

import argparse
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path


def main() -> None:
    here = Path(__file__).resolve().parent
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model", type=Path, default=here / "outputs" / "crop_disease_mobilenetv2.keras")
    p.add_argument("--class-names", type=Path, default=None)
    p.add_argument("--output-dir", type=Path, default=here / "outputs" / "export")
    args = p.parse_args()

    if not args.model.exists():
        raise SystemExit(f"Model not found: {args.model}. Train it first: python ml/train.py --quick")
    class_names_path = args.class_names or args.model.parent / "class_names.json"
    if not class_names_path.exists():
        raise SystemExit(f"class_names.json not found: {class_names_path}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(args.model, args.output_dir / "model.keras")
    shutil.copy2(class_names_path, args.output_dir / "class_names.json")
    class_names = json.loads(class_names_path.read_text())
    metadata = {
        "exported_at": datetime.now(timezone.utc).isoformat(),
        "source_model": str(args.model),
        "num_classes": len(class_names),
        "classes": class_names,
        "input_shape": [224, 224, 3],
        "preprocessing": "mobilenet_v2.preprocess_input (pixels scaled to [-1, 1])",
    }
    (args.output_dir / "metadata.json").write_text(json.dumps(metadata, indent=2))
    print(f"Exported {len(class_names)} classes to {args.output_dir}")


if __name__ == "__main__":
    main()
