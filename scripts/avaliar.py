"""Transcreve cada tomada e mede WER, duração, ritmo, pausas e nível."""

import argparse
import os
import re
import unicodedata
from pathlib import Path

from comum import argumento_roteiro, carregar_roteiro, gravar_json, nomes_tomadas, principal
from sinal import ffmpeg, medir, pausas


def palavras(texto):
    sem_acentos = "".join(c for c in unicodedata.normalize("NFKD", texto.casefold())
                         if not unicodedata.combining(c))
    return re.findall(r"[^\W_]+", sem_acentos)


def distancia(alvo, hipotese):
    anterior = list(range(len(hipotese) + 1))
    for i, palavra in enumerate(alvo, 1):
        atual = [i]
        for j, reconhecida in enumerate(hipotese, 1):
            atual.append(min(atual[-1] + 1, anterior[j] + 1,
                            anterior[j - 1] + (palavra != reconhecida)))
        anterior = atual
    return anterior[-1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    argumento_roteiro(parser)
    parser.add_argument("--modelo", default="large-v3", help="modelo já em cache ou pasta local")
    parser.add_argument("--cache", type=Path, default=Path(".cache/hf"))
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--saida", type=Path)
    args = parser.parse_args()
    frases = carregar_roteiro(args.roteiro)
    saida = args.saida or args.trabalho / "avaliacao.json"
    if saida.exists():
        raise ValueError("A avaliação já existe. Use --saida com outro nome.")
    os.environ["HF_HOME"] = str(args.cache.resolve())
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"

    from faster_whisper import WhisperModel

    modelo = WhisperModel(args.modelo, device="cpu", compute_type="int8", cpu_threads=4,
                          local_files_only=True)
    relatorio = []
    for frase in frases:
        alvo = palavras(frase["legenda"])
        if not alvo:
            raise ValueError(f"Legenda sem palavras em {frase['id']}.")
        for nome in nomes_tomadas(frase):
            caminho = args.trabalho / "tomadas" / f"{nome}.wav"
            if not caminho.is_file():
                print(f"Tomada pendente: {nome}")
                continue
            segmentos, meta = modelo.transcribe(
                str(caminho), language="pt", beam_size=5, word_timestamps=True,
                condition_on_previous_text=False,
            )
            segmentos = list(segmentos)
            texto = " ".join(s.text.strip() for s in segmentos)
            reconhecidas = palavras(texto)
            _, log = ffmpeg(args.ffmpeg, ["-i", str(caminho), "-af",
                            "silencedetect=n=-45dB:d=0.25", "-f", "null", "-"])
            medidas = medir(args.ffmpeg, caminho)
            wer = distancia(alvo, reconhecidas) / len(alvo)
            relatorio.append({
                "id": frase["id"], "tomada": nome, "whisper": texto, "wer": wer,
                "duracao_s": meta.duration, "palavras_por_minuto_reconhecidas":
                    round(len(reconhecidas) * 60 / meta.duration, 1),
                "pausas_s": pausas(log, meta.duration),
                "palavras": [{"texto": w.word.strip(), "inicio_s": w.start, "fim_s": w.end}
                             for s in segmentos for w in (s.words or [])],
                **medidas,
            })
            print(f"{nome}: WER {wer:.1%} | {texto}", flush=True)
    if not relatorio:
        raise ValueError("Nenhuma tomada disponível para avaliar.")
    gravar_json(saida, relatorio)


if __name__ == "__main__":
    principal(main)
