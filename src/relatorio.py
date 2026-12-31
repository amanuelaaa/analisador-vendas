"""Geracao do relatorio de vendas.

Le o CSV limpo, calcula as metricas e gera:
  - um arquivo Excel com uma aba por indicador e graficos nativos;
  - uma imagem PNG do faturamento mensal (para usar no README).

Uso:
    python src/relatorio.py --entrada exemplos/vendas_limpo.csv \
        --saida exemplos/relatorio_vendas.xlsx \
        --grafico exemplos/grafico_mensal.png
"""
import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # funciona sem tela (Colab, servidores)
import matplotlib.pyplot as plt
import pandas as pd
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Font, PatternFill

from metricas import calcular_metricas, carregar_limpo

MOEDA = '"R$" #,##0.00'
COR_CABECALHO = "1F4E78"


def montar_resumo(m):
    """Tabela de indicadores gerais (aba Resumo)."""
    return pd.DataFrame(
        {
            "indicador": ["Faturamento total", "Total de vendas", "Ticket medio"],
            "valor": [m["faturamento_total"], m["total_vendas"], m["ticket_medio"]],
        }
    )


def formatar_aba(ws, colunas_moeda):
    """Cabecalho em destaque, larguras e formato de moeda."""
    for celula in ws[1]:
        celula.font = Font(bold=True, color="FFFFFF")
        celula.fill = PatternFill("solid", fgColor=COR_CABECALHO)
        celula.alignment = Alignment(horizontal="center")
    for coluna in ws.columns:
        letra = coluna[0].column_letter
        maior = max(len(str(c.value)) if c.value is not None else 0 for c in coluna)
        ws.column_dimensions[letra].width = max(14, maior + 4)
    for letra in colunas_moeda:
        for celula in ws[letra][1:]:
            celula.number_format = MOEDA


def adicionar_grafico(ws, tipo, titulo, col_dados, ancora="E2"):
    """Insere um grafico nativo do Excel usando as colunas da aba."""
    ultima = ws.max_row
    grafico = LineChart() if tipo == "linha" else BarChart()
    if tipo == "barra_horizontal":
        grafico.type = "bar"
    grafico.title = titulo
    grafico.legend = None
    grafico.height, grafico.width = 8, 16
    dados = Reference(ws, min_col=col_dados, min_row=1, max_row=ultima)
    categorias = Reference(ws, min_col=1, min_row=2, max_row=ultima)
    grafico.add_data(dados, titles_from_data=True)
    grafico.set_categories(categorias)
    if tipo == "linha":
        for serie in grafico.series:
            serie.smooth = False  # linha reta entre os pontos, sem suavizar
    ws.add_chart(grafico, ancora)


def gerar_excel(m, caminho):
    """Cria o Excel com abas, formatacao e graficos."""
    abas = [
        ("Mensal", m["mensal"].rename("faturamento").to_frame(), "mes"),
        ("Top Produtos", m["top_produtos"], "produto"),
        ("Dia da Semana", m["dia_semana"].rename("faturamento").to_frame(), "dia"),
        ("Categoria", m["por_categoria"].rename("faturamento").to_frame(), "categoria"),
        ("Pagamento", m["por_pagamento"].rename("faturamento").to_frame(), "forma"),
    ]
    with pd.ExcelWriter(caminho, engine="openpyxl") as writer:
        montar_resumo(m).to_excel(writer, sheet_name="Resumo", index=False)
        for nome, tabela, rotulo in abas:
            tabela.to_excel(writer, sheet_name=nome, index_label=rotulo)

        wb = writer.book
        resumo = wb["Resumo"]
        formatar_aba(resumo, [])
        resumo["B2"].number_format = MOEDA
        resumo["B3"].number_format = "0"
        resumo["B4"].number_format = MOEDA

        formatar_aba(wb["Mensal"], ["B"])
        adicionar_grafico(wb["Mensal"], "linha", "Faturamento por mes", 2)
        formatar_aba(wb["Top Produtos"], ["B"])
        adicionar_grafico(wb["Top Produtos"], "barra_horizontal", "Top 10 produtos", 2, "E2")
        formatar_aba(wb["Dia da Semana"], ["B"])
        adicionar_grafico(wb["Dia da Semana"], "barra", "Faturamento por dia da semana", 2)
        formatar_aba(wb["Categoria"], ["B"])
        adicionar_grafico(wb["Categoria"], "barra", "Faturamento por categoria", 2)
        formatar_aba(wb["Pagamento"], ["B"])
        adicionar_grafico(wb["Pagamento"], "barra", "Faturamento por forma de pagamento", 2)


def gerar_grafico_png(m, caminho):
    """Imagem do faturamento mensal, para o README."""
    mensal = m["mensal"]
    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.bar(mensal.index, mensal.values, color="#1F4E78")
    ax.set_title("Faturamento mensal (dados ficticios)")
    ax.set_ylabel("R$")
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(caminho, dpi=150)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description="Gera o relatorio de vendas.")
    p.add_argument("--entrada", default="exemplos/vendas_limpo.csv")
    p.add_argument("--saida", default="exemplos/relatorio_vendas.xlsx")
    p.add_argument("--grafico", default="exemplos/grafico_mensal.png")
    args = p.parse_args()

    m = calcular_metricas(carregar_limpo(args.entrada))

    for destino in (args.saida, args.grafico):
        Path(destino).parent.mkdir(parents=True, exist_ok=True)

    gerar_excel(m, args.saida)
    gerar_grafico_png(m, args.grafico)
    print(f"Relatorio Excel salvo em {args.saida}")
    print(f"Grafico salvo em {args.grafico}")


if __name__ == "__main__":
    main()
