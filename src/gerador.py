"""Gerador de vendas FICTICIAS de uma loja.

Cria um CSV com vendas sinteticas para alimentar o analisador.
Nenhum dado real e usado. Por padrao, injeta pequenas sujeiras
(duplicados, campos vazios, datas e valores invalidos) para
exercitar a etapa de limpeza.

Uso:
    python src/gerador.py --qtd 1000 --saida exemplos/vendas.csv
"""
import argparse
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

# Produto -> (categoria, preco base, peso de popularidade)
PRODUTOS = {
    "Camiseta basica": ("vestuario", 49.90, 20),
    "Calca jeans": ("vestuario", 139.90, 12),
    "Tenis casual": ("calcados", 229.90, 10),
    "Sandalia": ("calcados", 89.90, 8),
    "Mochila": ("acessorios", 119.90, 9),
    "Bone": ("acessorios", 39.90, 12),
    "Fone bluetooth": ("eletronicos", 159.90, 7),
    "Carregador portatil": ("eletronicos", 99.90, 8),
    "Garrafa termica": ("casa", 69.90, 9),
    "Caneca": ("casa", 24.90, 14),
}

PAGAMENTOS = ["cartao_credito", "cartao_debito", "pix", "boleto"]
PESO_PAGAMENTO = [40, 20, 35, 5]
CIDADES = ["Sao Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Recife", "Porto Alegre"]
FORMATO = "%Y-%m-%d"

# Meses de maior movimento (promocoes simuladas): maio e novembro
FATOR_MES = {5: 1.4, 11: 1.8, 12: 1.5}


def gerar_venda(i, inicio, fim, rng):
    """Gera uma unica venda ficticia."""
    nomes = list(PRODUTOS)
    pesos = [PRODUTOS[n][2] for n in nomes]

    # Sorteia a data dando mais chance aos meses de pico
    while True:
        data = inicio + timedelta(days=rng.randint(0, (fim - inicio).days))
        if rng.random() < FATOR_MES.get(data.month, 1.0) / 1.8:
            break

    produto = rng.choices(nomes, weights=pesos)[0]
    categoria, preco_base, _ = PRODUTOS[produto]
    preco = round(preco_base * rng.uniform(0.9, 1.1), 2)

    return {
        "id_venda": f"V-{i:05d}",
        "data": data.strftime(FORMATO),
        "produto": produto,
        "categoria": categoria,
        "preco_unitario": preco,
        "quantidade": rng.choices([1, 2, 3, 4], weights=[65, 22, 9, 4])[0],
        "forma_pagamento": rng.choices(PAGAMENTOS, weights=PESO_PAGAMENTO)[0],
        "cidade": rng.choice(CIDADES),
    }


def injetar_sujeira(vendas, rng):
    """Adiciona problemas realistas para testar a etapa de limpeza."""
    n = len(vendas)
    # Duplicados (~2%)
    for v in rng.sample(vendas, k=max(1, n // 50)):
        vendas.append(dict(v))
    # Campos vazios (~2%)
    for v in rng.sample(vendas, k=max(1, n // 50)):
        v[rng.choice(["cidade", "forma_pagamento", "produto"])] = ""
    # Datas invalidas (~1%)
    for v in rng.sample(vendas, k=max(1, n // 100)):
        v["data"] = rng.choice(["31/02/2026", "sem data", "0000-00-00"])
    # Valores invalidos: preco negativo ou quantidade zero (~1%)
    for v in rng.sample(vendas, k=max(1, n // 100)):
        if rng.random() < 0.5:
            v["preco_unitario"] = -abs(v["preco_unitario"])
        else:
            v["quantidade"] = 0
    rng.shuffle(vendas)
    return vendas


def main():
    p = argparse.ArgumentParser(description="Gera vendas ficticias de uma loja.")
    p.add_argument("--qtd", type=int, default=1000, help="quantidade de vendas")
    p.add_argument("--saida", default="exemplos/vendas.csv", help="arquivo CSV de saida")
    p.add_argument("--seed", type=int, default=42, help="semente (resultado reproduzivel)")
    p.add_argument("--limpo", action="store_true", help="nao injetar sujeira")
    args = p.parse_args()

    rng = random.Random(args.seed)
    fim = datetime(2026, 12, 31)
    inicio = datetime(2026, 1, 1)

    vendas = [gerar_venda(i, inicio, fim, rng) for i in range(1, args.qtd + 1)]
    if not args.limpo:
        vendas = injetar_sujeira(vendas, rng)

    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    with saida.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(vendas[0].keys()))
        writer.writeheader()
        writer.writerows(vendas)

    print(f"{len(vendas)} vendas geradas em {saida}")


if __name__ == "__main__":
    main()
