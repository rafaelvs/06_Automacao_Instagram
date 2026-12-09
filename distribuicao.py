# -*- coding: utf-8 -*-
"""
distribuicao.py — trava SÓ-INSTAGRAM (decisão do Dr. de 08/12/2026, p1796784743445: a frente REGENERATIVA e o ROSTO
GRAVADO entram SÓ no Instagram). Antes de qualquer peça dessas existir, o motor ganha travas que FALHAM FECHADO.

UMA regra, usada por todo mundo que decide se uma peça pode sair do Instagram ou entrar na fila:
  * `so_instagram` é BOOLEANO EXPLÍCITO no episódio NOVO e no item de reels.json/posts.json escrito para ele.
    Não declarar NÃO é poder sair do Instagram; valor que não é true/false reprova.
  * familia == "regenerativa" ou formato == "gravado"  =>  so_instagram TEM de ser true (vale até para id legado).
  * id NOVO = id fora de distribuicao_legado.json (ids de reels.json, posts.json e de todos os episodios*.py no commit
    da trava). Na fila, id novo sem `formato` reprova: o pulo de "lâmina antiga" do checar_entretenimento vale só
    para id legado.
  * O escritor da fila COPIA `familia` e `so_instagram` do episódio (marcador_do_episodio), nunca de valor padrão, e o
    portão confere: item novo com so_instagram/familia diferente do episódio reprova; episódio só-do-Instagram com
    item que não diz so_instagram: true reprova (a fila nunca afrouxa o episódio).

QUEM USA
  checar_entretenimento.py (portão do publish.yml e do ci-testes.yml): fila de reels, posts.json e todo episódio novo.
  checar_aprovacoes.py: o lote isento LEGADO-PRE-GATE está congelado aqui (id novo posto nele reprova).
  animado/anexar.py, anexar_lote_julho.py, publicar_narrativos.py, gerar_reels.py, reels_batch.py: escritores da fila.
  animado/variante_youtube.py e gate_youtube.py: consumidores que levam peça para FORA do Instagram.

LISTA LEGADA CONGELADA
  distribuicao_legado.json fica na raiz, ordenado, e o sha256 do conteúdo (EOL normalizado a \\n, como em
  checar_aprovacoes.sha256_arquivo) está fixado em SHA256_LEGADO, abaixo. Acrescentar id lá sem mudar esta constante
  REPROVA todos os portões: a lista não cresce sem mudar código (e mudar código é revisão, não acidente). Gerada uma
  vez, no commit da trava, a partir de reels.json, posts.json, checar_aprovacoes.carregar_fontes(".") e do lote
  LEGADO-PRE-GATE de aprovacoes.json (base_commit no próprio arquivo). Recongelar é decisão, não manutenção.

Uso:
  python distribuicao.py --conferir     # confere o sha256 e a forma da lista legada e imprime as contagens
"""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
ARQ_LEGADO = os.path.join(ROOT, "distribuicao_legado.json")
SHA256_LEGADO = "sha256:4fee30e884bcb9c5ca64a8291f841218130d3f07703caca0f57654f52df3502a"
CHAVES_LEGADO = ("reels", "posts", "episodios", "lote_legado_pre_gate")
LOTE_LEGADO_PRE_GATE = "LEGADO-PRE-GATE"
FAMILIAS_SO_INSTAGRAM = frozenset({"regenerativa"})
FORMATOS_SO_INSTAGRAM = frozenset({"gravado"})
DECISAO = "decisão do Dr. de 08/12/2026: regenerativa e rosto gravado só no Instagram"
_AUSENTE = object()


class LegadoInvalido(Exception):
    """distribuicao_legado.json ausente, ilegível, mal formado ou com sha256 diferente de SHA256_LEGADO."""


