"""Interface de linha de comando.

Subcomandos (M3):
  audit     inventário + auditoria de duplicatas + grupos
  features  extrai atributos nas 4 variantes de segmentação
  evaluate  avaliação completa, incluindo os modelos HSV e GrabCut e a ablação
            opcional de pré-processamento
  segmentation-check compara HSV e GrabCut com as mesmas features e o mesmo SVM
  background-check  compara os cantos, o fundo GrabCut e a região da folha
  preprocessing-check compara robustez com e sem median blur + CLAHE
  predict   classifica uma imagem com o modelo final
  run-all   audit + features + background-check + evaluate
  m2        reproduz o experimento da M2 (comportamento antigo)

Sem subcomando (ou com opções como --samples-per-class) roda o experimento M2,
para manter os comandos documentados na M2.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def _inventory(results_dir: Path) -> list[dict[str, str]]:
    path = results_dir / "inventario.csv"
    if not path.exists():
        raise SystemExit(f"{path} não existe. Rode primeiro: python -m tomato_pdi audit")
    with path.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main(argv: list[str] | None = None) -> None:
    argv = list(sys.argv[1:] if argv is None else argv)
    commands = {
        "audit",
        "features",
        "evaluate",
        "predict",
        "run-all",
        "m2",
        "background-check",
        "preprocessing-check",
        "segmentation-check",
    }
    if not argv or argv[0] not in commands:
        from .experiment import main as m2_main

        sys.argv = [sys.argv[0], *argv]
        m2_main()
        return

    parser = argparse.ArgumentParser(prog="python -m tomato_pdi")
    parser.add_argument("command", choices=sorted(commands))
    parser.add_argument("image", nargs="?", type=Path, help="(predict) caminho da imagem")
    parser.add_argument("--dataset-dir", type=Path, default=Path("images/tomato_subset"))
    parser.add_argument("--results-dir", type=Path, default=Path("results/m3"))
    parser.add_argument("--model", type=Path, default=None,
                        help="(predict) modelo .joblib; padrão: <results-dir>/modelo_final.joblib")
    args = parser.parse_args(argv)

    if args.command == "m2":
        from .experiment import run_experiment

        print(json.dumps(run_experiment(args.dataset_dir, Path("results/m2"), 12),
                         indent=2, ensure_ascii=False))
        return
    if args.command in ("audit", "run-all"):
        from .audit import run_audit

        print(json.dumps(run_audit(args.dataset_dir, args.results_dir), indent=2,
                         ensure_ascii=False))
    if args.command in ("features", "run-all"):
        from .features import extract_all

        extract_all(_inventory(args.results_dir), args.dataset_dir, args.results_dir)
    if args.command == "run-all":
        from .classify import run_background_check

        print(run_background_check(args.results_dir, args.dataset_dir).to_string())
    if args.command in ("evaluate", "run-all"):
        from .classify import (
            run_evaluation,
            run_grabcut_model_comparison,
            run_preprocessing_ablation,
        )

        out = run_evaluation(args.results_dir, args.dataset_dir)
        run_evaluation(
            args.results_dir,
            args.dataset_dir,
            force_variant="hsv_morfologia",
            out_name="somente_folha",
        )
        grabcut_comparison = run_grabcut_model_comparison(args.results_dir)
        preprocessing = run_preprocessing_ablation(
            args.results_dir, args.dataset_dir
        )
        print(json.dumps({k: out[k] for k in ("decisoes",)}, indent=2, ensure_ascii=False))
        print(pd_table(args.results_dir))
        print(grabcut_comparison.to_string(index=False))
        print(preprocessing.to_string(index=False))
    if args.command == "background-check":
        from .classify import run_background_check

        print(run_background_check(args.results_dir, args.dataset_dir).to_string())
    if args.command == "preprocessing-check":
        from .classify import run_preprocessing_ablation

        print(
            run_preprocessing_ablation(
                args.results_dir, args.dataset_dir
            ).to_string(index=False)
        )
    if args.command == "segmentation-check":
        from .classify import run_grabcut_model_comparison

        print(run_grabcut_model_comparison(args.results_dir).to_string(index=False))
    if args.command == "predict":
        from .classify import predict_image

        if args.image is None:
            raise SystemExit("Informe a imagem: python -m tomato_pdi predict caminho.jpg")
        model = args.model or args.results_dir / "modelo_final.joblib"
        if not model.exists():
            raise SystemExit(f"Modelo não encontrado: {model}")
        try:
            print(json.dumps(predict_image(model, args.image), indent=2, ensure_ascii=False))
        except ValueError as error:
            raise SystemExit(f"Erro: {error}")


def pd_table(results_dir: Path) -> str:
    return "\n".join(
        (results_dir / name).read_text(encoding="utf-8")
        for name in (
            "resultado_teste.csv",
            "somente_folha/resultado_teste.csv",
        )
    )


if __name__ == "__main__":
    main()
