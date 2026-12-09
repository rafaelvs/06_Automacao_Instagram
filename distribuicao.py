# -*- coding: utf-8 -*-
"""
distribuicao.py — trava SÓ-INSTAGRAM (decisão do Dr. de 08/12/2026, p1796784743445: a frente REGENERATIVA e o ROSTO
GRAVADO entram SÓ no Instagram). Antes de qualquer peça dessas existir, o motor ganha travas que FALHAM FECHADO.

UMA regra, usada por todo mundo que decide se uma peça pode sair do Instagram ou entrar na fila:
  * `so_instagram` é BOOLEANO EXPLÍCITO no episódio NOVO e no item de reels.json/posts.json escrito para ele.
    Não declarar NÃO é poder sair do Instagram; valor que não é true/false reprova.
  * familia "regenerativa" ou formato "gravado"  =>  so_instagram TEM de ser true (vale até para legado). A grafia não
    abre furo: a comparação é NORMALIZADA (caixa, espaço, acento, pontuação) e pelo RADICAL ("regenerativ" na
    familia; "gravad" ou "rosto" no formato), e familia/formato são LISTA FECHADA — valor fora de FAMILIAS/FORMATOS
    reprova (e, para quem leva peça para fora do Instagram, PRENDE: dúvida prende). Chave parecida com so_instagram
    escrita de outro jeito ("so_Instagram", "só_instagram") também reprova/prende.
  * LEGADO É POR LISTA, e EPISÓDIO É POR CONTEÚDO (revisão de 09/12/2026 — a união das listas deixava um id legado
    numa lista valer como legado em outra):
      - item de posts.json: legado só se id ∈ legado.posts;
      - item de reels.json: legado se id ∈ legado.reels, ou se é o item AMARRADO ao episódio LEGADO INTACTO de mesmo id
        em episodios_entretenimento.py (episódio aprovado ainda não anexado: entra sem marcador; o
        checar_entretenimento amarra o item ao episódio por vídeo, legenda, `scenes` e hash do irmão);
      - item cujo conteúdo VEM de um episódio (o escritor o gera dele; no portão, o do entretenimento) é NOVO se esse
        episódio está fora da lista ou foi reescrito — qualquer que seja o id do item;
      - episódio (qualquer série, seo_*.json, irmão _yt_): legado só se id ∈ legado.episodios E hash_canonico igual ao
        congelado. Episódio legado REESCRITO no lugar vira peça NOVA e passa a exigir so_instagram explícito.
      - o pulo de "lâmina antiga" do checar_entretenimento vale só para id ∈ legado.reels.
  * id repetido reprova: em reels.json, em posts.json, nas DUAS filas ao mesmo tempo e entre episódios (cópias com
    conteúdo diferente). Quem leva peça para fora do Instagram olha TODAS as cópias, os metadados e os itens de fila de
    mesmo id: qualquer um preso prende.
  * O escritor da fila COPIA `familia` e `so_instagram` do episódio (marcador_do_episodio), nunca de valor padrão, e o
    portão confere: item novo com so_instagram/familia diferente do episódio reprova; episódio só-do-IG com item que
    não diz so_instagram: true reprova (a fila nunca afrouxa o episódio).

ONDE CADA PARTE É COBRADA
  publish.yml (checar_entretenimento, sem mudar os passos): TODO item de reels.json e posts.json, o episódio de onde
    vem cada item NOVO, cópias ambíguas e as duas filas. Episódio que NÃO está na fila (rascunho, série só do YouTube)
    NÃO derruba a publicação do Instagram — é cobrado no ci-testes (distribuicao.py --conferir: TODOS os episodios*.py),
    no render (checar_episodio), nos escritores e no caminho do YouTube (variante, gate_youtube, gerar_reel_voz).
  checar_aprovacoes.py: o lote isento LEGADO-PRE-GATE está congelado aqui — id novo posto nele reprova, e só se isenta
    id do lote que JÁ estava em reels.json no congelamento (os reel04–reel30 do lote, fora da fila desde 13/09, não).
  escritores (animado/anexar, anexar_lote_julho, publicar_narrativos, gerar_reels, reels_batch, gerar_conteudo,
    posts_batch1, posts_batch2): exigir_item_da_fila ANTES de renderizar ou escrever.
  consumidores fora do IG (animado/variante_youtube, gate_youtube, gerar_reel_voz, gerar_reel_narrativo).

LISTA LEGADA CONGELADA
  distribuicao_legado.json fica na raiz, ordenado, e o sha256 do conteúdo (EOL normalizado a \\n, como em
  checar_aprovacoes.sha256_arquivo) está fixado em SHA256_LEGADO, abaixo. Mexer na lista sem mudar esta constante
  REPROVA todos os portões: a lista não cresce sem mudar código (e mudar código é revisão, não acidente).
  "episodios" guarda {id: hash_canonico} de cada episódio no congelamento. Gerada por `--recongelar` (abaixo) a partir
  de reels.json, posts.json, checar_aprovacoes.carregar_fontes(".") e do lote LEGADO-PRE-GATE de aprovacoes.json.
  Recongelar é DECISÃO, não manutenção: só depois de conferir que nenhuma peça só-do-IG entrou sem marcador.

Uso:
  python distribuicao.py --conferir                     # lista congelada (sha256 + forma) + TODOS os episódios (CI)
  python distribuicao.py --recongelar --base <commit>   # reescreve a lista e imprime o sha256 a pôr em SHA256_LEGADO
"""
import datetime as dt
import hashlib
import json
import os
import re
import sys
import unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import regra_reels  # noqa: E402  (fonte única dos nomes dos formatos de vídeo; não importa nada pesado)

