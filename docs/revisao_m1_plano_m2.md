# Revisão da M1 e plano de ação para a M2

> Registro histórico datado de 27/10/2026. Menções a itens pendentes, adiados
> ou planejados descrevem a situação documentada na revisão da M1/M2, não o estado
> final do projeto. Consulte [`relatorio_final.md`](relatorio_final.md).

## 4. Parte A — Identificação da equipe e dos materiais conferidos

| Item | Informação |
|---|---|
| Identificação do grupo | Grupo 14 |
| Integrantes | João Vitor Schwambach Brasil e Luiz Gustavo Machado Muller |
| Repositório avaliado | https://github.com/JoaoVBrasil/classificacao-tomate-doencas |
| Commit, versão ou estado da entrega M1 | `15548c0381172fd567c91be3e2ff6f74a307b588` |
| Documento de feedback consultado | Devolutiva da M1 — Grupo 14 |
| Data desta revisão do documento | 27/10/2026 |
| Nota informada na devolutiva | Conferência adiada |
| Nota registrada no diário | Não conferida na revisão de 27/10/2026 |

O commit `15548c0381172fd567c91be3e2ff6f74a307b588` foi usado como referência
do estado do repositório considerado na avaliação.

## 5. Parte B — Resposta ao feedback

A devolutiva foi organizada por observação na tabela histórica abaixo.

| Nº | Síntese da observação recebida | Classificação do grupo | Evidência ou justificativa | Ação decorrente |
|---:|---|---|---|---|
| 1 | O subconjunto do dataset foi removido do repositório, dificultando a reprodução dos experimentos. | Concordamos | Um clone limpo precisa obter os dados separadamente; instruções de fonte e preparação local constam em [`images/README.md`](../images/README.md). A M2 também orienta não versionar dataset de terceiros. | Situação registrada na M2: os arquivos de dados foram removidos do índice na entrega; commits públicos anteriores não foram reescritos. |
| 2 | Os scripts apresentavam inconsistência nos caminhos dos arquivos e diretórios de saída. | Concordamos | O pipeline M2 aceita diretórios por argumentos e grava resultados em `results/m2/`; comando registrado no README. | Unificar entrada e saída no comando reproduzível da M2. |
| 3 | A segmentação deve ser avaliada em uma amostra maior e deve existir uma forma de medir sua qualidade. | Concordamos | Foram processadas 48 imagens (12 por classe), com comparação de Dice/IoU contra um proxy automático de fundo. | A avaliação foi ampliada e documentada como preliminar; a referência automática não substitui máscaras anotadas. |
| 4 | É necessário extrair características de textura e verificar sua capacidade de separar requeima e septoriose. | Concordamos parcialmente | Foram extraídos contraste, homogeneidade e energia GLCM em `results/m2/descritores.csv`; não houve treinamento de classificador nem teste da separação entre as classes. | A extração foi implementada na M2; a avaliação de poder discriminativo e classificação fica para a M3. |
| 5 | A divisão dos dados deve evitar que imagens originais e suas variantes aumentadas fiquem simultaneamente nos conjuntos de treino e teste. | Concordamos | Na M2 não havia treinamento nem divisão treino/teste; a origem/duplicidade ainda não havia sido auditada. | O plano registrado para a M3 previa auditoria por imagem de origem antes de criar a divisão. |
| 6 | Os resultados obtidos com o PlantVillage não representam diretamente fotografias de campo. | Concordamos | A limitação foi mantida na proposta e no relatório; a amostra inspecionada também apresenta variação de fundo e folhas sobrepostas. | Não generalizar resultados a campo; registrar essa restrição nas conclusões. |

### 5.1 Síntese da posição do grupo

