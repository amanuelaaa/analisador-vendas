# Analisador de Vendas

Automação em Python que gera, limpa e analisa vendas fictícias de uma loja e produz um relatório em Excel com gráficos.

> Todos os dados são **sintéticos** (criados por um script). Nenhum dado real é usado, e os padrões encontrados não representam nenhum negócio.

## O problema

Analisar vendas à mão exige limpar dados bagunçados (duplicados, campos vazios, datas e valores inválidos), calcular indicadores e montar gráficos, tudo repetidamente. Este projeto automatiza o processo inteiro em quatro etapas.

## Resultado

![Faturamento mensal](exemplos/grafico_mensal.png)

Com os dados de exemplo, o pipeline processou 1.020 registros e manteve 961 após a limpeza:

- Faturamento total: R$ 136.459,70
- Ticket médio: R$ 142,00
- Relatório completo: [`exemplos/relatorio_vendas.xlsx`](exemplos/relatorio_vendas.xlsx), com 6 abas (resumo, mensal, top produtos, dia da semana, categoria e forma de pagamento), cada uma com gráfico

## Como funciona

| Etapa | Arquivo | O que faz |
|---|---|---|
| 1 | `src/gerador.py` | Gera vendas fictícias com sujeira proposital (duplicados, vazios, datas e valores inválidos) |
| 2 | `src/limpeza.py` | Remove problemas e informa quantas linhas cada regra descartou |
| 3 | `src/metricas.py` | Calcula faturamento, top produtos, ticket médio e outros indicadores |
| 4 | `src/relatorio.py` | Gera o Excel formatado com gráficos e a imagem do faturamento mensal |

## Como rodar

Requisitos: Python 3.9 ou superior.

```
pip install -r requirements.txt

python src/gerador.py --qtd 1000 --saida exemplos/vendas.csv
python src/limpeza.py --entrada exemplos/vendas.csv --saida exemplos/vendas_limpo.csv
python src/metricas.py --entrada exemplos/vendas_limpo.csv
python src/relatorio.py --entrada exemplos/vendas_limpo.csv --saida exemplos/relatorio_vendas.xlsx --grafico exemplos/grafico_mensal.png
```

## Decisões técnicas

- **Duplicados por `id_venda`:** a mesma venda pode aparecer com pequenas diferenças, então comparar a linha inteira não basta.
- **Remover em vez de preencher:** inventar cidade ou produto distorceria as métricas, então registros incompletos são descartados e contabilizados.
- **Leitura como texto:** o CSV é lido sem conversão automática, e cada coluna é validada e convertida de forma explícita.
- **Semente fixa:** o gerador produz sempre os mesmos dados, o que permite reproduzir os resultados.

## Tecnologias

Python, pandas, openpyxl e matplotlib.

## Próximos passos

- Testes automatizados com pytest
- Transformar o pipeline em uma API

## Autora

Angelica Manuela
