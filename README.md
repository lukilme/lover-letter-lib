empty
# Banco de métricas de países

O script `src/build_country_metrics_db.py` combina os dados de Oxford, WGI,
CPI e GovTech pelo código de país ISO-3. Ele cria dimensões de países e
indicadores, tabelas próprias para cada fonte e a tabela normalizada
`country_metrics`, com país, ano, indicador, fonte e valor. A tabela
`country_metrics_wide` apresenta os indicadores como colunas para facilitar
comparações e correlações.

Instale as dependências do projeto e gere o banco padrão:

```bash
python -m pip install -r requirements.txt
python -m src.build_country_metrics_db
```

Por padrão, os dados são lidos de `samples/data` e o resultado é salvo em
`db/country_metrics.duckdb`. Os caminhos podem ser alterados com `--data-dir`
e `--database`.

Exemplo de correlação entre CPI e efetividade governamental no ano de 2025:

```sql
SELECT corr(CPI_CPI_SCORE, WGI_GOV_WGI_GE_SC) AS correlacao
FROM country_metrics_wide AS m
JOIN countries AS c USING (country_code)
WHERE m.year = 2025
  AND c.entity_class = 'country_or_territory';
```

O arquivo `indices_oxford.csv` não informa um ano; suas observações ficam com
`year = NULL` para evitar atribuir-lhes um ano sem evidência.