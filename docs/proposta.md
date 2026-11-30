# Proposta Técnica — Revisada para M2

> **Estado na M1 (histórico); ver [`relatorio_final.md`](relatorio_final.md) para o estado final.**
> **Situação registrada na M2 (27/10/2026):** a proposta da M1 foi mantida quanto às quatro classes
> e ao foco em cor/textura. A implementação M2 já processa imagens, segmenta por
> HSV, compara morfologia, calcula descritores e grava resultados. A classificação
> e a avaliação com máscaras manuais estavam planejadas para a M3 naquela etapa.
> O relatório histórico com evidências e limitações está em
> [`relatorio_m2.md`](relatorio_m2.md).

## 1. Problema

O projeto investiga a **classificação de doenças foliares em plantas de tomate** a partir de fotografias digitais de folhas individuais, utilizando técnicas clássicas de Processamento Digital de Imagens — segmentação, extração de características de cor e textura, e classificação — sem depender de aprendizado profundo.

Evitamos deliberadamente uma formulação genérica como "usar IA para reconhecer doenças em plantas". Delimitamos:

- **Cultura:** apenas tomate (*Solanum lycopersicum*), não o dataset PlantVillage completo (14 culturas, 38 classes).
- **Classes:** 4, não as 10 disponíveis para tomate no dataset.
- **Entrada:** imagem de uma única folha, fotografada isoladamente contra um fundo relativamente uniforme (como no PlantVillage) — não uma foto de campo com múltiplas folhas e fundo variável.
- **Saída:** rótulo de uma entre 4 classes.

Essa condição é a hipótese de escopo inicial, não uma propriedade garantida de
todos os arquivos locais: a inspeção M2 encontrou variação de fundo e exemplos
com folhas sobrepostas. Ver [`relatorio_m2.md`](relatorio_m2.md) e
[`../images/README.md`](../images/README.md). A origem exata e a adequação do
recorte local não foram verificadas independentemente nesta proposta; ver
[`../PENDENCIAS_HUMANAS.md`](../PENDENCIAS_HUMANAS.md).

### Por que estas 4 classes

| Classe | Sintoma visual predominante |
|---|---|
| Saudável | Ausência de lesões; folha verde e uniforme |
| Requeima (*Late blight*) | Lesões grandes, irregulares, verde-acinzentadas a marrom-escuras, aspecto "encharcado" |
| Vira-cabeça-amarelo (*Tomato Yellow Leaf Curl Virus*) | Amarelecimento (clorose) e enrolamento das bordas da folha |
| Septoriose (*Septoria leaf spot*) | Muitas manchas pequenas e circulares, com centro claro/acinzentado e borda escura |

A escolha não foi aleatória: buscamos classes cujos sintomas, descritos na literatura fitopatológica, sugerem assinaturas de **cor e textura qualitativamente diferentes** entre si — em particular, o vira-cabeça-amarelo é o único sintoma que não é "manchas na folha", mas sim deformação + mudança de cor generalizada, o que deve torná-lo o mais fácil de separar das demais classes com características simples. Requeima, septoriose e (por contraste) a classe saudável cobrem, respectivamente, lesões grandes e difusas, lesões pequenas e numerosas, e ausência de lesão — três padrões de textura distintos.

---

## 2. Contexto de aplicação

O diagnóstico de doenças foliares em tomate é hoje feito majoritariamente por inspeção visual — de agrônomos, quando disponíveis, ou do próprio produtor, o que exige experiência nem sempre presente em pequenas propriedades. Um classificador automático de baixo custo, operável a partir de uma foto simples, poderia funcionar como **ferramenta de triagem inicial**: sinalizar quando uma segunda opinião especializada é recomendada, sem substituir diagnóstico profissional.

Não pretendemos, na M1 (nem necessariamente na M3), entregar um produto pronto para uso em campo. O contexto serve para justificar decisões técnicas: por exemplo, assumir imagens de folha isolada e fundo controlado (como no PlantVillage) é uma simplificação razoável para um projeto de disciplina, mas distante do cenário de uso real — o que registramos como limitação explícita na Seção 9, não como algo que pretendemos resolver silenciosamente.

---

## 3. Objetivo

**Objetivo geral:** desenvolver um pipeline de PDI capaz de classificar automaticamente uma imagem de folha de tomate em uma das quatro classes definidas (saudável, requeima, vira-cabeça-amarelo, septoriose), a partir de características de cor e textura extraídas da região foliar segmentada.

**Objetivos específicos:**

