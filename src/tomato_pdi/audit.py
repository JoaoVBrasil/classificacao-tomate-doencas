"""Auditoria de duplicatas e definição de grupos (M3).

Objetivo: evitar que a mesma folha (cópia exata, rotação/espelhamento ou
imagem quase idêntica) apareça em treino e teste ao mesmo tempo.
Dois arquivos entram no mesmo grupo se:
  1. têm o mesmo MD5 (cópia exata); ou
  2. têm hash perceptual (dHash) a distância de Hamming <= ``max_hamming`` (de 256)
     depois de testar as 8 rotações/espelhamentos (dHash canônico de 256 bits).
Um dHash de 64 bits foi testado antes e gerou falsos grupos (inclusive entre
classes diferentes), por isso foi descartado.
"""
from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import cv2
import numpy as np

from .pipeline import CLASSES, IMAGE_SUFFIXES, natural_key, read_image


def list_images(dataset_dir: Path) -> list[tuple[str, Path]]:
    items: list[tuple[str, Path]] = []
    for label in CLASSES:
        class_dir = dataset_dir / label
        if not class_dir.is_dir():
            raise FileNotFoundError(f"Diretório da classe não encontrado: {class_dir}")
        files = sorted(
            (p for p in class_dir.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES),
            key=natural_key,
        )
        items.extend((label, p) for p in files)
    return items


def _dhash_bits(gray17: np.ndarray) -> np.ndarray:
    return (gray17[:16, 1:] > gray17[:16, :-1]).flatten()  # 16x16 = 256 bits


def canonical_dhash(image: np.ndarray) -> np.ndarray:
    """dHash de 256 bits (32 bytes), mínimo entre as 8 rotações/espelhamentos."""
    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    small = cv2.resize(gray, (17, 17), interpolation=cv2.INTER_AREA).astype(np.int16)
    candidates = []
    current = small
    for _ in range(4):
        candidates.append(_dhash_bits(current))
        candidates.append(_dhash_bits(current[:, ::-1]))
        current = np.rot90(current)
    best = min(candidates, key=lambda bits: bits.tobytes())
    return np.packbits(best)


_POPCOUNT = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)


def hamming(a: np.ndarray, b: np.ndarray) -> int:
    return int(_POPCOUNT[a ^ b].sum())


class _UnionFind:
    def __init__(self, size: int) -> None:
        self.parent = list(range(size))

    def find(self, x: int) -> int:
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a: int, b: int) -> None:
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            self.parent[max(ra, rb)] = min(ra, rb)


def build_inventory(
    dataset_dir: Path, max_hamming: int = 24
) -> tuple[list[dict[str, object]], dict[str, object]]:
    items = list_images(dataset_dir)
    rows: list[dict[str, object]] = []
    hashes: list[np.ndarray] = []
    for label, path in items:
        data = path.read_bytes()
        image = read_image(path)
        h = canonical_dhash(image)
        hashes.append(h)
        rows.append(
            {
                "classe": label,
                "imagem": path.name,
                "md5": hashlib.md5(data).hexdigest(),
                "dhash": h.tobytes().hex(),
                "altura": image.shape[0],
                "largura": image.shape[1],
            }
        )

    uf = _UnionFind(len(rows))
    first_by_md5: dict[str, int] = {}
    exact_pairs = 0
    for i, row in enumerate(rows):
        key = str(row["md5"])
        if key in first_by_md5:
            uf.union(first_by_md5[key], i)
            exact_pairs += 1
        else:
            first_by_md5[key] = i

    # 10.628 imagens: ~56 milhões de pares, comparados por linha com popcount vetorizado.
    matrix = np.stack(hashes)
    near_pairs = 0
    cross_class_pairs = 0
    for i in range(len(matrix) - 1):
        dist = _POPCOUNT[matrix[i] ^ matrix[i + 1 :]].sum(axis=1, dtype=np.int32)
        for offset in np.flatnonzero(dist <= max_hamming):
            j = i + 1 + int(offset)
            uf.union(i, j)
            near_pairs += 1
            if rows[i]["classe"] != rows[j]["classe"]:
                cross_class_pairs += 1

    roots: dict[int, int] = {}
    for i, row in enumerate(rows):
        root = uf.find(i)
        roots.setdefault(root, len(roots))
        row["grupo"] = roots[root]

    sizes = np.bincount([int(r["grupo"]) for r in rows])
    summary = {
        "imagens": len(rows),
        "grupos": int(len(sizes)),
        "dhash_bits": 256,
        "max_hamming_dhash": max_hamming,
        "pares_copia_exata_md5": exact_pairs,
        "pares_quase_duplicados_dhash": near_pairs,
        "pares_quase_duplicados_entre_classes_diferentes": cross_class_pairs,
        "grupos_com_mais_de_uma_imagem": int(np.sum(sizes > 1)),
        "imagens_em_grupos_com_mais_de_uma_imagem": int(sizes[sizes > 1].sum()),
        "maior_grupo": int(sizes.max()),
        "por_classe": {
            label: int(sum(1 for r in rows if r["classe"] == label))
            for label in CLASSES
        },
    }
    return rows, summary


def run_audit(dataset_dir: Path, output_dir: Path, max_hamming: int = 24) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    rows, summary = build_inventory(dataset_dir, max_hamming)
    with (output_dir / "inventario.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    (output_dir / "auditoria_duplicatas.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    return summary
