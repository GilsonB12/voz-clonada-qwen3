# Como melhoramos a voz

## 11–12/11/2026 · Do padrão agudo à referência v2

### 🟢 Para quem está começando

A primeira voz clonada não agradou ao Gilson. Estava mais aguda e saía com palavras de tecnologia faladas de um jeito diferente do que ele queria. O primeiro exemplo vinha de uma gravação que já existia. Gilson gravou uma leitura nova em quatro blocos, com 52 s no total. Escolhemos o segundo bloco, em que ele falava as marcas do jeito dele. O resultado ficou mais grave. Na comparação das tomadas, ele disse que a versão com grafia fonética foi a melhor.

### 🔵 Para quem é da área

O primeiro Qwen3 0.6B-Base gerou 14,24 s em 62,7 s e 13,12 s em 57,1 s, com sementes 1234 e 4321. O texto cotidiano saiu legível pelo Whisper, que chegou a escrever “Aging” para HeyGen. O nível bruto ficou perto de −23 LUFS. Com a v2, a F0 mediana ficou perto de 120 Hz, contra aproximadamente 124 Hz na voz real medida. O ritmo estimado foi ~175 palavras/min. As duas tomadas v2 documentadas tiveram 8,88 s em 46,9 s com entrada normal e 8,64 s em 25,6 s com fonética, na mesma semente 1234. São tempos dessas tomadas, com textos diferentes na entrada.

Gilson explicitou que queria “Ráiper Frêims” onde a primeira voz dizia algo como “iper freimes”. Nos três testes com a referência antiga, usamos a semente 1234. A primeira tomada, em português, usou “Ráiper Frêims”, “Rêi Djén” e “Clód Côud” (10,40 s). A segunda usou “Raiper Freimes”, “Rei Djen” e “Clód Côde” (12,16 s). A terceira usou a escrita normal com idioma Auto (10,64 s). Auto não resolveu a pronúncia. A comparação usou Whisper sem dica, em português e em inglês, além de nível e duração. Com a referência v2, o teste normal e o fonético foram refeitos. A aprovação de Gilson foi para a combinação v2 + fonética.

| Texto da legenda | Entrada testada ou praticada | Resultado registrado |
|---|---|---|
| HyperFrames | Ráiper Frêims | Preferência de pronúncia indicada por Gilson, usada na tomada aprovada |
| HeyGen | Rêi Djén | A grafia fonética entrou na tomada aprovada |
| Claude Code | Clód Côud ou grafia normal | A tomada aprovada usou fonética. O assistente levantou a hipótese de a escrita normal resolver “cud”, sem confirmação de ouvido |
| Claude sozinho | Clód | “Claude” virou “Claudio” em duas sementes. “Clód” resolveu na verificação daquele trecho |
| IA, 3D, pixel, codecs, Codex | i-á, três dê, píxel, Códecs, Códex | Grafias usadas nos projetos. Para “codecs”, preferiu-se “Códecs” a “Côdecs” |

## 24–25/11/2026 · Ritmo e várias tomadas

### 🟢 Para quem está começando

Uma frase com número ou pausa podia sair arrastada, enquanto outra disparava. Passamos a gerar e montar uma frase por vez. Quando a palavra difícil saía torta, refazíamos só aquele trecho. O Whisper ajudava a encontrar as candidatas. Quem ouvia decidia se a fala soava bem.

### 🔵 Para quem é da área

Frases com números ou pausas chegavam a ~175 palavras/min e algumas curtas a ~240. Encurtamos pausas internas para cerca de 0,28 s e usamos `atempo` de 1,08 a 1,16 nas frases que pediam aceleração. Em uma narração de novembro, o ritmo medido passou de 161 a 180 palavras/min, com F0 igualada em torno de 133 Hz. A aceleração por `atempo` preserva a altura melhor que mudar a taxa de reprodução.

Um ensaio longo teve 50 tomadas, 13,7 minutos de áudio e 39 minutos de geração na CPU. Numa palavra técnica, a grafia fonética funcionou na frase curta e falhou na longa. A saída prática foi gerar duas ou três sementes do trecho e comparar o Whisper medium na CPU. A própria transcrição errava termos técnicos. Usávamos o resultado para ver qual versão merecia escuta primeiro e conferíamos cortes pelo sinal. A estratégia passou a incluir o WAV cru e o recortado, pois um corte pode comer uma palavra que o modelo gerou corretamente.

