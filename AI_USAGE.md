Uso de Inteligência Artificial Generativa

Registro de uso na M1

Item	Descrição
Ferramenta utilizada	Claude (Anthropic), via interface de chat
Data	31/08/2026
Finalidade	Apoio durante a organização inicial do projeto e da documentação da M1.
Materiais que receberam apoio	README.md, docs/proposta.md, images/README.md, requirements.txt, pyproject.toml, .gitignore e este arquivo.

Durante a M1, a ferramenta foi utilizada principalmente como apoio para organizar a estrutura do repositório, revisar e desenvolver uma primeira versão da documentação e esclarecer informações sobre o dataset PlantVillage.

Também foram solicitadas sugestões de referências bibliográficas e auxílio na organização da proposta técnica, incluindo a descrição do problema, objetivos, pipeline preliminar e estrutura do projeto.

O grupo revisou o material produzido e fez as alterações necessárias antes de utilizá-lo no projeto. As decisões finais e o conteúdo entregue são de responsabilidade dos integrantes.

Nesta etapa, a ferramenta não teve acesso às imagens do dataset e não foi utilizada para executar os experimentos da M1.

⸻

Registro de uso na M2

Item	Descrição
Ferramenta utilizada	Assistente de IA integrado ao Copilot SDK no VS Code
Data	27/10/2026
Finalidade	Apoio ao desenvolvimento e revisão do pipeline da M2, incluindo segmentação, morfologia, descritores, avaliação preliminar, testes e documentação.
Materiais que receberam apoio	src/tomato_pdi/, tests/test_pipeline.py, README.md, docs/proposta.md, docs/relatorio_m2.md, docs/revisao_m1_plano_m2.md, images/README.md, pyproject.toml, requirements.txt e este arquivo.

Na M2, a ferramenta foi utilizada como apoio durante o desenvolvimento do código e da documentação. Entre as atividades realizadas com auxílio da ferramenta estão:

* sugestões e revisão de implementações de segmentação;
* apoio na implementação e comparação de operações morfológicas;
* apoio na organização dos descritores de cor, região e textura;
* revisão dos testes e da estrutura do projeto;
* auxílio na organização dos experimentos;
* revisão e organização do relatório e do README;
* análise de resultados gerados durante a execução do projeto.

O pipeline foi executado localmente em 48 imagens do dataset, gerando os arquivos de resultados utilizados no relatório, incluindo CSVs, JSON e figuras.

A ferramenta também foi utilizada para auxiliar na análise visual de exemplos produzidos pelo pipeline. Entretanto, as máscaras de referência utilizadas na avaliação preliminar não foram produzidas manualmente pela ferramenta.

A ferramenta não foi responsável pela gravação do vídeo e não definiu as contribuições individuais dos integrantes.

⸻

Responsabilidade dos integrantes

A utilização de inteligência artificial ocorreu como ferramenta de apoio ao desenvolvimento, e não substitui a responsabilidade dos integrantes pelo projeto.

Os integrantes são responsáveis por revisar o código, conferir os resultados, validar as informações apresentadas na documentação e compreender as decisões técnicas utilizadas no trabalho.

Os resultados apresentados no relatório devem corresponder às execuções realizadas no projeto. Informações que dependem de confirmação dos integrantes, como fonte e licença do dataset, contribuições individuais e conteúdo do vídeo, devem ser conferidas pela equipe antes da entrega.

Observação sobre o uso de IA

A ferramenta de IA foi utilizada em diferentes etapas do desenvolvimento para auxiliar na programação, documentação, revisão e análise. O código e os textos gerados ou sugeridos pela ferramenta foram incorporados ao projeto somente após revisão pelos integrantes.

A equipe permanece responsável pelo conteúdo final entregue e deve ser capaz de explicar e justificar as decisões técnicas apresentadas no projeto.

⸻

Registro de uso na M3

Item	Descrição
Ferramenta utilizada	Claude (Anthropic), via interface de chat (claude.ai), no desenvolvimento M3 anterior; Copilot SDK no VS Code, nas ferramentas e experimentos de 29–30/11/2026
Data	29/11–30/11/2026
Link da conversa	Não gerado: a sessão atual fornece apenas um link interno, não um link público de compartilhamento.
Finalidade	Implementar e executar a etapa M3: auditoria, extração de atributos, comparações controladas de segmentação e pré-processamento, teste de viés de fundo, robustez, testes e documentação; criar as ferramentas de anotação manual e avaliação Dice/IoU.
Materiais criados ou modificados	src/tomato_pdi/audit.py, features.py, classify.py, __main__.py; annotate.py; generate_grabcut_masks.py; evaluate_masks.py; tests/test_m3.py; tests/test_manual_masks.py; README.md; docs/relatorio_final.md; images/README.md; requirements.txt; pyproject.toml; este arquivo; arquivos de resultados em results/m3/; annotations/grabcut_reference/.
Como foi verificado	26 testes passam (`PYTHONPATH=src ./.venv/bin/python -m pytest`). As quatro variantes de atributos foram geradas para as 10.628 imagens. `background-check` e `evaluate` foram executados separadamente; `evaluate` gerou a ablação pareada de pré-processamento e os CSVs de robustez; `segmentation-check` gerou a comparação HSV × GrabCut com SVM fixo. O `run-all` iniciado foi interrompido após a extração para evitar a segunda execução de GrabCut por imagem; a verificação de fundo foi otimizada para reutilizar os atributos e executada em seguida. Uma imagem com falha GrabCut foi excluída de todas as comparações de fundo e da comparação de classificação HSV × GrabCut. Foram geradas 40 máscaras automáticas GrabCut para uma avaliação exploratória de HSV contra GrabCut; elas não são anotações humanas. Testes usam imagens sintéticas.

A equipe ainda deve revisar e compreender os resultados e confirmar as contribuições individuais declaradas na documentação da M2. Não foi criado link público de compartilhamento desta conversa; o link interno da sessão não é um link público de entrega. Máscaras humanas não foram desenhadas; os números gerados são apenas concordância entre algoritmos. A ferramenta não gravou o vídeo nem definiu as contribuições individuais.
