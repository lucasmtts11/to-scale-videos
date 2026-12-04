# Processo de produção — @to.scale8 (formato "E se...?" em low-poly: comida exagerada, absurdo geral e engenharia de vez em quando)

Referências prontas: `exemplo-ep08/` (engenharia: prédio de 5 andares em corte, parede em blocos que quebra, laje que afunda, setas de carga, colapso andar por andar), `exemplo-ep07/` (absurdo: casa de chocolate que derrete com deformação de vértices, relógio + termômetro), `exemplo-ep03/` (engenharia, casa), `exemplo-ep04/` (comida: mesa, pilha de
picanha instanciada, barriga que incha, raio-x do estômago, convidados, etapas 1 hora/1 dia/1 semana) e
`exemplo-ep05/` (absurdo: multidão instanciada de ~3 mil bonecos + "tapete" texturizado para tomadas aéreas,
segunda cena com planeta low-poly, contagem 3-2-1, pulo em câmera lenta, sismógrafo e engarrafamento no HUD).
Referência original: `exemplo-ep03/` (vídeo publicado: videos/ep03-tirar-um-pilar-v2.mp4).
ANTES de roteirizar, leia `ESTUDOS.md` (regras tiradas dos vídeos de referência e dos artigos) e marque o
checklist do fim dele antes de publicar. Leia o `pilar.html` inteiro antes de escrever uma cena nova: ele tem toda a infraestrutura
(câmeras, HUD, legendas sincronizadas, etiquetas, poeira, colapso, boneco de capacete).

## Foco do canal (definido pelo Lucas em 24/11)
- Absurdo e exagero que prende atenção: misturar comida exagerada, absurdo geral e, de vez em quando, engenharia.
- Manter diversidade: nunca dois temas seguidos da mesma categoria (ver temas.md).
- O exemplo do pilar mostra o ESTILO (estrutura, narração, legendas, colapso); o cenário 3D muda conforme o tema
  (mesa com comida e boneco, cidade, planeta, etc.). Boneco mascote sempre presente.

## Formato (o que funcionou nas referências e foi aprovado pelo Lucas)
- 60 a 90 s, vertical 1080x1920, 30 fps.
- Gancho em pergunta "E se você ...?" com título grande na tela (palavra-chave amarela).
- Estrutura: pergunta → explica como a coisa funciona → faz a coisa absurda → consequência com números
  reais (para comida: linha do tempo do corpo, ver abaixo) → piora visual (colapso, explosão, inchaço...) →
  virada/curiosidade final → pergunta ao público: "Qual a próxima experiência? Comenta aqui embaixo."
  (pedido do Lucas em 27/11: NÃO usar mais "qual exagero/absurdo vem a seguir").
- Linha do tempo (pedido do Lucas em 27/11): as escalas de tempo seguem a situação, não um molde fixo de
  1 hora / 1 dia / 1 semana. Mostrar o que é realista e dramático: ex. 50 L de cerveja de uma vez → em minutos o
  estômago não aguenta, em ~1 hora a pessoa já está muito mal e vai para o hospital; depois contar os próximos
  dias no hospital e as mudanças no corpo (fígado, rins, cérebro), e só falar de semanas se fizer sentido.
  Escolher 3 ou 4 marcos (minutos, horas, dias, semanas, meses) que contem a história de forma crível.
- Boneco fixo: capacete amarelo, colete laranja, bigode (mascote do canal).
- Legenda de 1 a 3 palavras, caixa alta, branca com contorno preto, palavra-chave em amarelo.
- HUD no canto superior esquerdo (rótulo + número grande + subtítulo), etiquetas tipo pílula ✓/✗.
- Aviso no fim adequado ao tema: engenharia "Ilustração. Mexer em estrutura só com projeto de engenheiro.";
  comida/bebida "Ilustração exagerada. Não tente isso."; absurdo físico: "Simulação hipotética".
- Números: só valores de engenharia corretos ou ordens de grandeza marcadas com "~". Conferir na web.

## Narração (lições aprendidas — NÃO pular)
- Voz: Chatterbox Multilingual, language_id="pt", exaggeration=0.8, cfg_weight=0.3, com a voz de referência
  `kit/voz_referencia.wav` (desde 26/11 o tts.py carrega sozinho; ep01 a ep05 saíram SEM ela, com o timbre padrão do modelo).
  Copiar o tts.py e o voz_referencia.wav juntos para a pasta do episódio.
