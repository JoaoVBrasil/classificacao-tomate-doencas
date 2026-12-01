# Relatório final (M3-A) — Classificação de doenças em folhas de tomate por cor e textura

**Grupo 14 — Processamento de Imagens 2026-02**
**Integrantes:** João Vitor Schwambach Brasil e Luiz Gustavo Machado Muller.
**Versão avaliada:** tag `m3-final` = commit `0ea2d584c3f3a13e371fcd1afe06c7ce4886c418` (ver README, seção “Versão de entrega”).

> Todos os números deste relatório vêm de `results/m3/` e foram gerados com a semente 42
> pelos comandos da seção 12. A avaliação é feita sobre o PlantVillage (fotos de folha
> destacada, fundo de laboratório) e **não** mede desempenho em lavoura.

## 1. Problema, contexto, objetivos e escopo final

**Problema.** Dada a foto de uma folha de tomateiro, dizer em qual das quatro classes ela
está: saudável, requeima (*Late blight*), septoriose (*Septoria leaf spot*) ou vírus do
vira-cabeça-amarelo (TYLCV). Usamos só técnicas clássicas de PDI (segmentação, atributos de
cor e textura) e classificadores clássicos, sem redes profundas.

**Contexto.** Triagem inicial de baixo custo; não é diagnóstico agronômico.

**Escopo final (o que foi de fato concluído).**

| Item | Estado na M3 |
|---|---|
| Fluxo completo imagem → classe | Concluído (`python -m tomato_pdi predict`) |
| Divisão treino/validação/teste sem vazamento de duplicatas | Concluído (seção 3) |
| Baseline + comparações controladas (segmentação, atributos, classificador e pré-processamento) | Concluído (seção 6) |
| Métricas (F1 macro, matriz de confusão), análise de erros, robustez | Concluído (seções 7–8) |
| Ferramenta para anotação manual e avaliação Dice/IoU | Disponível (`annotate.py`, `evaluate_masks.py`) |
| Máscaras desenhadas manualmente | Fora do escopo desta entrega |
| Teste em fotos de campo | **Não feito** |

Não foram produzidas máscaras desenhadas manualmente. A qualidade da segmentação foi avaliada indiretamente (efeito na classificação, E1) e por concordância com GrabCut, que não é verdade-terreno humana.

**Mudanças em relação à proposta (M1) e à M2.**
1. A M2 só calculava atributos. Na M3 entrou o classificador (era o plano).
2. Descobrimos que o fundo da imagem revela a classe (seção 7.3). Por isso reportamos dois
   modelos: **completo** (imagem inteira) e **somente folha** (região segmentada). O segundo
   é o que usamos para afirmar algo sobre reconhecer a doença.
3. Atributos novos além dos da M2: histograma de matiz e atributos de lesão.

**Atendimento aos objetivos.** O objetivo de classificar as 4 classes com cor e textura foi
atingido no PlantVillage (F1 macro 0,95 no teste, modelo somente folha). O critério “não
depender de aprendizado profundo” foi cumprido. O critério de utilidade prática (robustez a
condições reais) **não** foi atingido, como mostra a seção 7.4.

## 2. Fundamentação e fontes

- HUGHES, D. P.; SALATHÉ, M. *An open access repository of images on plant health to enable the development of mobile disease diagnostics.* arXiv:1511.08060, 2015. https://arxiv.org/abs/1511.08060.
- MOHANTY, S. P.; HUGHES, D. P.; SALATHÉ, M. *Using Deep Learning for Image-Based Plant Disease Detection.* Frontiers in Plant Science, 7, artigo 1419, 2016. https://doi.org/10.3389/fpls.2016.01419.
- GONZALEZ, R. C.; WOODS, R. E. *Digital Image Processing*, 4ª ed., Pearson, 2018, ISBN 9780133356724 (segmentação, morfologia, espaços de cor). https://openlibrary.org/isbn/9780133356724.
- HARALICK, R. M.; SHANMUGAM, K.; DINSTEIN, I. *Textural Features for Image Classification.* IEEE Transactions on Systems, Man, and Cybernetics, SMC-3(6), 610–621, 1973. https://doi.org/10.1109/TSMC.1973.4309314.
- PEDREGOSA, F. et al. *Scikit-learn: Machine Learning in Python.* Journal of Machine Learning Research, 12(85), 2825–2830, 2011. https://jmlr.org/papers/v12/pedregosa11a.html.
- PIZER, S. M. et al. *Adaptive histogram equalization and its variations.* Computer Vision, Graphics, and Image Processing, 39(3), 355–368, 1987. https://doi.org/10.1016/S0734-189X(87)80186-X.
- ROTHER, C.; KOLMOGOROV, V.; BLAKE, A. *GrabCut: Interactive Foreground Extraction Using Iterated Graph Cuts.* ACM Transactions on Graphics, 23(3), 309–314, 2004. https://doi.org/10.1145/1015706.1015720.

