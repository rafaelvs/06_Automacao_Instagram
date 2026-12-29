# -*- coding: utf-8 -*-
"""
test_distribuicao.py — autoteste da TRAVA SÓ-INSTAGRAM (09/12/2026; decisão do Dr. de 08/12/2026, p1796784743445:
o ROSTO GRAVADO entra SÓ no Instagram; a Regenerativa saiu da trava em 27/12/2026). Offline e sem skia/numpy: roda no runner leve do CI.

Trava que nunca reprovou não vale: cada uma tem controle POSITIVO (o defeito semeado TEM de reprovar, com a mensagem
DA trava — não "algum problema") e NEGATIVO (o certo TEM de passar).
  A. a regra (distribuicao.py): rosto gravado sem marcador reprova — com a grafia trocada também
     (normalizada, radical, lista fechada, chave torta); id novo sem so_instagram ou sem formato reprova; não booleano
     reprova; legado é POR LISTA (id de uma lista não vale em outra) e episódio legado é id E conteúdo (reescrito =
     novo); item amarrado ao episódio legado intacto entra; a fila não afrouxa o episódio; qualquer cópia presa prende.
  B. lista legada congelada: a real confere com SHA256_LEGADO; com UM id acrescentado reprova pelo hash — e os
     portões, os escritores, o render e a variante do YouTube caem junto; fora de ordem/sem lote/episódios sem hash/
     ausente reprova; CRLF passa; o gerador versionado (--recongelar) produz lista que carrega e recusa fonte ambígua.
  C. portão do publish (checar_entretenimento.conferir): fila REAL (pendentes e publicados) + posts passa; lâmina nova,
     rosto gravado sem true, post novo sem marcador, id cruzado entre listas, id repetido em posts.json ou nas duas
     filas, cópia ambígua e grafia trocada reprovam; o item NOVO de reels.json cobra o marcador do episódio NOVO de
     onde vem; o do episódio legado intacto ainda não anexado entra (amarrado), e reprova se o episódio foi
     reescrito; RASCUNHO fora da fila NÃO derruba o publish (o CI o cobra).
  D. checar_aprovacoes: id novo posto no lote congelado LEGADO-PRE-GATE reprova; id do lote que não estava em
     reels.json no congelamento (reel04–reel30) não é isentado (função e CLI do publish.yml); ratificação parcial passa.
  E. escritores: animado/anexar COPIA familia/so_instagram do episódio e recusa marcador ruim antes de tocar em disco;
     anexar_lote_julho, publicar_narrativos, gerar_reels e reels_batch recusam peça nova ANTES do render, sem mexer na
     fila (episódio legado reescrito também); os 3 escritores de posts.json gravam formato/so_instagram COPIADOS da
     especificação e recusam post novo sem eles antes do render.
  F. consumidores fora do IG: a variante do YouTube aborta logo depois de obter o episódio só-do-IG (cópia ambígua,
     item de fila marcado, fila ilegível também) e deixa passar o que pode sair; gate_youtube reprova peça só-do-IG
     em seo_*.json, irmão _yt_, séries (TODAS as cópias), item de fila e episódio legado reescrito (o CLI fica
     vermelho com e sem filtro de ids); gerar_reel_voz/gerar_reel_narrativo passam pela trava logo depois do get().
  G. revisão 2 (09/12/2026): a CHAVE ('família' NFC/NFD, 'Formato', espaço, homóglifo, não-texto, e a que começa como
     um marcador: 'formato_video', 'family', 'so_ig') reprova e prende
     no publish, no CI, na variante e no gate_youtube; chave de marcador REPETIDA (JSON e dict literal) reprova; o
     escritor recusa marcador torto (e a especificação inteira passa pela regra); sys.exit() no import vira erro nos
     CLIs (checar_entretenimento, distribuicao, gate_youtube, checar_cfm: exit 0 só sai do veredito); hash do
     episódio legado sem o layout posicional (cascata provada);
     --recongelar (lista quem entra, --aceitar, só-do-IG fica fora, rev-parse, árvore limpa, entradas = HEAD, data
     fixa, lote não cresce) e --pre-merge em repositórios sintéticos; caixa do id e nome do vídeo em reels/; item
     ilegível sem traceback; auto-teste do checar_aprovacoes com lote vazio; o `if` do ci-testes; escritor de lâmina
     não anexa peça nova.
  H. revisão 2b (09/12/2026): id fora de [a-z0-9_]+ reprova e não vira caminho (o caminho padrão do render é conferido
     resolvido); as fontes são importadas num processo FILHO (os._exit, sys.exit, KeyboardInterrupt, atexit, sys.exit
     trocado e thread num episodios*.py não zeram nenhum portão por CLI; a leitura é a MESMA do import antigo); o tema
     Regenerativa não prende e é cobrada pelo CFM; chave a até 2 edições de um marcador é dúvida; lista que mistura
     episódio e elemento fora do padrão é erro de fonte; episódio da lista congelada que some reprova o --conferir.
Os controles NEGATIVOS não dependem da fila do dia: comparam com o veredito dos dados reais (o que a adição sintética
trouxe A MAIS) ou usam fila sintética. O veredito dos dados reais é checagem à parte, rotulada "dados reais".
Teste de mutação: ver o rodapé dos commits (26dd7f3: 74 mutações; revisão 2: o commit que a fecha) e o runbook §14.
Uso: python test_distribuicao.py   (exit 0 = todas as travas provadas; 1 = trava morta ou portão reprovando o certo)
"""
import ast
import contextlib
import copy
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unicodedata
import traceback

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

import distribuicao as D  # noqa: E402

RESULTADOS = []
LOTE = D.LOTE_LEGADO_PRE_GATE


def checa(nome, ok, detalhe=""):
    RESULTADOS.append((nome, bool(ok)))
    print(f"[{'ok' if ok else 'FALHOU'}] {nome}" + ("" if ok else f"\n      -> {str(detalhe)[:400]}"))
    return ok


def tem(probs, chave):
    return any(chave in x for x in probs)


def sai(fn, *a, **k):
    """Texto do SystemExit levantado por fn (None se não levantou). A saída de fn (os prints dos escritores) é
    engolida: o que conta é o SystemExit e o estado da fila."""
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            fn(*a, **k)
    except SystemExit as e:
        return str(e.code)
    return None


def quieto(fn, *a, **k):
    with contextlib.redirect_stdout(io.StringIO()):
        return fn(*a, **k)


def carregar(rel):
    with io.open(os.path.join(ROOT, rel), encoding="utf-8-sig") as f:
        return json.load(f)


def ler_json(caminho):
    with io.open(caminho, encoding="utf-8-sig") as f:
        return json.load(f)


def escreve(pasta, nome, obj):
    p = os.path.join(pasta, nome)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(obj, ensure_ascii=False, indent=1) + "\n")
    return p


def sha_de(caminho):
    with open(caminho, "rb") as f:
        return D.sha256_conteudo(f.read())


def erro_legado(caminho, sha=None):
    try:
        D.carregar_legado(caminho, sha)
    except D.LegadoInvalido as e:
        return str(e)
    return None


def env_utf8():
    return dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1", FORCE_ID="")


def ultima(r):
    linhas = [x for x in ((r.stdout or "") + (r.stderr or "")).strip().splitlines() if x.strip()]
    return linhas[-1] if linhas else "(sem saída)"


def episodios_reais():
    from episodios_entretenimento import EPISODIOS_ENTRETENIMENTO as E
    return E


def cf_real():
    return next(e for e in episodios_reais() if e["formato"] == "como_funciona")


def legado_mais(leg, reels=(), posts=(), episodios=None):
    """A lista REAL mais ids sintéticos (cada um na lista que o teste escolhe): o controle não depende da fila do dia."""
    return D.Legado(reels=leg.reels | set(reels), posts=leg.posts | set(posts),
                    episodios=dict(leg.episodios, **(episodios or {})),
                    lote_legado_pre_gate=leg.lote_legado_pre_gate)


def ids_vivos():
    return {r["id"] for r in carregar("reels.json")} | {p["id"] for p in carregar("posts.json")}


# ------------------------------------------------------------------ A. a regra
def bloco_regra():
    print("\nA) a regra (distribuicao.py)")
    pm = D.problemas_marcador
    checa("positivo: item NOVO de rosto gravado sem marcador reprova",
          tem(pm({"id": "t", "formato": "gravado"}, True, True), "formato 'gravado' exige so_instagram: true"))
    checa("positivo: item NOVO de rosto gravado com so_instagram false reprova",
          tem(pm({"formato": "gravado", "so_instagram": False}, True, True), "formato 'gravado' exige so_instagram: true"))
    checa("negativo: item NOVO regenerativa com so_instagram false PASSA (decisão de 16/12/2026: todos os canais)",
          pm({"formato": "como_funciona", "familia": "regenerativa", "so_instagram": False}, True, True) == []
          and not D.so_instagram({"familia": "regenerativa", "formato": "como_funciona", "so_instagram": False}))
    checa("positivo: item NOVO regenerativa sem so_instagram explícito reprova (não declarar não é poder sair)",
          tem(pm({"formato": "como_funciona", "familia": "regenerativa"}, True, True), "sem `so_instagram` explícito"))
    checa("positivo: regenerativa com ROSTO GRAVADO e so_instagram false reprova (o rosto continua preso)",
          tem(pm({"formato": "gravado", "familia": "regenerativa", "so_instagram": False}, True, True),
              "formato 'gravado' exige so_instagram: true"))
    checa("positivo: item LEGADO virado rosto gravado sem marcador reprova (a exigência vale até para legado)",
          tem(pm({"formato": "gravado"}, False), "exige so_instagram: true"))
    checa("positivo: item NOVO sem so_instagram reprova",
          tem(pm({"formato": "como_funciona"}, True, True), "id NOVO sem `so_instagram` explícito"))
    checa("positivo: item NOVO sem formato reprova", tem(pm({"so_instagram": False}, True, True), "id NOVO sem `formato`"))
    checa("positivo: so_instagram 'true' (texto) não é booleano",
          tem(pm({"formato": "carrossel", "so_instagram": "true"}, True, True), "booleano"))
    checa("positivo: so_instagram 1 (inteiro) não é booleano",
          tem(pm({"formato": "carrossel", "so_instagram": 1}, True, True), "booleano"))
    checa("negativo: item LEGADO sem marcador (lâmina antiga) passa", pm({"id": "reel01", "caption": "x"}, False, True) == [])
    checa("negativo: item NOVO completo (formato + so_instagram false) passa",
          pm({"formato": "como_funciona", "so_instagram": False}, True, True) == [])
    checa("negativo: rosto gravado com so_instagram true passa", pm({"formato": "gravado", "so_instagram": True}, True, True) == [])
    checa("negativo: regenerativa com so_instagram true passa",
          pm({"formato": "como_funciona", "familia": "regenerativa", "so_instagram": True}, True, True) == [])

    # grafia (revisão 09/12/2026): a comparação é normalizada e pelo radical; familia/formato são LISTA FECHADA
    for fam in ("Regenerativa", "regenerativa ", "REGENERATIVA", "regenerativo", "Medicina regenerativa"):
        if fam in D.FAMILIAS:
            continue
        checa(f"positivo: familia {fam!r} (grafia fora da lista fechada) reprova e PRENDE",
              tem(pm({"formato": "carrossel", "familia": fam, "so_instagram": False}, True, True),
                  "fora da lista fechada") and D.so_instagram({"familia": fam, "so_instagram": False}))
    for fmt in ("Gravado", "rosto_gravado", "video_gravado", "Vídeo gravado", "rosto"):
        checa(f"positivo: formato {fmt!r} com so_instagram false reprova (normalizado, pelo radical)",
              tem(pm({"formato": fmt, "so_instagram": False}, True, True), "exige so_instagram: true"))
    checa("positivo: familia fora da LISTA FECHADA reprova mesmo com so_instagram true",
          tem(pm({"formato": "carrossel", "familia": "Regenerativa", "so_instagram": True}, True, True),
              "fora da lista fechada"))
    checa("positivo: formato fora da LISTA FECHADA reprova (post não aceita qualquer texto)",
          tem(pm({"formato": "carrosel", "so_instagram": False}, True, True), "fora da lista fechada"))
    checa("positivo: chave so_instagram escrita de outro jeito ('so_Instagram') reprova",
          tem(pm({"formato": "carrossel", "so_Instagram": True, "so_instagram": False}, True, True), "parece so_instagram"))
    checa("positivo: chave 'só_instagram' (com acento) reprova até em legado",
          tem(pm({"só_instagram": True}, False), "parece so_instagram"))
    checa("positivo: para quem leva peça para FORA do IG, valor fora da lista ou chave torta PRENDE (dúvida prende)",
          D.so_instagram({"familia": "regen"}) and D.so_instagram({"formato": "story_rosto"})
          and D.so_instagram({"so_Instagram": False}))
    checa("negativo: familia/formato da lista com so_instagram false não prendem",
          not D.so_instagram({"familia": "pediatria", "formato": "como_funciona", "so_instagram": False})
          and not D.so_instagram({"familia": "reconstrucao"}) and not D.so_instagram({}))
    checa("negativo: todo valor da LISTA FECHADA (FAMILIAS x FORMATOS) passa em valores_desconhecidos",
          not [x for f in D.FAMILIAS for fo in D.FORMATOS for x in D.valores_desconhecidos({"familia": f, "formato": fo})])
    checa("dados reais: todos os formatos e famílias da fila real estão na lista fechada",
          not [x for r in carregar("reels.json") + carregar("posts.json") for x in D.valores_desconhecidos(r)])

    # legado POR LISTA (revisão 09/12/2026: a união deixava id legado numa lista valer como legado em outra)
    h_e = D.hash_episodio({"id": "e_leg"})
    leg = D.Legado(reels={"r_leg"}, posts={"p_leg"}, episodios={"e_leg": h_e})
    mi = D.motivo_item_novo
    checa("positivo: posts.json com id que só é legado em REELS é NOVO", mi({"id": "r_leg"}, leg, "posts.json") is True)
    checa("positivo: posts.json com id que só é legado em EPISÓDIOS é NOVO", mi({"id": "e_leg"}, leg, "posts.json") is True)
    checa("positivo: reels.json com id que só é legado em POSTS é NOVO", mi({"id": "p_leg"}, leg, "reels.json") is True)
    checa("positivo: reels.json com id que só é legado em EPISÓDIOS (sem amarra) é NOVO",
          mi({"id": "e_leg"}, leg, "reels.json") is True)
    checa("negativo: cada lista vale para ela mesma",
          mi({"id": "r_leg"}, leg, "reels.json") is None and mi({"id": "p_leg"}, leg, "posts.json") is None)
    checa("negativo: item AMARRADO ao episódio legado INTACTO de mesmo id entra como legado (os cv_* aprovados)",
          mi({"id": "e_leg"}, leg, "reels.json", origem={"id": "e_leg"}, amarrado=True) is None)
    checa("positivo: a amarra vale só em reels.json e só para o MESMO id",
          mi({"id": "e_leg"}, leg, "posts.json", origem={"id": "e_leg"}, amarrado=True) is True
          and mi({"id": "outro"}, leg, "reels.json", origem={"id": "e_leg"}, amarrado=True) is True)
    try:
        "r_leg" in leg                             # noqa: B015 — tem de levantar
        sem_in = False
    except TypeError:
        sem_in = True
    checa("positivo: Legado não tem `in` — quem pergunta diz de que lista fala (a união era o furo)", sem_in)
    try:
        D.Legado(episodios={"e_leg"})
        so_id = False
    except TypeError:
        so_id = True
    checa("positivo: Legado.episodios só aceita {id: hash} (legado de episódio é id E conteúdo)", so_id)

    # episódio legado é id E conteúdo (revisão 09/12/2026: reescrito no lugar vira peça NOVA)
    rw = {"id": "e_leg", "scenes": ["Peça nova: texto reescrito no lugar, sem marcador."]}
    m = D.motivo_episodio_novo(rw, leg)
    checa("negativo: episódio legado INTACTO não é novo", D.motivo_episodio_novo({"id": "e_leg"}, leg) is None)
    checa("positivo: episódio legado REESCRITO no lugar é peça NOVA (hash diferente do congelado)",
          isinstance(m, str) and "REESCRITO" in m, m)
    checa("positivo: ... e passa a exigir so_instagram explícito",
          tem(pm(rw, m), "peça NOVA (episódio legado REESCRITO"), pm(rw, m))
    checa("positivo: item legado por id cujo conteúdo VEM do episódio reescrito é peça NOVA",
          "REESCRITO" in str(mi({"id": "r_leg"}, leg, "reels.json", origem=rw)))
    checa("positivo: item legado por id cujo conteúdo vem de especificação FORA da lista é NOVO",
          "FORA da lista" in str(mi({"id": "r_leg"}, leg, "reels.json", origem={"id": "spec_x"})))
    checa("positivo: item AMARRADO a episódio reescrito é NOVO",
          "REESCRITO" in str(mi({"id": "e_leg"}, leg, "reels.json", origem=rw, amarrado=True)))

    piv = D.problemas_item_vs_episodio
    checa("positivo: episódio só-do-IG e item que não diz so_instagram: true reprova (a fila não afrouxa)",
          tem(piv({"id": "t", "so_instagram": False}, {"so_instagram": True}, True), "não afrouxa"))
    checa("positivo: episódio de rosto gravado e item LEGADO sem marcador reprova",
          tem(piv({"id": "t"}, {"formato": "gravado"}, False), "não afrouxa"))
    checa("positivo: item novo com familia diferente da do episódio reprova",
          tem(piv({"familia": "pediatria", "so_instagram": False}, {"familia": "reconstrucao", "so_instagram": False}, True),
              "familia da fila"))
    ep = dict(copy.deepcopy(cf_real()), id="t_novo", so_instagram=False)
    checa("negativo: item novo com o marcador COPIADO do episódio passa",
          piv(dict(D.marcador_do_episodio(ep), id="t_novo"), ep, True) == [])
    checa("negativo: marcador_do_episodio/marcador_do_post não inventam valor",
          D.marcador_do_episodio({"id": "x", "caption": "y"}) == {} and D.marcador_do_post({}) == {}
          and D.marcador_do_post({"formato": "carrossel", "so_instagram": False, "outro": 1})
          == {"formato": "carrossel", "so_instagram": False})
    c2 = {"id": "e_leg", "familia": "regenerativa", "formato": "gravado", "so_instagram": True}
    checa("positivo: problemas_item olha TODA cópia de episódio de mesmo id (a 2ª, só-do-IG, prende o item legado)",
          tem(D.problemas_item({"id": "r_leg"}, leg, episodios=[{"id": "r_leg"}, dict(c2, id="r_leg")]), "não afrouxa"))

    mf = D.motivo_fora_do_instagram
    leg_v = D.Legado(reels={"velho"}, episodios={"velho": D.hash_episodio({"id": "velho"})})
    checa("positivo: consumidor fora do IG — id NOVO sem episódio não sai", "sem episódio" in (mf("novo", None, leg_v) or ""))
    checa("positivo: consumidor fora do IG — irmão/metadado com so_instagram true prende a peça",
          "SÓ do Instagram" in (mf("velho", {"id": "velho"}, leg_v, extras=[{"so_instagram": True}]) or ""))
    checa("positivo: consumidor fora do IG — so_instagram não booleano ('sim') prende a peça (dúvida prende)",
          "não booleano" in (mf("velho", {"id": "velho", "so_instagram": "sim"}, leg_v) or ""))
    checa("positivo: consumidor fora do IG — a 2ª cópia só-do-IG prende (a 1ª não esconde a 2ª)",
          "SÓ do Instagram" in (mf("e_leg", [{"id": "e_leg"}, c2], leg) or ""))
    checa("positivo: consumidor fora do IG — duas cópias diferentes sem marcador = fonte AMBÍGUA, não sai",
          "AMBÍGUA" in (mf("e_leg", [{"id": "e_leg"}, {"id": "e_leg", "x": 1}], leg) or ""))
    checa("positivo: consumidor fora do IG — item de fila com so_instagram true prende peça LEGADA",
          "SÓ do Instagram" in (mf("e_leg", {"id": "e_leg"}, leg, extras=[{"id": "e_leg", "so_instagram": True}]) or ""))
    checa("positivo: consumidor fora do IG — episódio legado REESCRITO sem marcador não sai",
          "REESCRITO" in (mf("e_leg", rw, leg) or ""))
    checa("positivo: (revisão 2b) o mesmo reescrito em formato gravado é preso ao Instagram",
          "SÓ do Instagram" in (mf("e_leg", dict(rw, formato="gravado"), leg) or ""))
    checa("positivo: consumidor fora do IG — id legado SÓ como reel/post não vale como episódio legado",
          "sem so_instagram explícito" in (mf("r_leg", {"id": "r_leg"}, leg) or ""))
    checa("negativo: consumidor fora do IG — legado intacto sai; cópias IGUAIS não são ambiguidade; novo com false sai",
          mf("velho", {"id": "velho"}, leg_v) is None and mf("velho", [{"id": "velho"}, {"id": "velho"}], leg_v) is None
          and mf("novo", {"id": "novo", "so_instagram": False}, leg_v) is None)