- Escrever o roteiro em frases CURTAS separadas por " | " no roteiro.json. O tts.py gera frase por
  frase, testa até 4 variações, escolhe a mais fiel (whisper) e coloca pausas reais:
  0,75 s depois de "?", 0,65 s depois de "...", 0,5 s depois de ".", e deixa 6% mais lento.
- Perguntas sempre terminando em "?" e separadas da frase seguinte.
- Frases de 1-2 palavras ("Dá.", "Tira ele.") costumam sair erradas: conferir o log e, se precisar,
  regenerar só aquele trecho: `python3 tts.py <id_do_trecho>`.
- Frases curtas de aviso também falham ("Não tente isso." saiu "Não tem cheese"): escrever o aviso
  falado numa frase mais longa ("Sério, por favor, não tente fazer isso.") e conferir a similaridade no log.
- MEMÓRIA (lição do ep04): a máquina tem ~8 GB e o tts.py vaza memória; rodar todos os trechos num só
  processo foi morto por OOM no meio. Rodar UM trecho por processo, em sequência e desacoplado do shell:
  `for s in hook escala ...; do python3 tts.py $s >> tts.log 2>&1; done` (script com setsid nohup).
- Duração mínima do vídeo: 60 s. Se ficar curto, aumentar EXTRA (pausas dramáticas) no build_timeline.py.

## Passo a passo (em /home/claude/ep, com EP=/home/claude/ep)
1. `pip install --break-system-packages chatterbox-tts faster-whisper soundfile num2words` (torch vem junto, ~3 GB);
   three.js: `npm install three@0.170.0`; Playwright fica em /opt/npm-tools e o Chrome em /usr/bin/google-chrome.
2. Escolher o próximo tema de `temas.md` que não esteja em `usados.md`. Pesquisar os números.
   ANTES de escolher: `git pull` e conferir `usados.md` E os posts recentes no Buffer (list_posts). Em 25/11 duas
   execuções rodaram em paralelo e as duas fizeram o ep04 (picanha); a segunda perdeu ~1h30 de TTS/render.
   Repetir a conferência antes de subir o vídeo: se o tema já apareceu no main, não subir duplicado.
3. Escrever `roteiro.json` (ids de trecho + frases com " | ").
4. `python3 tts.py` (≈1,5 min por trecho em CPU) → `python3 build_timeline.py` → gera timeline.js/json e voz_total.wav.
5. Escrever `cena.html` (copiar a base do pilar.html; trocar modelo 3D, tomadas e HUD por trecho;
   tempos sempre ancorados em palavras com `wordTime(trecho, "palavra")`).
6. Prévia: `HTML=cena.html node render.mjs preview t1 t2 ...` e OLHAR os quadros (tomadas abertas com
   câmera a 18-22 m, nada cortado, câmera nunca dentro de objeto, título sem sobrepor rótulos).
7. `python3 mix.py` (trilha original + efeitos + voz) — ajustar os efeitos aos eventos do roteiro novo.
8. Render em 4 partes paralelas: `HTML=cena.html node render.mjs video seg/s0.mp4 0 T1 &` ... ; juntar com
   concat `-c copy`, somar `audio_final.wav` com `-map 0:v -map 1:a -c:v copy -c:a aac`.
9. Prévias: montar uma grade (PIL) com 12-18 quadros e olhar tudo de uma vez; checar se pílulas/rótulos
   não cobrem a cabeça do boneco e se `wordTime` não pega a palavra errada (ex.: "três" aparece duas vezes).
