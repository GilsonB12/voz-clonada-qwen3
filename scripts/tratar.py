"""Trata tomadas aprovadas e monta a faixa mono com pausas entre frases."""

import argparse
import json
import math
import re
from pathlib import Path

from comum import ler_json, principal
from sinal import ffmpeg, medir, pausas

TAXA = 48000
BYTES_AMOSTRA = 4


def reduzir_pausas(pcm, intervalos, limite):
    cursor = 0
    trechos = []
    tamanho = len(pcm) // BYTES_AMOSTRA
    for inicio, fim in intervalos:
        esquerda = round(inicio * TAXA)
        direita = round(fim * TAXA)
        manter = round(limite * TAXA)
        if esquerda == 0:
            cursor = max(cursor, direita - round(0.03 * TAXA))
        elif direita >= tamanho - round(0.005 * TAXA):
            trechos.append(pcm[cursor * BYTES_AMOSTRA:
                               min(tamanho, esquerda + round(0.03 * TAXA)) * BYTES_AMOSTRA])
            return b"".join(trechos)
        elif direita - esquerda > manter:
            metade = manter // 2
            trechos.append(pcm[cursor * BYTES_AMOSTRA:(esquerda + metade) * BYTES_AMOSTRA])
            cursor = direita - (manter - metade)
    trechos.append(pcm[cursor * BYTES_AMOSTRA:])
    return b"".join(trechos)


def entrada_pcm():
    return ["-f", "f32le", "-ar", str(TAXA), "-ac", "1", "-i", "-"]


def tratar(executavel, caminho, tempo, limite):
    pcm, _ = ffmpeg(executavel, ["-i", str(caminho), "-ac", "1", "-ar", str(TAXA),
                                "-f", "f32le", "-"])
    duracao = len(pcm) / (TAXA * BYTES_AMOSTRA)
    _, log = ffmpeg(executavel, [*entrada_pcm(), "-af", "silencedetect=n=-45dB:d=0.12",
                                "-f", "null", "-"], pcm)
    intervalos = pausas(log, duracao)
    if not pcm or (intervalos and intervalos[0] == (0.0, duracao)):
        raise ValueError(f"Tomada vazia ou silenciosa: {caminho.name}")
    pcm = reduzir_pausas(pcm, intervalos, limite)
    filtros = ("highpass=f=80,equalizer=f=6500:t=q:w=2:g=-2,"
               "acompressor=threshold=-24dB:ratio=2.5:attack=8:release=120:makeup=1,"
               f"atempo={tempo}")
    tratado, _ = ffmpeg(executavel, [*entrada_pcm(), "-af", filtros, "-f", "f32le", "-"], pcm)
    if not tratado:
        raise ValueError(f"Tratamento sem amostras: {caminho.name}")
    fim = max(0, len(tratado) // BYTES_AMOSTRA - 960)
    fades = f"afade=t=in:ns=480,afade=t=out:ss={fim}:ns=960"
    return ffmpeg(executavel, [*entrada_pcm(), "-af", fades, "-f", "f32le", "-"], tratado)[0]


def normalizar(executavel, pcm, lufs, pico, saida):
    filtro = f"loudnorm=I={lufs}:TP={pico}:LRA=7"
    _, log = ffmpeg(executavel, [*entrada_pcm(), "-af", f"{filtro}:print_format=json",
                                "-f", "null", "-"], pcm)
    medicao = json.loads(log[log.rfind("{"):log.rfind("}") + 1])
    seco = {"I": "input_i", "TP": "input_tp", "LRA": "input_lra", "thresh": "input_thresh"}
    if any(not math.isfinite(float(medicao[chave])) for chave in seco.values()):
        raise ValueError("Nível não mensurável. Confira as tomadas e a duração da faixa.")
    medidas = ":".join(f"measured_{k}={medicao[v]}" for k, v in seco.items())
    ffmpeg(executavel, ["-n", *entrada_pcm(), "-af",
                       f"{filtro}:{medidas}:offset={medicao['target_offset']}:linear=true",
                       "-ar", str(TAXA), "-c:a", "pcm_s16le", str(saida)], pcm)
    print(json.dumps(medir(executavel, saida), ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--escolhas", type=Path, required=True)
    parser.add_argument("--trabalho", type=Path, required=True)
    parser.add_argument("--saida", type=Path, required=True)
    parser.add_argument("--ffmpeg", default="ffmpeg")
    parser.add_argument("--lufs", type=float, default=-16)
    parser.add_argument("--pico", type=float, default=-2.5, help="alvo de true peak em dBTP")
    parser.add_argument("--intervalo", type=float, default=0.40)
    args = parser.parse_args()
    escolhas = json.loads(ler_json(args.escolhas))
    if not escolhas or any(e.get("aprovada") is not True for e in escolhas):
        raise ValueError("Aprove cada tomada depois de ouvir, antes de montar.")
    if not (0.40 <= args.intervalo <= 30 and -70 <= args.lufs <= -5 and -9 <= args.pico <= 0):
        raise ValueError("Intervalo, LUFS ou pico fora do limite aceito.")
    if args.saida.suffix.lower() != ".wav" or args.saida.exists():
        raise ValueError("Escolha um novo arquivo com extensão .wav.")
    trechos = []
    for escolha in escolhas:
        nome = escolha["tomada"]
        if not re.fullmatch(r"[a-z][a-z0-9_]*_s\d+", nome):
            raise ValueError(f"Nome de tomada inválido: {nome}")
        tempo = float(escolha["tempo"])
        limite = float(escolha["pausa_max_s"])
        if not (0.5 <= tempo <= 2 and 0.05 <= limite <= 3):
            raise ValueError(f"Tempo ou pausa fora do limite em {nome}.")
        trechos.append(tratar(args.ffmpeg, args.trabalho / "tomadas" / f"{nome}.wav", tempo, limite))
    silencio = bytes(round(args.intervalo * TAXA) * BYTES_AMOSTRA)
    args.saida.parent.mkdir(parents=True, exist_ok=True)
    normalizar(args.ffmpeg, silencio.join(trechos), args.lufs, args.pico, args.saida)


if __name__ == "__main__":
    principal(main)
