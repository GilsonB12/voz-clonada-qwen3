"""Medições do FFmpeg usadas na triagem e no tratamento."""

import re
import subprocess


def ffmpeg(executavel, argumentos, entrada=None):
    processo = subprocess.run(
        [executavel, "-hide_banner", "-nostats", *argumentos],
        input=entrada, capture_output=True,
    )
    log = processo.stderr.decode("utf-8", errors="replace")
    if processo.returncode:
        raise ValueError(log.strip())
    return processo.stdout, log


def medir(executavel, caminho):
    _, log = ffmpeg(executavel, [
        "-i", str(caminho), "-af", "ebur128=peak=true", "-f", "null", "-",
    ])
    resumo = log.rsplit("Summary:", 1)[-1]
    dados = {}
    for nome, padrao in {
        "lufs": r"I:\s*(-?[\d.]+) LUFS",
        "lra_lu": r"LRA:\s*(-?[\d.]+) LU",
        "pico_dbtp": r"Peak:\s*(-?[\d.]+) dBFS",
    }.items():
        achado = re.search(padrao, resumo)
        dados[nome] = float(achado[1]) if achado else None
    return dados


def pausas(log, duracao):
    intervalos = []
    inicio = None
    for evento, valor in re.findall(r"silence_(start|end):\s*(-?[\d.]+)", log):
        instante = max(0.0, min(duracao, float(valor)))
        if evento == "start":
            inicio = instante
        elif inicio is not None:
            intervalos.append((inicio, instante))
            inicio = None
    if inicio is not None:
        intervalos.append((inicio, duracao))
    return intervalos
