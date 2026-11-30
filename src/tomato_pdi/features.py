"""Extração de atributos da M3 (reaproveita as funções da M2).

Variantes de região, usadas na ablação de segmentação:
  - ``sem_mascara``: imagem inteira (nenhuma segmentação);
  - ``hsv``: limiar HSV + maior componente (sem morfologia);
  - ``hsv_morfologia``: limiar HSV + abertura 3x3 + fechamento 5x5 (M2).
  - ``grabcut``: GrabCut inicializado por um retângulo central, sem limiar HSV fixo.

Grupos de atributos (usados na ablação de atributos):
  - geometria: área, perímetro, circularidade (da máscara);
  - cor_media: médias H, S, V, L, a, b dentro da região;
  - textura_glcm: contraste, homogeneidade e energia (M2);
  - cor_hist: histograma normalizado de H (8 faixas) dentro da região;
  - lesao: fração da folha fora da faixa verde, nº de manchas e tamanho médio.
"""
from __future__ import annotations

import csv
from pathlib import Path

import cv2
import numpy as np

from .pipeline import (
    extract_features,
    grabcut_mask,
    hsv_mask,
    largest_component,
    morph_mask,
    read_image,
)

VARIANTS = ("sem_mascara", "hsv", "hsv_morfologia", "grabcut")

GROUPS: dict[str, tuple[str, ...]] = {
    "geometria": ("area_percent", "perimeter_px", "circularity"),
    "cor_media": (
        "mean_hue_opencv_0_179",
        "mean_saturation_opencv_0_255",
        "mean_value_opencv_0_255",
        "mean_lab_l_0_255",
        "mean_lab_a_0_255",
        "mean_lab_b_0_255",
    ),
    "textura_glcm": ("glcm_contrast", "glcm_homogeneity", "glcm_energy"),
    "cor_hist": tuple(f"hist_h_{i}" for i in range(8)),
    "lesao": ("lesao_fracao", "lesao_n_manchas", "lesao_area_media_px"),
}
M2_GROUPS = ("geometria", "cor_media", "textura_glcm")


def preprocess_image(image: np.ndarray) -> np.ndarray:
    """Apply 3x3 median denoising and CLAHE to the Lab lightness channel."""
    if image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("O pré-processamento espera uma imagem BGR uint8 com três canais.")
    denoised = cv2.medianBlur(image, 3)
    lab = cv2.cvtColor(denoised, cv2.COLOR_BGR2LAB)
    lightness, a_channel, b_channel = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    adjusted = cv2.merge((clahe.apply(lightness), a_channel, b_channel))
    return cv2.cvtColor(adjusted, cv2.COLOR_LAB2BGR)


def region_for(image: np.ndarray, variant: str) -> np.ndarray:
    if variant == "sem_mascara":
        return np.full(image.shape[:2], 255, dtype=np.uint8)
    if variant == "hsv":
        return largest_component(hsv_mask(image))
    if variant == "hsv_morfologia":
        return morph_mask(hsv_mask(image))
    if variant == "grabcut":
        return grabcut_mask(image)
    raise ValueError(f"Variante desconhecida: {variant}")


def _fill_holes(mask: np.ndarray) -> np.ndarray:
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(mask)
    cv2.drawContours(filled, contours, -1, 255, thickness=cv2.FILLED)
    return filled


def extra_features(image: np.ndarray, region: np.ndarray) -> dict[str, float]:
    """Histograma de matiz e atributos de lesão dentro da região."""
    binary = region > 0
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    hue = hsv[..., 0][binary]
    hist, _ = np.histogram(hue, bins=8, range=(0, 180))
    hist = hist / max(1, hist.sum())

    # "Folha" = região preenchida; lesão = parte dela que não é verde saudável
    # (a faixa HSV de verde exclui marrom/amarelo, então lesões ficam de fora da
    # máscara e aparecem como buracos que o preenchimento recupera).
    leaf = _fill_holes(np.where(binary, 255, 0).astype(np.uint8)) > 0
    healthy_green = hsv_mask(image) > 0
    lesion = (leaf & ~healthy_green).astype(np.uint8)
    lesion = cv2.morphologyEx(lesion, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    count, _, stats, _ = cv2.connectedComponentsWithStats(lesion, connectivity=8)
    areas = stats[1:, cv2.CC_STAT_AREA]
    areas = areas[areas >= 4]
    leaf_area = max(1, int(np.count_nonzero(leaf)))
    out = {f"hist_h_{i}": float(hist[i]) for i in range(8)}
    out["lesao_fracao"] = float(areas.sum()) / leaf_area
    out["lesao_n_manchas"] = float(len(areas))
    out["lesao_area_media_px"] = float(areas.mean()) if len(areas) else 0.0
    return out


def features_for(image: np.ndarray, variant: str) -> dict[str, float]:
    region = region_for(image, variant)
    if not np.any(region):
        # Falha de segmentação: usa a imagem inteira e sinaliza.
        region = np.full(image.shape[:2], 255, dtype=np.uint8)
        failed = 1.0
    else:
        failed = 0.0
    feats = extract_features(image, region)
    feats.update(extra_features(image, region))
    feats["segmentacao_falhou"] = failed
    return feats


def extract_all(
    inventory_rows: list[dict[str, str]],
    dataset_dir: Path,
    output_dir: Path,
) -> dict[str, Path]:
    """Grava ``atributos_<variante>.csv`` com uma linha por imagem do inventário."""
    output_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    writers = {}
    files = {}
    try:
        for variant in VARIANTS:
            path = output_dir / f"atributos_{variant}.csv"
            paths[variant] = path
            files[variant] = path.open("w", newline="", encoding="utf-8")
        for n, row in enumerate(inventory_rows):
            image = read_image(dataset_dir / row["classe"] / row["imagem"])
            for variant in VARIANTS:
                feats = features_for(image, variant)
                record = {
                    "classe": row["classe"],
                    "imagem": row["imagem"],
                    "grupo": row["grupo"],
                    **feats,
                }
                if variant not in writers:
                    writers[variant] = csv.DictWriter(
                        files[variant], fieldnames=list(record), lineterminator="\n"
                    )
                    writers[variant].writeheader()
                writers[variant].writerow(record)
            if (n + 1) % 1000 == 0:
                print(f"  atributos: {n + 1}/{len(inventory_rows)}", flush=True)
    finally:
        for f in files.values():
            f.close()
    return paths
