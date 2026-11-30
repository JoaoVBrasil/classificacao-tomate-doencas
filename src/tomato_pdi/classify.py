"""Classificação e avaliação da M3.

Protocolo (resumo; detalhes em docs/relatorio_final.md):
  1. Divisão por GRUPO (cópias exatas/quase duplicadas ficam juntas), estratificada
     por classe: ~80% desenvolvimento (``dev``) e ~20% teste final.
  2. Todas as decisões (segmentação, atributos, classificador, hiperparâmetros) usam
     apenas validação cruzada agrupada dentro do ``dev``.
  3. O conjunto de teste é usado uma única vez, com a configuração já escolhida.
"""
from __future__ import annotations

import json
from pathlib import Path

import cv2
import joblib
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from .features import GROUPS, M2_GROUPS, VARIANTS, features_for, preprocess_image
from .pipeline import CLASSES, read_image

SEED = 42
SHORT = {
    "Tomato___healthy": "Saudável",
    "Tomato___Late_blight": "Requeima",
    "Tomato___Septoria_leaf_spot": "Septoriose",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "TYLCV",
}


# ----------------------------------------------------------------- dados / divisão
def load_features(results_dir: Path, variant: str) -> pd.DataFrame:
    return pd.read_csv(results_dir / f"atributos_{variant}.csv")


def columns_for(groups: tuple[str, ...]) -> list[str]:
    return [c for g in groups for c in GROUPS[g]]


def split_dev_test(df: pd.DataFrame) -> tuple[np.ndarray, np.ndarray]:
    """~20% dos grupos para teste, estratificado por classe e agrupado."""
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    dev_idx, test_idx = next(splitter.split(df, df["classe"], df["grupo"]))
    return dev_idx, test_idx


def dev_folds(df: pd.DataFrame, dev_idx: np.ndarray) -> list[tuple[np.ndarray, np.ndarray]]:
    sub = df.iloc[dev_idx]
    splitter = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=SEED)
    return [
        (dev_idx[tr], dev_idx[va])
        for tr, va in splitter.split(sub, sub["classe"], sub["grupo"])
    ]


# -------------------------------------------------------------------- modelos
def make_model(name: str, **params):
    if name == "dummy":
        return DummyClassifier(strategy="most_frequent")
    if name == "rf":
        base = dict(n_estimators=200, class_weight="balanced_subsample")
        base.update(params)
        return RandomForestClassifier(random_state=SEED, n_jobs=1, **base)
    if name == "knn":
        return Pipeline(
            [("sc", StandardScaler()), ("m", KNeighborsClassifier(**params))]
        )
    if name == "svm":
        return Pipeline(
            [
                ("sc", StandardScaler()),
                ("m", SVC(class_weight="balanced", random_state=SEED, **params)),
            ]
        )
    raise ValueError(name)


def cv_scores(name, params, df, cols, folds) -> dict[str, float]:
    f1s, accs = [], []
    for tr, va in folds:
        model = make_model(name, **params)
        model.fit(df.iloc[tr][cols].to_numpy(), df.iloc[tr]["classe"])
        pred = model.predict(df.iloc[va][cols].to_numpy())
        truth = df.iloc[va]["classe"]
        f1s.append(f1_score(truth, pred, average="macro"))
        accs.append(accuracy_score(truth, pred))
    return {
        "f1_macro_media": float(np.mean(f1s)),
        "f1_macro_desvio": float(np.std(f1s)),
        "acuracia_media": float(np.mean(accs)),
        "f1_por_fold": [round(float(x), 4) for x in f1s],
    }


# -------------------------------------------------------------------- avaliação
def evaluate_on(model, df: pd.DataFrame, cols, idx) -> dict[str, object]:
    truth = df.iloc[idx]["classe"].to_numpy()
    pred = model.predict(df.iloc[idx][cols].to_numpy())
    p, r, f, s = precision_recall_fscore_support(
        truth, pred, labels=list(CLASSES), zero_division=0
    )
    rng = np.random.default_rng(SEED)
    boots = []
    for _ in range(1000):
        b = rng.integers(0, len(truth), len(truth))
        boots.append(f1_score(truth[b], pred[b], average="macro"))
    return {
        "f1_macro": float(f1_score(truth, pred, average="macro")),
        "f1_macro_ic95_bootstrap": [
            float(np.percentile(boots, 2.5)),
            float(np.percentile(boots, 97.5)),
        ],
        "acuracia": float(accuracy_score(truth, pred)),
        "por_classe": {
            SHORT[c]: {
                "precisao": float(p[i]),
                "revocacao": float(r[i]),
                "f1": float(f[i]),
                "suporte": int(s[i]),
            }
            for i, c in enumerate(CLASSES)
        },
        "matriz_confusao": confusion_matrix(truth, pred, labels=list(CLASSES)).tolist(),
        "_pred": pred,
        "_truth": truth,
    }


