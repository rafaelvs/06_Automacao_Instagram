# Runbook Operacional — usar o motor no dia a dia
**Gerado em 23/06/2026.** Tudo roda na nuvem (GitHub Actions). Você não precisa de ffmpeg/Python local.
Pré-requisito: estar logado no `gh` (CLI) **ou** usar a interface web do GitHub (aba **Actions**).

---

## 0. Mapa rápido "quero… → faça…"
| Quero… | Faça |
|---|---|
| Publicar tudo no automático | **Nada.** O `publish.yml` já roda sozinho (ver agenda em `00_ARQUITETURA §4`). |
| Soltar 1 reel novo na fila | **§1** (render) → **§2** (entrar no `reels.json`). |
| Soltar 1 carrossel / story | **§3**. |
| Testar publicação agora | **§4** (FORCE_ID). |
| Renovar o token | **Nada.** Automático (`refresh-token.yml`). Emergência: **§5**. |
| Algo falhou | **§6** (troubleshooting). |

---

## 1. Render de um Reel novo (na nuvem)
**Web:** aba **Actions → "render-reel-voz" → Run workflow** e preencha:
- `episodio`: id do episódio (ex.: `andador`, `pe_torto`, `displasia_quadril`, `quando_procurar`…).
  Os ids vivem em `episodios_*.py` (função `get(id)` em `episodios_pe_no_chao.py`).
- `rate`: ritmo do Antonio (padrão `-8%`, mais conversacional). `pitch`: tom (padrão `-4Hz`).

**CLI:**
```bash
gh workflow run render-reel-voz.yml -f episodio=pe_torto -f rate=-8% -f pitch=-4Hz
gh run watch   # acompanha; ao fim, o mp4 é commitado em reels/_preview_<id>.mp4
```
O resultado sai como **`reels/_preview_<id>.mp4`** (artefato + commit). O prefixo **`_` = preview**:
fica **fora** do `reels.json`, então **não publica sozinho**. Baixe e revise.

> Para renderizar SEM voz (prova rápida de craft): workflow `render-reel-narrativo`.

---

## 2. Transformar um preview aprovado em Reel publicável
O `publish.py` só publica o que está no **`reels.json`**. Então, depois de aprovar o preview:
1. Renomeie/copie o arquivo tirando o `_` (ex.: `reels/pe_torto.mp4`) **ou** mantenha o nome e só
   aponte para ele no JSON.
2. Adicione um item ao **`reels.json`** (no fim da lista):
```json
{
  "id": "reel_pe_torto",
  "video": "reels/pe_torto.mp4",
  "caption": "Pé torto congênito tem tratamento? Entenda o método de Ponseti...\n\nDr. Rafael Vargas · CRM-SP 226103 · RQE 137901\nConteúdo educativo — não substitui avaliação médica."
}
```
- `id` **único** (nunca reusar — o estado usa id p/ não repetir).
- `caption`: 1ª linha keyword-forward (vira alt/SEO). Sempre com bloco CFM (CRM/RQE/disclaimer).
3. Commit. Na próxima janela de Reels (Seg/Qua/Sex/Dom ~15h BRT) o robô publica **o próximo da fila**.

> A fila respeita a **ordem** do JSON. Para furar fila (publicar já), use **§4 FORCE_ID**.

---

## 3. Adicionar Post (carrossel), Story ou Sequência
Mesma lógica: adicionar item ao JSON certo (as artes já existem em `images/` ou são geradas pelos
geradores 🔵 quando a fila baixar). Formatos:
```json
// posts.json  (carrossel de feed 4:5)
{ "id":"post_xxx", "images":["images/c_on_tema_1.jpg","images/c_on_tema_2.jpg"], "caption":"…", "alt":"…" }

// stories.json (story solto)
{ "id":"story_xxx", "image":"images/s_tema.jpg" }

// sequences.json (story serializado — 5 frames publicados em bloco no mesmo dia)
{ "id":"seq_xxx", "theme":"Semana do Joelho — Dia 2", "images":["images/sq_…_1.jpg", "…_5.jpg"] }
```
Regras: `id` único; caminho da mídia tem que **existir no repo** (a auditoria `_auditoria_motor.py`
checa isso — rode antes de commitar se quiser garantir 0 refs quebradas).

**Para reabastecer em lote** (quando a fila baixar): rodar os geradores 🔵 (`gerar_conteudo.py`,
`carrossel.py`, `gerar_temporadas.py`) — eles produzem as artes e as entradas. Ver `01_INVENTARIO §A`.

---

## 4. Publicar AGORA (teste / furar fila)
**Web:** Actions → "Publicar no Instagram" → Run workflow → campo **force_id** = o `id` do item
(ex.: `reel_pe_torto`, `post01`, `seq_xxx`). Em ~1 min aparece no perfil.
**CLI:** `gh workflow run publish.yml -f force_id=reel_pe_torto`
- `force_id=destaques` → sobe as capas de `destaques.json`.
- Sem `force_id` → modo agendado normal.

---

## 5. Renovar o token da Meta — AUTOMÁTICO desde 25/07/2026
> ✅ **Não faça isso à mão.** O workflow `refresh-token.yml` renova o `IG_ACCESS_TOKEN`
> sozinho toda segunda (~06:17 BRT) e regrava o próprio secret. Setup único e detalhes em
> **`05_MANUTENCAO.md §0 e §1`**. Confira a última renovação em `state/token_refresh.json`.
>
> O procedimento manual abaixo virou **emergência**: só serve se o token for invalidado de
> fora (senha trocada, app removido) ou se passar 60 dias sem renovar — aí a Meta o mata e
> nem a automação o recupera.

O `IG_ACCESS_TOKEN` expira em ~60 dias. Quando expirar, as publicações falham com erro de token.
1. Gere um token novo de longa duração (passo da Parte A do `README.md` raiz, ou trocar o atual):
   `https://graph.instagram.com/access_token?grant_type=ig_exchange_token&client_secret=APP_SECRET&access_token=TOKEN_ATUAL`
2. GitHub → repo → **Settings → Secrets and variables → Actions → `IG_ACCESS_TOKEN` → Update**.
3. **Anotar a data em `05_MANUTENCAO.md §1`** (só a data — nunca o token; o repo é público).

> 📌 A data real da última troca está na coluna **Updated** do secret, no GitHub. O que estiver
> escrito no repositório é estimativa.
> ✅ Lembrete recorrente (55 dias) já ativo no Google Calendar: *"🔑 Renovar IG_ACCESS_TOKEN"*.
> 📌 A memória [[linkedin-automacao-conteudo]] tem o mesmo padrão de token manual ~60d.