Na situação registrada em 27/10/2026, o grupo mantinha o escopo de quatro classes e
uma implementação parcial. O código processava 48 imagens, comparava duas
configurações de morfologia e exportava descritores de cor, geometria e GLCM. As
métricas usavam proxy automático e eram preliminares. O conjunto havia sido
retirado do índice Git sem reescrever o histórico anterior. A origem/licença exata
do arquivo local não tinha confirmação independente registrada. A nota no diário
e os cálculos oficiais não foram conferidos nessa revisão; a divisão de
contribuições foi registrada como declaração da equipe, não como confirmação
individual.

## 6. Parte C — Conferência das pontuações

| Critério | Peso ou valor máximo | Nível atribuído | Pontuação registrada | Pontuação recalculada pelo grupo | Diferença |
|---|---:|---|---:|---:|---:|
| 1. Problema | 15,00 | Excelente | 15,00 | Adiada | Adiada |
| 2. Imagens e dados | 10,00 | Excelente | 10,00 | Adiada | Adiada |
| 3. Objetivos e sucesso | 10,00 | Excelente | 10,00 | Adiada | Adiada |
| 4. Pipeline | 15,00 | Excelente | 15,00 | Adiada | Adiada |
| 5. Viabilidade | 15,00 | Excelente | 15,00 | Adiada | Adiada |
| 6. Repositório | 10,00 | Adequado | 7,50 | Adiada | Adiada |
| 7. Markdown | 10,00 | Excelente | 10,00 | Adiada | Adiada |
| 8. Vídeo | 10,00 | Pendente | 10,00 | Adiada | Adiada |
| 9. Histórico | 5,00 | Adequado | 5,00 | Adiada | Adiada |
| **Total** | **100,00** | | **Conferência adiada** | **Conferência adiada** | **Conferência adiada** |

> Registro da revisão de 27/10/2026: a transcrição e a conferência aritmética
> das pontuações não foram realizadas; não há cálculo de divergência neste documento.

### 6.1 Resultado da conferência aritmética

**Situação em 27/10/2026:** a soma da ficha e qualquer possível divergência não
foram analisadas nesta revisão.

## 7. Parte D — Conferência da nota registrada no diário

| Verificação | Valor |
|---|---:|
| Nota recalculada a partir da ficha | Conferência adiada |
| Nota apresentada na devolutiva | Conferência adiada |
| Nota registrada no diário | Conferência adiada |
| Diferença identificada | Não verificada na revisão de 27/10/2026. |

**Situação em 27/10/2026:** a ficha original e o diário não foram consultados;
nenhum cálculo ou conclusão sobre divergência foi registrado nesta revisão.

## 8. Parte E — Diagnóstico da situação atual

| Componente | Situação atual | Evidência existente | Lacuna identificada |
|---|---|---|---|
| Definição e delimitação do problema | Adequado | Cultura, quatro classes e cenário de aplicação registrados na proposta. | Na revisão M2, não havia registro de confirmação individual do escopo; a inspeção encontrou variação de fundo e folhas sobrepostas. |
| Objetivo e saída esperada | Adequado | Entrada, saída e critérios previstos registrados na proposta revisada. | Na situação M2, o classificador final era plano para a etapa seguinte. |
| Conjunto inicial de imagens | Adequado | PlantVillage caracterizado e subconjunto escolhido (critério 2, Excelente); o metadado público consultado declara CC0. | A origem/licença do arquivo local específico não tinha confirmação independente registrada; PlantVillage não representa diretamente fotos de campo. |
| Pipeline proposto | Adequado | Etapas e alternativas justificadas; na M2 havia código para segmentação, morfologia e descritores de cor/textura. | Na situação M2, ainda não havia classificador nem avaliação do poder discriminativo dos descritores. |
| Evidência de viabilidade | Parcial | Experimento em 48 imagens, com Dice/IoU contra proxy, CSVs e figuras. | Proxy automático não é referência anotada; validação continua preliminar. |
| Fundamentação e referências | Adequado | Proposta e referências listadas; uso de IA atualizado em `AI_USAGE.md`. | Na revisão M2, a verificação independente da fonte/licença do conjunto local não estava registrada. |
| Organização do repositório | Atualizada para M2 | README, dependências e instruções de obtenção; o dataset estava fora do índice Git e ignorado. | Situação registrada na M2: commits públicos anteriores não foram reescritos. |
| Relatório técnico | Parcial da M2 | [`docs/relatorio_m2.md`](relatorio_m2.md) documenta amostra, protocolo, comparação, limitações e plano M3. | Classificador e validação por máscaras manuais não foram implementados nesta etapa. |
| Página parcial do projeto | Atualizada | README apresentava objetivo, execução, saídas, estado e links. | Situação em 27/10/2026: o link do vídeo M2 e o identificador do commit/tag não estavam registrados. |
| Registro de decisões e limitações | Adequado | Limitação do PlantVillage frente a fotografias de campo e proxy automático estão explicitados. | Plano registrado na M2: verificar a fonte/licença do arquivo local e auditar duplicatas na etapa seguinte. |

