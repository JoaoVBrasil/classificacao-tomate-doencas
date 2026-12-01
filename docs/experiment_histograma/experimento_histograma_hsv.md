# Experimento inicial da M1 — Histograma de cor em HSV

> Registro histórico e exploratório da M1. A análise final da classificação está
> em [`../relatorio_final.md`](../relatorio_final.md).

## Objetivo

Verificar se existem diferenças nas cores das folhas entre as quatro classes escolhidas para o projeto.

O histograma foi utilizado como uma primeira análise das imagens antes da implementação da classificação.

## Classes analisadas

Foram utilizadas as quatro classes escolhidas para o projeto:

- `Tomato___healthy`
- `Tomato___Late_blight`
- `Tomato___Septoria_leaf_spot`
- `Tomato___Tomato_Yellow_Leaf_Curl_Virus`

## Método

As imagens foram convertidas do espaço de cor RGB para HSV.

O histograma foi utilizado para observar a distribuição dos valores de cor presentes nas imagens. A análise foi feita sobre uma amostra das imagens das quatro classes.

O objetivo não foi classificar as imagens neste momento, mas verificar visualmente se existem diferenças de cor que possam ser utilizadas posteriormente como características para o classificador.

## Código

O código utilizado está em:

`docs/experiment_histograma/histograma_hsv.py`

Para executar o experimento a partir da raiz do projeto:

```bash
python3 docs/experiment_histograma/histograma_hsv.py 
```

## Resultado

O resultado gerado pelo experimento está em:

`docs/experiment_histograma/results/Figure_1.png`

## Análise

O canal H apresentou diferenças visíveis entre as classes. `Tomato___Tomato_Yellow_Leaf_Curl_Virus`
teve maior concentração em uma faixa de matizes amarelados, enquanto `Tomato___healthy` e
`Tomato___Septoria_leaf_spot` tiveram distribuições mais sobrepostas. Esta observação vem da
amostra exploratória da M1 e não mede desempenho de classificação.

## Conclusão

Este experimento inicial indicou que o canal H pode contribuir como característica de cor, mas
não separa sozinho todas as classes. Essa observação motivou a investigação posterior de outros
atributos de cor e textura, documentada no relatório final.
