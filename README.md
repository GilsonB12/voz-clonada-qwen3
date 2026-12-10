# Voz clonada com Qwen3-TTS

Do primeiro teste, que saiu mais agudo do que Gilson queria, até a voz que ele escolheu para suas narrações. Este repositório reúne o método, os testes que falharam e scripts genéricos que rodam localmente com a sua própria gravação.

## O que dá para fazer

### 🟢 Para quem está começando

Grave alguns segundos da sua voz e escreva exatamente o que falou. O Qwen aprende, para aquela geração, como a fala soa e lê um texto novo com características da gravação. É como mostrar a um locutor um exemplo antes de entregar o roteiro. Você pode refazer uma frase, escolher a melhor tomada e montar uma narração.

### 🔵 Para quem é da área

O fluxo usa clonagem zero-shot com os checkpoints Base 12Hz e referência WAV + transcrição. O nome 12Hz se refere à cadência dos códigos de áudio. Os WAVs das tomadas históricas saíram em 24 kHz. O trabalho foi ajuste de referência e entrada, amostragem por sementes, seleção, tratamento e edição. O teste paralelo de conversão com RVC ficou sem veredito.

## Como a voz ficou

### 🟢 Para quem está começando

A primeira gravação de exemplo puxava a voz para o agudo. A segunda trouxe um tom mais próximo do jeito de falar do Gilson. Escrever certas palavras como a gente pronuncia ajudou. Em dezembro, ele escolheu o modelo maior sem saber qual era, mesmo levando mais tempo. Também achou piores as novas gravações feitas em vários tons, embora o computador tivesse dado boas notas a algumas.

### 🔵 Para quem é da área

A v2 gerou falas perto de 120 Hz de F0, ante cerca de 124 Hz na voz real registrada, e ~175 palavras/min. Em 12/11/2026, Gilson preferiu v2 + fonética. Em 08/12/2026, preferiu 1.7B-Base ao 0.6B-Base com a mesma referência v2 e cinco frases. Usamos a v2, grafia por frase e 1.7B como ponto de partida. A preferência é do Gilson e vale para essas tomadas. [História e resultados](docs/COMO_MELHORAMOS_A_VOZ.md)

## Em que máquina rodou

### 🟢 Para quem está começando

Rodou no Windows 11 Pro, num Ryzen 5 9600X com 16 GB de RAM. A máquina tinha uma GTX 1660 de 6 GB, mas o Qwen terminou os testes no processador. No comparativo direto, 10 segundos de voz levariam cerca de 70 segundos no modelo menor e 178 no maior, antes do tempo de carregar o modelo.

### 🔵 Para quem é da área

Windows x64, RAM em canal único, SSD NVMe no sistema e cache histórico em HD. Talker em CPU/bfloat16 e codec em CPU/float32. Python 3.14.0. Medições históricas dependem da frase e da sessão.

| Medição | Tempo de geração por segundo de áudio | Pico de RAM / commit do processo |
|---|---:|---:|
| 0.6B, primeiras tomadas (11/11) | 4,4 s (62,7 s para 14,24 s e 57,1 s para 13,12 s) | Pico de cerca de 6 GB nas anotações de operação |
| 0.6B, medição posterior (30/11) | ~3,6 s | — |
| 0.6B, A/B de 08/12 | 7,00 s | 3,29 / 5,22 GiB |
| 1.7B, mesmo A/B | 17,81 s | 5,08 / 9,04 GiB |

A tabela do A/B divide o tempo total de geração pela duração total bruta e exclui carga e intervalos. Commit é memória comprometida. [Instalação e reprodução](docs/INSTALACAO.md)

## Guias e scripts

### 🟢 Para quem está começando

1. [Instale as ferramentas e faça a primeira frase](docs/INSTALACAO.md).
2. [Grave a sua referência](docs/COMO_GRAVAR_A_REFERENCIA.md).
3. [Gere, ouça, escolha e monte a narração](docs/COMO_TRABALHAMOS.md).

### 🔵 Para quem é da área

- [Histórico de referência, pronúncia, sementes, modelo e alinhamento](docs/COMO_MELHORAMOS_A_VOZ.md).
- [Falhas e diagnóstico](docs/ERROS_E_TESTES_QUE_FALHARAM.md).
- [Scripts](scripts/) e [roteiro genérico](scripts/exemplo_roteiro.json). O roteiro separa a escrita da legenda da entrada fonética. Os caminhos do cache, da referência e do trabalho são configuráveis.

## Uso responsável e créditos

### 🟢 Para quem está começando

Clone somente a sua voz ou uma voz que você tem permissão explícita para usar. Combine o uso com a pessoa e identifique a fala sintética quando ela puder induzir o público a erro. Guarde as referências e as tomadas em uma pasta privada.

### 🔵 Para quem é da área

O código e a documentação deste projeto estão sob a [licença MIT](LICENSE), © 2026 Gilson Bezerra. Qwen3-TTS é da equipe Qwen, da Alibaba Cloud, sob Apache-2.0. Obtenha os pesos no Hugging Face e consulte os termos de cada dependência. O projeto usa faster-whisper/SYSTRAN para transcrição e FFmpeg para o processamento de áudio. [Qwen3-TTS e licença](https://github.com/QwenLM/Qwen3-TTS/blob/main/LICENSE) · [0.6B-Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base) · [1.7B-Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base) · [faster-whisper](https://github.com/SYSTRAN/faster-whisper) · [FFmpeg](https://ffmpeg.org/)
