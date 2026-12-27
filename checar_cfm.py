# -*- coding: utf-8 -*-
"""
LINT CFM — roda os guardrails compartilhados (cfm_guardrails.auditar) sobre TODO o conteúdo:
  - EPISODES (roteiros narrados): legenda (contexto público, exige assinatura) + texto das cenas.
  - Bibliotecas PUBLICADAS: reels.json, posts.json, sequences.json, stories.json (legendas).
Saída: lista de VIOLACAO (proibido) e REVISAR (conferir contexto). Idempotente, só leitura.
Rodar: python checar_cfm.py   (use PYTHONIOENCODING=utf-8 no Windows).
Vira gate de publicação: 0 VIOLACAO é o alvo.

COBERTURA ADITIVA (ADVISORY, não bloqueia): auditar_seo_youtube() roda os mesmos guardrails
sobre os metadados PÚBLICOS do YouTube (seo_episodios.json — title/title_alt/description/tags),
que antes NÃO passavam por auditar(). É só AVISO: não entra nas VIOLACOES/BLOQUEIOS do gate IG
(o gate IG e a pipeline do YouTube são desacoplados por design do Rafael).
"""
import json
import os
from cfm_guardrails import auditar, problemas_regenerativa

ROOT = os.path.dirname(os.path.abspath(__file__))


def texto_cenas(ep):
    partes = []
    for sc in ep.get("scenes", []):
        partes += [sc.get("k", "")] + sc.get("sc", []) + [sc.get("sub", ""), sc.get("vo", "")]
    return " ".join(p for p in partes if p)


def auditar_seo_youtube(caminho=None):
    """ADVISORY (aditivo) — fecha a brecha de cobertura: os metadados PÚBLICOS do YouTube
    gerados pelo motor SEO v2 (seo_episodios.json: title/title_alt/description/tags por entrada)
    NÃO passavam por cfm_guardrails.auditar. Aqui rodamos os MESMOS guardrails sobre eles:
      - title, title_alt, description  -> contexto 'publico'
      - tags (juntas)                  -> contexto 'mensagem'
    Esta função só REPORTA — é assim que gate_publicacao.py (Instagram) a consome.
    DECIDIDO (25/07/2026, Rafael): quem BLOQUEIA em VIOLACAO é gate_youtube.py, um gate próprio
    do caminho YouTube que chama esta mesma função e derruba o exit. Os dois canais seguem
    desacoplados de propósito — não promover este advisory dentro do gate do Instagram.

    fail-open RUIDOSO: se seo_episodios.json não existir ou falhar o load, imprime AVISO e
    segue (retorna listas vazias) — NUNCA trava o gate.

    Retorna (violacoes, revisar): cada item = (origem, id, severidade, regra, detalhe).
    """
    violacoes = []
    revisar = []
    if caminho is None:
        caminho = os.path.join(ROOT, "seo_episodios.json")

    if not os.path.exists(caminho):
        print(f"AVISO: SEO YouTube advisory — {os.path.basename(caminho)} nao encontrado; pulando (fail-open).")
        return violacoes, revisar

    try:
        dados = json.load(open(caminho, encoding="utf-8"))
    except Exception as e:
        print(f"AVISO: SEO YouTube advisory — falha ao carregar {os.path.basename(caminho)}: {e} (fail-open).")
        return violacoes, revisar

    # aceita dict {id: entrada} (formato atual do motor v2) ou lista de entradas
    if isinstance(dados, dict):
        entradas = list(dados.items())
    elif isinstance(dados, list):
        entradas = [(e.get("id", "?") if isinstance(e, dict) else "?", e) for e in dados]
    else:
        print("AVISO: SEO YouTube advisory — formato inesperado de seo_episodios.json (fail-open).")
        return violacoes, revisar

    n = 0
    for _id, ent in entradas:
        if not isinstance(ent, dict):
            continue
        n += 1
        # title / title_alt / description: metadados públicos -> contexto 'publico'
        for campo in ("title", "title_alt", "description"):
            txt = ent.get(campo, "")
            if not txt:
                continue
            for sev, regra, det in auditar(txt, "publico"):
                # a regra 'assinatura' é irrelevante p/ title/tag/description do YT (assinatura vai no rodapé
                # do vídeo, não nos metadados) — não conta como aviso relevante desta cobertura.
                if regra == "assinatura":
                    continue
                alvo = violacoes if sev == "VIOLACAO" else revisar
                alvo.append((f"seo_yt:{campo}", _id, sev, regra, det))
        # a entrada inteira (27/12/2026): a Regenerativa pode ir ao YouTube, desde que na forma do CFM
        inteiro = "\n".join(str(ent.get(c) or "") for c in ("title", "title_alt", "description", "tags"))
        violacoes += [("seo_yt:regenerativa", _id, "VIOLACAO", "regenerativa", x) for x in problemas_regenerativa(
            inteiro, f"{ent.get('title', '')}\n{ent.get('title_alt', '')}")]
        # tags juntas: contexto 'mensagem' (não exige assinatura)
        tags = ent.get("tags")
        if isinstance(tags, list) and tags:
            texto_tags = " ".join(str(t) for t in tags)
        elif isinstance(tags, str):
            texto_tags = tags
        else:
            texto_tags = ""
        if texto_tags:
            for sev, regra, det in auditar(texto_tags, "mensagem"):
                alvo = violacoes if sev == "VIOLACAO" else revisar
                alvo.append(("seo_yt:tags", _id, sev, regra, det))

    print(f"SEO YouTube auditado (advisory): {n} entradas")
    return violacoes, revisar


