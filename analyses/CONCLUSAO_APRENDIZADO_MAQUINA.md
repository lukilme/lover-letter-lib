# Conclusão da análise de aprendizagem de máquina

## 1. Objetivo

Este estudo utilizou uma amostra de 150.000 notas de empenho do banco SEAD-PB para comparar algoritmos preditivos relacionados à execução financeira. Foram testados dois objetivos:

1. prever o valor pago de uma nota;
2. estimar a probabilidade de o pagamento alcançar pelo menos 99% do valor empenhado.

Os modelos foram avaliados contra baselines simples e os resultados devem ser interpretados como padrões preditivos, não como evidência causal ou irregularidade administrativa.

## 2. Principais resultados

### 2.1 Previsão do valor pago

O melhor resultado pelo erro absoluto médio foi obtido pelo **Random Forest**:

| Modelo | MAE | RMSE | R² |
|---|---:|---:|---:|
| Random Forest | R$ 11.241,05 | R$ 242.885,77 | 0,9524 |
| Ridge | R$ 16.579,09 | R$ 227.776,19 | 0,9581 |
| Lasso | R$ 16.597,54 | R$ 227.798,06 | 0,9581 |
| Regressão Linear | R$ 16.597,59 | R$ 227.798,07 | 0,9581 |
| Hist Gradient Boosting | R$ 49.652,67 | R$ 821.496,35 | 0,4550 |
| Baseline pela mediana | R$ 82.365,44 | R$ 1.115.775,69 | -0,0054 |

O Random Forest apresentou o menor MAE e reduziu o erro do baseline em aproximadamente **86,35%**. Esse resultado indica que o modelo aprende relações relevantes entre o valor empenhado, o ano e o órgão, mas o MAE não precisa ser interpretado isoladamente: o conjunto possui valores extremos que elevam o RMSE.

Apesar do Ridge apresentar o menor RMSE e o maior R² entre os modelos lineares, o MAE do Random Forest foi menor. Quando o objetivo é reduzir o erro típico, o Random Forest foi mais adequado no conjunto avaliado.

### 2.2 Classificação de pagamento integral

A classe positiva foi definida como `valorPago >= 0.99 * valorEmpenhado`. Na amostra, aproximadamente 98,70% dos registros pertenciam à classe positiva, caracterizando forte desequilíbrio.

| Modelo | Acurácia | Precisão | Recall | F1 | ROC-AUC |
|---|---:|---:|---:|---:|---:|
| Hist Gradient Boosting | 0,8168 | 0,9973 | 0,8167 | 0,8980 | 0,8934 |
| Random Forest | 0,9040 | 0,9943 | 0,9080 | 0,9492 | 0,8641 |
| Regressão Logística | 0,8125 | 0,9969 | 0,8127 | 0,8954 | 0,8628 |
| Dummy majoritário | 0,9875 | 0,9875 | 1,0000 | 0,9937 | 0,5000 |

O dummy obteve a maior acurácia e F1 apenas porque quase todos os registros foram classificados como pagamento integral. Portanto, acurácia e F1 não são adequadas para avaliar isoladamente o modelo neste cenário.

O **Hist Gradient Boosting** obteve o melhor ROC-AUC, 0,8934, e apresentou maior capacidade de distinguir as classes do que o baseline majoritário. O Random Forest obteve o melhor recall e F1 entre os modelos treinados, mas seu ROC-AUC foi inferior ao Hist Gradient Boosting.

## 3. Importância dos atributos

A análise de permutação mostrou a seguinte importância relativa para o modelo de regressão:

| Atributo | Importância média |
|---|---:|
| Valor empenhado | 71.338,72 |
| Logaritmo do valor empenhado | 66.447,06 |
| Ano | aproximadamente zero |
| Código do órgão | -241,07 |

O valor empenhado foi claramente o atributo mais informativo. Como o valor pago tende a acompanhar o empenho, esse resultado é esperado e não demonstra que o empenho cause o pagamento.