1. Segmentar a folha do fundo da imagem.
2. Extrair um conjunto de características de cor (ex.: histogramas em espaço HSV) e de textura (ex.: matriz de coocorrência de níveis de cinza — GLCM) da região foliar segmentada.
3. Avaliar comparativamente pelo menos dois classificadores clássicos (ex.: k-NN e SVM) sobre essas características.
4. Definir e aplicar métricas objetivas de sucesso (Seção 4) para avaliar formalmente os resultados na M2/M3.

O objetivo descreve o que o sistema deve **fazer com as imagens** — não apenas as tecnologias envolvidas.

---

## 4. Entrada, saída e critérios de sucesso

- **Entrada:** imagem digital (RGB) de uma folha de tomate, fotografada individualmente contra um fundo homogêneo, como nas imagens do PlantVillage.
- **Saída:** rótulo de classe entre as 4 definidas (opcionalmente, quando o classificador permitir, acompanhado de uma medida de confiança).

**Critérios de sucesso verificáveis:**

- **M2:** percorrer um fluxo parcial executável de imagem a máscara/descritores e apresentar uma comparação quantitativa reproduzível; por ora, as métricas usam proxy automático e são preliminares.
- **M3:** avaliar classificador sobre dados separados sem vazamento e alcançar desempenho acima do baseline de acaso (25% em quatro classes balanceadas); registrar métricas por classe e matriz de confusão.
- Analisar confusões entre classes, verificando a hipótese de que requeima e septoriose podem se confundir mais que classes com sintomas de cor distintos.

```text
imagem
   ↓
pré-processamento
   ↓
segmentação folha/fundo
   ↓
extração de características (cor + textura)
   ↓
classificação
   ↓
classe prevista
```

## 5. Imagens e dados

Detalhes completos (origem, licença, contagens, instruções de acesso) em [`../images/README.md`](../images/README.md). Resumo:

- Dataset: **PlantVillage** (Hughes & Salathé, 2015) [1], subconjunto de tomate.
- Aproximadamente 54 mil imagens no dataset completo (38 classes, 14 culturas); o subconjunto de tomate tem 10 classes, com contagem de imagens que varia (~14 a 18 mil) conforme o espelho/versão consultado.
- No checkout local, as quatro pastas selecionadas contêm 10.628 imagens; a amostra M2 de 48 imagens mostra variação de fundo e alguns exemplos com folhas sobrepostas. Contagem, protocolo e ressalvas estão em [`../images/README.md`](../images/README.md) e [`relatorio_m2.md`](relatorio_m2.md).
- O registro Mendeley citado declara CC0 1.0. A equipe informa que filtrou a coleção para o subconjunto de tomate e selecionou `without_augmentation`; ver contagens e protocolo em [`../images/README.md`](../images/README.md).


---

## 6. Pipeline preliminar

```mermaid
flowchart LR
    A[Imagem da folha] --> B[Pré-processamento]
    B --> C[Segmentação folha/fundo]
    C --> D[Extração de características de cor e textura]
    D --> E[Classificação]
    E --> F[Classe prevista]
```

Para cada etapa, finalidade, técnicas cogitadas e dúvidas em aberto:

| Etapa | Finalidade | Técnica(s) inicialmente consideradas | Entrada | Saída | Principais dúvidas em aberto |
|---|---|---|---|---|---|
| Pré-processamento | Padronizar imagens antes das etapas seguintes | Redimensionamento; correção de iluminação (ex.: CLAHE); redução de ruído (filtro Gaussiano) | Imagem RGB original | Imagem RGB padronizada | Quanto essa padronização realmente ajuda, já que o PlantVillage tem fundo/iluminação controlados — precisa ser testado |
| Segmentação folha/fundo | Isolar a folha para que características extraídas a seguir não sejam afetadas pelo fundo | Limiarização em HSV (fundo costuma ser claro/homogêneo); método de Otsu; GrabCut (OpenCV) como alternativa mais robusta | Imagem padronizada | Máscara binária + folha segmentada | **Estado na M1 (histórico); ver [relatorio_final.md](relatorio_final.md) para o estado final:** limiarização HSV testada em 1 imagem por classe; Otsu e GrabCut ainda não testados naquela etapa |
| Extração de características | Resumir a folha segmentada em um vetor numérico que capture cor e textura das lesões | Histograma de cor em HSV; GLCM (contraste, homogeneidade, energia) para textura; possível combinação dos dois | Folha segmentada | Vetor de características | Quais descritores realmente discriminam as 4 classes escolhidas — é o cerne da investigação de viabilidade (Seção 8) |
| Classificação | Atribuir uma das 4 classes ao vetor de características | k-NN (baseline simples); SVM; Random Forest | Vetor de características | Classe prevista (+ confiança, se aplicável) | Qual classificador funciona melhor com poucos dados; quantas imagens por classe bastam para um baseline razoável |