# ------------------------------------------------------------------ B. lista legada congelada
def bloco_legado():
    print("\nB) lista legada congelada (distribuicao_legado.json + distribuicao.SHA256_LEGADO)")
    m = erro_legado(None)
    if not checa("negativo: a lista REAL do repo confere com a constante do código", m is None, m):
        return None
    leg = D.carregar_legado()
    print(f"    legado congelado: {leg.contagens()}")
    tmp = tempfile.mkdtemp(prefix="test_distrib_legado_")
    salvo = D.ARQ_LEGADO
    try:
        obj = ler_json(D.ARQ_LEGADO)
        adult = escreve(tmp, "distribuicao_legado.json", dict(obj, reels=sorted(set(obj["reels"]) | {"t_id_contrabandeado"})))
        m = erro_legado(adult)
        checa("positivo: lista legada com UM id acrescentado reprova pelo hash", m and "ADULTERADO" in m, m)
        checa("negativo: o mesmo arquivo carrega se a CONSTANTE mudar — a trava é a constante no código",
              erro_legado(adult, sha_de(adult)) is None)
        um = sorted(obj["episodios"])[0]
        troca_hash = escreve(tmp, "troca_hash.json", dict(obj, episodios=dict(obj["episodios"], **{um: "sha256:" + "0" * 64})))
        m = erro_legado(troca_hash)
        checa("positivo: hash de UM episódio trocado na lista reprova pelo sha256 do arquivo", m and "ADULTERADO" in m, m)
        with open(D.ARQ_LEGADO, "rb") as f:
            bruto = f.read().replace(b"\r\n", b"\n")
        crlf = os.path.join(tmp, "crlf.json")
        with open(crlf, "wb") as f:
            f.write(bruto.replace(b"\n", b"\r\n"))
        checa("negativo: a lista real com CRLF (checkout Windows) confere", erro_legado(crlf) is None)
        desord = escreve(tmp, "desordenado.json", dict(obj, posts=list(reversed(obj["posts"]))))
        m = erro_legado(desord, sha_de(desord))
        checa("positivo: lista fora de ordem reprova (formato estável, ordenado)", m and "ORDENADA" in m, m)
        sem_lote = escreve(tmp, "sem_lote.json", {k: v for k, v in obj.items() if k != "lote_legado_pre_gate"})
        m = erro_legado(sem_lote, sha_de(sem_lote))
        checa("positivo: lista sem o lote LEGADO-PRE-GATE reprova", m and "lote_legado_pre_gate" in m, m)
        so_ids = escreve(tmp, "so_ids.json", dict(obj, episodios=sorted(obj["episodios"])))
        m = erro_legado(so_ids, sha_de(so_ids))
        checa("positivo: episódios só com ids (sem hash) reprovam — legado de episódio é id E conteúdo",
              m and "'episodios'" in m, m)
        mal = escreve(tmp, "hash_mal.json", dict(obj, episodios=dict(obj["episodios"], **{um: "abc"})))
        m = erro_legado(mal, sha_de(mal))
        checa("positivo: hash de episódio mal formado reprova", m and "'episodios'" in m, m)
        m = erro_legado(os.path.join(tmp, "nao_existe.json"))
        checa("positivo: lista ausente reprova", m and "ilegível" in m, m)

        # a lista ADULTERADA no lugar da real: todos os portões, escritores e consumidores caem junto
        D.ARQ_LEGADO = adult
        import checar_entretenimento as ce
        import checar_aprovacoes as ca
        import gate_youtube as gy
        pr = ce.conferir(verbose=False)
        checa("positivo: com a lista adulterada o portão do publish (checar_entretenimento) reprova", tem(pr, "ADULTERADO"),
              pr[:2])
        isentos, probs, _ = ca.ids_isentos(carregar("aprovacoes.json"), [LOTE])
        checa("positivo: com a lista adulterada o checar_aprovacoes não isenta nada do LEGADO-PRE-GATE e reprova",
              tem(probs, "ADULTERADO") and not isentos, probs[:2])
        probs, _n = gy.checar_distribuicao()
        checa("positivo: com a lista adulterada o gate_youtube reprova", tem(probs, "ADULTERADO"), probs[:2])
        m = sai(D.exigir_item_da_fila, {"id": "t", "formato": "como_funciona", "so_instagram": False})
        checa("positivo: com a lista adulterada o escritor da fila aborta", m and "ADULTERADO" in m, m)
        m = sai(D.recusar_fora_do_instagram, cf_real(), "YouTube")
        checa("positivo: com a lista adulterada a variante do YouTube aborta", m and "ADULTERADO" in m, m)
        m = sai(D.exigir_episodio_para_render, cf_real(), "teste")
        checa("positivo: com a lista adulterada o render de episódio (gerar_reel_voz/narrativo) aborta",
              m and "ADULTERADO" in m, m)
        probs, _r = D.conferir_tudo()
        checa("positivo: com a lista adulterada o `distribuicao.py --conferir` do CI reprova", tem(probs, "ADULTERADO"), probs[:2])
    finally:
        D.ARQ_LEGADO = salvo
        shutil.rmtree(tmp, ignore_errors=True)

    # o gerador VERSIONADO (--recongelar): roda num repo sintético, a lista que ele escreve carrega, e ele recusa
    # congelar o que não se lê sem dúvida (revisão 09/12/2026: o gerador ficava só no scratchpad)
    tmp = tempfile.mkdtemp(prefix="test_distrib_congelar_")
    mods = [f"episodios_t_congelar_{os.getpid()}_a", f"episodios_t_congelar_{os.getpid()}_b"]
    try:
        escreve(tmp, "reels.json", [{"id": "r2"}, {"id": "r1"}])
        escreve(tmp, "posts.json", [{"id": "p1"}])
        escreve(tmp, "aprovacoes.json", {"lotes": [{"lote": LOTE, "episodios": [{"id": "x9"}, {"id": "r1"}]}]})
        with open(os.path.join(tmp, mods[0] + ".py"), "w", encoding="utf-8") as f:
            f.write('EPS = [{"id": "e1", "scenes": ["a"]}, {"id": "e2"}]\n')
        obj = D.gerar_legado(tmp, "abc123", "2026-12-09")
        arq = os.path.join(tmp, "legado.json")
        with open(arq, "w", encoding="utf-8", newline="\n") as f:
            f.write(D.texto_legado(obj))
        try:
            lg = D.carregar_legado(arq, sha_de(arq))
            ok = (lg.reels == {"r1", "r2"} and lg.posts == {"p1"} and set(lg.episodios) == {"e1", "e2"}
                  and lg.episodios["e1"] == D.hash_episodio({"id": "e1", "scenes": ["a"]})
                  and lg.lote_legado_pre_gate == {"r1", "x9"} and obj["base_commit"] == "abc123")
        except D.LegadoInvalido as e:
            ok, lg = False, e
        checa("negativo: o gerador versionado (--recongelar) escreve lista ordenada que carrega (ids + hash + lote)", ok, lg)
        with open(os.path.join(tmp, mods[1] + ".py"), "w", encoding="utf-8") as f:
            f.write('EPS2 = [{"id": "e1", "scenes": ["b"]}]\n')
        try:
            D.gerar_legado(tmp, "abc123")
            m = None
        except D.LegadoInvalido as e:
            m = str(e)
        checa("positivo: o gerador recusa congelar fonte AMBÍGUA (id com duas cópias diferentes)", m and "ambíguas" in m, m)
        os.remove(os.path.join(tmp, mods[1] + ".py"))
        escreve(tmp, "posts.json", [{"id": "p1"}, {"id": "p1"}])
        try:
            D.gerar_legado(tmp, "abc123")
            m = None
        except D.LegadoInvalido as e:
            m = str(e)
        checa("positivo: o gerador recusa congelar fila com id repetido", m and "repetido" in m, m)
    finally:
        for n in mods:
            sys.modules.pop(n, None)
        shutil.rmtree(tmp, ignore_errors=True)
    return leg


# ------------------------------------------------------------------ C. portão do publish (fila real)
def bloco_portao():
    print("\nC) portão do publish.yml (checar_entretenimento.conferir) com a fila REAL")
    import checar_entretenimento as ce
    leg = D.carregar_legado()
    reels, posts = carregar("reels.json"), carregar("posts.json")
    publicados = {e["id"] if isinstance(e, dict) else e for e in carregar("state/published.json")["published"]}
    vivos = ids_vivos()
    pend_r = sum(1 for r in reels if r["id"] not in publicados)
    pend_p = sum(1 for p in posts if p["id"] not in publicados)
    # revisão 2 (A8): o veredito dos dados reais é UMA checagem rotulada "dados reais"; os controles negativos abaixo
    # comparam com ele (o que a adição sintética trouxe A MAIS), para um defeito da fila do dia não ser atribuído a eles
    base = ce.conferir(verbose=False)
    checa(f"dados reais: fila REAL passa — {len(reels)} reels ({pend_r} pendentes) + {len(posts)} posts ({pend_p} "
          "pendentes)", base == [], base[:3])

    def novos(pr):
        return [x for x in pr if x not in base]
    lam = {"id": "t_lamina_nova", "video": "reels/t.mp4", "caption": "x", "voz_ia": False}
    pr = ce.conferir(reels=reels + [lam], verbose=False)
    checa("positivo: lâmina NOVA (sem formato) na fila real reprova — o pulo de lâmina antiga é só do legado",
          tem(pr, "t_lamina_nova: id NOVO sem `formato`"), pr[:3])
    rosto = {"id": "t_rosto_gravado", "formato": "gravado", "so_instagram": False, "video": "reels/t.mp4",
             "caption": "x", "voz_ia": False}
    pr = ce.conferir(reels=reels + [rosto], verbose=False)
    checa("positivo: rosto gravado com so_instagram false na fila real reprova",
          tem(pr, "t_rosto_gravado: distribuição (fila): formato 'gravado' exige so_instagram: true"), pr[:3])

    # item LEGADO virado rosto gravado: uma lâmina pendente REAL, se houver; senão uma sintética (a fila do dia pode não
    # ter lâmina pendente — o controle não pode depender disso; revisão 09/12/2026)
    legado_pend = next((r for r in reels if r["id"] not in publicados and not r.get("formato")), None)
    if legado_pend is not None:
        pr = ce.conferir(reels=[dict(r, formato="gravado") if r is legado_pend else r for r in reels], verbose=False)
        alvo = legado_pend["id"]
        kw = {}
    else:
        alvo = "t_lamina_legada"
        kw = dict(legado=legado_mais(leg, reels={alvo}))
        pr = ce.conferir(reels=reels + [{"id": alvo, "caption": "x", "voz_ia": False, "formato": "gravado"}],
                         verbose=False, **kw)
    checa(f"positivo: item LEGADO ({alvo}) virado rosto gravado sem marcador reprova",
          tem(pr, f"{alvo}: distribuição (fila): formato 'gravado' exige"), pr[:3])

    post = {"id": "t_post_regen", "formato": "carrossel", "familia": "regenerativa", "images": ["images/t.jpg"],
            "caption": "x"}
    pr = ce.conferir(posts=posts + [post], verbose=False)
    checa("positivo: post NOVO regenerativa sem marcador reprova no MESMO portão do publish",
          tem(pr, "t_post_regen (posts.json): id NOVO sem `so_instagram`"), pr[:3])
    pr = ce.conferir(posts=posts + [dict(post, so_instagram=False)], verbose=False)
    checa("negativo: post NOVO regenerativa com so_instagram false passa (16/12/2026)", novos(pr) == [], novos(pr)[:3])
    pr = ce.conferir(posts=posts + [dict(post, so_instagram=True)], verbose=False)
    checa("negativo: post NOVO regenerativa com so_instagram true passa", novos(pr) == [], novos(pr)[:3])
    pr = ce.conferir(posts=posts + [dict(post, familia="Regenerativa ", so_instagram=False)], verbose=False)
    checa("positivo: post NOVO com familia 'Regenerativa ' (grafia trocada) e so_instagram false reprova",
          tem(pr, "t_post_regen (posts.json): familia 'Regenerativa ' fora da lista fechada"), pr[:3])

    # LEGADO POR LISTA com ids REAIS (os do achado: id que só existe como episódio, só como post)
    so_ep = sorted(set(leg.episodios) - leg.reels - leg.posts - vivos)
    so_post = sorted(leg.posts - set(leg.episodios) - leg.reels)
    if checa("há id legado SÓ como episódio e SÓ como post (os controles abaixo não são vazios)", so_ep and so_post):
        x = "andador" if "andador" in so_ep else so_ep[0]
        pr = ce.conferir(posts=posts + [{"id": x, "images": ["images/x.jpg"], "caption": "Peça nova"}], verbose=False)
        checa(f"positivo: post NOVO com id que só existia como EPISÓDIO legado ({x}) reprova",
              tem(pr, f"{x} (posts.json): id NOVO sem `so_instagram`") and tem(pr, f"{x} (posts.json): id NOVO sem `formato`"),
              pr[:3])
        pr = ce.conferir(reels=reels + [{"id": x, "caption": "Peça nova.", "voz_ia": False}], verbose=False)
        checa(f"positivo: lâmina NOVA com id que só existia como EPISÓDIO legado ({x}) reprova",
              tem(pr, f"{x}: id NOVO sem `formato`"), pr[:3])
        y = "c_on_cigarro" if "c_on_cigarro" in so_post else so_post[0]
        pr = ce.conferir(reels=reels + [{"id": y, "caption": "Peça nova.", "voz_ia": False}], verbose=False)
        checa(f"positivo: lâmina NOVA com id que só existia como POST legado ({y}) reprova",
              tem(pr, f"{y}: id NOVO sem `formato`"), pr[:3])
    if posts:
        p0 = posts[0]
        pr = ce.conferir(posts=posts + [{"id": p0["id"], "images": ["images/novo.jpg"], "caption": "Peça nova"}],
                         verbose=False)
        checa(f"positivo: id repetido em posts.json ({p0['id']}) reprova — o item novo se passaria pelo legado",
              tem(pr, f"{p0['id']} (posts.json): id repetido na fila (2x)"), pr[:3])
    pr = ce.conferir(posts=posts + [{"id": "t_dup_post", "formato": "carrossel", "so_instagram": False,
                                     "images": ["images/a.jpg"], "caption": "x"}] * 2, verbose=False)
    checa("positivo: id repetido em posts.json (sintético) reprova", tem(pr, "t_dup_post (posts.json): id repetido"), pr[:3])
    r0 = reels[0]["id"] if reels else "t_r0"
    pr = ce.conferir(posts=posts + [{"id": r0, "formato": "carrossel", "so_instagram": False, "images": ["images/a.jpg"],
                                     "caption": "x"}], verbose=False)
    checa(f"positivo: o mesmo id nas DUAS filas ({r0}) reprova", tem(pr, f"{r0}: id nas DUAS filas"), pr[:3])

    cf = cf_real()
    p = ce.checar_episodio(dict(copy.deepcopy(cf), id="t_ep_novo"))
    checa("positivo: episódio NOVO sem so_instagram reprova no checar_episodio (o render chama antes do 1º quadro)",
          tem(p, "distribuição (episódio): id NOVO sem `so_instagram`"), p)
    p = ce.checar_episodio(dict(copy.deepcopy(cf), id="t_ep_gravado", formato="gravado", so_instagram=False))
    checa("positivo: episódio de formato gravado com so_instagram false reprova (mesmo com o formato ainda desconhecido)",
          tem(p, "formato 'gravado' exige so_instagram: true"), p)
    p = ce.checar_episodio(dict(copy.deepcopy(cf), nota="reescrito no lugar"))
    checa("positivo: episódio LEGADO reescrito no lugar sem so_instagram reprova no checar_episodio (render)",
          tem(p, "peça NOVA (episódio legado REESCRITO"), p)
    p = ce.checar_episodio(dict(copy.deepcopy(cf), id="t_ep_novo", so_instagram=False))
    checa("negativo: episódio NOVO com so_instagram false passa no checar_episodio", p == [], p)
    p = ce.checar_episodio(cf)
    checa("negativo: episódio LEGADO real passa no checar_episodio", p == [], p)
    with open(os.path.join(ROOT, "animado", "render.py"), encoding="utf-8") as f:
        arv = ast.parse(f.read())
    portao = next((n for n in arv.body if isinstance(n, ast.FunctionDef) and n.name == "portao_cfm"), None)
    chama = [n for n in ast.walk(portao) if isinstance(n, ast.Call)
             and "checar_episodio" in (getattr(n.func, "id", ""), getattr(n.func, "attr", ""))] if portao else []
    checa("o render (animado/render.portao_cfm) passa pelo checar_episodio antes de desenhar", bool(chama))

    # RASCUNHO fora da fila NÃO derruba o publish (revisão 09/12/2026): o chat comita o episódio antes do render e da
    # aprovação. O marcador do rascunho é cobrado no CI (distribuicao.py --conferir), no render e na fila.
    copias, _err = D.carregar_copias()
    rasc = {"id": "t_rascunho_pos_op", "titulo": "rascunho", "scenes": [{"vo": "x"}]}
    f_rasc = dict(copias, t_rascunho_pos_op=[rasc])
    pr = ce.conferir(fontes=f_rasc, verbose=False)
    checa("negativo: RASCUNHO novo de OUTRA série (pos-op) sem so_instagram, FORA da fila, não derruba o publish",
          novos(pr) == [], novos(pr)[:3])
    pr = ce.conferir(fontes=f_rasc, posts=posts + [{"id": "t_rascunho_pos_op", "formato": "carrossel",
                                                     "so_instagram": False, "images": ["images/a.jpg"], "caption": "x"}],
                     verbose=False)
    checa("positivo: o mesmo rascunho referenciado por um post NOVO reprova no publish (o episódio da peça declara)",
          tem(pr, "t_rascunho_pos_op (posts.json, episódio): id NOVO sem `so_instagram`"), pr[:3])
    p = D.checar_episodios(f_rasc, leg)
    checa("positivo: o mesmo rascunho reprova no CI (distribuicao.py --conferir cobra TODAS as séries)",
          tem(p, "t_rascunho_pos_op (episódio): id NOVO sem `so_instagram`"), p[:3])
    rasc_e = dict(copy.deepcopy(cf), id="t_rascunho_entret")
    pr = ce.conferir(eps=list(episodios_reais()) + [rasc_e], verbose=False)
    checa("negativo: RASCUNHO novo em episodios_entretenimento (cópia válida, id novo, sem so_instagram), fora da fila, "
          "não derruba o publish", novos(pr) == [], novos(pr)[:3])
    p = D.checar_episodios(dict(copias, t_rascunho_entret=[rasc_e]), leg)
    checa("positivo: o mesmo rascunho do entretenimento reprova no CI e no render (checar_episodio acima)",
          tem(p, "t_rascunho_entret (episódio): id NOVO sem `so_instagram`"), p[:3])

    # reels.json no portão: o item NOVO de um episódio NOVO do entretenimento cobra o marcador do EPISÓDIO também; o
    # item do episódio LEGADO INTACTO ainda não anexado entra sem marcador (AMARRADO ao episódio de mesmo id)
    def dist_de(pr, iid):
        return [x for x in pr if x.startswith(f"{iid}: distribuição")]
    eps_r = list(episodios_reais())
    it_n = {"id": rasc_e["id"], "formato": rasc_e["formato"], **D.marcador_do_episodio(rasc_e), "so_instagram": False,
            "caption": "x", "voz_ia": False}
    pr = ce.conferir(eps=eps_r + [rasc_e], reels=reels + [it_n], verbose=False)
    checa("positivo: item NOVO de reels.json (marcador certo) cujo episódio NOVO do entretenimento não declara "
          "so_instagram reprova no publish (o episódio da peça declara)",
          tem(pr, "t_rascunho_entret: distribuição (episódio): id NOVO sem `so_instagram`"), dist_de(pr, rasc_e["id"]))
    pr = ce.conferir(eps=eps_r + [dict(rasc_e, so_instagram=False)], reels=reels + [it_n], verbose=False)
    checa("negativo: o mesmo item com so_instagram false no episódio e no item: a trava não acusa nada",
          dist_de(pr, rasc_e["id"]) == [], dist_de(pr, rasc_e["id"]))
    ids_r = {r["id"] for r in reels}
    ep_a = next((e for e in eps_r if e["id"] not in ids_r and e["id"] not in leg.reels
                 and D.motivo_episodio_novo(e, leg) is None), None)
    kw_a, eps_a = {}, eps_r
    if ep_a is None:                               # todos anexados: um episódio legado intacto sintético
        ep_a = dict(copy.deepcopy(cf), id="t_cv_aprovado_nao_anexado")
        kw_a, eps_a = dict(legado=legado_mais(leg, episodios={ep_a["id"]: D.hash_episodio(ep_a)})), eps_r + [ep_a]
    it_a = {"id": ep_a["id"], "formato": ep_a["formato"], **D.marcador_do_episodio(ep_a), "caption": "x", "voz_ia": False}
    pr = ce.conferir(eps=eps_a, reels=reels + [it_a], verbose=False, **kw_a)
    checa(f"negativo: item do episódio LEGADO INTACTO do entretenimento ainda não anexado ({ep_a['id']}) passa pela "
          "trava do portão sem marcador (amarrado ao episódio)", dist_de(pr, ep_a["id"]) == [], dist_de(pr, ep_a["id"]))
    ep_a_rw = dict(ep_a, nota="reescrito no lugar")
    pr = ce.conferir(eps=[ep_a_rw if e is ep_a else e for e in eps_a], reels=reels + [it_a], verbose=False, **kw_a)
    checa(f"positivo: o mesmo item com o episódio ({ep_a['id']}) REESCRITO no lugar reprova (o amarrado vira peça nova)",
          tem(pr, f"{ep_a['id']}: distribuição (fila): peça NOVA (episódio legado REESCRITO"), dist_de(pr, ep_a["id"]))
    pr = ce.conferir(fontes=dict(copias, t_amb=[{"id": "t_amb", "v": 1}, {"id": "t_amb", "v": 2}]), verbose=False)
    checa("positivo: id com duas cópias de conteúdo diferente (fonte AMBÍGUA) reprova no publish",
          tem(pr, "t_amb: distribuição: fonte AMBÍGUA"), pr[:3])

    # item LEGADO de OUTRA série (o episódio não está em episodios_entretenimento): a fila não afrouxa o episódio
    por_id = {e["id"] for e in episodios_reais()}
    alvo = next((r for r in reels if r["id"] in copias and r["id"] not in por_id), None)
    if alvo is not None:
        f2 = dict(copias, **{alvo["id"]: [dict(copias[alvo["id"]][0], so_instagram=True)]})
        pr = ce.conferir(fontes=f2, verbose=False)
        nome_alvo, kw = alvo["id"], {}
    else:
        nome_alvo = "t_outra_serie"
        ep_o = {"id": nome_alvo, "so_instagram": True}
        kw = dict(legado=legado_mais(leg, reels={nome_alvo}, episodios={nome_alvo: D.hash_episodio(ep_o)}))
        f2 = dict(copias, **{nome_alvo: [ep_o]})
        pr = ce.conferir(fontes=f2, reels=reels + [{"id": nome_alvo, "caption": "x", "voz_ia": False}], verbose=False,
                         **kw)
    checa(f"positivo: episódio de outra série ({nome_alvo}) só-do-IG e item LEGADO da fila sem true reprova",
          tem(pr, f"{nome_alvo}: distribuição (fila): o episódio é SÓ do Instagram"), pr[:3])
    pr = ce.conferir(fontes=copias, verbose=False)
    checa("negativo: as fontes reais injetadas (todas as cópias) dão o mesmo veredito que o disco",
          novos(pr) == [] and [x for x in base if x not in pr] == [], novos(pr)[:3])


