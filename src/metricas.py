"""Calculo de metricas de vendas.

Le o CSV ja limpo e calcula os indicadores que alimentam o relatorio:
faturamento por mes, top produtos, ticket medio, vendas por dia da
semana, faturamento por categoria e por forma de pagamento.

Uso:
    python src/metricas.py --entrada exemplos/vendas_limpo.csv
"""
import argparse

import pandas as pd

DIAS_SEMANA = ["segunda", "terca", "quarta", "quinta", "sexta", "sabado", "domingo"]


def carregar_limpo(caminho):
    """Le o CSV limpo, convertendo a coluna de data."""
    return pd.read_csv(caminho, parse_dates=["data"])


def faturamento_mensal(df):
    """Soma do valor total por mes (formato AAAA-MM)."""
    mes = df["data"].dt.to_period("M").astype(str)
    return df.groupby(mes)["valor_total"].sum().round(2)


def top_produtos(df, n=10):
    """Produtos que mais faturaram, com quantidade vendida."""
    tabela = df.groupby("produto").agg(
        faturamento=("valor_total", "sum"),
        unidades=("quantidade", "sum"),
    )
    return tabela.sort_values("faturamento", ascending=False).head(n).round(2)


def ticket_medio(df):
    """Valor medio por venda (cada linha e uma venda)."""
    return round(df["valor_total"].mean(), 2)


def vendas_por_dia_semana(df):
    """Faturamento por dia da semana, na ordem do calendario."""
    dia = df["data"].dt.dayofweek.map(lambda i: DIAS_SEMANA[i])
    serie = df.groupby(dia)["valor_total"].sum().round(2)
    return serie.reindex(DIAS_SEMANA)


def faturamento_por(df, coluna):
    """Faturamento agrupado por qualquer coluna (categoria, pagamento...)."""
    return (
        df.groupby(coluna)["valor_total"].sum().sort_values(ascending=False).round(2)
    )


def calcular_metricas(df):
    """Reune todas as metricas em um dicionario."""
    return {
        "faturamento_total": round(df["valor_total"].sum(), 2),
        "total_vendas": len(df),
        "ticket_medio": ticket_medio(df),
        "mensal": faturamento_mensal(df),
        "top_produtos": top_produtos(df),
        "dia_semana": vendas_por_dia_semana(df),
        "por_categoria": faturamento_por(df, "categoria"),
        "por_pagamento": faturamento_por(df, "forma_pagamento"),
    }


def imprimir_resumo(m):
    print(f"Faturamento total: R$ {m['faturamento_total']:,.2f}")
    print(f"Total de vendas:   {m['total_vendas']}")
    print(f"Ticket medio:      R$ {m['ticket_medio']:,.2f}")
    print("\nFaturamento por mes:")
    print(m["mensal"].to_string())
    print("\nTop 10 produtos:")
    print(m["top_produtos"].to_string())
    print("\nPor dia da semana:")
    print(m["dia_semana"].to_string())
    print("\nPor categoria:")
    print(m["por_categoria"].to_string())
    print("\nPor forma de pagamento:")
    print(m["por_pagamento"].to_string())
    meses_pico = m["mensal"].sort_values(ascending=False).head(3).index.tolist()
    print(f"\nMeses de maior faturamento: {', '.join(sorted(meses_pico))}")


def main():
    p = argparse.ArgumentParser(description="Calcula metricas de vendas.")
    p.add_argument("--entrada", default="exemplos/vendas_limpo.csv")
    args = p.parse_args()

    df = carregar_limpo(args.entrada)
    imprimir_resumo(calcular_metricas(df))


if __name__ == "__main__":
    main()