class Legado:
    """Ids congelados no commit da trava. `id in legado` = id de reels.json, posts.json ou de algum episodios*.py
    naquele commit (o lote LEGADO-PRE-GATE fica à parte: é congelamento de ISENÇÃO, não de fila)."""

    def __init__(self, reels=(), posts=(), episodios=(), lote_legado_pre_gate=()):
        self.reels = frozenset(reels)
        self.posts = frozenset(posts)
        self.episodios = frozenset(episodios)
        self.lote_legado_pre_gate = frozenset(lote_legado_pre_gate)
        self.todos = self.reels | self.posts | self.episodios

    def __contains__(self, iid):
        return iid in self.todos

    def __len__(self):
        return len(self.todos)


LEGADO_VAZIO = Legado()          # lista ilegível = nenhum id é legado = tudo é cobrado como novo (falha fechado)


def sha256_conteudo(dados):
    return "sha256:" + hashlib.sha256(dados.replace(b"\r\n", b"\n")).hexdigest()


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
    for k in CHAVES_LEGADO:
        v = obj.get(k)
        if (not isinstance(v, list) or not v or any(not isinstance(x, str) or not x for x in v)
                or v != sorted(set(v))):
            raise LegadoInvalido(f"{nome}: '{k}' tem de ser lista NÃO vazia, ORDENADA e sem repetição de ids")
    return Legado(**{k: obj[k] for k in CHAVES_LEGADO})


def legado_ou_sair(caminho=None):
    """Para escritores e consumidores de linha de comando: lista inválida = SystemExit (nada é escrito/renderizado)."""
    try:
        return carregar_legado(caminho)
    except LegadoInvalido as e:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {e}")


# ------------------------------------------------------------------ a regra
def exige_so_instagram(d):
    """familia regenerativa ou formato gravado: só Instagram, sem exceção."""
    return d.get("familia") in FAMILIAS_SO_INSTAGRAM or d.get("formato") in FORMATOS_SO_INSTAGRAM


def _por_que_exige(d):
    return " e ".join(x for x in (f"familia {d.get('familia')!r}" if d.get("familia") in FAMILIAS_SO_INSTAGRAM else "",
                                  f"formato {d.get('formato')!r}" if d.get("formato") in FORMATOS_SO_INSTAGRAM else "")
                      if x)


def so_instagram(d):
    """True se ESTE dict (episódio, item de fila, metadado, irmão de vídeo) prende a peça ao Instagram:
    so_instagram true, familia regenerativa, formato gravado — ou so_instagram com valor que não é booleano
    (dúvida prende: falha fechado)."""
    v = d.get("so_instagram", _AUSENTE)
    return exige_so_instagram(d) or v is True or (v is not _AUSENTE and not isinstance(v, bool))


def problemas_marcador(d, novo, exige_formato=False):
    """Problemas do marcador de distribuição de UM episódio ou item de fila ([] = ok).
    `novo`: o id está FORA da lista legada congelada. `exige_formato`: item de fila (id novo sem formato reprova)."""
    p = []
    v = d.get("so_instagram", _AUSENTE)
    if v is not _AUSENTE and not isinstance(v, bool):
        p.append(f"so_instagram tem de ser booleano true/false, veio {v!r}")
    if novo:
        if exige_formato and not d.get("formato"):
            p.append("id NOVO sem `formato` — o pulo de lâmina antiga vale só para id legado (distribuicao_legado.json)")
        if v is _AUSENTE:
            p.append("id NOVO sem `so_instagram` explícito (true/false) — não declarar não é poder sair do Instagram")
    if exige_so_instagram(d) and v is not True:
        p.append(f"{_por_que_exige(d)} exige so_instagram: true ({DECISAO})")
    return p


def problemas_item_vs_episodio(item, ep, novo):
    """O escritor copia familia e so_instagram do episódio: a fila não diverge dele nem o afrouxa."""
    if ep is None:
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


def problemas_item(item, ep, legado, exige_formato=True):
    """Tudo o que a regra cobra de UM item de reels.json/posts.json (com o episódio de mesmo id, se houver)."""
    novo = item.get("id") not in legado
    return problemas_marcador(item, novo, exige_formato=exige_formato) + problemas_item_vs_episodio(item, ep, novo)