ARQ_LEGADO = os.path.join(ROOT, "distribuicao_legado.json")
SHA256_LEGADO = "sha256:ba9a2e9aefe17c7dcb6b3f2add60b4a262b97a7f890d54f0c2f8df001f7df27e"
CHAVES_LEGADO = ("reels", "posts", "episodios", "lote_legado_pre_gate")
LOTE_LEGADO_PRE_GATE = "LEGADO-PRE-GATE"
# séries de episódios que o caminho do YouTube lê (pos-op = seo_episodios.json; alongamento = seo_alongamento.json;
# teste curto = seo_teste_curto.json). Módulo que some daqui REPROVA: a trava não fica cega em silêncio.
SERIES_YOUTUBE = ("episodios_pos_op", "episodios_alongamento", "episodios_teste_curto")
FILAS = ("reels.json", "posts.json")
# LISTA FECHADA: valor fora daqui reprova (e prende, para quem leva peça para fora do Instagram)
FAMILIAS = frozenset({"pediatria", "reconstrucao", "regenerativa"})
FORMATOS = frozenset({"conversa", "como_funciona", *regra_reels.FORMATOS_NOVOS,   # vídeo (geração nova)
                      "carrossel", "imagem",                                     # post
                      "gravado"})                                                # rosto gravado (só Instagram)
# RADICAIS (texto normalizado): casam a grafia que escapa da lista ("Regenerativa", "rosto_gravado", "video_gravado")
RADICAIS_FAMILIA_SO_IG = ("regenerativ",)
RADICAIS_FORMATO_SO_IG = ("gravad", "rosto")
DECISAO = "decisão do Dr. de 08/12/2026: regenerativa e rosto gravado só no Instagram"
_AUSENTE = object()
_SHA = re.compile(r"^sha256:[0-9a-f]{64}$")


class LegadoInvalido(Exception):
    """distribuicao_legado.json ausente, ilegível, mal formado ou com sha256 diferente de SHA256_LEGADO."""


class FilaIlegivel(Exception):
    """reels.json/posts.json ausente ou ilegível: quem leva peça para fora do Instagram não consegue ler a marca."""


def hash_episodio(ep):
    """O MESMO hash da aprovação clínica (checar_aprovacoes.hash_canonico: JSON canônico do dict inteiro)."""
    from checar_aprovacoes import hash_canonico
    return hash_canonico(ep)


class Legado:
    """O que JÁ EXISTIA no commit da trava, POR LISTA (nunca a união): `reels` e `posts` (ids de cada fila),
    `episodios` ({id: hash_canonico} — legado é o id E o conteúdo) e `lote_legado_pre_gate` (congelamento da ISENÇÃO
    de aprovação, não de fila). Não tem `in`: cada pergunta diz de que lista fala."""

    def __init__(self, reels=(), posts=(), episodios=None, lote_legado_pre_gate=()):
        episodios = {} if episodios is None else episodios
        if not isinstance(episodios, dict):
            raise TypeError("Legado.episodios é {id: hash_canonico} — legado de episódio é o id E o conteúdo")
        self.reels = frozenset(reels)
        self.posts = frozenset(posts)
        self.episodios = dict(episodios)
        self.lote_legado_pre_gate = frozenset(lote_legado_pre_gate)

    def da_fila(self, fila):
        if fila not in FILAS:
            raise ValueError(f"fila {fila!r} desconhecida (use {FILAS})")
        return self.posts if fila == "posts.json" else self.reels

    def episodio_intacto(self, ep):
        return motivo_episodio_novo(ep, self) is None

    def contagens(self):
        return (f"{len(self.reels)} reels, {len(self.posts)} posts, {len(self.episodios)} episódios (id + hash) | lote "
                f"{LOTE_LEGADO_PRE_GATE} congelado: {len(self.lote_legado_pre_gate)} ids")


