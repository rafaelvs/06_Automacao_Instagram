# -*- coding: utf-8 -*-
"""
distribuicao.py — trava SÓ-INSTAGRAM (decisão do Dr. de 08/12/2026, p1796784743445: a frente REGENERATIVA e o ROSTO
GRAVADO entram SÓ no Instagram). Antes de qualquer peça dessas existir, o motor ganha travas que FALHAM FECHADO.

UMA regra, usada por todo mundo que decide se uma peça pode sair do Instagram ou entrar na fila:
  * `so_instagram` é BOOLEANO EXPLÍCITO no episódio NOVO e no item de reels.json/posts.json escrito para ele.
    Não declarar NÃO é poder sair do Instagram; valor que não é true/false reprova.
  * familia "regenerativa" ou formato "gravado"  =>  so_instagram TEM de ser true (vale até para legado). A grafia não
    abre furo: a comparação do VALOR é NORMALIZADA (caixa, espaço, acento, pontuação) e pelo RADICAL ("regenerativ"
    na familia; "gravad" ou "rosto" no formato), e familia/formato são LISTA FECHADA — valor fora de FAMILIAS/FORMATOS
    reprova (e, para quem leva peça para fora do Instagram, PRENDE: dúvida prende).
  * A CHAVE também (revisão 2, 09/12/2026: 'família' com acento desligava a trava de ponta a ponta): a trava só lê
    'familia', 'formato' e 'so_instagram', e toda chave que se pareça com elas sem ser elas é DÚVIDA — reprova e
    prende: a que, normalizada (acento NFC/NFD, caixa, espaço, pontuação, largura), vira uma das três ('família',
    'Formato', 'familia ', 'so_Instagram'); a que tem letra fora do alfabeto latino depois de normalizada (homóglifo:
    'о' cirílico em 'fоrmato'); a que não é texto. Chave de marcador REPETIDA no mesmo objeto (JSON das filas,
    seo_*.json, irmão _yt_; dict literal de episodios*.py e da especificação dos escritores) também: o leitor ficaria
    com a última em silêncio.
  * LEGADO É POR LISTA, e EPISÓDIO É POR CONTEÚDO:
      - item de posts.json: legado só se id ∈ legado.posts;
      - item de reels.json: legado se id ∈ legado.reels, ou se é o item AMARRADO ao episódio LEGADO INTACTO de mesmo id
        em episodios_entretenimento.py (episódio aprovado ainda não anexado: entra sem marcador; o
        checar_entretenimento amarra o item ao episódio por vídeo, legenda, `scenes` e hash do irmão);
      - item cujo conteúdo VEM de um episódio (o escritor o gera dele; no portão, o do entretenimento) é NOVO se esse
        episódio está fora da lista ou foi reescrito — qualquer que seja o id do item;
      - episódio (qualquer série, seo_*.json, irmão _yt_): legado só se id ∈ legado.episodios E o hash do CONTEÚDO
        (hash_episodio: o JSON canônico da aprovação SEM `layout`, que 5 módulos atribuem pela POSIÇÃO na lista) igual
        ao congelado. Episódio legado REESCRITO no lugar vira peça NOVA e passa a exigir so_instagram explícito.
      - o pulo de "lâmina antiga" do checar_entretenimento vale só para id ∈ legado.reels.
  * id repetido reprova: em reels.json, em posts.json, nas DUAS filas ao mesmo tempo e entre episódios (cópias com
    conteúdo diferente, ou ids que só diferem na CAIXA — no Windows, onde se sobe o vídeo, são o mesmo arquivo
    reels/_preview_<id>.mp4). Quem leva peça para fora do Instagram olha TODAS as cópias, os metadados e os itens de
    fila de mesmo id: qualquer um preso prende.
  * O escritor da fila COPIA `familia` e `so_instagram` do episódio (marcador_do_episodio), nunca de valor padrão, e o
    portão confere: item novo com so_instagram/familia diferente do episódio reprova; episódio só-do-IG com item que
    não diz so_instagram: true reprova (a fila nunca afrouxa o episódio). Especificação com chave torta é RECUSADA
    (antes a cópia descartava a chave e lavava o rótulo).

ONDE CADA PARTE É COBRADA
  publish.yml (checar_entretenimento, sem mudar os passos): TODO item de reels.json e posts.json, o episódio de onde
    vem cada item NOVO, cópias ambíguas e as duas filas. Episódio que NÃO está na fila (rascunho, série só do YouTube)
    NÃO derruba a publicação do Instagram — é cobrado no ci-testes (distribuicao.py --conferir: TODOS os episodios*.py),
    no render (checar_episodio), nos escritores e no caminho do YouTube (variante, gate_youtube, gerar_reel_voz).
  checar_aprovacoes.py: o lote isento LEGADO-PRE-GATE está congelado aqui — id novo posto nele reprova, e só se isenta
    id do lote que JÁ estava em reels.json no congelamento (os reel04–reel30 do lote, fora da fila desde 13/09, não).
  escritores (animado/anexar, anexar_lote_julho, publicar_narrativos, gerar_reels, reels_batch, gerar_conteudo,
    posts_batch1, posts_batch2): exigir_item_da_fila ANTES de renderizar ou escrever. Os 4 de lâmina (anexar_lote_julho,
    publicar_narrativos, gerar_reels, reels_batch) só REGENERAM lâmina legada: peça nova é recusada sempre.
  consumidores fora do IG (animado/variante_youtube, gate_youtube, gerar_reel_voz, gerar_reel_narrativo; o vídeo
    gravado em reels/ só com o nome da própria peça).

LISTA LEGADA CONGELADA
  distribuicao_legado.json fica na raiz, ordenado, e o sha256 do conteúdo (EOL normalizado a \\n, como em
  checar_aprovacoes.sha256_arquivo) está fixado em SHA256_LEGADO, abaixo. Mexer na lista sem mudar esta constante
  REPROVA todos os portões: a lista não cresce sem mudar código (e mudar código é revisão, não acidente).
  "episodios" guarda {id: hash_episodio} de cada episódio no congelamento. Gerada por `--recongelar` a partir de
  reels.json, posts.json, checar_aprovacoes.carregar_fontes(".") e do lote LEGADO-PRE-GATE de aprovacoes.json.
  Recongelar é DECISÃO, não manutenção: o comando compara com a lista vigente, LISTA o que entraria (id novo nas
  filas ou nos episódios, episódio legado reescrito) e só congela o que vier em --aceitar; peça só-do-Instagram (ou em
  dúvida) fica sempre de fora; o lote LEGADO-PRE-GATE não cresce; --base é resolvido pelo git (SHA completo gravado) e
  tem de ter as MESMAS entradas do HEAD, commitadas; --criado-em fixa a data (a lista se regenera byte a byte).

Uso:
  python distribuicao.py --conferir     # lista congelada (sha256 + forma) + TODOS os episódios (CI)
  python distribuicao.py --pre-merge    # o que entrou depois do congelamento (antes de subir o branch: §14 do runbook)
  python distribuicao.py --recongelar --base <commit> --criado-em AAAA-MM-DD [--aceitar id1,id2]
"""
import ast
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata

