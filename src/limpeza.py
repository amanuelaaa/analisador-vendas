"""Limpeza dos dados de vendas.

Le o CSV bruto, aplica regras de qualidade e salva um CSV limpo.
Cada etapa registra quantas linhas removeu, para o relatorio final.

Uso:
    python src/limpeza.py --entrada exemplos/vendas.csv --saida exemplos/vendas_limpo.csv
"""
import argparse
from pathlib import Path

import pandas as pd

COLUNAS_OBRIGATORIAS = ["produto", "forma_pagamento", "cidade"]


def carregar(caminho):
    """Le o CSV mantendo tudo como texto, para validar com controle."""
    return pd.read_csv(caminho, dtype=str, keep_default_na=False)


def remover_duplicados(df):
    """Mesmo id_venda = mesma venda registrada duas vezes."""
    return df.drop_duplicates(subset="id_venda", keep="first")


def remover_vazios(df):
    """Remove linhas com campos essenciais em branco."""
    df = df.copy()
    for col in COLUNAS_OBRIGATORIAS:
        df[col] = df[col].str.strip()
    return df[(df[COLUNAS_OBRIGATORIAS] != "").all(axis=1)]


def remover_datas_invalidas(df):
    """Mantem so datas no formato AAAA-MM-DD que existem no calendario."""
    df = df.copy()
    df["data"] = pd.to_