O ano teve importância praticamente nula porque a amostra disponível continha apenas o exercício de 2025. O código do órgão apresentou importância próxima de zero ou ligeiramente negativa no teste realizado, sugerindo que a variação entre órgãos não foi suficiente para melhorar o modelo nesta configuração.

## 4. Análise dos erros

Os maiores erros absolutos incluem registros em que o pagamento real foi muito superior ao valor previsto. Esses casos estavam associados a valores elevados ou a desvios relevantes entre empenho e pagamento.

Os erros podem ser explicados por:

- concentração de valores muito altos;
- casos em que o pagamento excede o empenho;
- ausência de atributos operacionais, como modalidade, processo, prazo e estágio administrativo;
- diferenças temporais não disponíveis no recorte das notas;
- possível qualidade inconsistente das chaves administrativas;
- diferenças de perfil entre órgãos.

A presença de poucos casos extremos pode tornar o RMSE mais sensível a desvios individuais do que o MAE.

## 5. Teste das hipóteses

### H1: o órgão explica parte do pagamento

**Resultado:** não confirmada de forma robusta.

A permutação do código do órgão não apresentou benefício claro e chegou a indicar importância negativa pequena. O resultado sugere que o órgão não melhora a previsão no conjunto atual, mas não prova ausência de efeito porque os dados podem precisar de maior codificação histórica, agregação ou atributos adicionais.

### H2: valores de empenho maiores estão associados a maior probabilidade de pagamento integral

**Resultado:** confirmada de forma exploratória apenas.

Como a maior parte da amostra já corresponde a pagamento integral, a amostra não contém variedade suficiente para comparar o comportamento entre classes. O valor empenhado apresentou forte associação preditiva com o valor pago, mas essa associação não demonstra que o tamanho do empenho cause pagamento integral.

### H3: o exercício melhora a previsão

**Resultado:** não verificável.

A base carregada contém apenas o exercício de 2025 na amostra. Portanto, não foi possível realizar validação temporal entre períodos posteriores.

## 6. Limitações

- A divisão utilizada foi aleatória porque o recorte carregado possuía apenas um exercício.
- Não houve validação temporal real por múltiplos anos.
- A variável alvo foi derivada diretamente de valores financeiros presentes no banco.
- Cerca de 98,70% das observações eram de pagamento integral, gerando desequilíbrio relevante.
- O modelo não utiliza processo, contrato, data, modalidade ou histórico acumulado por órgão.
- Os valores extremos afetam as métricas de regressão.
- A análise não utiliza dados nominativos de servidores.
- Importância de atributos representa associação preditiva, não causalidade.
- Os resultados podem mudar após normalização de identificadores e complementação de exercícios históricos.

## 7. Conclusão geral

Os modelos apresentaram capacidade relevante para reproduzir o valor pago das notas e distinguir o pagamento integral. O Random Forest teve o melhor desempenho absoluto na métrica MAE para regressão, enquanto o Hist Gradient Boosting teve o melhor ROC-AUC para classificação.

Os achados mais consistentes são:

1. o valor empenhado explica grande parte da variação do valor pago;
2. modelos não-lineares podem superar o baseline simples;
3. a classificação é limitada pelo forte desequilíbrio das classes;
4. o código do órgão não apresentou contribuição robusta nesta configuração;
5. a validação temporal não foi possível com uma única base anual disponível.

Os próximos passos devem incluir carga histórica multianual, validação por período, incorporação de dados agregados de contratos e processamentos administrativos, calibração de probabilidade e avaliação separada por faixa de valor e órgão.

## 8. Artefatos gerados

- `analyses/sead_aprendizado_maquina.ipynb`
- `data/output/sead_metricas_regressao.csv`
- `data/output/sead_metricas_classificacao.csv`
- `data/output/sead_erros_regressao.csv`
- `data/output/sead_melhor_pipeline_regressao.joblib`