ROOT = os.path.dirname(os.path.abspath(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

import regra_reels  # noqa: E402  (fonte única dos nomes dos formatos de vídeo; não importa nada pesado)

ARQ_LEGADO = os.path.join(ROOT, "distribuicao_legado.json")
SHA256_LEGADO = "sha256:b6ec99e8b988587e4f0b12aae0ed0fcd0df03b26097c554708cbdf925995efad"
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
# RADICAIS (texto normalizado): casam a grafia que escapa da lista ("Regenerativa", "rosto_gravado", "video_gravado").
# Soltos DE PROPÓSITO (falha fechado): formato NOVO cujo nome tenha "gravad" ou "rosto" (voz_gravada, rosto_animado)
# nasce preso ao Instagram — incluí-lo em FORMATOS sem prender é decisão registrada (runbook §14), não ajuste.
RADICAIS_FAMILIA_SO_IG = ("regenerativ",)
RADICAIS_FORMATO_SO_IG = ("gravad", "rosto")
# esqueleto da chave -> a ÚNICA grafia que a trava lê
CHAVES_MARCADOR = {"familia": "familia", "formato": "formato", "soinstagram": "so_instagram"}
# chave que COMEÇA como um marcador sem ser ele ('formato_video', 'family', 'format', 'so_instagram_ok', 'so_ig'):
# a trava não a lê, então é dúvida e prende (nenhuma chave de dado, especificação ou metadado começa assim em 09/12/2026).
PREFIXOS_MARCADOR = ("famil", "format", "soinst", "soig")
# fora do hash do CONTEÚDO do episódio legado: atribuído no import pela POSIÇÃO na lista (ganchos_layout)
CAMPOS_FORA_DO_HASH_LEGADO = ("layout",)
DECISAO = "decisão do Dr. de 08/12/2026: regenerativa e rosto gravado só no Instagram"
_AUSENTE = object()
_SHA = re.compile(r"^sha256:[0-9a-f]{64}$")
_DATA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class LegadoInvalido(Exception):
    """distribuicao_legado.json ausente, ilegível, mal formado ou com sha256 diferente de SHA256_LEGADO."""


class FilaIlegivel(Exception):
    """reels.json/posts.json ausente ou ilegível: quem leva peça para fora do Instagram não consegue ler a marca."""


class ChaveRepetida(ValueError):
    """JSON com chave de marcador repetida no mesmo objeto (o json comum ficaria com a última em silêncio)."""


def hash_episodio(ep):
    """Hash do CONTEÚDO do episódio na lista legada: o JSON canônico da aprovação clínica
    (checar_aprovacoes.hash_canonico) do dict SEM `layout` (CAMPOS_FORA_DO_HASH_LEGADO). O layout é composição visual
    que 5 módulos atribuem NO IMPORT pela POSIÇÃO na lista (ganchos_layout.layout_para_sequencia balanceia por uso e
    proíbe repetir o vizinho): incluir um episódio novo, marcado, mudava o layout — e o hash — de 9 a 17 legados que
    ninguém tocou (falso 'REESCRITO' em cascata; revisão 2, 09/12/2026). O hash da aprovação clínica e o do irmão do
    vídeo seguem cobrindo o dict INTEIRO."""
    from checar_aprovacoes import hash_canonico
    if not isinstance(ep, dict):
        return hash_canonico(ep)
    return hash_canonico({k: v for k, v in ep.items() if k not in CAMPOS_FORA_DO_HASH_LEGADO})


def _hash_v1(ep):
    """Definição da 1ª lista (26dd7f3): hash_canonico do dict INTEIRO (layout incluído). Só para o --recongelar
    reconhecer como NÃO reescrito o episódio cujo hash antigo foi gravado nessa definição."""
    from checar_aprovacoes import hash_canonico
    return hash_canonico(ep)


class Legado:
    """O que JÁ EXISTIA no commit da trava, POR LISTA (nunca a união): `reels` e `posts` (ids de cada fila),
    `episodios` ({id: hash_episodio} — legado é o id E o conteúdo) e `lote_legado_pre_gate` (congelamento da ISENÇÃO
    de aprovação, não de fila). Não tem `in`: cada pergunta diz de que lista fala."""

    def __init__(self, reels=(), posts=(), episodios=None, lote_legado_pre_gate=()):
        episodios = {} if episodios is None else episodios
        if not isinstance(episodios, dict):
            raise TypeError("Legado.episodios é {id: hash_episodio} — legado de episódio é o id E o conteúdo")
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
    """VALOR comparável: sem acento, sem caixa, só letras e números ('Rosto Gravado' -> 'rostogravado')."""
    s = unicodedata.normalize("NFKD", str(v)).encode("ascii", "ignore").decode("ascii").casefold()
    return "".join(c for c in s if c.isalnum())


def _esqueleto(k):
    """CHAVE comparável SEM apagar o que não é latino: NFKD, sem diacrítico, casefold, só letras e números ('Família '
    -> 'familia'; o 'а' cirílico de 'fаmilia' continua lá — e é pego como não-ASCII, em vez de sumir como no _norm)."""
    s = unicodedata.normalize("NFKD", k)
    s = "".join(c for c in s if not unicodedata.combining(c)).casefold()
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


def problemas_chaves(d):
    """Chave SUSPEITA no dict (episódio, item de fila, especificação, metadado, irmão de vídeo) — a trava só lê
    'familia', 'formato' e 'so_instagram', e o que se parece com elas sem ser elas é DÚVIDA (reprova e prende):
    chave que não é texto; chave com letra fora do alfabeto latino depois de normalizada (homóglifo); chave que,
    normalizada (acento NFC/NFD, caixa, espaço, pontuação, largura), vira uma das três sem ser a canônica — inclusive
    DUAS chaves que viram a mesma (repetida/conflitante: a não canônica é acusada); chave que, normalizada, COMEÇA
    como uma delas sem ser ela (PREFIXOS_MARCADOR: 'formato_video', 'family'). ([] = ok)"""
    p = []
    for k in d:
        if not isinstance(k, str):
            p.append(f"chave {k!r} não é texto — a trava só lê 'familia', 'formato' e 'so_instagram' (dúvida prende)")
            continue
        e = _esqueleto(k)
        if not e.isascii():
            p.append(f"chave {k!r} tem letra fora do alfabeto latino (homóglifo?) — a trava só lê 'familia', 'formato' "
                     "e 'so_instagram' (dúvida prende)")
        elif e in CHAVES_MARCADOR and k != CHAVES_MARCADOR[e]:
            p.append(f"chave {k!r} parece {CHAVES_MARCADOR[e]} escrita de outro jeito — a trava só lê "
                     f"{CHAVES_MARCADOR[e]!r} (dúvida prende)")
        elif e.startswith(PREFIXOS_MARCADOR) and k not in CHAVES_MARCADOR.values():
            p.append(f"chave {k!r} começa como um marcador sem ser ele — a trava só lê 'familia', 'formato' e "
                     "'so_instagram' (renomeie para a chave certa ou tire o prefixo; dúvida prende)")
    return p


def valores_desconhecidos(d):
    """LISTA FECHADA: chave suspeita (problemas_chaves), familia/formato fora de FAMILIAS/FORMATOS ([] = ok)."""
    p = problemas_chaves(d)
    for campo, aceitos in (("familia", FAMILIAS), ("formato", FORMATOS)):
        v = d.get(campo)
        if v in (None, ""):
            continue
        if not (isinstance(v, str) and v in aceitos):
            p.append(f"{campo} {v!r} fora da lista fechada {sorted(aceitos)} — grafia diferente não escapa da trava")
    return p


def so_instagram(d):
    """True se ESTE dict (episódio, item de fila, metadado, irmão de vídeo) prende a peça ao Instagram:
    so_instagram true, familia regenerativa, formato gravado — ou so_instagram com valor que não é booleano, ou
    familia/formato fora da lista fechada, ou chave suspeita (dúvida prende: falha fechado)."""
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
    """None = episódio LEGADO INTACTO (id em legado.episodios E hash_episodio igual ao congelado). Senão: True (id
    fora da lista) ou o motivo (texto) — episódio legado reescrito no lugar é peça NOVA."""
    if not isinstance(ep, dict):
        return "sem episódio"
    iid = ep.get("id")
    if iid not in legado.episodios:
        return True
    if hash_episodio(ep) != legado.episodios[iid]:
        return "episódio legado REESCRITO: o hash do conteúdo não é o congelado"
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


def _recusar_chaves(d, oque):
    p = problemas_chaves(d)
    if p:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {oque}: " + "; ".join(p)
                         + " — o escritor não copia nem descarta chave torta (descartar lavava o rótulo): corrija a "
                           "especificação")


def marcador_do_episodio(ep):
    """Campos que o ESCRITOR copia do episódio para o item da fila: familia e so_instagram, só os que o episódio
    tiver — nunca valor padrão (episódio legado sem o campo gera item sem o campo). Episódio com chave suspeita
    ('família', 'Formato', homóglifo) é RECUSADO (SystemExit): copiar só a chave exata descartava a torta em silêncio."""
    _recusar_chaves(ep, f"episódio {ep.get('id')!r}")
    return {k: ep[k] for k in ("familia", "so_instagram") if k in ep}


def marcador_do_post(spec):
    """Para os escritores de posts.json: formato, familia e so_instagram COPIADOS da especificação do post (dict),
    só os que ela tiver — nunca valor padrão. Especificação que não é dict, ou com chave suspeita, é RECUSADA
    (SystemExit) em vez de virar marcador vazio (o post de regenerativa entrava com so_instagram false e sem rótulo)."""
    if spec is None:
        return {}
    if not isinstance(spec, dict):
        raise SystemExit(f"ABORTADO (trava só-Instagram): especificação do post não é um dict ({str(spec)[:60]!r}) — "
                         "o marcador não pode ser lido")
    _recusar_chaves(spec, "especificação do post")
    return {k: spec[k] for k in ("formato", "familia", "so_instagram") if k in spec}


def exigir_item_da_fila(item, origem=None, legado=None, fila="reels.json", exige_formato=True, amarrado=False,
                        episodios=None, so_legado=None):
    """Para os ESCRITORES: recusa (SystemExit) o item que o portão reprovaria pela regra de distribuição — antes de
    renderizar ou de mexer na fila (um item ruim na fila derrubaria o publish inteiro). `origem`: o episódio (ou a
    especificação) de onde o escritor gera o item — passa pela mesma regra. `episodios`: as cópias de episódio de
    mesmo id (None = lê TODAS de episodios*.py, como o portão; fonte que não importa = recusa). `so_legado`: nome do
    escritor de LÂMINA, que só regenera peça legada (a recusa de peça nova diz isso em vez de só 'sem formato')."""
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
        aviso = ""
        if so_legado and motivo_item_novo(item, legado, fila, origem, amarrado):
            aviso = (f"{so_legado} só regenera lâmina LEGADA e não anexa peça nova (vídeo novo entra pelo "
                     "animado/anexar; post novo, pelos escritores de posts com formato e so_instagram na "
                     "especificação) — ")
        raise SystemExit(f"ABORTADO (trava só-Instagram): {item.get('id')!r} não entra em {fila}: {aviso}"
                         + "; ".join(probs))


# ------------------------------------------------------------------ chave repetida (JSON e dict literal)
def _sem_marcador_repetido(pares):
    conta = {}
    for k, _v in pares:
        if isinstance(k, str):
            e = _esqueleto(k)
            if e in CHAVES_MARCADOR:
                conta[e] = conta.get(e, 0) + 1
    rep = sorted(CHAVES_MARCADOR[e] for e, n in conta.items() if n > 1)
    if rep:
        raise ChaveRepetida(f"chave {rep[0]!r} REPETIDA (ou em duas grafias) no mesmo objeto — o JSON ficaria com a "
                            "última em silêncio")
    return dict(pares)


def ler_json_estrito(caminho):
    """json (utf-8-sig) que NÃO aceita chave de marcador repetida no mesmo objeto ('so_instagram': true … 'so_instagram':
    false sairia false em silêncio): ChaveRepetida (é ValueError — quem lê trata como arquivo ilegível: falha fechado)."""
    with open(caminho, encoding="utf-8-sig") as f:
        return json.load(f, object_pairs_hook=_sem_marcador_repetido)


_CACHE_AST = {}


def chaves_repetidas_no_fonte(caminho):
    """Dict LITERAL do arquivo .py com chave de marcador repetida ({'so_instagram': True, …, 'so_instagram': False} —
    o Python fica com a última em silêncio; 'familia' e 'família' no mesmo dict também). -> ['arquivo:linha: …']"""
    nome = os.path.basename(caminho)
    try:
        st = os.stat(caminho)
        chave = (os.path.abspath(caminho), st.st_mtime_ns, st.st_size)
        if chave in _CACHE_AST:
            return list(_CACHE_AST[chave])
        with open(caminho, encoding="utf-8-sig") as f:
            arv = ast.parse(f.read(), filename=nome)
    except (OSError, SyntaxError, ValueError) as e:
        return [f"{nome}: não pôde ser lido para conferir chave repetida ({type(e).__name__}: {e})"]
    out = []
    for no in ast.walk(arv):
        if isinstance(no, ast.Dict):
            try:
                _sem_marcador_repetido([(k.value, None) for k in no.keys
                                        if isinstance(k, ast.Constant) and isinstance(k.value, str)])
            except ChaveRepetida as e:
                out.append(f"{nome}:{no.lineno}: {e} (dict literal: o Python fica com a última)")
    _CACHE_AST[chave] = tuple(out)
    return out


def chaves_repetidas_nas_fontes(raiz=None):
    """chaves_repetidas_no_fonte de TODO episodios*.py/episodio_*.py da raiz (a mesma varredura de carregar_fontes)."""
    raiz = raiz or ROOT
    out = []
    for nome in sorted(n for n in os.listdir(raiz) if n.startswith(("episodios", "episodio_")) and n.endswith(".py")):
        out += chaves_repetidas_no_fonte(os.path.join(raiz, nome))
    return out


def exigir_fonte_sem_chave_repetida(caminho, quem):
    """Para os escritores cuja ESPECIFICAÇÃO mora no próprio arquivo (POSTS, REELS): dict literal com chave de marcador
    repetida = SystemExit antes de escrever."""
    p = chaves_repetidas_no_fonte(caminho)
    if p:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {quem}: " + "; ".join(p))


# ------------------------------------------------------------------ fontes (todas as cópias)
def carregar_copias(raiz=None):
    """({id: [cópias com conteúdo distinto]}, erros) de TODO episodios*.py/episodio_*.py — a MESMA varredura de
    checar_aprovacoes.carregar_fontes, guardando todas as cópias (a primeira não esconde a segunda). Dict literal com
    chave de marcador repetida entra nos erros (a fonte não se lê sem dúvida)."""
    from checar_aprovacoes import carregar_fontes
    copias = {}
    _fontes, _dup, erros = carregar_fontes(raiz or ROOT, copias=copias)
    return copias, list(erros) + chaves_repetidas_nas_fontes(raiz or ROOT)


def normalizar_fontes(fontes):
    """{id: dict} ou {id: [dicts]} -> {id: [cópias distintas]} (os testes injetam a primeira forma)."""
    return {k: _unicos(_lista(v)) for k, v in (fontes or {}).items()}


def colisoes_de_caixa(ids):
    """Grupos de ids que só diferem na CAIXA ('Gesso_pos_op' x 'gesso_pos_op'): no Windows, onde se sobe o vídeo, são o
    MESMO arquivo reels/_preview_<id>.mp4 — um sobrescreve o outro."""
    grupos = {}
    for i in ids:
        if isinstance(i, str):
            grupos.setdefault(i.casefold(), set()).add(i)
    return [sorted(g) for _k, g in sorted(grupos.items()) if len(g) > 1]


def checar_ambiguas(fontes, prefixo="distribuição"):
    """id com mais de uma cópia de CONTEÚDO DIFERENTE (não dá para saber qual marcador vale) e ids de episódio que só
    diferem na caixa (o mesmo arquivo de vídeo no Windows) -> reprova."""
    fontes = normalizar_fontes(fontes)
    p = [f"{iid}: {prefixo}: fonte AMBÍGUA — {len(eps)} episódios com este id e conteúdo diferente (a primeira cópia "
         "esconderia a outra; qualquer uma presa ao Instagram prende)"
         for iid, eps in sorted(fontes.items(), key=lambda kv: str(kv[0])) if len(eps) > 1]
    p += [f"{' x '.join(g)}: {prefixo}: ids que só diferem na CAIXA — no Windows são o mesmo arquivo "
          "reels/_preview_<id>.mp4 (o vídeo de um sobrescreve o do outro)" for g in colisoes_de_caixa(fontes)]
    return p


def itens_das_filas(raiz=None):
    """{id: [itens de reels.json e posts.json com esse id]}. Arquivo ausente ou ilegível, item que não é objeto ou sem
    id de texto, chave de marcador repetida = FilaIlegivel (a marca não pôde ser lida: dúvida prende)."""
    raiz = raiz or ROOT
    out = {}
    for nome in FILAS:
        try:
            itens = ler_json_estrito(os.path.join(raiz, nome))
        except (OSError, ValueError) as e:
            raise FilaIlegivel(f"{nome} ilegível ({e})")
        if not isinstance(itens, list):
            raise FilaIlegivel(f"{nome} não é uma lista de itens")
        for i, it in enumerate(itens):
            iid = it.get("id") if isinstance(it, dict) else None
            if not (isinstance(iid, str) and iid):
                raise FilaIlegivel(f"{nome} ilegível: item na posição {i} não é objeto com 'id' de texto")
            out.setdefault(iid, []).append(it)
    return out


def series_youtube(series=None):
    """({id: [(módulo, episódio)]}, problemas) das séries que o caminho do YouTube lê. Módulo que não importa (sys.exit
    no import inclusive) ou sem episódio = problema (a trava não fica cega em silêncio)."""
    import importlib
    pecas, probs = {}, []
    for nome in (SERIES_YOUTUBE if series is None else series):
        try:
            mod = importlib.import_module(nome)
        except KeyboardInterrupt:
            raise
        except BaseException as e:                 # noqa: BLE001 — SystemExit no import também: série cega = reprova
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
    ou REESCRITO declara so_instagram; regenerativa/gravado exige true; lista fechada e chave suspeita; cópia ambígua e
    id que só difere na caixa reprovam."""
    fontes = normalizar_fontes(fontes)
    p = checar_ambiguas(fontes, prefixo="(episódio)")
    for iid in sorted(fontes, key=str):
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


def _ids_texto(itens):
    return {it.get("id") for it in itens if isinstance(it, dict) and isinstance(it.get("id"), str)}


def checar_filas_cruzadas(reels, posts):
    """O mesmo id nas DUAS filas: outro motor que lê as duas veria duas peças com um id só -> reprova. (Item que não
    é objeto, ou id que não é texto, é acusado por checar_posts/conferir — aqui não derruba com traceback.)"""
    return [f"{iid}: id nas DUAS filas (reels.json e posts.json) — cada peça tem um id só"
            for iid in sorted(_ids_texto(posts) & _ids_texto(reels))]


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
    pela regra do marcador (episódio NOVO ou REESCRITO declara so_instagram; regenerativa/gravado exige true). Id que só
    difere na CAIXA de outro episódio é recusado: o vídeo dele (reels/_preview_<id>.mp4) sobrescreveria, no Windows, o
    da outra peça — inclusive o Short de uma série do YouTube."""
    legado = legado_ou_sair() if legado is None else legado
    yt, probs = series_youtube()
    if probs:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {probs[0]} — {quem} não renderiza às cegas.")
    recusar_colisao_de_caixa(ep.get("id"), quem, raiz=raiz, outros_ids=yt)
    iid = ep.get("id")
    if iid in yt:
        return recusar_fora_do_instagram(ep, f"YouTube ({quem}: episódio de série do caminho YouTube)", legado=legado,
                                         raiz=raiz)
    probs = problemas_marcador(ep, motivo_episodio_novo(ep, legado))
    if probs:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {iid!r} não renderiza em {quem}: " + "; ".join(probs))


def recusar_colisao_de_caixa(iid, quem, raiz=None, outros_ids=()):
    """Para quem RENDERIZA reels/_preview_<id>.mp4: id que só difere na CAIXA de outro episódio (de qualquer
    episodios*.py) = SystemExit — no Windows, onde se sobe o vídeo, os dois nomes são o MESMO arquivo, e a peça
    sobrescreveria o vídeo da outra (uma só-do-IG no lugar do Short do YouTube). Fonte que não importa = recusa."""
    copias, erros = carregar_copias(raiz)
    if erros:
        raise SystemExit(f"ABORTADO (trava só-Instagram): fonte de episódio não importou ({erros[0]}) — {quem} não "
                         "renderiza às cegas.")
    caixa = sorted({i for i in list(copias) + list(outros_ids) if isinstance(i, str) and isinstance(iid, str)
                    and i != iid and i.casefold() == iid.casefold()})
    if caixa:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {iid!r} só difere na CAIXA de {caixa} — no Windows o vídeo "
                         f"reels/_preview_{iid}.mp4 seria o mesmo arquivo; {quem} não renderiza.")


