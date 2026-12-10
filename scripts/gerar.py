"""Gera tomadas no Qwen3-TTS com uma referência local autorizada."""

import argparse
import ctypes
import json
import os
import random
import threading
import time
from pathlib import Path

from comum import argumento_roteiro, carregar_roteiro, nomes_tomadas, principal

MODELO_PADRAO = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"


def memoria_windows():
    class Estado(ctypes.Structure):
        _fields_ = [
            ("tamanho", ctypes.c_ulong), ("carga", ctypes.c_ulong),
            ("ram_total", ctypes.c_ulonglong), ("ram_livre", ctypes.c_ulonglong),
            ("commit_total", ctypes.c_ulonglong), ("commit_livre", ctypes.c_ulonglong),
            ("virtual_total", ctypes.c_ulonglong), ("virtual_livre", ctypes.c_ulonglong),
            ("virtual_estendido", ctypes.c_ulonglong),
        ]

    estado = Estado()
    estado.tamanho = ctypes.sizeof(estado)
    if not ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(estado)):
        raise OSError("Falha ao consultar a memória do Windows.")
    return estado.ram_livre / 2**30, estado.commit_livre / 2**30


def proteger_memoria(modelo):
    if os.name != "nt":
        return
    ram, commit = memoria_windows()
    minimo_ram, minimo_commit = (3, 6) if "0.6B" in modelo else (5, 10)
    print(f"RAM livre: {ram:.1f} GiB. Commit disponível: {commit:.1f} GiB.", flush=True)
    if ram < minimo_ram or commit < minimo_commit:
        raise ValueError(f"Libere memória. Este teste requer {minimo_ram} GiB de RAM "
                         f"e {minimo_commit} GiB de commit disponíveis no início.")

    def vigiar():
        while True:
            time.sleep(0.3)
            if memoria_windows()[1] < 1.2:
                print("Commit abaixo de 1,2 GiB. Encerrando esta geração.", flush=True)
                os._exit(3)

    threading.Thread(target=vigiar, daemon=True).start()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    argumento_roteiro(parser)
    parser.add_argument("--ref", type=Path, required=True)
    parser.add_argument("--ref-text", type=Path, required=True)
    parser.add_argument("--modelo", default=MODELO_PADRAO, help="ID já em cache ou pasta local")
    parser.add_argument("--cache", type=Path, default=Path(".cache/hf"))
    parser.add_argument("--frase", help="gera somente este ID")
    parser.add_argument("--threads", type=int, default=6)
    parser.add_argument("--decode-chunk", type=int, default=50)
    parser.add_argument("--max-new-tokens", type=int, default=900)
    args = parser.parse_args()
    if min(args.threads, args.decode_chunk, args.max_new_tokens) < 1:
        parser.error("Threads, bloco e limite de tokens devem ser positivos.")
    frases = [f for f in carregar_roteiro(args.roteiro) if args.frase in (None, f["id"])]
    if not frases:
        parser.error("Frase desconhecida.")
    if not args.ref.is_file():
        parser.error("Informe um WAV de referência local.")
    referencia = args.ref_text.read_text(encoding="utf-8-sig").strip()
    if not referencia:
        parser.error("Transcrição da referência vazia.")
    destino = args.trabalho / "tomadas"
    pendentes = [
        (frase, semente, destino / f"{nome}.wav")
        for frase in frases
        for semente, nome in zip(frase["sementes"], nomes_tomadas(frase))
        if not (destino / f"{nome}.wav").exists()
    ]
    if not pendentes:
        print("As tomadas deste roteiro já existem. Use outra pasta para mudar o modelo ou a referência.")
        return
    os.environ["HF_HOME"] = str(args.cache.resolve())
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    proteger_memoria(args.modelo)

    import numpy as np
    import soundfile as sf
    import torch
    import transformers.modeling_utils as modeling_utils
    from huggingface_hub import snapshot_download
    from qwen_tts import Qwen3TTSModel
    from qwen_tts.inference.qwen3_tts_tokenizer import Qwen3TTSTokenizer

    audio_ref, taxa_ref = sf.read(args.ref, dtype="float32", always_2d=True)
    if not audio_ref.size or not np.isfinite(audio_ref).all():
        raise ValueError("A referência está vazia ou tem amostras inválidas.")
    audio_ref = audio_ref.mean(axis=1)
    torch.set_num_threads(args.threads)
    # Adaptações da pilha histórica de Windows, fixada no guia de instalação.
    modeling_utils.caching_allocator_warmup = lambda *args, **kwargs: None
    carregar_codec = Qwen3TTSTokenizer.from_pretrained

    def carregar_codec_cpu(_classe, pasta, *posicionais, **opcoes):
        opcoes.update(device_map="cpu", dtype=torch.float32)
        return carregar_codec(pasta, *posicionais, **opcoes)

    Qwen3TTSTokenizer.from_pretrained = classmethod(carregar_codec_cpu)

    pasta = Path(args.modelo)
    snapshot = str(pasta.resolve()) if pasta.is_dir() else snapshot_download(
        args.modelo, local_files_only=True
    )
    inicio = time.monotonic()
    modelo = Qwen3TTSModel.from_pretrained(snapshot, device_map="cpu", dtype=torch.bfloat16)
    print(f"Modelo em CPU/bfloat16. Carga: {time.monotonic() - inicio:.1f} s.", flush=True)
    decoder = modelo.model.speech_tokenizer.model.decoder
    decodificar = decoder.chunked_decode

    def por_blocos(codes, chunk_size=300, left_context_size=25):
        return decodificar(codes, args.decode_chunk, left_context_size)

    decoder.chunked_decode = por_blocos
    prompt = modelo.create_voice_clone_prompt(ref_audio=(audio_ref, taxa_ref), ref_text=referencia)
    destino.mkdir(parents=True, exist_ok=True)
    for frase, semente, caminho in pendentes:
        random.seed(semente)
        np.random.seed(semente)
        torch.manual_seed(semente)
        inicio = time.monotonic()
        ondas, taxa = modelo.generate_voice_clone(
            text=frase["fala"], language=frase.get("idioma", "Portuguese"),
            voice_clone_prompt=prompt, max_new_tokens=args.max_new_tokens,
        )
        segundos = time.monotonic() - inicio
        onda = np.asarray(ondas[0], dtype=np.float32).reshape(-1)
        if not onda.size or not np.isfinite(onda).all():
            raise ValueError(f"Saída vazia ou inválida em {caminho.name}.")
        with caminho.with_suffix(".parcial").open("xb") as arquivo:
            sf.write(arquivo, np.clip(onda, -1, 1), taxa, format="WAV", subtype="PCM_16")
        caminho.with_suffix(".parcial").rename(caminho)
        duracao = onda.size / taxa
        print(json.dumps({"tomada": caminho.stem, "semente": semente, "audio_s": round(duracao, 2),
                          "geracao_s": round(segundos, 2), "geracao_por_audio": round(segundos / duracao, 2),
                          "taxa_hz": taxa, "possivel_truncamento": round(duracao * 12) >= args.max_new_tokens - 2},
                         ensure_ascii=False), flush=True)


if __name__ == "__main__":
    principal(main)