LEGADO_VAZIO = Legado()          # lista ilegível = nenhum id é legado = tudo é cobrado como novo (falha fechado)


def sha256_conteudo(dados):
    return "sha256:" + hashlib.sha256(dados.replace(b"\r\n", b"\n")).hexdigest()


def _lista_ordenada(v, vazia_ok=False):
    return (isinstance(v, list) and (vazia_ok or bool(v)) and all(isinstance(x, str) and x for x in v)
            and v == sorted(set(v)))


def carregar_legado(caminho=None, sha_esperado=None):
    """Lê a lista congelada. Qualquer defeito vira LegadoInvalido — quem chama REPROVA (nunca segue sem a lista)."""
    caminho = caminho or ARQ_LEGADO
    sha_esperado = sha_esperado or SHA256_LEGADO
    nome = os.path.basename(caminho)
    try:
        with open(caminho, "rb") as f:
            dados = f.read()
    except OSError as e:
        raise LegadoInvalido(f"{nome} ilegível ({e}) — sem a lista congelada não há como separar id legado de id "
                             "novo; portão fechado")
    sha = sha256_conteudo(dados)
    if sha != sha_esperado:
        raise LegadoInvalido(f"{nome} ADULTERADO: sha256 do conteúdo {sha} != {sha_esperado} fixado em "
                             "distribuicao.SHA256_LEGADO — a lista legada não cresce (nem muda) sem mudar o código")
    try:
        obj = json.loads(dados.decode("utf-8-sig"))
    except (UnicodeDecodeError, ValueError) as e:
        raise LegadoInvalido(f"{nome} não é JSON válido ({e})")
    if not isinstance(obj, dict):
        raise LegadoInvalido(f"{nome} tem de ser um objeto JSON com as chaves {list(CHAVES_LEGADO)}")
    for k in ("reels", "posts"):
        if not _lista_ordenada(obj.get(k)):
            raise LegadoInvalido(f"{nome}: '{k}' tem de ser lista NÃO vazia, ORDENADA e sem repetição de ids")
    if not _lista_ordenada(obj.get("lote_legado_pre_gate"), vazia_ok=True):
        raise LegadoInvalido(f"{nome}: 'lote_legado_pre_gate' tem de ser lista ORDENADA e sem repetição de ids")
    eps = obj.get("episodios")
    if (not isinstance(eps, dict) or not eps or list(eps) != sorted(eps) or any(not k for k in eps)
            or any(not (isinstance(h, str) and _SHA.match(h)) for h in eps.values())):
        raise LegadoInvalido(f"{nome}: 'episodios' tem de ser objeto NÃO vazio {{id: 'sha256:<64 hex>'}} com as chaves "
                             "ORDENADAS (legado de episódio é o id E o conteúdo)")
    return Legado(reels=obj["reels"], posts=obj["posts"], episodios=eps,
                  lote_legado_pre_gate=obj["lote_legado_pre_gate"])


def legado_ou_sair(caminho=None):
    """Para escritores e consumidores de linha de comando: lista inválida = SystemExit (nada é escrito/renderizado)."""
    try:
        return carregar_legado(caminho)
    except LegadoInvalido as e:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {e}")


# ------------------------------------------------------------------ a regra
def _norm(v):
    """Texto comparável: sem acento, sem caixa, só letras e números ('Rosto Gravado' -> 'rostogravado')."""
    s = unicodedata.normalize("NFKD", str(v)).encode("ascii", "ignore").decode("ascii").casefold()
    return "".join(c for c in s if c.isalnum())


def _tem_radical(v, radicais):
    return v not in (None, "") and any(r in _norm(v) for r in radicais)


def exige_so_instagram(d):
    """familia regenerativa ou formato gravado (pela grafia NORMALIZADA e pelo radical): só Instagram, sem exceção."""
    return _tem_radical(d.get("familia"), RADICAIS_FAMILIA_SO_IG) or _tem_radical(d.get("formato"), RADICAIS_FORMATO_SO_IG)


def _por_que_exige(d):
    return " e ".join(x for x in (
        f"familia {d.get('familia')!r}" if _tem_radical(d.get("familia"), RADICAIS_FAMILIA_SO_IG) else "",
        f"formato {d.get('formato')!r}" if _tem_radical(d.get("formato"), RADICAIS_FORMATO_SO_IG) else "") if x)


