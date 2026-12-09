# -*- coding: utf-8 -*-
"""
test_distribuicao.py — autoteste da TRAVA SÓ-INSTAGRAM (09/12/2026; decisão do Dr. de 08/12/2026, p1796784743445:
a frente REGENERATIVA e o ROSTO GRAVADO entram SÓ no Instagram). Offline e sem skia/numpy: roda no runner leve do CI.

Trava que nunca reprovou não vale: cada uma tem controle POSITIVO (o defeito semeado TEM de reprovar, com a mensagem
DA trava — não "algum problema") e NEGATIVO (o certo TEM de passar).
  A. a regra (distribuicao.py): rosto gravado / regenerativa sem marcador reprova — com a grafia trocada também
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
Teste de mutação (09/12/2026): 74 mutações, cada uma desliga UMA trava ou reabre um furo da revisão; as 74 derrubam
este arquivo (ver o rodapé do commit).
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
    checa("positivo: item NOVO regenerativa com so_instagram false reprova",
          tem(pm({"formato": "como_funciona", "familia": "regenerativa", "so_instagram": False}, True, True),
              "familia 'regenerativa' exige so_instagram: true"))
    checa("positivo: item LEGADO virado regenerativa sem marcador reprova (a exigência vale até para legado)",
          tem(pm({"familia": "regenerativa"}, False), "exige so_instagram: true"))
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
        checa(f"positivo: familia {fam!r} com so_instagram false reprova (normalizada, pelo radical)",
              tem(pm({"formato": "carrossel", "familia": fam, "so_instagram": False}, True, True),
                  "exige so_instagram: true"))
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
    checa("negativo: todos os formatos e famílias da fila real estão na lista fechada",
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
    rw = {"id": "e_leg", "scenes": ["Peça nova: medicina regenerativa, rosto gravado do Dr."]}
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
    checa("positivo: episódio regenerativa e item LEGADO sem marcador reprova",
          tem(piv({"id": "t"}, {"familia": "regenerativa"}, False), "não afrouxa"))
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
    pr = ce.conferir(verbose=False)
    checa(f"negativo: fila REAL passa — {len(reels)} reels ({pend_r} pendentes) + {len(posts)} posts ({pend_p} pendentes)",
          pr == [], pr[:3])
    lam = {"id": "t_lamina_nova", "video": "reels/t.mp4", "caption": "x", "voz_ia": False}
    pr = ce.conferir(reels=reels + [lam], verbose=False)
    checa("positivo: lâmina NOVA (sem formato) na fila real reprova — o pulo de lâmina antiga é só do legado",
          tem(pr, "t_lamina_nova: id NOVO sem `formato`"), pr[:3])
    rosto = {"id": "t_rosto_gravado", "formato": "gravado", "so_instagram": False, "video": "reels/t.mp4",
             "caption": "x", "voz_ia": False}
    pr = ce.conferir(reels=reels + [rosto], verbose=False)
    checa("positivo: rosto gravado com so_instagram false na fila real reprova",
          tem(pr, "t_rosto_gravado: distribuição (fila): formato 'gravado' exige so_instagram: true"), pr[:3])

    # item LEGADO virado regenerativa: uma lâmina pendente REAL, se houver; senão uma sintética (a fila do dia pode não
    # ter lâmina pendente — o controle não pode depender disso; revisão 09/12/2026)
    legado_pend = next((r for r in reels if r["id"] not in publicados and not r.get("formato")), None)
    if legado_pend is not None:
        pr = ce.conferir(reels=[dict(r, familia="regenerativa") if r is legado_pend else r for r in reels], verbose=False)
        alvo = legado_pend["id"]
        kw = {}
    else:
        alvo = "t_lamina_legada"
        kw = dict(legado=legado_mais(leg, reels={alvo}))
        pr = ce.conferir(reels=reels + [{"id": alvo, "caption": "x", "voz_ia": False, "familia": "regenerativa"}],
                         verbose=False, **kw)
    checa(f"positivo: item LEGADO ({alvo}) virado regenerativa sem marcador reprova",
          tem(pr, f"{alvo}: distribuição (fila): familia 'regenerativa' exige"), pr[:3])

    post = {"id": "t_post_regen", "formato": "carrossel", "familia": "regenerativa", "images": ["images/t.jpg"],
            "caption": "x"}
    pr = ce.conferir(posts=posts + [post], verbose=False)
    checa("positivo: post NOVO regenerativa sem marcador reprova no MESMO portão do publish",
          tem(pr, "t_post_regen (posts.json): id NOVO sem `so_instagram`") and tem(pr, "t_post_regen (posts.json): familia"),
          pr[:3])
    pr = ce.conferir(posts=posts + [dict(post, so_instagram=True)], verbose=False)
    checa("negativo: post NOVO regenerativa com so_instagram true passa", pr == [], pr[:3])
    pr = ce.conferir(posts=posts + [dict(post, familia="Regenerativa ", so_instagram=False)], verbose=False)
    checa("positivo: post NOVO com familia 'Regenerativa ' (grafia trocada) e so_instagram false reprova",
          tem(pr, "t_post_regen (posts.json): familia 'Regenerativa ' exige so_instagram: true"), pr[:3])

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
          pr == [], pr[:3])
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
          "não derruba o publish", pr == [], pr[:3])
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
    checa("negativo: as fontes reais (todas as cópias) passam", pr == [], pr[:3])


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
    checa("negativo: o passo do publish.yml (checar_aprovacoes … --isentar-lote LEGADO-PRE-GATE) passa com a fila real",
          r.returncode == 0, ultima(r))
    tmp = tempfile.mkdtemp(prefix="test_distrib_aprov_")
    try:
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
        m = sai(anexar.entrada, dict(copy.deepcopy(cf), id="t_anexar_regen", familia="regenerativa", so_instagram=False))
        checa("positivo: animado/anexar recusa regenerativa com so_instagram false", m and "exige so_instagram: true" in m, m)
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
                          {"formato": "carrossel", "familia": "regenerativa", "so_instagram": False})]
            m = sai(run)
            checa(f"positivo: {nome} recusa post NOVO regenerativa com so_instagram false",
                  m and "exige so_instagram: true" in m and not slides, m)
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
import gate_youtube as gy
gy.checar_distribuicao = lambda *a, **k: (["t_semeado [seo_t.json]: é SÓ do Instagram (semeado pelo teste)"], 1)
sys.argv = ["gate_youtube.py"] + sys.argv[2:]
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
        ("positivo: variante do YouTube aborta familia 'regenerativa'",
         dict(copy.deepcopy(cf), id="t_yt_regen", familia="regenerativa", so_instagram=False), 3, "familia 'regenerativa'"),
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
    probs, n = gy.checar_distribuicao()
    checa(f"negativo: gate_youtube — as {n} peças reais do caminho YouTube (séries + seo_*.json + _yt_ + filas) passam",
          probs == [] and n > 0, probs[:3])
    tmp = tempfile.mkdtemp(prefix="test_distrib_yt_")
    try:
        os.makedirs(os.path.join(tmp, "reels"))
        escreve(tmp, "seo_t.json", {"t_seo_regen": {"title": "x", "familia": "regenerativa"},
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
        checa("positivo: gate_youtube reprova metadado seo_*.json de peça regenerativa", tem(probs, "t_seo_regen [seo_t.json]"), probs)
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
        rw = dict(copy.deepcopy(po0), scenes=[{"vo": "Peça nova: medicina regenerativa, rosto gravado do Dr."}])
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes={po0["id"]: [rw]}, legado=leg, filas={},
                                           ids_series={po0["id"]: [("episodios_pos_op.py", rw)]})
        checa(f"positivo: gate_youtube — episódio LEGADO de série ({po0['id']}) reescrito no lugar sem marcador reprova",
              tem(probs, f"{po0['id']} [episodios_pos_op.py]: peça NOVA (episódio legado REESCRITO"), probs)
        for k, v in (("familia", "Regenerativa"), ("formato", "video_gravado")):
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

    # os casos do achado, com os dados REAIS em memória (o POS_OP real ganha uma cópia e volta ao que era)
    import episodios_pos_op as PO
    import episodios_alongamento as AL
    import checar_entretenimento as ce
    n0 = len(PO.POS_OP)
    outro = next((e["id"] for e in AL.ALONGAMENTO if e["id"] == "discrepancia_membro"), AL.ALONGAMENTO[0]["id"])
    try:
        PO.POS_OP.append(dict(PO.POS_OP[0], id=outro, familia="regenerativa", formato="gravado", so_instagram=True))
        probs, _n = gy.checar_distribuicao()
        checa(f"positivo: (real) cópia só-do-IG no POS_OP com o id de um episódio do ALONGAMENTO ({outro}) reprova no "
              "gate_youtube", tem(probs, f"{outro} [") and tem(probs, "SÓ do Instagram"), probs[:3])
        pr = ce.conferir(verbose=False)
        checa("positivo: (real) a mesma cópia ambígua reprova no portão do publish", tem(pr, f"{outro}: distribuição: fonte AMBÍGUA"),
              pr[:3])
        p, _r = D.conferir_tudo()
        checa("positivo: (real) e no `distribuicao.py --conferir` do CI", tem(p, f"{outro}: (episódio): fonte AMBÍGUA"), p[:3])
        del PO.POS_OP[n0:]
        PO.POS_OP.append(dict(PO.POS_OP[1], so_instagram=True))
        probs, _n = gy.checar_distribuicao()
        checa(f"positivo: (real) id repetido DENTRO do POS_OP ({PO.POS_OP[1]['id']}) com a 2ª cópia só-do-IG reprova",
              tem(probs, f"{PO.POS_OP[1]['id']} [") and tem(probs, "SÓ do Instagram"), probs[:3])
        del PO.POS_OP[n0:]
        PO.POS_OP.append(dict({k: v for k, v in PO.POS_OP[0].items() if k != "so_instagram"}, id=y))
        probs, _n = gy.checar_distribuicao()
        checa(f"positivo: (real) episódio NOVO no POS_OP com id que só era legado como post ({y}) e sem so_instagram reprova",
              tem(probs, f"{y} [episodios_pos_op.py]: id NOVO sem so_instagram"), probs[:3])
        p, _r = D.conferir_tudo()
        checa(f"positivo: (real) e no CI ({y} sem so_instagram)", tem(p, f"{y} (episódio): id NOVO sem `so_instagram`"), p[:3])
    finally:
        del PO.POS_OP[n0:]
    probs, _n = gy.checar_distribuicao()
    checa("negativo: POS_OP restaurado, gate_youtube real volta a passar", probs == [], probs[:3])

    r = subprocess.run([sys.executable, "gate_youtube.py"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                       env=env_utf8())
    checa("negativo: gate_youtube.py (CLI) com os dados reais sai verde", r.returncode == 0 and "PASS" in r.stdout, ultima(r))
    um_id = sorted(carregar("seo_episodios.json"))[0]
    for filtro in ([], [um_id]):
        r = subprocess.run([sys.executable, "-c", DRIVER_GATE_YT, ROOT] + filtro, cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", env=env_utf8())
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
        m = sai(D.exigir_episodio_para_render, dict(copy.deepcopy(e_pnc), id="t_render_regen", familia="regenerativa",
                                                    so_instagram=False), "teste")
        checa("positivo: render recusa regenerativa com so_instagram false", m and "exige so_instagram: true" in m, m)
    for rel in ("gerar_reel_voz.py", "gerar_reel_narrativo.py"):
        fn = funcao(rel, "main")
        prox = proximo_apos(fn.body, "epi = get(ep_id)") if fn else ""
        checa(f"{rel}: a trava é o comando LOGO DEPOIS de obter o episódio (antes da 1ª voz/quadro)",
              prox.startswith("D.exigir_episodio_para_render(epi"), prox)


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
    rodar_bloco(bloco_regra)
    if rodar_bloco(bloco_legado) is None:
        print("\nAUTOTESTE: REPROVOU — a lista legada real não confere; nada mais vale até ela conferir.")
        return 1
    for bloco in (bloco_portao, bloco_aprovacoes, bloco_escritores, bloco_consumidores):
        rodar_bloco(bloco)
    falhas = [n for n, ok in RESULTADOS if not ok]
    n_pos = sum(1 for n, _ in RESULTADOS if n.startswith("positivo"))
    n_neg = sum(1 for n, _ in RESULTADOS if n.startswith("negativo"))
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
