# Relatório expositivo da análise dos dados SEAD-PB

## 1. Objetivo e escopo

Este relatório reúne os resultados da análise do banco `sead.duckdb`, em modo somente leitura, e dos artefatos gerados no notebook `analyses/sead_duckdb_analise.ipynb`. O estudo contempla os volumes de dados, a execução financeira, a folha de servidores, a vinculação entre gestores e contratos e a integridade da cadeia administrativa estadual.

A cadeia analisada é:

`Atas → Contratações → Contratos → Notas de Empenho → Liquidações`

Os resultados devem ser interpretados como retratos de cobertura e consistência dos dados disponibilizados. Eles não constituem, por si só, confirmação de irregularidade, fraude ou uso indevido de recursos públicos.

## 2. Base analisada

A consulta ao banco identificou seis tabelas principais e suas respectivas quantidades de registros:

| Conjunto de dados | Quantidade de registros |
|---|---:|
| Atas | 2.500 |
| Contratações | 46.848 |
| Contratos | 7.480 |
| Notas de empenho | 328.248 |
| Liquidações | 381.176 |
| Servidores | 1.488.235 |

As notas de empenho concentram o maior volume após servidores e liquidações. Embora exista uma tabela de atas com apenas 2.500 registros, ela ocupa uma posição inicial na cadeia e pode ter cobertura ou granularidade diferentes das demais etapas.

## 3. Execução financeira de 2025

A consulta agregada das notas de empenho de 2025 apresentou:

- Empenhado: R$ 29,357 bilhões;
- Liquidado: R$ 24,833 bilhões;
- Pago: R$ 24,724 bilhões;
- Quantidade de notas: 328.248.

Os valores indicam que aproximadamente 84,6% do montante empenhado foi liquidado e 84,2% foi pago. Em termos absolutos, a diferença entre o empenhado e o pago foi de cerca de R$ 4,634 bilhões.

Essas diferenças não representam necessariamente recursos sem execução final, pois podem refletir exercícios, valores anulados, fases posteriores do ciclo administrativo, estornos, diferenças temporais ou limitações de vinculação entre registros. Ainda assim, o volume diferencia empenho de pagamento e justifica a análise comparativa por órgão e por processo.

## 4. Concentração entre órgãos

Os maiores montantes empenhados em 2025 foram registrados nos seguintes órgãos:

| Órgão | Notas | Empenhado | Pago |
|---|---:|---:|---:|
| Paraíba Previdência — PBPREV | 5.578 | R$ 5,606 bilhões | R$ 4,314 bilhões |
| Secretaria de Estado da Saúde | 42.378 | R$ 4,822 bilhões | R$ 3,809 bilhões |
| Secretaria de Estado da Educação | 22.851 | R$ 4,018 bilhões | R$ 3,484 bilhões |
| Tribunal de Justiça da Paraíba | 10.865 | R$ 1,948 bilhão | R$ 1,873 bilhão |
| Polícia Militar da Paraíba | 14.201 | R$ 1,279 bilhão | R$ 1,220 bilhão |

A Previdência concentra o maior valor, apesar de possuir menos notas do que os órgãos de Saúde e Educação. Isso sugere que o perfil das despesas da PBPREV inclui valores unitários médios elevados ou obrigações previdenciárias agregadas.

Saúde e Educação, por outro lado, apresentam maior volume operacional: juntas somaram 65.229 notas de empenho e R$ 8,839 bilhões empenhados. Esses dois órgãos aparecem como polos relevantes tanto no orçamento quanto na estrutura de pessoal.

## 5. Perfil da folha de servidores

A análise aprofundada da folha, baseada no conjunto consolidado disponível ao notebook, identificou:

- 1.623.534 linhas mensais no recorte exibido;
- 78.132 CPFs distintos;
- 143.963 matrículas distintas.

A diferença entre matrículas e CPFs é relevante e pode indicar mudanças cadastrais, vínculos simultâneos em registros mensais, matrículas associadas a mais de um CPF ou problemas de qualidade no cadastro. Não se deve presumir automaticamente que o número de matrículas corresponda ao número de pessoas ou ao número de vínculos ativos.

A cobertura mensal foi estável em 2025. Em cada mês foram registrados aproximadamente 133 mil a 136 mil vínculos mensais e cerca de 75 mil a 76 mil CPFs distintos. A folha bruta ficou próxima de R$ 908 milhões a R$ 968 milhões por mês, enquanto a folha líquida variou aproximadamente entre R$ 778 milhões e R$ 825 milhões.