def recusar_saida_em_reels(saida, iid, quem, raiz=None, so_padrao=False):
    """O que se sobe ao YouTube é o ARQUIVO reels/_preview_<id>.mp4, escolhido pelo NOME: vídeo gravado DENTRO de
    reels/ só com o nome da própria peça, _preview_<id>.mp4, comparado sem caixa — outro nome sobrescreveria o vídeo
    de outra peça (uma só-do-IG no lugar do Short). `so_padrao`: quem só grava o arquivo-irmão no caminho padrão
    (animado/render) recusa QUALQUER saída escolhida à mão dentro de reels/. SystemExit antes do 1º quadro."""
    raiz = raiz or ROOT
    pasta = os.path.normcase(os.path.realpath(os.path.join(raiz, "reels"))).casefold()
    alvo = os.path.normcase(os.path.realpath(saida)).casefold()
    if not (alvo == pasta or alvo.startswith(pasta.rstrip(os.sep) + os.sep)):
        return
    if so_padrao:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {quem}: saída {saida!r} dentro de reels/ escolhida à mão — "
                         "só o caminho padrão grava o arquivo-irmão (prova de qual texto gerou o vídeo); tire a opção.")
    if os.path.dirname(alvo) != pasta or os.path.basename(alvo) != f"_preview_{iid}.mp4".casefold():
        raise SystemExit(f"ABORTADO (trava só-Instagram): {quem}: saída {saida!r} dentro de reels/ com nome de OUTRA "
                         f"peça — o vídeo de {iid!r} só pode ser reels/_preview_{iid}.mp4 (o upload do YouTube escolhe "
                         "o arquivo pelo nome).")