# ------------------------------------------------------------------ D. checar_aprovacoes
def bloco_aprovacoes():
    print("\nD) checar_aprovacoes: lote isento LEGADO-PRE-GATE congelado")
    import checar_aprovacoes as ca
    reg = carregar("aprovacoes.json")
    leg = D.carregar_legado()
    congelados, na_fila = leg.lote_legado_pre_gate, leg.reels
    lote_real = next((l for l in reg.get("lotes", []) if l.get("lote") == LOTE), None)
    if lote_real is not None:
        isentos, probs, _ = ca.ids_isentos(reg, [LOTE])
        checa(f"negativo: o lote real só isenta ids congelados que estavam em reels.json ({len(isentos)} de "
              f"{len(congelados & na_fila)}; ratificação parcial não quebra), sem problema",
              not probs and isentos <= (congelados & na_fila), probs[:2])
    else:
        print(f"    (lote {LOTE} ausente de aprovacoes.json: os controles abaixo usam um lote sintético)")

    def com_lote(extra):
        r = copy.deepcopy(reg)
        lote = next((l for l in r.setdefault("lotes", []) if l.get("lote") == LOTE), None)
        if lote is None:
            lote = {"lote": LOTE, "status": "pendente_ratificacao", "episodios": []}
            r["lotes"].append(lote)
        lote["episodios"] += [{"id": i, "hash_roteiro": None} for i in extra]
        return r

    reg2 = com_lote(["t_contrabando_no_legado"])
    isentos, probs, _ = ca.ids_isentos(reg2, [LOTE])
    checa("positivo: id NOVO posto no lote LEGADO-PRE-GATE reprova e NÃO é isentado",
          tem(probs, "t_contrabando_no_legado") and "t_contrabando_no_legado" not in isentos, probs[:2])
    cmd = [sys.executable, "checar_aprovacoes.py", "--publicados", "state/published.json", "--fontes", ".",
           "--isentar-lote", LOTE]
    r = subprocess.run(cmd + ["--fila", "reels.json", "--aprovacoes", "aprovacoes.json"], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", env=env_utf8())
    checa("dados reais: o passo do publish.yml (checar_aprovacoes … --isentar-lote LEGADO-PRE-GATE) passa com a fila "
          "real", r.returncode == 0, ultima(r))
    tmp = tempfile.mkdtemp(prefix="test_distrib_aprov_")
    try:
        isentos_reais, _p, _a = ca.ids_isentos(reg, [LOTE])
        fila_iso = [it for it in carregar("reels.json") if it.get("id") in isentos_reais]
        if fila_iso:
            r = subprocess.run(cmd + ["--fila", escreve(tmp, "fila_isentos.json", fila_iso), "--aprovacoes",
                                      "aprovacoes.json"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                               env=env_utf8())
            checa(f"negativo: o mesmo passo com fila SINTÉTICA só de itens isentos pelo lote congelado ({len(fila_iso)}) "
                  "passa", r.returncode == 0, ultima(r))
        else:
            print(f"    (nenhum item da fila isento pelo lote {LOTE}: sem controle negativo sintético do --isentar-lote)")
        r = subprocess.run(cmd + ["--fila", "reels.json", "--aprovacoes", escreve(tmp, "aprovacoes.json", reg2)], cwd=ROOT,
                           capture_output=True, text=True, encoding="utf-8", env=env_utf8())
        checa("positivo: o mesmo passo, com id novo no lote congelado, sai VERMELHO (exit 1) e nomeia o id",
              r.returncode == 1 and "t_contrabando_no_legado" in (r.stdout or ""), ultima(r))
        # revisão 09/12/2026: o lote congelado tem ids que NÃO estavam em reels.json (reel04–reel30, fora desde 13/09).
        # Peça nova com um desses ids voltava isenta de aprovação clínica.
        publicados = {e["id"] if isinstance(e, dict) else e for e in carregar("state/published.json")["published"]}
        fora = sorted(i for i in congelados - na_fila if i not in publicados)
        if fora:
            volta = "reel05" if "reel05" in fora else fora[0]
            reg3 = com_lote([] if lote_real and any(e.get("id") == volta for e in lote_real.get("episodios", []))
                            else [volta])
            isentos, probs, avisos = ca.ids_isentos(reg3, [LOTE])
            checa(f"positivo: id do lote congelado FORA de reels.json no congelamento ({volta}) NÃO é isentado",
                  volta not in isentos and not tem(probs, volta) and tem(avisos, "NÃO estavam em reels.json"), avisos[:2])
            fila = carregar("reels.json") + [{"id": volta, "formato": "como_funciona", "so_instagram": False,
                                              "video": f"reels/{volta}.mp4", "caption": "Peça nova"}]
            r = subprocess.run(cmd + ["--fila", escreve(tmp, "fila.json", fila), "--aprovacoes",
                                      escreve(tmp, "aprovacoes3.json", reg3)], cwd=ROOT, capture_output=True, text=True,
                               encoding="utf-8", env=env_utf8())
            checa(f"positivo: o passo do publish.yml com '{volta}' de volta à fila sem aprovação sai VERMELHO",
                  r.returncode == 1 and volta in (r.stdout or ""), ultima(r))
        else:
            print("    (a lista congelada não tem id do lote fora de reels.json: o furo do reel04–reel30 não existe aqui; "
                  "o auto-teste T14 do checar_aprovacoes cobre a regra com id sintético)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------ E. escritores
def bloco_escritores():
    print("\nE) escritores da fila: copiam o marcador e recusam ANTES de render/escrita")
    import checar_entretenimento as ce
    import checar_dur
    from animado import anexar
    leg = D.carregar_legado()
    cf = cf_real()
    ids_fila = {r["id"] for r in carregar("reels.json")}
    tmp = tempfile.mkdtemp(prefix="test_distrib_anexar_")
    salvo = (anexar.ROOT, checar_dur.duracao_mp4)
    try:
        anexar.ROOT = tmp
        checar_dur.duracao_mp4 = lambda _caminho: 30.0
        os.makedirs(os.path.join(tmp, "reels"))

        def renderizado(ep):                       # mp4 + irmão, como o render-animado.yml deixaria
            open(os.path.join(tmp, "reels", f"_preview_{ep['id']}.mp4"), "wb").close()
            escreve(os.path.join(tmp, "reels"), f"_preview_{ep['id']}.json",
                    {"id": ep["id"], "hash_episodio": ce.hash_episodio(ep), "hash_motor": ce.hash_motor(ep)})

        ep_f = dict(copy.deepcopy(cf), id="t_anexar_false", so_instagram=False)
        ep_t = dict(copy.deepcopy(cf), id="t_anexar_true", so_instagram=True)
        renderizado(ep_f); renderizado(ep_t)
        it_f, it_t = anexar.entrada(ep_f), anexar.entrada(ep_t)
        checa("negativo: animado/anexar COPIA so_instagram false e a familia do episódio",
              it_f.get("so_instagram") is False and it_f.get("familia") == cf["familia"], it_f)
        checa("negativo: animado/anexar COPIA so_instagram true (nunca valor padrão)", it_t.get("so_instagram") is True, it_t)
        checa("negativo: o item que o anexar monta passa na regra do portão",
              D.problemas_item(it_f, leg, origem=ep_f, amarrado=True) == []
              and D.problemas_item(it_t, leg, origem=ep_t, amarrado=True) == [])
        ep_l = next((e for e in episodios_reais() if e["id"] not in ids_fila), None)
        if ep_l is not None:
            renderizado(ep_l)
            it_l = anexar.entrada(ep_l)
            checa(f"negativo: episódio LEGADO aprovado e ainda não anexado ({ep_l['id']}) entra sem so_instagram "
                  "inventado e com a familia dele (amarrado ao episódio intacto)",
                  "so_instagram" not in it_l and it_l.get("familia") == ep_l["familia"], it_l)
        ep_s = dict(copy.deepcopy(cf), id="t_legado_nao_anexado")
        leg_s = legado_mais(leg, episodios={ep_s["id"]: D.hash_episodio(ep_s)})
        renderizado(ep_s)
        it_s = anexar.entrada(ep_s, legado=leg_s)
        checa("negativo: (sintético) episódio legado intacto fora de reels.json entra pelo anexar sem marcador",
              "so_instagram" not in it_s, it_s)
        ep_rw = dict(ep_s, nota="reescrito no lugar")
        renderizado(ep_rw)
        m = sai(anexar.entrada, ep_rw, legado=leg_s)
        checa("positivo: animado/anexar recusa episódio legado REESCRITO sem so_instagram (vira peça nova)",
              m and "REESCRITO" in m, m)
        m = sai(anexar.entrada, dict(copy.deepcopy(cf), id="t_anexar_sem_marcador"))
        checa("positivo: animado/anexar recusa episódio NOVO sem so_instagram ANTES de olhar o mp4 (não pede 'renderize')",
              m and "so_instagram" in m and "renderize" not in m.lower(), m)
        m = sai(anexar.entrada, dict(copy.deepcopy(cf), id="t_anexar_rosto", formato="gravado", so_instagram=False))
        checa("positivo: animado/anexar recusa rosto gravado com so_instagram false", m and "exige so_instagram: true" in m, m)
    finally:
        anexar.ROOT, checar_dur.duracao_mp4 = salvo
        shutil.rmtree(tmp, ignore_errors=True)

    # o escritor confere o item contra TODAS as cópias de mesmo id (como o portão) e falha fechado sem as fontes
    s_copias = D.carregar_copias
    try:
        D.carregar_copias = lambda raiz=None: ({"t_x": [{"id": "t_x"}, {"id": "t_x", "so_instagram": True}]}, [])
        m = sai(D.exigir_item_da_fila, {"id": "t_x", "formato": "carrossel", "so_instagram": False}, fila="posts.json")
        checa("positivo: o escritor confere o item contra TODA cópia de episódio de mesmo id (a 2ª, só-do-IG, recusa)",
              m and "não afrouxa" in m, m)
        D.carregar_copias = lambda raiz=None: ({}, ["episodios_x.py: ImportError: teste"])
        m = sai(D.exigir_item_da_fila, {"id": "t_x", "formato": "carrossel", "so_instagram": False}, fila="posts.json")
        checa("positivo: fonte de episódio que não importa = o escritor não escreve", m and "não importou" in m, m)
        probs, _r = D.conferir_tudo()
        checa("positivo: fonte de episódio que não importa reprova o `distribuicao.py --conferir` do CI",
              tem(probs, "não importou"), probs[:2])
    finally:
        D.carregar_copias = s_copias

    # os 4 escritores de lâmina: fila TEMPORÁRIA, render trocado por um gravador (não pode ser chamado)
    import anexar_lote_julho as alj
    import publicar_narrativos as pn
    import gerar_reels as gr
    import reels_batch as rb
    tmp = tempfile.mkdtemp(prefix="test_distrib_escritores_")
    rj = os.path.join(tmp, "reels.json")
    shutil.copy(os.path.join(ROOT, "reels.json"), rj)
    fila0 = ler_json(rj)
    renders = []

    def grava_render(*a, **k):
        renders.append(a[1] if len(a) > 1 else a)
        return 1.0

    s_alj = (alj.RJ, alj.ROOT, alj.LOTE_JULHO, alj.dur_of, alj.music_for)
    s_pn = (pn.ROOT, pn.EPISODES, pn.render_ep)
    s_gr = (gr.ROOT, gr.REELS, gr.render_reel, gr.build_scenes, gr.REELS_DIR, gr.AUDIO_DIR)
    s_rb = (rb.ROOT, rb.REELS, rb.render_reel, rb.build_scenes, rb.REELS_DIR, rb.AUDIO_DIR)
    s_leg = D.legado_ou_sair
    try:
        alj.RJ, alj.ROOT = rj, tmp
        quieto(alj.main)
        checa("negativo: anexar_lote_julho com o lote real (tudo legado e já na fila) não recusa nem mexe na fila",
              ler_json(rj) == fila0)
        alj.LOTE_JULHO = [{"id": "t_lj_novo", "caption": "x", "serie": "s", "ep": 1, "so_instagram": False}]
        m = sai(alj.main)
        checa("positivo: anexar_lote_julho recusa lâmina NOVA (sem formato) sem mexer na fila",
              m and "sem `formato`" in m and ler_json(rj) == fila0, m)
        alj.LOTE_JULHO = [{"id": "t_lj_novo2", "caption": "x", "serie": "s", "ep": 1}]
        m = sai(alj.main)
        checa("positivo: anexar_lote_julho recusa id NOVO sem so_instagram", m and "sem `so_instagram`" in m, m)

        pn.ROOT = tmp
        pn.render_ep = lambda epi: (renders.append(epi["id"]), ("reels/t.mp4", 1.0, None))[1]
        pn.EPISODES = [e for e in s_pn[1] if "pnc_" + e["id"] in ids_fila]
        quieto(pn.main)
        checa(f"negativo: publicar_narrativos com {len(pn.EPISODES)} episódio(s) já na fila não renderiza nem acrescenta",
              not renders and ler_json(rj) == fila0, renders)
        pn.EPISODES = [{"id": "t_pnc_novo", "caption": "x", "scenes": [], "ep": 1, "so_instagram": False}]
        m = sai(pn.main)
        checa("positivo: publicar_narrativos recusa id NOVO ANTES do render (sem render perdido, fila intacta)",
              m and "pnc_t_pnc_novo" in m and not renders and ler_json(rj) == fila0, (m, renders))
        fora = sum(1 for e in s_pn[1] if "pnc_" + e["id"] not in ids_fila)
        pn.EPISODES = s_pn[1]
        m = sai(pn.main)
        checa(f"positivo: publicar_narrativos REAL ({fora} episódio(s) sem pnc_ na fila) recusa no 1º, antes de "
              "renderizar — antes da trava renderizava e anexava todos no fim da fila",
              (m is not None) == (fora > 0) and not renders and ler_json(rj) == fila0, (m, renders))

        for mod in (gr, rb):
            mod.ROOT, mod.REELS_DIR, mod.AUDIO_DIR = tmp, os.path.join(tmp, "reels_out"), os.path.join(tmp, "audio")
            mod.render_reel, mod.build_scenes = grava_render, (lambda spec: [])
        quieto(gr.run)
        checa("negativo: gerar_reels com os REELS reais (reel01–03, já na fila) não renderiza nem acrescenta",
              not renders and ler_json(rj) == fila0, renders)
        gr.REELS = [{"id": "t_gr_novo", "caption": "x", "so_instagram": False}]
        m = sai(gr.run)
        checa("positivo: gerar_reels recusa id NOVO ANTES do render", m and "t_gr_novo" in m and not renders
              and ler_json(rj) == fila0, (m, renders))
        m = sai(rb.run)
        checa("positivo: reels_batch com os reel04–reel30 REAIS (fora da fila desde 13/09) recusa ANTES do render — "
              "não ressuscita os mudos", m and "reel04" in m and not renders and ler_json(rj) == fila0, (m, renders))
        rb.REELS = [{"id": "t_rb_novo", "caption": "x", "so_instagram": True}]
        m = sai(rb.run)
        checa("positivo: reels_batch recusa id NOVO sem formato ANTES do render", m and "t_rb_novo" in m and not renders,
              (m, renders))

        # id LEGADO que saiu da fila e volta (o item tem de trazer o marcador COPIADO do episódio)
        def volta(escrever, iid, leg_inj=None):
            with open(rj, "w", encoding="utf-8") as fh:
                json.dump([r for r in fila0 if r["id"] != iid], fh, ensure_ascii=False)
            if leg_inj is not None:
                D.legado_ou_sair = lambda caminho=None: leg_inj
            try:
                m = sai(escrever)
            finally:
                D.legado_ou_sair = s_leg
            it = next((r for r in ler_json(rj) if r["id"] == iid), None)
            with open(rj, "w", encoding="utf-8") as fh:
                json.dump(fila0, fh, ensure_ascii=False)
            n_renders = len(renders)
            renders.clear()
            return m, it, n_renders

        def marca(it):
            return {k: it[k] for k in ("familia", "so_instagram") if k in (it or {})}

        lj = s_alj[2][0]
        os.makedirs(os.path.join(tmp, "reels"), exist_ok=True)
        open(os.path.join(tmp, "reels", "_preview_" + lj["id"] + ".mp4"), "wb").close()
        alj.dur_of, alj.music_for = (lambda _p: 1.0), (lambda _ep: None)
        alj.LOTE_JULHO = [lj]
        m, it, nr = volta(alj.main, lj["id"])
        checa(f"negativo: anexar_lote_julho — id LEGADO ({lj['id']}) que volta com o episódio intacto passa e o item "
              "traz o marcador do episódio (nada inventado)", m is None and it is not None
              and marca(it) == D.marcador_do_episodio(lj), (m, it))
        lj_m = dict(lj, so_instagram=True, familia="pediatria")
        alj.LOTE_JULHO = [lj_m]
        m, it, nr = volta(alj.main, lj["id"], legado_mais(leg, episodios={lj["id"]: D.hash_episodio(lj_m)}))
        checa("negativo: anexar_lote_julho — o item COPIA so_instagram true e a familia do episódio",
              m is None and marca(it) == {"so_instagram": True, "familia": "pediatria"}, (m, it))
        m, it, nr = volta(alj.main, lj["id"])
        checa("positivo: anexar_lote_julho recusa episódio legado REESCRITO (vira peça nova; lâmina sem formato)",
              m and "REESCRITO" in m and it is None, (m, it))

        e0 = next((e for e in s_pn[1] if "pnc_" + e["id"] in ids_fila), None)
        if checa("há narrativo Pé no Chão (pnc_) na fila (os controles abaixo não são vazios)", e0 is not None):
            pn.EPISODES = [e0]
            m, it, nr = volta(pn.main, "pnc_" + e0["id"])
            checa(f"negativo: publicar_narrativos — pnc_{e0['id']} volta com o episódio intacto e o item traz o marcador "
                  "do episódio", m is None and it is not None and marca(it) == D.marcador_do_episodio(e0), (m, it))
            e0_m = dict(e0, so_instagram=True, familia="pediatria")
            pn.EPISODES = [e0_m]
            m, it, nr = volta(pn.main, "pnc_" + e0["id"], legado_mais(leg, episodios={e0["id"]: D.hash_episodio(e0_m)}))
            checa("negativo: publicar_narrativos — o item COPIA so_instagram true e a familia do episódio",
                  m is None and marca(it) == {"so_instagram": True, "familia": "pediatria"}, (m, it))
            m, it, nr = volta(pn.main, "pnc_" + e0["id"])
            checa("positivo: publicar_narrativos recusa episódio legado REESCRITO antes do render",
                  m and "REESCRITO" in m and it is None and nr == 0, (m, it, nr))
        r0 = s_gr[1][0]
        for mod, nome in ((gr, "gerar_reels"), (rb, "reels_batch")):
            mod.REELS = [r0]
            m, it, nr = volta(mod.run, r0["id"])
            checa(f"positivo: {nome} — a especificação NÃO está congelada (não é episódio de episodios*.py): nem id "
                  f"legado ({r0['id']}) volta sem formato e so_instagram, e nada é renderizado",
                  m and "FORA da lista congelada" in m and it is None and nr == 0, (m, it, nr))
    finally:
        D.legado_ou_sair = s_leg
        alj.RJ, alj.ROOT, alj.LOTE_JULHO, alj.dur_of, alj.music_for = s_alj
        pn.ROOT, pn.EPISODES, pn.render_ep = s_pn
        gr.ROOT, gr.REELS, gr.render_reel, gr.build_scenes, gr.REELS_DIR, gr.AUDIO_DIR = s_gr
        rb.ROOT, rb.REELS, rb.render_reel, rb.build_scenes, rb.REELS_DIR, rb.AUDIO_DIR = s_rb
        shutil.rmtree(tmp, ignore_errors=True)
    for rel in ("animado/anexar.py", "anexar_lote_julho.py", "publicar_narrativos.py", "gerar_reels.py", "reels_batch.py"):
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            src = f.read()
        checa(f"{rel}: copia o marcador do episódio e passa pela regra antes de escrever",
              "marcador_do_episodio(" in src and "exigir_item_da_fila(" in src and "**marca" in src)

    # os 3 escritores de posts.json (revisão 09/12/2026): gravam formato/so_instagram COPIADOS da especificação (4º
    # elemento da tupla) e recusam post novo sem eles ANTES do render
    import gerar_conteudo as gc
    import posts_batch1 as pb1
    import posts_batch2 as pb2
    tmp = tempfile.mkdtemp(prefix="test_distrib_posts_")
    pj = os.path.join(tmp, "posts.json")
    shutil.copy(os.path.join(ROOT, "posts.json"), pj)
    shutil.copy(os.path.join(ROOT, "stories.json"), os.path.join(tmp, "stories.json"))
    posts0 = ler_json(pj)
    slides = []
    s_gc = (gc.ROOT, gc.POSTS, gc.STORIES, gc.pslide, gc.story)
    s_b = [(m_, m_.ROOT, m_.POSTS, m_.pslide) for m_ in (pb1, pb2)]
    try:
        gc.ROOT, gc.STORIES, gc.story = tmp, [], (lambda *a, **k: None)
        gc.pslide = lambda s, fn: slides.append(fn)
        for m_ in (pb1, pb2):
            m_.ROOT, m_.pslide = tmp, (lambda s, fn: slides.append(fn))
        for mod, nome in ((gc, "gerar_conteudo"), (pb1, "posts_batch1"), (pb2, "posts_batch2")):
            run = mod.run
            quieto(run)
            checa(f"negativo: {nome} com os POSTS reais (todos já em posts.json) não renderiza nem acrescenta",
                  not slides and ler_json(pj) == posts0, slides[:3])
            mod.POSTS = [("t_post_" + nome, [{"variant": "dark"}], "Peça nova")]
            m = sai(run)
            checa(f"positivo: {nome} recusa post NOVO sem formato/so_instagram ANTES do render, sem mexer em posts.json",
                  m and "sem `formato`" in m and "sem `so_instagram`" in m and not slides and ler_json(pj) == posts0, m)
            mod.POSTS = [("t_post_" + nome, [{"variant": "dark"}], "Peça nova",
                          {"formato": "gravado", "familia": "regenerativa", "so_instagram": False})]
            m = sai(run)
            checa(f"positivo: {nome} recusa post NOVO de rosto gravado com so_instagram false",
                  m and "exige so_instagram: true" in m and not slides, m)
            # revisão 2 (A2): a chave torta na especificação é recusada — e, mesmo que o marcador voltasse a lavá-la, a
            # especificação INTEIRA passa pela regra (origem=spec)
            mod.POSTS = [("t_post_" + nome, [{"variant": "dark"}], "Peça nova",
                          {"formato": "carrossel", "família": "regenerativa", "so_instagram": False})]
            m = sai(run)
            checa(f"positivo: {nome} recusa especificação com 'família' (chave torta) ANTES do render, sem mexer em "
                  "posts.json", m and "parece familia" in m and not slides and ler_json(pj) == posts0, m)
            s_mp = D.marcador_do_post
            try:
                D.marcador_do_post = lambda spec: {k: spec[k] for k in ("formato", "familia", "so_instagram")
                                                   if k in (spec or {})}
                m = sai(run)
            finally:
                D.marcador_do_post = s_mp
            checa(f"positivo: {nome} — mesmo com o marcador lavando a chave (a cópia antiga), a especificação INTEIRA "
                  "passa pela regra e o post é recusado", m and "parece familia" in m and not slides
                  and ler_json(pj) == posts0, m)
            mod.POSTS = [("t_post_" + nome, [{"variant": "dark"}], "Peça nova", {"formato": "carrossel", "so_instagram": False})]
            m = sai(run)
            novo = next((p for p in ler_json(pj) if p["id"] == "t_post_" + nome), {})
            checa(f"negativo: {nome} — post NOVO com o marcador na especificação passa e o item o COPIA",
                  m is None and novo.get("formato") == "carrossel" and novo.get("so_instagram") is False
                  and len(slides) == 1, (m, novo))
            shutil.copy(os.path.join(ROOT, "posts.json"), pj)
            slides.clear()
    finally:
        gc.ROOT, gc.POSTS, gc.STORIES, gc.pslide, gc.story = s_gc
        for m_, r_, p_, ps_ in s_b:
            m_.ROOT, m_.POSTS, m_.pslide = r_, p_, ps_
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------ F. consumidores fora do Instagram
DRIVER_VARIANTE = r'''
import json, sys, types
sys.path.insert(0, sys.argv[1])
for m in ("skia", "numpy"):          # o runner leve não tem skia/numpy: a trava tem de rodar antes de qualquer uso deles
    sys.modules[m] = types.ModuleType(m)
import animado
R = types.ModuleType("animado.render")   # dublê do render: `from animado import render as R` no main() pega este
sys.modules["animado.render"] = R
animado.render = R
import animado.variante_youtube as V
ep = json.loads(sys.argv[2])
class Passou(Exception):
    pass
def _portao(_ep):
    raise Passou()
R.episodio = lambda _id: ep
R.portao_cfm = _portao               # 1º passo DEPOIS da trava: chegar aqui = a trava deixou passar
sys.argv = ["variante_youtube", ep["id"], "--previa"]
try:
    V.main()
except Passou:
    print("PASSOU_DA_TRAVA"); sys.exit(0)
except SystemExit as e:
    print("SYSTEMEXIT:", e.code); sys.exit(3)
print("SEM_DESFECHO"); sys.exit(4)
'''


DRIVER_GATE_YT = r'''
import sys
sys.path.insert(0, sys.argv[1])
import checar_cfm, _lint_seo
import gate_youtube as gy
modo = sys.argv[2]
# [1/3] e [2/3] neutros (dublês com a assinatura real): o que se testa é o [3/3], sem depender da fila do dia
checar_cfm.auditar_seo_youtube = lambda caminho=None: ([], [])
_lint_seo.lint_entry = lambda eid, e: (100, [], False)
_so_ig = ["t_semeado [seo_t.json]: é SÓ do Instagram (semeado pelo teste)"] if modo == "semeado" else []
gy.checar_distribuicao = lambda raiz=None, fontes=None, legado=None, ids_series=None, filas=None: (list(_so_ig), 1)
sys.argv = ["gate_youtube.py"] + sys.argv[3:]
gy.main()
'''


def roda_variante(ep):
    r = subprocess.run([sys.executable, "-c", DRIVER_VARIANTE, ROOT, json.dumps(ep, ensure_ascii=False)], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", env=env_utf8())
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def proximo_apos(corpo, alvo):
    """O comando logo depois da atribuição `alvo` no corpo de uma função (texto), ou ''."""
    i = next((k for k, n in enumerate(corpo) if isinstance(n, ast.Assign) and ast.unparse(n) == alvo), None)
    return ast.unparse(corpo[i + 1]) if i is not None and i + 1 < len(corpo) else ""


def funcao(rel, nome):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        arv = ast.parse(f.read())
    return next((n for n in arv.body if isinstance(n, ast.FunctionDef) and n.name == nome), None)


def bloco_consumidores():
    print("\nF) consumidores que levam peça para FORA do Instagram")
    leg = D.carregar_legado()
    cf = cf_real()
    so_post = sorted(leg.posts - set(leg.episodios) - leg.reels)
    y = "c_on_cigarro" if "c_on_cigarro" in so_post else (so_post[0] if so_post else "t_so_post")
    casos = [
        ("positivo: variante do YouTube aborta episódio com so_instagram true",
         dict(copy.deepcopy(cf), id="t_yt_true", so_instagram=True), 3, "so_instagram: true"),
        ("positivo: variante do YouTube aborta formato 'gravado' (rosto)",
         dict(copy.deepcopy(cf), id="t_yt_rosto", formato="gravado", so_instagram=False), 3, "formato 'gravado'"),
        ("positivo: variante do YouTube aborta familia 'Regenerativa' (grafia trocada)",
         dict(copy.deepcopy(cf), id="t_yt_regen2", familia="Regenerativa", so_instagram=False), 3, "SÓ do Instagram"),
        ("positivo: variante do YouTube aborta id NOVO sem so_instagram explícito",
         dict(copy.deepcopy(cf), id="t_yt_sem"), 3, "sem so_instagram explícito"),
        (f"positivo: variante do YouTube aborta episódio NOVO com id que só era legado como POST ({y})",
         dict(copy.deepcopy(cf), id=y), 3, "sem so_instagram explícito"),
        ("positivo: variante do YouTube aborta episódio NOVO com id de outro episódio legado ('andador'): cópia AMBÍGUA",
         dict(copy.deepcopy(cf), id="andador"), 3, "AMBÍGUA"),
        ("positivo: variante do YouTube aborta episódio LEGADO reescrito no lugar (sem marcador)",
         dict(copy.deepcopy(cf), nota="reescrito"), 3, "AMBÍGUA"),
        ("positivo: variante do YouTube aborta episódio LEGADO marcado so_instagram true",
         dict(copy.deepcopy(cf), so_instagram=True), 3, "so_instagram: true"),
        ("negativo: variante do YouTube deixa passar id NOVO com so_instagram false",
         dict(copy.deepcopy(cf), id="t_yt_ok", so_instagram=False), 0, "PASSOU_DA_TRAVA"),
        ("negativo: variante do YouTube deixa passar o episódio LEGADO real", copy.deepcopy(cf), 0, "PASSOU_DA_TRAVA"),
    ]
    for nome, ep, rc_esperado, chave in casos:
        rc, out = roda_variante(ep)
        checa(nome, rc == rc_esperado and chave in out, (rc, out.strip()[-300:]))
    main = funcao("animado/variante_youtube.py", "main")
    prox = proximo_apos(main.body, "ep = R.episodio(a.id)") if main else ""
    checa("variante do YouTube: a trava é o comando LOGO DEPOIS de obter o episódio",
          prox.startswith("D.recusar_fora_do_instagram(ep"), prox)
    checa("variante do YouTube: o irmão reels/_yt_<id>.json grava so_instagram",
          main is not None and any(
              isinstance(n, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == "so_instagram" for k in n.keys)
              and any(isinstance(k, ast.Constant) and k.value == "plataforma" for k in n.keys) for n in ast.walk(main)))

    # a variante lê o item da fila de mesmo id, todas as cópias e falha fechado se não consegue ler (in-process)
    s_filas, s_copias = D.itens_das_filas, D.carregar_copias
    try:
        D.itens_das_filas = lambda raiz=None: {cf["id"]: [{"id": cf["id"], "so_instagram": True}]}
        m = sai(D.recusar_fora_do_instagram, cf, "YouTube")
        checa("positivo: item de reels.json/posts.json com so_instagram true prende a peça LEGADA na variante (o jeito "
              "de marcar sem mexer no episódio, que tem hash)", m and "SÓ do Instagram" in m, m)

        def ilegivel(raiz=None):
            raise D.FilaIlegivel("reels.json ilegível (teste)")
        D.itens_das_filas = ilegivel
        m = sai(D.recusar_fora_do_instagram, cf, "YouTube")
        checa("positivo: fila ilegível = a variante não gera (sem a marca, dúvida prende)", m and "ilegível" in m, m)
        D.itens_das_filas = s_filas
        D.carregar_copias = lambda raiz=None: ({}, ["episodios_x.py: ImportError: teste"])
        m = sai(D.recusar_fora_do_instagram, cf, "YouTube")
        checa("positivo: fonte de episódio que não importa = a variante não gera (as outras cópias não foram vistas)",
              m and "não importou" in m, m)
    finally:
        D.itens_das_filas, D.carregar_copias = s_filas, s_copias
    checa("negativo: a variante deixa sair o episódio LEGADO real com a fila e as fontes reais",
          sai(D.recusar_fora_do_instagram, cf, "YouTube") is None)

    import gate_youtube as gy
    base_yt, n = gy.checar_distribuicao()
    checa(f"dados reais: gate_youtube — as {n} peças reais do caminho YouTube (séries + seo_*.json + _yt_ + filas) "
          "passam", base_yt == [] and n > 0, base_yt[:3])
    tmp = tempfile.mkdtemp(prefix="test_distrib_yt_")
    try:
        os.makedirs(os.path.join(tmp, "reels"))
        escreve(tmp, "seo_t.json", {"t_seo_regen": {"title": "x", "formato": "gravado"},
                                    "t_seo_ok": {"title": "y"}, "t_seo_sem_ep": {"title": "z"}})
        escreve(os.path.join(tmp, "reels"), "_yt_t_yt_rosto.json", {"id": "t_yt_rosto", "so_instagram": True})
        fontes = {"t_seo_regen": {"id": "t_seo_regen", "so_instagram": False},
                  "t_seo_ok": {"id": "t_seo_ok", "so_instagram": False},
                  "t_yt_rosto": {"id": "t_yt_rosto", "so_instagram": False},
                  "t_serie_regen": {"id": "t_serie_regen", "familia": "regenerativa", "so_instagram": True},
                  "t_serie_sem": {"id": "t_serie_sem"}}
        series = {"t_serie_regen": [("episodios_pos_op.py", fontes["t_serie_regen"])],
                  "t_serie_sem": [("episodios_alongamento.py", fontes["t_serie_sem"])]}
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes=fontes, legado=leg, ids_series=series, filas={})
        checa("positivo: gate_youtube reprova metadado seo_*.json de peça gravada", tem(probs, "t_seo_regen [seo_t.json]"), probs)
        checa("positivo: gate_youtube reprova irmão reels/_yt_ com so_instagram true", tem(probs, "t_yt_rosto [reels/"), probs)
        checa("positivo: gate_youtube reprova episódio só-do-IG numa série do YouTube",
              tem(probs, "t_serie_regen [episodios_pos_op.py]"), probs)
        checa("positivo: gate_youtube reprova id NOVO de série sem so_instagram explícito",
              tem(probs, "t_serie_sem [episodios_alongamento.py]: id NOVO sem so_instagram"), probs)
        checa("positivo: gate_youtube reprova id de seo_*.json sem episódio", tem(probs, "t_seo_sem_ep [seo_t.json]: sem episódio"), probs)
        checa("negativo: gate_youtube deixa passar id NOVO com so_instagram false", not tem(probs, "t_seo_ok"), probs)
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes=fontes, legado=leg, ids_series={}, filas={})
        probs2, _n = gy.checar_distribuicao(raiz=tmp, fontes=fontes, legado=leg, ids_series=series, filas={})
        checa("o filtro de séries não esconde seo_*.json nem _yt_ (as 3 fontes são lidas)",
              tem(probs, "t_seo_regen") and tem(probs, "t_yt_rosto") and tem(probs2, "t_serie_regen"))
        # revisão 09/12/2026: TODAS as cópias, item da fila, episódio reescrito, grafia, fila ilegível
        c1 = {"id": "t_dup", "so_instagram": False}
        c2 = {"id": "t_dup", "familia": "regenerativa", "formato": "gravado", "so_instagram": True}
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes={"t_dup": c1}, legado=leg, filas={},
                                           ids_series={"t_dup": [("episodios_alongamento.py", c1),
                                                                 ("episodios_pos_op.py", c2)]})
        checa("positivo: gate_youtube — id repetido entre séries: a 2ª cópia só-do-IG prende (a 1ª não esconde a 2ª)",
              tem(probs, "t_dup [episodios_alongamento.py, episodios_pos_op.py]: é SÓ do Instagram"), probs)
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes={"t_amb": [{"id": "t_amb", "v": 1}, {"id": "t_amb", "v": 2}]},
                                           legado=leg, ids_series={}, filas={})
        checa("positivo: gate_youtube — id com cópias de conteúdo diferente em episodios*.py bloqueia (fonte AMBÍGUA)",
              tem(probs, "DISTRIBUIÇÃO: t_amb: fonte de episódio: fonte AMBÍGUA"), probs)
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes=fontes, legado=leg, ids_series=series,
                                           filas={"t_seo_ok": [{"id": "t_seo_ok", "so_instagram": True}]})
        checa("positivo: gate_youtube — item de reels.json/posts.json com so_instagram true prende a peça",
              tem(probs, "t_seo_ok [seo_t.json]: é SÓ do Instagram"), probs)
        import episodios_pos_op as PO
        po0 = PO.POS_OP[0]
        rw = dict(copy.deepcopy(po0), scenes=[{"vo": "Peça nova: texto reescrito no lugar, sem marcador."}])
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes={po0["id"]: [rw]}, legado=leg, filas={},
                                           ids_series={po0["id"]: [("episodios_pos_op.py", rw)]})
        checa(f"positivo: gate_youtube — episódio LEGADO de série ({po0['id']}) reescrito no lugar sem marcador reprova",
              tem(probs, f"{po0['id']} [episodios_pos_op.py]: peça NOVA (episódio legado REESCRITO"), probs)
        for k, v in (("familia", "Regenerativa"), ("formato", "video_gravado"), ("formato", "gravado")):
            e = {"id": "t_k", k: v, "so_instagram": False}
            probs, _n = gy.checar_distribuicao(raiz=tmp, fontes={"t_k": e}, legado=leg, filas={},
                                               ids_series={"t_k": [("episodios_pos_op.py", e)]})
            checa(f"positivo: gate_youtube — {k} {v!r} com so_instagram false reprova (grafia trocada)",
                  tem(probs, "t_k [episodios_pos_op.py]: é SÓ do Instagram"), probs)
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes=fontes, legado=leg, ids_series={})
        checa("positivo: gate_youtube — reels.json/posts.json ilegível bloqueia (a marca da fila não pôde ser lida)",
              tem(probs, "DISTRIBUIÇÃO: reels.json ilegível"), probs[:2])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # os casos do achado, com os dados REAIS em memória: o POS_OP real ganha uma cópia DENTRO do processo FILHO que
    # importa as fontes (revisão 2b: o import não roda mais neste processo) e volta ao que era
    import episodios_pos_op as PO
    import episodios_alongamento as AL
    import checar_entretenimento as ce
    outro = next((e["id"] for e in AL.ALONGAMENTO if e["id"] == "discrepancia_membro"), AL.ALONGAMENTO[0]["id"])
    with no_filho("import episodios_pos_op as _po\n_po.POS_OP.append(dict(_po.POS_OP[0], id=%r, familia='regenerativa', "
                  "formato='gravado', so_instagram=True))" % outro):
        probs, _n = gy.checar_distribuicao()
        checa(f"positivo: (real) cópia só-do-IG no POS_OP com o id de um episódio do ALONGAMENTO ({outro}) reprova no "
              "gate_youtube", tem(probs, f"{outro} [") and tem(probs, "SÓ do Instagram"), probs[:3])
        pr = ce.conferir(verbose=False)
        checa("positivo: (real) a mesma cópia ambígua reprova no portão do publish", tem(pr, f"{outro}: distribuição: fonte AMBÍGUA"),
              pr[:3])
        p, _r = D.conferir_tudo()
        checa("positivo: (real) e no `distribuicao.py --conferir` do CI", tem(p, f"{outro}: (episódio): fonte AMBÍGUA"), p[:3])
    with no_filho("import episodios_pos_op as _po\n_po.POS_OP.append(dict(_po.POS_OP[1], so_instagram=True))"):
        probs, _n = gy.checar_distribuicao()
        checa(f"positivo: (real) id repetido DENTRO do POS_OP ({PO.POS_OP[1]['id']}) com a 2ª cópia só-do-IG reprova",
              tem(probs, f"{PO.POS_OP[1]['id']} [") and tem(probs, "SÓ do Instagram"), probs[:3])
    with no_filho("import episodios_pos_op as _po\n_po.POS_OP.append(dict({k: v for k, v in _po.POS_OP[0].items() "
                  "if k != 'so_instagram'}, id=%r))" % y):
        probs, _n = gy.checar_distribuicao()
        checa(f"positivo: (real) episódio NOVO no POS_OP com id que só era legado como post ({y}) e sem so_instagram reprova",
              tem(probs, f"{y} [episodios_pos_op.py]: id NOVO sem so_instagram"), probs[:3])
        p, _r = D.conferir_tudo()
        checa(f"positivo: (real) e no CI ({y} sem so_instagram)", tem(p, f"{y} (episódio): id NOVO sem `so_instagram`"), p[:3])
    probs, _n = gy.checar_distribuicao()
    checa("negativo: POS_OP restaurado, gate_youtube volta ao veredito de antes (a mudança no filho não vaza)",
          probs == base_yt, probs[:3])

    r = subprocess.run([sys.executable, "gate_youtube.py"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                       env=env_utf8())
    checa("dados reais: gate_youtube.py (CLI) com os dados reais sai verde", r.returncode == 0 and "PASS" in r.stdout,
          ultima(r))
    um_id = sorted(carregar("seo_episodios.json"))[0]
    r = subprocess.run([sys.executable, "-c", DRIVER_GATE_YT, ROOT, "limpo"], cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", env=env_utf8())
    checa("negativo: gate_youtube.py (CLI) com [1/3], [2/3] e [3/3] limpos (dublês) sai verde — independe da fila do dia",
          r.returncode == 0 and ">>> PASS" in r.stdout, ultima(r))
    for filtro in ([], [um_id]):
        r = subprocess.run([sys.executable, "-c", DRIVER_GATE_YT, ROOT, "semeado"] + filtro, cwd=ROOT, capture_output=True,
                           text=True, encoding="utf-8", env=env_utf8())
        checa(f"positivo: gate_youtube.py (CLI{' com filtro ' + um_id if filtro else ''}) com peça só-do-IG semeada sai "
              "VERMELHO — o passo [3/3] entra nos bloqueios e independe do filtro",
              r.returncode == 1 and "[SO-IG] t_semeado" in r.stdout and ">>> FAIL" in r.stdout, ultima(r))

    # série do YouTube que não importa ou não tem episódio: a trava não fica cega em silêncio
    _pecas, probs = gy.ids_das_series(("t_modulo_que_nao_existe",))
    checa("positivo: série do YouTube que não importa vira problema no gate_youtube", tem(probs, "não importou"), probs)
    _pecas, probs = D.series_youtube(("json",))
    checa("positivo: série do YouTube sem nenhum episódio vira problema", tem(probs, "sem nenhum episódio"), probs)

    # render de episódio das séries Pé no Chão/YouTube (gerar_reel_voz, gerar_reel_narrativo): revisão 09/12/2026
    po0 = PO.POS_OP[0]
    s_series = D.SERIES_YOUTUBE
    try:
        D.SERIES_YOUTUBE = ("t_modulo_que_nao_existe",)
        m = sai(D.exigir_episodio_para_render, po0, "teste")
        checa("positivo: render com série do YouTube que não importa não renderiza às cegas", m and "às cegas" in m, m)
    finally:
        D.SERIES_YOUTUBE = s_series
    checa("negativo: render de episódio LEGADO real de série do YouTube passa",
          sai(D.exigir_episodio_para_render, po0, "teste") is None)
    m = sai(D.exigir_episodio_para_render, dict(po0, so_instagram=True), "teste")
    checa("positivo: render de série do YouTube recusa episódio só-do-IG (vira Short do YouTube)",
          m and "SÓ do Instagram" in m, m)
    m = sai(D.exigir_episodio_para_render, dict(po0, scenes=[{"vo": "Peça nova."}]), "teste")
    checa("positivo: render de série do YouTube recusa episódio legado REESCRITO sem marcador", m and "AMBÍGUA" in m, m)
    from episodios_pe_no_chao import EPISODES as PNC
    yt, _p = D.series_youtube()
    e_pnc = next((e for e in PNC if e["id"] not in yt), None)
    if checa("há episódio Pé no Chão fora das séries do YouTube (controles abaixo não são vazios)", e_pnc is not None):
        checa(f"negativo: render de episódio LEGADO Pé no Chão ({e_pnc['id']}) passa",
              sai(D.exigir_episodio_para_render, e_pnc, "teste") is None)
        m = sai(D.exigir_episodio_para_render, dict(copy.deepcopy(e_pnc), id="t_render_novo"), "teste")
        checa("positivo: render recusa episódio NOVO sem so_instagram", m and "sem `so_instagram`" in m, m)
        m = sai(D.exigir_episodio_para_render, dict(copy.deepcopy(e_pnc), id="t_render_rosto", formato="gravado",
                                                    so_instagram=False), "teste")
        checa("positivo: render recusa rosto gravado com so_instagram false", m and "exige so_instagram: true" in m, m)
    for rel in ("gerar_reel_voz.py", "gerar_reel_narrativo.py"):
        fn = funcao(rel, "main")
        prox = proximo_apos(fn.body, "epi = get(ep_id)") if fn else ""
        checa(f"{rel}: a trava é o comando LOGO DEPOIS de obter o episódio (antes da 1ª voz/quadro)",
              prox.startswith("D.exigir_episodio_para_render(epi"), prox)


# ------------------------------------------------------------------ G. revisão 2 (09/12/2026)
DRIVER_SYSEXIT = r'''
import importlib, os, runpy, sys
raiz, alvo, script = sys.argv[1], sys.argv[2], sys.argv[3]
sys.path.insert(0, raiz)
if alvo.startswith("import:"):
    # o episodios*.py `alvo` chama sys.exit(0) ao ser importado (script sem a guarda de __main__)
    _nome, _real = alvo[len("import:"):], importlib.import_module
    def _import_module(name, package=None):
        if name == _nome:
            raise SystemExit(0)
        return _real(name, package)
    importlib.import_module = _import_module
elif alvo.startswith("funcao:"):
    # sys.exit(0) no MEIO do portão, fora das guardas de import: só a guarda do __main__ segura (o dublê levanta na
    # 1ª chamada, qualquer que seja a assinatura; se a função não for chamada, o run sai 0 e o controle FALHA)
    _mod, _fn = alvo[len("funcao:"):].rsplit(".", 1)
    _m = importlib.import_module(_mod)
    def _sai(*_a, **_k):
        raise SystemExit(0)
    setattr(_m, _fn, _sai)
os.chdir(raiz)
sys.argv = [script] + sys.argv[4:]
runpy.run_path(os.path.join(raiz, script), run_name="__main__")
'''


DRIVER_AUTOTESTE_LOTE_VAZIO = r'''
import os, runpy, sys
raiz = sys.argv[1]
sys.path.insert(0, raiz)
import distribuicao as D
_real = D.carregar_legado
def _sem_lote_na_fila(caminho=None, sha_esperado=None):
    leg = _real(caminho, sha_esperado)            # a lista REAL, sem os ids do lote que estavam na fila
    return D.Legado(reels=leg.reels, posts=leg.posts, episodios=leg.episodios,
                    lote_legado_pre_gate=leg.lote_legado_pre_gate - leg.reels)
D.carregar_legado = _sem_lote_na_fila
os.chdir(raiz)
sys.argv = ["checar_aprovacoes.py", "--auto-teste"]
runpy.run_path(os.path.join(raiz, "checar_aprovacoes.py"), run_name="__main__")
'''


def roda_cli(script, alvo="nenhum", *args):
    r = subprocess.run([sys.executable, "-c", DRIVER_SYSEXIT, ROOT, alvo, script, *args], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", env=env_utf8())
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def modulo_tmp(pasta, nome, texto):
    """Escreve `pasta/nome.py` e tira `nome` do cache de imports (o teste reescreve o mesmo módulo)."""
    with open(os.path.join(pasta, nome + ".py"), "w", encoding="utf-8", newline="\n") as f:
        f.write(texto)
    sys.modules.pop(nome, None)
    import importlib
    importlib.invalidate_caches()


def git_tmp(pasta, *args):
    r = subprocess.run(["git", "-c", "user.email=teste@local", "-c", "user.name=teste", *args], cwd=pasta,
                       capture_output=True, text=True, encoding="utf-8")
    return r.stdout.strip()


def erro_de(fn, *a, **k):
    try:
        fn(*a, **k)
    except (D.LegadoInvalido, D.FilaIlegivel, ValueError) as e:
        return str(e)
    return None


def passo_do_yml(texto, run):
    """O bloco de um passo do workflow (do '- name:' ao próximo) que roda `run`."""
    import re
    blocos = re.split(r"\n(?=\s*- name:)", texto.replace("\r\n", "\n"))
    return next((b for b in blocos if f"run: {run}" in b), "")


def roda_mesmo_se_falhar(bloco):
    import re
    return re.search(r"^\s*if:\s*\$\{\{\s*!cancelled\(\)\s*\}\}\s*$", bloco, re.M) is not None


def bloco_revisao2():
    print("\nG) revisão 2 (09/12/2026): chave torta e repetida, sys.exit no import, hash sem layout, --recongelar, "
          "--pre-merge, caixa e nome do vídeo, item ilegível, yml")
    import types
    import unicodedata
    import checar_entretenimento as ce
    import checar_aprovacoes as ca
    import gate_youtube as gy
    leg = D.carregar_legado()
    reels, posts = carregar("reels.json"), carregar("posts.json")
    base = ce.conferir(verbose=False)

    def novos(pr):                                 # o que a adição sintética trouxe além do veredito dos dados reais
        return [x for x in pr if x not in base]

    # G1. a CHAVE (A1): 'família' NFC/NFD, 'Formato', espaço, homóglifo e não-texto desligavam a trava com exit 0; a
    # chave que COMEÇA como um marcador ('formato_video', 'family', 'so_ig') também é dúvida
    nfc, nfd = unicodedata.normalize("NFC", "família"), unicodedata.normalize("NFD", "família")
    tortas = (("'família' (acento composto, NFC)", nfc, "regenerativa", "parece familia"),
              ("'família' (acento decomposto, NFD)", nfd, "regenerativa", "parece familia"),
              ("'Formato'", "Formato", "gravado", "parece formato"),
              ("'familia ' (espaço no fim)", "familia ", "regenerativa", "parece familia"),
              ("'fоrmato' (о cirílico)", "fоrmato", "gravado", "homóglifo"),
              ("'so_instagrаm' (а cirílico)", "so_instagrаm", True, "homóglifo"),
              ("'so_Instagram'", "so_Instagram", True, "parece so_instagram"),
              ("'formato_video' (começa como formato)", "formato_video", "rosto_gravado", "começa como um marcador"),
              ("'family' (começa como familia)", "family", "regenerativa", "começa como um marcador"),
              ("'so_ig' (começa como so_instagram)", "so_ig", True, "começa como um marcador"),
              ("'so_instagram_ok' (começa como so_instagram)", "so_instagram_ok", True, "começa como um marcador"))
    for rot, k, v, msg in tortas + (("1 (chave que não é texto)", 1, "x", "não é texto"),):
        p = D.problemas_chaves({k: v})
        checa(f"positivo: chave {rot} é DÚVIDA — acusada e PRENDE ao Instagram",
              tem(p, msg) and D.so_instagram({k: v, "so_instagram": False}), p)
    comuns = {"id": "x", "familia": "pediatria", "formato": "carrossel", "so_instagram": False, "caption": "c",
              "layout": "l", "scenes": [], "motif_family": "m", "hash_motor_ig": "h", "_teste": 1, "title_alt": "t"}
    checa("negativo: as chaves canônicas e as comuns do repo não são acusadas nem prendem",
          D.problemas_chaves(comuns) == [] and not D.so_instagram(comuns), D.problemas_chaves(comuns))
    meio = {"motif_family": "m", "info_formato": "x", "tem_familia": "x", "nao_so_instagram": "x"}
    checa("negativo: chave que só CONTÉM o nome de um marcador no meio ('motif_family', 'info_formato') não é acusada",
          D.problemas_chaves(meio) == [], D.problemas_chaves(meio))
    reais = [x for d in reels + posts if isinstance(d, dict) for x in D.problemas_chaves(d)]
    checa("dados reais: nenhuma chave de reels.json/posts.json é acusada", reais == [], reais[:3])

    # ponta a ponta no portão do publish, com peça LEGADA sintética (sem marcador, nada é exigido dela — antes a chave
    # torta passava calada) e com peça NOVA
    kw_l = dict(legado=legado_mais(leg, posts={"t_post_legado"}, reels={"t_reel_legado"}))
    p_leg = {"id": "t_post_legado", "images": ["images/t.jpg"], "caption": "x"}
    r_leg = {"id": "t_reel_legado", "caption": "x", "voz_ia": False}
    pr = ce.conferir(posts=posts + [p_leg], reels=reels + [r_leg], verbose=False, **kw_l)
    checa("negativo: post e lâmina LEGADOS (sintéticos) sem marcador passam no portão do publish (nada além da base)",
          not [x for x in novos(pr) if "t_post_legado" in x or "t_reel_legado: distribuição" in x], novos(pr)[:3])
    for rot, k, v, msg in tortas:
        pr = ce.conferir(posts=posts + [dict(p_leg, **{k: v})], reels=reels + [dict(r_leg, **{k: v})], verbose=False,
                         **kw_l)
        checa(f"positivo: portão do publish — post e lâmina LEGADOS com a chave {rot} reprovam",
              tem(pr, f"t_post_legado (posts.json): chave") and tem(pr, msg)
              and tem(pr, "t_reel_legado: distribuição (fila): chave"), novos(pr)[:3])
    p_novo = {"id": "t_post_chave", "formato": "carrossel", "familia": "pediatria", "so_instagram": False,
              "images": ["images/t.jpg"], "caption": "x"}
    pr = ce.conferir(posts=posts + [p_novo], verbose=False)
    checa("negativo: post NOVO com as chaves canônicas passa no portão do publish", novos(pr) == [], novos(pr)[:3])
    pr = ce.conferir(posts=posts + [dict({k: v for k, v in p_novo.items() if k != "familia"}, **{nfd: "regenerativa"})],
                     verbose=False)
    checa("positivo: post NOVO com 'família' (NFD) regenerativa e so_instagram false reprova (antes: exit 0)",
          tem(pr, "t_post_chave (posts.json): chave") and tem(pr, "parece familia"), novos(pr)[:3])
    # CI (--conferir) e consumidores fora do IG
    p = D.checar_episodios({"t_ep_torta": [{"id": "t_ep_torta", "so_instagrаm": True, "so_instagram": False}],
                            "t_ep_limpo": [{"id": "t_ep_limpo", "so_instagram": False}]}, leg)
    checa("positivo: CI (--conferir) — episódio com 'so_instagrаm' (а cirílico) reprova",
          tem(p, "t_ep_torta (episódio): chave") and tem(p, "homóglifo"), p)
    checa("negativo: CI — episódio NOVO com a chave canônica passa", not tem(p, "t_ep_limpo"), p)
    m = D.motivo_fora_do_instagram("t_v", [{"id": "t_v", "so_instagram": False}], leg,
                                   extras=[{"id": "t_v", nfd: "regenerativa"}])
    checa("positivo: variante do YouTube — item de fila com 'família' (NFD) PRENDE a peça", m and "SÓ do Instagram" in m, m)
    m = D.motivo_fora_do_instagram("t_v", [{"id": "t_v", "so_instagram": False}], leg,
                                   extras=[{"id": "t_v", "familia": "pediatria"}])
    checa("negativo: variante do YouTube — a mesma peça com 'familia' canônica sai", m is None, m)
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2_yt_")
    try:
        escreve(tmp, "seo_t.json", {"t_seo_torta": {"title": "x", "fоrmato": "gravado"},
                                    "t_seo_limpa": {"title": "y", "formato": "conversa"}})
        fontes = {"t_seo_torta": {"id": "t_seo_torta", "so_instagram": False},
                  "t_seo_limpa": {"id": "t_seo_limpa", "so_instagram": False}}
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes=fontes, legado=leg, ids_series={}, filas={})
        checa("positivo: gate_youtube — seo_*.json com 'fоrmato' (о cirílico) PRENDE a peça",
              tem(probs, "t_seo_torta [seo_t.json]: é SÓ do Instagram"), probs)
        checa("negativo: gate_youtube — a peça com 'formato' canônico sai", not tem(probs, "t_seo_limpa"), probs)
        with open(os.path.join(tmp, "seo_t.json"), "w", encoding="utf-8") as f:
            f.write('{"t_seo_dup": {"title": "x", "so_instagram": true, "so_instagram": false}}\n')
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes={"t_seo_dup": {"id": "t_seo_dup", "so_instagram": False}},
                                           legado=leg, ids_series={}, filas={})
        checa("positivo: gate_youtube — seo_*.json com so_instagram REPETIDO (true, depois false) é ilegível e bloqueia",
              tem(probs, "seo_t.json ilegível") and tem(probs, "REPETIDA"), probs)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # G2. escritores (A2): marcador torto é RECUSADO (antes a cópia descartava a chave e lavava o rótulo)
    m = sai(D.marcador_do_episodio, {"id": "t_w", nfd: "regenerativa", "so_instagram": False})
    checa("positivo: marcador_do_episodio RECUSA 'família' (NFD)", m and "parece familia" in m, m)
    checa("negativo: marcador_do_episodio copia só familia/so_instagram canônicos",
          D.marcador_do_episodio({"id": "t_w", "familia": "pediatria", "so_instagram": False, "caption": "c"})
          == {"familia": "pediatria", "so_instagram": False})
    m = sai(D.marcador_do_post, {"Formato": "gravado", "so_instagram": False})
    checa("positivo: marcador_do_post RECUSA 'Formato'", m and "parece formato" in m, m)
    m = sai(D.marcador_do_post, "carrossel")
    checa("positivo: marcador_do_post RECUSA especificação que não é dict", m and "não é um dict" in m, m)
    checa("negativo: marcador_do_post copia formato/familia/so_instagram canônicos; sem especificação, {}",
          D.marcador_do_post({"formato": "carrossel", "so_instagram": False, "x": 1})
          == {"formato": "carrossel", "so_instagram": False} and D.marcador_do_post(None) == {})
    for rel in ("gerar_conteudo.py", "posts_batch1.py", "posts_batch2.py"):
        fn = funcao(rel, "run")
        chamadas = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "exigir_item_da_fila"] if fn else []
        checa(f"{rel}: a especificação INTEIRA vai como origem para a regra (exigir_item_da_fila(item, spec, fila=…))",
              len(chamadas) == 1 and len(chamadas[0].args) == 2 and ast.unparse(chamadas[0].args[1]) == "spec",
              [ast.unparse(c) for c in chamadas])

    # G3. chave REPETIDA no mesmo objeto (JSON e dict literal)
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2_dup_")
    mods = [f"episodios_t_r2dup_{os.getpid()}"]
    salvo_root = ce.ROOT
    try:
        def arq(nome, texto):
            p_ = os.path.join(tmp, nome)
            with open(p_, "w", encoding="utf-8", newline="\n") as f:
                f.write(texto)
            return p_
        for rot, texto in (("so_instagram true e depois false", '[{"id": "x", "so_instagram": true, "so_instagram": false}]'),
                           ("'familia' e 'família'", '[{"id": "x", "familia": "pediatria", "família": "regenerativa"}]')):
            m = erro_de(D.ler_json_estrito, arq("dup.json", texto))
            checa(f"positivo: JSON com chave de marcador repetida ({rot}) é recusado", m and "REPETIDA" in m, m)
        ok = D.ler_json_estrito(arq("ok.json", '[{"id": "x", "so_instagram": false, "caption": "a", "caption": "b"}]'))
        checa("negativo: JSON com o marcador uma vez só (e outra chave repetida qualquer) é lido", ok[0]["so_instagram"] is False)
        arq("reels.json", '[{"id": "r", "so_instagram": true, "so_instagram": false}]')
        arq("posts.json", '[{"id": "p"}]')
        m = erro_de(D.itens_das_filas, tmp)
        checa("positivo: fila com so_instagram repetido é ILEGÍVEL para quem leva peça para fora do IG", m and "REPETIDA" in m, m)
        probs_ = []
        ce.ROOT = tmp
        lida = ce._ler_fila("reels.json", probs_)
        checa("positivo: portão do publish — reels.json com so_instagram repetido vira problema da trava",
              tem(probs_, "reels.json") and tem(probs_, "REPETIDA") and isinstance(lida, list), probs_)
        arq("reels.json", '[{"id": "r", "so_instagram": true}]')
        probs_ = []
        ce._ler_fila("reels.json", probs_)
        checa("negativo: portão do publish — reels.json sem repetição não acusa nada", probs_ == [], probs_)
        ce.ROOT = salvo_root
        checa("negativo: a mesma fila sem repetição é lida por quem leva peça para fora do IG",
              erro_de(D.itens_das_filas, tmp) is None)
        modulo_tmp(tmp, mods[0], 'EPS = [{"id": "t_d1", "so_instagram": True, "so_instagram": False}]\n')
        _c, erros = D.carregar_copias(tmp)
        checa("positivo: episodios*.py com dict literal de so_instagram REPETIDO é fonte com erro (o Python fica com a "
              "última)", tem(erros, "REPETIDA"), erros)
        modulo_tmp(tmp, mods[0], 'EPS = [{"id": "t_d1", "so_instagram": True}]\n')
        _c, erros = D.carregar_copias(tmp)
        checa("negativo: o mesmo episodios*.py sem repetição carrega sem erro", erros == [], erros)
        p_spec = arq("spec_t.py", 'POSTS = [("p", [], "c", {"formato": "carrossel", "so_instagram": True, '
                                  '"so_instagram": False})]\n')
        m = sai(D.exigir_fonte_sem_chave_repetida, p_spec, "teste")
        checa("positivo: escritor com especificação de so_instagram REPETIDO no próprio arquivo é recusado",
              m and "REPETIDA" in m, m)
    finally:
        ce.ROOT = salvo_root
        for n in mods:
            sys.modules.pop(n, None)
        shutil.rmtree(tmp, ignore_errors=True)
    for rel in ("gerar_reels.py", "reels_batch.py", "gerar_conteudo.py", "posts_batch1.py", "posts_batch2.py"):
        fn = funcao(rel, "run")
        primeiro = ast.unparse(fn.body[0]) if fn and fn.body else ""
        checa(f"{rel}: o 1º comando do run() recusa especificação com chave repetida, e a real não tem",
              primeiro.startswith("D.exigir_fonte_sem_chave_repetida(__file__")
              and D.chaves_repetidas_no_fonte(os.path.join(ROOT, rel)) == [], primeiro)

    # G4. sys.exit() no import (A3): era exit 0 em silêncio no publish, no --conferir e no gate_youtube
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2_exit_")
    n_exit, n_ok = f"episodios_t_r2exit_{os.getpid()}", f"episodios_t_r2ok_{os.getpid()}"
    try:
        modulo_tmp(tmp, n_exit, "import sys\nsys.exit(0)\n")
        _f, _d, erros = ca.carregar_fontes(tmp)
        checa("positivo: carregar_fontes — episodios*.py que chama sys.exit(0) no import vira ERRO (não encerra o portão)",
              tem(erros, "SystemExit(0) no import"), erros)
        _p, probs = D.series_youtube((n_exit,), raiz=tmp)
        checa("positivo: série do YouTube que chama sys.exit no import vira problema (a trava não fica cega)",
              tem(probs, "SystemExit"), probs)
        os.remove(os.path.join(tmp, n_exit + ".py"))
        sys.modules.pop(n_exit, None)
        modulo_tmp(tmp, n_ok, 'EPS = [{"id": "t_ok_import"}]\n')
        _f, _d, erros = ca.carregar_fontes(tmp)
        checa("negativo: carregar_fontes — episodios*.py comum importa sem erro", erros == [] and "t_ok_import" in _f, erros)
    finally:
        for n in (n_exit, n_ok):
            sys.modules.pop(n, None)
        shutil.rmtree(tmp, ignore_errors=True)

    # (revisão 2b: o episodios_entretenimento é lido pelo processo FILHO — o sys.exit(0) vai no import de LÁ)
    with no_import_filho("episodios_entretenimento", "raise SystemExit(0)"):
        pr = ce.conferir(verbose=False)
    checa("positivo: portão do publish — episodios_entretenimento que chama sys.exit no import vira problema",
          tem(pr, "episodios_entretenimento.py não importou (SystemExit"), pr[:3])
    # (checar_entretenimento, distribuicao --conferir e gate_youtube com sys.exit(0), os._exit(0) e outros no import de
    # um episodios*.py: matriz do processo FILHO no bloco H — o import não roda mais neste processo)
    for script, args, fn_ in (("checar_entretenimento.py", (), "distribuicao.checar_posts"),
                              ("distribuicao.py", ("--conferir",), "checar_aprovacoes.carregar_fontes"),
                              ("gate_youtube.py", (), "checar_cfm.auditar_seo_youtube")):
        rc, out = roda_cli(script, "funcao:" + fn_, *args)
        checa(f"positivo: {script} {' '.join(args)} (CLI) — sys.exit(0) no meio ({fn_}) não vira aprovação: exit 0 só "
              "sai do veredito", rc == 1 and "sys.exit(0)" in out, out[-400:])
        rc, out = roda_cli(script, "nenhum", *args)
        checa(f"dados reais: {script} {' '.join(args)} (CLI) pelo mesmo driver, sem sys.exit semeado, sai verde",
              rc == 0, out[-400:])
    rc, out = roda_cli("gate_youtube.py", "funcao:distribuicao.itens_das_filas")
    checa("positivo: gate_youtube.py (CLI) — sys.exit(0) DENTRO da trava [3/3] vira bloqueio com nome ('a trava "
          "só-Instagram caiu'), sem pular o RESULTADO", rc == 1 and "a trava só-Instagram caiu" in out
          and "RESULTADO" in out, out[-400:])
    # checar_cfm.py (passo BLOQUEIA do publish.yml) importa 4 módulos de episódios e o EPISODES dentro do main(): o
    # mesmo sys.exit(0) no import o encerrava com exit 0 e sem saída nenhuma (medido em 97c144c)
    rc, out = roda_cli("checar_cfm.py", "import:episodios_pos_op")
    checa("positivo: checar_cfm.py (CLI) — episodios_pos_op com sys.exit(0) no import vira BLOQUEIO com o nome do "
          "módulo (antes: exit 0 em silêncio)", rc == 1 and "'episodios_pos_op' NAO importou: SystemExit" in out,
          out[-400:])
    rc, out = roda_cli("checar_cfm.py", "funcao:cfm_guardrails.auditar")
    checa("positivo: checar_cfm.py (CLI) — sys.exit(0) no meio do main() não vira aprovação: exit 0 só sai do veredito",
          rc == 1 and "REPROVADO: o checador CFM foi encerrado por sys.exit(0)" in out, out[-400:])
    rc, out = roda_cli("checar_cfm.py", "nenhum")
    checa("dados reais: checar_cfm.py (CLI) pelo mesmo driver, sem sys.exit semeado, sai verde", rc == 0, out[-400:])

    # G5. hash do episódio legado SEM o layout posicional (A4): incluir um episódio mudava o layout de 9 a 17 legados
    from episodios_novos_2026 import NEW_EPISODES
    import ganchos_layout as gl
    sem_lay = [{k: v for k, v in copy.deepcopy(e).items() if k != "layout"} for e in NEW_EPISODES[:40]]

    def com_layout(eps):
        out = [dict(e) for e in eps]
        for e, lay in zip(out, gl.layout_para_sequencia([e["id"] for e in out])):
            e["layout"] = lay
        return {e["id"]: e for e in out}
    antes = com_layout(sem_lay)
    depois = com_layout([dict(sem_lay[0], id="t_ep_novo_cascata")] + sem_lay)
    invertida = com_layout(list(reversed(sem_lay)))
    mudou = [i for i in antes if antes[i]["layout"] != depois[i]["layout"]]
    if checa(f"controle: incluir 1 episódio no começo troca o layout de {len(mudou)} legado(s) (a cascata existe)",
             len(mudou) > 0):
        checa("controle: na definição antiga (layout no hash) a cascata faria legados INTOCADOS parecerem reescritos",
              all(D._hash_v1(antes[i]) != D._hash_v1(depois[i]) for i in mudou))
    checa("negativo: hash_episodio (sem layout) de NENHUM legado muda com a cascata nem com a lista invertida",
          all(D.hash_episodio(antes[i]) == D.hash_episodio(depois[i]) == D.hash_episodio(invertida[i]) for i in antes))
    checa("positivo: mudar o TEXTO muda hash_episodio (só o layout sai do hash)",
          D.hash_episodio(dict(antes[sem_lay[0]["id"]], caption="outra legenda")) != D.hash_episodio(antes[sem_lay[0]["id"]]))

    # G6. --recongelar (A5): lista quem entra, exige --aceitar, recusa só-do-IG, rev-parse, árvore limpa, SHA completo
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2_recong_")
    mod = f"episodios_t_r2rc_{os.getpid()}"
    sys.dont_write_bytecode, salvo_dwb = True, sys.dont_write_bytecode
    try:
        escreve(tmp, "reels.json", [{"id": "r1"}])
        escreve(tmp, "posts.json", [{"id": "p1"}])
        escreve(tmp, "aprovacoes.json", {"lotes": [{"lote": LOTE, "episodios": [{"id": "r1"}]}]})
        modulo_tmp(tmp, mod, 'EPS = [{"id": "e1", "texto": "a", "layout": "x"}]\n')
        git_tmp(tmp, "init", "-q")
        git_tmp(tmp, "add", "reels.json", "posts.json", "aprovacoes.json", mod + ".py")
        git_tmp(tmp, "commit", "-q", "-m", "base")
        c1 = git_tmp(tmp, "rev-parse", "HEAD")
        o1 = D.gerar_legado(tmp, c1, "2026-12-09")
        ant = D.Legado(reels=o1["reels"], posts=o1["posts"], episodios=o1["episodios"],
                       lote_legado_pre_gate=o1["lote_legado_pre_gate"])
        rec = D.recongelar
        obj, rel = rec(tmp, c1[:7], "2026-12-09", anterior=ant)
        obj2, _rel = rec(tmp, c1[:7], "2026-12-09", anterior=ant)
        checa("negativo: nada novo = recongela igual, BYTE A BYTE, com o SHA COMPLETO de --base (rev-parse)",
              D.texto_legado(obj) == D.texto_legado(obj2) == D.texto_legado(o1) and obj["base_commit"] == c1
              and len(c1) == 40, (obj["base_commit"], c1))
        checa("positivo: --base que não é commit é recusado", "não é um commit" in (erro_de(rec, tmp, "nao_existe", "2026-12-09", anterior=ant) or ""))
        for data in (None, "09/12/2026", "2026-13-45"):
            m = erro_de(rec, tmp, c1, data, anterior=ant)
            checa(f"positivo: --criado-em {data!r} é recusado (sem data fixa a lista não se regenera byte a byte)",
                  m and "criado-em" in m, m)
        checa("positivo: sem a lista vigente para comparar, não recongela",
              "lista vigente" in (erro_de(rec, tmp, c1, "2026-12-09", anterior=None) or ""))
        escreve(tmp, "reels.json", [{"id": "r1"}, {"id": "r2"}])
        m = erro_de(rec, tmp, c1, "2026-12-09", anterior=ant)
        checa("positivo: árvore SUJA nas entradas (reels.json não commitado) é recusada", m and "SUJA" in m, m)
        git_tmp(tmp, "commit", "-q", "-am", "r2")
        c2 = git_tmp(tmp, "rev-parse", "HEAD")
        m = erro_de(rec, tmp, c1, "2026-12-09", anterior=ant)
        checa("positivo: --base com entradas diferentes das do HEAD é recusado", m and "não são as do HEAD" in m, m)
        m = erro_de(rec, tmp, c2, "2026-12-09", anterior=ant)
        checa("positivo: id NOVO na fila sem --aceitar: recusa e LISTA quem entraria",
              m and "ENTRARIAM" in m and "r2" in m and "--aceitar r2" in m, m)
        obj, rel = rec(tmp, c2, "2026-12-09", aceitar=["r2"], anterior=ant)
        checa("negativo: com --aceitar r2 entra só r2, e o relatório diz quem entrou",
              obj["reels"] == ["r1", "r2"] and tem(rel, "entram (reels.json): ['r2']"), rel)
        m = erro_de(rec, tmp, c2, "2026-12-09", aceitar=["r2", "zz"], anterior=ant)
        checa("positivo: --aceitar com id que não entra é recusado (a lista de aceite é a exata)", m and "zz" in m, m)
        modulo_tmp(tmp, mod, 'EPS = [{"id": "e1", "texto": "a", "layout": "x"}, '
                             '{"id": "e_ig", "familia": "regenerativa", "so_instagram": True}]\n')
        git_tmp(tmp, "commit", "-q", "-am", "e_ig")
        c3 = git_tmp(tmp, "rev-parse", "HEAD")
        obj, rel = rec(tmp, c3, "2026-12-09", aceitar=["r2"], anterior=ant)
        checa("negativo: peça só-do-IG nova não trava o recongelar e fica FORA da lista (segue cobrada como nova)",
              "e_ig" not in obj["episodios"] and tem(rel, "e_ig"), rel)
        m = erro_de(rec, tmp, c3, "2026-12-09", aceitar=["r2", "e_ig"], anterior=ant)
        checa("positivo: --aceitar com peça só-do-IG é recusado", m and "só-do-Instagram" in m, m)
        modulo_tmp(tmp, mod, 'EPS = [{"id": "e1", "texto": "b", "layout": "x"}, '
                             '{"id": "e_ig", "familia": "regenerativa", "so_instagram": True}]\n')
        git_tmp(tmp, "commit", "-q", "-am", "e1 corrigido no lugar")
        c4 = git_tmp(tmp, "rev-parse", "HEAD")
        m = erro_de(rec, tmp, c4, "2026-12-09", aceitar=["r2"], anterior=ant)
        checa("positivo: episódio legado CORRIGIDO no lugar sem --aceitar: recusa e o lista como REESCRITO",
              m and "REESCRITOS" in m and "e1" in m, m)
        obj, rel = rec(tmp, c4, "2026-12-09", aceitar=["r2", "e1"], anterior=ant)
        checa("negativo: com --aceitar e1 a correção entra com o hash NOVO",
              obj["episodios"]["e1"] == D.hash_episodio({"id": "e1", "texto": "b", "layout": "x"}), rel)
        ant_v1 = D.Legado(reels=["r1", "r2"], posts=["p1"], lote_legado_pre_gate=["r1"],
                          episodios={"e1": D._hash_v1({"id": "e1", "texto": "b", "layout": "x"})})
        obj, rel = rec(tmp, c4, "2026-12-09", anterior=ant_v1)
        checa("negativo: hash gravado na definição ANTIGA (com layout) e mesmo conteúdo: não pede --aceitar",
              tem(rel, "só de definição") and obj["episodios"]["e1"] == D.hash_episodio({"id": "e1", "texto": "b", "layout": "x"}), rel)
        escreve(tmp, "aprovacoes.json", {"lotes": [{"lote": LOTE, "episodios": [{"id": "r1"}, {"id": "r2"}]}]})
        git_tmp(tmp, "commit", "-q", "-am", "lote cresce")
        c5 = git_tmp(tmp, "rev-parse", "HEAD")
        m = erro_de(rec, tmp, c5, "2026-12-09", aceitar=["r2", "e1"], anterior=ant)
        checa("positivo: o lote LEGADO-PRE-GATE não cresce nem recongelando", m and "não cresce" in m, m)
    finally:
        sys.dont_write_bytecode = salvo_dwb
        sys.modules.pop(mod, None)
        shutil.rmtree(tmp, ignore_errors=True)
    antes_arq = open(D.ARQ_LEGADO, "rb").read()
    rcs = [quieto(D.main, a) for a in (["--recongelar"], ["--recongelar", "--base", "HEAD", "--base", "HEAD"],
                                       ["--recongelar", "--base", "HEAD"])]
    checa("positivo: CLI --recongelar sem --base, com opção repetida ou sem --criado-em não escreve nada",
          rcs == [2, 2, 1] and open(D.ARQ_LEGADO, "rb").read() == antes_arq, rcs)

    # G7. --pre-merge (A7): o que entrou depois do congelamento, com o que os portões cobrariam
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2_pm_")
    mod = f"episodios_t_r2pm_{os.getpid()}"
    try:
        modulo_tmp(tmp, "episodios_entretenimento", "EPISODIOS_ENTRETENIMENTO = []\n")
        modulo_tmp(tmp, mod, 'EPS = [{"id": "t_pm_ep", "so_instagram": False}, {"id": "t_pm_leg", "texto": "a"}]\n')
        escreve(tmp, "reels.json", [{"id": "t_pm_r", "formato": "como_funciona", "so_instagram": False}])
        escreve(tmp, "posts.json", [{"id": "t_pm_p"}])
        leg_pm = D.Legado(posts={"t_pm_p"}, episodios={"t_pm_leg": D.hash_episodio({"id": "t_pm_leg", "texto": "a"})})
        linhas, n = D.divergencias(tmp, leg_pm)
        checa("negativo: pré-merge — id novo MARCADO (fila e episódio) é listado e aceito (0 sem marcador)",
              n == 0 and tem(linhas, "ids NOVOS em reels.json: 1") and tem(linhas, "t_pm_r: marcado")
              and tem(linhas, "t_pm_ep: marcado"), linhas)
        modulo_tmp(tmp, mod, 'EPS = [{"id": "t_pm_ep", "so_instagram": False}, {"id": "t_pm_leg", "texto": "b"}]\n')
        escreve(tmp, "reels.json", [{"id": "t_pm_r", "formato": "como_funciona"}])
        linhas, n = D.divergencias(tmp, leg_pm)
        checa("positivo: pré-merge — episódio legado CORRIGIDO no lugar e item novo sem so_instagram são acusados",
              n == 2 and tem(linhas, "episódios legados REESCRITOS no lugar: 1")
              and tem(linhas, "t_pm_leg: peça NOVA (episódio legado REESCRITO")
              and tem(linhas, "t_pm_r: id NOVO sem `so_instagram`"), linhas)
        modulo_tmp(tmp, mod + "_saida", "import os\nos._exit(0)\n")
        linhas, n = D.divergencias(tmp, leg_pm)
        checa("positivo: (revisão 2b) pré-merge — episodios*.py com os._exit(0) no import vira ERRO de fonte e reprova "
              "(o import roda no processo filho; antes encerrava o --pre-merge sem veredito)",
              n >= 1 and tem(linhas, "[ERRO] fonte de episódio não importou") and tem(linhas, "sentinela"), linhas[:3])
        os.remove(os.path.join(tmp, mod + "_saida.py"))
        os.remove(os.path.join(tmp, "episodios_entretenimento.py"))
        linhas, n = D.divergencias(tmp, leg_pm)
        checa("positivo: (revisão 2b) pré-merge — sem o episodios_entretenimento.py da raiz conferida é ERRO (antes lia o "
              "do repositório, outra raiz)", n >= 1 and tem(linhas, "[ERRO] episodios_entretenimento.py não importou"),
              linhas[:3])
    finally:
        sys.modules.pop(mod, None)
        shutil.rmtree(tmp, ignore_errors=True)
    checa("dados reais: distribuicao.py --pre-merge sai 0 (nada sem marcador entrou depois do congelamento)",
          quieto(D.main, ["--pre-merge"]) == 0)
    s_lj = D.ler_json_estrito

    def _fila_com_lamina_nova(caminho):                 # mesma assinatura do real; a fila real + 1 lâmina SINTÉTICA
        d = s_lj(caminho)
        if os.path.basename(caminho) == "reels.json" and isinstance(d, list):
            d = d + [{"id": "t_lamina_nova_premerge", "caption": "x", "voz_ia": False}]
        return d
    try:
        D.ler_json_estrito = _fila_com_lamina_nova
        saida = io.StringIO()
        with contextlib.redirect_stdout(saida):
            rc = D.main(["--pre-merge"])
    finally:
        D.ler_json_estrito = s_lj
    checa("positivo: --pre-merge (CLI) sai 1 e nomeia a lâmina SINTÉTICA que entrou na fila sem marcador (peça nova; "
          "não depende da fila do dia)", rc == 1 and "t_lamina_nova_premerge: id NOVO sem `formato`" in saida.getvalue(),
          saida.getvalue()[-300:])

    # G8. caixa do id e nome do vídeo (A6, mitigação): reels/_preview_<id>.mp4 é escolhido pelo NOME no upload
    p = D.checar_ambiguas({"Gesso_t": [{"id": "Gesso_t"}], "gesso_t": [{"id": "gesso_t"}], "outro_t": [{"id": "outro_t"}]})
    checa("positivo: ids que só diferem na CAIXA reprovam (no Windows são o mesmo _preview_<id>.mp4)",
          tem(p, "Gesso_t x gesso_t") and tem(p, "CAIXA"), p)
    checa("negativo: ids distintos não acusam caixa", D.checar_ambiguas({"a_t": [{"id": "a_t"}], "b_t": [{"id": "b_t"}]}) == [])
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2_caixa_")
    mod = f"episodios_t_r2cx_{os.getpid()}"
    try:
        modulo_tmp(tmp, mod, 'EPS = [{"id": "t_caixa"}]\n')
        m = sai(D.recusar_colisao_de_caixa, "T_Caixa", "teste", raiz=tmp)
        checa("positivo: render recusa id que só difere na caixa de outro episódio", m and "CAIXA" in m, m)
        checa("negativo: render aceita id sem colisão de caixa", sai(D.recusar_colisao_de_caixa, "t_outro", "teste", raiz=tmp) is None)
    finally:
        sys.modules.pop(mod, None)
        shutil.rmtree(tmp, ignore_errors=True)
    rp = os.path.join(ROOT, "reels")
    m = sai(D.recusar_saida_em_reels, os.path.join(rp, "_preview_outra_peca.mp4"), "minha_peca", "teste")
    checa("positivo: vídeo gravado em reels/ com o nome de OUTRA peça é recusado", m and "OUTRA" in m, m)
    m = sai(D.recusar_saida_em_reels, os.path.join(rp, "sub", "_preview_minha_peca.mp4"), "minha_peca", "teste")
    checa("positivo: vídeo gravado em subpasta de reels/ é recusado", m and "OUTRA" in m, m)
    m = sai(D.recusar_saida_em_reels, os.path.join(rp, "_preview_minha_peca.mp4"), "minha_peca", "teste", so_padrao=True)
    checa("positivo: --saida do animado/render dentro de reels/ é recusada (só o caminho padrão grava o irmão)",
          m and "escolhida à mão" in m, m)
    checa("negativo: o nome da própria peça em reels/ e qualquer caminho fora de reels/ passam",
          sai(D.recusar_saida_em_reels, os.path.join(rp, "_preview_minha_peca.mp4"), "minha_peca", "teste") is None
          and sai(D.recusar_saida_em_reels, os.path.join(tempfile.gettempdir(), "x.mp4"), "minha_peca", "teste") is None)
    from episodios_pos_op import POS_OP
    m = sai(D.exigir_episodio_para_render, dict(POS_OP[0], id=POS_OP[0]["id"].upper()), "teste")
    checa("positivo: render de episódio com id que só difere na caixa de um episódio real é recusado (revisão 2b: a "
          "maiúscula já cai na regra do id, antes de tudo)", m and "fora do padrão" in m, m)
    m = sai(D.recusar_colisao_de_caixa, POS_OP[0]["id"], "teste", outros_ids=[POS_OP[0]["id"].upper()])
    checa("positivo: render do id minúsculo com OUTRO episódio de mesmo id em maiúsculas é recusado pela CAIXA",
          m and "CAIXA" in m, m)
    fn = funcao("gerar_reel_narrativo.py", "main")
    prox = proximo_apos(fn.body, "epi = get(ep_id)") if fn else ""
    i_trava = next((k for k, n in enumerate(fn.body) if ast.unparse(n).startswith("D.exigir_episodio_para_render")), None) if fn else None
    seguinte = ast.unparse(fn.body[i_trava + 1]) if i_trava is not None else ""
    checa("gerar_reel_narrativo.py: logo depois da trava, recusa saída em reels/ com nome de outra peça",
          seguinte.startswith("D.recusar_saida_em_reels(out, epi['id']"), seguinte)
    fn = funcao("animado/render.py", "main")
    src = ast.unparse(fn) if fn else ""
    checa("animado/render.py: recusa --saida em reels/ e id com colisão de caixa ANTES do 1º quadro",
          "D.recusar_saida_em_reels(a.saida, ep['id'], 'animado/render', so_padrao=True)" in src
          and "D.recusar_colisao_de_caixa(ep['id'], 'animado/render')" in src
          and src.index("recusar_colisao_de_caixa") < src.index("os.replace(parcial, mp4)"), src[:0])

    # G9. item ilegível (A11): mensagem da trava, sem traceback, e reprova
    pr = quieto(ce.conferir, posts=posts + ["texto solto", {"id": ["x"]}], verbose=True)
    checa("positivo: posts.json com item que não é objeto e id que não é texto reprova sem traceback",
          sum(1 for x in pr if "posts.json: item sem 'id' legível" in x) == 2, novos(pr)[:3])
    pr = quieto(ce.conferir, reels=reels + [["lista"], {"id": {"a": 1}}], verbose=True)
    checa("positivo: reels.json com item que não é objeto e id que não é texto reprova sem traceback",
          tem(pr, "não é objeto JSON") and tem(pr, "com id ilegível"), novos(pr)[:3])
    checa("negativo: sem item ilegível o portão volta ao veredito dos dados reais",
          quieto(ce.conferir, posts=posts, reels=reels, verbose=True) == base)
    checa("negativo: checar_filas_cruzadas não cai com id que não é texto",
          D.checar_filas_cruzadas([{"id": ["x"]}, "y"], [{"id": {"a": 1}}, {"id": "z"}]) == [])
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2_ileg_")
    try:
        escreve(tmp, "reels.json", [{"id": "r"}])
        escreve(tmp, "posts.json", [{"id": "p"}, "texto solto"])
        m = erro_de(D.itens_das_filas, tmp)
        checa("positivo: fila com item que não é objeto é ILEGÍVEL para quem leva peça para fora do IG", m and "posição 1" in m, m)
        escreve(tmp, "posts.json", [{"id": "p"}])
        checa("negativo: a mesma fila só com objetos é lida", erro_de(D.itens_das_filas, tmp) is None)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    # G10. auto-teste do checar_aprovacoes com o lote congelado sem id da fila (A10): mensagem clara, sem traceback
    prova = os.path.join(ROOT, "checar_aprovacoes.selftest.json")
    antes_p = open(prova, "rb").read()
    r = subprocess.run([sys.executable, "-c", DRIVER_AUTOTESTE_LOTE_VAZIO, ROOT], cwd=ROOT, capture_output=True,
                       text=True, encoding="utf-8", env=env_utf8())
    out = (r.stdout or "") + (r.stderr or "")
    checa("positivo: auto-teste com o lote congelado sem nenhum id que estava na fila ABORTA com mensagem, sem "
          "traceback e sem gravar prova", r.returncode == 1 and "auto-teste ABORTADO" in out and "Traceback" not in out
          and open(prova, "rb").read() == antes_p, out[-400:])
    checa("dados reais: o lote congelado tem id que estava na fila (o auto-teste monta T12–T14 com ele)",
          bool(leg.lote_legado_pre_gate & leg.reels))

    # G11. ci-testes.yml (A9): o autoteste da trava roda mesmo se um passo de cima falhar
    with open(os.path.join(ROOT, ".github", "workflows", "ci-testes.yml"), encoding="utf-8") as f:
        yml = f.read()
    for run in ("python test_distribuicao.py", "python distribuicao.py --conferir"):
        checa(f"negativo: ci-testes.yml — o passo `{run}` tem if: ${{{{ !cancelled() }}}}",
              roda_mesmo_se_falhar(passo_do_yml(yml, run)), passo_do_yml(yml, run)[:200])
    sem_if = passo_do_yml(yml, "python test_distribuicao.py").replace("if: ${{ !cancelled() }}", "")
    checa("positivo: o detector acusa o passo sem o if (seria pulado em silêncio)",
          bool(sem_if) and not roda_mesmo_se_falhar(sem_if))

    # G12. escritores de lâmina (A12): não anexam peça nova, só devolvem lâmina legada à fila
    spec = {"id": "t_lam_nova", "familia": "pediatria", "so_instagram": False, "formato": "como_funciona"}
    m = sai(D.exigir_item_da_fila, {"id": "t_lam_nova", **D.marcador_do_episodio(spec)}, spec, episodios=[],
            so_legado="publicar_narrativos")
    checa("positivo: escritor de lâmina recusa peça NOVA mesmo com o marcador todo declarado e diz o porquê",
          m and "só regenera lâmina LEGADA" in m and "sem `formato`" in m, m)
    ep_s = {"id": "t_lam_leg", "caption": "x"}
    leg_s = legado_mais(leg, reels={"t_lam_leg"}, episodios={"t_lam_leg": D.hash_episodio(ep_s)})
    checa("negativo: escritor de lâmina devolve à fila a lâmina LEGADA com o episódio intacto",
          sai(D.exigir_item_da_fila, {"id": "t_lam_leg", **D.marcador_do_episodio(ep_s)}, ep_s, legado=leg_s,
              episodios=[], so_legado="anexar_lote_julho") is None)
    for rel, nome in (("anexar_lote_julho.py", "anexar_lote_julho"), ("publicar_narrativos.py", "publicar_narrativos"),
                      ("gerar_reels.py", "gerar_reels"), ("reels_batch.py", "reels_batch")):
        with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
            src = f.read()
        checa(f"{rel}: a recusa diz que o escritor só regenera lâmina legada", f'so_legado="{nome}"' in src)

    # A15: os radicais soltos ficam (falha fechado) — formato futuro com "gravad"/"rosto" nasce preso
    checa("positivo: formato futuro 'voz_gravada' ou 'rosto_animado' PRENDE ao Instagram (falso positivo DOCUMENTADO no "
          "runbook §14: falha fechado)", D.so_instagram({"formato": "voz_gravada", "so_instagram": False})
          and D.so_instagram({"formato": "rosto_animado", "so_instagram": False}))