---

## 6. Troubleshooting
| Sintoma | Causa provável | Ação |
|---|---|---|
| Publicação falha com erro de token | Token expirou (~60d) | **§5** renovar o secret |
| `Container … status ERROR/EXPIRED` | Mídia inacessível / formato | Conferir que o repo é **público** e o path existe |
| Reel não publica | Item não está no `reels.json` (ficou como `_preview_`) | **§2** |
| "raw url" 404 | Path no JSON ≠ arquivo no repo | Rodar `python _auditoria_motor.py` (lista refs quebradas) |
| Carrossel recusa `alt_text` nos filhos | Limite da API | Remover `alt_text` dos filhos (deixar só no container) |
| Posta 2x | `id` repetido OU estado não commitado | Garantir `id` único. O `publish.yml` commita `state/published.json` com **retry** (5 tentativas, `pull --rebase`, backoff 10→50s) desde `09da55e` — se esgotar, o job **fica vermelho**; ver o log do step *"Salvar estado"* |
| Nada publica há dias | Crons atrasando OU fila esgotada | Ver logs do Actions; conferir runway no `01_INVENTARIO §C` |
| Job vermelho com `parte INCERTA`, `publicacao INCERTA`, `já expirou` ou `NAO conhece` | Erro da Meta sem confirmação do contêiner, story incompleta de outro dia ou story de hoje fora do estado | **§12** (conferir no app; editar o estado) |

---

## 7. Higiene recomendada (rotina leve)
- **Mensal:** rodar `python _auditoria_motor.py` (saúde: refs quebradas, runway, órfãos).
- **Quando a fila de um tipo < ~2 semanas:** reabastecer com os geradores 🔵.
- ~~**A cada ~55 dias:** renovar o token.~~ → automático; ver `05_MANUTENCAO.md`.
- **Trimestral:** revisar `images/_removidos_estetica/` e órfãs (limpeza).

## 8. Saída da estagnação (12/09/2026) — alarme de curtidas, collab e trial por peça

**Alarme fail-loud de curtidas (B6-iii).** Antes de publicar, `publish.py` lê as 6 últimas peças
do feed (`/media`, reels + carrosséis) e, se a soma de `like_count` for **zero**, NÃO publica:
grava `state.alarme_curtidas`, imprime `::error::ALARME` e sai vermelho — a fila fica pausada até
decisão humana. Publicar no vazio só treina o algoritmo no não-engajamento (plano §4).
- Para **despausar** (decisão declarada, nunca default):
  `gh variable set ALARME_CURTIDAS --body off --repo rafaelvs/06_Automacao_Instagram`
  (ou `ALARME_N_PECAS` para mudar o N; `FORCE_ID` passa direto pelo alarme).
- Leitura da API falhou? O alarme **não** avalia (`::warning::`) e a publicação segue — medidor
  quebrado não para a fila. Token morto na leitura segue o caminho normal (`AUTENTICACAO FALHOU`).

**Collab / audiência emprestada (B3).** `item["collaborators"] = ["usuario1", "usuario2"]` (≤3,
sem `@`) em posts.json/reels.json vira o parâmetro `collaborators` do container (imagem, carrossel
e reel; story não aceita). O parceiro precisa **aceitar o convite no app** para a peça aparecer no
perfil dele. Username inválido → a Meta recusa o container → o item falha ALTO (job vermelho) e
não trava o token. **Antes de usar em peça real, rode o canário:**
`gh workflow run canario-collab.yml --repo rafaelvs/06_Automacao_Instagram` — ele cria um container
com username inválido e **exige que a API recuse** (refutador que nunca falhou não é refutador);
nunca chama `media_publish`. Restrição CFM (Art. 10 §1º): peça em canal de terceiro **não** leva
CTA de contato — a conversão acontece no perfil, que já carrega CRM/RQE.

**Trial por peça (B5).** `item["trial"] = true` em reels.json publica SÓ aquela peça em modo trial
(entrega exclusiva a não-seguidores; a peça sai do grid), sem religar `TRIAL_REELS` global. Uso:
instrumento de diagnóstico com 4 peças sorteadas (ver `PLANO_EXPERIMENTOS.md`), nunca estratégia.
O ramo tomado fica em `state.published[].modo_reel` (trial / fallback_normal / normal).

**Cadência de stories.** Sequências passaram de diárias para **seg/qua/sex** (`SEQ_WEEKDAYS`),
~15 frames/semana — mediana de mercado 8,39/semana; cada seguidor que pula a sequência diária gera
o sinal negativo de ranking de Stories.

## 9. Reordenar filas × `render.yml` (13/09/2026 — plano "núcleo primeiro")

- As três filas (`reels.json`, `posts.json`, `sequences.json`) estão em ORDEM POR FASE do tratamento, não FIFO
  (consulta de controle → gesso em casa → pisar ou não → fixador rotina → …). Quem inserir peça nova, insere na fase
  certa e regenera `PROGRAMACAO.md` (`python _gen_programacao.py`).
- **NUNCA disparar `render.yml` depois da reordenação.** Ele roda `gerar_temporadas.py`, que TRUNCA e reescreve
  `sequences.json` inteiro — desfaz a ordem por fase. Frame de story é JPG pré-renderizado: para trocar UM frame,
  regenerar só aquele JPG (script `rerender_frame.py`, a criar) sem tocar `sequences.json`.
- `reels_legado_mudos.json`: os 27 reels mudos `reel04`–`reel30` retirados da fila em 13/09 (sem voz, sem aprovação
  por peça). Reversível: copiar de volta para o fim de `reels.json`.
- Stories saem seg/ter/sáb 12:30 (`SEQ_WEEKDAYS = {0, 1, 5}`): dias escolhidos pelos views/dia medidos em 83 dias
  (SÁB 102,0 · SEG 100,7 · TER 91,3 · QUI 69,0 = pior). Reverter é 1 linha em `publish.py` + `publish_agenda.py`.
- Plano completo e correções do crítico: oficina, `_GRANDE_REVISAO_2026-08/EVOLUCAO_NUCLEO_PRIMEIRO_2026-09-13.md`.

## 10. Geração nova: rótulo de IA, cota de lâminas e voz (18–19/10/2026)

Decisão do Rafael em 18/10/2026 ("pode seguir com tudo"), depois de ver os dois pilotos de entretenimento.