10. Conferir contact sheet (1 quadro a cada ~2,5 s) e a duração.
11. Subir para `videos/epNN-slug.mp4` no repositório, adicionar o tema em `usados.md`.
12. Buffer (organização "My organization", canal TikTok @to.scale8): desde 25/11 o Lucas aprovou publicação
    AUTOMÁTICA diária às 19:00 (Brasília). Criar o post agendado: mode "customScheduled", dueAt "AAAA-MM-DDT19:00:00-03:00",
    saveToDraft false, legenda com pergunta + 4 a 6 hashtags do tema (#curiosidades #ese #exagero + específicas),
    metadata.tiktok.isAiGenerated = true, thumbnailOffset num quadro forte. Se já passou das 19:00, "shareNow".
    Conferir com get_post que ficou "scheduled" sem erro. Se o vídeo não estiver bom, NÃO agendar e avisar o Lucas.

## Lições do ep05 (26/11)
- INSTALAÇÃO: o `pip install chatterbox-tts` baixa o torch completo com CUDA (~3 GB, ~20 min a 4 MB/s; o
  download.pytorch.org é bloqueado pelo proxy). Disparar o pip em segundo plano no PRIMEIRO minuto e escrever
  roteiro/cena enquanto baixa. `npm install three` pode rodar em paralelo, separado.
- Máquina com 2 CPUs: render a ~1,3 quadro/s por processo; 3 partes em paralelo fazem 90 s de vídeo em ~10 min.
- InstancedMesh com instâncias longe da origem SOME (frustum culling usa a geometria original):
  sempre `mesh.frustumCulled = false` em multidões, carros, pilhas etc.
- Tomadas aéreas (câmera a 200-300 m) com `camera.near = 0.05` dão z-fighting entre planos próximos
  (chão x tapete): usar near 0,5 ou mais.
- Aceitar similaridade 0,86 deixou passar palavra errada ("pessoas" saiu "péssulas"). Se o log mostrar palavra
  estranha, regenerar o trecho com limite mais alto (cópia do tts.py com `sim >= 0.97`).
- O valor-chave revelado na última palavra do trecho (ex.: "próton", "átomo") ficava <1 s na tela: dar EXTRA
  de 1,3-1,4 s nesses trechos no build_timeline.py.
- `rm preview/*` é bloqueado pela checagem de segurança: o render.mjs agora aceita `PD=pasta` para gravar
  as prévias numa pasta nova a cada rodada.
- Render sai com ~20 Mbps (crf 18); ao juntar com o áudio, reencodar com `-crf 23 -maxrate 5M -bufsize 10M`
  (90 s ≈ 33 MB) para ficar bem abaixo do limite de 100 MB do GitHub.
- NÃO abrir o Chrome (prévia/render) enquanto o TTS roda: os dois juntos passam dos ~8 GB e o kernel mata o
  tts.py sem mensagem de erro no log (só some o voz_<trecho>.wav). Conferir com `ls voz_*.wav` antes do build_timeline.
- Medir o ritmo do vídeo pronto com `python3 kit/medir_cortes.py video.mp4` e comparar com a tabela de ESTUDOS.md.
- CAUSA DAS "TRAVADAS" do ep05 (v1 e v2, achada em 27/11): o tts.py cortava cada frase no fim de palavra estimado pelo
  whisper (+0,22 s) e escolhia essa palavra CONTANDO palavras. Três falhas juntas comiam o fim das frases:
  (1) palavra com hífen vira 2 no whisper ("porta-aviões" → cortava em "porta-");
  (2) o whisper escreve "pro" como "para o" ou inventa um "E" no começo → a contagem chegava antes ("pro lado" sem
  "contrário", "o país" sem "inteiro");
  (3) o fim estimado pelo whisper vem cedo e comia a última sílaba.
  Corrigido no tts.py: procura de trás para frente a ÚLTIMA palavra do roteiro, corta no fim real do som (envelope,
  até começar a palavra seguinte) e compara também os números (num2words: "213" → "duzentos e treze"; antes "treze"
  saía "três" e passava). Instalar: `pip install --break-system-packages num2words`.
  CONFERÊNCIA obrigatória depois do TTS: transcrever cada v_<trecho>.wav e comparar com o roteiro (script analisa.py do
  exemplo-ep05); qualquer palavra faltando no fim de frase = regenerar o trecho.

## Lições do ep06 (27/11, 50 litros de cerveja)
- PRÉVIA ANTES DO TTS: `python3 kit/fake_tl.py` (na pasta do episódio, com o roteiro.json) gera um timeline.js FALSO
  (tempo estimado por palavra). Dá para escrever a cena e olhar as prévias enquanto o pip baixa o torch, ANTES de
  disparar o TTS (depois, Chrome e TTS juntos estouram a memória). Achou 6 problemas de enquadramento sem custo.
  Depois do TTS, rodar o build_timeline.py de novo sobrescreve o timeline.js com os tempos reais.
- Tempos medidos: pip completo ~9 min (a 10 MB/s); TTS com voz de referência ~2,5 min por trecho (9 trechos ≈ 23 min).
- Cenário claro (parede bege) deixa título e HUD ilegíveis: a cena agora desenha um gradiente escuro no topo
  (0 a 900 px, 55% → 0%) antes do HUD. Manter em todo episódio.
- Ao trocar de cenário dentro do trecho (ex.: mesa → gangorra), ESCONDER o objeto antigo; senão os dois se sobrepõem.
- Horário: a memória do projeto registrou "mudou de 19h para 17h" (26/11), mas o prompt da tarefa agendada foi
  atualizado depois (27/11 01:22 UTC) e diz 19:00. Vale o prompt da tarefa mais recente.

## Lições do ep07 (28/11, casa de chocolate a 40 °C)
- `wordTime(trecho, "a")` / `"e"` casa com QUALQUER palavra que comece com a letra ("As", "escorrega", "esquenta"):
  ancorar sempre em palavra única do trecho ("porta", "casa", "essas"). Para palavra repetida use o índice
  (`wordTime("porque", "é", 1)`: o primeiro "é" era "O chocolate é cheio").
- Similaridade baixa por gênero do número não é erro: o num2words escreve "duzentos" e o roteiro diz "duzentas"
  (0,83 no log). Conferir no analisa.py antes de regenerar.
- "paredes" saiu "parides" (0,88): regenerar o trecho com cópia do tts.py exigindo `sim >= 0.97` resolveu na 1ª
  tentativa (~6 min para 4 frases).
- Derretimento/deformação: geometria com segmentos + função `deformPt()` que move os vértices na CPU a cada quadro
  (afunda, espalha na base, entorta, desaba) e `computeVertexNormals()`; ver `exemplo-ep07/cena.html`. Leve o
  bastante para renderizar a ~1,3 quadro/s.
- `grade.py` (exemplo-ep07): monta a grade de prévias de uma pasta (`python3 grade.py p3 8`).

## Lições do ep08 (29/11, tirar uma parede do apartamento)
- LEGENDA ATRASADA ~2 s: quando o whisper conta palavras diferente do roteiro ("toda a parede", "16 .280", "Se" sem o
  "E"), o build_timeline.py antigo distribuía os tempos proporcionalmente no trecho inteiro e a legenda/HUD ficavam
  até 2 s atrasados (trecho "peso"). Corrigido no build_timeline.py do kit: alinha por conteúdo (difflib + números
  do whisper em extenso com num2words) e só interpola as palavras sem par. O log mostra "alinhado por conteúdo: N de M".
- Sigla lida errado: "NBR" saiu "Ambror". Escrever por extenso ("a norma brasileira dezesseis mil...") e deixar a
  sigla só na tela (cartão de dado).
- TTS com voz de referência: ~2 min por trecho nesta rodada (9 trechos ≈ 18 min); `tts97.py` (cópia com
  `sim >= 0.97`) para regenerar trechos com palavra errada.
- Interior em corte (prédio "casa de boneca"): embaixo da laje fica escuro. Usar AmbientLight (~0,55) + uma
  PointLight por andar filmado (ver exemplo-ep08/cena.html).
- Câmera do outro lado de uma parede esconde o mascote (só aparecia a marreta atravessando a parede): conferir se a
  linha câmera→boneco passa por um vão. Ferramenta na mão (marreta) precisa encostar na face da parede no golpe:
  posicionar o boneco pelo alcance (braço 0,66 m + cabo).
- mix.py: não usar `L` como variável de laço (é o canal esquerdo; quebra o `add`).

## Lições do ep09 (30/11, 40 hambúrgueres)
- ORDEM QUE ECONOMIZOU TEMPO: pip em segundo plano no 1º minuto → roteiro.json → script `run_tts.sh` que espera o pip
  terminar ("Successfully installed" no pip.log) e já dispara o TTS trecho por trecho. A cena é escrita enquanto o TTS roda
  (sem Chrome) e as prévias só depois. Vídeo pronto para render ~1h20 depois do início.
- "vem o enjoo" saiu "venho em jus" (0,73): em vez de insistir, trocar a frase ("bate um enjoo forte") e regenerar só o
  trecho com tts97.py.
- Quadro vertical tem campo de visão HORIZONTAL estreito (~30°): câmera a menos de ~3 m do mascote em pé mostra só pernas
  ou só barriga. Para pegar o corpo inteiro, 3,5 m ou mais; para os pés, câmera lateral a ~4 m.
- Objeto branco em cima de mesa clara some (sal na mesa bege): dar contraste (tampo de madeira escura).
- Objeto pequeno embaixo do mascote (balança de banheiro) fica escondido pelos sapatos: maior e de cor forte.
- Novidades no `exemplo-ep09/cena.html`: `organLabel()` (rótulo com linha que acende só quando o órgão é citado),
  `timeline()` (régua fixa embaixo com os marcos 15 MIN → 1 HORA → 2 DIAS → 2 SEMANAS), `card()` (cartão de dado com
  fonte) e CTA com 3 opções na tela.

## Lições do ep10 (01/12, 1 milhão de reais em notas de R$ 2)
- `run_tts.sh`: o teste `grep -qi "^ERROR" pip.log` dava PIPFAIL falso por causa do aviso inofensivo
  "ERROR: pip's dependency resolver ..." (o pip tinha instalado tudo). Agora espera o PROCESSO do pip acabar
  (`pgrep -f "pip install"`) e só então confere "Successfully installed" (ver `exemplo-ep10/run_tts.sh`).
- `analisa.py` (exemplo-ep05) lia `v_<trecho>.wav`, mas o tts.py grava `voz_<trecho>.wav`: corrigido no kit.
- Objeto em escala real muito fino (torre de notas: 12 cm de largura x 50 m de altura) SOME nas tomadas abertas
  (vira 2-3 px). Solução: desenhar no HUD uma linha de destaque projetada ao longo do eixo do objeto quando a câmera
  está longe (> 12 m) + linha de cota "~50 m" + marcas dos 17 andares no prédio vizinho (ver `exemplo-ep10/cena.html`).
- Prédios do outro lado da rua tampam a tomada aberta feita "de trás" da rua: deixar um vão na fileira da frente
  na direção da câmera.
- Tempos desta rodada: pip ~6 min; TTS 9 trechos ~21 min (todos com similaridade ≥ 0,87 na 1ª passada); vídeo de 89 s.

## Lições do ep11 (02/12, 40 latas de energético)
- CONFERIR SINTAXE SEM CHROME enquanto o TTS roda: extrair o `<script type="module">` do cena.html para um .mjs e rodar
  `node --check` (pegou "GX declarado duas vezes" ao montar a cena a partir de pedaços do ep09, sem abrir o Chrome).
- Letreiro/texto pintado na parede do fundo na altura da câmera acaba atrás do contador do HUD e do título (ficou
  "ENERGIA MÁXIMA" atrás do "~4 L" e do "NÃO TENTE ISSO"). Texto de cenário: fora da faixa 0-900 px ou não usar.
- Corpo "fantasma" (setGhostBody) com 0,85 num boneco DEITADO deixou o mascote invisível na convulsão: quando o próprio
  corpo é o assunto da tomada, usar 0,5-0,6 e mirar a câmera no meio do corpo deitado (não nos pés).
- Máquina ao lado da cama (hemodiálise) na frente da câmera tampa o paciente: deixar o equipamento atrás da linha câmera→boneco.
- Pílulas no centro (x=540) cobrem o rosto em close do mascote: em closes, pílulas à esquerda (x≈270-300).
- Novidades no `exemplo-ep11/cena.html`: `ecg()` (eletrocardiograma no HUD com batimentos/min e modo "fora do ritmo"),
  `beat()` (forma de onda, também usada para pulsar o coração do raio-x e no monitor 3D do hospital via CanvasTexture),
  `blocks()` (8 blocos = "8× o limite diário"), latas instanciadas em pirâmide, latas amassadas no chão, cubos de açúcar
  caindo e torre de 120 latas na virada. Tempos: pip ~7 min; TTS 10 trechos ~23 min (todos ≥ 0,83 e conferidos no analisa.py); vídeo de 101 s.

## Lições do ep12 (03/12, quarto cheio de bexigas)
- mix.py TRAVADO (laço infinito): efeitos ritmados escritos como `while t < fim: k = int(t / per); ...; t = (k + 1) * per`
  travam quando o arredondamento faz `int(t / per)` devolver o mesmo k (o mix ficou 15 min rodando à toa, disputando CPU com o
  render). Usar sempre `for k in range(...)` com índice inteiro. Achado com `faulthandler.dump_traceback_later(60)`.
  O `lp()` também passou a usar soma acumulada (mais rápido que np.convolve). Mix completo: ~4 s (`exemplo-ep12/mix.py`).
- Objeto instanciado ENCHENDO o cenário com o mascote dentro (1.000 bexigas no quarto): `drawBalloons()` com zona de exclusão
  em volta do boneco + "túnel" vazio entre ele e a câmera; sem isso o mascote some (ver `exemplo-ep12/cena.html`).
- Objetos saindo por uma porta (avalanche): rota em 2 fases (vai até o vão da porta, depois espalha), senão atravessam a parede.
  Porta com dobradiça: conferir o sinal da rotação (a primeira versão abria para DENTRO do quarto).
- Tomada aberta de quarto 3 m + corredor com quadro vertical: câmera a ~10 m (campo horizontal ~30°). A 7 m o mascote no
  corredor ficou cortado ou escondido atrás da parede; mais seguro deixá-lo na frente da parede (z maior).
- Close de "choque na maçaneta": a maçaneta fica do lado da porta para onde o eixo local +x aponta depois de girar;
  conferir de que lado está antes de posicionar mascote e câmera (a 1ª versão filmava as costas dele com a câmera dentro do corpo).
- TTS: "bexiga" sai às vezes "bestiga/bechiga" no whisper mesmo com 0,97 (4 tentativas, 0,89): se o analisa.py não mostra
  palavra faltando, aceitar. Pergunta curta "E se nenhuma estourar?" saiu "e sem nenhuma" (0,75): alongar ("E se nenhuma
  delas estourar?") resolveu. Aviso "não estoure bexigas perto do ouvido" saiu errado (0,78): "não tente fazer isso perto do
  ouvido" saiu 1,0. Frase com "e vem a tontura" saiu "e venha" (mesmo problema do "vem o enjoo" do ep09): usar "e bate uma tontura".
- Tempos: pip ~8 min; TTS 9 trechos ~22 min + 5 trechos regenerados com tts97 ~28 min; vídeo de ~123 s.

## Lições do ep13 (04/12, caixa d'água de 1.000 L estourando na laje)
- OOM NO 1º TRECHO: o primeiro `tts.py` (hook) morreu por falta de memória enquanto o pip/npm ainda mexiam no disco e o modelo
  baixava; o run_tts.sh seguiu para o próximo trecho sem avisar. Conferir `dmesg | grep -i killed` e `ls voz_*.wav` e
  enfileirar o trecho que faltou (run2.sh que espera "TODOS_FIM"). O tts97 do trecho "tempo" (4 frases) também foi morto no fim:
  o arquivo antigo fica, então não há perda, mas confira a data do voz_<trecho>.wav.
- "laje" no whisper sai "lagem / lade / loja / alarge" mesmo quando a voz está certa (o mesmo áudio inteiro foi ouvido ora
  "laje", ora "loja" no analisa.py). "Numa laje de 40 m²" vira "loja de 40 m²" pelo contexto. Palavra-chave no FIM da frase
  ("...em cima da laje?") saiu pior: reescrever para ela não ficar no fim ("em cima da laje da sua casa?") deu 1,0.
- Número decimal falado ("dois centímetros e meio") o whisper escreve "2,5 cm" e a similaridade cai para 0,76 mesmo com a
  fala certa; `tts98.py` (exemplo-ep13) converte "2,5 cm" antes de comparar. Generalizar se aparecer outro decimal.
- tts97 é lento quando alguma frase nunca chega a 0,97 (4 tentativas × ~1 min por frase): ~5-8 min por trecho. Reservar ~45 min
  para regenerações; pedir 0,97 só nos trechos com palavra realmente errada.
- Caixa d'água: `LatheGeometry` (Ø 1,16 m base → 1,52 m topo) com o fundo deformável (barriga entre tijolos soltos) e
  `squash` ao esvaziar; lâmina d'água = `CircleGeometry` que cresce, recortada nas bordas da laje com `clippingPlanes`
  (renderer.localClippingEnabled = true) + anel de espuma na frente da onda. Forro de gesso em placas 1×1 m que escurecem,
  embarrigam e caem; laje do banheiro em duas metades articuladas nas paredes (colapso em "V").
- Câmera de close embaixo de uma lâmpada pendente com o mascote entre a câmera e a lâmpada = quadro laranja (colete): no
  close de objeto do teto, tirar o mascote da linha câmera→objeto.
- CTA com o mascote em cima da laje: olhar a câmera para CIMA (alvo ~1,5 m acima da cabeça) deixa o mascote abaixo das
  opções do CTA (antes a cabeça ficava escondida atrás das pílulas).
