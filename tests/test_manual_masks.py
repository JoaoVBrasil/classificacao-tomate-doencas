import csv
from pathlib import Path

import cv2
import numpy as np
import pytest

from annotate import sample_images
from evaluate_masks import evaluate_annotations
from generate_grabcut_masks import generate_masks
from tomato_pdi.pipeline import CLASSES, hsv_mask, morph_mask


def _synthetic_leaf() -> np.ndarray:
    image = np.full((64, 64, 3), (190, 190, 190), dtype=np.uint8)
    cv2.ellipse(image, (32, 32), (20, 14), 0, 0, 360, (40, 160, 50), -1)
    return image


def test_sample_images_selects_equal_count_per_class_deterministically(tmp_path: Path) -> None:
    for label in CLASSES:
        class_dir = tmp_path / label
        class_dir.mkdir()
        for index in range(3):
            cv2.imwrite(str(class_dir / f"image_{index}.png"), _synthetic_leaf())

    first = sample_images(tmp_path, samples_per_class=2, seed=7)
    second = sample_images(tmp_path, samples_per_class=2, seed=7)

    assert first == second
    assert {label: sum(item[0] == label for item in first) for label in CLASSES} == {
        label: 2 for label in CLASSES
    }


def test_evaluate_annotations_reports_reference_mask_overlap(tmp_path: Path) -> None:
    dataset_dir = tmp_path / "dataset"
    annotation_dir = tmp_path / "annotations"
    image = _synthetic_leaf()
    mask = morph_mask(hsv_mask(image))
    annotations = []
    for label in CLASSES:
        relative_image = Path(label) / "leaf.png"
        image_path = dataset_dir / relative_image
        image_path.parent.mkdir(parents=True)
        cv2.imwrite(str(image_path), image)
        relative_mask = Path("masks") / label / "leaf.png"
        mask_path = annotation_dir / relative_mask
        mask_path.parent.mkdir(parents=True)
        cv2.imwrite(str(mask_path), mask)
        annotations.append(
            {
                "classe": label,
                "imagem": relative_image.as_posix(),
                "mascara": relative_mask.as_posix(),
            }
        )
    manifest = annotation_dir / "annotations.csv"
    with manifest.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=("classe", "imagem", "mascara"))
        writer.writeheader()
        writer.writerows(annotations)

    image_rows, summary_rows = evaluate_annotations(
        dataset_dir, manifest, expected_per_class=1
    )

    assert len(image_rows) == len(CLASSES)
    assert image_rows[0]["dice"] == pytest.approx(1.0)
    assert image_rows[0]["iou"] == pytest.approx(1.0)
    assert image_rows[0]["origem_referencia"] == "origem_nao_informada"
    assert summary_rows[-1]["classe"] == "macro_classes"
    assert summary_rows[-1]["dice_medio"] == pytest.approx(1.0)
    assert summary_rows[-1]["origem_referencia"] == "origem_nao_informada"


def test_grabcut_reference_masks_are_marked_automatic(tmp_path: Path) -> None:
    dataset_dir = tmp_path / "dataset"
    output_dir = tmp_path / "grabcut_reference"
    image = _synthetic_leaf()
    for label in CLASSES:
        class_dir = dataset_dir / label
        class_dir.mkdir(parents=True)
        for index in range(2):
            cv2.imwrite(str(class_dir / f"leaf_{index}.png"), image)

    manifest = generate_masks(dataset_dir, output_dir, samples_per_class=1, seed=3)
    image_rows, summary_rows = evaluate_annotations(
        dataset_dir, manifest, expected_per_class=1
    )

    assert len(image_rows) == len(CLASSES)
    assert {row["origem_referencia"] for row in image_rows} == {"grabcut_automatico"}
    assert summary_rows[-1]["origem_referencia"] == "grabcut_automatico"


def test_evaluate_annotations_rejects_mixed_reference_origins(tmp_path: Path) -> None:
    dataset_dir = tmp_path / "dataset"
    annotation_dir = tmp_path / "annotations"
    image = _synthetic_leaf()
    annotations = []
    for index, label in enumerate(CLASSES):
        relative_image = Path(label) / "leaf.png"
        image_path = dataset_dir / relative_image
        image_path.parent.mkdir(parents=True)
        cv2.imwrite(str(image_path), image)
        relative_mask = Path("masks") / label / "leaf.png"
        mask_path = annotation_dir / relative_mask
        mask_path.parent.mkdir(parents=True)
        cv2.imwrite(str(mask_path), morph_mask(hsv_mask(image)))
        annotations.append(
            {
                "classe": label,
                "imagem": relative_image.as_posix(),
                "mascara": relative_mask.as_posix(),
                "origem": "grabcut_automatico" if index == 0 else "anotacao_manual_equipe",
            }
        )
    manifest = annotation_dir / "annotations.csv"
    with manifest.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file, fieldnames=("classe", "imagem", "mascara", "origem")
        )
        writer.writeheader()
        writer.writerows(annotations)

    with pytest.raises(ValueError, match="mistura origens"):
        evaluate_annotations(dataset_dir, manifest, expected_per_class=1)


def test_evaluate_annotations_rejects_empty_manual_mask(tmp_path: Path) -> None:
    dataset_dir = tmp_path / "dataset"
    annotation_dir = tmp_path / "annotations"
    annotations = []
    for index, label in enumerate(CLASSES):
        relative_image = Path(label) / "leaf.png"
        image_path = dataset_dir / relative_image
        image_path.parent.mkdir(parents=True)
        image = _synthetic_leaf()
        cv2.imwrite(str(image_path), image)
        relative_mask = Path("masks") / label / "leaf.png"
        mask_path = annotation_dir / relative_mask
        mask_path.parent.mkdir(parents=True)
        manual = np.zeros((64, 64), dtype=np.uint8) if index == 0 else morph_mask(hsv_mask(image))
        cv2.imwrite(str(mask_path), manual)
        annotations.append(
            {
                "classe": label,
                "imagem": relative_image.as_posix(),
                "mascara": relative_mask.as_posix(),
            }
        )
    manifest = annotation_dir / "annotations.csv"
    with manifest.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=("classe", "imagem", "mascara"))
        writer.writeheader()
        writer.writerows(annotations)

    with pytest.raises(ValueError, match="referência está vazia"):
        evaluate_annotations(dataset_dir, manifest, expected_per_class=1)


def test_evaluate_annotations_rejects_incomplete_strata(tmp_path: Path) -> None:
    manifest = tmp_path / "annotations.csv"
    with manifest.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=("classe", "imagem", "mascara"))
        writer.writeheader()
        writer.writerow(
            {"classe": CLASSES[0], "imagem": f"{CLASSES[0]}/leaf.png", "mascara": "leaf.png"}
        )

    with pytest.raises(ValueError, match="incompleta ou desbalanceada"):
        evaluate_annotations(tmp_path / "dataset", manifest, expected_per_class=1)