def main(seo_advisory_inline=True):
    """seo_advisory_inline=True imprime o bloco advisory do SEO YouTube ao fim (uso standalone).
    O gate passa False e imprime seu próprio bloco [extra] para não duplicar."""
    violacoes = []   # (origem, id, severidade, regra, detalhe)
    revisar = []

    def registra(origem, _id, issues):
        for sev, regra, det in issues:
            (violacoes if sev == "VIOLACAO" else revisar).append((origem, _id, sev, regra, det))

    # 0) INTEGRIDADE DOS MODULOS DE EPISODIOS (fail-CLOSED) — P0 #2
    # episodios_pe_no_chao.py ESTENDE EPISODES importando 4 modulos, cada um num try/except
    # que apenas imprime "AVISO: ... nao carregado" e SEGUE (fail-open). Se o lag do OneDrive
    # ou um erro de sintaxe derrubar um desses modulos, aquele guard mascara a falha e o gate
    # imprimiria PASS com uma lista EPISODES AMPUTADA. Aqui importamos os 4 modulos DIRETAMENTE
    # (sem passar pelo try/except mascarador): se QUALQUER import propagar exceccao, registramos
    # como VIOLACAO (origem="episodios:import") — assim entra em `violacoes`, o gate soma em
    # `bloqueios` e o exit vira != 0. NUNCA passar em silencio com episodios faltando.
    # NAO edita episodios_pe_no_chao.py nem os modulos de episodios (so os importa).
    import importlib
    for _mod in ("episodios_novos_2026", "episodios_lote_julho_2026",
                 "episodio_apresentacao", "episodios_pos_op"):
        try:
            importlib.import_module(_mod)
        except KeyboardInterrupt:
            raise
        except BaseException as e:  # noqa: BLE001 — revisão 2 da trava só-Instagram (09/12/2026): sys.exit() no import
            registra("episodios:import", _mod,
                     [("VIOLACAO", "integridade_episodios",
                       f"falha ao importar modulo de episodios '{_mod}': "
                       f"{type(e).__name__}: {e} — EPISODES ficaria amputado (fail-closed)")])
            print(f"BLOQUEIO: modulo de episodios '{_mod}' NAO importou: {type(e).__name__}: {e}")

    # 1) EPISODES
    try:
        from episodios_pe_no_chao import EPISODES
        for ep in EPISODES:
            registra("episodio:legenda", ep["id"], auditar(ep.get("caption", ""), "publico"))
            registra("episodio:cenas", ep["id"], auditar(texto_cenas(ep), "mensagem")
                     + [("VIOLACAO", "regenerativa", x) for x in problemas_regenerativa(
                         f"{ep.get('caption', '')}\n{texto_cenas(ep)}", f"{ep.get('serie', '')}\n{ep.get('title', '')}")])
        print(f"EPISODES auditados: {len(EPISODES)}")
    except Exception as e:
        print("AVISO: nao carregou EPISODES:", e)

    # 1b) CARROSSEL.POSTS — fonte publica de 1a classe (P0 #3)
    # carrossel.POSTS e conteudo publico de legenda/tela (9 carrosseis) que ANTES nao passava
    # pelos guardrails CFM. Importar `carrossel` e SEGURO: o render (loop sobre POSTS / EXEMPLO)
    # vive dentro de atualizar_todos()/main-guard, entao um `import carrossel` NAO renderiza nada.
    # Falha ao importar carrossel -> registra em REVISAR (nao passar em silencio), sem travar o gate.
    # Auditamos kicker/title/sub/body de cada slide em contexto 'mensagem' (a assinatura CRM+RQE vai
    # no RODAPE do render, nao no texto — por isso a regra 'assinatura' e ignorada aqui). VIOLACAO
    # cai em `violacoes` (bloqueia via gate); o resto em `revisar` (avisa) — via a MESMA closure.
    try:
        from carrossel import POSTS
    except Exception as e:
        registra("carrossel:POSTS", "carrossel",
                 [("REVISAR", "import_carrossel",
                   f"nao foi possivel importar carrossel.POSTS: {type(e).__name__}: {e}")])
        print("AVISO: nao importou carrossel.POSTS:", e)
    else:
        # try/except PER-POST: um post malformado (nao-dict, slides nao-dict) vira REVISAR
        # isolado daquele post e NAO aborta a auditoria dos demais posts. VIOLACAO real de
        # qualquer post bem-formado segue caindo em `violacoes` (bloqueia via gate).
        n_slides = 0
        for post in POSTS:
            try:
                pid = post.get("id", "?")
                for s in post.get("slides", []):
                    n_slides += 1
                    for campo in ("kicker", "title", "sub", "body"):
                        txt = s.get(campo, "")
                        if not txt:
                            continue
                        issues = [(sev, regra, det) for sev, regra, det in auditar(txt, "mensagem")
                                  if regra != "assinatura"]
                        if issues:
                            registra(f"carrossel:{pid}", pid, issues)
            except Exception as e:
                pid = post.get("id", "?") if isinstance(post, dict) else "?"
                registra(f"carrossel:{pid}", pid,
                         [("REVISAR", "carrossel_post_malformado",
                           f"post malformado ignorado na auditoria CFM: {type(e).__name__}: {e}")])
                print(f"AVISO: post carrossel '{pid}' malformado, pulado:", e)
        print(f"carrossel.POSTS auditado: {len(POSTS)} posts / {n_slides} slides")

    # 2) Bibliotecas publicadas
    sem_texto, total_itens, total_auditados = [], 0, 0
    for arq in ["reels.json", "posts.json", "sequences.json", "stories.json"]:
        p = os.path.join(ROOT, arq)
        if not os.path.exists(p):
            continue
        try:
            d = json.load(open(p, encoding="utf-8"))
            itens = d if isinstance(d, list) else []
            n = 0
            for it in itens:
                if not isinstance(it, dict):
                    continue
                # v2 (19/09/2026, achado D5): auditar SO' `caption` deixava sequencia inteira de
                # fora — 150 itens sem caption liam "0 legendas auditadas ... VIOLACOES: 0",
                # cobertura ZERO lida como resultado limpo. Agora entra toda superficie de texto
                # que o item tiver (a mesma de publish._texto_auditavel), e o relatorio diz
                # X DE Y: ausencia de texto passa a ser um numero visivel, nao silencio.
                partes = [it[k] for k in ("caption", "label", "theme", "titulo", "title", "alt", "alt_text")
                          if isinstance(it.get(k), str) and it[k].strip()]
                for colecao in ("scenes", "slides", "frames"):
                    for el in (it.get(colecao) or []):
                        if isinstance(el, dict):
                            partes += [v for v in el.values() if isinstance(v, str) and v.strip()]
                        elif isinstance(el, str) and el.strip():
                            partes.append(el)
                texto = "\n".join(partes)
                if texto.strip():
                    # Sequencia e story sao formatos em que a identificacao vive no RENDER
                    # (o template desenha "Médico · CRM-SP … · RQE …" no rodape de TODO frame) e
                    # o texto do JSON e' o roteiro. Exigir a assinatura DENTRO do roteiro viraria
                    # 198 VIOLACOES falsas de uma vez — alarme permanente e' pior que alarme
                    # nenhum. Em reel e carrossel a legenda E' o que a pessoa le: la' continua
                    # VIOLACAO (e' o que pegou qa_gesso_molhar, qa_tirar_placa e qa_cigarro_osso).
                    assina_no_texto = arq in ("reels.json", "posts.json")
                    registra(arq, it.get("id", "?"),
                             auditar(texto, "publico", exigir_assinatura_texto=assina_no_texto)
                             + [("VIOLACAO", "regenerativa", x) for x in problemas_regenerativa(
                                 texto, "\n".join(str(it.get(k) or "") for k in
                                                  ("serie", "label", "theme", "titulo", "title")), it.get("familia"))])
                    n += 1
                else:
                    sem_texto.append(f"{arq}:{it.get('id','?')}")
            total_itens += len(itens)
            total_auditados += n
            print(f"{arq}: {n} de {len(itens)} itens auditados"
                  f"{'' if n == len(itens) else f' — {len(itens) - n} SEM superficie de texto'}")
        except Exception as e:
            print(f"AVISO: {arq}:", e)

    # Relatório
    print("\n=== LINT CFM ===")
    # v2 (19/09/2026): separar FILA VIVA de ACERVO PUBLICADO. Ao ligar a exigencia de
    # "Médico" (achado D5) apareceram 44 violacoes de assinatura nas FONTES de episodio —
    # 43 delas sao pecas que JA FORAM AO AR entre 10/06 e 31/07, antes do conserto de 02/08.
    # Legenda publicada nao se conserta reescrevendo o .py: o texto ja' esta no Instagram.
    # Bloquear por isso deixaria o portao vermelho para sempre por uma divida que nao tem
    # conserto no repo — e alarme que nunca apaga e' alarme que ninguem le (licao da casa).
    # Entao: o que ainda PODE ser publicado bloqueia; o que ja' foi ao ar e' reportado como
    # divida historica, com numero visivel, e NAO bloqueia.
    try:
        _pub = {e["id"] for e in json.load(
            open(os.path.join(ROOT, "state", "published.json"), encoding="utf-8"))["published"]}
    except Exception as e:                                    # noqa: BLE001
        print(f"::warning::checar_cfm: nao consegui ler state/published.json ({e}) — "
              f"tratando TODA violacao como viva (fail-CLOSED).")
        _pub = set()
    # 27/12/2026: peça TIRADA da fila por decisão (acervo_fora_da_fila/*.json) não vai ao ar; a fonte dela fica como está
    # (episódio legado tem hash congelado). Se o id voltar a QUALQUER fila, volta a bloquear.
    import glob
    _fila, _fora = set(), set()
    for _a in ("reels.json", "posts.json", "sequences.json", "stories.json", "stories_cf.json"):
        if os.path.exists(os.path.join(ROOT, _a)):
            _fila |= {i.get("id") for i in json.load(open(os.path.join(ROOT, _a), encoding="utf-8")) if isinstance(i, dict)}
    for _a in glob.glob(os.path.join(ROOT, "acervo_fora_da_fila", "*.json")):
        _fora |= {i["id"] for i in json.load(open(_a, encoding="utf-8"))["itens"]}
    _fora -= _fila
    historicas = [v for v in violacoes if v[1] in _pub or v[1] in _fora]
    violacoes = [v for v in violacoes if v[1] not in _pub and v[1] not in _fora]

    cobertura = (100.0 * total_auditados / total_itens) if total_itens else 0.0
    print(f"COBERTURA: {total_auditados} de {total_itens} itens de biblioteca com texto auditado "
          f"({cobertura:.1f}%)" + (f" | {len(sem_texto)} sem nenhuma superficie de texto" if sem_texto else ""))
    if sem_texto:
        print("  sem texto:", ", ".join(sem_texto[:10]), "..." if len(sem_texto) > 10 else "")
        print("  (sequencia sem texto: rode `python sincronizar_texto_sequencias.py`;"
              " item cuja fonte nao existe mais no repo fica registrado aqui de proposito)")
    if historicas:
        regras = {}
        for _o, _i, _s, regra, _d in historicas:
            regras[regra] = regras.get(regra, 0) + 1
        print(f"DIVIDA HISTORICA (peca JA PUBLICADA — nao bloqueia, nao tem conserto no repo): "
              f"{len(historicas)} em {len({v[1] for v in historicas})} peca(s) -> {regras}")
        print("   ", ", ".join(sorted({v[1] for v in historicas})[:8]),
              "..." if len({v[1] for v in historicas}) > 8 else "")
    print("VIOLACOES (proibido — corrigir):", len(violacoes))
    for origem, _id, sev, regra, det in violacoes:
        print(f"   [VIOLACAO] {origem:22s} {str(_id):26s} {regra}: {det}")
    # REVISAR: agrupar por regra (costuma ter muito da 'assinatura' falso-positivo de cena)
    from collections import Counter
    porreg = Counter(r[3] for r in revisar)
    print("\nREVISAR (conferir contexto):", len(revisar), "->", dict(porreg))
    # mostra os REVISAR que NAO sao 'assinatura' (esses sao os que importam)
    relevantes = [r for r in revisar if r[3] != "assinatura"]
    for origem, _id, sev, regra, det in relevantes[:40]:
        print(f"   [REVISAR]  {origem:22s} {str(_id):26s} {regra}: {det}")

    # --- COBERTURA ADITIVA (ADVISORY): metadados públicos do YouTube (seo_episodios.json) ---
    # Fecha a brecha em que title/title_alt/description/tags do motor SEO v2 NÃO passavam
    # pelos guardrails CFM. Reporta SOMENTE — NÃO entra nas VIOLACOES/BLOQUEIOS do gate IG.
    # Só imprime aqui quando NÃO for o gate a chamar (o gate imprime seu próprio bloco [extra]),
    # para evitar duplicação. Ao rodar `python checar_cfm.py` direto, mostra o advisory.
    if seo_advisory_inline:
        seo_viol, seo_rev = auditar_seo_youtube()
        imprimir_seo_advisory(seo_viol, seo_rev)

    return violacoes, revisar, total_auditados