# ------------------------------------------------------------------ H. revisão 2b (09/12/2026)
DRIVER_FILHO = r'''
import os, runpy, sys
raiz, modulo, acao, script = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
sys.path.insert(0, raiz)
import checar_aprovacoes as ca
_marca = "            mod = importlib.import_module(nome)\n"
assert ca._CODIGO_FILHO.count(_marca) == 1, "a marca do processo filho mudou"
if acao:
    # a AÇÃO roda no processo FILHO que importa as fontes, como se fosse o fim do episodios*.py `modulo`
    ca._CODIGO_FILHO = ca._CODIGO_FILHO.replace(
        _marca, _marca + "            if nome == %r:\n                exec(%r, vars(mod))\n" % (modulo, acao))
os.chdir(raiz)
sys.argv = [script] + sys.argv[5:]
if script == "checar_aprovacoes.py":
    sys.exit(ca.main(sys.argv[1:]))
runpy.run_path(os.path.join(raiz, script), run_name="__main__")
'''


DRIVER_VENENO = r'''
import importlib.abc, os, runpy, sys
raiz, script = sys.argv[1], sys.argv[2]


class _Veneno(importlib.abc.MetaPathFinder):
    # importar QUALQUER episodios*.py/episodio_*.py NESTE processo encerra com 97 (o filho de checar_aprovacoes é outro
    # processo, com python -I: o veneno não chega lá)
    def find_spec(self, nome, caminho=None, alvo=None):
        if nome.rpartition(".")[2].startswith(("episodios", "episodio_")):
            sys.stderr.write("VENENO: " + nome + " importado no processo do portao\n")
            sys.stderr.flush()
            os._exit(97)
        return None


sys.meta_path.insert(0, _Veneno())
sys.path.insert(0, raiz)
os.chdir(raiz)
sys.argv = [script] + sys.argv[3:]
runpy.run_path(os.path.join(raiz, script), run_name="__main__")
'''


