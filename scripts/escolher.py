"""Propõe a menor taxa de erro por frase para revisão humana."""

import argparse
import json
from pathlib import Path

from comum import carregar_roteiro, gravar_json, ler_json, nomes_tomadas, principal


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--roteiro", type=Path, required=True)
    parser.add_argument("--avaliacao", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    args = parser.parse_args()
    avaliacao = {e["tomada"]: e for e in json.loads(ler_json(args.avaliacao))}
    escolhas = []
    for frase in carregar_roteiro(args.roteiro):
        nomes = nomes_tomadas(frase)
        candidatas = [avaliacao[n] for n in nomes if n in avaliacao]
        if not candidatas:
            raise ValueError(f"Sem tomada avaliada para {frase['id']}.")
        ordenadas = sorted(candidatas, key=lambda e: e["wer"])
        melhor = ordenadas[0]
        escolhas.append({
            "id": frase["id"], "tomada": melhor["tomada"], "wer": melhor["wer"],
            "alternativas": [e["tomada"] for e in ordenadas[1:]],
            "tempo": 1.0, "pausa_max_s": 0.28, "aprovada": False,
        })
    gravar_json(args.saida, escolhas)
    print("Ouça as tomadas, ajuste a escolha e marque aprovada como true em cada frase.")


if __name__ == "__main__":
    principal(main)