### 8.1 Interpretação do escopo de implementação da M2

O enunciado permite explicitamente que a inferência final ou um classificador
completo permaneçam para a M3, se houver fluxo parcial executável e plano
concreto. Também não determina que toda avaliação de segmentação use máscaras
manuais: admite referência manual, rótulos, contagens ou outro procedimento
adequado. Nesta entrega, Dice/IoU são calculados contra um proxy automático e a
avaliação é declarada preliminar; essa limitação e a validação planejada estão em
[`docs/relatorio_m2.md`](relatorio_m2.md). Assim, classificador e máscaras manuais
não são requisitos obrigatórios já cumpridos na M2, embora a qualidade da saída
precise de evidência quantitativa e a limitação seja transparente.

## 9. Parte F — Plano de ação para a M2

As tarefas e os responsáveis nas tabelas desta seção são o plano documentado em
27/10/2026; não constituem, por si só, evidência de execução ou confirmação
individual.

### 9.1 Ajustes herdados da M1

| Prioridade | Problema identificado na M1 | Ação de correção | Responsável | Prazo | Evidência de conclusão |
|---|---|---|---|---|---|
| Essencial | Subconjunto do dataset removido do repositório, impedindo reprodução dos experimentos. | Não versionar o dataset; documentar fonte e preparação local. | Equipe | Atualizado em 27/10/2026 | Imagens fora do índice Git; instruções em `images/README.md`; histórico antigo não reescrito. |
| Essencial | Script de segmentação salvava resultados em diretório diferente do apresentado. | Unificar caminhos via argumentos de entrada e saída. | João Vitor Schwambach Brasil (pipeline); Luiz Gustavo Machado Muller (documentação/revisão) | Concluído na M2 | Execução reproduzível gera artefatos em `results/m2/`. |
| Importante | Segmentação avaliada em amostra pequena, sem forma de medir qualidade. | Avaliar 48 imagens e calcular Dice/IoU contra proxy, declarando a avaliação preliminar. | João Vitor Schwambach Brasil (pipeline/experimento); Luiz Gustavo Machado Muller (documentação/revisão) | Concluído parcialmente na M2 | CSV por imagem, resumo, figuras e ressalvas em `docs/relatorio_m2.md`; na situação M2, a anotação manual não foi produzida e constava apenas como plano para M3. |
| Recomendável | Divisão de dados não considerava a origem das imagens (original x variante aumentada). | Auditar duplicatas/origem e só então definir partições para classificação. | Equipe | M3 | Inventário de imagens e divisão sem vazamento, a produzir. |

### 9.2 Novos desenvolvimentos da M2

