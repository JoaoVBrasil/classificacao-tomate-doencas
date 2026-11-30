# Classificação de doenças em folhas de tomate (cor e textura)

**Projeto Aplicado Longitudinal — Processamento de Imagens 2026-02 — M3 (versão final)**
**Grupo 14**

## Equipe

| Integrante | GitHub |
|---|---|
| João Vitor Schwambach Brasil | [@JoaoVBrasil](https://github.com/JoaoVBrasil) |
| Luiz Gustavo Machado Muller | [@LuizGMMuller](https://github.com/LuizGMMuller) |

## Problema e objetivo

Classificar a foto de uma folha de tomateiro em 4 classes — saudável, requeima, septoriose e
vírus do vira-cabeça-amarelo (TYLCV) — com PDI clássico (segmentação HSV, morfologia, atributos
de cor/textura/lesão) e classificadores clássicos (RF, k-NN, SVM). Não é diagnóstico agronômico.

- **Entrada:** imagem JPG/PNG de uma folha (PlantVillage, 256×256).
- **Saída:** classe prevista (`python -m tomato_pdi predict`).

## Estágio atual: M3 concluída

| Item | Estado |
|---|---|
| Fluxo imagem → classe | Concluído |
| Auditoria de duplicatas e divisão agrupada (dev 8.502 / teste 2.126) | Concluído |
| Baseline (M2) + comparações de segmentação, atributos, classificador e pré-processamento | Concluído |
| Métricas, matriz de confusão, análise de erros e robustez | Concluído |
| Ferramenta de anotação e avaliação das máscaras | Disponível (`annotate.py`, `evaluate_masks.py`) |
| Comparação com 40 máscaras automáticas GrabCut | Concluída (proxy; não é verdade-terreno humana) |
| Máscaras desenhadas manualmente | Fora do escopo da entrega |
| Teste em fotos de campo | Não realizado |

### Resultados no teste (2.126 imagens, semente 42)

| Modelo | F1 macro | Acurácia |
|---|---:|---:|
| Classe majoritária | 0,168 | 0,504 |
| Baseline M2 (HSV+morfologia, atributos M2, RF) | 0,900 | 0,921 |
| **Final somente folha** (SVM, 23 atributos) | **0,949** | 0,958 |
| Final completo (imagem inteira) — *inflado pelo fundo* | 0,981 | 0,982 |

**Ressalvas importantes (detalhes em [`docs/relatorio_final.md`](docs/relatorio_final.md)):**
só a cor dos 4 cantos já dá F1 0,935 em validação; o fundo fora da máscara GrabCut ainda dá
0,891. Mediana + CLAHE melhora o F1 sob ruído gaussiano σ=15 de 0,109 para 0,284 e sob brilho
+30% de 0,795 para 0,851, mas não torna o modelo robusto. Não há teste em campo.

## Instalação e execução

Requer Python 3.10+. Dados: ver [`images/README.md`](images/README.md) (não versionados).

```bash
python3 -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
python -m pip install ".[dev]"
python -m pytest                                      # 26 testes
python -m tomato_pdi run-all --dataset-dir images/tomato_subset --results-dir results/m3
python -m tomato_pdi predict "images/tomato_subset/Tomato___Late_blight/image (9).JPG" \
       --results-dir results/m3/somente_folha        # exemplo de classificação
```

Passos separados: `audit`, `features`, `evaluate`, `background-check`, `segmentation-check`,
`preprocessing-check`, `predict`, `m2` (`m2` reproduz o experimento da M2). Os modelos
treinados estão em `results/m3/modelo_final.joblib`
e `results/m3/somente_folha/modelo_final.joblib`, e os CSVs/figuras de todos os números do relatório
estão em `results/m3/`.

### Anotação manual das máscaras

A ferramenta de anotação manual está disponível para trabalho futuro. Ela não cria rótulos
automaticamente: permite desenhar a área de folha visível (incluindo lesões, nervuras e pecíolo
ligado) em imagens selecionadas; verde marca a folha e o botão direito apaga para o fundo. `s`
salva e avança, `n` pula, `q` encerra e `+`/`-` ajustam o pincel:

```bash
python annotate.py --dataset-dir images/tomato_subset --output-dir annotations/manual_masks
python evaluate_masks.py --dataset-dir images/tomato_subset \
       --annotations-dir annotations/manual_masks
```

O avaliador compara HSV + abertura/fechamento morfológico com as máscaras humanas e grava métricas
por imagem em `metricas_por_imagem.csv` e médias por classe/macro em `metricas_resumo.csv`.
Por padrão exige exatamente 10 máscaras por classe (40 no total); se `--samples-per-class` for
alterado na anotação, passe o mesmo número em `--expected-per-class` na avaliação. Esta ferramenta
é opcional e não foi executada com máscaras humanas nesta entrega.

Para uma comparação automática reproduzível, o projeto também gerou 40 máscaras GrabCut (10 por
classe, semente 42), em `annotations/grabcut_reference/`. A avaliação de HSV contra esse conjunto
resultou em Dice macro por classe **0,9025** e IoU macro por classe **0,8293**. Isso mede somente
concordância entre dois algoritmos; as máscaras são identificadas no manifesto como
`grabcut_automatico` e não substituem referência desenhada por pessoas. Para regenerar e avaliar:

```bash
python generate_grabcut_masks.py --dataset-dir images/tomato_subset \
       --output-dir annotations/grabcut_reference
python evaluate_masks.py --dataset-dir images/tomato_subset \
       --annotations-dir annotations/grabcut_reference
```

## Organização

```text
src/tomato_pdi/   pipeline.py (M2) · audit.py · features.py · classify.py · __main__.py
annotate.py · evaluate_masks.py
tests/            test_pipeline.py (M2) · test_m3.py · test_manual_masks.py (26 testes)
annotations/      grabcut_reference/ (máscaras automáticas; anotação manual para uso futuro)
generate_grabcut_masks.py  gera referências automáticas (não humanas)
docs/             relatorio_final.md (M3) · relatorio_m2.md · revisao_m1_plano_m2.md · proposta.md
results/m2/       resultados da M2          results/m3/   resultados da M3
images/           instruções de dados (dataset local, ignorado pelo Git)
AI_USAGE.md       declaração de uso de IA generativa
```

## Documentação

- [`docs/relatorio_final.md`](docs/relatorio_final.md): relatório final (M3-A).
- [`docs/relatorio_m2.md`](docs/relatorio_m2.md) e [`docs/revisao_m1_plano_m2.md`](docs/revisao_m1_plano_m2.md): M2 e feedback da M1.
- [`docs/proposta.md`](docs/proposta.md): proposta M1.
- [`images/README.md`](images/README.md): origem, licença e auditoria dos dados.
- [`AI_USAGE.md`](AI_USAGE.md): uso de IA generativa (M1, M2 e M3).
- [`CHECKLIST_M3A.md`](CHECKLIST_M3A.md): validação dos itens desta solicitação.
- [`PENDENCIAS_HUMANAS.md`](PENDENCIAS_HUMANAS.md): informações sem comprovação no Git.

## Vídeos

- M1: https://youtu.be/BxYLN-WxR5I
- M2: não gravado no prazo (ver relatório M2).
- M3-B (vídeo, slides e demonstração): entregues separadamente.

## Versão de entrega

- Tag `m3-final` = commit `0ea2d584c3f3a13e371fcd1afe06c7ce4886c418`.