def _clean(d: dict) -> dict:
    return {k: v for k, v in d.items() if not k.startswith("_")}


def plot_confusion(cm, path: Path, title: str) -> None:
    cm = np.array(cm)
    norm = cm / cm.sum(axis=1, keepdims=True)
    labels = [SHORT[c] for c in CLASSES]
    fig, ax = plt.subplots(figsize=(5.8, 5))
    im = ax.imshow(norm, cmap="Blues", vmin=0, vmax=1)
    ax.set_xticks(range(4), labels, rotation=25)
    ax.set_yticks(range(4), labels)
    ax.set_xlabel("Classe prevista")
    ax.set_ylabel("Classe real")
    for i in range(4):
        for j in range(4):
            ax.text(
                j, i, f"{cm[i, j]}\n({norm[i, j]:.0%})", ha="center", va="center",
                color="white" if norm[i, j] > 0.5 else "black", fontsize=9,
            )
    ax.set_title(title, fontsize=10)
    fig.colorbar(im, fraction=0.046)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


def plot_bars(df: pd.DataFrame, label_col: str, path: Path, title: str) -> None:
    fig, ax = plt.subplots(figsize=(8, 0.5 * len(df) + 1.6))
    y = np.arange(len(df))
    ax.barh(y, df["f1_macro_media"], xerr=df["f1_macro_desvio"], color="#4c78a8")
    ax.set_yticks(y, df[label_col])
    ax.invert_yaxis()
    ax.set_xlim(0, 1)
    ax.set_xlabel("F1 macro (média ± desvio nos 5 folds de validação)")
    ax.set_title(title, fontsize=10)
    ax.grid(axis="x", alpha=0.3)
    fig.tight_layout()
    fig.savefig(path, dpi=160)
    plt.close(fig)


# -------------------------------------------------------------------- experimentos
GRID = {
    "rf": [
        {"max_depth": None, "min_samples_leaf": 1},
        {"max_depth": None, "min_samples_leaf": 3},
        {"max_depth": 12, "min_samples_leaf": 1},
        {"max_depth": 12, "min_samples_leaf": 3},
    ],
    "knn": [{"n_neighbors": k, "weights": "distance"} for k in (3, 5, 11, 21)],
    "svm": [{"C": c, "gamma": "scale"} for c in (1, 10, 100)],
}


