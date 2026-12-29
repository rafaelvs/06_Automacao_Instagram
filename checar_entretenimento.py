#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
checar_entretenimento.py — portão da GERAÇÃO NOVA (episodios_entretenimento.py + as entradas
dela em reels.json). Roda no CI (ci-testes.yml) e ANTES de cada publicação (publish.yml). Não
importa skia: roda em runner leve.

O que reprova (exit 1):
  1. Episódio mal formado (campos, tamanhos, conversa começando pelo paciente, CTA que não pede
     ENVIO a alguém — "Manda um direct" não passa).
  2. Qualquer texto do episódio (tela, voz, legenda, CTA da legenda, rótulos de tela) com VIOLAÇÃO CFM.
  3. Entrada da fila de um episódio da geração nova (achada pelo `formato` OU pelo id) com:
     formato ausente/divergente; vídeo que não é reels/_preview_<id>.mp4 ou não existe; legenda
     diferente da gerada do episódio aprovado (troca de texto sem reaprovação); sem `voz_ia: true`
     E sem a linha "voz digital (IA)" (as duas: uma liga o rótulo da Meta, a outra é a declaração
     da legenda); `scenes` diferente do texto do episódio (o portão CFM do publish lê `scenes`).
  4. Vídeo não amarrado ao texto: o arquivo-irmão reels/_preview_<id>.json (gravado pelo render)
     falta, foi gerado de OUTRO texto (hash do episódio) ou de outro motor (hash dos módulos de
     animado/ usados), ou registra texto desenhado na tela que não está no episódio.
     EXCEÇÃO (08/11/2026): reel JÁ PUBLICADO (id em state/published.json) fica CONGELADO quanto ao MOTOR — o
     vídeo no ar não muda e as stories aprovadas fixam o sha256 do mp4 publicado (checar_stories: reel_sha256),
     então mudar animado/ não cobra re-render dele. Todas as outras checagens continuam valendo para ele.
     MENOS o reel que este run vai publicar por FORCE_ID (publish.yml passa o env; ou --forcar <id>): o FORCE do
     publish.py acha o id em reels.json sem olhar `done`, então republicar um reel congelado sairia com o vídeo
     de motor velho como post NOVO. O id forçado sai de `publicados` e é cobrado como qualquer peça da fila.
  5. id repetido na fila; universo vazio (nenhum episódio) — vazio não é aprovação.
  6. TRAVA SÓ-INSTAGRAM (09/12/2026; decisão do Dr. de 08/12, p1796784743445: rosto gravado só no
     Instagram; a regenerativa saiu da trava em 27/12/2026 — regra única em distribuicao.py). Legado é POR LISTA (reels.json, posts.json) e episódio legado é id
     E conteúdo (hash), tudo congelado em distribuicao_legado.json (sha256 fixado no código). O pulo de "lâmina
     antiga" (item sem formato e sem episódio) vale SÓ para id de legado.reels. Reprova: item novo na fila sem
     `formato`; item novo (de reels.json ou posts.json) sem `so_instagram` booleano explícito, e o episódio de onde
     ele vem também, se for novo ou reescrito; formato gravado sem so_instagram: true (até em
     legado; grafia normalizada e lista fechada); item que diverge do episódio (familia/so_instagram são COPIADOS
     dele) ou que afrouxa episódio só-do-IG (qualquer cópia de mesmo id); episódio com cópia ambígua; id repetido em
     posts.json ou nas duas filas; lista legada adulterada. posts.json não tinha portão aqui: passa pela mesma regra
     (sem mudar os passos do publish.yml). Episódio que não está na fila (rascunho, série só do YouTube) NÃO derruba
     este portão: é cobrado no ci-testes (distribuicao.py --conferir), no render e no caminho do YouTube.
Os 4 FORMATOS NOVOS de vídeo (regra_reels.FORMATOS_NOVOS: qual_dos_dois, mito_na_prova, camera_lenta, chama_o_var —
Rafael, 24-26/10/2026) têm as MESMAS exigências do COMO FUNCIONA: cena com módulo, roteiro de 50-95 palavras
terminando na CTA de envio, `tela`, vídeo + irmão amarrados ao texto, legenda gerada do episódio, voz de IA declarada.

Uso:
  python checar_entretenimento.py              # confere
  python checar_entretenimento.py --auto-teste # prova que cada checagem reprova de verdade