| Entrega ou resultado da M2 | Tarefa concreta | Responsável principal | Colaboradores | Prazo | Evidência esperada | Dependências ou riscos |
|---|---|---|---|---|---|---|
| Implementação inicial executável | Pipeline de leitura, segmentação, morfologia e descritores | João Vitor Schwambach Brasil | Luiz Gustavo Machado Muller (revisão) | M2 | Código em `src/tomato_pdi/`, testes e execução reproduzível | Depende da obtenção local do conjunto, não incluído no Git. |
| Segmentação | Avaliar 12 imagens por classe com indicador preliminar | João Vitor Schwambach Brasil | Luiz Gustavo Machado Muller | M2, parcialmente concluído | CSV, máscaras de exemplo e parâmetros documentados | Proxy automático não é referência manual; validar na M3. |
| Morfologia matemática | Comparar limiar HSV antes/depois de abertura 3×3 + fechamento 5×5 | João Vitor Schwambach Brasil | Luiz Gustavo Machado Muller | M2 | Dice/IoU e figura comparativa | Resultado é relativo ao proxy; melhora não comprova qualidade real. |
| Extração de características | Extrair cor, geometria e GLCM; testar separação das classes na M3 | João Vitor Schwambach Brasil (extração) | Luiz Gustavo Machado Muller (revisão/documentação) | Extração M2; discriminação M3 | `results/m2/descritores.csv`; classificador ainda não executado | Variância de segmentação e amostra pequena podem afetar descritores. |
| Experimentos com parâmetros | Comparar duas configurações morfológicas nas mesmas 48 imagens | João Vitor Schwambach Brasil | Luiz Gustavo Machado Muller | M2 | CSV, JSON, figura e análise no relatório | Métricas provisórias contra proxy. |
| Testes e casos difíceis | Testar utilitários e registrar menor/maior concordância | João Vitor Schwambach Brasil (testes/pipeline) | Luiz Gustavo Machado Muller (revisão) | M2 | Quatro testes unitários; exemplos no relatório | Caso mínimo evidencia inadequação do proxy em fundo heterogêneo. |
| Relatório técnico parcial | Consolidar método, resultados, limitações e plano M3 | Luiz Gustavo Machado Muller | João Vitor Schwambach Brasil (revisão técnica) | M2 | `docs/relatorio_m2.md` | Revisão final e confirmação das fontes pela equipe. |
| Página parcial | Atualizar estado, instruções, resultados e pendências | Luiz Gustavo Machado Muller | João Vitor Schwambach Brasil (revisão técnica) | M2 | README atualizado | Situação em 27/10/2026: link do vídeo M2 e commit/tag ainda não estavam registrados. |
| Organização e reprodutibilidade | Documentar ambiente, comandos e obtenção de dados sem versionar o dataset | Luiz Gustavo Machado Muller | João Vitor Schwambach Brasil | M2 | README, `pyproject.toml`, `images/README.md`; dataset ignorado | Situação em 27/10/2026: o documento não registrava obtenção individual da mesma versão dos dados. |

### 9.3 Protocolo experimental mínimo

| Elemento | Definição do grupo |
|---|---|
| Pergunta do experimento | Abertura 3×3 e fechamento 5×5 melhoram a concordância da máscara HSV com o proxy de fundo? |
| Imagens ou amostra utilizadas | 12 imagens por classe, 48 no total, escolhidas por ordenação numérica dos nomes. |
| Método principal | Limiar HSV (H 20–100, S ≥ 35, V ≥ 25), maior componente conectado e proxy Lab estimado pelos quatro cantos. |
| Configurações ou parâmetros comparados | Mesmo limiar e mesmas imagens; sem morfologia versus abertura elíptica 3×3 + fechamento elíptico 5×5. |
| Resultado esperado | Verificar se morfologia altera a concordância; não pressupor melhora. |
| Métrica ou critério de comparação | Dice e IoU por imagem e média, explicitamente contra proxy automático (avaliação preliminar). |
| Forma de registrar os resultados | `results/m2/segmentacao_metricas.csv`, `resumo.json`, duas figuras e análise em `docs/relatorio_m2.md`. |
| Limitações já previstas | Desempenho no PlantVillage não representa diretamente fotografias de campo. |