def run_evaluation(
    results_dir: Path,
    dataset_dir: Path,
    force_variant: str | None = None,
    out_name: str = "",
) -> dict[str, object]:
    """Roda E1-E3 e o teste final.

    ``force_variant`` fixa a segmentação (pula a escolha de E1); usado para o modelo
    "somente folha", criado depois da verificação de viés de fundo (ver relatório).
    ``out_name`` grava as saídas em ``results_dir/out_name``.
    """
    out_dir = results_dir / out_name if out_name else results_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    out: dict[str, object] = {"semente": SEED}
    base = load_features(results_dir, "hsv_morfologia")
    dev_idx, test_idx = split_dev_test(base)
    folds = dev_folds(base, dev_idx)
    out["divisao"] = {
        "dev_imagens": int(len(dev_idx)),
        "teste_imagens": int(len(test_idx)),
        "dev_por_classe": base.iloc[dev_idx]["classe"].value_counts().to_dict(),
        "teste_por_classe": base.iloc[test_idx]["classe"].value_counts().to_dict(),
        "grupos_em_comum_dev_teste": int(
            len(set(base.iloc[dev_idx]["grupo"]) & set(base.iloc[test_idx]["grupo"]))
        ),
    }
    pd.DataFrame(
        {
            "classe": base["classe"],
            "imagem": base["imagem"],
            "grupo": base["grupo"],
            "conjunto": np.where(base.index.isin(test_idx), "teste", "dev"),
        }
    ).to_csv(out_dir / "divisao.csv", index=False)

    m2_cols = columns_for(M2_GROUPS)
    default_rf = {"max_depth": None, "min_samples_leaf": 1}

    # ---- baselines (decididos antes de olhar qualquer resultado)
    dummy = cv_scores("dummy", {}, base, m2_cols, folds)
    out["baseline_dummy_cv"] = dummy

    # ---- E1: segmentação (só muda a região; mesmo classificador, atributos e folds)
    if force_variant is None:
        rows = []
        cache = {}
        for variant in VARIANTS:
            df = load_features(results_dir, variant)
            cache[variant] = df
            sc = cv_scores("rf", default_rf, df, m2_cols, folds)
            rows.append({"variante_segmentacao": variant, **sc})
        e1 = pd.DataFrame(rows)
        e1.to_csv(out_dir / "ablacao_segmentacao.csv", index=False)
        plot_bars(e1, "variante_segmentacao", out_dir / "ablacao_segmentacao.png",
                  "E1 - Efeito da segmentação (RF, atributos M2)")
        best_variant = str(e1.sort_values("f1_macro_media", ascending=False).iloc[0]["variante_segmentacao"])
        df = cache[best_variant]
    else:
        best_variant = force_variant
        df = load_features(results_dir, best_variant)
        out["segmentacao_fixada_manualmente"] = force_variant

    # ---- E2: grupos de atributos (variante escolhida em E1)
    all_groups = tuple(GROUPS)
    rows = []

    def add(name, groups):
        sc = cv_scores("rf", default_rf, df, columns_for(groups), folds)
        rows.append({"conjunto_de_atributos": name, "grupos": "+".join(groups), **sc})

    add("todos os grupos", all_groups)
    add("M2 (geometria+cor+GLCM)", M2_GROUPS)
    for g in all_groups:
        add(f"todos menos {g}", tuple(x for x in all_groups if x != g))
    for g in all_groups:
        add(f"somente {g}", (g,))
    e2 = pd.DataFrame(rows)
    e2.to_csv(out_dir / "ablacao_atributos.csv", index=False)
    plot_bars(e2, "conjunto_de_atributos", out_dir / "ablacao_atributos.png",
              f"E2 - Grupos de atributos (RF, segmentação {best_variant})")
    candidates = e2[e2["conjunto_de_atributos"].isin(["todos os grupos", "M2 (geometria+cor+GLCM)"])]
    best_set = candidates.sort_values("f1_macro_media", ascending=False).iloc[0]
    final_groups = tuple(str(best_set["grupos"]).split("+"))
    final_cols = columns_for(final_groups)

    # ---- E3: classificadores e hiperparâmetros (apenas validação cruzada no dev)
    rows = []
    for name, grid in GRID.items():
        for params in grid:
            sc = cv_scores(name, params, df, final_cols, folds)
            rows.append({"classificador": name, "parametros": json.dumps(params), **sc})
    e3 = pd.DataFrame(rows)
    e3.to_csv(out_dir / "comparacao_classificadores.csv", index=False)
    e3["rotulo"] = e3["classificador"] + " " + e3["parametros"]
    plot_bars(e3, "rotulo", out_dir / "comparacao_classificadores.png",
              "E3 - Classificadores e hiperparâmetros (validação)")
    best = e3.sort_values("f1_macro_media", ascending=False).iloc[0]
    final_name, final_params = str(best["classificador"]), json.loads(best["parametros"])
    out["decisoes"] = {
        "segmentacao": best_variant,
        "grupos_de_atributos": list(final_groups),
        "classificador": final_name,
        "hiperparametros": final_params,
        "validacao_f1_macro": float(best["f1_macro_media"]),
    }

    # ---- Avaliação final no TESTE (uma única vez)
    base_model = make_model("rf", **default_rf).fit(
        base.iloc[dev_idx][m2_cols].to_numpy(), base.iloc[dev_idx]["classe"]
    )
    dummy_model = make_model("dummy").fit(
        base.iloc[dev_idx][m2_cols].to_numpy(), base.iloc[dev_idx]["classe"]
    )
    final_model = make_model(final_name, **final_params).fit(
        df.iloc[dev_idx][final_cols].to_numpy(), df.iloc[dev_idx]["classe"]
    )
    res_dummy = evaluate_on(dummy_model, base, m2_cols, test_idx)
    res_base = evaluate_on(base_model, base, m2_cols, test_idx)
    res_final = evaluate_on(final_model, df, final_cols, test_idx)
    out["teste"] = {
        "dummy_classe_majoritaria": _clean(res_dummy),
        "baseline_M2_RF": _clean(res_base),
        "final": _clean(res_final),
    }
    pd.DataFrame(
        [
            {"modelo": "Dummy (classe majoritária)", **{k: res_dummy[k] for k in ("f1_macro", "acuracia")}},
            {"modelo": "Baseline M2 (HSV+morfologia, atributos M2, RF)", **{k: res_base[k] for k in ("f1_macro", "acuracia")}},
            {"modelo": f"Final ({best_variant}, {'+'.join(final_groups)}, {final_name})", **{k: res_final[k] for k in ("f1_macro", "acuracia")}},
        ]
    ).to_csv(out_dir / "resultado_teste.csv", index=False)
    plot_confusion(res_final["matriz_confusao"], out_dir / "matriz_confusao_teste.png",
                   "Matriz de confusão - modelo final (teste)")
    plot_confusion(res_base["matriz_confusao"], out_dir / "matriz_confusao_teste_baseline.png",
                   "Matriz de confusão - baseline M2 (teste)")

    # ---- análise de erros
    test_df = df.iloc[test_idx][["classe", "imagem"]].copy()
    test_df["prevista"] = res_final["_pred"]
    test_df["correto"] = test_df["classe"] == test_df["prevista"]
    test_df.to_csv(out_dir / "predicoes_teste.csv", index=False)
    test_df[~test_df["correto"]].to_csv(out_dir / "erros_teste.csv", index=False)
    _plot_error_examples(test_df, dataset_dir, out_dir / "exemplos_sucesso_falha.png")

    # ---- importância dos atributos (se RF)
    if final_name == "rf":
        imp = pd.DataFrame(
            {"atributo": final_cols, "importancia": final_model.feature_importances_}
        ).sort_values("importancia", ascending=False)
        imp.to_csv(out_dir / "importancia_atributos.csv", index=False)

    # ---- robustez a perturbações (só inferência, modelo já treinado)
    rob = _robustness(final_model, best_variant, final_cols, test_df, dataset_dir)
    rob.to_csv(out_dir / "robustez.csv", index=False)
    out["robustez"] = rob.to_dict("records")

    # ---- modelo final treinado em todo o dev, para predição
    joblib.dump(
        {
            "modelo": final_model,
            "variante": best_variant,
            "colunas": final_cols,
            "classes": list(CLASSES),
        },
        out_dir / "modelo_final.joblib",
        compress=3,
    )
    (out_dir / "resumo_m3.json").write_text(
        json.dumps(out, indent=2, ensure_ascii=False, default=str) + "\n", encoding="utf-8"
    )
    return out


