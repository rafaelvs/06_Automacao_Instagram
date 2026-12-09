# -*- coding: utf-8 -*-
"""
test_distribuicao.py — autoteste da TRAVA SÓ-INSTAGRAM (09/12/2026; decisão do Dr. de 08/12/2026, p1796784743445:
a frente REGENERATIVA e o ROSTO GRAVADO entram SÓ no Instagram). Offline e sem skia/numpy: roda no runner leve do CI.

Trava que nunca reprovou não vale: cada uma tem controle POSITIVO (o defeito semeado TEM de reprovar, com a mensagem
DA trava — não "algum problema") e NEGATIVO (o certo TEM de passar).
  A. a regra (distribuicao.py): rosto gravado / regenerativa sem marcador reprova; id novo sem so_instagram ou sem
     formato reprova; não booleano reprova; legado passa; a fila não afrouxa o episódio.
  B. lista legada congelada: a real confere com SHA256_LEGADO; com UM id acrescentado reprova pelo hash — e os
     portões, os escritores e a variante do YouTube caem junto; fora de ordem/sem lote/ausente reprova; CRLF passa.
  C. portão do publish (checar_entretenimento.conferir): fila REAL (pendentes e publicados) + posts + episódios passa;
     lâmina nova, rosto gravado sem true, post novo sem marcador e episódio novo sem so_instagram reprovam.
  D. checar_aprovacoes: id novo posto no lote congelado LEGADO-PRE-GATE reprova (função e CLI do publish.yml).
  E. escritores: animado/anexar COPIA familia/so_instagram do episódio e recusa marcador ruim antes de tocar em disco;
     anexar_lote_julho, publicar_narrativos, gerar_reels e reels_batch recusam id novo ANTES do render, sem mexer na
     fila, e o id LEGADO que volta à fila sai com o marcador COPIADO do episódio.
  F. consumidores fora do IG: a variante do YouTube aborta logo depois de obter o episódio só-do-IG (e deixa passar o
     que pode sair); gate_youtube reprova id só-do-IG em seo_*.json, irmão _yt_ e séries de episódios (o CLI fica
     vermelho com e sem filtro de ids); dados reais passam.
Teste de mutação (09/12/2026): 37 mutações, cada uma desligando UMA trava (regra, lista congelada, portão, lote
congelado, os 5 escritores, variante e gate do YouTube) — as 37 derrubaram este arquivo (exit 1).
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
          tem(pm({"formato": "x", "so_instagram": "true"}, True, True), "booleano"))
    checa("positivo: so_instagram 1 (inteiro) não é booleano",
          tem(pm({"formato": "x", "so_instagram": 1}, True, True), "booleano"))
    checa("negativo: item LEGADO sem marcador (lâmina antiga) passa", pm({"id": "reel01", "caption": "x"}, False, True) == [])
    checa("negativo: item NOVO completo (formato + so_instagram false) passa",
          pm({"formato": "como_funciona", "so_instagram": False}, True, True) == [])
    checa("negativo: rosto gravado com so_instagram true passa", pm({"formato": "gravado", "so_instagram": True}, True, True) == [])
    checa("negativo: regenerativa com so_instagram true passa",
          pm({"formato": "como_funciona", "familia": "regenerativa", "so_instagram": True}, True, True) == [])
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
    checa("negativo: marcador_do_episodio não inventa valor (episódio legado sem os campos -> {})",
          D.marcador_do_episodio({"id": "x", "caption": "y"}) == {})
    leg = D.Legado(reels={"velho"})
    checa("positivo: consumidor fora do IG — id NOVO sem episódio não sai",
          "sem episódio" in (D.motivo_fora_do_instagram("novo", None, leg) or ""))
    checa("positivo: consumidor fora do IG — irmão/metadado com so_instagram true prende a peça",
          "SÓ do Instagram" in (D.motivo_fora_do_instagram("velho", {"id": "velho"}, leg, extras=[{"so_instagram": True}]) or ""))
    checa("positivo: consumidor fora do IG — so_instagram não booleano ('sim') prende a peça (dúvida prende)",
          "não booleano" in (D.motivo_fora_do_instagram("velho", {"id": "velho", "so_instagram": "sim"}, leg) or ""))
    checa("negativo: consumidor fora do IG — legado sem marcador sai; novo com so_instagram false sai",
          D.motivo_fora_do_instagram("velho", {"id": "velho"}, leg) is None
          and D.motivo_fora_do_instagram("novo", {"id": "novo", "so_instagram": False}, leg) is None)


# ------------------------------------------------------------------ B. lista legada congelada
def bloco_legado():
    print("\nB) lista legada congelada (distribuicao_legado.json + distribuicao.SHA256_LEGADO)")
    m = erro_legado(None)
    if not checa("negativo: a lista REAL do repo confere com a constante do código", m is None, m):
        return None
    leg = D.carregar_legado()
    print(f"    legado congelado: {len(leg.reels)} reels, {len(leg.posts)} posts, {len(leg.episodios)} episódios "
          f"({len(leg)} na união); lote LEGADO-PRE-GATE: {len(leg.lote_legado_pre_gate)}")
    tmp = tempfile.mkdtemp(prefix="test_distrib_legado_")
    salvo = D.ARQ_LEGADO
    try:
        obj = ler_json(D.ARQ_LEGADO)
        adult = escreve(tmp, "distribuicao_legado.json", dict(obj, reels=sorted(set(obj["reels"]) | {"t_id_contrabandeado"})))
        m = erro_legado(adult)
        checa("positivo: lista legada com UM id acrescentado reprova pelo hash", m and "ADULTERADO" in m, m)
        with open(adult, "rb") as f:
            sha_adult = D.sha256_conteudo(f.read())
        checa("negativo: o mesmo arquivo carrega se a CONSTANTE mudar — a trava é a constante no código",
              erro_legado(adult, sha_adult) is None)
        with open(D.ARQ_LEGADO, "rb") as f:
            bruto = f.read().replace(b"\r\n", b"\n")
        crlf = os.path.join(tmp, "crlf.json")
        with open(crlf, "wb") as f:
            f.write(bruto.replace(b"\n", b"\r\n"))
        checa("negativo: a lista real com CRLF (checkout Windows) confere", erro_legado(crlf) is None)
        desord = escreve(tmp, "desordenado.json", dict(obj, posts=list(reversed(obj["posts"]))))
        with open(desord, "rb") as f:
            m = erro_legado(desord, D.sha256_conteudo(f.read()))
        checa("positivo: lista fora de ordem reprova (formato estável, ordenado)", m and "ORDENADA" in m, m)
        sem_lote = escreve(tmp, "sem_lote.json", {k: v for k, v in obj.items() if k != "lote_legado_pre_gate"})
        with open(sem_lote, "rb") as f:
            m = erro_legado(sem_lote, D.sha256_conteudo(f.read()))
        checa("positivo: lista sem o lote LEGADO-PRE-GATE reprova", m and "lote_legado_pre_gate" in m, m)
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
        isentos, probs, _ = ca.ids_isentos(carregar("aprovacoes.json"), [D.LOTE_LEGADO_PRE_GATE])
        checa("positivo: com a lista adulterada o checar_aprovacoes não isenta nada do LEGADO-PRE-GATE e reprova",
              tem(probs, "ADULTERADO") and not isentos, probs[:2])
        probs, _n = gy.checar_distribuicao()
        checa("positivo: com a lista adulterada o gate_youtube reprova", tem(probs, "ADULTERADO"), probs[:2])
        m = sai(D.exigir_item_da_fila, {"id": "t", "formato": "como_funciona", "so_instagram": False})
        checa("positivo: com a lista adulterada o escritor da fila aborta", m and "ADULTERADO" in m, m)
        m = sai(D.recusar_fora_do_instagram, cf_real(), "YouTube")
        checa("positivo: com a lista adulterada a variante do YouTube aborta", m and "ADULTERADO" in m, m)
    finally:
        D.ARQ_LEGADO = salvo
        shutil.rmtree(tmp, ignore_errors=True)
    return leg


# ------------------------------------------------------------------ C. portão do publish (fila real)
def bloco_portao():
    print("\nC) portão do publish.yml (checar_entretenimento.conferir) com a fila REAL")
    import checar_entretenimento as ce
    reels, posts = carregar("reels.json"), carregar("posts.json")
    publicados = {e["id"] if isinstance(e, dict) else e for e in carregar("state/published.json")["published"]}
    pend_r = sum(1 for r in reels if r["id"] not in publicados)
    pend_p = sum(1 for p in posts if p["id"] not in publicados)
    pr = ce.conferir(verbose=False)
    checa(f"negativo: fila REAL passa — {len(reels)} reels ({pend_r} pendentes) + {len(posts)} posts ({pend_p} pendentes) "
          "+ todos os episódios", pr == [], pr[:3])
    lam = {"id": "t_lamina_nova", "video": "reels/t.mp4", "caption": "x", "voz_ia": False}
    pr = ce.conferir(reels=reels + [lam], verbose=False)
    checa("positivo: lâmina NOVA (sem formato) na fila real reprova — o pulo de lâmina antiga é só do legado",
          tem(pr, "t_lamina_nova: id NOVO sem `formato`"), pr[:3])
    rosto = {"id": "t_rosto_gravado", "formato": "gravado", "so_instagram": False, "video": "reels/t.mp4",
             "caption": "x", "voz_ia": False}
    pr = ce.conferir(reels=reels + [rosto], verbose=False)
    checa("positivo: rosto gravado com so_instagram false na fila real reprova",
          tem(pr, "t_rosto_gravado: distribuição (fila): formato 'gravado' exige so_instagram: true"), pr[:3])
    legado_pend = next(r for r in reels if r["id"] not in publicados and not r.get("formato"))
    pr = ce.conferir(reels=[dict(r, familia="regenerativa") if r is legado_pend else r for r in reels], verbose=False)
    checa(f"positivo: item LEGADO pendente ({legado_pend['id']}) virado regenerativa sem marcador reprova",
          tem(pr, f"{legado_pend['id']}: distribuição (fila): familia 'regenerativa' exige"), pr[:3])
    post = {"id": "t_post_regen", "formato": "carrossel", "familia": "regenerativa", "images": ["images/t.jpg"],
            "caption": "x"}
    pr = ce.conferir(posts=posts + [post], verbose=False)
    checa("positivo: post NOVO regenerativa sem marcador reprova no MESMO portão do publish",
          tem(pr, "t_post_regen (posts.json): id NOVO sem `so_instagram`") and tem(pr, "t_post_regen (posts.json): familia"),
          pr[:3])
    pr = ce.conferir(posts=posts + [dict(post, so_instagram=True)], verbose=False)
    checa("negativo: post NOVO regenerativa com so_instagram true passa", pr == [], pr[:3])
    cf = cf_real()
    p = ce.checar_episodio(dict(copy.deepcopy(cf), id="t_ep_novo"))
    checa("positivo: episódio NOVO sem so_instagram reprova no checar_episodio (o render chama antes do 1º quadro)",
          tem(p, "distribuição (episódio): id NOVO sem `so_instagram`"), p)
    p = ce.checar_episodio(dict(copy.deepcopy(cf), id="t_ep_gravado", formato="gravado", so_instagram=False))
    checa("positivo: episódio de formato gravado com so_instagram false reprova (mesmo com o formato ainda desconhecido)",
          tem(p, "formato 'gravado' exige so_instagram: true"), p)
    p = ce.checar_episodio(dict(copy.deepcopy(cf), id="t_ep_novo", so_instagram=False))
    checa("negativo: episódio NOVO com so_instagram false passa no checar_episodio", p == [], p)
    p = ce.checar_episodio(cf)
    checa("negativo: episódio LEGADO real passa no checar_episodio", p == [], p)
    with open(os.path.join(ROOT, "animado", "render.py"), encoding="utf-8") as f:
        arv = ast.parse(f.read())
    portao = next(n for n in arv.body if isinstance(n, ast.FunctionDef) and n.name == "portao_cfm")
    chama = [n for n in ast.walk(portao) if isinstance(n, ast.Call)
             and "checar_episodio" in (getattr(n.func, "id", ""), getattr(n.func, "attr", ""))]
    checa("o render (animado/render.portao_cfm) passa pelo checar_episodio antes de desenhar", bool(chama))
    # item LEGADO de OUTRA série (o episódio não está em episodios_entretenimento): a fila não afrouxa o episódio
    from checar_aprovacoes import carregar_fontes
    fontes, _dup, _err = carregar_fontes(ROOT)
    por_id = {e["id"] for e in episodios_reais()}
    alvo = next((r for r in reels if r["id"] in fontes and r["id"] not in por_id), None)
    if checa("há item da fila com episódio em outra série (controle abaixo não é vazio)", alvo is not None):
        f2 = dict(fontes)
        f2[alvo["id"]] = dict(fontes[alvo["id"]], so_instagram=True)
        pr = ce.conferir(fontes=f2, verbose=False)
        checa(f"positivo: episódio de outra série ({alvo['id']}) marcado só-do-IG e item da fila sem true reprova",
              tem(pr, f"{alvo['id']}: distribuição (fila): o episódio é SÓ do Instagram"), pr[:3])
        pr = ce.conferir(fontes=fontes, verbose=False)
        checa("negativo: as mesmas fontes sem a marca passam", pr == [], pr[:3])
    pr = ce.conferir(fontes=dict(fontes, t_ep_outra_serie={"id": "t_ep_outra_serie", "serie": "x"}), verbose=False)
    checa("positivo: episódio NOVO de OUTRA série (fora de episodios_entretenimento) sem so_instagram reprova no publish",
          tem(pr, "t_ep_outra_serie (episódio): id NOVO sem `so_instagram`"), pr[:3])
    pr = ce.conferir(fontes=dict(fontes, t_ep_outra_serie={"id": "t_ep_outra_serie", "familia": "regenerativa",
                                                           "so_instagram": False}), verbose=False)
    checa("positivo: episódio NOVO de outra série regenerativa com so_instagram false reprova no publish",
          tem(pr, "t_ep_outra_serie (episódio): familia 'regenerativa' exige so_instagram: true"), pr[:3])


# ------------------------------------------------------------------ D. checar_aprovacoes
def bloco_aprovacoes():
    print("\nD) checar_aprovacoes: lote isento LEGADO-PRE-GATE congelado")
    import checar_aprovacoes as ca
    reg = carregar("aprovacoes.json")
    congelados = D.carregar_legado().lote_legado_pre_gate
    isentos, probs, _ = ca.ids_isentos(reg, [D.LOTE_LEGADO_PRE_GATE])
    checa(f"negativo: o lote real isenta os {len(congelados)} ids congelados, sem problema",
          not probs and isentos == set(congelados), probs[:2])
    reg2 = copy.deepcopy(reg)
    next(l for l in reg2["lotes"] if l.get("lote") == D.LOTE_LEGADO_PRE_GATE)["episodios"].append(
        {"id": "t_contrabando_no_legado", "hash_roteiro": None})
    isentos, probs, _ = ca.ids_isentos(reg2, [D.LOTE_LEGADO_PRE_GATE])
    checa("positivo: id NOVO posto no lote LEGADO-PRE-GATE reprova e NÃO é isentado",
          tem(probs, "t_contrabando_no_legado") and "t_contrabando_no_legado" not in isentos, probs[:2])
    cmd = [sys.executable, "checar_aprovacoes.py", "--fila", "reels.json", "--publicados", "state/published.json",
           "--fontes", ".", "--isentar-lote", D.LOTE_LEGADO_PRE_GATE, "--aprovacoes"]
    r = subprocess.run(cmd + ["aprovacoes.json"], cwd=ROOT, capture_output=True, text=True, encoding="utf-8",
                       env=env_utf8())
    checa("negativo: o passo do publish.yml (checar_aprovacoes … --isentar-lote LEGADO-PRE-GATE) passa com a fila real",
          r.returncode == 0, ultima(r))
    tmp = tempfile.mkdtemp(prefix="test_distrib_aprov_")
    try:
        r = subprocess.run(cmd + [escreve(tmp, "aprovacoes.json", reg2)], cwd=ROOT, capture_output=True, text=True,
                           encoding="utf-8", env=env_utf8())
        checa("positivo: o mesmo passo, com id novo no lote congelado, sai VERMELHO (exit 1) e nomeia o id",
              r.returncode == 1 and "t_contrabando_no_legado" in (r.stdout or ""), ultima(r))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------ E. escritores
def bloco_escritores():
    print("\nE) escritores da fila: copiam familia/so_instagram do episódio e recusam ANTES de render/escrita")
    import checar_entretenimento as ce
    import checar_dur
    from animado import anexar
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
        leg = D.carregar_legado()
        checa("negativo: o item que o anexar monta passa na regra do portão",
              D.problemas_item(it_f, ep_f, leg) == [] and D.problemas_item(it_t, ep_t, leg) == [])
        ep_l = next((e for e in episodios_reais() if e["id"] not in ids_fila), None)
        if ep_l is not None:
            renderizado(ep_l)
            it_l = anexar.entrada(ep_l)
            checa(f"negativo: episódio LEGADO ({ep_l['id']}) sai sem so_instagram inventado e com a familia dele",
                  "so_instagram" not in it_l and it_l.get("familia") == ep_l["familia"], it_l)
        m = sai(anexar.entrada, dict(copy.deepcopy(cf), id="t_anexar_sem_marcador"))
        checa("positivo: animado/anexar recusa episódio NOVO sem so_instagram ANTES de olhar o mp4 (não pede 'renderize')",
              m and "so_instagram" in m and "renderize" not in m.lower(), m)
        m = sai(anexar.entrada, dict(copy.deepcopy(cf), id="t_anexar_regen", familia="regenerativa", so_instagram=False))
        checa("positivo: animado/anexar recusa regenerativa com so_instagram false", m and "exige so_instagram: true" in m, m)
    finally:
        anexar.ROOT, checar_dur.duracao_mp4 = salvo
        shutil.rmtree(tmp, ignore_errors=True)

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

        # id LEGADO que saiu da fila e volta: passa pela trava e o item COPIA familia/so_instagram do episódio (aqui o
        # episódio em memória ganha so_instagram true + familia: o item escrito TEM de trazer os dois)
        def volta(escrever, iid, nome):
            with open(rj, "w", encoding="utf-8") as fh:
                json.dump([r for r in fila0 if r["id"] != iid], fh, ensure_ascii=False)
            m = sai(escrever)
            fila = ler_json(rj)
            it = next((r for r in fila if r["id"] == iid), {})
            checa(f"negativo: {nome} — id LEGADO ({iid}) que volta à fila passa e o item COPIA so_instagram e familia "
                  "do episódio", m is None and it.get("so_instagram") is True and it.get("familia") == "pediatria",
                  (m, it))
            with open(rj, "w", encoding="utf-8") as fh:
                json.dump(fila0, fh, ensure_ascii=False)
            renders.clear()

        lj = s_alj[2][0]
        os.makedirs(os.path.join(tmp, "reels"), exist_ok=True)
        open(os.path.join(tmp, "reels", "_preview_" + lj["id"] + ".mp4"), "wb").close()
        alj.dur_of, alj.music_for = (lambda _p: 1.0), (lambda _ep: None)
        alj.LOTE_JULHO = [dict(lj, so_instagram=True, familia="pediatria")]
        volta(alj.main, lj["id"], "anexar_lote_julho")
        e0 = next(e for e in s_pn[1] if "pnc_" + e["id"] in ids_fila)
        pn.EPISODES = [dict(e0, so_instagram=True, familia="pediatria")]
        volta(pn.main, "pnc_" + e0["id"], "publicar_narrativos")
        r0 = s_gr[1][0]
        gr.REELS = [dict(r0, so_instagram=True, familia="pediatria")]
        volta(gr.run, r0["id"], "gerar_reels")
        rb.REELS = [dict(r0, so_instagram=True, familia="pediatria")]
        volta(rb.run, r0["id"], "reels_batch")
    finally:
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


def bloco_consumidores():
    print("\nF) consumidores que levam peça para FORA do Instagram")
    cf = cf_real()
    casos = [
        ("positivo: variante do YouTube aborta episódio com so_instagram true",
         dict(copy.deepcopy(cf), id="t_yt_true", so_instagram=True), 3, "so_instagram: true"),
        ("positivo: variante do YouTube aborta familia 'regenerativa'",
         dict(copy.deepcopy(cf), id="t_yt_regen", familia="regenerativa", so_instagram=False), 3, "familia 'regenerativa'"),
        ("positivo: variante do YouTube aborta formato 'gravado' (rosto)",
         dict(copy.deepcopy(cf), id="t_yt_rosto", formato="gravado", so_instagram=False), 3, "formato 'gravado'"),
        ("positivo: variante do YouTube aborta id NOVO sem so_instagram explícito",
         dict(copy.deepcopy(cf), id="t_yt_sem"), 3, "sem so_instagram explícito"),
        ("positivo: variante do YouTube aborta episódio LEGADO marcado so_instagram true",
         dict(copy.deepcopy(cf), so_instagram=True), 3, "so_instagram: true"),
        ("negativo: variante do YouTube deixa passar id NOVO com so_instagram false",
         dict(copy.deepcopy(cf), id="t_yt_ok", so_instagram=False), 0, "PASSOU_DA_TRAVA"),
        ("negativo: variante do YouTube deixa passar o episódio LEGADO real", copy.deepcopy(cf), 0, "PASSOU_DA_TRAVA"),
    ]
    for nome, ep, rc_esperado, chave in casos:
        rc, out = roda_variante(ep)
        checa(nome, rc == rc_esperado and chave in out, (rc, out.strip()[-300:]))
    with open(os.path.join(ROOT, "animado", "variante_youtube.py"), encoding="utf-8") as f:
        arv = ast.parse(f.read())
    main = next(n for n in arv.body if isinstance(n, ast.FunctionDef) and n.name == "main")
    corpo = main.body
    i = next(k for k, n in enumerate(corpo) if isinstance(n, ast.Assign) and ast.unparse(n) == "ep = R.episodio(a.id)")
    prox = ast.unparse(corpo[i + 1]) if i + 1 < len(corpo) else ""
    checa("variante do YouTube: a trava é o comando LOGO DEPOIS de obter o episódio",
          prox.startswith("D.recusar_fora_do_instagram(ep"), prox)
    checa("variante do YouTube: o irmão reels/_yt_<id>.json grava so_instagram",
          any(isinstance(n, ast.Dict) and any(isinstance(k, ast.Constant) and k.value == "so_instagram" for k in n.keys)
              and any(isinstance(k, ast.Constant) and k.value == "plataforma" for k in n.keys) for n in ast.walk(main)))

    import gate_youtube as gy
    leg = D.carregar_legado()
    probs, n = gy.checar_distribuicao()
    checa(f"negativo: gate_youtube — as {n} peças reais do caminho YouTube (séries + seo_*.json + _yt_) passam",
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
        series = {"t_serie_regen": "episodios_pos_op.py", "t_serie_sem": "episodios_alongamento.py"}
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes=fontes, legado=leg, ids_series=series)
        checa("positivo: gate_youtube reprova metadado seo_*.json de peça regenerativa", tem(probs, "t_seo_regen [seo_t.json]"), probs)
        checa("positivo: gate_youtube reprova irmão reels/_yt_ com so_instagram true", tem(probs, "t_yt_rosto [reels/"), probs)
        checa("positivo: gate_youtube reprova episódio só-do-IG numa série do YouTube",
              tem(probs, "t_serie_regen [episodios_pos_op.py]"), probs)
        checa("positivo: gate_youtube reprova id NOVO de série sem so_instagram explícito",
              tem(probs, "t_serie_sem [episodios_alongamento.py]: id NOVO sem so_instagram"), probs)
        checa("positivo: gate_youtube reprova id NOVO de seo_*.json sem episódio", tem(probs, "t_seo_sem_ep [seo_t.json]: id NOVO sem episódio"), probs)
        checa("negativo: gate_youtube deixa passar id NOVO com so_instagram false", not tem(probs, "t_seo_ok"), probs)
        probs, _n = gy.checar_distribuicao(raiz=tmp, fontes=fontes, legado=leg, ids_series={})
        probs2, _n = gy.checar_distribuicao(raiz=tmp, fontes=fontes, legado=leg, ids_series=series)
        checa("o filtro de séries não esconde seo_*.json nem _yt_ (as 3 fontes são lidas)",
              tem(probs, "t_seo_regen") and tem(probs, "t_yt_rosto") and tem(probs2, "t_serie_regen"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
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