## 29–30/11/2026 · Procurar outra voz e comparar às cegas

### 🟢 Para quem está começando

Gilson queria uma voz melhor que pudesse gerar no PC. A ideia dele foi gravar a própria voz com vários jeitos de falar, como baixo, alto, bravo, calmo e empolgado. No primeiro teste cego, ouviu duas versões das mesmas cinco frases sem saber qual programa tinha feito cada uma. Escolheu o Qwen que já usávamos.

### 🔵 Para quem é da área

O A/B comparou Qwen 0.6B com Chatterbox Multilingual pt-BR. Gilson escolheu Qwen. Naquele protocolo, a semelhança foi 0,92 contra 0,90 e o erro de transcrição 2,7% contra 4,0%. Chatterbox foi mais rápido na GTX 1660 em fp32, ~0,85 s por segundo de áudio, contra ~3,6 s do Qwen CPU na medição da época. As métricas deste A/B seguem seu próprio protocolo. A pesquisa também considerou VoxCPM2 e outras alternativas. A pesquisa por si só não registrou uma comparação executada com esses modelos.

## 08/12/2026 · A ideia dos tons foi testada

### 🟢 Para quem está começando

Gilson gravou 16 blocos no PC, cerca de dez minutos de voz. A ideia dele era ter uma amostra para cada estilo. Os números deram vantagem a algumas gravações novas, mas ele ouviu e disse que “ficaram foi pior”. A v2 continuou sendo a gravação de referência. Foi aí que vimos como um áudio pode ser fácil de transcrever e ainda soar menos parecido para quem conhece a voz.

### 🔵 Para quem é da área

Convertemos as cópias de AAC 48 kHz em WAV mono PCM16 a 24 kHz. O microfone captou ruído baixo de fundo. O piso mediano estimado nas pausas foi de −65,1 a −58,3 dBFS, com picos graves suspeitos. Fizemos cópias com passa-altas a 75 Hz e `afftdn` de 6 dB. Para a geração, escolhemos trechos dos brutos para preservar o timbre. Em cada referência, a meta era uma frase inteira de 9–15 s, com margem de ~0,2 s nas pontas. A referência técnica veio do décimo bloco. Rodamos a frase comum com as dez referências e com a v2, mais dez frases específicas de tom, sempre com semente 1234 e texto sem fonética.

| Referência | Cosseno na frase comum | WER na frase comum | WER na frase do tom |
|---|---:|---:|---:|
| v2 | 0,968 | 11,8% | — |
| calma | 0,969 | 11,8% | 0,0% |
| empolgada | 0,968 | 5,9% | 7,1% |
| brava | 0,968 | 5,9% | 9,1% |
| triste | 0,962 | 8,8% | 0,0% |
| baixa | 0,963 | 14,7% | 0,0% |
| alta | 0,968 | 11,8% | 16,7% |
| rindo | 0,973 | 5,9% | 7,1% |
| técnica | 0,972 | 11,8% | 7,1% |
| séria | 0,973 | 11,8% | 0,0% |
| carinhosa | 0,964 | 17,6% | 11,1% |

A tabela usa o relatório posterior ao ajuste de volume. O cosseno foi calculado com o encoder ECAPA-TDNN do Qwen contra o centroide das 11 referências, com a v2 no grupo. O WER literal veio do Whisper large-v3 sem dicas. Na frase comum, a grafia apareceu para Claude Code em 0/11, GitHub 1/11, HyperFrames 7/11, Codex 10/11, deploy e commit 11/11. São medidas de reconhecimento de texto. As frases de tom tinham textos diferentes entre si. O parecer de Gilson reprovou as referências novas como substitutas da v2.

## 08/12/2026 · Subir de 0.6B para 1.7B

### 🟢 Para quem está começando

Com a referência v2, repetimos cinco frases nos dois tamanhos do Qwen. Gilson ouviu A e B com o volume igualado. Escolheu A, o modelo maior. Mantivemos o mesmo exemplo de voz e trocamos o modelo padrão.