def run_preprocessing_ablation(results_dir: Path, dataset_dir: Path) -> pd.DataFrame:
    """Compare median+CLAHE with no preprocessing using the same leaf-model folds."""
    variant = "hsv_morfologia"
    base = load_features(results_dir, variant)
    dev_idx, test_idx = split_dev_test(base)
    folds = dev_folds(base, dev_idx)
    groups = tuple(GROUPS)
    cols = columns_for(groups)
    params = {"C": 100, "gamma": "scale"}

    processed_rows = []
    for row in base[["classe", "imagem", "grupo"]].to_dict("records"):
        image = read_image(dataset_dir / row["classe"] / row["imagem"])
        features = features_for(preprocess_image(image), variant)
        processed_rows.append({**row, **features})
    processed = pd.DataFrame(processed_rows)

    test_df = base.iloc[test_idx][["classe", "imagem"]].copy()
    result_rows = []
    models = {}
    for name, frame in (
        ("sem_preprocessamento", base),
        ("mediana_3x3+CLAHE_Lab_L", processed),
    ):
        validation = cv_scores("svm", params, frame, cols, folds)
        model = make_model("svm", **params).fit(
            frame.iloc[dev_idx][cols].to_numpy(), frame.iloc[dev_idx]["classe"]
        )
        test = evaluate_on(model, frame, cols, test_idx)
        models[name] = model
        interval = test["f1_macro_ic95_bootstrap"]
        result_rows.append(
            {
                "configuracao": name,
                "classificador": "SVM RBF C=100",
                "f1_macro_validacao_media": validation["f1_macro_media"],
                "f1_macro_validacao_desvio": validation["f1_macro_desvio"],
                "f1_macro_teste": test["f1_macro"],
                "f1_macro_teste_ic95_inferior": interval[0],
                "f1_macro_teste_ic95_superior": interval[1],
                "acuracia_teste": test["acuracia"],
            }
        )

    out_dir = results_dir / "somente_folha"
    out_dir.mkdir(parents=True, exist_ok=True)
    ablation = pd.DataFrame(result_rows)
    ablation.to_csv(out_dir / "ablacao_preprocessamento.csv", index=False)

    robustness = []
    for name, use_preprocessing in (
        ("sem_preprocessamento", False),
        ("mediana_3x3+CLAHE_Lab_L", True),
    ):
        scores = _robustness(
            models[name], variant, cols, test_df, dataset_dir, use_preprocessing
        )
        scores = scores.rename(
            columns={
                "f1_macro": f"f1_macro_{name}",
                "acuracia": f"acuracia_{name}",
            }
        )
        robustness.append(scores)
    robustness_comparison = robustness[0].merge(
        robustness[1], on="perturbacao", validate="one_to_one"
    )
    robustness_comparison.to_csv(
        out_dir / "robustez_preprocessamento.csv", index=False
    )
    return ablation


