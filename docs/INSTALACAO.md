# Instalação no Windows

## Máquina, espaço e versões

### 🟢 Para quem está começando

Use o PowerShell aberto na raiz da cópia local deste projeto. Um ambiente virtual é uma caixa separada para os pacotes Python do projeto. Primeiro baixe os programas e os modelos. Depois a voz pode ser gerada e transcrita localmente, sem mandar o áudio para um serviço externo.

Com 16 GB de RAM, teste uma frase curta por vez. Feche renderizadores e instalações pesadas antes de começar. O modelo pequeno é o primeiro teste mais rápido. Escolha o maior depois que a primeira frase funcionar.

### 🔵 Para quem é da área

Máquina histórica: Windows 11 Pro x64, Ryzen 5 9600X, 16 GB de RAM em canal único, GTX 1660 6 GB e pagefile de 24 GB. O caminho aprovado para o Qwen foi CPU, com o talker em bfloat16 e o codec em float32. O Whisper de avaliação rodou separado, em CPU/int8.

A instalação de novembro usava Python 3.14.0 e um venv isolado com exceção de um arquivo `.pth` que tornava visível o PyTorch já instalado no perfil do Windows. A pilha inspecionada tinha `torch 2.11.0+cu128`, `torchaudio 2.11.1+cpu`, `qwen-tts 0.1.1`, `transformers 4.57.3`, `accelerate 1.12.0`, `numpy 2.4.1`, `soundfile 0.14.0`, `huggingface-hub 0.36.2` e `safetensors 0.7.0`. A avaliação usava o Python 3.14 do sistema com `faster-whisper 1.2.1` e `ctranslate2 4.8.2`. O FFmpeg local era 6.1 full. O histórico comprova o ambiente e o download por `snapshot_download`. A sequência abaixo recria o ambiente com wheels correspondentes de torch e torchaudio e sem depender do perfil pessoal. A linha original completa de instalação e a resolução integral das dependências não ficaram registradas.

| Item | Espaço observado ou estimado |
|---|---:|
| 0.6B completo no cache | 2,52 GB decimais (~2,34 GiB) |
| 1.7B completo no cache | 4,54 GB (~4,23 GiB) |
| Dois modelos juntos | 7,06 GB (~6,58 GiB) |
| Venv histórico e cache do pip | ~0,58 GB e ~0,15 GB, com PyTorch instalado fora do venv |
| Whisper large-v3 no formato CTranslate2 | 3,09 GB para os pesos |
| Folga sugerida para instalar ambos, Whisper, wheels e temporários | 25 GB livres |

No A/B, o pico de RAM/commit foi de 3,29/5,22 GiB no 0.6B e 5,08/9,04 GiB no 1.7B. O script público checa RAM/commit livres de 3/6 GiB para 0.6B e 5/10 GiB para 1.7B no início no Windows. Também monitora o commit durante a geração e encerra o próprio processo abaixo de 1,2 GiB. O pico varia com o texto, o codec e a sessão.

## 1. Preparar as ferramentas

### 🟢 Para quem está começando