def marcador_do_episodio(ep):
    """Campos que o ESCRITOR copia do episódio para o item da fila: familia e so_instagram, só os que o episódio
    tiver — nunca valor padrão (episódio legado sem o campo gera item sem o campo)."""
    return {k: ep[k] for k in ("familia", "so_instagram") if k in ep}


def exigir_item_da_fila(item, ep=None, legado=None, fila="reels.json", exige_formato=True):
    """Para os ESCRITORES: recusa (SystemExit) o item que o portão reprovaria pela regra de distribuição — antes de
    renderizar ou de mexer na fila (um item ruim na fila derrubaria o publish inteiro)."""
    legado = legado_ou_sair() if legado is None else legado
    probs = problemas_item(item, ep, legado, exige_formato=exige_formato)
    if probs:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {item.get('id')!r} não entra em {fila}: " + "; ".join(probs))


# ------------------------------------------------------------------ checagens de lote (portões)
def checar_episodios(fontes, legado):
    """Todo episódio (fontes = {id: dict}, de checar_aprovacoes.carregar_fontes): id NOVO declara so_instagram;
    regenerativa/gravado exige true; valor não booleano reprova."""
    p = []
    for iid in sorted(fontes):
        p += [f"{iid} (episódio): {x}" for x in problemas_marcador(fontes[iid], iid not in legado)]
    return p


def checar_posts(posts, fontes, legado):
    """posts.json: a MESMA regra dos reels (id novo sem formato ou sem so_instagram reprova; regenerativa/gravado
    exige true; coerência com o episódio de mesmo id, se existir)."""
    p = []
    for it in posts:
        iid = it.get("id")
        if not (isinstance(iid, str) and iid):
            p.append(f"posts.json: item sem 'id' legível ({str(it)[:60]})")
            continue
        p += [f"{iid} (posts.json): {x}" for x in problemas_item(it, fontes.get(iid), legado, exige_formato=True)]
    return p


# ------------------------------------------------------------------ consumidores fora do Instagram
def motivo_fora_do_instagram(iid, ep, legado, extras=()):
    """Por que a peça `iid` NÃO pode sair do Instagram (None = pode). `ep`: o episódio (None se não foi achado);
    `extras`: outros dicts da MESMA peça (metadado do YouTube, irmão _yt_, item de fila) — qualquer um preso prende."""
    for d in ([ep] if isinstance(ep, dict) else []) + [x for x in extras if isinstance(x, dict)]:
        if so_instagram(d):
            v = d.get("so_instagram", _AUSENTE)
            causa = _por_que_exige(d) or ("so_instagram: true" if v is True else f"so_instagram não booleano {v!r}")
            return f"é SÓ do Instagram ({causa}; {DECISAO})"
    if iid not in legado:
        if not isinstance(ep, dict):
            return "id NOVO sem episódio nas fontes — não dá para provar que ele pode sair do Instagram"
        if not isinstance(ep.get("so_instagram"), bool):
            return "id NOVO sem so_instagram explícito no episódio — não declarar não é poder sair do Instagram"
    return None


def recusar_fora_do_instagram(ep, destino, legado=None):
    """Para quem leva peça para FORA do Instagram (variante do YouTube): SystemExit se a peça não pode sair."""
    legado = legado_ou_sair() if legado is None else legado
    m = motivo_fora_do_instagram(ep.get("id"), ep, legado)
    if m:
        raise SystemExit(f"ABORTADO (trava só-Instagram): {ep.get('id')!r} {m} — nada foi gerado para o {destino}.")


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv != ["--conferir"]:
        print(__doc__.strip().splitlines()[-1].strip())
        return 2
    try:
        leg = carregar_legado()
    except LegadoInvalido as e:
        print(f"REPROVADO: {e}")
        return 1
    print(f"OK: {os.path.basename(ARQ_LEGADO)} confere com SHA256_LEGADO | legado: {len(leg.reels)} reels, "
          f"{len(leg.posts)} posts, {len(leg.episodios)} episódios ({len(leg)} ids na união) | lote "
          f"{LOTE_LEGADO_PRE_GATE} congelado: {len(leg.lote_legado_pre_gate)} ids")
    return 0


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
