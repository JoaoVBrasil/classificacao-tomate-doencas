"""Desenha máscaras binárias de folha para uma amostra estratificada."""
from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

import cv2
import numpy as np

from tomato_pdi.pipeline import CLASSES, IMAGE_SUFFIXES, natural_key, read_image

MANIFEST_FIELDS = ("classe", "imagem", "mascara", "origem")
WINDOW_NAME = "Anotacao manual de folha"


def sample_images(
    dataset_dir: Path, samples_per_class: int = 10, seed: int = 42
) -> list[tuple[str, Path]]:
    """Seleciona imagens aleatórias, sem reposição, em igual número por classe."""
    if samples_per_class < 1:
        raise ValueError("samples_per_class deve ser pelo menos 1.")

    rng = random.Random(seed)
    selected: list[tuple[str, Path]] = []
    for label in CLASSES:
        class_dir = dataset_dir / label
        if not class_dir.is_dir():
            raise FileNotFoundError(f"Diretório da classe não encontrado: {class_dir}")
        images = sorted(
            (path for path in class_dir.iterdir() if path.suffix.lower() in IMAGE_SUFFIXES),
            key=natural_key,
        )
        if len(images) < samples_per_class:
            raise ValueError(
                f"{class_dir} tem {len(images)} imagens; "
                f"são necessárias {samples_per_class}."
            )
        selected.extend(
            (label, path) for path in rng.sample(images, samples_per_class)
        )
    return selected


def _read_manifest(path: Path) -> dict[tuple[str, str], dict[str, str]]:
    if not path.exists():
        return {}
    with path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames is None or not set(MANIFEST_FIELDS).issubset(reader.fieldnames):
            raise ValueError(f"Manifesto inválido: {path}")
        rows = list(reader)
    for row in rows:
        if not row.get("origem"):
            row["origem"] = "anotacao_manual_equipe"
    return {(row["classe"], row["imagem"]): row for row in rows}