def valores_desconhecidos(d):
    """LISTA FECHADA: familia/formato fora de FAMILIAS/FORMATOS e chave so_instagram mal escrita ([] = ok)."""
    p = []
    for campo, aceitos in (("familia", FAMILIAS), ("formato", FORMATOS)):
        v = d.get(campo)
        if v in (None, ""):
            continue
        if not (isinstance(v, str) and v in aceitos):
            p.append(f"{campo} {v!r} fora da lista fechada {sorted(aceitos)} — grafia diferente não escapa da trava")
    torta = sorted(k for k in d if isinstance(k, str) and k != "so_instagram" and _norm(k) == "soinstagram")
    if torta:
        p.append(f"chave {torta[0]!r} parece so_instagram escrita de outro jeito — a trava só lê 'so_instagram'")
    return p


def so_instagram(d):
    """True se ESTE dict (episódio, item de fila, metadado, irmão de vídeo) prende a peça ao Instagram:
    so_instagram true, familia regenerativa, formato gravado — ou so_instagram com valor que não é booleano, ou
    familia/formato fora da lista fechada, ou chave so_instagram torta (dúvida prende: falha fechado)."""
    v = d.get("so_instagram", _AUSENTE)
    return (exige_so_instagram(d) or v is True or (v is not _AUSENTE and not isinstance(v, bool))
            or bool(valores_desconhecidos(d)))


def _rotulo_novo(novo):
    return "id NOVO" if novo is True else f"peça NOVA ({novo})"


def problemas_marcador(d, novo, exige_formato=False):
    """Problemas do marcador de distribuição de UM episódio ou item de fila ([] = ok).
    `novo`: falso = legado; True = id fora da lista congelada; texto = peça nova por conteúdo (o motivo).
    `exige_formato`: item de fila (id novo sem formato reprova)."""
    p = valores_desconhecidos(d)
    v = d.get("so_instagram", _AUSENTE)
    if v is not _AUSENTE and not isinstance(v, bool):
        p.append(f"so_instagram tem de ser booleano true/false, veio {v!r}")
    if novo:
        if exige_formato and not d.get("formato"):
            p.append(f"{_rotulo_novo(novo)} sem `formato` — o pulo de lâmina antiga vale só para id legado "
                     "(distribuicao_legado.json)")
        if v is _AUSENTE:
            p.append(f"{_rotulo_novo(novo)} sem `so_instagram` explícito (true/false) — não declarar não é poder sair "
                     "do Instagram")
    if exige_so_instagram(d) and v is not True:
        p.append(f"{_por_que_exige(d)} exige so_instagram: true ({DECISAO})")
    return p


def motivo_episodio_novo(ep, legado):
    """None = episódio LEGADO INTACTO (id em legado.episodios E hash_canonico igual ao congelado). Senão: True (id
    fora da lista) ou o motivo (texto) — episódio legado reescrito no lugar é peça NOVA."""
    if not isinstance(ep, dict):
        return "sem episódio"
    iid = ep.get("id")
    if iid not in legado.episodios:
        return True
    if hash_episodio(ep) != legado.episodios[iid]:
        return "episódio legado REESCRITO: o hash_canonico não é o congelado"
    return None


def motivo_item_novo(item, legado, fila="reels.json", origem=None, amarrado=False):
    """None = item LEGADO da fila `fila`. Senão True (id fora da lista DESTA fila) ou o motivo (texto).
    `origem`: o episódio (ou spec) de onde o conteúdo do item VEM — o escritor o gera dele; no portão, o do
    entretenimento. Origem fora da lista ou reescrita = peça NOVA, qualquer que seja o id do item.
    `amarrado`: o item é o do episódio de MESMO id do entretenimento (o checar_entretenimento amarra vídeo, legenda,
    `scenes` e irmão ao texto do episódio): episódio legado intacto ainda não anexado entra como legado."""
    lista = legado.da_fila(fila)
    iid = item.get("id")
    if isinstance(origem, dict):
        m = motivo_episodio_novo(origem, legado)
        if m is not None:
            if m is True:
                return True if iid not in lista else "o conteúdo vem de episódio/spec FORA da lista congelada"
            return m
        if amarrado and fila == "reels.json" and origem.get("id") == iid:
            return None
    return True if iid not in lista else None


def _lista(x):
    if x is None:
        return []
    return list(x) if isinstance(x, (list, tuple)) else [x]


def _unicos(dicts):
    """Cópias com conteúdo DIFERENTE (a mesma por identidade ou igualdade conta uma vez), na ordem."""
    out = []
    for d in dicts:
        if isinstance(d, dict) and not any(x is d or x == d for x in out):
            out.append(d)
    return out