def imprimir_seo_advisory(seo_viol, seo_rev):
    """Imprime o bloco ADVISORY da cobertura SEO YouTube (não afeta exit/bloqueios)."""
    print("\n--- SEO YouTube (CFM advisory — NAO bloqueia) ---")
    print(f"VIOLACAO={len(seo_viol)}  REVISAR={len(seo_rev)}")
    for origem, _id, sev, regra, det in seo_viol:
        print(f"   [VIOLACAO] {origem:16s} {str(_id):26s} {regra}: {det}")
    for origem, _id, sev, regra, det in seo_rev[:40]:
        print(f"   [REVISAR]  {origem:16s} {str(_id):26s} {regra}: {det}")


if __name__ == "__main__":
    # v1.6 (11/09/2026): ate aqui o main() descartava o retorno e o script SEMPRE saia 0.
    # O step advisory do publish.yml e' `python checar_cfm.py || echo "::warning::..."` —
    # com exit fixo em 0 o `||` era codigo morto: uma VIOLACAO real de CFM nao acendia
    # NADA (provado com semente: 5 VIOLACOES, exit 0). REVISAR nao muda o exit, senao os
    # ~30 REVISAR cronicos do acervo viravam alarme permanente (falso alarme e' pior que
    # ausencia). Import local para nao mexer no topo do arquivo.
    import sys as _sys
    # revisão 2 da trava só-Instagram (09/12/2026): sys.exit(0) de um módulo importado DENTRO do main() (episodios*.py
    # ou outro script sem a guarda de __main__) encerrava este portão BLOQUEANTE com exit 0 sem veredito — o exit 0 só
    # sai do veredito; o resto vira REPROVADO (falha fechado)
    try:
        _viol, _rev, _total_auditados = main()
    except SystemExit as _e:
        if _e.code in (0, None):
            print("REPROVADO: o checador CFM foi encerrado por sys.exit(0) de um módulo importado ANTES do veredito — "
                  "sem veredito não há aprovação")
            _sys.exit(1)
        raise
    # Universo vazio NAO e' aprovacao (licao da casa): se nada foi auditado, isto aqui nao
    # mediu conformidade nenhuma e nao pode sair verde.
    if _total_auditados == 0:
        print("REPROVADO: ZERO itens auditados — universo vazio nao e' resultado limpo.")
        _sys.exit(1)
    _sys.exit(1 if _viol else 0)
