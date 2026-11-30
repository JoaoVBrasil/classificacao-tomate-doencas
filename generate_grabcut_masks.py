"""Generate GrabCut reference masks for a reproducible automatic comparison."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

import cv2
import numpy as np

from annotate import sample_images
from tomato_pdi.pipeline import grabcut_mask, read_image

MANIFEST_FIELDS = ("classe", "imagem", "mascara", "origem")


def generate_masks(
    dataset_dir: Path,
    output_dir: Path,
    samples_per_class: int = 10,
    seed: int = 42,
) -> Path:
    selected = sample_images(dataset_dir, samples_per_class, seed)
    rows = []
    for label, image_path in selected:
        image = read_image(image_path)
        mask = grabcut_mask(image)
        if mask.shape != image.shape[:2] or not np.any(mask):
            raise ValueError(f"GrabCut gerou máscara inválida para {image_path}")

        image_relative = image_path.relative_to(dataset_dir).as_posix()
        mask_relative = Path("masks") / label / f"{image_path.name}.png"
        mask_path = output_dir / mask_relative
        mask_path.parent.mkdir(parents=True, exist_ok=True)
        if not cv2.imwrite(str(mask_path), mask):
            raise OSError(f"Não foi possível salvar a máscara: {mask_path}")
        rows.append(
            {
                "classe": label,
                "imagem": image_relative,
                "mascara": mask_relative.as_posix(),
                "origem": "grabcut_automatico",
            }
        )

    manifest_path = output_dir / "annotations.csv"
    output_dir.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=MANIFEST_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    return manifest_path


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Gera máscaras de referência automáticas com GrabCut; não são manuais."
    )
    parser.add_argument("--dataset-dir", type=Path, default=Path("images/tomato_subset"))
    parser.add_argument(
        "--output-dir", type=Path, default=Path("annotations/grabcut_reference")
    )
    parser.add_argument("--samples-per-class", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    manifest = generate_masks(
        args.dataset_dir, args.output_dir, args.samples_per_class, args.seed
    )
    print(f"Máscaras automáticas gravadas: {manifest}")


if __name__ == "__main__":
    main()