### Alternativas consideradas em cada etapa crítica

```mermaid
flowchart TD
    A[Imagem pré-processada] --> B{Segmentação}
    B --> C1["Limiar em HSV"]
    B --> C2["Método de Otsu"]
    B --> C3["GrabCut"]
    C1 --> D[Comparar resultados visualmente]
    C2 --> D
    C3 --> D
```

```mermaid
flowchart TD
    A[Folha segmentada] --> B[Extração de características]
    B --> C1["Histograma de cor HSV"]
    B --> C2["Textura via GLCM"]
    B --> C3["Combinação cor + textura"]
    C1 --> D[Classificador]
    C2 --> D
    C3 --> D
    D --> E1["k-NN"]
    D --> E2["SVM"]
    D --> E3["Random Forest"]
```

Na M1, foram realizados experimentos preliminares com histograma de cor em HSV e
segmentação por limiarização em HSV. Na M2, o limiar HSV e a maior componente
conectada foram transformados em módulo executável; abertura 3×3 e fechamento 5×5
foram comparados com ausência de morfologia. O protocolo, as medidas preliminares e
as limitações estão em [`relatorio_m2.md`](relatorio_m2.md). **Estado na M1
(histórico): Otsu, GrabCut e classificação ainda não estavam implementados; ver
[`relatorio_final.md`](relatorio_final.md) para o estado final.**

---

## 7. Arquitetura preliminar

```mermaid
flowchart LR
    subgraph Dados
    A["images/ — amostra local do PlantVillage \n(subconjunto tomate, 4 classes)"]
    end
    subgraph Processamento["Processamento (M2)"]
    B["src/tomato_pdi/ — segmentação, morfologia, \ncomponentes e descritores"]
    C["tests/ — testes unitários"]
    end
    subgraph Saída["Saída (a partir da M2)"]
    D["results/ — imagens processadas, \nmétricas, gráficos"]
    end
    A --> B --> C --> D
```

O pacote `src/tomato_pdi/` implementava o fluxo parcial M2. Os arquivos CSV, resumo e
figuras eram reproduzidos em `results/m2/`. **Estado na M1 (histórico): o classificador
e as máscaras de referência manuais não estavam implementados; ver
[`relatorio_final.md`](relatorio_final.md) para o estado final.**

---

## 8. Estudo inicial de viabilidade

### 8.1 Razões preliminares para acreditar que o projeto é viável

Razões baseadas em pesquisa e raciocínio técnico, obtidas **antes de qualquer manipulação real das imagens**:

- O PlantVillage é um dos datasets mais utilizados na literatura acadêmica de classificação de doenças de plantas; múltiplos trabalhos publicados obtiveram bons resultados com ele [1, 2], o que é evidência indireta de que o problema é solucionável com as imagens disponíveis.
- O dataset é gratuito, já rotulado por classe, e grande o suficiente mesmo restringindo o escopo a 4 classes de uma única cultura.
- Segundo a descrição textual dos sintomas (Seção 1), as 4 classes escolhidas têm assinaturas visuais qualitativamente distintas — em especial, o vira-cabeça-amarelo (amarelecimento + deformação) deveria ser separável das demais com características simples de cor.
- As técnicas cogitadas (limiarização, GLCM, k-NN/SVM) são clássicas, bem documentadas e não exigem hardware especializado (GPU), compatível com o prazo e os recursos da disciplina.

### 8.2 Investigação inicial

A investigação foi iniciada com o download e a inspeção visual das imagens das quatro classes escolhidas, seguida de testes preliminares de histograma de cor e de segmentação folha/fundo. Resultados completos, código e imagens de cada teste estão documentados nos arquivos linkados abaixo.

- [X] Baixar o subconjunto de tomate do PlantVillage (ver [`images/README.md`](../images/README.md))
- [X] Inspecionar manualmente pelo menos 15–20 imagens de cada uma das 4 classes — observações registradas abaixo
- [X] Verificar separação por histograma de cor em HSV — ver [`docs/experiment_histograma/`](../docs/experiment_histograma/)
- [X] Testar segmentação folha/fundo em um pequeno lote de imagens — ver [`docs/experiment_segmentacao/`](../docs/experiment_segmentacao/)
- [X] Atualizar esta seção com os resultados dos testes, incluindo imagens de exemplo quando possível