# ------------------------------------------------------------------ lista congelada: conferir, pré-merge e (re)congelar
DOC_LEGADO = ("O que JÁ EXISTIA quando a trava só-Instagram nasceu (decisão do Dr. de 08/12/2026, p1796784743445: a "
              "frente regenerativa e o rosto gravado entram SÓ no Instagram). Congelado: o sha256 deste arquivo está "
              "fixado em distribuicao.SHA256_LEGADO; mexer aqui sem mudar o código reprova os portões. Legado é POR "
              "LISTA: reels (ids de reels.json), posts (ids de posts.json), episodios ({id: hash_episodio} de todos os "
              "episodios*.py, o JSON canônico SEM layout — episódio reescrito deixa de ser legado). Fora disso é NOVO: "
              "exige `formato` (item de fila) e `so_instagram` explícito (distribuicao.py). lote_legado_pre_gate = ids "
              "do lote isento LEGADO-PRE-GATE de aprovacoes.json: id novo posto nesse lote reprova, e só se isenta o "
              "que estava em reels (checar_aprovacoes). Gerado por: python distribuicao.py --recongelar --base "
              "<commit> --criado-em <data> [--aceitar ids].")


def gerar_legado(raiz, base, criado_em=None, arquivos=None):
    """O objeto da lista congelada a partir do repo em `raiz`. Fonte ambígua, fonte que não importa, chave de marcador
    repetida ou id repetido numa fila = LegadoInvalido: não se congela o que não se consegue ler sem dúvida.
    `arquivos` (lista, opcional): recebe os arquivos de `raiz` que decidiram o conteúdo (as filas, o registro e todo
    .py carregado para ler os episódios) — o --recongelar exige que estejam commitados e iguais aos de --base."""
    from checar_aprovacoes import carregar_fontes
    raiz = os.path.abspath(raiz)
    ids = {}
    for nome, chave in (("reels.json", "reels"), ("posts.json", "posts")):
        try:
            itens = ler_json_estrito(os.path.join(raiz, nome))
        except (OSError, ValueError) as e:
            raise LegadoInvalido(f"{nome} ilegível ({e}) — não se congela")
        lista = [it.get("id") if isinstance(it, dict) else None for it in (itens if isinstance(itens, list) else [None])]
        if len(lista) != len(set(map(str, lista))) or any(not (isinstance(i, str) and i) for i in lista):
            raise LegadoInvalido(f"{nome} com id repetido ou ilegível — não se congela")
        ids[chave] = sorted(lista)
    fontes, dups, erros = carregar_fontes(raiz)
    rep = chaves_repetidas_nas_fontes(raiz)
    if dups or erros or rep:
        raise LegadoInvalido(f"fontes de episódio ambíguas {dups}, que não importam {erros} ou com chave repetida "
                             f"{rep} — não se congela")
    reg = ler_json_estrito(os.path.join(raiz, "aprovacoes.json"))
    lote = next((l for l in reg.get("lotes", []) if l.get("lote") == LOTE_LEGADO_PRE_GATE), {"episodios": []})
    lote_ids = [e.get("id") for e in lote.get("episodios", [])]
    if len(lote_ids) != len(set(map(str, lote_ids))) or any(not (isinstance(i, str) and i) for i in lote_ids):
        raise LegadoInvalido(f"lote {LOTE_LEGADO_PRE_GATE} com id repetido ou ilegível — não se congela")
    if arquivos is not None:
        proprios = {os.path.normcase(os.path.join(ROOT, n)) for n in ("distribuicao.py", "checar_aprovacoes.py")}
        for m in list(sys.modules.values()):
            f = getattr(m, "__file__", None)
            if not f or not f.endswith(".py"):
                continue
            f = os.path.abspath(f)
            if os.path.normcase(f).startswith(os.path.normcase(raiz) + os.sep) and os.path.normcase(f) not in proprios:
                arquivos.append(os.path.relpath(f, raiz).replace(os.sep, "/"))
        arquivos += ["reels.json", "posts.json", "aprovacoes.json"]
    return {"_doc": DOC_LEGADO, "base_commit": base, "criado_em": criado_em or dt.date.today().isoformat(),
            "reels": ids["reels"], "posts": ids["posts"],
            "episodios": {k: hash_episodio(fontes[k]) for k in sorted(fontes)},
            "lote_legado_pre_gate": sorted(lote_ids)}