def run_grabcut_model_comparison(results_dir: Path) -> pd.DataFrame:
    """Compare HSV and GrabCut with identical features, SVM, folds, and test split."""
    frames = {
        "HSV + morfologia": load_features(results_dir, "hsv_morfologia"),
        "GrabCut (retângulo central)": load_features(results_dir, "grabcut"),
    }
    base = frames["HSV + morfologia"]
    grabcut = frames["GrabCut (retângulo central)"]
    metadata = ["classe", "imagem", "grupo"]
    if not base[metadata].equals(grabcut[metadata]):
        raise ValueError("As variantes HSV e GrabCut não têm as mesmas imagens e grupos.")
    valid = grabcut["segmentacao_falhou"] == 0
    frames = {
        variant: frame.loc[valid].reset_index(drop=True)
        for variant, frame in frames.items()
    }
    base = frames["HSV + morfologia"]
    dev_idx, test_idx = split_dev_test(base)
    folds = dev_folds(base, dev_idx)
    cols = columns_for(tuple(GROUPS))
    params = {"C": 100, "gamma": "scale"}
    rows = []

    for variant, frame in frames.items():
        validation = cv_scores("svm", params, frame, cols, folds)
        model = make_model("svm", **params).fit(
            frame.iloc[dev_idx][cols].to_numpy(), frame.iloc[dev_idx]["classe"]
        )
        test = evaluate_on(model, frame, cols, test_idx)
        interval = test["f1_macro_ic95_bootstrap"]
        rows.append(
            {
                "segmentacao": variant,
                "classificador": "SVM RBF C=100",
                "f1_macro_validacao_media": validation["f1_macro_media"],
                "f1_macro_validacao_desvio": validation["f1_macro_desvio"],
                "f1_macro_teste": test["f1_macro"],
                "f1_macro_teste_ic95_inferior": interval[0],
                "f1_macro_teste_ic95_superior": interval[1],
                "acuracia_teste": test["acuracia"],
            }
        )

    comparison = pd.DataFrame(rows)
    comparison.to_csv(results_dir / "comparacao_modelo_grabcut.csv", index=False)
    return comparison


# -------------------------------------------------------------------- auxiliares
PERTURBATIONS = {
    "original": lambda im: im,
    "brilho -30%": lambda im: cv2.convertScaleAbs(im, alpha=0.7, beta=0),
    "brilho +30%": lambda im: cv2.convertScaleAbs(im, alpha=1.3, beta=0),
    "ruído gaussiano (sigma=15)": lambda im: np.clip(
        im.astype(np.float32) + np.random.default_rng(SEED).normal(0, 15, im.shape), 0, 255
    ).astype(np.uint8),
    "desfoque 5x5": lambda im: cv2.GaussianBlur(im, (5, 5), 0),
    "escala 50% (perda de resolução)": lambda im: cv2.resize(
        cv2.resize(im, (128, 128), interpolation=cv2.INTER_AREA), (256, 256)
    ),
    "rotação 90°": lambda im: cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE),
}


