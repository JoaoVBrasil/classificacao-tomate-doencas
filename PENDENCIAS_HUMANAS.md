# Informações sem comprovação documental

Este documento lista informações que não estão comprovadas pelos registros do
projeto e pelo histórico Git.

- **Evidência Git das contribuições:** a tabela de atividades em
  `docs/relatorio_final.md` § 11 registra a divisão declarada pela dupla. No
  histórico até `dcc6e745`, os commits estão concentrados em João Brasil e
  `git log --all --author="Luiz"` não retorna commits. O Git não permite verificar
  individualmente as responsabilidades atribuídas a Luiz nem as atividades
  conjuntas sem commits identificados.
- **Proveniência do arquivo local de dados:** `images/tomato_subset/` está
  disponível no ambiente local; `images/images.zip` não está presente. A versão
  `without_augmentation` e a origem/licença do arquivo específico foram
  informadas pela equipe, mas não têm confirmação independente registrada.
- **Acessibilidade dos links sem autenticação:** os links relativos dos documentos
  foram verificados. Requisições HTTP sem autenticação retornaram 200 para
  GitHub, YouTube, Mendeley, arXiv, Frontiers, JMLR e alguns DOIs; IEEE retornou
  202, a página da ACM retornou 403 e Open Library redirecionou para uma etapa de
  verificação humana. Esses resultados não confirmam a abertura em navegador
  anônimo; essa conferência permanece humana.
- **Link de M3-B:** vídeo, slides e demonstração foram informados como entregues
  separadamente, mas o endereço público não está registrado no projeto.

Máscaras desenhadas manualmente e métricas contra verdade-terreno humana estão
fora do escopo desta entrega por decisão da equipe; não são pendências desta
versão. As máscaras GrabCut permanecem identificadas como referência automática
de comparação exploratória.