"""
import ast
import copy
import hashlib
import json
import os
import re
import sys

# reconfigure (e nao um TextIOWrapper novo): quem importa este modulo ja pode ter
# embrulhado o stdout, e o embrulho antigo, ao ser coletado, FECHA o buffer — o
# render de 19/10 perdeu 3 videos prontos com "I/O operation on closed file".
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
ANIMADO = os.path.join(ROOT, "animado")

import regra_reels  # noqa: E402  (fonte única dos nomes dos formatos; não importa nada pesado)

# conversa + COMO FUNCIONA + os 4 formatos novos (Rafael, 24-26/10/2026). Os formatos novos são "COMO FUNCIONA com
# outra mecânica": passam pelo MESMO ramo de checagem (cena, roteiro, tela) — só a conversa tem ramo próprio.
FORMATOS = {"conversa", "como_funciona", *regra_reels.FORMATOS_NOVOS}
SIG = "Dr. Rafael Vargas · Médico · CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901"   # linha única (27/12/2026) = animado/base.SIG
SIG_ANTIGA = "Dr. Rafael Vargas · Médico · CRM-SP 226103 · RQE 137901"             # vídeos já publicados
DISC = "Conteúdo educativo · não substitui avaliação médica · voz digital (IA)"
TAIL_IA = "Narração com voz digital (IA)."
# texto de interface que toda peça desenha (identificação CFM, selo, estado do contato)
TELA_GENERICA = {SIG, SIG_ANTIGA, DISC, "Dr. Rafael Vargas · Médico",
                 "CRM-SP 226103 · Ortopedia e Traumatologia · RQE 137901", "@rafaelvargasmd", "Dr. Rafael Vargas · Médico ortopedista", "CRM-SP 226103 · RQE 137901 · @rafaelvargasmd",
                 "COMO FUNCIONA", "digitando…", "falando…", "online"}
_PONT = re.compile(r"[.,:;!?—…\"“”()]")


def _icones_do_pacote():
    """Chaves do dict ICONES de animado/icones.py, lidas por AST (o CI leve não tem skia).
    Lista à mão dessincronizava: ícone novo desenhado e o portão ainda recusando."""
    arv = ast.parse(open(os.path.join(ANIMADO, "icones.py"), encoding="utf-8").read())
    for no in arv.body:
        if isinstance(no, ast.Assign) and any(getattr(t, "id", "") == "ICONES" for t in no.targets):
            return {k.value for k in no.value.keys}
    raise SystemExit("ERRO: animado/icones.py sem o dict ICONES — portão cego, não aprova nada.")


def _cenas_do_pacote():
    """Cena de COMO FUNCIONA = módulo animado/cf_<nome>.py que define `render` no nível de cima
    (def ou atribuição). cf_comum.py e afins, sem `render`, não são cena."""
    cenas = set()
    for f in os.listdir(ANIMADO):
        if not (f.startswith("cf_") and f.endswith(".py")):
            continue
        arv = ast.parse(open(os.path.join(ANIMADO, f), encoding="utf-8").read())
        for no in arv.body:
            if (isinstance(no, ast.FunctionDef) and no.name == "render") or (
                    isinstance(no, ast.Assign) and any(getattr(t, "id", "") == "render" for t in no.targets)):
                cenas.add(f[:-3]); break
    return cenas


ICONES = _icones_do_pacote()
CENAS = _cenas_do_pacote()


# ------------------------------------------------------------------ derivações do episódio
def textos(ep):
    """Toda superfície de texto do episódio (tela, voz, legenda) — o que o CFM audita."""
    t = list(ep.get("gancho", [])) + [f.get("texto", "") for f in ep.get("falas", [])] + list(ep.get("roteiro", []))
    t += list(ep.get("tela", []))
    return [x for x in t + [ep.get("cta", ""), ep.get("cta_legenda", ""), ep.get("legenda", ""),
                            ep.get("personagem", "")] if x]


def cenas_de(ep):
    """O texto que vai em reels.json -> scenes, que é o que os portões CFM do publish (publish._cfm_guard
    e checar_cfm.py) auditam: a fala E o texto escrito na tela (gancho, personagem, rótulos `tela`).
    Antes só a fala ia; o gancho em 86 pt ficava fora do backstop de publicação (auditoria 19/10)."""
    tela = [{"tela": s} for s in list(ep.get("gancho", [])) + ([ep["personagem"]] if ep.get("personagem") else [])
            + list(ep.get("tela", []))]
    if ep["formato"] == "conversa":
        return [{"quem": f["quem"], "vo": f["texto"]} for f in ep["falas"]] + [{"quem": "F", "vo": ep["cta"]}] + tela
    return [{"vo": s} for s in ep["roteiro"]] + tela


def legenda_de(ep):
    """A legenda que a fila TEM de ter para este episódio (o anexar grava exatamente isto)."""
    import legenda
    legenda.CTA_POR_ID[ep["id"]] = ep.get("cta_legenda") or ep["cta"]
    return legenda.normalizar(f"{ep['legenda']}\n\n{TAIL_IA}", "reel", ep["id"], fam=ep["familia"])


def video_de(ep):
    return f"reels/_preview_{ep['id']}.mp4"


def sidecar_de(ep):
    return f"reels/_preview_{ep['id']}.json"


def hash_episodio(ep):
    from checar_aprovacoes import hash_canonico
    return hash_canonico(ep)


def modulos_do_motor(ep):
    """Módulos de animado/ que produzem o vídeo do episódio: o de entrada (conversa ou a cena) e
    tudo o que ele importa de dentro do pacote, transitivamente (lido por AST)."""
    pend = ["conversa" if ep["formato"] == "conversa" else ep["cena"]]; vistos = set()
    while pend:
        m = pend.pop()
        if m in vistos or not os.path.exists(os.path.join(ANIMADO, m + ".py")):
            continue
        vistos.add(m)
        arv = ast.parse(open(os.path.join(ANIMADO, m + ".py"), encoding="utf-8").read())
        for no in ast.walk(arv):
            if isinstance(no, ast.ImportFrom) and no.level == 1:
                pend += [no.module] if no.module else [a.name for a in no.names]
    return sorted(vistos)


def hash_motor(ep):
    h = hashlib.sha256()
    for m in modulos_do_motor(ep):
        h.update(m.encode() + b"\0")
        h.update(open(os.path.join(ANIMADO, m + ".py"), "rb").read().replace(b"\r\n", b"\n"))
    return "sha256:" + h.hexdigest()


def _norm(w):
    return _PONT.sub("", w).strip().lower()


def tela_fora_do_episodio(ep, desenhados):
    """Textos desenhados que o episódio não contém. Frase/rótulo: tem de estar em `tela`, no
    gancho, no personagem ou na interface genérica. Palavra solta (legenda karaokê, balões da
    conversa): tem de ser palavra do texto falado/escrito do episódio."""
    explicito = set(ep.get("tela", [])) | set(ep.get("gancho", [])) | {ep.get("personagem", "")} | TELA_GENERICA
    palavras = set()
    for s in [f["texto"] for f in ep.get("falas", [])] + list(ep.get("roteiro", [])) + [ep.get("cta", "")]:
        palavras |= {_norm(w) for w in s.split()}
    return sorted(s for s in desenhados
                  if s not in explicito and not (len(s.split()) == 1 and _norm(s) in palavras))


def cta_ok(cta):
    import legenda
    return legenda.cta_de_envio(cta)


# ------------------------------------------------------------------ checagens
def _distribuicao_do_episodio(ep, legado):
    """Marcador só-Instagram do episódio (distribuicao.problemas_marcador; episódio NOVO = id fora da lista OU
    conteúdo diferente do congelado). Lista legada ilegível = reprova."""
    import distribuicao as D
    if legado is None:
        try:
            legado = D.carregar_legado()
        except D.LegadoInvalido as e:
            return [f"distribuição (episódio): {e}"]
    return [f"distribuição (episódio): {x}" for x in D.problemas_marcador(ep, D.motivo_episodio_novo(ep, legado))]


# Já publicados com a frase que NEGA estética (até 27/12/2026 a negação passava). O texto do episódio no ar não se edita
# (hash_episodio amarra o vídeo e as stories aprovadas); a legenda se corrige no app. Lista FECHADA: peça nova não entra.
ESTETICA_JA_NO_AR = frozenset({"cf_transporte_osseo", "cf_fixador_circular"})


def checar_episodio(ep, legado=None, distribuicao=True):
    """`legado`: distribuicao.Legado (None = lê distribuicao_legado.json; o render chama assim e recusa episódio NOVO
    ou REESCRITO sem so_instagram antes do 1º quadro). `distribuicao=False`: só forma e CFM — o portão do publish
    cobra o marcador pela FILA (episódio de item novo), para rascunho fora da fila não derrubar a publicação."""
    # trava só-Instagram PRIMEIRO: vale até para formato que este portão ainda não conhece (ex.: gravado)
    p = _distribuicao_do_episodio(ep, legado) if distribuicao else []
    f = ep.get("formato")
    if f not in FORMATOS:
        return p + [f"formato inválido {f!r}"]
    for campo in ("id", "serie", "familia", "cta", "legenda"):
        if not ep.get(campo):
            p.append(f"falta {campo}")
    if ep.get("familia") not in ("reconstrucao", "pediatria", "regenerativa"):
        p.append("familia tem de ser reconstrucao|pediatria|regenerativa")
    # a peça INTEIRA (27/12/2026): regenerativa só adulto, nunca título, 'complemento' só com PRP/ozônio; peça de criança não trata disso
    from cfm_guardrails import problemas_regenerativa
    p += [f"CFM regenerativa: {x}" for x in problemas_regenerativa(
        "\n".join(textos(ep)), "\n".join([str(ep.get("serie", "")), *map(str, ep.get("gancho", []))]), ep.get("familia"))]
    for campo in ("cta", "cta_legenda"):
        if campo in ep and not cta_ok(str(ep.get(campo, ""))):
            p.append(f"{campo} tem de pedir ENVIO a alguém ('Manda pra quem…'), sem contato/agenda: {ep.get(campo)!r}")
    g = ep.get("gancho", [])
    if len(g) != 2 or any(len(x) > 24 for x in g):
        p.append("gancho = 2 linhas de até 24 caracteres")
    if f == "conversa":
        if ep.get("icone") not in ICONES:
            p.append(f"icone {ep.get('icone')!r} fora de {sorted(ICONES)}")
        falas = ep.get("falas", [])
        if not falas or falas[0].get("quem") != "P":
            p.append("a conversa começa pelo paciente (P)")
        for a, b in zip(falas, falas[1:]):
            if a.get("quem") == b.get("quem"):
                p.append("falas P/F têm de alternar"); break
        for x in falas:
            lim = 50 if x.get("quem") == "P" else 110
            if len(x.get("texto", "")) > lim:
                p.append(f"fala {x.get('quem')} com {len(x['texto'])} caracteres (máx {lim}): {x['texto'][:40]!r}")
        if len(ep.get("cta", "")) > 60:
            p.append("CTA longa demais (máx 60)")
    else:
        if ep.get("cena") not in CENAS:
            p.append(f"cena {ep.get('cena')!r} sem módulo conhecido {sorted(CENAS)}")
        rot = ep.get("roteiro", [])
        if not rot or rot[-1] != ep.get("cta"):
            p.append("a última frase do roteiro tem de ser a CTA")
        # comprimir() (cf_fratura_cola, usado por cf_comum e 26 cenas) põe 1,6 s de silêncio antes de QUALQUER palavra
        # "manda" — é o respiro da CTA; no meio do roteiro vira pausa estranha (aprendizado do vídeo longo do YouTube,
        # 02/11/2026). A palavra "manda" só na última frase.
        meio = [s for s in rot[:-1] if re.search(r"(?<!\w)manda(?!\w)", s, re.I)]
        if meio:
            p.append(f"'manda' antes da CTA ganha 1,6 s de silêncio no comprimir(): {meio[0][:50]!r}")
        n = sum(len(s.split()) for s in rot)
        if not 50 <= n <= 95:
            p.append(f"roteiro com {n} palavras (faixa 50-95)")
        tela = ep.get("tela")
        if not isinstance(tela, list) or any(not isinstance(x, str) or not x or len(x) > 40 for x in tela):
            p.append("tela = lista dos rótulos que a cena desenha (texto de até 40 caracteres)")
    from cfm_guardrails import auditar
    for s in textos(ep):
        for sev, regra, det in auditar(f"{s} · {SIG}", contexto="publico"):
            if sev == "VIOLACAO" and not (regra == "estetica_alongamento" and ep["id"] in ESTETICA_JA_NO_AR):
                p.append(f"CFM {regra}: {det} — {s[:50]!r}")
    return p


def _ler_sidecar_disco(rel):
    c = os.path.join(ROOT, rel.replace("/", os.sep))
    if not os.path.exists(c):
        return None
    with open(c, encoding="utf-8") as f:
        return json.load(f)


def _existe_disco(rel):
    return os.path.exists(os.path.join(ROOT, rel.replace("/", os.sep)))


def checar_fila(eps, reels, ler_sidecar=_ler_sidecar_disco, existe=_existe_disco, publicados=frozenset(),
                legado=None, fontes=None):
    """`publicados`: ids já no ar (state/published.json). Para eles NÃO se cobra o hash do motor: o vídeo
    publicado não muda, e re-renderizar trocaria o sha256 do mp4 que as stories aprovadas fixam
    (checar_stories reprovaria as stories do reel). O resto vale igual, porque nada daquilo depende do motor:
    vídeo/irmão existem e são os do episódio, legenda e `scenes` = as do episódio (o portão CFM e as stories
    leem isso), hash do EPISÓDIO (texto de episódio publicado não se edita por baixo do vídeo no ar: o remédio
    é reverter o texto, não re-renderizar), texto desenhado registrado e dentro do episódio, voz de IA.
    `legado` (distribuicao.Legado; None = lê distribuicao_legado.json): trava só-Instagram — só id de legado.reels
    sem formato pula este portão como lâmina antiga, e todo item passa pela regra de distribuição (item 6 do
    cabeçalho). O item de um episódio do entretenimento é AMARRADO a ele (vídeo, legenda, `scenes`, irmão): legado se
    o id está em legado.reels ou se o episódio é legado intacto; NOVO se o episódio é novo ou foi reescrito.
    `fontes` ({id: episódio | [cópias]} de TODAS as séries; None = só `eps`): o item é conferido contra TODA cópia de
    episódio de mesmo id em QUALQUER série — a fila não afrouxa episódio só-do-Instagram de outra série (outros
    motores leem reels.json)."""
    import distribuicao as D
    import legenda
    p = []
    if legado is None:
        try:
            legado = D.carregar_legado()
        except D.LegadoInvalido as e:
            p.append(f"distribuição (fila): {e}")
            legado = D.LEGADO_VAZIO                   # lista ilegível: todo id é cobrado como novo (falha fechado)
    por_id = {e["id"]: e for e in eps}
    fontes = D.normalizar_fontes(fontes)
    ids = [it.get("id") for it in reels]
    for d in sorted({i for i in ids if ids.count(i) > 1}):
        p.append(f"{d}: id repetido na fila ({ids.count(d)}x) — a agenda mostraria peça que não sai")
    for it in reels:
        f = it.get("formato"); iid = it.get("id")
        # trava só-Instagram ANTES de qualquer `continue`: vale para lâmina, formato desconhecido (gravado) e formato novo
        kw_d = dict(origem=por_id.get(iid), episodios=fontes.get(iid, []), amarrado=iid in por_id)
        p += [f"{iid}: distribuição (fila): {x}"
              for x in D.problemas_item(it, legado, "reels.json", exige_formato=False, **kw_d)]
        p += [f"{iid}: distribuição (episódio): {x}" for x in D.problemas_episodios_da_peca(it, legado, **kw_d)]
        if not f and iid not in por_id:
            if iid in legado.reels:
                continue                              # lâmina antiga (id de legado.reels): fora deste portão
            p.append(f"{iid}: id NOVO sem `formato` na fila — o pulo de lâmina antiga vale só para id de reels.json "
                     f"no congelamento (distribuicao_legado.json); peça nova entra com formato e so_instagram explícitos")
            continue
        if f and f not in FORMATOS:
            p.append(f"{iid}: formato {f!r} desconhecido"); continue
        ep = por_id.get(iid)
        if not ep:
            p.append(f"{iid}: entrada de formato novo SEM episódio em episodios_entretenimento.py"); continue
        if f != ep["formato"]:
            p.append(f"{iid}: formato da fila ({f!r}) diverge do episódio ({ep['formato']}) — sem ele a peça "
                     f"cairia na cota de lâminas e escaparia deste portão")
        if it.get("video") != video_de(ep):
            p.append(f"{iid}: vídeo {it.get('video')!r} não é o do episódio ({video_de(ep)})")
        elif not existe(it["video"]):
            p.append(f"{iid}: vídeo {it.get('video')!r} NÃO existe no repo — publicar falharia")
        cap = it.get("caption", "")
        # Legenda de peça JÁ NO AR não se audita (mesmo escopo do checar_legenda): mexer no JSON não muda o
        # post, e editar o episódio trocaria o hash por baixo do vídeo publicado. Regra nova de legenda (ex.:
        # estética, 27/11) vale para a FILA; o que já saiu se corrige no app, à mão.
        if iid not in publicados:
            for v in legenda.validar(cap, "reel"):
                p.append(f"{iid}: legenda — {v}")
            try:
                if cap != legenda_de(ep):
                    p.append(f"{iid}: legenda da fila diverge da gerada do episódio aprovado — refaça com animado.anexar")
            except (ValueError, KeyError) as x:
                # KeyError (09/12/2026): familia sem menção em legenda.MENCOES (ex.: 'regenerativa') derrubava o portão
                # com traceback em vez de reprovar com motivo
                p.append(f"{iid}: a legenda do episódio não normaliza ({type(x).__name__}: {x})")
        if it.get("voz_ia") is not True or "voz digital (ia)" not in cap.lower():
            p.append(f"{iid}: declaração de IA incompleta (exige voz_ia: true, que liga o rótulo da Meta, E a "
                     f"linha 'voz digital (IA)' na legenda)")
        if it.get("scenes") != cenas_de(ep):
            p.append(f"{iid}: `scenes` diverge do texto do episódio — o portão CFM leria outra coisa")
        sc = ler_sidecar(sidecar_de(ep))
        if sc is None:
            p.append(f"{iid}: falta {sidecar_de(ep)} — vídeo sem prova de qual texto o gerou (re-renderize)")
            continue
        publicado = iid in publicados
        if sc.get("hash_episodio") != hash_episodio(ep):
            p.append(f"{iid}: o vídeo foi renderizado de OUTRO texto (hash do episódio mudou) — "
                     + ("JÁ PUBLICADO: reverta o texto do episódio (re-render trocaria o vídeo das stories aprovadas)"
                        if publicado else "re-renderize"))
        if not publicado and sc.get("hash_motor") != hash_motor(ep):    # publicado = congelado quanto ao motor
            p.append(f"{iid}: o motor (animado/{', '.join(modulos_do_motor(ep))}) mudou depois do render — re-renderize")
        fora = tela_fora_do_episodio(ep, sc.get("textos_tela") or [])
        if fora:
            p.append(f"{iid}: texto desenhado na tela fora do episódio: {fora[:6]}")
        if not sc.get("textos_tela"):
            p.append(f"{iid}: o render não registrou o texto desenhado — prova ausente")
    return p


def checar_declaracao_ia(reels, publicados):
    """TODO reel pendente (geração nova OU lâmina) declara a voz explicitamente e de forma coerente:
    `voz_ia` booleano E a linha "voz digital (IA)" na legenda se e só se voz_ia for verdadeiro.
    Auditoria 19/10: 16 lâminas narradas pelo Antonio (lote julho) estavam na fila sem nenhum dos
    dois — sairiam sem o rótulo de IA que a Meta exige, e nenhum portão olhava lâmina."""
    p = []
    for it in reels:
        iid = it.get("id")
        if iid in publicados:
            continue
        v = it.get("voz_ia"); marca = "voz digital (ia)" in (it.get("caption") or "").lower()
        if not isinstance(v, bool):
            p.append(f"{iid}: reel pendente sem voz_ia explícito (true/false) — não saber se tem voz não é não ter voz")
        elif v != marca:
            p.append(f"{iid}: declaração de IA incoerente: voz_ia={v} mas a legenda {'tem' if marca else 'NÃO tem'} "
                     f"'voz digital (IA)'")
    return p


def _ler_fila(nome, probs):
    """reels.json/posts.json do disco. Chave de marcador repetida no mesmo objeto (o json comum ficaria com a última em
    silêncio: 'so_instagram': true … false sai false) vira problema da trava; o resto do portão segue com a leitura
    comum (revisão 2, 09/12/2026)."""
    import distribuicao as D
    caminho = os.path.join(ROOT, nome)
    try:
        return D.ler_json_estrito(caminho)
    except D.ChaveRepetida as e:
        probs.append(f"distribuição: {nome}: {e}")
        return json.load(open(caminho, encoding="utf-8-sig"))


def _itens_legiveis(itens, nome, probs):
    """Item de reels.json que não é objeto, ou com id que não é texto, vira problema COM a mensagem da trava (antes:
    traceback antes da lista de problemas) e sai das checagens que leem o item por dentro."""
    if not isinstance(itens, list):
        probs.append(f"{nome} não é uma lista de itens — portão fechado")
        return []
    ok = []
    for i, it in enumerate(itens):
        iid = it.get("id") if isinstance(it, dict) else None
        if isinstance(it, dict) and (iid is None or isinstance(iid, str)):
            ok.append(it)
        else:
            probs.append(f"{nome}: item na posição {i} "
                         + ("não é objeto JSON" if not isinstance(it, dict) else f"com id ilegível {iid!r}")
                         + " — a marca dele não pode ser lida (reprova)")
    return ok


def conferir(eps=None, reels=None, verbose=True, publicados=None, forcar="", posts=None, fontes=None, legado=None,
             arq_legado=None, **kw):
    """`forcar`: id que ESTE run publica por FORCE_ID — nunca fica congelado (ver item 4 do cabeçalho).
    Trava só-Instagram (item 6): `posts` (posts.json), `fontes` ({id: episódio | [cópias]} de TODOS os episodios*.py,
    via checar_aprovacoes.carregar_fontes) e `legado` (distribuicao_legado.json; `arq_legado` troca o arquivo) são
    injetáveis para o auto-teste; por padrão vêm do disco. O marcador de EPISÓDIO é cobrado aqui pela fila (o
    episódio de onde vem cada item novo): rascunho fora da fila não derruba a publicação (ci-testes o cobra).
    Fonte que chama sys.exit no import, item ilegível e chave de marcador repetida viram PROBLEMA, nunca exit 0 nem
    traceback (revisão 2, 09/12/2026). Revisão 2b: nenhum episodios*.py é importado neste processo (o
    EPISODIOS_ENTRETENIMENTO vem do processo filho, por distribuicao.lista_do_modulo)."""
    import distribuicao as D
    probs = []
    if eps is None:
        # revisão 2b (09/12/2026): o episodios_entretenimento.py é lido pelo processo FILHO de checar_aprovacoes (a
        # mesma leitura das cópias, abaixo): os._exit, atexit, sys.exit trocado ou thread nele não encerram mais o
        # portão com exit 0; módulo que não importa, sem a lista ou com lista mista = portão fechado
        eps, erro = D.lista_do_modulo(ROOT, "episodios_entretenimento", "EPISODIOS_ENTRETENIMENTO")
        if erro:
            probs.append(f"episodios_entretenimento.py não importou ({erro}) — portão fechado")
            eps = []
    if reels is None:
        reels = _ler_fila("reels.json", probs)
    reels = _itens_legiveis(reels, "reels.json", probs)
    if legado is None:
        try:
            legado = D.carregar_legado(arq_legado)
        except D.LegadoInvalido as e:
            probs.append(f"distribuição: {e}")
            legado = D.LEGADO_VAZIO                   # lista ilegível: todo id é cobrado como novo (falha fechado)
    if not eps:
        probs.append("universo VAZIO: nenhum episódio — vazio não é aprovação")
    ids = [e.get("id") for e in eps]
    if len(ids) != len(set(ids)):
        probs.append("id de episódio duplicado")
    for e in eps:
        probs += [f"{e.get('id')}: {x}" for x in checar_episodio(e, legado=legado, distribuicao=False)]
    if posts is None:
        posts = _ler_fila("posts.json", probs)
    if not isinstance(posts, list):
        probs.append("posts.json não é uma lista de itens — portão fechado")
        posts = []
    if fontes is None:
        fontes, erros = D.carregar_copias(ROOT)
        probs += [f"distribuição: fonte de episódio não importou ({x}) — o marcador dela não pôde ser conferido"
                  for x in erros]
    fontes = D.normalizar_fontes(fontes)
    # id com cópias de conteúdo diferente (entre módulos ou no mesmo): a 1ª esconderia a outra -> reprova
    probs += D.checar_ambiguas(fontes)
    if publicados is None:
        publicados = {e["id"] for e in json.load(open(os.path.join(ROOT, "state", "published.json"),
                                                      encoding="utf-8"))["published"]}
    forcar = (forcar or "").strip()
    if forcar and not forcar.startswith("story:"):          # "story:<id>" publica story, não reel: nada a descongelar
        publicados = set(publicados) - {forcar}
    probs += checar_fila(eps, reels, publicados=publicados, legado=legado, fontes=fontes, **kw)
    probs += D.checar_posts(posts, fontes, legado)
    probs += D.checar_filas_cruzadas(reels, posts)
    probs += checar_declaracao_ia(reels, publicados)
    if verbose:
        novos = [r for r in reels if r.get("formato") or r.get("id") in set(ids)]
        por_id = {e.get("id"): e for e in eps}
        n_novos = (sum(1 for r in reels if D.motivo_item_novo(r, legado, "reels.json", por_id.get(r.get("id")),
                                                              r.get("id") in por_id))
                   + sum(1 for x in posts if isinstance(x, dict) and isinstance(x.get("id"), str)
                         and D.motivo_item_novo(x, legado, "posts.json")))
        print(f"episódios: {len(eps)} | na fila da geração nova: {len(novos)} | distribuição: {n_novos} item(ns) "
              f"novo(s) em reels+posts; legado congelado: {legado.contagens()} | problemas: {len(probs)}")
        for x in probs:
            print("  -", x)
    return probs


# ------------------------------------------------------------------ auto-teste
def _entrada_valida(ep):
    """Entrada exatamente como o animado.anexar monta (sem medir mp4): familia/so_instagram COPIADOS do episódio."""
    import distribuicao as D
    return {"id": ep["id"], "video": video_de(ep), "caption": legenda_de(ep), "formato": ep["formato"],
            "serie": ep["serie"], **D.marcador_do_episodio(ep), "dur": 30.0, "voz_ia": True, "scenes": cenas_de(ep)}


def _sidecar_valido(ep):
    tela = list(ep.get("tela", [])) + list(ep.get("gancho", [])) + [SIG, DISC]
    palavras = [w.upper() for w in (ep.get("roteiro") or [f["texto"] for f in ep["falas"]])[0].split()]
    return {"id": ep["id"], "hash_episodio": hash_episodio(ep), "hash_motor": hash_motor(ep),
            "textos_tela": tela + palavras}


def _render_despacha(ep):
    """Para onde o animado/render.py despacha o episódio — sem desenhar nada nem importar skia: o import da cena é
    interceptado e o portão CFM (testado à parte) fica de fora. -> 'cena:animado.<cena>' | 'recusou:<mensagem>'."""
    import shutil
    import tempfile
    import types
    from animado import render as R

    class _Despachou(Exception):
        pass

    def _importar(nome):
        raise _Despachou(nome)

    salvo = (sys.argv, R.episodio, R.portao_cfm, R.importlib)
    tmp = tempfile.mkdtemp(prefix="render_despacho_")
    try:
        sys.argv = ["render", ep["id"], "--previa", "--tmp", tmp]
        R.episodio, R.portao_cfm = (lambda _id: ep), (lambda _ep: None)
        R.importlib = types.SimpleNamespace(import_module=_importar)
        try:
            R.main()
        except _Despachou as e:
            return f"cena:{e.args[0]}"
        except SystemExit as e:
            return f"recusou:{e.code}"
        return "nada"
    finally:
        sys.argv, R.episodio, R.portao_cfm, R.importlib = salvo
        shutil.rmtree(tmp, ignore_errors=True)


def auto_teste():
    import shutil
    import tempfile
    import distribuicao as D
    from episodios_entretenimento import EPISODIOS_ENTRETENIMENTO as reais
    reels = json.load(open(os.path.join(ROOT, "reels.json"), encoding="utf-8-sig"))
    posts_reais = json.load(open(os.path.join(ROOT, "posts.json"), encoding="utf-8-sig"))
    # lâminas sintéticas (a fila real pode estar em edição): uma narrada e declarada, uma muda
    antigas = [{"id": "t_lam_ia", "caption": "x\n\nNarração com voz digital (IA).", "voz_ia": True},
               {"id": "t_lam_muda", "caption": "x", "voz_ia": False}]
    conv = next(e for e in reais if e["formato"] == "conversa")
    cf = next(e for e in reais if e["formato"] == "como_funciona")
    # um episódio sintético de CADA formato novo (cópia de um COMO FUNCIONA real com o formato trocado): o portão tem
    # de aceitá-los com as mesmas exigências — e recusar o mesmo que recusa no COMO FUNCIONA (controles abaixo).
    # São ids NOVOS (fora da lista congelada): declaram so_instagram, como todo episódio novo (trava 09/12/2026).
    novos = [dict(copy.deepcopy(cf), id=f"t_{f}", formato=f, so_instagram=False) for f in regra_reels.FORMATOS_NOVOS]
    base = list(reais) + novos
    nv = novos[0]
    validas = [_entrada_valida(conv), _entrada_valida(cf)] + [_entrada_valida(e) for e in novos]
    sidecars = {sidecar_de(e): _sidecar_valido(e) for e in [conv, cf] + novos}
    k_nv = 2                                       # posição da entrada de `nv` em `validas`
    # lista congelada REAL (inválida = o auto-teste cai aqui, alto) + as lâminas sintéticas, que fazem papel de legado
    real = D.carregar_legado()
    leg_t = D.Legado(reels=real.reels | {"t_lam_ia", "t_lam_muda", "t_lam_velha", "t_l"}, posts=real.posts,
                     episodios=real.episodios, lote_legado_pre_gate=real.lote_legado_pre_gate)

    def rodar(eps=base, fila=None, side=None, existe=lambda rel: True, lam=None, publicados=frozenset(), forcar="",
              posts=(), fontes=None, legado=leg_t, arq_legado=None):
        side = sidecars if side is None else side
        return conferir(eps, (antigas if lam is None else lam) + (validas if fila is None else fila), verbose=False,
                        ler_sidecar=lambda rel: copy.deepcopy(side.get(rel)), existe=existe, publicados=set(publicados),
                        forcar=forcar, posts=list(posts), fontes={} if fontes is None else fontes, legado=legado,
                        arq_legado=arq_legado)

    def side_mut_ep(fn, ep):
        s = copy.deepcopy(sidecars); fn(s[sidecar_de(ep)]); return s

    ok = True
    pr = rodar()
    print(f"[{'ok' if not pr else 'FALHOU'}] negativo: entradas VÁLIDAS (montadas como o anexar) passam — conversa, "
          f"COMO FUNCIONA e os {len(novos)} formatos novos ({pr[:2]})")
    ok &= not pr
    falta = [f for f in regra_reels.FORMATOS_NOVOS if f not in FORMATOS]
    print(f"[{'ok' if not falta else 'FALHOU'}] os formatos novos da regra única estão em FORMATOS ({falta or 'todos'})")
    ok &= not falta
    # o RENDER (animado/render.py, rodado pelo render-animado.yml) despacha os formatos novos para a cena, como o COMO
    # FUNCIONA — sem isso nenhuma peça de formato novo ganhava vídeo + irmão e as vagas de ter/qui/sáb ficavam vazias
    # (verificação de 26/10/2026). Controle positivo: formato digitado errado é RECUSADO pelo render.
    desp = {f: _render_despacha(dict(cf, formato=f)) for f in ("como_funciona",) + tuple(regra_reels.FORMATOS_NOVOS)}
    errado = {f: d for f, d in desp.items() if d != f"cena:animado.{cf['cena']}"}
    print(f"[{'ok' if not errado else 'FALHOU'}] o render despacha COMO FUNCIONA e os {len(regra_reels.FORMATOS_NOVOS)} "
          f"formatos novos para animado/<cena>.py ({errado or 'todos'})")
    ok &= not errado
    d = _render_despacha(dict(cf, formato="qual_dos_2"))
    acertou = d.startswith("recusou:") and "formato desconhecido" in d
    print(f"[{'ok' if acertou else 'FALHOU'}] positivo: o render RECUSA formato desconhecido ('qual_dos_2') -> {d[:70]}")
    ok &= acertou
    # render.py fora do hash do motor: mexer nele não invalida vídeo aprovado (o irmão guarda só os módulos da cena)
    no_motor = [e["id"] for e in reais if "render" in modulos_do_motor(e)]
    print(f"[{'ok' if not no_motor else 'FALHOU'}] render.py fora do hash do motor de todos os {len(reais)} episódios "
          f"({no_motor[:3] or 'nenhum o inclui'})")
    ok &= not no_motor
    pr = rodar(lam=antigas + [{"id": "t_lam_velha", "caption": "x"}], publicados={"t_lam_velha"})
    print(f"[{'ok' if not pr else 'FALHOU'}] negativo: reel JÁ publicado sem voz_ia não reprova ({pr[:2]})")
    ok &= not pr
    # reel JÁ PUBLICADO fica congelado quanto ao MOTOR (08/11/2026): mudar animado/ não cobra re-render do que está no
    # ar (re-render trocaria o sha256 do mp4 que as stories aprovadas fixam). O par usa o MESMO irmão com hash_motor
    # velho: NÃO publicado -> reprova pelo motor (controle positivo: a exceção não abriu o portão para a fila).
    s_velho = side_mut_ep(lambda s: s.__setitem__("hash_motor", "sha256:motor_antigo"), cf)
    pr = rodar(side=s_velho)
    acertou = any(x.startswith(f"{cf['id']}:") and "o motor" in x for x in pr)
    print(f"[{'ok' if acertou else 'FALHOU'}] positivo: NÃO publicado + motor mudou depois do render -> reprova "
          f"({len(pr)} problema(s){'' if acertou else ' — CHECAGEM MORTA'})")
    ok &= acertou
    pr = rodar(side=s_velho, publicados={cf["id"]})
    print(f"[{'ok' if not pr else 'FALHOU'}] negativo: JÁ publicado + motor mudou depois do render -> passa "
          f"(congelado) ({pr[:2]})")
    ok &= not pr
    pr = rodar(side=side_mut_ep(lambda s: s.__setitem__("hash_episodio", "sha256:0"), cf), publicados={cf["id"]})
    acertou = any(x.startswith(f"{cf['id']}:") and "OUTRO texto" in x and "JÁ PUBLICADO" in x for x in pr)
    print(f"[{'ok' if acertou else 'FALHOU'}] positivo: JÁ publicado com texto do episódio trocado -> reprova "
          f"(o congelamento é só do motor) ({len(pr)} problema(s){'' if acertou else ' — CHECAGEM MORTA'})")
    ok &= acertou
    # FORCE_ID do MESMO id publicado (republicação): o publish.py acha o reel sem olhar `done` e posta de novo — com motor
    # velho tem de reprovar. Par: FORCE de OUTRO id não descongela este; "story:<id>" não descongela nada.
    pr = rodar(side=s_velho, publicados={cf["id"]}, forcar=cf["id"])
    acertou = any(x.startswith(f"{cf['id']}:") and "o motor" in x for x in pr)
    print(f"[{'ok' if acertou else 'FALHOU'}] positivo: JÁ publicado + FORCE_ID do mesmo id + motor velho -> reprova "
          f"({len(pr)} problema(s){'' if acertou else ' — CHECAGEM MORTA'})")
    ok &= acertou
    pr = rodar(side=s_velho, publicados={cf["id"]}, forcar="post01")
    print(f"[{'ok' if not pr else 'FALHOU'}] negativo: JÁ publicado + FORCE_ID de OUTRO id -> segue congelado ({pr[:2]})")
    ok &= not pr
    pr = rodar(side=s_velho, publicados={cf["id"]}, forcar=f"story:{cf['id']}")
    print(f"[{'ok' if not pr else 'FALHOU'}] negativo: JÁ publicado + FORCE_ID 'story:<id>' -> segue congelado ({pr[:2]})")
    ok &= not pr

    def ep_mut(fn):
        e = copy.deepcopy(base); fn(e); return e

    def fila_mut(fn, k=0):
        f = copy.deepcopy(validas); fn(f[k]); return f

    def side_mut(fn, ep=cf):
        s = copy.deepcopy(sidecars); fn(s[sidecar_de(ep)]); return s

    def ep_nv(fn):
        return ep_mut(lambda e: fn(next(x for x in e if x["id"] == nv["id"])))

    casos = [
        ("termo vetado na legenda", 'CFM', dict(eps=ep_mut(lambda e: e[0].__setitem__("legenda", e[0]["legenda"] + " Corrige a dismetria.")))),
        ("conversa começando pelo personagem", 'começa pelo paciente', dict(eps=ep_mut(lambda e: next(x for x in e if x["id"] == conv["id"])["falas"].insert(0, {"quem": "F", "texto": "oi"})))),
        ("CTA sem pedido de envio", 'pedir ENVIO', dict(eps=ep_mut(lambda e: e[0].__setitem__("cta", "Curta e compartilhe.")))),
        ("CTA 'Manda um direct pra agendar'", 'pedir ENVIO', dict(eps=ep_mut(lambda e: next(x for x in e if x["id"] == conv["id"]).__setitem__("cta", "Manda um direct pra agendar.")))),
        ("ícone que o pacote não desenha", 'icone', dict(eps=ep_mut(lambda e: next(x for x in e if x["id"] == conv["id"]).__setitem__("icone", "skate")))),
        ("rótulo de tela com termo vetado", 'CFM', dict(eps=ep_mut(lambda e: next(x for x in e if x["id"] == cf["id"])["tela"].append("CORRIGE A DISMETRIA")))),
        ("'manda' no meio do roteiro (comprimir põe 1,6 s de silêncio)", 'antes da CTA', dict(eps=ep_mut(lambda e: next(x for x in e if x["id"] == cf["id"])["roteiro"].insert(1, "O médico manda olhar com calma.")))),
        ("universo vazio", 'VAZIO', dict(eps=[])),
        ("scenes diferente do episódio", '`scenes`', dict(fila=fila_mut(lambda it: it["scenes"].append({"vo": "outra coisa"})))),
        ("voz_ia ausente (legenda com a linha)", 'incompleta', dict(fila=fila_mut(lambda it: it.__setitem__("voz_ia", False)))),
        ("linha de IA tirada da legenda (voz_ia true)", 'incompleta', dict(fila=fila_mut(lambda it: it.__setitem__("caption", it["caption"].replace(TAIL_IA, ""))))),
        ("peça nova declarada SEM voz (voz_ia false, sem a linha)", 'incompleta', dict(fila=fila_mut(lambda it: (it.__setitem__("voz_ia", False), it.__setitem__("caption", it["caption"].replace(TAIL_IA, "")))))),
        ("legenda trocada em UMA palavra", 'legenda da fila diverge', dict(fila=fila_mut(lambda it: it.__setitem__("caption", it["caption"].replace("fixador", "aparelho", 1))))),
        ("vídeo de outro episódio", 'não é o do episódio', dict(fila=fila_mut(lambda it: it.__setitem__("video", "reels/_preview_cv_muleta.mp4")))),
        ("mp4 inexistente", 'NÃO existe', dict(existe=lambda rel: False)),
        ("entrada do episódio SEM formato", 'formato da fila', dict(fila=fila_mut(lambda it: it.pop("formato")))),
        ("formato divergente", 'formato da fila', dict(fila=fila_mut(lambda it: it.__setitem__("formato", "como_funciona")))),
        ("id repetido na fila", 'id repetido', dict(fila=copy.deepcopy(validas) + [copy.deepcopy(validas[0])])),
        ("sidecar ausente", 'falta reels/', dict(side={})),
        ("vídeo renderizado de outro texto", 'OUTRO texto', dict(side=side_mut(lambda s: s.__setitem__("hash_episodio", "sha256:0")))),
        ("motor mudou depois do render", 'o motor', dict(side=side_mut(lambda s: s.__setitem__("hash_motor", "sha256:0")))),
        ("texto de tela fora do episódio ('DIA 40')", 'fora do episódio', dict(side=side_mut(lambda s: s["textos_tela"].append("DIA 40")))),
        ("lâmina pendente sem voz_ia", 'sem voz_ia explícito', dict(lam=[{"id": "t_l", "caption": "x"}])),
        ("lâmina voz_ia true sem a linha na legenda", 'incoerente', dict(lam=[{"id": "t_l", "caption": "x", "voz_ia": True}])),
        ("lâmina voz_ia false COM a linha na legenda", 'incoerente', dict(lam=[{"id": "t_l", "caption": "voz digital (IA).", "voz_ia": False}])),
        ("gancho fora das scenes (backstop CFM cego)", '`scenes`', dict(fila=fila_mut(lambda it: it.__setitem__("scenes", [x for x in it["scenes"] if "tela" not in x])))),
        ("render sem registro de texto", 'não registrou', dict(side=side_mut(lambda s: s.__setitem__("textos_tela", [])))),
        # formatos novos (26/10/2026): as MESMAS exigências do COMO FUNCIONA
        ("formato novo: CTA sem pedido de envio", 'pedir ENVIO', dict(eps=ep_nv(lambda x: x.__setitem__("cta", "Curta e compartilhe.")))),
        ("formato novo: roteiro sem terminar na CTA", 'última frase', dict(eps=ep_nv(lambda x: x["roteiro"].append("Mais uma frase.")))),
        ("formato novo: cena sem módulo", 'sem módulo', dict(eps=ep_nv(lambda x: x.__setitem__("cena", "cf_nao_existe")))),
        ("formato novo: termo vetado no rótulo de tela", 'CFM', dict(eps=ep_nv(lambda x: x["tela"].append("CORRIGE A DISMETRIA")))),
        ("formato novo digitado errado no episódio ('qual_dos_2')", 'formato inválido', dict(eps=ep_nv(lambda x: x.__setitem__("formato", "qual_dos_2")))),
        ("formato novo digitado errado na fila ('qual_dos_2')", 'desconhecido', dict(fila=fila_mut(lambda it: it.__setitem__("formato", "qual_dos_2"), k=k_nv))),
        ("formato novo na fila como 'como_funciona' (diverge do episódio)", 'formato da fila', dict(fila=fila_mut(lambda it: it.__setitem__("formato", "como_funciona"), k=k_nv))),
        ("formato novo na fila SEM formato", 'formato da fila', dict(fila=fila_mut(lambda it: it.pop("formato"), k=k_nv))),
        ("formato novo sem voz_ia (rótulo de IA da Meta desligado)", 'incompleta', dict(fila=fila_mut(lambda it: it.__setitem__("voz_ia", False), k=k_nv))),
        ("formato novo sem a linha de IA na legenda", 'incompleta', dict(fila=fila_mut(lambda it: it.__setitem__("caption", it["caption"].replace(TAIL_IA, "")), k=k_nv))),
        ("formato novo com legenda trocada (uma frase a mais)", 'legenda da fila diverge', dict(fila=fila_mut(lambda it: it.__setitem__("caption", it["caption"].replace("\n", " Sempre.\n", 1)), k=k_nv))),
        ("formato novo: vídeo de outro episódio", 'não é o do episódio', dict(fila=fila_mut(lambda it: it.__setitem__("video", "reels/_preview_cv_muleta.mp4"), k=k_nv))),
        ("formato novo: irmão do vídeo ausente", 'falta reels/', dict(side={k: v for k, v in sidecars.items() if k != sidecar_de(nv)})),
        ("formato novo: vídeo renderizado de outro texto", 'OUTRO texto', dict(side=side_mut(lambda s: s.__setitem__("hash_episodio", "sha256:0"), ep=nv))),
        ("formato novo: texto de tela fora do episódio", 'fora do episódio', dict(side=side_mut(lambda s: s["textos_tela"].append("DIA 40"), ep=nv))),
    ]
    # TRAVA SÓ-INSTAGRAM (09/12/2026, distribuicao.py): cada controle exige a mensagem DA trava (a regra de família e o
    # formato desconhecido disparam junto em alguns — a `chave` garante que a checagem nova não está morta atrás deles)
    tmp_leg = tempfile.mkdtemp(prefix="legado_adulterado_")
    leg_obj = json.load(open(D.ARQ_LEGADO, encoding="utf-8"))
    leg_obj["reels"] = sorted(set(leg_obj["reels"]) | {"t_id_contrabandeado"})
    arq_adult = os.path.join(tmp_leg, "distribuicao_legado.json")
    with open(arq_adult, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(json.dumps(leg_obj, ensure_ascii=False, indent=1) + "\n")
    post_novo = {"id": "t_post_novo", "formato": "carrossel", "so_instagram": False, "images": ["images/x.jpg"],
                 "caption": "x"}
    casos += [
        ("só-IG: lâmina NOVA (fora da lista congelada) sem formato", "id NOVO sem `formato` na fila",
         dict(lam=antigas + [{"id": "t_lam_nova", "caption": "x", "voz_ia": False}])),
        ("só-IG: entrada NOVA sem so_instagram", "distribuição (fila): id NOVO sem `so_instagram`",
         dict(fila=fila_mut(lambda it: it.pop("so_instagram"), k=k_nv))),
        ("só-IG: so_instagram não booleano na fila ('false' em texto)", "distribuição (fila): so_instagram tem de ser booleano",
         dict(fila=fila_mut(lambda it: it.__setitem__("so_instagram", "false"), k=k_nv))),
        ("só-IG: episódio NOVO sem so_instagram", "distribuição (episódio): id NOVO sem `so_instagram`",
         dict(eps=ep_nv(lambda x: x.pop("so_instagram")))),
        ("CFM: episódio NOVO de familia regenerativa que não fala do tema", "CFM regenerativa: familia 'regenerativa' sem falar",
         dict(eps=ep_nv(lambda x: x.__setitem__("familia", "regenerativa")))),
        ("CFM: Regenerativa no gancho", "CFM regenerativa: Regenerativa no título",
         dict(eps=ep_nv(lambda x: x.__setitem__("gancho", ["MEDICINA", "REGENERATIVA"])))),
        ("só-IG: entrada com formato gravado (rosto) sem so_instagram true",
         "distribuição (fila): formato 'gravado' exige so_instagram: true",
         dict(fila=fila_mut(lambda it: it.__setitem__("formato", "gravado"), k=k_nv))),
        ("só-IG: lâmina LEGADA virada gravado sem so_instagram true (vale até para legado)",
         "distribuição (fila): formato 'gravado' exige",
         dict(lam=antigas + [{"id": "t_l", "caption": "x", "voz_ia": False, "formato": "gravado"}])),
        ("só-IG: episódio só-do-IG e a fila não diz so_instagram: true", "não afrouxa o episódio",
         dict(eps=ep_nv(lambda x: x.__setitem__("so_instagram", True)))),
        ("só-IG: so_instagram da fila diverge do episódio", "so_instagram da fila (True) diverge do episódio (False)",
         dict(fila=fila_mut(lambda it: it.__setitem__("so_instagram", True), k=k_nv))),
        ("só-IG: entrada NOVA sem familia (o escritor copia do episódio)", "familia da fila ('(ausente)')",
         dict(fila=fila_mut(lambda it: it.pop("familia"), k=k_nv))),
        ("só-IG: post NOVO sem so_instagram", "t_post_novo (posts.json): id NOVO sem `so_instagram`",
         dict(posts=[{k: v for k, v in post_novo.items() if k != "so_instagram"}])),
        ("só-IG: post NOVO sem formato", "t_post_novo (posts.json): id NOVO sem `formato`",
         dict(posts=[{k: v for k, v in post_novo.items() if k != "formato"}])),
        ("só-IG: post NOVO de rosto gravado com so_instagram false",
         "t_post_novo (posts.json): formato 'gravado' exige so_instagram: true",
         dict(posts=[dict(post_novo, formato="gravado", familia="regenerativa")])),
        ("só-IG: post LEGADO virado gravado sem so_instagram true", "(posts.json): formato 'gravado' exige",
         dict(posts=[dict(posts_reais[0], formato="gravado")])),
        ("só-IG: post NOVO cujo episódio de OUTRA série é NOVO e sem so_instagram",
         "t_ep_outra_serie (posts.json, episódio): id NOVO sem `so_instagram`",
         dict(posts=[dict(post_novo, id="t_ep_outra_serie")],
              fontes={"t_ep_outra_serie": {"id": "t_ep_outra_serie", "titulo": "x"}})),
        ("só-IG: lista legada ADULTERADA (um id a mais, sha256 não confere com o código)", "ADULTERADO",
         dict(legado=None, arq_legado=arq_adult)),
    ]
    # LEGADO POR LISTA (revisão 09/12/2026): id legado numa lista NÃO vale como legado em outra. Ids sintéticos, cada um
    # em UMA lista só (a fila real pode mudar; o furo era de regra, não de dado)
    leg_x = D.Legado(reels=leg_t.reels | {"t_so_reel"}, posts=leg_t.posts | {"t_so_post"},
                     episodios=dict(leg_t.episodios, t_so_ep=D.hash_episodio({"id": "t_so_ep"})),
                     lote_legado_pre_gate=leg_t.lote_legado_pre_gate)
    lam_de = lambda iid: antigas + [{"id": iid, "caption": "x", "voz_ia": False}]  # noqa: E731
    post_de = lambda iid: [{"id": iid, "images": ["images/x.jpg"], "caption": "Peça nova"}]  # noqa: E731
    # episódio LEGADO do entretenimento REESCRITO no lugar (aqui: um campo a mais; qualquer mudança troca o hash) e
    # re-renderizado/reanexado: é peça NOVA — o marcador passa a ser obrigatório no episódio e no item
    cf_rw = dict(copy.deepcopy(cf), nota_interna="reescrito no lugar")
    cf_rw_ok = dict(cf_rw, so_instagram=False)

    def com_cf(ep_cf):
        return dict(eps=[ep_cf if e["id"] == cf["id"] else e for e in base],
                    fila=[_entrada_valida(ep_cf) if it["id"] == cf["id"] else it for it in copy.deepcopy(validas)],
                    side=dict(sidecars, **{sidecar_de(ep_cf): _sidecar_valido(ep_cf)}))

    casos += [
        ("só-IG: post NOVO com id que só existia como EPISÓDIO legado", "t_so_ep (posts.json): id NOVO sem `so_instagram`",
         dict(posts=post_de("t_so_ep"), legado=leg_x)),
        ("só-IG: post NOVO com id que só existia como REEL legado", "t_so_reel (posts.json): id NOVO sem `formato`",
         dict(posts=post_de("t_so_reel"), legado=leg_x)),
        ("só-IG: lâmina NOVA com id que só existia como POST legado", "t_so_post: id NOVO sem `formato` na fila",
         dict(lam=lam_de("t_so_post"), legado=leg_x)),
        ("só-IG: lâmina NOVA com id que só existia como EPISÓDIO legado", "t_so_ep: id NOVO sem `formato` na fila",
         dict(lam=lam_de("t_so_ep"), legado=leg_x)),
        ("só-IG: episódio LEGADO do entretenimento REESCRITO e reanexado sem so_instagram",
         f"{cf['id']}: distribuição (fila): peça NOVA (episódio legado REESCRITO", com_cf(cf_rw)),
        ("só-IG: o mesmo, cobrado também no EPISÓDIO (o escritor copia dele)",
         f"{cf['id']}: distribuição (episódio): peça NOVA (episódio legado REESCRITO", com_cf(cf_rw)),
        ("só-IG: id repetido em posts.json (o item novo se passaria pelo legado)",
         "t_post_novo (posts.json): id repetido na fila (2x)",
         dict(posts=[post_novo, dict(post_novo, images=["images/outra.jpg"])])),
        ("só-IG: o mesmo id nas DUAS filas", f"{conv['id']}: id nas DUAS filas",
         dict(posts=[dict(post_novo, id=conv["id"])])),
        ("só-IG: episódio com cópias AMBÍGUAS (mesmo id, conteúdo diferente)", "t_amb: distribuição: fonte AMBÍGUA",
         dict(fontes={"t_amb": [{"id": "t_amb", "v": 1}, {"id": "t_amb", "v": 2}]})),
        ("só-IG: familia 'Regenerativa ' (caixa e espaço trocados) com so_instagram false",
         "familia 'Regenerativa ' fora da lista fechada",
         dict(posts=[dict(post_novo, familia="Regenerativa ")])),
        ("só-IG: formato 'rosto_gravado' (fora da lista) com so_instagram false",
         "formato 'rosto_gravado' exige so_instagram: true", dict(posts=[dict(post_novo, formato="rosto_gravado")])),
        ("só-IG: familia fora da LISTA FECHADA reprova mesmo com so_instagram true",
         "familia 'Regenerativa' fora da lista fechada",
         dict(posts=[dict(post_novo, familia="Regenerativa", so_instagram=True)])),
        ("só-IG: chave so_instagram escrita de outro jeito ('so_Instagram')", "parece so_instagram",
         dict(posts=[dict(post_novo, so_Instagram=True)])),
    ]
    ep_true = ep_nv(lambda x: x.__setitem__("so_instagram", True))
    nv_true = next(x for x in ep_true if x["id"] == nv["id"])
    negativos = [
        ("só-IG: entrada NOVA so_instagram true copiada do episódio (true) passa",
         dict(eps=ep_true, fila=fila_mut(lambda it: it.__setitem__("so_instagram", True), k=k_nv),
              side=dict(sidecars, **{sidecar_de(nv_true): _sidecar_valido(nv_true)}))),
        ("só-IG: post NOVO completo (formato + so_instagram false) passa", dict(posts=[post_novo])),
        ("só-IG: post NOVO regenerativa com so_instagram false passa (16/12/2026)",
         dict(posts=[dict(post_novo, familia="regenerativa")])),
        ("só-IG: post NOVO regenerativa com so_instagram true passa",
         dict(posts=[dict(post_novo, familia="regenerativa", so_instagram=True)])),
        ("só-IG: posts.json REAL (legado congelado) passa", dict(posts=posts_reais)),
        ("só-IG: post NOVO cujo episódio de outra série declara so_instagram false passa",
         dict(posts=[dict(post_novo, id="t_ep_ok")], fontes={"t_ep_ok": {"id": "t_ep_ok", "so_instagram": False}})),
        ("só-IG: RASCUNHO novo de OUTRA série sem so_instagram, fora da fila, NÃO derruba o publish (ci-testes cobra)",
         dict(fontes={"t_rascunho_outra_serie": {"id": "t_rascunho_outra_serie", "titulo": "x"}})),
        ("só-IG: RASCUNHO novo no entretenimento sem so_instagram, fora da fila, NÃO derruba o publish",
         dict(eps=base + [dict(copy.deepcopy(cf), id="t_rascunho_entretenimento")])),
        ("só-IG: episódio LEGADO INTACTO do entretenimento ainda não anexado entra sem marcador (amarrado)",
         dict(legado=D.Legado(reels=leg_t.reels - {cf["id"]}, posts=leg_t.posts, episodios=leg_t.episodios,
                              lote_legado_pre_gate=leg_t.lote_legado_pre_gate))),
        ("só-IG: episódio legado reescrito COM so_instagram false declarado (e copiado no item) passa", com_cf(cf_rw_ok)),
        ("só-IG: a lista congelada REAL do repo confere (sha256 = o do código) e a fila válida passa",
         dict(legado=None, lam=[])),
    ]
    try:
        for nome, chave, kw in casos:
            # cada controle tem de disparar A SUA checagem (mensagem com `chave`), não "algum problema":
            # senão uma checagem morta passa escondida atrás de outra que dispara junto
            pr = rodar(**kw)
            acertou = any(chave in x for x in pr)
            print(f"[{'ok' if acertou else 'FALHOU'}] positivo: {nome} -> {len(pr)} problema(s)"
                  f"{'' if acertou else ' — CHECAGEM MORTA (esperava ' + repr(chave) + ')'}")
            ok &= acertou
        for nome, kw in negativos:
            pr = rodar(**kw)
            print(f"[{'ok' if not pr else 'FALHOU'}] negativo: {nome} ({pr[:2]})")
            ok &= not pr
    finally:
        shutil.rmtree(tmp_leg, ignore_errors=True)
    print("AUTO-TESTE:", "PASSOU" if ok else "REPROVOU — não confiar no portão")
    return 0 if ok else 1


def main():
    if "--auto-teste" in sys.argv:
        return auto_teste()
    forcar = os.environ.get("FORCE_ID", "")
    if "--forcar" in sys.argv:
        i = sys.argv.index("--forcar")
        if i + 1 >= len(sys.argv):
            print("ERRO: --forcar sem id"); return 2
        forcar = sys.argv[i + 1]
    if forcar.strip():
        print(f"FORCE_ID={forcar.strip()}: este id NÃO fica congelado quanto ao motor neste run")
    return 1 if conferir(forcar=forcar) else 0


if __name__ == "__main__":
    # revisão 2 (09/12/2026): sys.exit(0) de um módulo importado (episodios*.py sem a guarda de __main__) no meio
    # do portão NÃO é aprovação — o exit 0 só sai do veredito; o resto vira REPROVADO (falha fechado)
    try:
        _rc = main()
    except SystemExit as _e:
        if _e.code in (0, None):
            print("REPROVADO: o portão foi encerrado por sys.exit(0) de um módulo importado ANTES do veredito — sem "
                  "veredito não há aprovação (trava só-Instagram)")
            sys.exit(1)
        raise
    sys.exit(_rc)