### 9.4 Distribuição das responsabilidades

| Integrante | Responsabilidades principais | Artefatos ou partes sob sua responsabilidade | Como o trabalho será validado pelo grupo |
|---|---|---|---|
| João Vitor Schwambach Brasil | Proposta e feedback M1; implementação e execução do pipeline M2 | `src/tomato_pdi/`, experimento e evidências técnicas | Revisão conjunta do código, reprodução do comando e explicação das decisões |
| Luiz Gustavo Machado Muller | Proposta e feedback M1; relatório/README, organização e revisão/validação | `README.md`, `docs/relatorio_m2.md`, `images/README.md` e documentação M2 | Conferência dos resultados gerados, comandos, fontes e consistência documental |
| Trabalho conjunto | Revisão do escopo, validação do material e preparação da apresentação | Revisão M1/M2; vídeo M2 (a gravar) | Participação identificável e validação final por ambos |

### 9.5 Evidências da implementação parcial executada

| Entrega M2 | Evidência verificada neste checkout | Situação / ação necessária |
|---|---|---|
| Código executável | `src/tomato_pdi/`; comando `python -m tomato_pdi --samples-per-class 12` | Executado em 48 imagens. |
| Comparação controlada | `results/m2/segmentacao_metricas.csv`; sem morfologia versus abertura 3×3 + fechamento 5×5 | Dice médio 0,8723 → 0,8786; IoU médio 0,7930 → 0,8030, comparados ao proxy automático. |
| Descritores | `results/m2/descritores.csv` | Área, perímetro, circularidade, médias HSV/Lab e GLCM; separação por classificador não avaliada. |
| Relatório e organização | [`docs/relatorio_m2.md`](relatorio_m2.md), README e dependências em `pyproject.toml` | Na revisão M2, não havia registro de validação do conteúdo por cada integrante nem de instalação do extra por todas as pessoas. |
| Referência e dados | [`images/README.md`](../images/README.md) | Situação M2: dataset fora do índice Git, cópia local mantida segundo o registro da época e instruções documentadas; fonte/licença do arquivo local sem confirmação independente registrada. |
| Contribuições, vídeo e versão de entrega | Contribuições e responsáveis preenchidos como divisão informada no documento | Situação M2: o vídeo M2 não havia sido gravado e a revisão não registrava tag de entrega. |

## 10. Parte G — Compromisso da equipe

> Registro da revisão em 27/10/2026: este documento apresentou a devolutiva da M1,
> o plano de ação e as evidências então disponíveis. A nota e os cálculos não foram
> conferidos, e não há neste registro confirmação individual de compreensão ou
> aprovação do plano pelos dois integrantes.

Integrantes: João Vitor Schwambach Brasil e Luiz Gustavo Machado Muller.

Data desta revisão: 27/10/2026. A conferência da nota foi adiada; não há registro
de validação individual do compromisso pelos dois integrantes.

## 11. Checklist antes da entrega

- [x] identificou a equipe e a entrega avaliada;
- [x] respondeu às observações relevantes do feedback com evidências disponíveis;
- [x] diferenciou concordância e concordância parcial;
- Nota histórica (M2, 27/10/2026): nota e cálculos não conferidos na M2.
- [x] separou correções da M1 e novos desenvolvimentos da M2;
- [x] definiu tarefas, responsáveis e evidências de conclusão; prazos acadêmicos exatos não foram informados;
- [x] incluiu segmentação, morfologia, características e experimento no plano M2;
- [x] definiu protocolo experimental mínimo e registrou suas limitações;
- [x] registrou dependências, riscos e limitações;
- Nota histórica (M2, 27/10/2026): não conferido na M2 — o documento não registra
  confirmação de leitura, compreensão ou aprovação do plano por ambos os integrantes.