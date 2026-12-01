### Experimento inicial da M1: segmentação folha/fundo no PlantVillage

> Registro exploratório da M1, baseado em uma imagem por classe. As avaliações
> posteriores e o estado final estão em [`../relatorio_final.md`](../relatorio_final.md).

O código de segmentação foi testado em uma imagem de cada uma das quatro classes
(`healthy`, `Late_blight`, `Septoria_leaf_spot` e `Tomato_Yellow_Leaf_Curl_Virus`),
usando limiarização em HSV seguida de operações morfológicas para separar a folha
do fundo.

**Método:** a imagem foi convertida para HSV e uma faixa de matiz, saturação e
valor foi usada para marcar a folha. Abertura e fechamento morfológico reduziram
ruído; em seguida, foi mantida a maior componente conectada.

**Resultado:**

| Classe | Segmentação funcionou? |
|---|---|
| `healthy` | Boa correspondência visual entre a máscara e a folha |
| `Late_blight` | Contorno preservado, inclusive nas bordas necrosadas |
| `Septoria_leaf_spot` | As manchas escuras foram preservadas na região segmentada |
| `Tomato_Yellow_Leaf_Curl_Virus` | Parcial; a máscara apresentou contorno aproximadamente quadrado e recortou parte da folha |

**Interpretação inicial:** o método teve bom resultado visual em três classes e
falhou parcialmente em `Tomato_Yellow_Leaf_Curl_Virus`. Uma hipótese é que os tons
amarelados dessa classe estejam fora da faixa de matiz configurada como folha,
fazendo parte da folha ser classificada como fundo.

**Limitação e encaminhamento registrados na M1:** uma imagem por classe não
permite concluir se a falha se repete. O teste serviu como evidência preliminar
para avaliar limiares de cor e alternativas de segmentação nas etapas seguintes;
os resultados posteriores estão no relatório final.