@contextlib.contextmanager
def no_import_filho(modulo, acao):
    """Roda `acao` (Python) no processo FILHO logo depois do import de `modulo`, como se fosse o fim do arquivo dele
    (o SystemExit e as exceções dela contam como do import; sai do bloco = volta)."""
    import checar_aprovacoes as ca
    salvo = ca._CODIGO_FILHO
    marca = "            mod = importlib.import_module(nome)\n"
    assert salvo.count(marca) == 1, "a marca do processo filho mudou"
    ca._CODIGO_FILHO = salvo.replace(
        marca, marca + "            if nome == %r:\n                exec(%r, vars(mod))\n" % (modulo, acao))
    try:
        yield
    finally:
        ca._CODIGO_FILHO = salvo


def roda_filho(script, acao, *args, modulo="episodios_teste_curto"):
    """O CLI `script` com `acao` (Python) rodando no processo FILHO, no fim do import de `modulo`."""
    r = subprocess.run([sys.executable, "-c", DRIVER_FILHO, ROOT, modulo, acao, script, *args], cwd=ROOT,
                       capture_output=True, text=True, encoding="utf-8", env=env_utf8(), timeout=600)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


@contextlib.contextmanager
def no_filho(codigo):
    """Roda `codigo` no processo FILHO que importa as fontes, depois de TODOS os imports e antes da varredura final: o
    jeito de mexer nos dados REAIS em memória agora que o import não roda neste processo (sai do bloco = volta)."""
    import checar_aprovacoes as ca
    salvo = ca._CODIGO_FILHO
    marca = '    sys.stderr.write("[fontes-filho] varredura final\\n")\n'
    assert salvo.count(marca) == 1, "a marca do processo filho mudou"
    ca._CODIGO_FILHO = salvo.replace(marca, "".join(f"    {l}\n" for l in codigo.splitlines()) + marca)
    try:
        yield
    finally:
        ca._CODIGO_FILHO = salvo


