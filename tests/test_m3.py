"""Testes da M3: leitura de entradas, auditoria, atributos, divisão e falhas."""
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import pytest

from tomato_pdi.audit import canonical_dhash, hamming, build_inventory
from tomato_pdi.classify import (
    _background_color_features,
    columns_for,
    dev_folds,
    split_dev_test,
)
from tomato_pdi.features import (
    GROUPS,
    VARIANTS,
    features_for,
    preprocess_image,
    region_for,
)
from tomato_pdi.pipeline import CLASSES, extract_features, read_image


def _leaf_image(seed: int = 0) -> np.ndarray:
    rng = np.random.default_rng(seed)
    img = np.full((64, 64, 3), (200, 200, 200), dtype=np.uint8)  # fundo cinza
    cv2.ellipse(img, (32, 32), (22, 14), 30, 0, 360, (40, 160, 50), -1)  # folha verde
    cv2.circle(img, (30, 30), 3, (30, 60, 120), -1)  # mancha marrom
    noise = rng.integers(-5, 5, img.shape)
    return np.clip(img.astype(int) + noise, 0, 255).astype(np.uint8)


def test_read_image_rejects_invalid_file(tmp_path: Path) -> None:
    bad = tmp_path / "x.jpg"
    bad.write_bytes(b"nao e imagem")
    with pytest.raises(ValueError):
        read_image(bad)


def test_dhash_is_invariant_to_rotation_and_flip() -> None:
    img = _leaf_image()
    h = canonical_dhash(img)
    assert hamming(h, canonical_dhash(cv2.rotate(img, cv2.ROTATE_90_CLOCKWISE))) <= 8
    assert hamming(h, canonical_dhash(cv2.flip(img, 1))) <= 8


def test_inventory_groups_exact_copies(tmp_path: Path) -> None:
    for label in CLASSES:
        (tmp_path / label).mkdir()
    img = _leaf_image(1)
    other = _leaf_image(2)
    cv2.rectangle(other, (0, 0), (30, 30), (0, 0, 255), -1)
    cv2.imwrite(str(tmp_path / CLASSES[0] / "a.png"), img)
    cv2.imwrite(str(tmp_path / CLASSES[0] / "b.png"), img)  # cópia exata
    cv2.imwrite(str(tmp_path / CLASSES[1] / "c.png"), other)
    for label in CLASSES[2:]:
        cv2.imwrite(str(tmp_path / label / "d.png"), _leaf_image(3 + len(label) % 5))
    rows, summary = build_inventory(tmp_path)
    groups = {r["imagem"]: r["grupo"] for r in rows if r["classe"] == CLASSES[0]}
    assert groups["a.png"] == groups["b.png"]
    assert summary["pares_copia_exata_md5"] >= 1


@pytest.mark.parametrize("variant", VARIANTS)
def test_features_have_all_columns_and_are_finite(variant: str) -> None:
    feats = features_for(_leaf_image(), variant)
    for cols in GROUPS.values():
        for c in cols:
            assert c in feats and np.isfinite(feats[c])
    assert feats["segmentacao_falhou"] == 0.0


def test_no_mask_region_is_whole_image_and_hsv_selects_leaf() -> None:
    img = _leaf_image()
    assert np.all(region_for(img, "sem_mascara") == 255)
    leaf = region_for(img, "hsv_morfologia") > 0
    assert 0.1 < leaf.mean() < 0.6


def test_grabcut_variant_returns_a_binary_leaf_region() -> None:
    region = region_for(_leaf_image(), "grabcut")

    assert set(np.unique(region)).issubset({0, 255})
    assert 0.1 < (region > 0).mean() < 0.6


def test_background_color_means_match_pixels_outside_grabcut_mask() -> None:
    image = _leaf_image()
    region = region_for(image, "grabcut")
    leaf_features = pd.Series(extract_features(image, region))

    actual = _background_color_features(image, leaf_features)
    background = region == 0
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
    expected = {
        "hsv_h": float(hsv[..., 0][background].mean()),
        "hsv_s": float(hsv[..., 1][background].mean()),
        "hsv_v": float(hsv[..., 2][background].mean()),
        "lab_l": float(lab[..., 0][background].mean()),
        "lab_a": float(lab[..., 1][background].mean()),
        "lab_b": float(lab[..., 2][background].mean()),
    }

    assert actual == pytest.approx(expected)


def test_background_color_features_reject_no_background_pixels() -> None:
    image = _leaf_image()
    full_image_features = pd.Series({"area_px": image.shape[0] * image.shape[1]})

    with pytest.raises(ValueError, match="pixels de folha e de fundo"):
        _background_color_features(image, full_image_features)


def test_preprocess_image_preserves_input_shape_and_does_not_mutate_source() -> None:
    image = _leaf_image()
    original = image.copy()

    processed = preprocess_image(image)

    assert processed.shape == image.shape
    assert processed.dtype == np.uint8
    assert np.array_equal(image, original)
    assert not np.array_equal(processed, image)


def test_segmentation_failure_falls_back_to_whole_image() -> None:
    gray = np.full((32, 32, 3), 128, dtype=np.uint8)  # sem verde: máscara vazia
    feats = features_for(gray, "hsv_morfologia")
    assert feats["segmentacao_falhou"] == 1.0
    assert feats["area_percent"] == pytest.approx(100.0)


def test_lesion_features_detect_spot_inside_leaf() -> None:
    feats = features_for(_leaf_image(), "hsv_morfologia")
    assert feats["lesao_n_manchas"] >= 1
    assert feats["lesao_fracao"] > 0


def test_group_split_has_no_leakage() -> None:
    n = 400
    rng = np.random.default_rng(0)
    df = pd.DataFrame(
        {
            "classe": rng.choice(CLASSES, n),
            "grupo": np.repeat(np.arange(n // 2), 2),  # pares duplicados
        }
    )
    dev, test = split_dev_test(df)
    assert not set(df.iloc[dev]["grupo"]) & set(df.iloc[test]["grupo"])
    for tr, va in dev_folds(df, dev):
        assert not set(df.iloc[tr]["grupo"]) & set(df.iloc[va]["grupo"])
        assert not set(tr) & set(test) and not set(va) & set(test)


def test_columns_for_groups() -> None:
    assert columns_for(("geometria",)) == list(GROUPS["geometria"])