Os dados bibliográficos foram conferidos em Crossref/OpenAlex, na página oficial do JMLR, no arXiv
e no catálogo Open Library (ISBN 9780133356724 para Gonzalez & Woods).

## 3. Dados, referências e protocolo de avaliação

**Dados.** A cópia local do projeto contém 18.160 imagens nas 10 pastas de tomate; a M3 usa
10.628 JPG 256×256 de quatro classes: 1.591 saudáveis, 1.909 requeima, 1.771
septoriose e 5.357 TYLCV. A equipe informa que filtrou do dataset PlantVillage
apenas as imagens de tomate e identifica o ZIP local como versão
`without_augmentation`. O registro Mendeley citado é
[`10.17632/tywbtsjrjv.1`](https://data.mendeley.com/datasets/tywbtsjrjv/1); seu metadado de
licença declara CC0 1.0. Esse registro descreve 61.486 imagens, 39 classes e
seis técnicas de aumento para a coleção completa. Os números deste experimento descrevem
o recorte local (18.160 imagens de tomate, das quais 10.628 pertencem às quatro classes
usadas na M3), não toda a publicação Mendeley. A seleção `without_augmentation` é a
proveniência informada pela equipe; as contagens, por si só, não provam o histórico de
cada arquivo.

**Referência (verdade-terreno).** O rótulo da pasta de cada imagem. Para a tarefa de
classificação isso é uma referência adequada (rótulos do repositório original). Para
segmentação, não foram produzidas máscaras humanas nesta entrega. Há 40 máscaras
automáticas GrabCut para comparação exploratória, mas elas não são verdade-terreno humana.

**Auditoria de duplicatas** (`results/m3/auditoria_duplicatas.json`, `inventario.csv`):
- 14 pares de cópias exatas (mesmo MD5). O dHash de 256 bits encontrou 15 pares com distância
  ≤ 24; esse total inclui as 14 cópias exatas, restando 1 par quase idêntico não exato.
  Nenhum par entre classes diferentes. São 15 grupos de duas imagens (30 imagens no total).
- Nenhuma variante rotacionada/espelhada foi encontrada, o que é coerente com
  `without_augmentation`.
- Um dHash de 64 bits foi testado antes e **descartado**: formou grupos falsos (até um com
  48 imagens e pares de classes diferentes). O de 256 bits só encontrou os pares reais.
- **Limite:** o PlantVillage tem várias fotos da mesma folha em ângulos/iluminações
  diferentes. Isso não é detectável por hash e não temos o ID da folha. Pode haver vazamento
  residual e, portanto, números otimistas.

**Divisão** (`results/m3/divisao.csv`): `StratifiedGroupKFold`, semente 42, grupos =
imagens duplicadas juntas. Teste: 2.126 imagens (~20%); desenvolvimento: 8.502 imagens. Há 0
grupos em comum entre os dois (verificado em código e em teste unitário).

| Classe | Dev | Teste |
|---|---:|---:|
| Saudável | 1.273 | 318 |
| Requeima | 1.527 | 382 |
| Septoriose | 1.417 | 354 |
| TYLCV | 4.285 | 1.072 |

**Regras de uso dos dados.**
- Validação = validação cruzada agrupada de 5 folds **dentro do dev**. Toda decisão
  (segmentação, atributos, classificador, hiperparâmetros) usa só ela.
- O teste foi usado uma vez por modelo, depois das decisões. Os padronizadores (`StandardScaler`)
  são ajustados só no treino de cada fold.
- **Divulgação:** o modelo “somente folha” foi criado *depois* de ver a verificação de fundo
  (feita só no dev). Ele foi avaliado no teste uma única vez, mas a decisão de criá-lo veio
  de um resultado de validação, não do teste.

**Métrica principal:** F1 macro (média do F1 das 4 classes), porque TYLCV tem 50% das
imagens e a acurácia sozinha esconderia erro nas outras classes. Também: acurácia, precisão e
revocação por classe, matriz de confusão e IC 95% por bootstrap (1.000 reamostragens do teste).

## 4. Pipeline final e organização da implementação

```
imagem BGR 256x256
  → [pré-processamento] caminho principal sem ajuste; ablação separada com mediana 3×3 + CLAHE
  → [segmentação] limiar HSV (H 20–100, S ≥ 35, V ≥ 25) + abertura 3×3 + fechamento 5×5
                  + maior componente conexo      (modelo "somente folha")
                  ou GrabCut inicializado por retângulo central (comparação adicional)
                  ou imagem inteira                (modelo "completo")
  → [descrição] 5 grupos de atributos dentro da região
  → [decisão] SVM RBF (padronização + C=100, gamma="scale", class_weight="balanced")
  → classe prevista
```

O GrabCut foi avaliado como alternativa sem limiar HSV fixo, inicializado por um retângulo
central. Ele ainda usa modelos de aparência/cor para separar primeiro plano e fundo; portanto,
não é um método literalmente independente da cor.

| Módulo | Papel |
|---|---|
| `src/tomato_pdi/pipeline.py` | Leitura, HSV, morfologia, GrabCut, geometria, cor média, GLCM |
| `src/tomato_pdi/audit.py` | MD5, dHash, grupos de duplicatas, inventário |
| `src/tomato_pdi/features.py` | Pré-processamento opcional, variantes de segmentação e grupos de atributos |
| `src/tomato_pdi/classify.py` | Divisão, validação cruzada, ablações, teste, robustez, predição |
| `src/tomato_pdi/__main__.py` | Linha de comando |
| `tests/` | 26 testes (4 da M2, 16 da M3 e 6 da ferramenta de máscaras) |

**Atributos (23 colunas por imagem)**

| Grupo | Colunas | Observação |
|---|---|---|
| geometria | área %, perímetro, circularidade | Constantes no modelo completo (a região é a imagem toda) |
| cor_media | H, S, V, L, a, b médios na região | |
| textura_glcm | contraste, homogeneidade, energia | GLCM 16 níveis, 3 deslocamentos |
| cor_hist | histograma de matiz em 8 faixas | **novo na M3** |
| lesao | fração de “não verde” na folha, nº de manchas, área média | **novo na M3** |

## 5. Justificativa das decisões e parâmetros

- **HSV com H 20–100:** faixa de verde/amarelo-esverdeado herdada da M1/M2; não foi reajustada
  na M3 para não usar o teste e para manter a comparação com a M2. Efeito colateral: lesões
  marrons ficam fora da máscara (usado de propósito no atributo de lesão: buraco dentro da
  folha = lesão).
- **Abertura 3×3 e fechamento 5×5:** valores da M2. Na M3 a morfologia praticamente não mudou
  o F1 (seção 6.1).
- **F1 macro e `class_weight`:** compensam o desbalanceamento (TYLCV 50%).
- **Grade pequena de hiperparâmetros** (RF 4 combinações; KNN k ∈ {3, 5, 11, 21}; SVM
  C ∈ {1, 10, 100}) para limitar o risco de ajuste excessivo à validação.
- **Escolha automática por F1 de validação:** o código escolhe a melhor opção em cada
  etapa. A de segmentação escolheu “imagem inteira”, o que gerou a investigação da seção 7.3.

## 6. Baseline, comparações controladas e procedimento experimental

**Baselines.**
- B0: classe majoritária (piso).
- B1 (baseline explícito): **configuração da M2** — HSV + morfologia, 12 atributos da M2
  (geometria, cor média, GLCM), Random Forest (200 árvores).

Dentro de cada comparação pareada, as opções usam as mesmas imagens, divisão agrupada e 5
folds. As comparações específicas de GrabCut excluem uma imagem com máscara vazia dos dois
modelos; E1 mantém essa imagem com o fallback documentado do pipeline. Entre parênteses:
média ± desvio do F1 macro nos folds de validação. As tabelas vêm de `results/m3/*.csv`
(modelo completo) e `results/m3/somente_folha/*.csv`.

### 6.1 E1 — A segmentação ajuda? (muda só a região; RF e atributos M2 fixos)

| Região | F1 macro validação |
|---|---:|
| Imagem inteira (sem máscara) | 0,923 ± 0,009 |
| HSV, maior componente | 0,897 ± 0,004 |
| HSV + abertura/fechamento (M2) | 0,898 ± 0,004 |
| GrabCut (retângulo central) | 0,892 ± 0,008 |

Respostas: (a) a morfologia não melhora a classificação (diferença de 0,001, menor que o
desvio); (b) HSV e GrabCut também ficam abaixo da imagem inteira, diferença compatível com a
influência do fundo e com remoção de informação visual útil. O GrabCut, neste protocolo, não
superou a máscara HSV.

### 6.2 E2 — Quais atributos importam? (RF, modelo somente folha; remoção de um grupo por vez)

| Conjunto | F1 macro validação |
|---|---:|
| Todos os grupos | 0,934 ± 0,003 |
| M2 (geometria+cor+GLCM) | 0,898 ± 0,004 |
| Todos menos cor_media | 0,882 ± 0,009 |
| Todos menos textura_glcm | 0,911 ± 0,006 |
| Todos menos cor_hist | 0,901 ± 0,006 |
| Todos menos geometria | 0,926 ± 0,004 |
| Todos menos lesao | 0,931 ± 0,003 |
| Somente cor_media | 0,781 ± 0,011 |
| Somente textura_glcm | 0,697 ± 0,011 |
| Somente cor_hist | 0,678 ± 0,009 |
| Somente lesao | 0,433 ± 0,006 |
| Somente geometria | 0,396 ± 0,013 |

Cor e textura são os grupos mais úteis; juntar histograma de matiz e lesão aos atributos da
M2 sobe 0,035. O grupo `lesao` isolado é fraco e removê-lo quase não muda nada (0,002,
dentro do desvio): **não podemos afirmar que ele ajuda**. Figuras: `ablacao_atributos.png`.

### 6.3 E3 — Qual classificador? (atributos de E2, modelo somente folha)

| Classificador (melhor da grade) | F1 macro validação |
|---|---:|
| k-NN (k=3, pesos por distância) | 0,892 ± 0,008 |
| Random Forest (sem limite de profundidade, folha mínima 1) | 0,934 ± 0,003 |
| SVM RBF (C=10) | 0,948 ± 0,004 |
| **SVM RBF (C=100)** | **0,950 ± 0,005** |

O SVM com C=100 foi escolhido automaticamente. A diferença entre C=10 e C=100 (0,002) está
dentro do desvio; entre SVM e RF (0,016) é maior que o desvio, mas os três modelos foram
ajustados na mesma grade pequena, então a diferença deve ser lida como indicativa. Tabela
completa: `results/m3/somente_folha/comparacao_classificadores.csv`.

### 6.4 E4 — O pré-processamento melhora robustez? (mesma divisão, folds e SVM)

Comparação pareada entre a extração original e mediana 3×3 seguida de CLAHE no canal L do
Lab (`clipLimit=2`, grade 8×8). Ambas usam a variante HSV+morfologia, os mesmos atributos,
SVM RBF C=100, a divisão dev/teste e os mesmos cinco folds. A robustez é medida também nas
mesmas perturbações do conjunto de teste. Os resultados são gravados em
`somente_folha/ablacao_preprocessamento.csv` e `somente_folha/robustez_preprocessamento.csv`.

| Configuração | F1 validação | F1 teste (IC 95%) | Acurácia teste |
|---|---:|---:|---:|
| Sem pré-processamento | 0,950 ± 0,005 | 0,949 (0,938–0,959) | 0,958 |
| Mediana 3×3 + CLAHE (L do Lab) | 0,942 ± 0,004 | 0,947 (0,936–0,957) | 0,956 |

O pré-processamento não melhorou a classificação original: a diferença no teste foi pequena
e os intervalos se sobrepõem; a validação caiu 0,007. A questão principal é se ele melhora
os casos perturbados, apresentada na seção 7.4.

## 7. Resultados

### 7.1 Tabela consolidada no conjunto de teste (2.126 imagens)

| Modelo | F1 macro | IC 95% (bootstrap) | Acurácia |
|---|---:|---|---:|
| B0 — classe majoritária | 0,168 | 0,163–0,172 | 0,504 |
| B1 — baseline M2 (HSV+morfologia, atributos M2, RF) | 0,900 | 0,885–0,913 | 0,921 |
| **Final somente folha** (HSV+morfologia, 5 grupos, SVM) | **0,949** | 0,938–0,959 | 0,958 |
| Final completo (imagem inteira, 5 grupos, SVM) — *inflado por fundo* | 0,981 | 0,974–0,987 | 0,982 |

Por classe, modelo somente folha:

| Classe | Precisão | Revocação | F1 |
|---|---:|---:|---:|
| Saudável | 0,990 | 0,981 | 0,986 |
| Requeima | 0,880 | 0,921 | 0,900 |
| Septoriose | 0,937 | 0,921 | 0,929 |
| TYLCV | 0,984 | 0,976 | 0,980 |

Matriz de confusão: `results/m3/somente_folha/matriz_confusao_teste.png`
(baseline: `matriz_confusao_teste_baseline.png`).

![Matriz de confusão somente folha](../results/m3/somente_folha/matriz_confusao_teste.png)

Ganho do baseline para o final somente folha: +0,049 de F1 macro, com ICs que não se
sobrepõem. Esse ganho mistura duas mudanças (atributos novos e SVM), então **não** isola a
contribuição de cada uma; essa separação vem de E2 (atributos: +0,036 com RF) e E3.

### 7.2 Exemplos de sucesso e falha

`results/m3/somente_folha/exemplos_sucesso_falha.png` mostra acertos e erros do teste.
Os erros mais comuns do modelo somente folha: TYLCV previsto como requeima (24 casos),
septoriose previsto como requeima (18), requeima previsto como septoriose (20) e TYLCV
(7). Folhas com amarelecimento leve ou manchas escuras difusas se confundem com requeima.
Lista completa em `results/m3/somente_folha/erros_teste.csv`.

![Exemplos](../results/m3/somente_folha/exemplos_sucesso_falha.png)

### 7.3 Verificação de atalho: o fundo revela a classe

`python -m tomato_pdi background-check` compara atributos de cor dos quatro cantos 24×24,
do fundo fora da máscara GrabCut e da folha dentro dela. Usa RF, os mesmos folds agrupados
de validação e 10.627 imagens: uma imagem teve falha de segmentação GrabCut e foi excluída
de todas as três comparações. Resultados em `results/m3/verificacao_fundo.csv`:

| Modelo | F1 macro validação |
|---|---:|
| Classe majoritária | 0,168 |
| RF só com 4 cantos (fundo) | **0,935 ± 0,007** |
| RF com cor média do fundo fora do GrabCut | **0,891 ± 0,004** |
| RF com cor média da região GrabCut | 0,797 ± 0,008 |

Mesmo excluindo a folha, o fundo GrabCut ainda dá F1 0,891; logo, o GrabCut reduz, mas não
elimina, o atalho. Além disso, GrabCut usa modelos de aparência/cor internamente e não é
independente da cor. No PlantVillage, as classes foram fotografadas em sessões/fundos
diferentes. Consequências:
1. O modelo **completo** (0,981) está contaminado por esse atalho e não deve ser citado como
   capacidade de reconhecer doença.
2. O modelo **somente folha** reduz o problema, mas **não o elimina com certeza**: a máscara
   HSV pode deixar passar sombras e bordas, e a iluminação da folha também varia por sessão.
   O valor 0,949 é um teto otimista.
3. Seria necessário um teste com fotos de outra origem (campo) para saber o desempenho real.

Comparação de classificação controlada entre as regiões HSV e GrabCut, com os mesmos 23
atributos, SVM RBF C=100, divisão e folds (`comparacao_modelo_grabcut.csv`). A imagem com
falha GrabCut foi excluída dos dois modelos; ambos usam as mesmas 10.627 imagens:

| Região | F1 validação | F1 teste (IC 95%) | Acurácia teste |
|---|---:|---:|---:|
| HSV + morfologia | 0,948 ± 0,007 | 0,952 (0,941–0,962) | 0,961 |
| GrabCut | 0,950 ± 0,006 | 0,956 (0,946–0,966) | 0,964 |

Os intervalos se sobrepõem e a diferença é pequena; não há evidência conclusiva de que
GrabCut melhore a classificação em relação a HSV neste conjunto.

### 7.4 Robustez a iluminação, ruído, escala e rotação (teste, modelo já treinado)

| Perturbação | Completo | Somente folha, sem pré-processamento | Somente folha, mediana + CLAHE |
|---|---:|---:|---:|
| Original | 0,981 | 0,949 | 0,947 |
| Brilho −30% | 0,740 | 0,820 | 0,809 |
| Brilho +30% | 0,751 | 0,795 | **0,851** |
| Ruído gaussiano σ=15 | 0,371 | **0,109** | **0,284** |
| Desfoque 5×5 | 0,682 | 0,664 | 0,699 |
| Perda de resolução (256→128→256) | 0,706 | 0,681 | 0,743 |
| Rotação 90° | 0,979 | 0,945 | 0,943 |

A comparação com pré-processamento usa a mesma divisão, os mesmos folds, SVM RBF C=100,
atributos e imagens de teste da configuração somente folha. Mediana + CLAHE melhora
descritivamente brilho +30%, ruído, desfoque e escala; piora brilho −30% e fica praticamente
igual no original e na rotação. O F1 sob ruído sobe de 0,109 para 0,284, mas continua baixo.
Portanto, o ganho é parcial e não justifica adotar o pré-processamento como solução geral.
O modelo permanece frágil a ruído e variações de iluminação; não foi validado em campo.

## 8. Análise de erros, limitações e ameaças à validade

1. **Atalho de fundo** (7.3): principal ameaça à validade. Pode inflar todos os resultados.
2. **Vazamento residual por mesma folha** (seção 3): fotos diferentes da mesma folha podem cair
   em dev e teste.
3. **Máscaras manuais fora do escopo desta entrega:** não há Dice/IoU contra anotação humana.
   `annotate.py` e `evaluate_masks.py` permanecem disponíveis como ferramentas opcionais para
   trabalho futuro. Não foram produzidas máscaras desenhadas manualmente. A qualidade da
   segmentação foi avaliada indiretamente (efeito na classificação, E1) e por concordância com
   GrabCut, que não é verdade-terreno humana. Como comparação exploratória separada,
   `generate_grabcut_masks.py` gerou 40 referências
   automáticas (10 por classe) com GrabCut e semente 42. HSV+morfologia contra esse proxy obteve
   Dice macro por classe 0,9025 e IoU macro por classe 0,8293 (`annotations/grabcut_reference/`).
   **Esses valores medem concordância entre dois métodos automáticos, não acurácia da máscara,
   não são máscaras manuais e não substituem a anotação humana.**
4. **Teste único e conjunto único:** um só sorteio de divisão; o IC por bootstrap mede
   variação de amostragem do teste, não de outras divisões nem de outros domínios.
5. **Escolha entre modelos feita com validação cruzada** (leve otimismo na validação).
6. **Parâmetros HSV fixos** e dependentes da iluminação.
7. **Classes limitadas:** só 4 das 10 classes de tomate; folhas com outras doenças serão
   forçadas a cair em uma das 4 classes.
8. **Desbalanceamento** (TYLCV 50%): tratado com pesos, mas as classes menores têm mais erros.
9. **Custo computacional:** a extração GrabCut é bem mais lenta que as variantes HSV; a
   execução foi feita em CPU e o tempo não foi medido formalmente. `run-all` pode levar
   dezenas de minutos neste recorte de 10.628 imagens.

## 9. Conclusão e melhorias futuras

Com atributos de cor e textura e um SVM, o pipeline clássico separa as 4 classes com F1 macro
de 0,95 no teste do PlantVillage (0,90 com a configuração da M2). Os atributos de cor e textura
são os que mais contribuem. Mediana + CLAHE melhora parte das perturbações, mas o F1 sob ruído
σ=15 permanece em 0,284. O fundo ainda revela a classe, GrabCut não elimina esse atalho e
não há teste em campo. Portanto, **o resultado vale para este conjunto**, e não para uso real.

Melhorias futuras, em ordem de valor: testar em fotos de outra origem; investigar
filtros/normalização alternativos porque mediana + CLAHE trouxe ganhos parciais; testar
estratégias de segmentação e controle de fundo além do GrabCut (que ainda mantém F1 alto usando
apenas o fundo); obter ID da folha para uma divisão sem vazamento. Máscaras desenhadas
manualmente e Dice/IoU contra anotação humana ficaram fora do escopo desta entrega; a ferramenta
está disponível para um trabalho futuro. Nesta entrega, não há Dice/IoU contra anotação humana:
0,9025/0,8293 é somente concordância entre HSV+morfologia e GrabCut.

## 10. Evolução M1 → M2 → M3 e tratamento do feedback

| Etapa | O que foi feito | Evidência |
|---|---|---|
| M1 | Proposta e registros dos experimentos iniciais de histograma HSV e segmentação por limiar em uma amostra | `docs/proposta.md`, `docs/experiment_*` |
| M2 | Pipeline executável, 48 imagens, morfologia comparada, atributos de cor/textura/geometria, proxy Dice/IoU | `docs/relatorio_m2.md`, `results/m2/` |
| M3 | Auditoria de duplicatas, divisão agrupada, classificador, baseline, 4 ablações, robustez, comparação GrabCut/fundo; ferramenta de anotação manual criada, sem máscaras humanas (fora do escopo desta entrega) | este relatório, `results/m3/`, `annotate.py`, `evaluate_masks.py` |

Pendências do feedback da M1/M2 e situação: (1) reprodução em mais imagens — **feito** (10.628);
(2) caminhos consistentes — **feito** (CLI com argumentos); (3) textura e separação
requeima × septoriose — **feito** (GLCM e classificador; requeima × septoriose continua a
confusão mais comum, 18+20 erros no teste); (4) divisão sem vazamento de variantes — **feito
até onde os dados permitem** (grupos por hash); (5) limitação PlantVillage vs. campo —
**mantida e reforçada** (7.3, 7.4); (6) máscaras manuais — **fora do escopo desta entrega**;
a ferramenta permanece disponível para uso futuro.

## 11. Contribuições dos integrantes e uso de IA generativa

**Evidência do histórico Git até o commit M3 `dcc6e745` (30/11/2026).**
`git shortlog -sne --all` nesse estado registra 28 commits sob o autor Git
`Joao Brasil <joaovitorsbrasil11@gmail.com>`, entre 31/08/2026 e 30/11/2026.
A tabela considera também os tipos de arquivos, datas e commits relevantes; a
contagem, isoladamente, não mede participação. O levantamento limita-se aos
registros até esse commit; alterações posteriores não são usadas para atribuir
contribuições históricas.

| Integrante | Evidência rastreável no Git | O que o histórico permite afirmar |
|---|---|---|
| João Vitor Schwambach Brasil | O histórico sob `Joao Brasil` inclui o código e a documentação do histograma/segmentação HSV na M1 ([segmentação HSV, 01/09/2026](https://github.com/JoaoVBrasil/classificacao-tomate-doencas/commit/8a8fc228)), o pipeline, testes e relatório M2 ([M2, 27/10/2026](https://github.com/JoaoVBrasil/classificacao-tomate-doencas/commit/bcecac15)) e os módulos `audit.py`, `features.py`, `classify.py`, testes, resultados e relatório M3 ([M3, 30/11/2026](https://github.com/JoaoVBrasil/classificacao-tomate-doencas/commit/dcc6e745)). | Os commits sustentam atribuição Git de implementação e experimentos; também atribuem commits de documentação a esse autor. O histórico não comprova trabalho não commitado nem revisão individual. |
| Luiz Gustavo Machado Muller | `git log --all --author="Luiz"` até `dcc6e745` não retorna commits; nenhum arquivo nesse histórico está atribuído a esse autor. | O histórico Git não atribui commits a Luiz. As responsabilidades declaradas pela dupla estão registradas na tabela abaixo, sem serem apresentadas como evidência de autoria Git. |

**Atividades do projeto e divisão de responsabilidades (declaração da dupla).** O trabalho foi
desenvolvido em dupla, com apoio mútuo ao longo de todas as etapas. A tabela indica quem assumiu
a responsabilidade principal por cada atividade; em várias delas houve discussão, revisão e
decisões conjuntas. Parte do trabalho conjunto (reuniões, revisões e decisões) não deixa registro
individual no Git, e os commits do repositório estão concentrados em um único autor Git.

| # | Atividade | Etapa | Responsável principal | Observação |
|---|---|---|---|---|
| 1 | Definição do problema, objetivos e escopo (classificação de doenças em folhas de tomate) | M1 | Ambos | Decisão conjunta |
| 2 | Escolha do conjunto de dados (PlantVillage, subconjunto de 4 classes) e registro de origem e licença | M1 | Ambos | |
| 3 | Revisão bibliográfica e fundamentação | M1 | Luiz | |
| 4 | Experimento de histograma HSV por classe | M1 | João | |
| 5 | Experimento de segmentação HSV | M1 | João | |
| 6 | Proposta do projeto e plano das etapas | M1 | Luiz | Revisão técnica: João |
| 7 | Pipeline da M2 (segmentação, morfologia, descritores de cor, geometria e GLCM) | M2 | João | |
| 8 | Testes automatizados do pipeline | M2 | João | |
| 9 | Relatório da M2 e resposta ao feedback da M1 | M2 | Luiz | Revisão técnica: João |
| 10 | Auditoria dos dados (duplicatas, variantes aumentadas) e divisão treino/validação/teste agrupada | M3 | João | |
| 11 | Extração de atributos e classificação (baseline B0/B1 e modelo final) | M3 | João | |
| 12 | Comparações controladas (atributos, segmentação, pré-processamento) | M3 | João | Interpretação: Ambos |
| 13 | Teste de viés de fundo e análise de robustez | M3 | João | Interpretação: Ambos |
| 14 | Avaliação final no teste, métricas, matriz de confusão e intervalos de confiança | M3 | João | |
| 15 | Análise de erros, limitações e ameaças à validade | M3 | Ambos | |
| 16 | Comparação com máscaras GrabCut (referência automática) | M3 | João | |
| 17 | Relatório final, README e organização do repositório | M3 | Luiz | Revisão técnica: João |
| 18 | Declaração de uso de IA e registro de fontes | M3 | Ambos | |
| 19 | Revisão cruzada dos materiais e verificação dos links | M3 | Luiz | |
| 20 | Submissão da versão final (tag e commit) | M3 | Ambos | |

O nome de autor do Git é evidência de autoria dos commits; a tabela acima registra a divisão
de responsabilidades declarada pela dupla e o apoio mútuo, incluindo atividades sem autoria
individual identificável no histórico. A M3-B (vídeo, slides e demonstração) foi informada como
entregue separadamente; não há link de vídeo registrado neste repositório.

**IA generativa:** detalhada em [`../AI_USAGE.md`](../AI_USAGE.md) (registro M3). Em resumo:
Claude (Anthropic, chat) apoiou o desenvolvimento e a documentação da M3; o Copilot SDK
no VS Code auxiliou as ferramentas de anotação/avaliação de máscaras e os experimentos
documentados. O registro de uso não atribui confirmação ou revisão individual.

## 12. Reprodução

```bash
python3 -m venv .venv && source .venv/bin/activate
python -m pip install ".[dev]"
# dados: obter conforme images/README.md em images/tomato_subset/<classe>/
python -m pytest                      # 26 testes
python -m tomato_pdi run-all --dataset-dir images/tomato_subset --results-dir results/m3
# avaliação direta após `features`; run-all já inclui esta etapa
python -m tomato_pdi evaluate --dataset-dir images/tomato_subset --results-dir results/m3
python -m tomato_pdi segmentation-check
python -m tomato_pdi predict "images/tomato_subset/Tomato___Late_blight/image (9).JPG" \
       --results-dir results/m3/somente_folha
# opcionais, não executados nesta entrega: anotação e avaliação com máscaras humanas
python annotate.py --dataset-dir images/tomato_subset --output-dir annotations/manual_masks
python evaluate_masks.py --dataset-dir images/tomato_subset \
       --annotations-dir annotations/manual_masks
# comparação automática, separada da anotação humana
python generate_grabcut_masks.py --dataset-dir images/tomato_subset \
       --output-dir annotations/grabcut_reference
python evaluate_masks.py --dataset-dir images/tomato_subset \
       --annotations-dir annotations/grabcut_reference
```

Passos separados: `audit`, `features`, `background-check`, `evaluate` (inclui `segmentation-check`
e `preprocessing-check`).
Semente: 42 (divisão, RF, SVM, bootstrap, ruído). Modelos treinados já estão em
`results/m3/modelo_final.joblib` (completo) e `results/m3/somente_folha/modelo_final.joblib`.
Os números podem variar na terceira casa decimal com outras versões de scikit-learn/OpenCV
(usadas aqui: scikit-learn 1.9.1, OpenCV 5.0.0, Python 3.12).

Mapa dos arquivos em `results/m3/`: `inventario.csv` e `auditoria_duplicatas.json` (dados);
`divisao.csv`; `atributos_*.csv` (atributos por variante); `ablacao_segmentacao.*`,
`ablacao_atributos.*`, `comparacao_classificadores.*` (E1–E3, modelo completo);
`verificacao_fundo.csv`, `comparacao_modelo_grabcut.csv`; `resultado_teste.csv`,
`resumo_m3.json`, `predicoes_teste.csv`,
`erros_teste.csv`, `robustez.csv` e figuras; `somente_folha/` repete tudo para o modelo
somente folha, com `ablacao_preprocessamento.csv` e `robustez_preprocessamento.csv`.