A diferença entre os valores bruto e líquido apresentou tendência crescente ao longo do segundo semestre:

- Maio: cerca de R$ 128,8 milhões;
- Junho: cerca de R$ 129,8 milhões;
- Outubro: cerca de R$ 138,9 milhões;
- Novembro: cerca de R$ 143,1 milhões;
- Dezembro: cerca de R$ 145,6 milhões.

Esse movimento pode refletir composição da folha, descontos, precatórios, tributos, previdência, adicionais ou mudanças cadastrais. É necessário acompanhar a variação em séries mais longas antes de atribuir causa.

## 6. Situação funcional e tipos de vínculo

A distribuição dos registros mensais mostra predominância de servidores ativos, seguidos por aposentados e pensionistas. Quanto aos tipos de cargo, destacam-se:

- Efetivo inativo;
- Efetivo ativo;
- Prestador de apoio;
- Pensionista;
- Prestador profissional.

A administração direta concentra a maior parte dos registros; a administração indireta representa parcela menor, mas ainda relevante.

Na remuneração mediana por tipo de cargo, os maiores valores observados foram:

| Tipo de cargo | Mediana bruta |
|---|---:|
| Cargo eletivo | R$ 30.326,92 |
| Efetivo e comissionado | R$ 14.019,17 |
| Efetivo ativo | R$ 8.435,27 |
| Estatutário ativo | R$ 7.008,03 |
| CLT ativo | R$ 6.919,10 |

O cargo eletivo teve apenas 24 registros, portanto o valor da mediana não deve ser interpretado como padrão amplo. Já efetivos ativos, com 355.486 registros, apresentaram mediana bruta de R$ 8.435,27.

Os valores médios são superiores às medianas em várias categorias, o que indica assimetria ou presença de remunerações muito altas em determinadas classes.

## 7. Órgãos com maior contingente

Os maiores números de CPFs distintos foram encontrados em:

- Paraíba Previdência — PBPREV: 38.977;
- Secretaria de Estado da Educação: 22.610;
- Secretaria de Estado da Saúde: 19.301;
- Polícia Militar do Estado: 10.273;
- PBSAÚDE: 3.707.

A concentração na PBPREV, Educação e Saúde é coerente com a natureza desses sistemas e sugere que essas áreas concentram grande parte dos beneficiários, pensionistas ou vínculos ativos e inativos registrados.

No valor acumulado da folha bruta, Educação e Saúde também aparecem entre os maiores volumes. Educação registrou cerca de R$ 1,740 bilhão acumulado no recorte analisado, enquanto Saúde chegou a cerca de R$ 1,597 bilhão.

## 8. Vinculação entre servidores e gestores de contratos

A análise comparou gestores de contratos com registros de servidores por matrícula e CPF mascarado. Foram encontradas:

- 35.434 linhas de contrato-servidor vinculadas por matrícula;
- 92.274 linhas vinculadas por CPF.

O resultado por CPF é mais amplo, mas pode resultar de correspondências menos específicas ou de repetições mensais. A ligação por matrícula foi apresentada como preferível para individualizar vínculos, desde que os dados cadastrais sejam consistentes.

Na cobertura dos identificadores dos contratos:

- 11.823 contratos possuem matrícula e CPF do gestor;
- 597 contratos não possuem matrícula nem CPF;
- Nenhum contrato foi identificado como tendo somente matrícula ou somente CPF.

As identificações combinadas permitem cruzamentos mais robustos, mas ainda há quase 5% dos contratos sem nenhum identificador informado entre os 12.420 contratos avaliados nessa checagem.

O gestor identificado em maior número de contratos distintos foi Wenia Brito Barreto Faheina, com 687 contratos. Camila Maria Lira de Sousa Almeida apareceu em 146 contratos, Adriana Helena Souza Uchôa em 63 e Irami Martins Menezes em 58.

Um caso merece leitura contextual: Ana Jéssica Farias Freire esteve vinculada a 24 contratos distintos, cuja soma registrada foi de aproximadamente R$ 1,175 bilhão. Esse valor agregado não deve ser interpretado como gasto individual ou responsabilidade integral da pessoa, pois o contrato representa unidade administrativa distinta e podem existir múltiplos gestores, aditivos, lotações e registros ao longo do período.

## 9. Integridade da cadeia administrativa

A checagem do banco revelou os seguintes pontos:

| Indicador | Quantidade |
|---|---:|
| Contratos sem número de processo de licitação | 2.484 |
| Contratos sem contratação correspondente | 2.150 |
| Notas com contrato não encontrado | 322.487 |
| Notas sem liquidação correspondente | 30.342 |

A ausência de processo licitatório em 2.484 contratos pode estar relacionada a contratos dispensados, inexigíveis, por exceção, inconsistências no preenchimento ou cobertura incompleta da fonte. Não é possível, sem os demais metadados, afirmar que todos esses contratos são irregulares.

O indicador de contratos órfãos mostrou 2.150 contratos com processo informado, mas sem correspondência na tabela de contratações. Esse ponto exige validação cadastral e padronização das chaves de ligação.

A maior anomalia detectada é o volume de notas com contrato não encontrado: 322.487 registros. Antes de concluir que há falha administrativa generalizada, é necessário confirmar:

- se o campo `contrato` das notas contém números, identificadores compostos ou formatos incompatíveis;
- se contratos sem processo estão representados na mesma tabela;
- se existem contratos de exercícios anteriores ou fontes externas não carregadas;
- se a carga de dados preserve zeros à esquerda, caracteres especiais e normalização.

Também foram registradas 30.342 notas sem liquidação correspondente pela combinação de número do empenho, órgão e exercício. Parte desse volume pode representar documentação ainda não liquidada ou registros fora da cobertura temporal disponível, mas o montante torna a checagem importante.

## 10. Principais conclusões

### 10.1 Desempenho financeiro

O exercício de 2025 apresentou cerca de R$ 29,357 bilhões empenhados. Cerca de R$ 24,724 bilhões foram pagos, correspondendo a aproximadamente 84% do montante empenhado.

Saúde, Educação e Previdência são os principais centros de concentração, tanto em número de registros quanto em valores.

### 10.2 Estrutura da folha

A folha tem cobertura mensal estável, com aproximadamente 135 mil vínculos por mês no recorte mensal detalhado. PBPREV, Educação e Saúde concentram o maior número de CPFs distintos e parte expressiva dos valores registrados.

A diferença bruta-líquida aumenta no segundo semestre, sem permitir inferir causa sem análise adicional por tipo de desconto e vínculo.

### 10.3 Qualidade cadastral e identificação

Os dados possuem boa disponibilidade combinada de matrícula e CPF para os gestores avaliados, mas quase 600 contratos não apresentam nenhum desses identificadores.

A existência de 78.132 CPFs distintos para 143.963 matrículas exige padronização e revisão da unicidade dos registros de servidores.

### 10.4 Integridade referencial

Os principais alertas são:

1. grande quantidade de contratos sem processo licitatório;
2. contratos sem correspondência na etapa de contratação;
3. notas sem contrato encontrado;
4. notas sem liquidação correspondente.

Esses indicadores devem ser tratados como sinais para auditoria e melhoria da qualidade dos dados, não como provas isoladas de irregularidade.

## 11. Recomendações

1. Normalizar os identificadores de processos, contratos, empenhos e órgãos antes de novas junções.
2. Padronizar formatos de matrícula e CPF, preservando máscaras e zeros à esquerda.
3. Criar regras de deduplicação para pessoas e vínculos mensais.
4. Classificar contratos sem processo entre dispensa, inexigibilidade, exceção ou preenchimento incompleto.
5. Investigar por amostra as 322.487 notas sem contrato encontrado, verificando formato da chave e lacunas de carga.
6. Separar notas sem liquidação entre não liquidadas, liquidações inexistentes e incompatibilidade de chave.
7. Elaborar série histórica mensal da folha para diferenciar crescimento real de mudanças cadastrais.
8. Calcular também o percentual liquidado e pago por órgão, exercício e processo, além dos totais absolutos.

## 12. Limitações

- Os dados não possuem, neste relatório, série completa de todos os exercícios em uma única consulta comparável.
- Os nomes e cargos podem ter variações de grafia ou codificação.
- CPF mascarado limita conclusões individuais e exige controles de privacidade.
- O banco e os CSVs podem representar períodos ou granularidades diferentes.
- Percentuais e médias não foram usados para atribuir responsabilidade individual.
- Anomalias referenciais exigem validação da carga e da representação dos identificadores.

## 13. Artefatos associados

- Notebook principal: `analyses/sead_duckdb_analise.ipynb`.
- Banco consultado: `db/sead.duckdb`.
- Consultas auxiliares: `db/main_chain.sql`, `db/sead_indexes.sql` e `db/validation.sql`.
- Tabelas de saída: `data/output/`.
