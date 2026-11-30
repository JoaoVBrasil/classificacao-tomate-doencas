# Checklist de verificação M3-A

> **Limite:** a instrução/rubrica original e sua seção 9 não foram anexadas nem
> localizadas neste repositório. Esta lista confere os itens explícitos da
> solicitação recebida; não substitui nem inventa a checklist oficial.

| Item solicitado nesta revisão | Estado | Evidência |
|---|---|---|
| Executar `python -m pytest` e registrar a contagem real | Atendido: 26 testes passaram | `README.md`, `docs/relatorio_final.md`; saída do pytest desta revisão |
| Corrigir e testar comandos de reprodução, inclusive `predict` e avaliação | Parcial: M2 processou 48 imagens; `predict` executado; `evaluate` passou usando cópia temporária; sintaxe de `run-all` conferida; o comando completo `run-all` não foi executado | `images/README.md`, seção 12 de `docs/relatorio_final.md`, `AI_USAGE.md` |
| Reescrever avisos sobre contribuição/revisão como fatos | Atendido; histórico M1/M2 contextualizado e sem aprovações presumidas | `AI_USAGE.md`, `docs/relatorio_m2.md`, `docs/revisao_m1_plano_m2.md` |
| Registrar contribuições a partir do histórico Git | Atendido com limites: commits sob João; nenhum commit encontrado sob Luiz | Seção 11 de `docs/relatorio_final.md`; `PENDENCIAS_HUMANAS.md` |
| Conferir se o dataset está rastreado | Atendido: somente `images/README.md` consta em `git ls-files images/` | `images/README.md`; índice Git do checkout |
| Corrigir o escopo de máscaras manuais e diferenciar o proxy GrabCut | Atendido; máscaras humanas fora do escopo, Dice/IoU contra humanos não reportados | `README.md`, seções 1, 8, 9 e 10 de `docs/relatorio_final.md` |
| Conferir todos os links relativos de Markdown e as imagens do relatório | Atendido: 12 arquivos Markdown e 54 links relativos verificados, sem alvos ausentes | Links e imagens relativos de `README.md`, relatório e demais Markdown |
| Comparar a seção 9 da rubrica oficial item a item | Pendente: instrução/rubrica não fornecida | `PENDENCIAS_HUMANAS.md` |
| Criar tag `m3-final`, registrar o hash e publicar commits/tags | Pendente até a publicação final | README e cabeçalho do relatório serão atualizados após a criação da tag |
| Não alterar `results/` | Atendido até esta checagem | `git diff --exit-code HEAD -- results/` |
