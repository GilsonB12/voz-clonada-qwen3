# Como trabalhamos

## 1. Roteiro e tomadas

### 🟢 Para quem está começando

Defina qual voz vai usar e como deve soar. Escreva frases curtas que você conseguiria ler em voz alta. No roteiro, escreva o texto que o público vai ler e, quando precisar, uma versão que ajude o Qwen a pronunciar. Faça primeiro uma amostra. Se uma palavra sair mal, gere de novo só aquela frase.

### 🔵 Para quem é da área

O [roteiro genérico](../scripts/exemplo_roteiro.json) tem `id`, `legenda`, `fala` e `sementes`, com `idioma` opcional. Um take é salvo por frase e semente. Mantenha o ID e a legenda ao variar a grafia de síntese. Compare grafias em diretórios diferentes. Use a mesma referência, modelo e semente ao isolar o efeito de uma grafia. Para frases difíceis, procure duas ou três sementes com a mesma entrada. A semente controla parte da amostragem e não promete WAV idêntico entre plataformas e versões.

Depois de aprovar a amostra do [guia de instalação](INSTALACAO.md), gere o roteiro todo. Os caminhos abaixo usam a referência privada de exemplo e o 1.7B já baixado.

```powershell
$qwen = ".\.venv-qwen\Scripts\python.exe"
$whisper = ".\.venv-whisper\Scripts\python.exe"
$roteiro = "scripts/exemplo_roteiro.json"
$trabalho = "privado/producao-17b"

& $qwen scripts/gerar.py --roteiro $roteiro --ref privado/ref.wav --ref-text privado/ref.txt --trabalho $trabalho
```

## 2. Conferência e escolha

### 🟢 Para quem está começando

O Whisper escreve o que entendeu e ajuda a achar as tomadas que merecem ser ouvidas primeiro. Ouça as candidatas com o volume parecido e escolha pela pronúncia, ritmo e naturalidade. Gilson aprovava a própria voz e a interpretação. O assistente organizava, media, propunha tomadas e refazia trechos.

### 🔵 Para quem é da área

Avalie a fala com large-v3 CPU/int8, idioma PT, sem dica de marca, com timestamps por palavra. O script público calcula WER como substituições + inserções + deleções, dividido pelas palavras da legenda. Ele ignora caixa, acentos e pontuação. Diferenças como “3D” e “três dê” podem aumentar o WER mesmo quando a fala está correta. Nos projetos internos havia aliases controlados para números e grafias conhecidas. Nos testes de timbre, cosseno é um indicador complementar. O encoder do próprio Qwen e a referência usada no gerador tornam essa comparação dependente do sistema.

```powershell
& $whisper scripts/avaliar.py --roteiro $roteiro --trabalho $trabalho
& $whisper scripts/escolher.py --roteiro $roteiro --avaliacao "$trabalho/avaliacao.json" --saida "$trabalho/escolhas.json"
```

Otimize a escolha depois de ouvir. Em `escolhas.json`, troque `tomada` se preferir uma alternativa e coloque `"aprovada": true` em cada item aprovado. A triagem usa o menor WER e, em empate, a ordem do roteiro. Na rotina de produção, conferíamos também marcas, palavras cortadas e a diferença entre transcrição bruta e recortada. Uma frase reconhecida com WER baixo ainda pode ter a vogal final pouco clara.

## 3. Tratamento e montagem

### 🟢 Para quem está começando

Corte sobras de silêncio, encurte pausas que deixam a fala arrastada e dê espaço entre frases. Se a voz ficar lenta, acelere um pouco só onde precisa. Ouça o começo e o fim depois de cada corte. Um fade bem curto deixa a passagem para o silêncio mais suave.

### 🔵 Para quem é da área

O script público processa em mono/48 kHz. Encurta pausas detectadas abaixo de −45 dBFS a partir de 0,12 s quando excedem `pausa_max_s`. Em seguida aplica high-pass a 80 Hz, atenuação de 2 dB em 6,5 kHz, compressão 2,5:1 a −24 dB e fades curtos. O padrão de velocidade é 1,0. Nas frases lentas, ajuste `tempo` para algo entre 1,08 e 1,16 e confira no ouvido. O script abre 0,40 s entre tomadas por padrão. Os projetos originais tinham margens próprias, como 0,20 s dentro de um capítulo e 0,42 s entre capítulos em um reel e pelo menos 0,40 s no exemplo do vídeo da cadeira. A montagem pública aplica loudnorm em duas passagens e mede o WAV entregue.

```powershell
& $whisper scripts/tratar.py --escolhas "$trabalho/escolhas.json" --trabalho $trabalho --saida "$trabalho/narracao.wav" --lufs -16 --pico -2.5
```

O alvo de LUFS e o true peak precisam ser medidos depois de processar. Uma faixa muito curta ou com picos fortes pode ficar abaixo do alvo. Para reavaliar uma rodada com o mesmo nome, use outro arquivo `--saida` em cada comando que grava JSON ou WAV.

## 4. Mixagem, alinhamento e conferência final

### 🟢 Para quem está começando

Coloque a voz na frente da música. Diminua a trilha quando alguém estiver falando. Depois exporte, abra o vídeo e confira se dá para entender cada palavra. Se a boca já estiver no vídeo, use as pausas e as palavras mais visíveis para encaixar a voz. Veja e ouça a montagem final.

### 🔵 Para quem é da área

- Na mixagem dos reels, a trilha abaixava durante a fala. A entrega histórica de vídeo visava −14 LUFS e true peak até −1,5 dBTP após o AAC. O WAV ficava com folga, na faixa de −2,5 dBTP, porque o pico pode subir ao codificar. A meta de −16 LUFS do script público atende à prévia ou ao A/B. Meça a mix completa para a entrega.
- No vídeo da cadeira, as falas tinham inícios-alvo por cena. Cada início real era o maior entre esse alvo e o fim da fala anterior mais 0,40 s. Os tempos de palavra vieram da retranscrição da fala tratada. Quando o texto ou a contagem divergiam, o código estimava posições pela largura das palavras. Use esses pontos estimados como marcação visual sujeita a conferência.
- Para boca já gravada, guarde janelas-alvo e alinhe pela energia no princípio das falas e pelos tempos das palavras no interior. Esticar regiões com sobreposição de janelas preserva a altura. Inspecione a duração, os cortes, o sinc e a voz ouvida. A montagem pública oferece tratamento e sequenciamento. O alinhamento fino do caso Gemini está descrito no [histórico](COMO_MELHORAMOS_A_VOZ.md).
- Decodifique a exportação, confirme a duração e meça o áudio codificado. Reavalie pelo Whisper depois de mixar. Confira de ouvido música, pronúncia e interpretação e veja a boca no vídeo.

```powershell
ffprobe -v error -show_entries stream=codec_name,codec_type,duration "privado/video_final.mp4"
ffmpeg -hide_banner -v error -xerror -i "privado/video_final.mp4" -f null -
ffmpeg -hide_banner -nostats -i "privado/video_final.mp4" -vn -af "ebur128=peak=true" -f null -
```

Se houver vídeo e narração com o tempo já acertado, a troca de faixa pode copiar a imagem sem recodificar.

```powershell
ffmpeg -n -i "privado/video.mp4" -i "$trabalho/narracao.wav" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 192k "privado/video_com_voz.mp4"
```

Esse comando usa a voz como única faixa. Prepare a mixagem antes dele se quiser manter música ou ambiência.