def problemas_item_vs_episodio(item, ep, novo):
    """O escritor copia familia e so_instagram do episódio: a fila não diverge dele nem o afrouxa."""
    if not isinstance(ep, dict):
        return []
    p = []
    vi, ve = item.get("so_instagram", _AUSENTE), ep.get("so_instagram", _AUSENTE)
    if so_instagram(ep) and vi is not True:
        p.append("o episódio é SÓ do Instagram e o item da fila não diz so_instagram: true — a fila não afrouxa o "
                 "episódio")
    if novo and ve is not _AUSENTE and vi is not _AUSENTE and vi != ve:
        p.append(f"so_instagram da fila ({vi!r}) diverge do episódio ({ve!r}) — o escritor copia do episódio")
    if "familia" in ep and (novo or "familia" in item) and item.get("familia", _AUSENTE) != ep["familia"]:
        p.append(f"familia da fila ({item.get('familia', '(ausente)')!r}) diverge do episódio ({ep['familia']!r}) — "
                 "o escritor copia do episódio")
    return p


def problemas_item(item, legado, fila="reels.json", origem=None, episodios=(), amarrado=False, exige_formato=True):
    """Tudo o que a regra cobra de UM item de reels.json/posts.json: o marcador (legado POR LISTA) e a coerência com
    a origem e com TODA cópia de episódio de mesmo id (`episodios`)."""
    novo = motivo_item_novo(item, legado, fila, origem, amarrado)
    p = problemas_marcador(item, novo, exige_formato=exige_formato)
    for e in _unicos(_lista(origem) + _lista(episodios)):
        p += problemas_item_vs_episodio(item, e, novo)
    return p


def problemas_episodios_da_peca(item, legado, fila="reels.json", origem=None, episodios=(), amarrado=False):
    """Item NOVO: o episódio de onde ele vem (e toda cópia de mesmo id) também declara o marcador, se for novo ou
    reescrito — "so_instagram explícito no episódio novo E no item escrito para ele". Item legado: []."""
    if not motivo_item_novo(item, legado, fila, origem, amarrado):
        return []
    p = []
    for e in _unicos(_lista(origem) + _lista(episodios)):
        p += problemas_marcador(e, motivo_episodio_novo(e, legado))
    return p


def marcador_do_episodio(ep):
    """Campos que o ESCRITOR copia do episódio para o item da fila: familia e so_instagram, só os que o episódio
    tiver — nunca valor padrão (episódio legado sem o campo gera item sem o campo)."""
    return {k: ep[k] for k in ("familia", "so_instagram") if k in ep}


def marcador_do_post(spec):
    """Para os escritores de posts.json: formato, familia e so_instagram COPIADOS da especificação do post (dict),
    só os que ela tiver — nunca valor padrão."""
    return {k: spec[k] for k in ("formato", "familia", "so_instagram") if isinstance(spec, dict) and k in spec}


def exigir_item_da_fila(item, origem=None, legado=None, fila="reels.json", exige_formato=True, amarrado=False,
                        episodios=None):
    """Para os ESCRITORES: recusa (SystemExit) o item que o portão reprovaria pela regra de distribuição — antes de
    renderizar ou de mexer na fila (um item ruim na fila derrubaria o publish inteiro). `origem`: o episódio (ou a
    especificação) de onde o escritor gera o item. `episodios`: as cópias de episódio de mesmo id (None = lê TODAS
    de episodios*.py, como o portão; fonte que não importa = recusa)."""
    legado = legado_ou_sair() if legado is None else legado
    if episodios is None:
        copias, erros = carregar_copias()
        if erros:
            raise SystemExit(f"ABORTADO (trava só-Instagram): {item.get('id')!r}: fonte de episódio não importou "
                             f"({erros[0]}) — o marcador das cópias de mesmo id não pôde ser conferido")
        episodios = copias.get(item.get("id"), [])
    kw = dict(origem=origem, episodios=episodios, amarrado=amarrado)
    probs = (problemas_item(item, legado, fila, exige_formato=exige_formato, **kw)
             + [f"episódio: {x}" for x in problemas_episodios_da_peca(item, legado, fila, **kw)])
    if probs:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {item.get('id')!r} não entra em {fila}: " + "; ".join(probs))


# ------------------------------------------------------------------ fontes (todas as cópias)
def carregar_copias(raiz=None):
    """({id: [cópias com conteúdo distinto]}, erros) de TODO episodios*.py/episodio_*.py — a MESMA varredura de
    checar_aprovacoes.carregar_fontes, guardando todas as cópias (a primeira não esconde a segunda)."""
    from checar_aprovacoes import carregar_fontes
    copias = {}
    _fontes, _dup, erros = carregar_fontes(raiz or ROOT, copias=copias)
    return copias, erros


