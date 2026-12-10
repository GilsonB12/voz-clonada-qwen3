# Como gravar a referência

## Prepare a gravação

### 🟢 Para quem está começando

Grave a própria voz ou a de alguém que autorizou esse uso. Escolha um lugar silencioso, mantenha a distância do microfone e fale como falaria no vídeo. Faça uma pausa antes e depois. Grave algumas vezes e guarde uma versão sem música, eco, filtros fortes ou interrupções.

Exemplo genérico para ler:

> Hoje cedo, eu organizei as minhas anotações. Agora vou mostrar como separei as tarefas em três partes. Primeiro o que dá para fazer já, depois o que precisa de mais tempo.

Se quiser uma voz calma, leia desse jeito. Faça outro arquivo para uma leitura animada. No teste histórico, gravar vários tons foi ideia do Gilson. As novas referências perderam para a v2 na escuta dele. Teste com a mesma frase e em volume parecido antes de trocar sua referência principal.

### 🔵 Para quem é da área

A v2 veio do segundo de quatro blocos de uma gravação de 52 s. Procuramos um trecho contínuo de 10–15 s, com fala limpa e representativa, sem sibilância excessiva, clipping, passagem de veículo ou mudança de distância. O protocolo de 08/12 trabalhou com 9–15 s e margens de aproximadamente 0,2 s. Se usar marcas ou palavras em outra língua no roteiro, inclua algumas naturalmente na gravação e avalie a pronúncia do resultado caso a caso.

## Corte e transcreva

### 🟢 Para quem está começando

Escolha um trecho que comece e termine em pausa. Salve o som e escreva tudo o que de fato saiu no trecho. Se você disse “tô”, escreva “tô”. Escute junto com a transcrição e confira se o começo e o fim estão inteiros.

### 🔵 Para quem é da área

Preserve o bruto. A receita histórica converteu cópias para WAV mono PCM16 a 24 kHz. Use a energia para localizar a pausa e timestamps do Whisper como apoio. Durações e nomes do comando são ilustrativos. Grave o TXT em UTF-8 e mantenha WAV e TXT na área privada.

```powershell
ffmpeg -n -i "privado/gravacao.m4a" -ss 2.0 -t 12.0 -ac 1 -ar 24000 -c:a pcm_s16le "privado/ref.wav"
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,duration "privado/ref.wav"
```

Em 08/12, testamos uma cópia com passa-altas em 75 Hz e redução de ruído de 6 dB. A geração daquele lote usou os brutos. Se quiser comparar filtros, teste as versões com o mesmo texto e a mesma semente e revise de ouvido, com atenção ao timbre metálico e às consoantes. O TXT da referência descreve a leitura real, inclusive contrações. A grafia fonética fica no campo `fala` da geração.