def _write_manifest(path: Path, rows: dict[tuple[str, str], dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=MANIFEST_FIELDS, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows[key] for key in sorted(rows))


def _display(image: np.ndarray, mask: np.ndarray, scale: float, brush: int) -> np.ndarray:
    overlay = image.copy()
    overlay[mask > 0] = (0, 220, 0)
    blended = cv2.addWeighted(image, 0.55, overlay, 0.45, 0)
    height, width = image.shape[:2]
    display = cv2.resize(
        blended,
        (max(1, round(width * scale)), max(1, round(height * scale))),
        interpolation=cv2.INTER_NEAREST,
    )
    cv2.putText(
        display,
        f"Folha (inclui lesoes): verde | esquerdo: pintar | direito: apagar | pincel: {brush}px",
        (8, 22),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )
    cv2.putText(
        display,
        "s: salvar/proxima | n: pular | q: sair | +/-: pincel",
        (8, 44),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.48,
        (255, 255, 255),
        2,
        cv2.LINE_AA,
    )
    return display


def annotate(
    dataset_dir: Path,
    output_dir: Path,
    samples_per_class: int = 10,
    seed: int = 42,
    initial_masks_dir: Path | None = None,
) -> None:
    selected = sample_images(dataset_dir, samples_per_class, seed)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = output_dir / "annotations.csv"
    records = _read_manifest(manifest_path)
    initial_records = (
        _read_manifest(initial_masks_dir / "annotations.csv")
        if initial_masks_dir is not None
        else {}
    )
    completed = 0

    try:
        for index, (label, image_path) in enumerate(selected, start=1):
            image = read_image(image_path)
            image_relative = image_path.relative_to(dataset_dir).as_posix()
            key = (label, image_relative)
            mask_relative = Path("masks") / label / f"{image_path.name}.png"
            mask_path = output_dir / mask_relative
            existing = records.get(key)
            if existing and mask_path.is_file():
                loaded = cv2.imread(str(mask_path), cv2.IMREAD_GRAYSCALE)
                if loaded is not None and loaded.shape == image.shape[:2]:
                    mask = np.where(loaded > 0, 255, 0).astype(np.uint8)
                else:
                    mask = np.zeros(image.shape[:2], dtype=np.uint8)
            elif initial_masks_dir is not None:
                initial = initial_records.get(key)
                if initial is None:
                    raise ValueError(f"Máscara inicial não encontrada para {image_relative}")
                initial_path = initial_masks_dir / initial["mascara"]
                loaded = cv2.imread(str(initial_path), cv2.IMREAD_GRAYSCALE)
                if loaded is None or loaded.shape != image.shape[:2]:
                    raise ValueError(f"Máscara inicial inválida: {initial_path}")
                mask = np.where(loaded > 0, 255, 0).astype(np.uint8)
            else:
                mask = np.zeros(image.shape[:2], dtype=np.uint8)

            height, width = image.shape[:2]
            scale = min(1.0, 850 / max(height, width))
            display_width = max(1, round(width * scale))
            display_height = max(1, round(height * scale))
            brush = 4
            previous: tuple[int, int] | None = None
            drawing_value = 255

            def draw(event: int, x: int, y: int, flags: int, _: object) -> None:
                nonlocal previous, drawing_value
                point = (
                    min(width - 1, int(x / scale)),
                    min(height - 1, int(y / scale)),
                )
                if event == cv2.EVENT_LBUTTONDOWN:
                    drawing_value = 255
                    previous = point
                    cv2.circle(mask, point, brush, drawing_value, thickness=-1)
                elif event == cv2.EVENT_RBUTTONDOWN:
                    drawing_value = 0
                    previous = point
                    cv2.circle(mask, point, brush, drawing_value, thickness=-1)
                elif event == cv2.EVENT_MOUSEMOVE and flags & cv2.EVENT_FLAG_LBUTTON:
                    drawing_value = 255
                    cv2.line(mask, previous or point, point, drawing_value, brush * 2)
                    previous = point
                elif event == cv2.EVENT_MOUSEMOVE and flags & cv2.EVENT_FLAG_RBUTTON:
                    drawing_value = 0
                    cv2.line(mask, previous or point, point, drawing_value, brush * 2)
                    previous = point
                elif event == cv2.EVENT_LBUTTONUP or event == cv2.EVENT_RBUTTONUP:
                    previous = None

            cv2.namedWindow(WINDOW_NAME, cv2.WINDOW_NORMAL)
            cv2.resizeWindow(WINDOW_NAME, display_width, display_height)
            cv2.setMouseCallback(WINDOW_NAME, draw)
            print(f"[{index}/{len(selected)}] {label}/{image_path.name}")

            while True:
                cv2.imshow(WINDOW_NAME, _display(image, mask, scale, brush))
                key_code = cv2.waitKey(20) & 0xFF
                if key_code == ord("s"):
                    if not np.any(mask):
                        print("A máscara está vazia; pinte a folha antes de salvar.")
                        continue
                    mask_path.parent.mkdir(parents=True, exist_ok=True)
                    if not cv2.imwrite(str(mask_path), mask):
                        raise OSError(f"Não foi possível salvar a máscara: {mask_path}")
                    records[key] = {
                        "classe": label,
                        "imagem": image_relative,
                        "mascara": mask_relative.as_posix(),
                        "origem": (
                            "grabcut_revisada_no_anotador"
                            if initial_masks_dir is not None
                            else "anotacao_manual_equipe"
                        ),
                    }
                    _write_manifest(manifest_path, records)
                    completed += 1
                    break
                if key_code in (ord("n"), 27):
                    break
                if key_code == ord("q"):
                    cv2.destroyAllWindows()
                    print(f"Anotações salvas nesta sessão: {completed}")
                    return
                if key_code in (ord("+"), ord("=")):
                    brush = min(40, brush + 1)
                elif key_code in (ord("-"), ord("_")):
                    brush = max(1, brush - 1)
    finally:
        cv2.destroyAllWindows()
    print(f"Anotações salvas nesta sessão: {completed}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Desenha máscaras manuais de folha em uma amostra estratificada."
    )
    parser.add_argument("--dataset-dir", type=Path, default=Path("images/tomato_subset"))
    parser.add_argument("--output-dir", type=Path, default=Path("annotations/manual_masks"))
    parser.add_argument("--samples-per-class", type=int, default=10)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--initial-masks-dir", type=Path, default=None)
    args = parser.parse_args()
    annotate(
        args.dataset_dir,
        args.output_dir,
        args.samples_per_class,
        args.seed,
        args.initial_masks_dir,
    )


if __name__ == "__main__":
    main()