def normalizar_fontes(fontes):
    """{id: dict} ou {id: [dicts]} -> {id: [cópias distintas]} (os testes injetam a primeira forma)."""
    return {k: _unicos(_lista(v)) for k, v in (fontes or {}).items()}


def checar_ambiguas(fontes, prefixo="distribuição"):
    """id com mais de uma cópia de CONTEÚDO DIFERENTE: não dá para saber qual marcador vale -> reprova."""
    return [f"{iid}: {prefixo}: fonte AMBÍGUA — {len(eps)} episódios com este id e conteúdo diferente (a primeira cópia "
            "esconderia a outra; qualquer uma presa ao Instagram prende)"
            for iid, eps in sorted(normalizar_fontes(fontes).items()) if len(eps) > 1]


def itens_das_filas(raiz=None):
    """{id: [itens de reels.json e posts.json com esse id]}. Arquivo ausente ou ilegível = FilaIlegivel."""
    raiz = raiz or ROOT
    out = {}
    for nome in FILAS:
        try:
            with open(os.path.join(raiz, nome), encoding="utf-8-sig") as f:
                itens = json.load(f)
        except (OSError, ValueError) as e:
            raise FilaIlegivel(f"{nome} ilegível ({e})")
        if not isinstance(itens, list):
            raise FilaIlegivel(f"{nome} não é uma lista de itens")
        for it in itens:
            if isinstance(it, dict):
                out.setdefault(it.get("id"), []).append(it)
    return out


def series_youtube(series=None):
    """({id: [(módulo, episódio)]}, problemas) das séries que o caminho do YouTube lê. Módulo que não importa ou sem
    episódio = problema (a trava não fica cega em silêncio)."""
    import importlib
    pecas, probs = {}, []
    for nome in (SERIES_YOUTUBE if series is None else series):
        try:
            mod = importlib.import_module(nome)
        except Exception as e:                     # noqa: BLE001 — fonte que não importa = série cega = reprova
            probs.append(f"série {nome}.py não importou ({type(e).__name__}: {e}) — a trava só-Instagram ficaria cega")
            continue
        n = 0
        for valor in vars(mod).values():
            if isinstance(valor, list) and valor and all(isinstance(x, dict) and "id" in x for x in valor):
                for ep in valor:
                    pecas.setdefault(ep["id"], []).append((f"{nome}.py", ep)); n += 1
        if not n:
            probs.append(f"série {nome}.py sem nenhum episódio — a trava só-Instagram ficaria cega")
    return pecas, probs


# ------------------------------------------------------------------ checagens de lote (portões)
def checar_episodios(fontes, legado):
    """CI (distribuicao.py --conferir) — TODO episódio de TODA série (fontes = {id: dict | [cópias]}): episódio NOVO
    ou REESCRITO declara so_instagram; regenerativa/gravado exige true; lista fechada; cópia ambígua reprova."""
    fontes = normalizar_fontes(fontes)
    p = checar_ambiguas(fontes, prefixo="(episódio)")
    for iid in sorted(fontes):
        for e in fontes[iid]:
            p += [f"{iid} (episódio): {x}" for x in problemas_marcador(e, motivo_episodio_novo(e, legado))]
    return p


def checar_posts(posts, fontes, legado):
    """posts.json: a MESMA regra dos reels (id novo sem formato ou sem so_instagram reprova; regenerativa/gravado
    exige true; lista fechada; coerência com TODA cópia de episódio de mesmo id), legado SÓ por legado.posts, e id
    repetido reprova (um item novo com o id de um post legado se passaria por legado)."""
    fontes = normalizar_fontes(fontes)
    p = []
    ids = [it.get("id") for it in posts if isinstance(it, dict)]
    for d in sorted({i for i in ids if isinstance(i, str) and ids.count(i) > 1}):
        p.append(f"{d} (posts.json): id repetido na fila ({ids.count(d)}x) — o item novo se passaria pelo legado")
    for it in posts:
        iid = it.get("id") if isinstance(it, dict) else None
        if not (isinstance(iid, str) and iid):
            p.append(f"posts.json: item sem 'id' legível ({str(it)[:60]})")
            continue
        eps = fontes.get(iid, [])
        p += [f"{iid} (posts.json): {x}" for x in problemas_item(it, legado, "posts.json", episodios=eps)]
        p += [f"{iid} (posts.json, episódio): {x}"
              for x in problemas_episodios_da_peca(it, legado, "posts.json", episodios=eps)]
    return p


