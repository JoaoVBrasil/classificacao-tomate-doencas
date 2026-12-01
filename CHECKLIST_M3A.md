# Checklist final M3-A — seção 9

| Item oficial | Estado | Evidência |
|---|---|---|
| O escopo final e as alterações desde M1/M2 estão explícitos. | Atendido | `docs/relatorio_final.md` §§ 1 e 10; `README.md`, tabela de etapas. |
| O fluxo recebe a entrada prevista e gera uma saída verificável. | Atendido | `src/tomato_pdi/__main__.py`; `README.md`, comandos `predict` e `run-all`; execução de `predict` registrada em `AI_USAGE.md`. |
| Código, dados ou instruções de obtenção, dependências e modelos estão disponíveis. | Atendido | Código em `src/`; dados e instruções em `images/README.md`; dependências em `pyproject.toml`; modelos em `results/m3/modelo_final.joblib` e `results/m3/somente_folha/modelo_final.joblib`. |
| As instruções permitem executar um exemplo e reproduzir a avaliação. | Atendido | `README.md`; `docs/relatorio_final.md` § 12; execução de `predict` e `evaluate` registrada em `AI_USAGE.md`. |
| O protocolo diferencia ajuste e avaliação, ou assume claramente seu caráter exploratório. | Atendido | `docs/relatorio_final.md` § 3 descreve desenvolvimento, validação cruzada e teste; § 8 registra limitações e caráter exploratório das comparações de segmentação. |
| Há baseline e comparação controlada ou ablação, sem exigência de superar o baseline. | Atendido | `docs/relatorio_final.md` § 6; `results/m3/ablacao_atributos.csv`, `ablacao_segmentacao.csv` e `somente_folha/ablacao_preprocessamento.csv`. |
| As métricas têm referência e procedimento de cálculo identificados. | Atendido | `docs/relatorio_final.md` §§ 3, 6 e 8 identificam rótulos, métricas e referências automáticas; `src/tomato_pdi/classify.py` e `pipeline.py`. |
| Resultados, limitações e conclusões são coerentes com as evidências. | Atendido | `docs/relatorio_final.md` §§ 7 e 8; tabelas e artefatos correspondentes em `results/m3/`. |
| Relatório, README, fontes, contribuições e declaração de IA estão atualizados. | Parcial | `docs/relatorio_final.md` § 11 registra a divisão declarada pela dupla; `README.md`, `AI_USAGE.md` e fontes estão disponíveis. O Git não permite atribuir individualmente as atividades de Luiz ou as tarefas conjuntas; ver `PENDENCIAS_HUMANAS.md`. |
| A versão final está identificada e os links estão acessíveis. | Parcial | Tag e hash em `README.md` e no cabeçalho de `docs/relatorio_final.md`; links relativos verificados. Requisições sem autenticação tiveram respostas variadas; a abertura em navegador anônimo requer confirmação humana, conforme `PENDENCIAS_HUMANAS.md`. |
