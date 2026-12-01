# Imagens e dados — PlantVillage (subconjunto de tomate)

> A equipe informa que o ZIP local foi reduzido ao subconjunto de tomate do
> PlantVillage. O registro Mendeley citado descreve a coleção completa, maior, e
> declara CC0. A equipe identifica a seleção local como `without_augmentation`;
> os detalhes dessa seleção são uma informação de proveniência da equipe. A amostra M2
> contém fundos visivelmente variados e algumas imagens com folhas sobrepostas;
> não se deve presumir que toda imagem tenha fundo homogêneo e uma folha isolada.

## Origem

O dataset utilizado é o **PlantVillage**, publicado originalmente por Hughes & Salathé (2015) [1] e posteriormente usado por Mohanty, Hughes & Salathé (2016) [2] em um trabalho de classificação de doenças de plantas com redes neurais convolucionais. É um dos datasets mais citados na literatura de PDI/visão computacional aplicada à agricultura — o que é, em si, um indício indireto de viabilidade (ver `../docs/proposta.md`, Seção 8.1).

O projeto identifica a cópia local como um subconjunto de PlantVillage. O registro
Mendeley citado pela equipe é:

- Mendeley Data, DOI `10.17632/tywbtsjrjv.1`:
  <https://data.mendeley.com/datasets/tywbtsjrjv/1>

Os metadados públicos identificam a publicação de 2019 como *Data for:
Identification of Plant Leaf Diseases Using a 9-layer Deep Convolutional Neural
Network*. A descrição informa 61.486 imagens, 39 classes e seis técnicas de
aumento de dados para a coleção completa. A equipe confirma que reduziu o ZIP aos
dados de tomate usados no projeto: o arquivo local tem 18.160 imagens nas 10
classes de tomate, e a M3 seleciona quatro classes (10.628 imagens). A versão
`without_augmentation` é a seleção informada pela equipe; o metadado público
descreve o conjunto completo, não esse recorte específico.

## Como obter e preparar a cópia local

1. Acesse a página de dados indicada acima e confira a versão, os termos e a licença
   aplicáveis ao arquivo que for baixar.
2. Para reproduzir este projeto, obtenha a versão `without_augmentation` e
   selecione as 10 pastas de tomate; a M3 usa as quatro classes listadas abaixo.
3. Extraia os arquivos localmente para `images/tomato_subset/`, preservando um
   diretório por classe (por exemplo,
   `images/tomato_subset/Tomato___healthy/`).
4. Para reproduzir a execução M2 a partir da raiz do projeto:

   ```bash
   python -m tomato_pdi m2 --dataset-dir images/tomato_subset
   ```

O subcomando `m2` grava os resultados em `results/m2/`. Para executar o pipeline
completo M3:

```bash
python -m tomato_pdi run-all --dataset-dir images/tomato_subset --results-dir results/m3
```

No estado publicado do repositório, somente este README está versionado em
`images/`; `images/tomato_subset/` e `images/images.zip` não estão rastreados.
Ambos são excluídos do Git por `.gitignore`. Uma nova cópia do repositório precisa
obter os dados separadamente. Commits públicos antigos não foram reescritos e
podem conter arquivos do dataset no histórico. A estrutura e os nomes das classes
podem variar conforme a versão.


## Quantidade e características

- **Fontes e versões diferentes:** as referências [1, 2] descrevem a coleção PlantVillage original com aproximadamente **54 mil imagens**, **38 classes** e **14 espécies**. O registro Mendeley de 2019 citado acima descreve outra distribuição, com **61.486 imagens**, **39 classes** e seis técnicas de aumento. Esses números vêm de fontes e versões/distribuições distintas; não são contagens concorrentes do subconjunto local.
- Cópia local filtrada pela equipe: **18.160 imagens** nas 10 pastas de tomate (9 doenças + 1 classe saudável); quatro classes, totalizando 10.628 imagens, são usadas na M3.
- O conjunto é descrito nas referências como imagens de condições controladas; porém, na cópia local inspecionada para M2 há fundos variados e algumas imagens com folhas sobrepostas. A adequação da versão local e a diferença para fotografias de campo são limitações documentadas em `../docs/relatorio_m2.md`.