def checar_filas_cruzadas(reels, posts):
    """O mesmo id nas DUAS filas: outro motor que lê as duas veria duas peças com um id só -> reprova."""
    r = {it.get("id") for it in reels if isinstance(it, dict)}
    return [f"{iid}: id nas DUAS filas (reels.json e posts.json) — cada peça tem um id só"
            for iid in sorted(i for i in {it.get("id") for it in posts if isinstance(it, dict)} & r
                              if isinstance(i, str))]


# ------------------------------------------------------------------ consumidores fora do Instagram
def motivo_fora_do_instagram(iid, ep, legado, extras=()):
    """Por que a peça `iid` NÃO pode sair do Instagram (None = pode). `ep`: o episódio, ou a lista de TODAS as cópias
    de mesmo id (None/[] = não achado); `extras`: outros dicts da MESMA peça (metadado do YouTube, irmão _yt_, item de
    reels.json/posts.json) — qualquer um preso prende."""
    eps = _unicos(_lista(ep))
    for d in eps + [x for x in extras if isinstance(x, dict)]:
        if so_instagram(d):
            v = d.get("so_instagram", _AUSENTE)
            causa = (_por_que_exige(d) or ("so_instagram: true" if v is True else "")
                     or (f"so_instagram não booleano {v!r}" if v is not _AUSENTE and not isinstance(v, bool) else "")
                     or "; ".join(valores_desconhecidos(d)))
            return f"é SÓ do Instagram ({causa}; {DECISAO})"
    if len(eps) > 1:
        return (f"fonte AMBÍGUA: {len(eps)} episódios com o id {iid!r} e conteúdo diferente — não dá para provar qual "
                "sai")
    if not eps:
        return "sem episódio nas fontes — não dá para provar que ele pode sair do Instagram"
    novo = motivo_episodio_novo(eps[0], legado)
    if novo and not isinstance(eps[0].get("so_instagram"), bool):
        return (f"{_rotulo_novo(novo)} sem so_instagram explícito no episódio — não declarar não é poder sair do "
                "Instagram")
    return None


def recusar_fora_do_instagram(ep, destino, legado=None, raiz=None):
    """Para quem leva peça para FORA do Instagram (variante do YouTube, render de série do YouTube): SystemExit se a
    peça não pode sair. Olha o episódio, TODA cópia de mesmo id nos episodios*.py e os itens de reels.json/posts.json
    de mesmo id (marcar so_instagram: true no item é o jeito de prender peça legada sem mexer no episódio)."""
    legado = legado_ou_sair() if legado is None else legado
    iid = ep.get("id")
    pare = f"ABORTADO (trava só-Instagram): {iid!r}"
    try:
        copias, erros = carregar_copias(raiz)
        filas = itens_das_filas(raiz)
    except FilaIlegivel as e:
        raise SystemExit(f"{pare}: {e} — sem a fila não dá para ler a marca da peça; nada foi gerado para o {destino}.")
    if erros:
        raise SystemExit(f"{pare}: fonte de episódio não importou ({erros[0]}) — as outras cópias não puderam ser "
                         f"conferidas; nada foi gerado para o {destino}.")
    m = motivo_fora_do_instagram(iid, [ep] + copias.get(iid, []), legado, extras=filas.get(iid, []))
    if m:
        raise SystemExit(f"{pare} {m} — nada foi gerado para o {destino}.")


def exigir_episodio_para_render(ep, quem, legado=None, raiz=None):
    """Para quem RENDERIZA episódio de qualquer série (gerar_reel_voz, gerar_reel_narrativo): episódio de série do
    caminho YouTube passa pela trava de quem leva peça para FORA do Instagram (recusar_fora_do_instagram); os demais,
    pela regra do marcador (episódio NOVO ou REESCRITO declara so_instagram; regenerativa/gravado exige true)."""
    legado = legado_ou_sair() if legado is None else legado
    yt, probs = series_youtube()
    if probs:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {probs[0]} — {quem} não renderiza às cegas.")
    if ep.get("id") in yt:
        return recusar_fora_do_instagram(ep, f"YouTube ({quem}: episódio de série do caminho YouTube)", legado=legado,
                                         raiz=raiz)
    probs = problemas_marcador(ep, motivo_episodio_novo(ep, legado))
    if probs:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {ep.get('id')!r} não renderiza em {quem}: " + "; ".join(probs))


