"""Leitura do roteiro e convenções compartilhadas pelos comandos."""

import argparse
import json
import re
from pathlib import Path


def ler_json(caminho):
    return Path(caminho).read_text(encoding="utf-8-sig")


def gravar_json(caminho, dados):
    with Path(caminho).open("x", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)
        arquivo.write("\n")


def argumento_roteiro(parser):
    parser.add_argument("--roteiro", type=Path, required=True)
    parser.add_argument("--trabalho", type=Path, required=True)


def carregar_roteiro(caminho):
    frases = json.loads(ler_json(caminho))
    if not isinstance(frases, list) or not frases:
        raise ValueError("O roteiro deve ser uma lista de frases.")
    ids = set()
    for frase in frases:
        id_frase = frase["id"]
        if not re.fullmatch(r"[a-z][a-z0-9_]{0,39}", id_frase) or id_frase in ids:
            raise ValueError(f"ID inválido ou repetido: {id_frase}")
        ids.add(id_frase)
        for campo in ("legenda", "fala"):
            if not isinstance(frase[campo], str) or not frase[campo].strip():
                raise ValueError(f"Preencha {campo} em {id_frase}.")
        sementes = frase["sementes"]
        if (not isinstance(sementes, list) or not sementes
                or any(type(s) is not int or not 0 <= s < 2**32 for s in sementes)
                or len(set(sementes)) != len(sementes)):
            raise ValueError(f"Sementes inválidas ou repetidas em {id_frase}.")
    return frases


def nomes_tomadas(frase):
    return [f"{frase['id']}_s{semente}" for semente in frase["sementes"]]


def principal(funcao):
    try:
        funcao()
    except (ValueError, OSError, KeyError, TypeError) as erro:
        raise SystemExit(f"Erro: {erro}") from erro