def chaves_de_primeiro_nivel_reais(copias):
    """Toda chave de 1º nível dos dados reais que a trava lê: episódios, filas, seo_*.json e irmãos reels/_yt_*.json."""
    import glob
    dicts = [e for eps in copias.values() for e in eps]
    dicts += [x for x in carregar("reels.json") + carregar("posts.json") if isinstance(x, dict)]
    for c in glob.glob(os.path.join(ROOT, "seo_*.json")):
        d = ler_json(c)
        dicts += [v for v in (d.values() if isinstance(d, dict) else d) if isinstance(v, dict)]
    dicts += [ler_json(c) for c in glob.glob(os.path.join(ROOT, "reels", "_yt_*.json"))]
    return dicts, {k for d in dicts if isinstance(d, dict) for k in d}


def bloco_revisao2b():
    print("\nH) revisão 2b (09/12/2026): id = nome de arquivo, fontes num processo FILHO, tema no texto, chave com erro de "
          "digitação, lista mista e episódio legado que some")
    import time
    import checar_aprovacoes as ca
    import checar_entretenimento as ce
    import gate_youtube as gy
    leg = D.carregar_legado()
    reels, posts = carregar("reels.json"), carregar("posts.json")
    copias, erros = D.carregar_copias()
    checa("dados reais: as fontes reais carregam pelo processo filho sem erro", erros == [] and len(copias) > 0, erros[:2])

    # H1. o id vira NOME DE ARQUIVO (R1): '/../_preview_gesso_pos_op' gravava o vídeo de uma peça só-do-IG sobre o Short
    ruins = ("/../_preview_gesso_pos_op", "x/../_preview_gesso_pos_op", "..", "a/b", "a\\b", "Gesso_pos_op", "a.b",
             "a b", "ação", "", None, 7, "a\n", "a-b", "_preview_x.mp4")
    passaram = [i for i in ruins if not D.problemas_id(i)]
    checa("positivo: id com barra, '..', ponto, maiúscula, espaço, acento, hífen, quebra de linha, vazio ou não-texto é "
          "recusado", passaram == [], passaram)
    vivos = set(copias) | {i.get("id") for i in reels + posts if isinstance(i, dict)}
    fora = sorted(str(i) for i in vivos if D.problemas_id(i))
    checa(f"negativo: os {len(vivos)} ids reais (episódios, reels.json e posts.json) são nomes de arquivo seguros",
          fora == [] and len(vivos) > 300, fora[:5])
    iid = "/../_preview_gesso_pos_op"
    ep_mal = {"id": iid, "familia": "regenerativa", "so_instagram": True, "scenes": [{"vo": "x"}]}
    checa("positivo: CI (--conferir) — episódio com id '/../_preview_gesso_pos_op' reprova (antes: 'marcado' e aceito)",
          tem(D.checar_episodios({iid: [ep_mal]}, leg), "fora do padrão"))
    checa("negativo: CI — o mesmo episódio com id seguro passa", D.checar_episodios({"t_ok": [dict(ep_mal, id="t_ok")]}, leg) == [])
    m = sai(D.exigir_episodio_para_render, ep_mal, "teste")
    checa("positivo: render (gerar_reel_voz/gerar_reel_narrativo) recusa o id ANTES de tudo", m and "fora do padrão" in m, m)
    neutro = dict(ep_mal, familia="pediatria", so_instagram=False)
    m = sai(D.recusar_fora_do_instagram, neutro, "YouTube")
    checa("positivo: variante do YouTube recusa o id (mesmo com so_instagram false)", m and "fora do padrão" in m, m)
    checa("positivo: consumidor fora do IG — motivo_fora_do_instagram recusa o id",
          "fora do padrão" in (D.motivo_fora_do_instagram(iid, [neutro], leg) or ""))
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2b_fila_")
    try:
        for nome in D.FILAS:
            with open(os.path.join(tmp, nome), "w", encoding="utf-8") as fh:
                fh.write("{ isto não é json")
        m = sai(D.recusar_fora_do_instagram, neutro, "YouTube", leg, tmp)
        checa("positivo: variante do YouTube recusa o id ANTES de ler fontes e filas (com reels.json ilegível, a "
              "mensagem diz a causa real: o id)", m and "fora do padrão" in m, m)
        m = sai(D.recusar_fora_do_instagram, dict(neutro, id="t_ok"), "YouTube", leg, tmp)
        checa("negativo: id seguro não cai na regra do id (a recusa, aqui, é a fila ilegível)",
              m and "ilegível" in m and "fora do padrão" not in m, m)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2b_id_")
    try:
        os.makedirs(os.path.join(tmp, "reels"))
        p, _n = gy.checar_distribuicao(raiz=tmp, fontes={iid: [ep_mal], "t_ok": [{"id": "t_ok", "so_instagram": False}]},
                                       legado=leg, ids_series={}, filas={})
        checa("positivo: gate_youtube — id fora do padrão em QUALQUER episodios*.py bloqueia (fora das séries também)",
              tem(p, "DISTRIBUIÇÃO: fonte de episódio: id '/../_preview_gesso_pos_op' fora do padrão"), p[:3])
        checa("negativo: gate_youtube — o episódio de id seguro ao lado não é acusado", not tem(p, "t_ok"), p[:3])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    with no_filho("import episodios_novos_2026 as _nv\n_nv.NEW_EPISODES.append(dict(_nv.NEW_EPISODES[0], id=%r, "
                  "familia='regenerativa', so_instagram=True))" % iid):
        p, _r = D.conferir_tudo()
        checa("positivo: (real, como no reataque) episódio só-do-IG com id '/../_preview_gesso_pos_op' no NEW_EPISODES: "
              "o --conferir do CI reprova", tem(p, "fora do padrão"), p[:3])
        p, _n = gy.checar_distribuicao()
        checa("positivo: (real) e o gate_youtube bloqueia antes do upload", tem(p, "fora do padrão"), p[:3])
    rp = os.path.join(ROOT, "reels")
    for rot, caminho in (("com o nome de OUTRA peça", os.path.join(rp, "_preview_outra_peca.mp4")),
                         ("que só RESOLVE para outra peça ('..')", os.path.join(rp, "_preview_x", "..", "_preview_outra_peca.mp4")),
                         ("em subpasta de reels/", os.path.join(rp, "sub", "_preview_minha_peca.mp4")),
                         ("fora de reels/", os.path.join(tempfile.gettempdir(), "_preview_minha_peca.mp4"))):
        m = sai(D.recusar_saida_em_reels, caminho, "minha_peca", "teste", padrao=True)
        checa(f"positivo: caminho padrão {rot} é recusado (padrao=True: o caminho RESOLVIDO tem de ser "
              "reels/_preview_<id>.mp4)", m and "não é reels/_preview_minha_peca.mp4" in m, m)
    checa("negativo: o caminho padrão da própria peça passa (padrao=True)",
          sai(D.recusar_saida_em_reels, os.path.join(rp, "_preview_minha_peca.mp4"), "minha_peca", "teste", padrao=True) is None)
    m = sai(D.recusar_saida_em_reels, os.path.join(rp, f"_preview_{iid}.mp4"), iid, "teste", padrao=True)
    checa("positivo: recusar_saida_em_reels recusa o id fora do padrão antes de olhar o caminho", m and "fora do padrão" in m, m)
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2b_link_")
    try:
        os.makedirs(os.path.join(tmp, "reels"))
        alvo = os.path.join(tmp, "reels", "_preview_outra_peca.mp4")
        open(alvo, "wb").close()
        try:
            os.symlink(alvo, os.path.join(tmp, "reels", "_preview_minha_peca.mp4"))
            link = True
        except (OSError, NotImplementedError):
            link = False                            # Windows sem permissão de link: o CI (Linux) roda o controle
        if link:
            m = sai(D.recusar_saida_em_reels, os.path.join(tmp, "reels", "_preview_minha_peca.mp4"), "minha_peca",
                    "teste", raiz=tmp, padrao=True)
            checa("positivo: reels/_preview_<id>.mp4 que é LINK para o vídeo de outra peça é recusado",
                  m and "não é reels/_preview_minha_peca.mp4" in m, m)
        else:
            print("[info] link simbólico indisponível aqui: o controle do link roda no CI (Linux)")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    fn = funcao("gerar_reel_voz.py", "main")
    corpo = [ast.unparse(n) for n in fn.body] if fn else []
    i = next((k for k, x in enumerate(corpo) if x.startswith("D.exigir_episodio_para_render(epi")), None)
    checa("gerar_reel_voz.py: logo depois da trava, o caminho padrão `out` é montado e conferido (padrao=True), antes "
          "da 1ª voz", i is not None and corpo[i + 1] == "out = os.path.join(ROOT, 'reels', f'_preview_{ep_id}.mp4')"
          and corpo[i + 2] == "D.recusar_saida_em_reels(out, epi['id'], 'gerar_reel_voz', padrao=True)",
          corpo[i:i + 3] if i is not None else corpo[:3])
    atrib = [n for n in ast.walk(fn) if isinstance(n, ast.Assign)
             and any(isinstance(t, ast.Name) and t.id == "out" for t in n.targets)] if fn else []
    enc = [n for n in ast.walk(fn) if isinstance(n, ast.Call) and ast.unparse(n.func) == "R.encode"] if fn else []
    checa("gerar_reel_voz.py: `out` é atribuído UMA vez e é ele que o R.encode grava (o conferido é o gravado)",
          len(atrib) == 1 and len(enc) == 1 and ast.unparse(enc[0].args[-1]) == "out", [ast.unparse(x) for x in atrib + enc])
    fn = funcao("animado/render.py", "main")
    src = ast.unparse(fn) if fn else ""
    checa("animado/render.py: o caminho PADRÃO passa por recusar_saida_em_reels(padrao=True) antes da pasta de trabalho "
          "(que leva o id no nome) e do 1º quadro",
          "D.recusar_saida_em_reels(mp4, ep['id'], 'animado/render', padrao=True)" in src
          and src.index("padrao=True") < src.index("os.makedirs(tmp") < src.index("mod.render("), src[:0])

    # H2. (27/12/2026) o tema regenerativa no texto NÃO prende mais: sai para todos os canais (Dr., 16/12) e quem cobra a
    # forma é o CFM (cfm_guardrails.problemas_regenerativa, abaixo). Chave torta e estrutura funda continuam prendendo.
    REG = ("regenerativ",)
    for rot, extra, prende in (("'serie': 'Medicina Regenerativa'", {"serie": "Medicina Regenerativa"}, False),
                               ("texto dentro de scenes", {"scenes": [{"vo": "Hoje: terapia regenerativa"}]}, False),
                               ("familia regenerativa", {"familia": "regenerativa"}, False),
                               ("rosto gravado com o tema", {"formato": "gravado", "familia": "regenerativa"}, True),
                               ("chave torta 'famlia': 'regenerativa'", {"famlia": "regenerativa"}, True)):
        e = dict({"id": "t_txt", "familia": "reconstrucao", "so_instagram": False}, **extra)
        preso = "SÓ do Instagram" in (D.motivo_fora_do_instagram("t_txt", [e], leg) or "")
        checa(f"{'positivo' if prende else 'negativo'}: regenerativa — {rot} {'PRENDE' if prende else 'não prende'}",
              D.so_instagram(e) is prende and preso is prende and bool(D.problemas_marcador(e, True)) is prende,
              D.problemas_marcador(e, True))
    from cfm_guardrails import auditar, problemas_regenerativa as pr_
    bom = ("O PRP pode entrar como complemento no tratamento da artrose de joelho do adulto, junto do exercício. "
           "Quem indica é a avaliação.")
    checa("negativo: CFM — peça de adulto, PRP como complemento na artrose de joelho, passa",
          pr_(bom, "JOELHO QUE DÓI", "regenerativa") == [], pr_(bom, "JOELHO QUE DÓI", "regenerativa"))
    checa("negativo: CFM — 'regenerado' do alongamento não é o tema",
          pr_("O regenerado precisa de tempo para virar osso firme no filho dela.", "", "pediatria") == [])
    parte = ("Quando indicadas, as Intervenções Regenerativas são parte do tratamento e, em alguns casos, o próprio "
             "tratamento.")
    checa("negativo: CFM — Regenerativa sem citar PRP não precisa dizer 'complemento' (Dr., 28/12/2026)",
          pr_(parte, "DOR NO ADULTO", "regenerativa") == [], pr_(parte, "DOR NO ADULTO", "regenerativa"))
    for rot, a_, msg in (("no título", (bom, "Intervenções Regenerativas", "regenerativa"), "título"),
                         ("'medicina regenerativa'", ("Medicina regenerativa é complemento.", "", "regenerativa"), "área"),
                         ("peça de criança", (bom + " Seu filho também.", "", "regenerativa"), "criança"),
                         ("família pediatria", (bom, "", "pediatria"), "criança"),
                         ("sem complemento", ("O PRP trata a artrose de joelho.", "", "regenerativa"), "complemento"),
                         ("com PRP e sem complemento", (parte + " O PRP na artrose de joelho.", "", "regenerativa"), "complemento"),
                         ("com ozônio e sem complemento", (parte + " Ozônio no joelho.", "", "regenerativa"), "complemento"),
                         ("evita cirurgia", (bom + " Assim evita a cirurgia.", "", "regenerativa"), "cirurgia"),
                         ("fora das 4 indicações", ("PRP como complemento na tendinite do ombro.", "", "regenerativa"), "4 indicações")):
        checa(f"positivo: CFM — Regenerativa {rot} reprova", tem(pr_(*a_), msg), pr_(*a_))
    v_ = lambda t: {r for s_, r, _d in auditar(t, "publico", False) if s_ == "VIOLACAO"}   # noqa: E731
    for t_, regra in (("Sou especialista em dor crônica.", "especialista_fora_ot"),
                      ("Minha subespecialidade é ortopedia pediátrica.", "area_indevida"),
                      ("Tratamento com células-tronco no joelho.", "terapia_nao_permitida"),
                      ("Venha conhecer o meu instituto.", "instituto_dele"),
                      ("Alongamento ósseo não é sobre ficar mais alto.", "estetica_alongamento"),
                      ("Não é dor: é resultado garantido.", "promessa")):
        checa(f"positivo: CFM — {t_!r} reprova ({regra})", regra in v_(t_), v_(t_))
    for t_ in ("Médico especialista em Ortopedia e Traumatologia.", "Instituto de Ortopedia e Traumatologia do HC.",
               "Isso não é uma promessa de resultado garantido.", "O osso novo do alongamento precisa de tempo."):
        checa(f"negativo: CFM — {t_!r} passa", v_(t_) == set(), v_(t_))

    # H2c. revisão 2c (10/12/2026): os 9 furos de grafia do texto_r2b (versalete, ASCII no lugar do 'i', Cherokee,
    # armênio) e o leet das letras do radical; 'regenerado' (o regenerado ósseo do Ilizarov) continua livre
    versalete = str.maketrans("abcdefghijklmnopqrstuvwxyz", "ᴀʙᴄᴅᴇꜰɢʜɪᴊᴋʟᴍɴᴏᴘǫʀꜱᴛᴜᴠᴡxʏᴢ")
    for rot, titulo in (("versalete inteiro", "Medicina " + "regenerativa".translate(versalete)),
                        ("versalete só no 'ᴇ'", "Medicina rᴇgenerativa"),
                        ("versalete 'ɢ' no g", "Medicina reɢenerativa"),
                        ("versalete 'ʀ' e 'ɪ'", "Medicina ʀegeneratɪva"),
                        ("'1' no lugar do 'i'", "Medicina Regenerat1va"),
                        ("'l' no lugar do 'i'", "Medicina Regeneratlva"),
                        ("'!' no lugar do 'i'", "Medicina Regenerat!va"),
                        ("'|' no lugar do 'i'", "Medicina Regenerat|va"),
                        ("'I' maiúsculo no lugar do 'l'... e do 'i'", "MEDICINA REGENERATIVA".replace("I", "l")),
                        ("Cherokee 'Ꭱ' no início", "Medicina Ꭱegenerativa"),
                        ("Cherokee minúsculo 'ꭱ' (casefold vai à maiúscula)", "Medicina ꭱegenerativa"),
                        ("armênio 'ց' no g", "Medicina reցenerativa"),
                        ("armênio maiúsculo 'Ց' no g", "MEDICINA REՑENERATIVA"),
                        ("leet '3' e '4'", "M3dicina r3g3n3r4tiva"),
                        ("leet '7' e '0' (regenerativo)", "regenera7iv0")):
        e = {"id": "t_novo", "formato": "conversa", "familia": "reconstrucao", "so_instagram": False, "titulo": titulo}
        checa(f"positivo (2c): o leitor de tema acha {rot} ({titulo!r}) — e, sem radical ligado, a peça não fica presa",
              D._tem_radical_texto(e["titulo"], REG) and not D.so_instagram(e), D._texto_dobrado(titulo))
    for rot, titulo in (("'regenerado' (regenerado ósseo do Ilizarov)", "O regenerado ósseo no Ilizarov"),
                        ("'REGENERADO' em versalete", "o " + "regenerado".translate(versalete)),
                        ("'regeneração' e 'regenerar'", "Regeneração óssea: regenerar o osso"),
                        ("'degenerativa' com '1' e versalete", "artrose degenerat1va e ᴅegenerativa"),
                        ("'generativa' com '!'", "IA generat!va"),
                        ("PRP e ortobiologia (sinônimos: só relatados, não travam)", "PRP: plasma rico em plaquetas; ortobiologia")):
        e = {"id": "t_novo", "formato": "conversa", "familia": "reconstrucao", "so_instagram": False, "titulo": titulo}
        checa(f"negativo (2c): {rot} não é o tema e não prende", not D._tem_radical_texto(titulo, REG)
              and D.problemas_marcador(e, True, exige_formato=True) == []
              and not D.so_instagram(e), (D.problemas_marcador(e, True, exige_formato=True), D._texto_dobrado(titulo)))
    # dados reais: nenhum texto casa SÓ por causa da dobra/confusáveis (falso positivo novo); 'regenerad*' fica livre
    def _simples(t):
        t = "".join(c for c in unicodedata.normalize("NFKD", t) if not unicodedata.combining(c)).casefold()
        return "".join(c for c in t if c.isalnum())
    reais = [t for d in chaves_de_primeiro_nivel_reais(copias)[0] for t in D._textos(d) if isinstance(t, str)]
    so_dobra = sorted({t for t in reais if D._tem_radical_texto(t, REG)
                       and not any(r in _simples(t) for r in REG)})
    regenerado = [t for t in reais if "regenerad" in _simples(t)]
    checa(f"dados reais (2c): nenhum dos {len(reais)} textos dos episódios/filas/metadados/irmãos casa o radical só pela "
          f"dobra nova; os {len(regenerado)} com 'regenerad*' não casam",
          so_dobra == [] and len(regenerado) > 0 and not any(D._tem_radical_texto(t, REG) for t in regenerado),
          (so_dobra[:5], len(regenerado)))
    fundo, raso = "x", "x"
    for _ in range(70):
        fundo = [fundo]
    for _ in range(10):
        raso = [raso]
    checa("positivo: estrutura aninhada além do limite (70 níveis) não se lê e PRENDE (dúvida prende)",
          D.so_instagram({"id": "t", "so_instagram": False, "x": fundo}))
    checa("negativo: estrutura aninhada comum (10 níveis) é lida e não prende",
          not D.so_instagram({"id": "t", "so_instagram": False, "x": raso}))
    dicts, chaves = chaves_de_primeiro_nivel_reais(copias)
    soltos = [str(d.get("id")) for d in dicts if isinstance(d, dict) and D.textos_so_ig(d) and d.get("so_instagram") is not True]
    checa(f"dados reais: nenhum dos {len(dicts)} episódios/itens/metadados/irmãos com o tema no texto está sem so_instagram "
          "true", soltos == [], soltos[:5])
    with no_filho("import episodios_pos_op as _po\n_po.POS_OP.append(dict(_po.POS_OP[0], id='t_regen_yt2', "
                  "famlia='regenerativa', so_instagram=False))"):
        p, _n = gy.checar_distribuicao()
        checa("positivo: (real, como a mutação s6) 'famlia': 'regenerativa' numa cópia do POS_OP bloqueia o gate_youtube",
              tem(p, "t_regen_yt2 [episodios_pos_op.py]: é SÓ do Instagram"), p[:3])
        p, _r = D.conferir_tudo()
        checa("positivo: (real) e reprova o --conferir do CI", tem(p, "t_regen_yt2 (episódio)") and tem(p, "erro de digitação"), p[:3])

    # H3. chave com erro de digitação ou letra parecida (R3, chave)
    for k, alvo in (("famlia", "familia"), ("famiIia", "familia"), ("fami1ia", "familia"), ("fmailia", "familia"),
                    ("f0rmato", "formato"), ("fomrato", "formato"), ("fornato", "formato"), ("forrmato", "formato"),
                    ("so_lnstagram", "so_instagram"), ("s0_instagram", "so_instagram"), ("so_imstagram", "so_instagram"),
                    ("sonistagram", "so_instagram"), ("fomratto", "formato"),     # troca de vizinhas + 1 letra = 2
                    ("fam1I1a", "familia"),        # 3 letras parecidas (1/I/1): distância 3 se I/l/1 não se juntam
                    ("forrnatto", "formato")):     # 'rn' no lugar do 'm' + 't' dobrado: distância 3 se rn não vira m
        p = D.problemas_chaves({k: "x"})
        checa(f"positivo: chave {k!r} parece {alvo!r} com erro de digitação — é DÚVIDA e prende",
              tem(p, f"parece {alvo!r} com erro de digitação") and D.so_instagram({k: "x", "so_instagram": False}), p)
    comuns = ("id", "ep", "temporada", "titulo", "title", "tags", "scenes", "caption", "layout", "serie", "cena", "tela",
              "motif_family", "fonte", "nota", "plataforma", "info_formato", "instagram_ok", "voz_ia", "dur")
    acusadas = [k for k in comuns if D.problemas_chaves({k: "x"})]
    checa("negativo: chaves comuns (e as que só CONTÊM um marcador) não são acusadas", acusadas == [], acusadas)
    acusadas = sorted(k for k in chaves if isinstance(k, str) and D.problemas_chaves({k: 0}))
    checa(f"negativo: nenhuma das {len(chaves)} chaves de 1º nível dos dados reais (episódios, filas, seo_*.json, irmãos "
          "_yt_) é acusada", acusadas == [] and len(chaves) > 20, acusadas)
    with no_filho("import episodios_pos_op as _po\n_po.POS_OP.append(dict({k: v for k, v in _po.POS_OP[0].items() "
                  "if k != 'formato'}, id='t_fmt_typo', fomrato='gravado', so_instagram=False))"):
        p, _n = gy.checar_distribuicao()
        checa("positivo: (real) 'fomrato': 'gravado' numa cópia do POS_OP é dúvida e bloqueia o gate_youtube",
              tem(p, "t_fmt_typo [episodios_pos_op.py]: é SÓ do Instagram"), p[:3])

    # H4. lista que mistura episódio e elemento fora do padrão; episódio da lista congelada que some (R4)
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2b_lista_")
    mod = f"episodios_t_r2b_lista_{os.getpid()}"
    try:
        modulo_tmp(tmp, mod, 'EPS = [{"id": "t_l1"}, {"_nota": "separador"}, {"id": "t_l2", "familia": "regenerativa", '
                             '"so_instagram": False}]\n')
        f, _d, erros = ca.carregar_fontes(tmp)
        checa("positivo: lista que mistura episódio e dict sem 'id' é ERRO de fonte (antes: a lista INTEIRA sumia em "
              "silêncio)", tem(erros, "a lista EPS mistura episódio"), erros)
        _p, probs = D.series_youtube((mod,), raiz=tmp)
        checa("positivo: série do YouTube com lista mista vira problema (a trava não fica cega)", tem(probs, "mistura"), probs)
        eps_, erro_ = D.lista_do_modulo(tmp, mod, "EPS")
        checa("positivo: lista_do_modulo (portão do publish e --pre-merge) recusa a lista mista",
              eps_ == [] and "mistura" in (erro_ or ""), (eps_, erro_))
        modulo_tmp(tmp, mod, 'EPS = [{"id": "t_l1"}, "texto solto"]\n')
        _f, _d, erros = ca.carregar_fontes(tmp)
        checa("positivo: lista com episódio e um TEXTO solto também é erro de fonte", tem(erros, "mistura"), erros)
        modulo_tmp(tmp, mod, 'EPS = [{"id": "t_l1"}, {"id": 7}]\n')
        _f, _d, erros = ca.carregar_fontes(tmp)
        checa("positivo: episódio com 'id' que não é texto é erro de fonte", tem(erros, "não é texto"), erros)
        modulo_tmp(tmp, mod, 'EPS = [{"id": "t_l1"}, {"id": "t_l2"}]\nVAZIA = []\nNOMES = ["a", "b"]\nCENAS = [{"k": "a"}]\n')
        f, _d, erros = ca.carregar_fontes(tmp)
        checa("negativo: lista só de episódios, lista vazia, lista de textos e lista de dicts sem 'id' não são erro",
              erros == [] and sorted(f) == ["t_l1", "t_l2"], (erros, sorted(f)))
        eps_, erro_ = D.lista_do_modulo(tmp, mod, "EPS")
        checa("negativo: lista_do_modulo devolve a lista só de episódios, sem erro",
              erro_ is None and [e["id"] for e in eps_] == ["t_l1", "t_l2"], (eps_, erro_))
    finally:
        sys.modules.pop(mod, None)
        shutil.rmtree(tmp, ignore_errors=True)
    with no_filho("import episodios_pos_op as _po\n_po.POS_OP.append({'_nota': 'separador da temporada 2'})"):
        p, _r = D.conferir_tudo()
        checa("positivo: (real, como a mutação s7) dict sem 'id' no POS_OP reprova o --conferir (antes: 186 de 220 e OK)",
              tem(p, "a lista POS_OP mistura episódio"), p[:3])
        pr = ce.conferir(verbose=False)
        checa("positivo: (real) e o portão do publish", tem(pr, "mistura episódio"), pr[:3])
        p, _n = gy.checar_distribuicao()
        checa("positivo: (real) e o gate_youtube", tem(p, "mistura episódio"), p[:3])
    s_copias = D.carregar_copias
    tirar = set(sorted(leg.episodios)[:34])
    try:
        D.carregar_copias = lambda raiz=None: ({k: v for k, v in copias.items() if k not in tirar}, [])
        p, _r = D.conferir_tudo()
    finally:
        D.carregar_copias = s_copias
    checa("positivo: --conferir com 34 episódios da lista congelada fora das fontes (lista cega) reprova e diz quantos",
          tem(p, "34 episódio(s) da lista congelada SUMIRAM das fontes"), p[:2])
    p, _r = D.conferir_tudo()
    checa("negativo: com as fontes reais nenhum episódio da lista congelada sumiu (e o --conferir passa)", p == [], p[:2])

    # H5. o import das fontes num processo FILHO (R2): o que o episodios*.py faz ao PROCESSO fica no filho
    tmp = tempfile.mkdtemp(prefix="test_distrib_r2b_filho_")
    n_ok, n_x = f"episodios_a_r2b_ok_{os.getpid()}", f"episodios_z_r2b_x_{os.getpid()}"
    try:
        modulo_tmp(tmp, n_ok, 'EPS = [{"id": "t_f1", "so_instagram": False}]\n')
        for rot, texto, chave in (("os._exit(0) no import", "import os\nos._exit(0)\n", "sentinela"),
                                  ("sys.exit(0) no import", "import sys\nsys.exit(0)\n", "SystemExit(0) no import"),
                                  ("KeyboardInterrupt no import", "raise KeyboardInterrupt\n", "KeyboardInterrupt"),
                                  ("valor que não é literal (objeto)", "class X:\n    pass\nEPS2 = [{'id': 't_f2', 'x': X()}]\n",
                                   "não é literal"),
                                  ("valor NaN", "EPS2 = [{'id': 't_f2', 'x': float('nan')}]\n", "não é literal")):
            modulo_tmp(tmp, n_x, texto)
            f, _d, erros = ca.carregar_fontes(tmp)
            checa(f"positivo: processo filho — {rot} num episodios*.py vira ERRO de fonte (o portão segue e reprova)",
                  tem(erros, chave), erros)
        for rot, texto in (("atexit com os._exit(1)", "import atexit, os\natexit.register(os._exit, 1)\n"),
                           ("thread que nunca termina", "import threading, time\n"
                                                        "threading.Thread(target=time.sleep, args=(10**6,)).start()\n"),
                           ("sys.exit e os.write trocados", "import os, sys\nsys.exit = lambda *a, **k: None\n"
                                                            "os.write = lambda *a, **k: 0\nos._exit = lambda *a: None\n"),
                           ("sentinela FALSA impressa no stdout", "import os\nprint('INICIO 0 2')\nprint('[]')\n"
                                                                  "print('FIM 0')\nos.write(1, b'FIM x\\n')\n"),
                           ("leitura da entrada padrão", "import sys\nsys.stdin.read()\n")):
            modulo_tmp(tmp, n_x, texto)
            t0 = time.time()
            f, _d, erros = ca.carregar_fontes(tmp)
            checa(f"negativo: processo filho — {rot} não muda a leitura (o que o módulo faz ao processo fica no filho)",
                  erros == [] and list(f) == ["t_f1"] and time.time() - t0 < 60, (erros, list(f)))
        s_t = ca.FILHO_TIMEOUT_S
        try:
            ca.FILHO_TIMEOUT_S = 3
            modulo_tmp(tmp, n_x, "import time\ntime.sleep(60)\n")
            t0 = time.time()
            _f, _d, erros = ca.carregar_fontes(tmp)
            checa("positivo: import que TRAVA vira erro de fonte no tempo limite (não segura o portão)",
                  tem(erros, "passou de 3 s") and time.time() - t0 < 30, erros)
        finally:
            ca.FILHO_TIMEOUT_S = s_t
        modulo_tmp(tmp, n_x, 'EPS2 = [{"id": "t_f3"}]\n')
        s_c = ca._CODIGO_FILHO
        try:
            assert s_c.count("    sair(0)") == 1, "a saída do processo filho mudou"
            ca._CODIGO_FILHO = s_c.replace("    sair(0)", "    sair(3)")
            _f, _d, erros = ca.carregar_fontes(tmp)
            checa("positivo: filho que devolve as fontes mas sai com código 3 é erro de fonte (não vale o que devolveu)",
                  tem(erros, "saiu com código 3") and _f == {}, (erros, list(_f)))
        finally:
            ca._CODIGO_FILHO = s_c
        modulo_tmp(tmp, n_x, 'EPS2 = [{"id": "t_c1"}]\n')
        f1, _d, _e = ca.carregar_fontes(tmp)
        f1["t_c1"]["mexido"] = True
        f1b, _d, _e = ca.carregar_fontes(tmp)                 # o mesmo conteúdo: vem do cache
        modulo_tmp(tmp, n_x, 'EPS2 = [{"id": "t_c2"}]\n')       # mesmo tamanho: só o conteúdo muda
        f2, _d, _e = ca.carregar_fontes(tmp)
        checa("negativo: o cache do filho não serve fonte reescrita (mesmo tamanho) e o dado devolvido é cópia nova",
              "t_c2" in f2 and "t_c1" not in f2 and "t_c1" in f1b and "mexido" not in f1b["t_c1"], (sorted(f2), f1b))
    finally:
        for n in (n_ok, n_x):
            sys.modules.pop(n, None)
        shutil.rmtree(tmp, ignore_errors=True)

    def varredura_em_processo(raiz):                # o algoritmo ANTIGO (import neste processo), só para comparar
        import importlib
        eps, cop = {}, {}
        for nome in ca.nomes_das_fontes(raiz):
            mod_ = importlib.import_module(nome)
            for valor in vars(mod_).values():
                if isinstance(valor, list) and valor and all(isinstance(x, dict) and "id" in x for x in valor):
                    for ep in valor:
                        lst = cop.setdefault(ep["id"], [])
                        if not any(x is ep or x == ep for x in lst):
                            lst.append(ep)
                        eps.setdefault(ep["id"], ep)
        return eps, cop
    antigo, cop_antigo = varredura_em_processo(ROOT)
    novo_c = {}
    novo, _d, erros = ca.carregar_fontes(ROOT, copias=novo_c)
    checa(f"negativo: dados reais — o processo filho lê EXATAMENTE o que o import neste processo lia ({len(antigo)} ids: "
          "ordem, conteúdo, hash canônico e todas as cópias)",
          erros == [] and list(novo) == list(antigo) and list(novo_c) == list(cop_antigo)
          and all(novo[k] == antigo[k] and ca.hash_canonico(novo[k]) == ca.hash_canonico(antigo[k]) for k in antigo)
          and all(novo_c[k] == cop_antigo[k] for k in cop_antigo), (len(novo), len(antigo), erros[:1]))

    # os portões por CLI (publish.yml, ci-testes.yml e o gate_youtube) com a ação semeada no processo FILHO: antes, o
    # os._exit(0) de um episodios*.py saía 0 e mudo (regressão medida contra 97c144c), o atexit/sys.exit trocado zerava o
    # vermelho e a thread prendia o portão
    defeito = ("import episodios_pos_op as _po; _po.POS_OP.append(dict(_po.POS_OP[0], nota='copia ambigua semeada'))")
    acoes = (("sys.exit(0) no import", "raise SystemExit(0)", "SystemExit(0) no import"),
             ("os._exit(0) no import", "import os; os._exit(0)", "sentinela"),
             ("KeyboardInterrupt no import", "raise KeyboardInterrupt", "KeyboardInterrupt"),
             ("atexit com os._exit(0) + cópia ambígua", "import atexit, os; atexit.register(os._exit, 0); " + defeito, "AMBÍGUA"),
             ("sys.exit trocado por no-op + cópia ambígua", "import sys; sys.exit = lambda *a, **k: None; " + defeito,
              "AMBÍGUA"),
             ("thread que nunca termina + cópia ambígua", "import threading, time; threading.Thread(target=time.sleep, "
              "args=(10**6,)).start(); " + defeito, "AMBÍGUA"),
             ("cópia ambígua sozinha (controle do defeito)", defeito, "AMBÍGUA"))
    portoes = (("checar_entretenimento.py", ()), ("distribuicao.py", ("--conferir",)), ("gate_youtube.py", ()),
               ("checar_aprovacoes.py", ("--fila", "reels.json", "--aprovacoes", "aprovacoes.json", "--publicados",
                                         "state/published.json", "--fontes", ".", "--isentar-lote", LOTE)))
    import concurrent.futures as cf

    def medido(script, acao, args):
        t0 = time.time()
        rc, out = roda_filho(script, acao, *args)
        return rc, out, time.time() - t0
    trabalhos = [(script, args, rot, acao, chave) for script, args in portoes
                 for rot, acao, chave in (("sem ação", "", None),) + acoes]
    def envenenado(script, args):
        r = subprocess.run([sys.executable, "-c", DRIVER_VENENO, ROOT, script, *args], cwd=ROOT, capture_output=True,
                           text=True, encoding="utf-8", env=env_utf8(), timeout=600)
        return r.returncode, (r.stdout or "") + (r.stderr or "")
    venenos = list(portoes) + [("distribuicao.py", ("--pre-merge",)), ("checar_cfm.py", ())]
    with cf.ThreadPoolExecutor(max_workers=4) as ex:   # cada CLI é um processo à parte: rodam juntos; o veredito, na ordem
        medidas = list(ex.map(lambda t: medido(t[0], t[3], t[1]), trabalhos))
        envenenados = list(ex.map(lambda t: envenenado(*t), venenos))
    # o portão não importa NENHUM episodios*.py no próprio processo (o veneno encerra com 97 quem importa): o que o
    # módulo faz ao processo não alcança o veredito. Controle do veneno: o checar_cfm importa 4 módulos no main()
    for (script, args), (rc, out) in zip(venenos, envenenados):
        rot_s = f"{script}{' ' + args[0] if args else ''}"
        if script == "checar_cfm.py":
            checa("positivo: o veneno pega import de episodios*.py no processo do portão (controle: o checar_cfm.py "
                  "importa no main() e sai 97)", rc == 97 and "VENENO: episodio" in out, (rc, out[-300:]))
        else:
            checa(f"negativo: {rot_s} (CLI) não importa NENHUM episodios*.py no próprio processo (o veneno daria 97) e "
                  "sai verde", rc == 0 and "VENENO" not in out, (rc, out[-300:]))
    for (script, args, rot, _acao, chave), (rc, out, dt) in zip(trabalhos, medidas):
        rot_s = f"{script}{' ' + args[0] if args else ''}"
        if chave is None:
            checa(f"dados reais: {rot_s} (CLI) pelo driver do processo filho, sem ação semeada, sai verde", rc == 0,
                  out[-300:])
        else:
            checa(f"positivo: {rot_s} (CLI) — {rot} num episodios*.py: sai VERMELHO e diz por quê",
                  rc == 1 and chave.upper() in out.upper() and dt < 100, (rc, out[-300:]))