# ------------------------------------------------------------------ lista congelada: conferir e (re)congelar
DOC_LEGADO = ("O que JÁ EXISTIA quando a trava só-Instagram nasceu (decisão do Dr. de 08/12/2026, p1796784743445: a "
              "frente regenerativa e o rosto gravado entram SÓ no Instagram). Congelado: o sha256 deste arquivo está "
              "fixado em distribuicao.SHA256_LEGADO; mexer aqui sem mudar o código reprova os portões. Legado é POR "
              "LISTA: reels (ids de reels.json), posts (ids de posts.json), episodios ({id: hash_canonico} de todos os "
              "episodios*.py — episódio reescrito deixa de ser legado). Fora disso é NOVO: exige `formato` (item de "
              "fila) e `so_instagram` explícito (distribuicao.py). lote_legado_pre_gate = ids do lote isento "
              "LEGADO-PRE-GATE de aprovacoes.json: id novo posto nesse lote reprova, e só se isenta o que estava em "
              "reels (checar_aprovacoes). Gerado por: python distribuicao.py --recongelar --base <commit>.")


def gerar_legado(raiz, base, criado_em=None):
    """O objeto da lista congelada a partir do repo em `raiz` (para --recongelar). Fonte ambígua, fonte que não
    importa ou id repetido numa fila = LegadoInvalido: não se congela o que não se consegue ler sem dúvida."""
    from checar_aprovacoes import carregar_fontes, carregar_json
    ids = {}
    for nome, chave in (("reels.json", "reels"), ("posts.json", "posts")):
        lista = [it.get("id") for it in carregar_json(os.path.join(raiz, nome))]
        if len(lista) != len(set(lista)) or any(not (isinstance(i, str) and i) for i in lista):
            raise LegadoInvalido(f"{nome} com id repetido ou ilegível — não se congela")
        ids[chave] = sorted(lista)
    fontes, dups, erros = carregar_fontes(raiz)
    if dups or erros:
        raise LegadoInvalido(f"fontes de episódio ambíguas {dups} ou que não importam {erros} — não se congela")
    reg = carregar_json(os.path.join(raiz, "aprovacoes.json"))
    lote = next((l for l in reg.get("lotes", []) if l.get("lote") == LOTE_LEGADO_PRE_GATE), {"episodios": []})
    lote_ids = [e.get("id") for e in lote.get("episodios", [])]
    if len(lote_ids) != len(set(lote_ids)) or any(not (isinstance(i, str) and i) for i in lote_ids):
        raise LegadoInvalido(f"lote {LOTE_LEGADO_PRE_GATE} com id repetido ou ilegível — não se congela")
    return {"_doc": DOC_LEGADO, "base_commit": base, "criado_em": criado_em or dt.date.today().isoformat(),
            "reels": ids["reels"], "posts": ids["posts"],
            "episodios": {k: hash_episodio(fontes[k]) for k in sorted(fontes)},
            "lote_legado_pre_gate": sorted(lote_ids)}


def texto_legado(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"


def conferir_tudo(raiz=None):
    """(problemas, linha de resumo) para --conferir: a lista congelada e TODO episódio de TODA série."""
    try:
        leg = carregar_legado()
    except LegadoInvalido as e:
        return [str(e)], ""
    copias, erros = carregar_copias(raiz)
    probs = [f"fonte de episódio não importou ({x}) — o marcador dela não pôde ser conferido" for x in erros]
    probs += checar_episodios(copias, leg)
    return probs, (f"{os.path.basename(ARQ_LEGADO)} confere com SHA256_LEGADO | legado: {leg.contagens()} | episódios "
                   f"conferidos: {sum(len(v) for v in copias.values())} cópia(s) de {len(copias)} id(s)")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--conferir"]:
        probs, resumo = conferir_tudo()
        if probs:
            print(f"REPROVADO ({len(probs)} problema(s)):")
            for x in probs:
                print("  -", x)
            return 1
        print(f"OK: {resumo}")
        return 0
    if len(argv) == 3 and argv[0] == "--recongelar" and argv[1] == "--base" and argv[2]:
        obj = gerar_legado(ROOT, argv[2])
        with open(ARQ_LEGADO, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto_legado(obj))
        with open(ARQ_LEGADO, "rb") as f:
            sha = sha256_conteudo(f.read())
        print(f"{os.path.basename(ARQ_LEGADO)} reescrito: {len(obj['reels'])} reels, {len(obj['posts'])} posts, "
              f"{len(obj['episodios'])} episódios, lote {len(obj['lote_legado_pre_gate'])}.\n"
              f"Ponha em distribuicao.SHA256_LEGADO: {sha}\n"
              "Até a constante mudar, TODOS os portões ficam vermelhos (de propósito).")
        return 0
    print(__doc__.strip().splitlines()[-2].strip())
    print(__doc__.strip().splitlines()[-1].strip())
    return 2


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
