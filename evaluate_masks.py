"""Compare HSV+morphology segmentation with reference masks and report their provenance."""
from __future__ import annotations

import argparse
import csv
from collections import Counter
from pathlib import Path, PurePosixPath

import cv2
import numpy as np

from tomato_pdi.pipeline import CLASSES, hsv_mask, morph_mask, overlap_scores, read_image

MANIFEST_FIELDS = ("classe", "imagem", "mascara")
SOURCE_FIELD = "origem"


def _safe_relative_path(value: str, field: str) -> Path:
    path = PurePosixPath(value)
    if path.is_absolute() or ".." in path.parts or not path.parts:
        raise ValueError(f"Caminho inválido em {field}: {value}")
    return Path(*path.parts)


def evaluate_annotations(
    dataset_dir: Path, annotations_csv: Path, expected_per_class: int = 10
) -> tuple[list[dict[str, str | float]], list[dict[str, str | float]]]:
    if expected_per_class < 1:
        raise ValueError("expected_per_class deve ser pelo menos 1.")
    with annotations_csv.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or not set(MANIFEST_FIELDS).issubset(reader.fieldnames):
            raise ValueError(f"Manifesto inválido: {annotations_csv}")
        annotations = list(reader)
    if not annotations:
        raise ValueError(f"Nenhuma anotação encontrada em {annotations_csv}")
    origins = {
        row.get(SOURCE_FIELD) or "origem_nao_informada" for row in annotations
    }
    if len(origins) != 1:
        raise ValueError("O manifesto mistura origens de máscaras diferentes.")
    origin = origins.pop()
    if any(row["classe"] not in CLASSES for row in annotations):
        unknown = sorted({row["classe"] for row in annotations} - set(CLASSES))
        raise ValueError(f"Classe desconhecida no manifesto: {', '.join(unknown)}")
    counts = Counter(row["classe"] for row in annotations)
    unbalanced = {
        label: counts[label] for label in CLASSES if counts[label] != expected_per_class
    }
    if unbalanced:
        details = ", ".join(
            f"{label}: {count} (esperado {expected_per_class})"
            for label, count in unbalanced.items()
        )
        raise ValueError(f"Amostra incompleta ou desbalanceada: {details}")

    image_rows: list[dict[str, str | float]] = []
    seen: set[tuple[str, str]] = set()
    class_scores: dict[str, list[tuple[float, float]]] = {label: [] for label in CLASSES}
    for annotation in annotations:
        label = annotation["classe"]
        image_relative = _safe_relative_path(annotation["imagem"], "imagem")
        mask_relative = _safe_relative_path(annotation["mascara"], "mascara")
        if image_relative.parts[0] != label:
            raise ValueError(f"A imagem não pertence à classe declarada: {image_relative}")
        key = (label, image_relative.as_posix())
        if key in seen:
            raise ValueError(f"Imagem duplicada no manifesto: {image_relative}")
        seen.add(key)

        image = read_image(dataset_dir / image_relative)
        manual = cv2.imread(str(annotations_csv.parent / mask_relative), cv2.IMREAD_GRAYSCALE)
        if manual is None:
            raise ValueError(f"Não foi possível ler a máscara: {mask_relative}")
        if manual.shape != image.shape[:2]:
            raise ValueError(
                f"Dimensões incompatíveis em {mask_relative}: "
                f"{manual.shape} != {image.shape[:2]}"
            )
        reference = np.where(manual > 0, 255, 0).astype(np.uint8)
        if not np.any(reference):
            raise ValueError(f"A máscara de referência está vazia: {mask_relative}")

        predicted = morph_mask(hsv_mask(image))
        dice, iou = overlap_scores(predicted, reference)
        class_scores[label].append((dice, iou))
        image_rows.append(
            {
                "classe": label,
                "imagem": image_relative.as_posix(),
                "origem_referencia": origin,
                "dice": dice,
                "iou": iou,
            }
        )

    summary_rows: list[dict[str, str | float]] = []
    for label in CLASSES:
        scores = class_scores[label]
        if scores:
            summary_rows.append(
                {
                    "classe": label,
                    "origem_referencia": origin,
                    "n_imagens": len(scores),
                    "dice_medio": float(np.mean([score[0] for score in scores])),
                    "iou_medio": float(np.mean([score[1] for score in scores])),
                }
            )
    summary_rows.append(
        {
            "classe": "macro_classes",
            "origem_referencia": origin,
            "n_imagens": len(image_rows),
            "dice_medio": float(np.mean([row["dice_medio"] for row in summary_rows])),
            "iou_medio": float(np.mean([row["iou_medio"] for row in summary_rows])),
        }
    )
    return image_rows, summary_rows


def _write_csv(path: Path, rows: list[dict[str, str | float]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        raise ValueError(f"Nenhuma linha para escrever em {path}")
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Avalia HSV+morfologia contra máscaras de referência (Dice e IoU)."
    )
    parser.add_argument("--dataset-dir", type=Path, default=Path("images/tomato_subset"))
    parser.add_argument("--annotations-dir", type=Path, default=Path("annotations/manual_masks"))
    parser.add_argument("--output-dir", type=Path, default=None)
    parser.add_argument("--expected-per-class", type=int, default=10)
    args = parser.parse_args()
    annotations_csv = args.annotations_dir / "annotations.csv"
    output_dir = args.output_dir or args.annotations_dir
    image_rows, summary_rows = evaluate_annotations(
        args.dataset_dir, annotations_csv, args.expected_per_class
    )
    _write_csv(output_dir / "metricas_por_imagem.csv", image_rows)
    _write_csv(output_dir / "metricas_resumo.csv", summary_rows)
    print(f"Imagens avaliadas: {len(image_rows)}")
    for row in summary_rows:
        print(
            f"{row['classe']}: Dice={row['dice_medio']:.4f}, "
            f"IoU={row['iou_medio']:.4f}, n={row['n_imagens']}"
        )


if __name__ == "__main__":
    main()