Instale o Python 3.14.0 de 64 bits. Instale ou extraia o FFmpeg para Windows e adicione a pasta com `ffmpeg.exe` e `ffprobe.exe` ao PATH. Abra outro PowerShell e confira se aparecem as versões. [Python 3.14.0](https://www.python.org/downloads/release/python-3140/) · [FFmpeg para Windows](https://ffmpeg.org/download.html#build-windows)

```powershell
py -3.14 --version
ffmpeg -version
ffprobe -version
```

### 🔵 Para quem é da área

Na raiz do projeto, crie dois ambientes. O primeiro carrega o Qwen e o segundo avalia com Whisper. Os comandos instalam dependências de rede e usam caminhos relativos. O pareamento indicado abaixo usa PyTorch e TorchAudio 2.11.0 com wheels Windows x64 do mesmo canal. Mesmo com wheels CUDA, a inferência do Qwen aqui é na CPU. [Wheels oficiais do PyTorch](https://download.pytorch.org/whl/cu128/torch/) · [Wheels oficiais do TorchAudio](https://download.pytorch.org/whl/cu128/torchaudio/)

```powershell
py -3.14 -m venv .venv-qwen
py -3.14 -m venv .venv-whisper
$qwen = ".\.venv-qwen\Scripts\python.exe"
$whisper = ".\.venv-whisper\Scripts\python.exe"
$env:PIP_CACHE_DIR = Join-Path (Get-Location) ".cache/pip"

& $qwen -m pip install --index-url https://download.pytorch.org/whl/cu128 "torch==2.11.0" "torchaudio==2.11.0"
& $qwen -m pip install "qwen-tts==0.1.1" "transformers==4.57.3" "accelerate==1.12.0" "huggingface-hub==0.36.2" "safetensors==0.7.0" "numpy==2.4.1" "soundfile==0.14.0"
& $whisper -m pip install "faster-whisper==1.2.1" "ctranslate2==4.8.2" "huggingface-hub==0.36.2"
& $qwen -m pip check
& $whisper -m pip check
& $qwen -c "import torch, torchaudio; from qwen_tts import Qwen3TTSModel; print(torch.__version__, torchaudio.__version__)"
& $whisper -c "from faster_whisper import WhisperModel; print('Whisper disponível')"
```

Espere `No broken requirements found` nas verificações do pip. Na configuração histórica, os avisos sobre SoX e flash-attn apareceram mesmo em gerações concluídas. Em caso de erro de DLL, confira a arquitetura e o par torch/torchaudio antes de investigar o modelo. Use o Python do venv com `-m pip`. Se mudar o ambiente virtual de pasta, recrie-o na pasta nova.

## 2. Baixar os pesos

### 🟢 Para quem está começando

Baixe o 0.6B para o primeiro teste e o 1.7B para comparar depois. Esses são os modelos que usam uma gravação como referência. O Whisper é um terceiro download, usado para escrever o que foi falado.

### 🔵 Para quem é da área

Os snapshots oficiais Base incluem o tokenizer de fala. O download guarda o snapshot integral no cache local e imprime a pasta. O histórico do 0.6B comparou o SHA-256 do tokenizer embutido ao distribuído separadamente. Use **Base** nos comandos de clonagem. [0.6B-Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-0.6B-Base) · [1.7B-Base](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-Base) · [Whisper large-v3 para CTranslate2](https://huggingface.co/Systran/faster-whisper-large-v3)

```powershell
$env:HF_HOME = Join-Path (Get-Location) ".cache/hf"
$env:HF_HUB_OFFLINE = "0"
& $qwen -c "from huggingface_hub import snapshot_download; print(snapshot_download('Qwen/Qwen3-TTS-12Hz-0.6B-Base'))"
# Opcional no primeiro teste
& $qwen -c "from huggingface_hub import snapshot_download; print(snapshot_download('Qwen/Qwen3-TTS-12Hz-1.7B-Base'))"
& $whisper -c "from huggingface_hub import snapshot_download; print(snapshot_download('Systran/faster-whisper-large-v3'))"
$env:HF_HUB_OFFLINE = "1"
```

Em Windows sem suporte a links simbólicos, o cache pode duplicar arquivos. Confira o espaço livre depois do download. O gerador resolve o ID para um snapshot local antes de chamar `from_pretrained`. Uma pasta de snapshot já baixada também funciona em `--modelo`. Passe `--cache` se usar outro diretório. Para fixar a versão dos pesos em uma comparação, registre a revisão do snapshot e use a mesma pasta nas repetições.

## 3. Gerar uma frase

### 🟢 Para quem está começando

Prepare sua gravação em `privado/ref.wav` e o texto falado em `privado/ref.txt`. Use os nomes de exemplo ou ajuste os caminhos no comando. Abra o WAV de saída e ouça as duas tomadas antes de produzir o roteiro todo. [Como gravar a referência](COMO_GRAVAR_A_REFERENCIA.md)

```powershell
& $qwen scripts/gerar.py --roteiro scripts/exemplo_roteiro.json --frase abertura --ref privado/ref.wav --ref-text privado/ref.txt --trabalho privado/teste-06b --modelo Qwen/Qwen3-TTS-12Hz-0.6B-Base
```

### 🔵 Para quem é da área

A saída mostra RAM e commit no Windows, tempo de carga e uma linha JSON por tomada com semente, duração, tempo de geração, taxa de amostragem e um indicador de truncamento. Devem aparecer dois WAVs em `privado/teste-06b/tomadas/`. O padrão sem `--modelo` é 1.7B. Use um diretório de trabalho por combinação de modelo, referência e versão de roteiro. O gerador pula WAVs existentes para retomar o lote.

A adaptação desliga o aquecimento do alocador e força o codec na CPU/float32. O padrão do script histórico passou a 50 quadros por bloco. `--decode-chunk 100` é uma configuração histórica leve em relação ao padrão de 300 do pacote. Para reduzir o pico do codec em relação a 100, volte a 50 ou teste um número menor. O limite de 900 tokens equivale a aproximadamente 75 s brutos. Para frases que encostam no limite, confira o final e divida o texto.

Se o cache falhar no modo offline, confirme o ID e o diretório do passo 2. Se o Windows acusar falta de memória, rode um modelo por vez e confira a aba Memória no Gerenciador de Tarefas. Se uma geração for interrompida e sobrar um arquivo `.parcial`, use outra pasta de trabalho ou mova esse intermediário para fora antes de repetir. [Mais falhas e diagnóstico](ERROS_E_TESTES_QUE_FALHARAM.md)

## Validação da cópia pública em 10/12/2026

### 🟢 Para quem está começando

O caminho da geração à faixa final passou com um sinal artificial no lugar de uma gravação pessoal. Esse teste conferiu os programas e os arquivos gerados. A semelhança e a naturalidade de uma voz real dependem de escuta.

### 🔵 Para quem é da área

Os seis scripts passaram no `py_compile`. Com o ambiente e caches existentes, o Qwen 0.6B gerou 2,96 s a 24 kHz em 31,79 s, com semente 1234. O large-v3 retornou WER de 0% na frase genérica. O teste confirmou que a montagem recusa uma escolha sem aprovação. Após liberar a montagem do sinal de teste, o WAV passou na decodificação e mediu −16,0 LUFS e −3,6 dBTP. O 1.7B tem medições do A/B histórico e ficou sem novo teste na cópia pública, com aproximadamente 4 GiB de RAM livres nessa sessão. Uma instalação limpa com a sequência acima continua sem validação integral.