#### Inspeção visual das imagens

**Tomato___healthy** — folhas em geral verdes, sem manchas grandes ou alterações evidentes; fundo relativamente uniforme.

**Tomato___Late_blight** — manchas mais escuras, variando em tamanho e formato entre imagens; mais variação de cor que a classe saudável.

**Tomato___Septoria_leaf_spot** — várias manchas pequenas espalhadas, com cor diferente do restante da folha; quantidade e distribuição variam entre imagens.

**Tomato___Tomato_Yellow_Leaf_Curl_Virus** — partes mais amareladas, algumas com bordas enroladas; mudança de cor mais generalizada na folha, não concentrada em manchas pontuais.

Pela observação, foi possível perceber diferenças entre as quatro classes, principalmente em cor e em presença/distribuição de manchas — mas ainda não era possível saber se essas diferenças seriam suficientes para separação automática. Isso motivou os testes quantitativos a seguir.

#### Resumo dos testes quantitativos

**Histograma de cor (HSV):** o canal de matiz (H) mostrou distribuição visivelmente diferente para `Tomato_Yellow_Leaf_Curl_Virus` (concentrada em tons mais amarelados) em relação às demais classes, mas `healthy` e `Septoria_leaf_spot` se sobrepuseram bastante entre si. Ou seja, o matiz sozinho discrimina bem o vira-cabeça-amarelo, mas não separa as outras três. Detalhes, código e o histograma gerado em [`docs/experiment_histograma/`](../docs/experiment_histograma/).

**Segmentação folha/fundo (HSV + morfologia):** testada em 1 imagem por classe. Funcionou bem para `healthy`, `Late_blight` e `Septoria_leaf_spot`; falhou parcialmente em `Tomato_Yellow_Leaf_Curl_Virus`, cuja máscara ficou mais "quadrada" e cortou parte da folha — provavelmente porque o amarelecimento característico dessa doença cai fora da faixa de matiz configurada como "folha". Isso é um contraponto interessante à hipótese da Seção 8.1 (que apostava nessa classe como a mais fácil de separar): o mesmo sintoma que a distingue visualmente também parece atrapalhar a segmentação. Análise completa, imagens e próximos passos em [`docs/experiment_segmentacao/`](../docs/experiment_segmentacao/).

#### Conclusão da investigação inicial

Os testes da M1 indicaram diferenças visuais entre as classes, mas nenhuma
característica isolada demonstrou separar todas as quatro. Na M2, características
de cor e GLCM foram extraídas para 48 imagens, mas sua capacidade discriminativa
ainda não foi avaliada por classificador. O experimento de segmentação mede
concordância com um proxy automático, não com máscaras de verdade-terreno; a
validação manual e o teste de classificação ficam para a M3.




## 9. Limitações e riscos conhecidos

- As imagens do PlantVillage são capturadas em fundo controlado; um sistema em campo real enfrentaria fundo variável, múltiplas folhas e iluminação não controlada — fora do escopo desta etapa, mas relevante para contextualizar o que a M3 poderá (ou não) alcançar.
- Restringir a 4 classes simplifica o problema, mas significa que o sistema não cobre as demais 6 doenças de tomate presentes no PlantVillage nem outras culturas — trade-off consciente entre escopo tratável e generalidade.
- Classes com lesões visualmente parecidas (requeima e septoriose, por exemplo) podem ser confundidas por características simples de cor/textura — risco identificado a partir da leitura da literatura sobre os sintomas, ainda não confirmado empiricamente neste projeto.

---

## 10. Uso de Inteligência Artificial generativa

Ver [`../AI_USAGE.md`](../AI_USAGE.md) para o registro completo, conforme exigido na Seção 16 do enunciado.

---

## 11. Referências

[1] HUGHES, D. P.; SALATHÉ, M. *An open access repository of images on plant health to enable the development of mobile disease diagnostics.* arXiv:1511.08060, 2015.

[2] MOHANTY, S. P.; HUGHES, D. P.; SALATHÉ, M. *Using Deep Learning for Image-Based Plant Disease Detection.* Frontiers in Plant Science, v. 7, art. 1419, 2016.

[3] GONZALEZ, R. C.; WOODS, R. E. *Digital Image Processing.* 4. ed. Nova York: Pearson, 2018. — referência geral para as técnicas de PDI mencionadas (segmentação, histogramas, GLCM).

Esta é uma lista **inicial**, ponto de partida para leitura própria do grupo — não uma revisão de literatura já realizada.
---