### Classes escolhidas para este projeto (4 de 10 disponíveis para tomate)

1. `Tomato___healthy`
2. `Tomato___Late_blight`
3. `Tomato___Tomato_Yellow_Leaf_Curl_Virus`
4. `Tomato___Septoria_leaf_spot`

(Nomes de pasta/classe podem variar ligeiramente conforme o espelho escolhido — conferir ao baixar.)

### Contagem observada na cópia local

| Pasta | Imagens |
|---|---:|
| `Tomato___healthy` | 1.591 |
| `Tomato___Late_blight` | 1.909 |
| `Tomato___Septoria_leaf_spot` | 1.771 |
| `Tomato___Tomato_Yellow_Leaf_Curl_Virus` | 5.357 |
| **Total nas quatro classes usadas na M3** | **10.628** |

As contagens foram obtidas por extensão JPG/JPEG/PNG no diretório local e no
arquivo `images/images.zip`; as quatro classes da M3 somam 10.628.
As imagens selecionadas para inspeção M2 têm 256×256 pixels. O experimento utiliza
12 imagens por classe (48 no total), em ordem numérica de nome de arquivo; não é
uma amostra aleatória nem uma partição de treino/teste. O rótulo `without_augmentation` e a seleção das imagens são informações de
proveniência fornecidas pela equipe; as contagens locais confirmam o recorte de
tomate, mas não provam individualmente o histórico de cada imagem.

## Licença e condições de uso

- **Metadados de licença:** o registro Mendeley identificado acima declara Public Domain Dedication (CC0 1.0). A equipe informa que o ZIP local é um recorte desse dataset.
- **Proveniência:** a equipe informa que filtrou a coleção para as imagens de tomate e selecionou a versão `without_augmentation`; a publicação descreve as características da coleção completa.

O `.gitignore` exclui `images/tomato_subset/` para evitar adicionar arquivos de
dados em novos commits. No estado atual do índice Git, somente este README está versionado em `images/`;
nem o diretório `images/tomato_subset/` nem `images/images.zip` estão rastreados.
O histórico público anterior não foi reescrito, então commits antigos ainda podem
conter dados. Essa situação do índice não comprova nem substitui a verificação de
licença para uma cópia local.

## Referências

[1] HUGHES, D. P.; SALATHÉ, M. *An open access repository of images on plant health to enable the development of mobile disease diagnostics.* arXiv:1511.08060, 2015.

[2] MOHANTY, S. P.; HUGHES, D. P.; SALATHÉ, M. *Using Deep Learning for Image-Based Plant Disease Detection.* Frontiers in Plant Science, v. 7, art. 1419, 2016.

## Auditoria dos dados (M3)

Gerada por `python -m tomato_pdi audit` (`results/m3/inventario.csv`, `results/m3/auditoria_duplicatas.json`):

- 10.628 imagens JPG nas 4 classes, todas 256×256 (as pastas das outras 6 classes de tomate não são usadas).
- 14 cópias exatas (MD5) e 1 par quase idêntico (dHash 256 bits invariante a rotação/espelhamento); nenhum par entre classes diferentes.
- Não foram encontradas variantes rotacionadas/espelhadas. Isso não comprova que não haja outros tipos de aumento nem confirma a versão `without_augmentation`.
- Fotos diferentes da mesma folha não são detectáveis por hash; ver limitação no relatório final.
- O fundo das imagens varia por classe e revela o rótulo (F1 macro 0,94 só com a cor dos cantos); ver `docs/relatorio_final.md`, seção 7.3.
- O registro Mendeley declara CC0 e descreve a coleção completa com aumentos; o arquivo local é o subconjunto de tomate filtrado pela equipe, que o identifica como `without_augmentation`.
