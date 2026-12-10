# Erros e testes que falharam

## Carga, memória e instalação

### 🟢 Para quem está começando

A placa de vídeo parecia ter espaço, mas o Windows não conseguia reservar a memória que o programa precisava. O caminho que funcionou foi usar o processador. Em outro dia, a instalação de um jogo ocupou memória e a geração travou. Rode uma coisa pesada por vez e comece por uma única frase.

### 🔵 Para quem é da área

| Sintoma observado | O que a equipe fez |
|---|---|
| Dois `Windows fatal exception: access violation` durante a carga via GPU | Conferiu a leitura dos pesos Safetensors e separou a memória de vídeo do orçamento de commit. Na GTX 1660 com WDDM e pagefile fixo em 24 GB, a carga estourou o commit. Desativou o warmup do alocador, deixou o codec em CPU/float32 e validou a geração em CPU/bfloat16. |
| `OfflineModeIsEnabled` apesar dos pesos em cache | A resolução do processador pelo ID acionava consulta ao Hub. Resolveu o snapshot local com `local_files_only=True` e passou a pasta para `from_pretrained`. |
| Avisos de SoX e flash-attn | Conferiu o código de saída e o WAV. Os avisos apareceram em execuções CPU que terminaram. |
| Geração ficou parada com instalador ocupando perto de 9 GB | Passou a conferir a RAM e o commit, rodar uma geração por vez e decodificar em blocos menores. O vigia protege o Windows quando o commit livre cai abaixo de 1,2 GiB. |
| Pico de RAM implausível no A/B | O PID observado era o lançador do venv. A captura passou a seguir o processo filho real e registrar `PeakWorkingSetSize` e `PeakPagefileUsage`. A primeira chamada foi repetida para corrigir a medição. |
| Relatório falhava quando o caminho de saída era absoluto | Separou o nome base do caminho no relatório histórico. A versão pública usa IDs e uma pasta de trabalho configurável. |
| Acentos viraram `?` ao passar Python via pipe do PowerShell | Salvou a transcrição em UTF-8 e refez as duas tomadas da referência brava. Os scripts públicos leem arquivos UTF-8 com ou sem BOM. |

## Pronúncia, tom e cortes

### 🟢 Para quem está começando

Uma tomada pode passar no teste de leitura automática mesmo com um som estranho. O caso de “resto” mostrou isso. Quando houver dúvida, escute o começo e o fim com atenção. Experimente outra tomada antes de tentar salvar a mesma com filtros.

### 🔵 Para quem é da área

| Tentativa | Resultado e encaminhamento |
|---|---|
| Primeira referência, mais aguda | Rejeição do som inicial. A nova referência v2 trouxe F0 mais próxima da voz real. |
| Texto inglês em grafia comum ou `language=Auto` | A pronúncia de marca continuou variando. Usamos grafia fonética por frase nas tomadas que melhoraram e mantivemos a legenda na escrita convencional. |
| Aplicar a fonética aprovada de uma palavra curta a uma frase longa | Houve caso em que a palavra saiu bem sozinha e voltou a sair errada dentro da frase. Duas ou três sementes do trecho em contexto deram opções de seleção. |
| Sons substituídos pelo modelo e pelo transcritor | “Claude” apareceu como “Claudio” e “pro” como “para o”. Noutro vídeo, “webhook” apareceu como “Ébico” e “IA” como “Yaa”. Ajustou-se a grafia ou o texto falado. O Whisper também alternou “pra” e “para” e usou algarismos. Uma frase voltou a falhar com música no MP4 e passou após trocar para a semente 555. |
| Novas referências com tons, cosseno e WER promissores | Gilson reprovou de ouvido. A v2 ficou como referência. Cosseno de embeddings e WER servem para triagem e não medem naturalidade ou emoção. |
| Corte usando só o instante estimado da palavra pelo Whisper | Os tempos podiam incluir silêncio antes da fala ou deixar de fora o final. Passamos a conferir energia, pausas e o áudio recortado. |
| “Resto” transcrito, com vogal final sem sustentação | Geramos a palavra com contexto depois dela. Aproveitamos a cauda com a vogal, fizemos fade e conferimos o espectrograma. A naturalidade da emenda ficou para a escuta. |

## Volume e mixagem

### 🟢 Para quem está começando

Se você dá o mesmo volume a duas vozes, fica mais fácil escolher pela interpretação. Depois de pôr a música e salvar em MP4, escute e confira de novo. A compressão do arquivo e a música podem fazer uma palavra sumir.

### 🔵 Para quem é da área

- O bruto inicial ficou perto de −23 LUFS. Nos A/B, a meta era −16 LUFS e a loudness foi medida no MP3 final.
- No teste de tons, a normalização em duas passagens com teto de pico deixou uma tomada alta em −20,4 LUFS. O MP3 ainda perdeu cerca de 0,4–0,5 LU em relação ao WAV em várias tomadas. A equipe ajustou o WAV com ganho e limitador sobreamostrado e compensou a codificação com nova medição. No A/B de modelos, os MP3 finais saíram dos WAVs sem perdas, com −15,99 e −16,00 LUFS. Repetir a codificação a partir do WAV evita acumular perdas.
- Num teste com trilha, a transcrição final passou a errar marcas que saíam melhor no WAV. A equipe baixou a trilha durante a voz e retranscreveu o arquivo exportado. Também há projetos em que a solução foi trocar a semente.
- `avaliar.py` histórico media sinal e transcrevia, com contagem de palavras de um texto fixo. O cosseno exigiu um script separado. A versão pública calcula ritmo pelas palavras reconhecidas no arquivo e WER pela legenda da frase.