def texto_legado(obj):
    return json.dumps(obj, ensure_ascii=False, indent=1) + "\n"


def _git(raiz, *args):
    try:
        r = subprocess.run(["git", *args], cwd=raiz, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError as e:
        return 127, "", str(e)
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def recongelar(raiz, base, criado_em, aceitar=(), anterior=None):
    """--recongelar: (objeto da lista nova, linhas do relatório). LegadoInvalido (nada se escreve) quando:
    --criado-em não é AAAA-MM-DD; não há lista vigente válida para comparar; --base não é um commit (git rev-parse);
    as ENTRADAS da lista (filas, registro, episodios*.py e o que eles importam) têm mudança não commitada, ou não são as
    mesmas em --base e no HEAD; o lote LEGADO-PRE-GATE cresceria; ou algum id ENTRARIA sem decisão. Entra = id novo
    em reels.json/posts.json/episódios ou episódio legado reescrito no lugar; cada um precisa vir em `aceitar`, e
    peça só-do-Instagram (ou em dúvida) fica SEMPRE de fora — continua cobrada como peça nova (aceitá-la reprova)."""
    rel = []
    if not (isinstance(criado_em, str) and _DATA.match(criado_em)):
        raise LegadoInvalido("--criado-em AAAA-MM-DD é obrigatório: a lista só se regenera byte a byte com a mesma data")
    try:
        dt.date.fromisoformat(criado_em)
    except ValueError:
        raise LegadoInvalido(f"--criado-em {criado_em!r} não é uma data")
    if anterior is None:
        raise LegadoInvalido("sem a lista vigente válida não há com o que comparar: restaure distribuicao_legado.json "
                             "(git checkout) antes de recongelar")
    rc, sha, err = _git(raiz, "rev-parse", "--verify", "--quiet", f"{base}^{{commit}}")
    if rc != 0 or not re.fullmatch(r"[0-9a-f]{40}", sha):
        raise LegadoInvalido(f"--base {base!r} não é um commit deste repositório (git rev-parse: {err or rc})")
    arquivos = []
    obj = gerar_legado(raiz, sha, criado_em, arquivos=arquivos)
    specs = sorted(set(arquivos)) + [":(glob)episodios*.py", ":(glob)episodio_*.py"]
    rc, out, err = _git(raiz, "status", "--porcelain", "--untracked-files=all", "--", *specs)
    if rc != 0:
        raise LegadoInvalido(f"git status falhou ({err or rc}) — sem provar a árvore limpa não se congela")
    if out:
        raise LegadoInvalido(f"árvore SUJA nas entradas da lista (git status): {out.splitlines()[:5]} — congele só o que "
                             "está commitado")
    rc, _out, err = _git(raiz, "diff", "--quiet", sha, "HEAD", "--", *specs)
    if rc == 1:
        raise LegadoInvalido(f"as entradas da lista (filas, registro, episódios) em --base {sha[:12]} não são as do HEAD "
                             "— use como --base o commit cujas filas e episódios são os desta árvore (o main do "
                             "momento, depois do rebase)")
    if rc != 0:
        raise LegadoInvalido(f"git diff falhou ({err or rc})")
    copias, _erros = carregar_copias(raiz)
    filas = {}
    for nome in FILAS:
        for it in ler_json_estrito(os.path.join(raiz, nome)):
            filas.setdefault(it["id"], []).append(it)
    novos = {"reels.json": sorted(set(obj["reels"]) - anterior.reels),
             "posts.json": sorted(set(obj["posts"]) - anterior.posts),
             "episódios novos": sorted(set(obj["episodios"]) - set(anterior.episodios))}
    reescritos, so_definicao = [], 0
    for i in sorted(set(obj["episodios"]) & set(anterior.episodios)):
        velho = anterior.episodios[i]
        if velho == obj["episodios"][i]:
            continue
        if velho == _hash_v1(copias[i][0]):
            so_definicao += 1                        # mesmo conteúdo: só a definição do hash mudou (layout fora)
        else:
            reescritos.append(i)
    novos["episódios legados REESCRITOS"] = reescritos
    lote_novo = sorted(set(obj["lote_legado_pre_gate"]) - anterior.lote_legado_pre_gate)
    if lote_novo:
        raise LegadoInvalido(f"o lote {LOTE_LEGADO_PRE_GATE} cresceria com {lote_novo} — ele é a ISENÇÃO de aprovação "
                             "clínica do legado e não cresce (nem recongelando)")
    entram = set().union(*novos.values())
    presas = sorted(i for i in entram if any(so_instagram(d) for d in copias.get(i, []) + filas.get(i, [])))
    aceitar = {a for a in aceitar if a}
    if aceitar & set(presas):
        raise LegadoInvalido(f"--aceitar com peça só-do-Instagram (ou em dúvida) {sorted(aceitar & set(presas))}: ela "
                             "não entra na lista legada — fica cobrada como peça nova, com o marcador dela")
    sobra = sorted(aceitar - entram)
    if sobra:
        raise LegadoInvalido(f"--aceitar com id que não entra na lista: {sobra} — a lista de aceite tem de ser a exata")
    sem_decisao = sorted(entram - set(presas) - aceitar)
    if sem_decisao:
        detalhe = "; ".join(f"{k}: {[i for i in v if i in sem_decisao]}" for k, v in novos.items()
                            if any(i in sem_decisao for i in v))
        raise LegadoInvalido(f"estes ids ENTRARIAM na lista legada sem decisão — {detalhe}. Confira cada peça (o TEXTO "
                             "não é regenerativa nem rosto gravado) e repita com --aceitar " + ",".join(sem_decisao))
    for i in presas:                                 # só-do-IG: fica de fora (o reescrito guarda o hash velho)
        if i in obj["reels"]:
            obj["reels"] = [x for x in obj["reels"] if x != i or x in anterior.reels]
        if i in obj["posts"]:
            obj["posts"] = [x for x in obj["posts"] if x != i or x in anterior.posts]
        if i in obj["episodios"]:
            if i in anterior.episodios:
                obj["episodios"][i] = anterior.episodios[i]
            else:
                del obj["episodios"][i]
    saem = sorted((anterior.reels - set(obj["reels"])) | (anterior.posts - set(obj["posts"]))
                  | (set(anterior.episodios) - set(obj["episodios"])))
    rel.append(f"base: {sha} | criado_em: {criado_em} | entradas commitadas e iguais às do HEAD ({len(set(arquivos))} "
               "arquivo(s))")
    rel.append(f"lista vigente: {anterior.contagens()}")
    for k, v in novos.items():
        rel.append(f"entram ({k}): {[i for i in v if i not in presas] or 'nenhum'}")
    rel.append(f"ficam FORA (só do Instagram ou em dúvida; seguem cobradas como peça nova): {presas or 'nenhuma'}")
    rel.append(f"saem (não estão mais nas filas/episódios): {saem or 'nenhum'}")
    if so_definicao:
        rel.append(f"episódios com o MESMO conteúdo cujo hash mudou só de definição (layout fora do hash): {so_definicao}")
    return obj, rel


def divergencias(raiz=None, legado=None):
    """--pre-merge: o que entrou depois do congelamento — id novo em reels.json/posts.json, episódio novo e episódio
    legado REESCRITO no lugar (correção de texto, como d9e1afd e ee7a7ab). -> (linhas, n_sem_marcador). Cada peça vem
    com os problemas de marcador que os portões cobrariam dela (o 1º publish depois do merge pararia a fila inteira)."""
    raiz = raiz or ROOT
    legado = carregar_legado() if legado is None else legado
    copias, erros = carregar_copias(raiz)
    linhas, n_ruins = [], 0
    for x in erros:
        linhas.append(f"  [ERRO] fonte de episódio não importou ({x})"); n_ruins += 1
    try:
        from episodios_entretenimento import EPISODIOS_ENTRETENIMENTO as entret
    except KeyboardInterrupt:
        raise
    except BaseException as e:                       # noqa: BLE001
        linhas.append(f"  [ERRO] episodios_entretenimento.py não importou ({type(e).__name__}: {e})"); n_ruins += 1
        entret = []
    por_id = {e.get("id"): e for e in entret if isinstance(e, dict)}
    for nome in FILAS:
        try:
            itens = ler_json_estrito(os.path.join(raiz, nome))
        except (OSError, ValueError) as e:
            linhas.append(f"  [ERRO] {nome} ilegível ({e})"); n_ruins += 1
            continue
        novos = []
        for it in itens if isinstance(itens, list) else []:
            iid = it.get("id") if isinstance(it, dict) else None
            if not isinstance(iid, str):
                linhas.append(f"  [ERRO] {nome}: item sem id legível ({str(it)[:60]})"); n_ruins += 1
                continue
            kw = (dict(origem=por_id.get(iid), amarrado=iid in por_id) if nome == "reels.json" else {})
            if not motivo_item_novo(it, legado, nome, **kw):
                continue
            eps = copias.get(iid, [])
            p = (problemas_item(it, legado, nome, episodios=eps, **kw)
                 + [f"episódio: {x}" for x in problemas_episodios_da_peca(it, legado, nome, episodios=eps, **kw)])
            novos.append((iid, p))
        linhas.append(f"ids NOVOS em {nome}: {len(novos)}")
        for iid, p in novos:
            n_ruins += bool(p)
            linhas.append(f"  {iid}: " + ("; ".join(p) if p else "marcado (os portões aceitam)"))
    for rotulo, cond in (("episódios NOVOS (id fora da lista)", lambda m: m is True),
                         ("episódios legados REESCRITOS no lugar", lambda m: isinstance(m, str))):
        achados = []
        for iid in sorted(copias, key=str):
            for e in copias[iid]:
                m = motivo_episodio_novo(e, legado)
                if m is not None and cond(m):
                    achados.append((iid, problemas_marcador(e, m)))
        linhas.append(f"{rotulo}: {len(achados)}")
        for iid, p in achados:
            n_ruins += bool(p)
            linhas.append(f"  {iid}: " + ("; ".join(p) if p else "marcado (os portões aceitam)"))
    return linhas, n_ruins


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


def _uso():
    print("\n".join(l.strip() for l in __doc__.strip().split("Uso:")[1].strip().splitlines()))
    return 2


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
    if argv == ["--pre-merge"]:
        try:
            leg = carregar_legado()
        except LegadoInvalido as e:
            print(f"REPROVADO: {e}")
            return 1
        linhas, n_ruins = divergencias(legado=leg)
        print(f"PRÉ-MERGE da trava só-Instagram — o que entrou depois do congelamento (legado: {leg.contagens()})")
        for x in linhas:
            print(x)
        if n_ruins:
            print(f"REPROVADO: {n_ruins} peça(s) sem o marcador que os portões cobram — o 1º publish depois do merge "
                  "pararia a fila INTEIRA. Ver docs/02_RUNBOOK.md §14: antes da aprovação, marcar; já aprovada e "
                  "renderizada (ou legado corrigido no lugar), conferir o texto e recongelar com --aceitar.")
            return 1
        print("OK: nada sem marcador (o que entrou já declara so_instagram, ou nada entrou).")
        return 0
    if argv and argv[0] == "--recongelar":
        opts, i = {}, 1
        while i < len(argv):
            if argv[i] in ("--base", "--criado-em", "--aceitar") and i + 1 < len(argv) and argv[i] not in opts:
                opts[argv[i]] = argv[i + 1]
                i += 2
            else:
                return _uso()
        if "--base" not in opts or not opts["--base"]:
            return _uso()
        try:
            obj, rel = recongelar(ROOT, opts["--base"], opts.get("--criado-em"),
                                  aceitar=[a.strip() for a in opts.get("--aceitar", "").split(",")],
                                  anterior=carregar_legado())
        except LegadoInvalido as e:
            print(f"NÃO RECONGELADO (nada foi escrito): {e}")
            return 1
        for x in rel:
            print(x)
        with open(ARQ_LEGADO, "w", encoding="utf-8", newline="\n") as f:
            f.write(texto_legado(obj))
        with open(ARQ_LEGADO, "rb") as f:
            sha = sha256_conteudo(f.read())
        print(f"{os.path.basename(ARQ_LEGADO)} reescrito: {len(obj['reels'])} reels, {len(obj['posts'])} posts, "
              f"{len(obj['episodios'])} episódios, lote {len(obj['lote_legado_pre_gate'])}.\n"
              f"Ponha em distribuicao.SHA256_LEGADO: {sha}\n"
              + ("(igual à constante atual: nada muda.)" if sha == SHA256_LEGADO else
                 "Até a constante mudar, TODOS os portões ficam vermelhos (de propósito)."))
        return 0
    return _uso()


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    # revisão 2 (09/12/2026): sys.exit(0) de um módulo importado (episodios*.py sem a guarda de __main__) no meio
    # do portão NÃO é aprovação — o exit 0 só sai do veredito; o resto vira REPROVADO (falha fechado)
    try:
        _rc = main()
    except SystemExit as _e:
        if _e.code in (0, None):
            print("REPROVADO: encerrado por sys.exit(0) de um módulo importado ANTES do veredito — sem veredito não há "
                  "aprovação (trava só-Instagram)")
            sys.exit(1)
        raise
    sys.exit(_rc)