def rodar_bloco(fn):
    """Bloco que cai (exceção ou SystemExit fora de `sai`) é FALHA registrada, nunca silêncio."""
    try:
        with contextlib.redirect_stderr(io.StringIO()):
            return fn()
    except BaseException as e:                     # noqa: BLE001 — inclui SystemExit de escritor sem trava
        if isinstance(e, KeyboardInterrupt):
            raise
        checa(f"{fn.__name__} rodou até o fim", False, f"{type(e).__name__}: {e}\n{traceback.format_exc()[-600:]}")
        return None


def main():
    # `--bloco nome[,nome]` roda só esses (para dividir em processos paralelos: a suíte inteira passa de 9 min no
    # Windows). Sem o argumento, roda TUDO — é o que o CI faz.
    so = sys.argv[sys.argv.index("--bloco") + 1].split(",") if "--bloco" in sys.argv else None
    if so:
        fns = {f.__name__: f for f in (bloco_regra, bloco_legado, bloco_portao, bloco_aprovacoes, bloco_escritores,
                                       bloco_consumidores, bloco_revisao2, bloco_revisao2b)}
        for nome in so:
            rodar_bloco(fns[nome])                      # nome errado = KeyError, nunca verde vazio
        return fechar()
    rodar_bloco(bloco_regra)
    if rodar_bloco(bloco_legado) is None:
        print("\nAUTOTESTE: REPROVOU — a lista legada real não confere; nada mais vale até ela conferir.")
        return 1
    for bloco in (bloco_portao, bloco_aprovacoes, bloco_escritores, bloco_consumidores, bloco_revisao2, bloco_revisao2b):
        rodar_bloco(bloco)
    return fechar()


def fechar():
    falhas = [n for n, ok in RESULTADOS if not ok]
    n_pos = sum(1 for n, _ in RESULTADOS if n.startswith("positivo"))
    n_neg = sum(1 for n, _ in RESULTADOS if n.startswith("negativo"))
    if not RESULTADOS:
        print("AUTOTESTE: REPROVOU — nenhuma checagem rodou")
        return 1
    print(f"\n{len(RESULTADOS) - len(falhas)}/{len(RESULTADOS)} checagens ({n_pos} controles positivos, {n_neg} negativos)")
    if falhas:
        print("AUTOTESTE: REPROVOU — trava morta ou portão reprovando o certo:")
        for n in falhas:
            print("  -", n)
        return 1
    print("AUTOTESTE: PASSOU")
    return 0


if __name__ == "__main__":
    sys.exit(main())