- **Rótulo "Conteúdo de IA"** — todo reel com voz sintética sai com `is_ai_generated=true` no contêiner. "Voz
  sintética" = campo `voz_ia` verdadeiro OU a legenda contendo "voz digital (IA)". Desde 19/10 o
  `checar_entretenimento.py` (no CI e ANTES de cada publicação) exige em TODO reel pendente `voz_ia` explícito
  (true/false) e coerente com a linha da legenda — 16 lâminas narradas de julho estavam sem nenhum dos dois.
  Imagem, carrossel e story não levam rótulo: a Meta os isenta. Prova de que a API lê o campo:
  `canario_rotulo_ia.py` / `canario-rotulo-ia.yml` (`true` aceito, valor inválido recusado com "Param
  is_ai_generated must be a boolean"). O estado grava `rotulo_ia` em cada reel. Desligar só por decisão humana:
  `gh variable set ROTULO_IA --body off --repo rafaelvs/06_Automacao_Instagram`.
- **Cota de lâminas** — o reel antigo (lâmina de texto lida em voz alta, item sem `formato`) sai no máximo
  `LAMINAS_POR_SEMANA_PADRAO` vezes por semana (`regra_reels.py`, padrão 1, semana de segunda a domingo, horário de
  Brasília). Formato novo (`"formato": "conversa"` ou `"como_funciona"`) sai sem cota. Em dia de reel sem peça
  permitida, não sai reel — o log diz "cota ... cumprida", não "esgotada". `FORCE_ID` passa por cima da cota
  (decisão humana; o reel forçado SOMA ao agendado do dia). **Mudar a cota = editar `regra_reels.py` e commitar**
  (não é variável de repositório desde 19/10: com variável, a página mostrava uma cota e o robô usava outra).
  `-1` = sem cota, `0` = lâminas suspensas. O `publish_agenda.py` projeta o `PROGRAMACAO.md` chamando a MESMA
  função do robô (`regra_reels.proximo_reel`), e o publish grava `formato` em cada reel publicado.
- **Intervalo de conversa** (19/10/2026) — a série CONVERSA ("Se o seu ___ pudesse responder") só sai
  `DIAS_ENTRE_CONVERSAS_PADRAO` dias depois da última (`regra_reels.py`, padrão 10 — "pode deixar a cada 10 dias"; a 1ª versão, 1 por semana,
  punha uma conversa numa segunda e outra na seguinte). Rafael: "é legal, mas tem que ser
  mais espaçada [...] vez ou outra somente, pq é um modelo mais cansativo". COMO FUNCIONA é o formato
  principal, sem cota. Fila com só conversa e lâmina nas cotas = dia sem reel: produzir COMO FUNCIONA.
- **ALL-IN COMO FUNCIONA** (24/10/2026) — depois dos primeiros números (cf_alongamento 2.049 de alcance em 2,8 dias
  e 16 envios; cf_fratura_cola 1.333 em <1 dia; conversa cv_fixador 56; lâminas mediana 32 em 90 dias), o Rafael
  decidiu "dar all-in". Padrões em `regra_reels.py`: `LAMINAS_POR_SEMANA_PADRAO = 0` e `CONVERSAS_ATIVAS_PADRAO =
  False` — só COMO FUNCIONA sai; lâminas e conversas ficam na fila, sem apagar. Dia sem COMO FUNCIONA = dia sem
  reel: a produção tem de manter ~4 por semana na fila (o log do publish avisa).
  Minutos depois, o all-in passou a valer para TODO o conteúdo ("não é só do Reels [...] como se a gente estivesse
  praticamente começando do zero"): `POSTS_ATIVOS_PADRAO = False` (carrossel estático) e `SEQUENCIAS_ATIVAS_PADRAO =
  False` (sequência de stories antiga). O PROGRAMACAO.md mostra o que está parado. A versão nova de carrossel e de
  stories vem do estudo de 24/10 (workflow revisao-modelo-como-funciona).
- **Voz** — a aprovada passou a Antonio **+8% / +0Hz** (era −8%/−4Hz desde 30/08). `checar_voz.py` re-registrado
  com a evidência; o autoteste dele não depende mais de um valor fixo de ritmo.

## 11. Geração nova: render, fila e portões (auditoria adversarial de 19/10/2026)

- **Peça nova** = um dict em `episodios_entretenimento.py` (+ lote em `aprovacoes.json`). Como funciona também
  declara `gancho` e `tela` (TODO rótulo que a cena desenha). Render só na nuvem:
  `gh workflow run render-animado.yml -f episodio=<id> --repo rafaelvs/06_Automacao_Instagram`.
- O render recusa: episódio mal formado ou com violação CFM (antes do 1º quadro); voz cujas palavras não batem
  com o texto (legenda sairia torta); texto desenhado na tela fora do episódio. Grava num `.parcial.mp4` e só
  promove o vídeo no fim, junto com o irmão `reels/_preview_<id>.json` (hash do episódio, hash dos módulos do
  motor, texto desenhado).
- **Fila:** `python -m animado.anexar <id>` — por padrão no FIM do bloco da geração nova (revisão passiva do Rafael
  precisa de janela); `--depois-de <id>` ou `--frente` (só com motivo). Recusa vídeo cujo irmão não bata com o
  episódio e o motor atuais.
- **Portões no caminho da publicação** (publish.yml, antes de qualquer POST): `checar_aprovacoes.py` e
  `checar_entretenimento.py`. Episódio editado ou motor mexido depois do render = publish VERMELHO até re-renderizar
  (de propósito: vídeo velho não sai com legenda nova). Editou o episódio? Re-registre o hash no lote e re-renderize.

## 12. Stories da geração nova: parte INCERTA (`story_nova_incerta`), story incompleta e conferência da conta (24/10/2026)

Regra que vale para tudo abaixo: **HTTP 500 da Meta pode ENTREGAR** (a peça vai ao ar com resposta de erro) e
**duplicar no ar é pior que faltar uma parte**. Por isso o robô pergunta ao contêiner depois de todo erro de
`media_publish` e, quando não consegue saber, PARA e fica vermelho até alguém conferir.

**Quando aparece** (o `publish.yml` fica vermelho com uma destas mensagens):

| Mensagem no log | O que aconteceu | Faça |
|---|---|---|
| `story(ies) com parte INCERTA [...]` | o `media_publish` de uma parte respondeu erro e o contêiner não confirmou (ou a consulta falhou). A parte **pode** estar no ar. Nenhuma story sai até resolver. | conferir e editar o estado (abaixo) |
| `story X com k/3 parte(s) no ar desde dd/mm ... já expirou` | story incompleta de OUTRO dia: completar publicaria o meio da story sem o começo | decidir: abandonar ou republicar inteira (abaixo) |
| `a conta tem N story(ies) de hoje depois das 12:30 que o estado NAO conhece` | outro run publicou com o estado velho (o caso do P0-3), ou houve story postada à mão. Nada saiu neste run. | registrar a story no estado (abaixo) |
| `nao deu para conferir a conta antes da story (GET .../stories ...)` | a leitura da conta falhou; nada saiu | nada, se for pontual: o próximo run tenta de novo |
| `reel_incerto` / `post_incerto` / `seq_incerto` / `story_incerto` + `publicacao INCERTA` | o mesmo para reel, carrossel, sequência antiga ou destaque. O item NÃO volta à fila sozinho; todo run fica vermelho até resolver | conferir e editar o estado (abaixo) |
| `media_publish do conteiner X respondeu erro e ele esta FINISHED ... Write-ahead mantido` (reel/post) | o `media_publish` deu erro e o contêiner ainda não saiu — mas 500 da Meta entrega DEPOIS. Nada a fazer: o próximo run pergunta de novo a ESTE contêiner (abaixo) | nada (o próximo run resolve) |
| `reel/post ... write-ahead ... a consulta ao conteiner falhou` ou `... esta FINISHED, mas a peca saiu da biblioteca` | não dá para saber se o contêiner preparado saiu, ou a peça foi tirada da fila com o contêiner pendente: nada daquele tipo sai | pontual: nada; peça tirada da fila: esperar o contêiner expirar (24 h) |
| `FORCE ...: o reel X tem conteiner preparado (write-ahead FINISHED ...)` | FORCE de OUTRA peça enquanto o contêiner de X espera: gravar o da nova apagaria o rastro de X | esperar o próximo run agendado publicar X, ou forçar o próprio X |
| `aguardando aprovação ... aprovação visual não amarrada aos vídeos` / `lote 'aprovado' sem aprovado_por+evidencia` | o lote da story tem só o hash do texto, ou não tem autor/evidência: NÃO aprova (story fica de fora, job verde com aviso) | registrar a entrada de `--entrada` num lote válido (abaixo) |

**Como conferir, sem tocar no token** (o repo é público; o token nunca vai para terminal, log ou arquivo):
1. **No app:** perfil → toque na foto (stories ativos, últimas 24 h): conte as partes da story e veja a hora de
   cada uma. Story que já expirou: menu → *Arquivo* → *Arquivo de stories*. Reel/carrossel: o grid do perfil.
2. **Pela API, pelo próprio Actions:** `gh workflow run stories.yml --repo rafaelvs/06_Automacao_Instagram` e, no log
   do passo *Pulso de stories*, o bloco `===STORIES_JSON_BEGIN===` lista cada story ativa com `id` e `quando` (UTC,
   BRT = UTC−3). Compare com as entradas `stn_x#0`, `stn_x#1`, `stn_x#2` do `state/published.json` (campos
   `media_id` e `at`; a entrada incerta traz também `container`, `erro` e `status`).

**O que trocar no `state/published.json`** (commit no repo de produção, a partir de clone fresco — a pasta da
oficina não publica nada):
- **Parte INCERTA que ESTÁ no ar:** trocar `"kind": "story_nova_incerta"` por `"kind": "story_nova"` e preencher
  `"media_id"` com o id visto na conferência (a conferência da conta reconhece a story pelo id). Não mexer em `at`.
- **Parte INCERTA que NÃO está no ar:** apagar a entrada inteira. No MESMO dia, o próximo run publica as partes que
  faltam (retomada). Em outro dia, cai no caso "incompleta de outro dia".
- **Nunca apagar a entrada de uma parte que ESTÁ no ar:** o robô a republica.
- **Story incompleta de outro dia** (`... já expirou`): (a) abandonar — tirar a story do `stories_cf.json` (as partes
  ficam no estado como histórico); ou (b) republicar inteira num próximo dia de story — apagar TODAS as entradas
  `stn_x#*` dela (as partes antigas já expiraram no Instagram). Sem uma das duas, todo dia de story fica vermelho.
- **Story de hoje que o estado não conhece:** (a) se é parte de story do robô (run duplicado com estado velho),
  acrescentar a entrada que falta copiando uma parte irmã: `{"id": "stn_x#i", "kind": "story_nova", "story": "stn_x",
  "parte": i, "media_id": "<id>", "at": "<quando>", "temas": [...]}`; (b) se foi postada à mão, registrar
  `{"id": "avulsa:<id>", "kind": "story_avulsa", "media_id": "<id>", "at": "<quando>"}` — o robô passa a conhecê-la.
  A conferência só olha stories a partir das 12:30 de hoje: story manual de manhã não bloqueia nada.
- **`reel_incerto` / `post_incerto` / `seq_incerto` / `story_incerto`:** saiu → trocar o `kind` para `reel` / `post` /
  `seq` / `story` (com o `media_id`, se souber); não saiu → apagar a entrada (o item volta para a fila no próximo dia
  dele). O `last_*_date` do dia da dúvida já foi marcado de propósito: nada mais daquele tipo sai nesse dia.

**Write-ahead (`state.story_nova_publicando`) — não editar à mão.** Antes de cada `media_publish` de story o robô grava
`{story, parte, container, at, sha256}` e salva. Se o job morrer DENTRO da chamada (timeout, cancelamento, runner
perdido), o próximo run pergunta ao contêiner antes de criar outro: PUBLISHED = registra a parte (`confirmado_por`
"write-ahead"); FINISHED no mesmo dia = publica o MESMO contêiner (contêiner só publica uma vez); EXPIRED = nunca
saiu, descarta; qualquer outro status = parte INCERTA (casos acima). Se a própria consulta falhar, o run fica
vermelho sem publicar nada e o seguinte pergunta de novo.

**Write-ahead de REEL e POST (`state.reel_publicando` / `state.post_publicando`) — não editar à mão** (25/10/2026). A
mesma rede, para o feed: antes do `media_publish` o robô grava `{id, container, at, commit, modo_reel, rotulo_ia,
formato}` e salva. Se o `media_publish` responder erro e o contêiner disser FINISHED, o registro FICA (FINISHED um
instante depois do 500 não prova que não saiu: a Meta entrega depois). O run seguinte pergunta a ESTE contêiner antes de
qualquer decisão: PUBLISHED = a peça saiu (registra sem `media_id`, com `confirmado_por` "write-ahead", e marca o dia);
FINISHED = o bloco do tipo publica o MESMO contêiner, antes da fila (contêiner só publica uma vez: a entrega tardia
nunca vira duplicata); EXPIRED/ERROR = nunca saiu, descarta e a peça segue na fila; outro status = `reel_incerto` /
`post_incerto` (casos acima); consulta falhando = nada daquele tipo sai no run. Antes, o reel nesse caso era recriado
num contêiner novo e saía DUAS vezes no feed (permanente).

**Aprovar uma story** (portão `checar_stories.py`, 25/10/2026): no clone com o render do CI em dia, rode
`python checar_stories.py --entrada stn_x` e cole a entrada (hash do texto + sha256 dos 3 vídeos + hash do gerador do
render que o Rafael VIU) em `episodios` de um lote com `"escopo": ["instagram-stories"]`, `"status": "aprovado"` e
`aprovado_por` + `evidencia` não vazios (a mesma regra do portão clínico `checar_aprovacoes`, que roda antes do publish:
lote sem autor/evidência ali derruba o publish INTEIRO). Entrada só com `hash_roteiro` NÃO aprova: um re-render depois
da aprovação (outro recorte, trecho ou fonte) nunca sai com o aval de um vídeo que ele não viu. Re-render = vídeos novos
= re-aprovar (`divergente`).

**Outras duas redes contra duplicar** (não exigem ação): o `publish.yml` faz checkout de `ref: main`, então o run
enfileirado atrás de um run de story lê o estado que o anterior commitou; e a raw URL das mídias vai com o SHA desse
checkout, então a Meta baixa os bytes que os portões conferiram, não o que estiver no main na hora da busca.

## 13. Qualidade de desenho e aprendizados do motor (31/10–03/11/2026)

**Inspeção de anatomia é etapa obrigatória** de toda peça nova da geração nova, antes de ir ao Rafael. Nenhum portão
anterior via isso: o leitor às cegas olha 1 quadro a cada 1,5 s e o `--completo` só confere TEXTO. O campeão
`cf_cameralenta_ponta_pes` (29 mil visualizações) foi publicado com a perna da frente SEM CANELA de 10,5 a 13,4 s.
- Folha densa do mp4 FINAL: `python folha_densa.py <mp4> <pasta> 0.3` (1 quadro a cada 0,3 s, 24 por folha).
- Inspetor visual por vídeo + verificador que abre o quadro em RESOLUÇÃO CHEIA antes de aceitar o achado.
- **Controle positivo em toda rodada:** o campeão entra junto; se o inspetor não acha a canela faltando, a rodada
  não vale.
- Correção só no módulo DA PEÇA (cada cena é folha: ninguém a importa); nunca em `cf_comum`, `base`, `som`,
  `cf_alongamento`, `cf_fratura_cola` nem no módulo de peça publicada. Depois, re-render na nuvem.
- **Push de módulo de peça da fila trava o portão do publish** (sidecar × motor) até o re-render (~6 min): subir FORA
  da janela do reel e conferir o portão num clone novo.

**Causas já vistas** (procure por elas ao desenhar membro):
- União de contornos com skia PathOps (coxa + canela com o MESMO círculo do joelho) falha em algumas poses e o
  segmento SOME. Conferir a forma unida por ~45 pontos de dentro (coxa, anel do joelho, canela em 3 faixas, pé) e
  refazer com o círculo deslocado 0,4–2,2 px; 5 pontos não bastam (`Projeto_YouTube_Dr_Rafael_Vargas/yt_longo_ponta_pes/
  motor16/kit16.py`, `corpo_perna` e `_pts_dentro_perna`).
- Curva de Bézier com ponto de controle ACIMA do ponto de partida: o contorno dá meia-volta e faz "farpa" (tornozelos
  do `cf_cameralenta_joelho_estala`).
- Eco de movimento com cópias NÍTIDAS separadas (4-6 poses inteiras) = criança com vários pés/cabeças quando pausado;
  usar rastro contínuo (amostras próximas, sem contorno, opacidade baixa).
- Selo, inset, placa ou etiqueta por cima de cabeça/rosto/membro durante a animação; sprite de pé de PERFIL numa
  vista FRONTAL (lê como deformidade num vídeo de ortopedia); comprimento de perna em contrafase no chute (perna
  "mais curta" sem querer).

**Armadilhas do motor de som e de texto** (repasse do chat YouTube, 02/11/2026,
`Projeto_YouTube_Dr_Rafael_Vargas/APRENDIZADOS_VIDEO_LONGO_2026-11.md`):
- `comprimir()` põe 1,6 s de silêncio antes de QUALQUER palavra "manda" (respiro da CTA): `checar_episodio` reprova
  "manda" fora da última frase.
- `som.trilha` quebra em durações em que o último chimbal fica com 1-5 amostras (5,7 / 7,5 / 10,5 / 11,1 s…):
  `checar_stories.trilha_quebra` reprova a duração da tela antes do render. Os reels não usam essa trilha.
- CTA "E manda…" reprova em `legenda.cta_de_envio`: começar por "Manda".
- `alinhar` compara a palavra crua; a voz pode devolver a palavra com pontuação grudada ("canal.").
- O "pop" da palavra destacada no karaokê (em `cf_comum`, compartilhado) cola duas palavras por 1-2 quadros;
  mexer nele muda o hash de TODOS os vídeos aprovados — decisão de lote, não de peça.

**Leitor às cegas — o que aprendemos sobre a régua:** nota ABSOLUTA não prevê distribuição (deu ao Qual dos dois a
mesma diversão do campeão; na vida real, 143 × 25.688). Usar leitor COMPARATIVO (a peça nova ao lado do campeão e de
uma reprovada, ordem girada) e calibrar com peças publicadas de alcance conhecido. Leitores leem chuvisco de VHS,
cronômetro e chips 1×/0,25× como "player travado" e o elástico verde na panturrilha como órtese — conferir se a
leitura muda a mensagem antes de acatar.

## 14. Trava só-Instagram: regenerativa e rosto gravado (09/12/2026; revisão 2 no mesmo dia)

> **27/12/2026 (aprovado pelo Dr.): a trava prende só o ROSTO GRAVADO.** A Regenerativa vai a todos os canais (decisão dele
> de 16/12) e é cobrada pelo CFM, na peça inteira (`cfm_guardrails.problemas_regenerativa`): só adulto, só como
> complemento (desde 28/12/2026, por correção do Dr., "complemento" só se cobra quando a peça cita o PRP ou o ozônio pelo
> nome), nunca em título, gancho ou série, nunca "medicina regenerativa", PRP só nas 4 indicações, nunca em peça de
> criança. O `checar_entretenimento` já aceita `familia: regenerativa`. Onde o texto abaixo a trata como presa, vale esta nota.
>
> **Identificação única** (`animado/base.SIG` e `legenda.ASSINATURA`): "Dr. Rafael Vargas · Médico · CRM-SP 226103 ·
> Ortopedia e Traumatologia · RQE 137901", em todos os quadros desde o 0 e no cartão final. Peças já publicadas não mudam.
>
> **Peça tirada da fila** vai para `acervo_fora_da_fila/`; se o id voltar a uma fila, o CFM volta a bloquear.

Decisão do Dr. de 08/12/2026 (p1796784743445): a frente REGENERATIVA e o ROSTO GRAVADO entram SÓ no Instagram. Regra
única em `distribuicao.py`; o que já existia está congelado em `distribuicao_legado.json` (sha256 fixado em
`distribuicao.SHA256_LEGADO`: mexer na lista sem mudar o código deixa todos os portões vermelhos).

**Toda peça nova declara `so_instagram` (true/false)**, no episódio e no item de `reels.json`/`posts.json` escrito
para ele (o escritor COPIA `familia` e `so_instagram` do episódio, nunca de valor padrão). `familia` regenerativa ou
`formato` gravado exigem `true`, com qualquer grafia do VALOR ("Regenerativa", "rosto_gravado"…). `familia` e
`formato` são lista fechada (`distribuicao.FAMILIAS`/`FORMATOS`): valor novo entra primeiro na lista. O
`checar_entretenimento` ainda não aceita familia regenerativa nem formato gravado: ampliar ANTES de comitar a primeira
peça dessas, senão ela derruba o publish inteiro (falha fechado).

**A CHAVE também tem uma grafia só** (revisão 2): a trava lê só `familia`, `formato` e `so_instagram`. Chave que se
parece com elas sem ser elas — `família` (acento composto ou decomposto), `Formato`, `familia ` (espaço),
`so_Instagram`, `fоrmato` com "о" cirílico — e chave que COMEÇA como uma delas sem ser ela (`formato_video`, `family`,
`format`, `so_ig`; `distribuicao.PREFIXOS_MARCADOR`) reprova em todo portão e PRENDE a peça ao Instagram (dúvida
prende); o escritor recusa a especificação em vez de descartar a chave. Chave de outro nome (`ig_only`, `motif_family`)
a trava não lê: a defesa da peça nova continua sendo o `so_instagram` explícito. O mesmo vale para marcador ANINHADO
de formato (`meta.formato`, `scenes[0].formato`): o `formato` (e os radicais "gravad"/"rosto") a trava lê só no 1º
nível. O TEMA regenerativa, não: ver "Revisão 2b" abaixo. Também reprova: chave com letra fora do alfabeto latino em QUALQUER campo do episódio/item (regra
larga de propósito: campo novo com acento ou emoji no NOME da chave é recusado — escreva o nome do campo sem acento),
chave que não é texto, e chave de marcador REPETIDA no mesmo objeto (JSON das filas, `seo_*.json`, irmão `_yt_`; dict
literal de `episodios*.py` e das especificações de
`gerar_reels`/`reels_batch`/`gerar_conteudo`/`posts_batch1`/`posts_batch2`), porque o leitor ficaria com a última em
silêncio.

**Revisão 2b (09/12/2026, mesmo dia):**
- **Tema escrito fora do campo:** "regenerativ" em QUALQUER texto do episódio, item de fila, metadado ou irmão — chave
  ou valor, em qualquer profundidade (`serie: "Medicina Regenerativa"`, `tags`, a legenda dentro de `scenes`,
  `meta.familia`), com acento, caixa ou letra estrangeira parecida ("е" cirílico) — exige `so_instagram: true` e prende
  a peça ao Instagram. Aninhamento além de 64 níveis não se lê e prende. Hoje nenhum dos 569 dicts reais com o radical
  está sem `so_instagram: true` (o teste confere).
  **Revisão 2c (10/12/2026):** a ressalva de grafia caiu. Antes, 9 grafias escapavam do radical (medidas pelo
  `texto_r2b`, e uma delas renderizada de ponta a ponta para o YouTube): versalete ("ʀᴇɢᴇɴᴇʀᴀᴛɪᴠᴀ", a fonte "small caps"
  dos geradores de legenda; também só "rᴇgenerativa" ou "reɢenerativa"), `1`/`l`/`!`/`|` no lugar do "i", "Ꭱ"
  Cherokee e "ց" armênio. Agora o texto passa por versalete/IPA, Cherokee e armênio parecidos
  (`distribuicao._CONFUSAVEIS`) e pela mesma DOBRA da chave (I/l/1/!/| -> l, 0 -> o; e 3 -> e, 4/@ -> a, 7 -> t),
  aplicada também a uma cópia do radical (`_DOBRA_TEXTO`, `_tem_radical_texto`). "regenerado" (o regenerado ósseo do
  Ilizarov), "regeneração", "degenerativa" e "generativa" seguem livres; nos 23.333 textos reais (episódios, filas,
  `seo_*.json`, irmãos `_yt_`) e nas ~29,6 mil strings de todo .py/.json do repo, nada passou a casar.
  **O que a trava NÃO pega (por decisão, não por grafia):** sinônimo e abreviação do tema — "regeneração", "PRP",
  "plasma rico em plaquetas", "células-tronco", "ortobiologia", "Med. Regen." — não prendem: o radical é só
  "regenerativ", e "regenera*" é o vocabulário do nicho (regenerado ósseo). Peça sobre esses temas fora do Instagram
  depende do `so_instagram: true` explícito e da revisão humana do texto. Ficam de fora também letras de outras
  escritas não listadas e o leet de letras fora do radical.
- **Chave com erro de digitação:** chave de 1º nível a até 2 edições de `familia`/`formato`/`so_instagram`, depois de
  juntar as letras ASCII que se confundem (I/l/1, 0/o, rn/m, vv/w) — `famlia`, `fomrato`, `famiIia`, `fami1ia`,
  `f0rmato`, `so_lnstagram` — é dúvida: reprova e prende (`distribuicao.DISTANCIA_MAX_MARCADOR`). Nenhuma das 44 chaves
  de 1º nível dos dados de hoje (episódios, filas, `seo_*.json`, irmãos `_yt_`) cai nisso.
- **id é nome de arquivo:** só `[a-z0-9_]+` (`distribuicao.ID_VALIDO`; os 339 ids reais conferem). O id
  `/../_preview_gesso_pos_op` era "marcado" e aceito, e o `gerar_reel_voz` gravava o vídeo dele em
  `reels/_preview_gesso_pos_op.mp4`, sobre o Short de outra peça. Agora reprova no `--conferir`, no publish e no
  `gate_youtube` (em QUALQUER `episodios*.py`), não sai do Instagram, e o render recusa antes da 1ª voz/quadro; o
  `gerar_reel_voz` e o `animado/render` conferem o caminho padrão RESOLVIDO (`..` e link simbólico desfeitos) contra
  `reels/_preview_<id>.mp4`.
- **Fontes num processo FILHO:** os `episodios*.py` são importados por `checar_aprovacoes.importar_fontes_isolado`
  (`python -I -B`, sem .pyc da árvore), que devolve as listas como literal Python e termina com uma linha-sentinela com
  o nonce que o pai mandou pela entrada padrão. Filho que morre sem a sentinela, sai com código diferente de 0, passa de
  120 s ou devolve saída que não se lê = NENHUMA fonte conferida: o portão reprova. Antes, `os._exit(0)` num
  `episodios*.py` fazia o `gate_youtube`, o `checar_entretenimento` e o `--conferir` saírem 0 e mudos (regressão medida
  contra 97c144c), e `atexit`, `sys.exit` trocado ou thread viva zeravam ou prendiam o portão. Nenhum portão
  (`checar_entretenimento`, `checar_aprovacoes`, `--conferir`, `--pre-merge`, `gate_youtube`) importa `episodios*.py`
  no próprio processo: o `test_distribuicao` prova com um "veneno" no import (exit 97 se importar; na 8d76005 os
  cinco davam 97). O `checar_cfm` ainda importa 4 módulos e o EPISODES no `main()` (anterior à trava; é o 1º passo do
  publish, e os passos seguintes leem pelo filho). O `checar_aprovacoes --auto-teste` ganhou T15 (`os._exit(0)` no
  import) e T16 (lista mista).
- **Lista mista e episódio que some:** lista que mistura episódio (dict com `id`) com elemento fora do padrão (dict sem
  `id`, texto) é erro de fonte — a varredura antiga pulava a lista INTEIRA em silêncio (o `--conferir` dava OK com 186
  de 220). Todo id da lista congelada tem de estar nas fontes: episódio que some reprova o `--conferir` (saída de
  propósito é `--recongelar`). Episódio com `id` que não é texto também é erro de fonte.

**Legado é por lista e por conteúdo:** id de `posts.json` só é legado se estava em posts no congelamento, e o mesmo
para reels; episódio só é legado se o id E o hash do conteúdo (`distribuicao.hash_episodio`: o JSON canônico da
aprovação SEM o campo `layout`, que 5 módulos atribuem pela POSIÇÃO na lista — incluir um episódio novo trocava o layout
de 9 a 17 legados e os fazia parecer reescritos) batem com o congelado. Editar o TEXTO de um episódio legado no lugar o
torna peça NOVA (ver o procedimento de merge abaixo). Para prender ao IG uma peça legada SEM mexer no episódio:
`so_instagram: true` no item da fila de mesmo id (a variante do YouTube, o `gate_youtube` e o render de série leem a
fila). id com duas cópias de conteúdo diferente em `episodios*.py`, ou dois ids que só diferem na caixa (no Windows são
o mesmo `reels/_preview_<id>.mp4`), reprova.

**Onde cada coisa é cobrada:**
- publish (`checar_entretenimento`): itens de reels/posts, o episódio de onde vem cada item novo, cópia ambígua, id
  repetido em posts e id nas duas filas, item que não é objeto. Rascunho fora da fila NÃO derruba o publish.
- ci-testes: `python test_distribuicao.py` (controles positivos e negativos; roda mesmo se um passo de cima falhar) e
  `python distribuicao.py --conferir` (TODO episódio de TODA série). Rascunho sem `so_instagram` fica vermelho AQUI: é
  o aviso para marcar o episódio antes de ele entrar na fila. Quem PROVA a trava é o `test_distribuicao.py`: das 47
  mutações das travas em distribuicao/checar_entretenimento do 1º commit (26dd7f3), 27 morrem no
  `checar_entretenimento --auto-teste`, e 20 (M07, M08, M10, M12, M18, M19, M23, M24, M25, M26, M28, M29, M30, M31,
  M32, M33, M34, M35, M47, M51) só morrem no `test_distribuicao` — a mensagem do 26dd7f3 dizia mais do que isso.
  Revisão 2 (medida em 9a83ede, clone LF; o teste para no 1º [FALHOU]): 136 mutações — as 74 do 26dd7f3, com as
  strings atualizadas, e 62 das travas novas (chave, escritor, sys.exit, hash, --recongelar, --pre-merge, caixa e nome
  do vídeo, item ilegível, lote vazio, `if` do yml, checar_cfm) — as 136 morrem, todas no `test_distribuicao`. As 3 do
  --pre-merge (M150, M151, M152) re-rodadas em c296661 (controle sintético): mortas.
  Revisão 2b (medida em d9e7303, clone LF, mesmo método): 47 mutações das guardas novas (regra do id, caminho padrão
  resolvido, tema no texto, chave a até 2 edições, lista mista, episódio da lista congelada que some, processo filho e
  o cache dele, portões sem import no próprio processo, renders) — as 47 morrem, 44 no `test_distribuicao` e 3 no
  `checar_aprovacoes --auto-teste`. Três sobreviveram à 1ª rodada e ganharam teste: a regra do id repetida no começo
  de `recusar_fora_do_instagram` (o teste agora exige a recusa pelo id ANTES de ler fontes e filas) e a junção I/l/1 e
  rn/m (os exemplos caíam só pela distância; `fam1I1a` e `forrnatto` só caem com a junção). Os ataques da revisão (id
  `/../_preview_gesso_pos_op`; `os._exit`, `atexit`, `sys.exit` trocado e thread no import; chaves `famlia`,
  `famiIia`, `fomrato` e `serie`; lista com elemento sem `id`), repetidos contra os portões reais: todos reprovam.
- escritores (`animado/anexar`, `anexar_lote_julho`, `publicar_narrativos`, `gerar_reels`, `reels_batch`,
  `gerar_conteudo`, `posts_batch1`, `posts_batch2`), render (`animado/render`, `gerar_reel_voz`,
  `gerar_reel_narrativo`) e caminho do YouTube (`animado/variante_youtube`, `gate_youtube`): recusam ANTES de
  renderizar ou escrever. Vídeo gravado dentro de `reels/` só com o nome da própria peça (`_preview_<id>.mp4`); o
  `--saida` do `animado/render` não aceita pasta `reels/`.
- Fonte que chama `sys.exit()` ao ser importada (script sem a guarda de `__main__`) é fonte que NÃO importou: reprova
  no publish (`checar_entretenimento` e `checar_aprovacoes`), no `--conferir`, no `gate_youtube` e no `checar_cfm`
  (passo BLOQUEIA do publish.yml, que importa 4 módulos de episódios e o EPISODES) — antes saíam com exit 0 em
  silêncio. Nesses CLIs, exit 0 só sai do veredito. Revisão 2b: o mesmo para `os._exit`, `atexit`, `sys.exit` trocado
  e thread num `episodios*.py` (processo filho, acima).

**Escritores de lâmina não anexam peça nova** (correção da revisão 2: o texto anterior dizia que anexavam com o
marcador declarado). O item que `anexar_lote_julho`, `publicar_narrativos`, `gerar_reels` e `reels_batch` montam não
leva `formato`, que todo id novo de `reels.json` exige — então toda peça nova é recusada antes do render, com a
mensagem "só regenera lâmina LEGADA". O que eles ainda fazem: devolver à fila uma lâmina legada (id da lista congelada,
episódio intacto) que saiu dela — `gerar_reels`/`reels_batch` nem isso, porque a especificação deles não é episódio
congelado (por isso o `reels_batch` recusa os reel04–reel30, fora da fila desde 13/09). Peça nova entra por:
vídeo, `animado/anexar` (episódio com `formato` e `so_instagram`); post, `gerar_conteudo`/`posts_batch1`/`posts_batch2`
com `{"formato": "carrossel", "so_instagram": False}` (ou `True`) no 4º elemento da tupla — a especificação inteira
passa pela regra.

**Efeitos conhecidos (não são defeito):**
- `render-reel-narrativo.yml` (`publicar_narrativos`) para, sem renderizar, no primeiro dos 142 episódios Pé no Chão
  que ainda não estão na fila (peça nova).
- O lote isento LEGADO-PRE-GATE só isenta os 18 ids que estavam em reels.json no congelamento; um reel04–reel30 de
  volta à fila exige aprovação clínica.
- Os radicais "gravad" e "rosto" no `formato` são soltos de propósito (falha fechado): um formato futuro com essas
  letras (`voz_gravada`, `rosto_animado`) nasce preso ao Instagram. Pôr um desses em `FORMATOS` sem prender exige
  decisão registrada e mudança dos radicais com teste — não é ajuste.

**Procedimento de merge (antes de subir o branch da trava e a cada rebase sobre o main):**
1. `git fetch` e `git rebase origin/main`. Conflito em `distribuicao_legado.json` ou em `SHA256_LEGADO`: fique com a
   versão do branch; o passo 4 regenera as duas.
2. `python distribuicao.py --pre-merge`: lista o que entrou depois do congelamento — id novo em reels.json/posts.json,
   episódio novo e episódio legado REESCRITO no lugar — e o que os portões cobrariam de cada um. Exit 1 = o 1º
   publish depois do merge pararia a fila INTEIRA.
3. Para cada peça listada, uma das duas saídas:
   - **id NOVO ainda não aprovado/renderizado:** marque o episódio e o item (`so_instagram`, e `formato` no item). Ela
     segue cobrada como peça nova; não entra na lista.
   - **id NOVO já aprovado/publicado, ou episódio legado CORRIGIDO no lugar** (correção de texto, como d9e1afd e
     ee7a7ab): confira o TEXTO (não é regenerativa nem rosto gravado) e aceite no passo 4. Não marque o episódio só
     para passar: mudar o episódio muda o hash da aprovação clínica (reaprovação e re-render).
4. `python distribuicao.py --recongelar --base <SHA do origin/main> --criado-em <AAAA-MM-DD> --aceitar id1,id2`. O
   comando recusa (e não escreve nada) se: algum id entraria sem estar no `--aceitar` (ele lista quais); o `--aceitar`
   tem id que não entra ou peça só-do-IG (essa fica sempre de fora, cobrada como nova); as entradas (filas,
   `aprovacoes.json`, `episodios*.py` e o que eles importam) têm mudança não commitada ou diferem entre `--base` e o
   HEAD; o lote LEGADO-PRE-GATE cresceria. Grava o SHA completo de `--base`; com a mesma data, a lista sai byte a byte
   igual. Ponha o sha256 impresso em `SHA256_LEGADO`.
5. `python distribuicao.py --pre-merge` (tem de dar OK), `python distribuicao.py --conferir`,
   `python checar_aprovacoes.py --auto-teste` e `python test_distribuicao.py`; commit da lista e da constante JUNTOS.

**Conferir como o runner do CI:** clone limpo com fim de linha LF —
`git clone -c core.autocrlf=false -c core.eol=lf <repo>` e `git ls-files --eol` (tudo `i/lf w/lf`) antes de rodar.
O sha256 da lista é calculado com EOL normalizado (CRLF passa), mas teste de mutação, diff byte a byte e regeneração
da lista são comparados no que o runner vê.

**Fora deste repo / adiado:**
- Os motores das outras redes (`Presenca_Online/11_Motores_Redes/_comum/biblioteca.py`) leem reels.json/posts.json e
  ainda não filtram `so_instagram`. Cabe à Coordenação e aos donos dos motores, antes de a primeira peça só-do-IG entrar
  na fila.
- Prova de origem do vídeo do YouTube (adiado): o upload escolhe `reels/_preview_<id>.mp4` pelo id. As travas cobrem o
  id (a peça e todas as cópias) e o nome do arquivo gravado pelos renders, não o CONTEÚDO de um mp4 posto ali por outro
  meio. Proposta: `gerar_reel_voz`/`gerar_reel_narrativo` gravam um irmão `reels/_preview_<id>.json` com
  `hash_episodio` e sha256 do mp4 (como o `animado/render`), e o upload recusa mp4 sem irmão que bata. Exige
  re-renderizar os 59 vídeos atuais das séries do YouTube (nenhum tem irmão): decisão do dono do motor do YouTube.
  Segue adiado na revisão 2b (o id agora não escapa de `reels/_preview_<id>.mp4`, mas o conteúdo do mp4 posto ali por
  outro meio continua sem prova).