def _robustness(
    model, variant, cols, test_df, dataset_dir, use_preprocessing: bool = False
) -> pd.DataFrame:
    rows = []
    images = [
        read_image(dataset_dir / r.classe / r.imagem) for r in test_df.itertuples()
    ]
    truth = test_df["classe"].to_numpy()
    for name, fn in PERTURBATIONS.items():
        perturbed = [fn(image) for image in images]
        if use_preprocessing:
            perturbed = [preprocess_image(image) for image in perturbed]
        feats = pd.DataFrame([features_for(image, variant) for image in perturbed])
        pred = model.predict(feats[cols].to_numpy())
        rows.append(
            {
                "perturbacao": name,
                "f1_macro": float(f1_score(truth, pred, average="macro")),
                "acuracia": float(accuracy_score(truth, pred)),
            }
        )
    return pd.DataFrame(rows)


def _plot_error_examples(test_df: pd.DataFrame, dataset_dir: Path, path: Path) -> None:
    rng = np.random.default_rng(SEED)
    wrong = test_df[~test_df["correto"]]
    right = test_df[test_df["correto"]]
    pick_w = wrong.sample(min(8, len(wrong)), random_state=SEED) if len(wrong) else wrong
    pick_r = right.sample(min(4, len(right)), random_state=SEED)
    picks = [(r, True) for r in pick_r.itertuples()] + [(r, False) for r in pick_w.itertuples()]
    cols = 4
    rows = int(np.ceil(len(picks) / cols))
    fig, axes = plt.subplots(rows, cols, figsize=(3.2 * cols, 3.5 * rows))
    axes = np.atleast_2d(axes)
    for ax in axes.flat:
        ax.axis("off")
    for ax, (r, ok) in zip(axes.flat, picks):
        im = read_image(dataset_dir / r.classe / r.imagem)
        ax.imshow(cv2.cvtColor(im, cv2.COLOR_BGR2RGB))
        ax.set_title(
            f"{'ACERTO' if ok else 'ERRO'}\nreal: {SHORT[r.classe]}\nprev.: {SHORT[r.prevista]}",
            fontsize=8, color="green" if ok else "crimson",
        )
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def predict_image(model_path: Path, image_path: Path) -> dict[str, object]:
    bundle = joblib.load(model_path)
    image = read_image(image_path)
    feats = features_for(image, bundle["variante"])
    x = np.array([[feats[c] for c in bundle["colunas"]]])
    model = bundle["modelo"]
    pred = str(model.predict(x)[0])
    result: dict[str, object] = {"imagem": str(image_path), "classe_prevista": pred,
                                  "nome": SHORT[pred]}
    if hasattr(model, "predict_proba"):
        proba = model.predict_proba(x)[0]
        result["probabilidades"] = {
            SHORT[c]: round(float(p), 4) for c, p in zip(model.classes_, proba)
        }
    return result


# ------------------------------------------------- verificação de atalho (fundo)
def corner_features(image: np.ndarray) -> dict[str, float]:
    """Atributos de cor SOMENTE dos quatro cantos (24x24 px), onde em geral há fundo."""
    lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB).astype(np.float32)
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    h, w = image.shape[:2]
    p = 24
    patches = [(slice(0, p), slice(0, p)), (slice(0, p), slice(w - p, w)),
               (slice(h - p, h), slice(0, p)), (slice(h - p, h), slice(w - p, w))]
    out: dict[str, float] = {}
    for i, (ys, xs) in enumerate(patches):
        for k, name in enumerate(("L", "a", "b")):
            out[f"c{i}_lab_{name}"] = float(lab[ys, xs, k].mean())
        for k, name in enumerate(("H", "S", "V")):
            out[f"c{i}_hsv_{name}"] = float(hsv[ys, xs, k].mean())
    return out