### 🔵 Para quem é da área

CPU, semente 1234, cinco frases por modelo, um modelo por vez. A terceira frase usava a grafia fonética histórica. Os arquivos de escuta ficaram em −16 LUFS, com quatro intervalos de 0,8 s. O WER usou large-v3 em CPU/int8 sem dicas e normalizou números, acentos e espaços nas marcas. O cosseno médio foi contra a própria v2, com ECAPA local.

| Modelo | Geração s/s | Pico RAM / commit | Cosseno | WER | Quatro termos em inglês |
|---|---:|---:|---:|---:|---|
| 1.7B, voz A | 17,81 | 5,08 / 9,04 GiB | 0,9811 | 2,6% (2/76) | 2/4, HyperFrames e deploy |
| 0.6B, voz B | 7,00 | 3,29 / 5,22 GiB | 0,9803 | 3,9% (3/76) | 1/4, deploy |

No mesmo lote, o 1.7B levou ~2,5 vezes mais tempo. O resultado de ouvido decidiu o padrão. Houve ainda um teste exploratório de Qwen 1.7B puro contra Qwen 1.7B + conversão RVC/Applio. O treino parou na época 152 de 300 e a comparação usou a extração da época 150. Parâmetros registrados: RMVPE, pitch 0, índice 0,5, protect 0,33 e ~3 s por frase na GTX 1660. O histórico consultado termina com a decisão pendente.

Tempos por frase do A/B, todos com decodificação em blocos de 50. Cada célula mostra segundos de geração / segundos de áudio bruto.

| Frase | 1.7B | 0.6B |
|---|---:|---:|
| 1 | 86,1 / 5,36 | 77,6 / 5,92 |
| 2 | 155,6 / 3,84 | 19,0 / 3,68 |
| 3 | 86,4 / 7,52 | 35,0 / 7,44 |
| 4 | 74,5 / 4,64 | 43,2 / 5,84 |
| 5 | 54,7 / 4,32 | 17,8 / 4,64 |

## 10/12/2026 · Fazer a fala caber na boca e recuperar “resto”

### 🟢 Para quem está começando

Num vídeo com a boca já se mexendo, a voz nova precisava encaixar no mesmo tempo. Geramos opções para cada trecho e ajustamos pedaços da fala. Num final, “resto” soava como “restum”, embora o Whisper escrevesse “resto”. Usamos uma tomada com uma palavra depois de “resto”, aproveitamos só o fim e fizemos uma transição curta. Assim recuperamos a vogal que faltava no sinal. O teste de ouvido ainda define se a emenda soa natural.

### 🔵 Para quem é da área

Quatro janelas da fala original (1,28–2,15 s, 2,49–3,14 s, 3,22–5,77 s e 6,17–8,67 s). Três tomadas por trecho com 1.7B/v2. Venceram sementes 2026, 2026, 2026 e 42. O encurtamento total por trecho foi de 7,4%, 16,7%, 15,0% e 15,8%. A sobreposição de janelas curtas preservou a taxa de amostragem e o tom, com variação local de até −37,5% e +29,3% no trecho mais ajustado. Estimamos o início das frases pela energia e o das palavras com Whisper. Os 30 inícios registrados ficaram abaixo de 80 ms de erro, com mediana de 25 ms. O MP4 passou na decodificação, preservou 288 pacotes H.264 e mediu −14,0 LUFS e −1,8 dBTP.

Na v2, com corte em 6,083 s, os 146 quadros exibidos ficaram idênticos aos da v1. A emenda recuperou apenas a vogal final, sem acelerar a tomada, com vogal visível entre 5,80 e 5,89 s e fade na cauda. Large-v3 e turbo devolveram “resto”. Foram feitas também três opções de cauda a partir de “O réstu ficou.” (17), “O resto ficou.” (99) e “O resto aí.” (42). As três passaram na decodificação e na transcrição e ficaram a −14 LUFS com picos de −1,9, −2,0 e −1,9 dBTP. A fluidez e a sincronia percebidas continuam dependendo de escuta e vídeo.