def run_background_check(results_dir: Path, dataset_dir: Path) -> pd.DataFrame:
    """Compare corner, GrabCut-background and GrabCut-leaf color shortcuts."""
    base = load_features(results_dir, "hsv_morfologia")
    grabcut = load_features(results_dir, "grabcut")
    if not base[["classe", "imagem", "grupo"]].equals(
        grabcut[["classe", "imagem", "grupo"]]
    ):
        raise ValueError("As variantes HSV e GrabCut não têm as mesmas imagens e grupos.")
    valid = grabcut["segmentacao_falhou"] == 0
    base = base.loc[valid].reset_index(drop=True)
    grabcut = grabcut.loc[valid].reset_index(drop=True)
    dev_idx, _ = split_dev_test(base)
    folds = dev_folds(base, dev_idx)
    metadata = base[["classe", "imagem", "grupo"]].to_dict("records")
    feature_rows = {
        "somente 4 cantos (fundo)": [],
        "fundo fora da máscara GrabCut": [],
        "folha dentro da máscara GrabCut": [],
    }
    for index, row in enumerate(metadata):
        image = read_image(dataset_dir / row["classe"] / row["imagem"])
        leaf_features = grabcut.iloc[index]
        feature_rows["somente 4 cantos (fundo)"].append(corner_features(image))
        feature_rows["fundo fora da máscara GrabCut"].append(
            _background_color_features(image, leaf_features)
        )
        feature_rows["folha dentro da máscara GrabCut"].append(
            _grabcut_leaf_color_features(leaf_features)
        )

    rows = []
    dummy_df = pd.concat(
        [
            base[["classe", "imagem", "grupo"]].reset_index(drop=True),
            pd.DataFrame(feature_rows["somente 4 cantos (fundo)"]),
        ],
        axis=1,
    )
    dummy = cv_scores("dummy", {}, dummy_df, list(feature_rows["somente 4 cantos (fundo)"][0]), folds)
    rows.append(
        {"modelo": "dummy", "atributos": "somente 4 cantos (fundo)", **dummy}
    )
    for description, records in feature_rows.items():
        features = pd.DataFrame(records)
        df = pd.concat(
            [
                base[["classe", "imagem", "grupo"]].reset_index(drop=True),
                features,
            ],
            axis=1,
        )
        scores = cv_scores(
            "rf",
            {"max_depth": None, "min_samples_leaf": 1},
            df,
            list(features.columns),
            folds,
        )
        rows.append({"modelo": "rf", "atributos": description, **scores})
    res = pd.DataFrame(rows)
    res.to_csv(results_dir / "verificacao_fundo.csv", index=False)
    return res


def _grabcut_leaf_color_features(features: pd.Series) -> dict[str, float]:
    return {
        "hsv_h": float(features["mean_hue_opencv_0_179"]),
        "hsv_s": float(features["mean_saturation_opencv_0_255"]),
        "hsv_v": float(features["mean_value_opencv_0_255"]),
        "lab_l": float(features["mean_lab_l_0_255"]),
        "lab_a": float(features["mean_lab_a_0_255"]),
        "lab_b": float(features["mean_lab_b_0_255"]),
    }


def _background_color_features(image: np.ndarray, leaf_features: pd.Series) -> dict[str, float]:
    total_pixels = image.shape[0] * image.shape[1]
    leaf_pixels = int(round(float(leaf_features["area_px"])))
    background_pixels = total_pixels - leaf_pixels
    if leaf_pixels <= 0 or background_pixels <= 0:
        raise ValueError("A máscara GrabCut precisa conter pixels de folha e de fundo.")

    spaces = {
        "hsv": (
            cv2.cvtColor(image, cv2.COLOR_BGR2HSV),
            (
                "mean_hue_opencv_0_179",
                "mean_saturation_opencv_0_255",
                "mean_value_opencv_0_255",
            ),
            ("h", "s", "v"),
        ),
        "lab": (
            cv2.cvtColor(image, cv2.COLOR_BGR2LAB),
            ("mean_lab_l_0_255", "mean_lab_a_0_255", "mean_lab_b_0_255"),
            ("l", "a", "b"),
        ),
    }
    background: dict[str, float] = {}
    for space, (values, feature_names, channel_names) in spaces.items():
        total_means = values.reshape(-1, 3).mean(axis=0)
        for index, (feature_name, channel_name) in enumerate(
            zip(feature_names, channel_names)
        ):
            leaf_sum = float(leaf_features[feature_name]) * leaf_pixels
            background[f"{space}_{channel_name}"] = float(
                (total_means[index] * total_pixels - leaf_sum) / background_pixels
            )
    return background
