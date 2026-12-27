# -*- coding: utf-8 -*-
"""
GATE DE PUBLICAÇÃO — YOUTUBE. Porta única do caminho YouTube (série "Recuperação").
Idempotente, só leitura. FALHA (exit 1) se houver bloqueio.

DECISÃO (25/07/2026, Rafael) — resolve o TODO que estava em checar_cfm.py e gate_publicacao.py:
a auditoria CFM dos metadados públicos do YouTube (seo_episodios.json) É BLOQUEANTE, mas AQUI,
num gate próprio. NÃO foi promovida dentro de gate_publicacao.py de propósito: o gate do
Instagram e o caminho do YouTube seguem DESACOPLADOS — um título de YouTube não pode travar a
publicação do Instagram. Assim o CFM passa a ser exigível nos dois canais sem acoplá-los.
Base da decisão: na data, os 34 episódios davam 0 VIOLACAO (só 4 REVISAR por citarem
"radiografia"), ou seja, tornar bloqueante não custou nada e trava regressões futuras.

Bloqueios (FAIL, exit 1):
  - VIOLACAO de CFM em title / title_alt / description / tags (cfm_guardrails via checar_cfm)
  - Episódio com score SEO < 80 (mesmas regras e pesos de _lint_seo.py --strict)
  - TRAVA SÓ-INSTAGRAM (09/12/2026; decisão do Dr. de 08/12, p1796784743445: rosto gravado só no
    Instagram; a regenerativa saiu da trava em 27/12/2026): peça só-do-IG em QUALQUER série que este caminho lê — os episódios de SERIES_YOUTUBE
    (episodios_pos_op, episodios_alongamento, episodios_teste_curto), todo seo_*.json (seo_episodios,
    seo_alongamento, seo_teste_curto…) e todo irmão reels/_yt_*.json. Para cada peça olha TODA cópia de episódio de
    mesmo id (em qualquer episodios*.py), o metadado, o irmão e os itens de reels.json/posts.json de mesmo id:
    qualquer um preso prende. Reprova também: episódio NOVO ou legado REESCRITO (hash diferente do congelado em
    distribuicao_legado.json) sem so_instagram explícito; peça sem episódio; id com cópias de conteúdo diferente
    (fonte ambígua, em qualquer episodios*.py) ou que só difere na caixa de outro; chave suspeita ('família',
    'Formato', homóglifo) ou de marcador repetida. Vale para TODAS as séries, independentemente do filtro de ids. Se a
    própria trava cair (ex.: episodios*.py que chama sys.exit no import), é BLOQUEIO.
Avisos (não bloqueiam): REVISAR do CFM; episódios com score 80–99.

Rodar:  python gate_youtube.py                    (todos os 34)
        python gate_youtube.py banho_posop ...    (só esses ids)
        (no Windows use PYTHONIOENCODING=utf-8)

Quando rodar: ANTES de colar metadados no YouTube Studio — inclusive ao editar vídeo já no ar.
O upload em si é MANUAL, por decisão registrada em docs/05_YOUTUBE.md.
"""
import glob
import json
import os
import sys

import checar_cfm
import _lint_seo

ROOT = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(ROOT, "seo_episodios.json")
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)
import distribuicao as D  # noqa: E402

# séries de episódios que o caminho do YouTube lê — fonte única em distribuicao.SERIES_YOUTUBE (o render de série do
# YouTube usa a mesma lista). Módulo que some daqui REPROVA: a trava não fica cega em silêncio.
SERIES_YOUTUBE = D.SERIES_YOUTUBE


def ids_das_series(series=SERIES_YOUTUBE, raiz=None):
    """({id: [(módulo, episódio)]}, problemas) dos episódios das séries do YouTube — TODAS as cópias (id repetido
    dentro de uma série ou entre séries não esconde a segunda cópia)."""
    return D.series_youtube(series, raiz=raiz)


def checar_distribuicao(raiz=None, fontes=None, legado=None, ids_series=None, filas=None):
    """[3/3] TRAVA SÓ-INSTAGRAM: (problemas, n_pecas). Peça presa ao Instagram (so_instagram true, formato
    gravado, valor fora da lista fechada — em QUALQUER cópia do episódio, no metadado
    seo_*.json, no irmão _yt_ ou no item de reels.json/posts.json de mesmo id) não vai ao YouTube; episódio NOVO ou
    legado REESCRITO sem so_instagram explícito, peça sem episódio e fonte ambígua também não (não declarar não é
    poder sair). Independe do filtro. `fontes`: {id: episódio | [cópias]}; `ids_series`: {id: módulo | [(módulo,
    episódio)]}; `filas`: {id: [itens de reels.json/posts.json]} (None = lê de `raiz`)."""
    raiz = raiz or ROOT
    probs = []
    if legado is None:
        try:
            legado = D.carregar_legado()
        except D.LegadoInvalido as e:
            probs.append(f"DISTRIBUIÇÃO: {e}")
            legado = D.LEGADO_VAZIO                 # lista ilegível: todo id é cobrado como novo (falha fechado)
    if fontes is None:
        fontes, erros = D.carregar_copias(raiz)
        probs += [f"fonte de episódio não importou ({x}) — o marcador dela não pôde ser conferido" for x in erros]
    fontes = D.normalizar_fontes(fontes)
    # id com cópias de conteúdo diferente em QUALQUER episodios*.py: bloqueia (a 1ª cópia esconderia a outra)
    probs += [f"DISTRIBUIÇÃO: {x}" for x in D.checar_ambiguas(fontes, prefixo="fonte de episódio")]
    # revisão 2b: id que não é nome de arquivo seguro em QUALQUER episodios*.py bloqueia — o render grava o vídeo dele em
    # reels/_preview_<id>.mp4, e '/../_preview_<outra>' cai em cima do Short de outra peça
    probs += [f"DISTRIBUIÇÃO: fonte de episódio: {x}" for iid in sorted(fontes, key=str) for x in D.problemas_id(iid)]
    if ids_series is None:
        ids_series, p_series = ids_das_series(raiz=raiz)
        probs += p_series
    if filas is None:
        try:
            filas = D.itens_das_filas(raiz)
        except D.FilaIlegivel as e:
            probs.append(f"DISTRIBUIÇÃO: {e} — a marca dos itens de fila não pôde ser lida")
            filas = {}
    pecas = {}                                      # id -> [(origem, dict | None)]
    for iid, origens in ids_series.items():
        for o in (origens if isinstance(origens, list) else [(origens, None)]):
            pecas.setdefault(iid, []).append(o)
    for caminho in sorted(glob.glob(os.path.join(raiz, "seo_*.json"))):
        nome = os.path.basename(caminho)
        try:
            dados = D.ler_json_estrito(caminho)            # chave de marcador repetida = ilegível (dúvida prende)
        except (OSError, ValueError) as e:
            probs.append(f"{nome} ilegível ({e}) — a trava só-Instagram não conseguiu ler a série")
            continue
        if isinstance(dados, dict):
            entradas = list(dados.items())
        elif isinstance(dados, list):
            entradas = [(e.get("id") if isinstance(e, dict) else None, e) for e in dados]
        else:
            probs.append(f"{nome} com formato inesperado — a trava só-Instagram não conseguiu ler a série")
            continue
        for iid, ent in entradas:
            if not (isinstance(iid, str) and iid):
                probs.append(f"{nome}: entrada sem id legível — não dá para provar que pode sair do Instagram")
                continue
            pecas.setdefault(iid, []).append((nome, ent if isinstance(ent, dict) else None))
    for caminho in sorted(glob.glob(os.path.join(raiz, "reels", "_yt_*.json"))):
        nome = "reels/" + os.path.basename(caminho)
        try:
            sc = D.ler_json_estrito(caminho)
        except (OSError, ValueError) as e:
            probs.append(f"{nome} ilegível ({e}) — a trava só-Instagram não conseguiu ler o irmão do vídeo")
            continue
        iid = sc.get("id") if isinstance(sc, dict) else None
        pecas.setdefault(iid or os.path.basename(caminho)[4:-5], []).append((nome, sc if isinstance(sc, dict) else None))
    for iid in sorted(pecas, key=str):
        origens = pecas[iid]
        # episódio = TODA cópia de mesmo id (fontes + a das séries); extras = metadado, irmão e itens de fila
        series_eps = [d for o, d in origens if d is not None and o.startswith("episodios")]
        extras = [d for o, d in origens if d is not None and not o.startswith("episodios")] + filas.get(iid, [])
        motivo = D.motivo_fora_do_instagram(iid, fontes.get(iid, []) + series_eps, legado, extras=extras)
        if motivo:
            probs.append(f"{iid} [{', '.join(sorted({o for o, _ in origens}))}]: {motivo}")
    return probs, len(pecas)


def main():
    filtro = [a for a in sys.argv[1:] if not a.startswith("--")]

    print("######## GATE DE PUBLICACAO — YOUTUBE ########\n")

    with open(JSON_PATH, encoding="utf-8") as f:
        dados = json.load(f)

    if filtro:
        for k in filtro:
            if k not in dados:
                print(f"AVISO: id '{k}' nao existe em seo_episodios.json — ignorado.")
        dados = {k: v for k, v in dados.items() if k in filtro}

    if not dados:
        print(">>> FAIL — nenhum episodio para auditar.")
        sys.exit(1)

    # ── [1/3] CFM sobre os metadados publicos — AQUI E BLOQUEANTE ────────────────────────────
    # Reusa a MESMA funcao que o gate do IG chama como advisory; a diferenca esta no que fazemos
    # com o resultado (aqui VIOLACAO entra em 'bloqueios' e derruba o exit).
    print("=== [1/3] CFM dos metadados publicos (BLOQUEANTE aqui) ===")
    violacoes, revisar = checar_cfm.auditar_seo_youtube()
    # a funcao compartilhada se anuncia como "(advisory)" — verdade no gate do IG, nao aqui.
    print("   ^ o '(advisory)' acima e da funcao compartilhada; NESTE gate VIOLACAO bloqueia.")
    if filtro:
        violacoes = [t for t in violacoes if t[1] in dados]
        revisar = [t for t in revisar if t[1] in dados]

    print(f"VIOLACAO={len(violacoes)}  REVISAR={len(revisar)}")
    for origem, _id, _sev, regra, det in violacoes:
        print(f"   [VIOLACAO] {origem:16s} {str(_id):26s} {regra}: {det}")
    for origem, _id, _sev, regra, det in revisar[:40]:
        print(f"   [revisar ] {origem:16s} {str(_id):26s} {regra}: {det}")

    # ── [2/3] Qualidade SEO — reprovado (<80) BLOQUEIA ───────────────────────────────────────
    print("\n=== [2/3] Qualidade SEO (score < 80 bloqueia) ===")
    reprovados = []
    com_aviso = 0
    n_isentos = 0
    for eid, ent in dados.items():
        # ATENCAO: lint_entry devolve TRES valores desde a isencao TITULO_DO_CANAL (EP07-28) em
        # _lint_seo.py — (score, issues, isentos). Desempacotar em dois quebra este gate.
        score, issues, isentos = _lint_seo.lint_entry(eid, ent)
        if isentos:
            n_isentos += 1
        if not issues:
            continue
        flag = "ERR" if score < 80 else "wrn"
        print(f"{flag}  {eid:<30} {score:3}/100")
        for nome, msg in issues:
            print(f"     [{nome}] {msg}")
        if score < 80:
            reprovados.append(eid)
        else:
            com_aviso += 1
    print(f"auditados: {len(dados)} | reprovados (<80): {len(reprovados)} | com aviso (80-99): {com_aviso}"
          f" | isentos de TITLE_LEN_MIN: {n_isentos}")

    # ── [3/3] Trava só-Instagram — peça só do IG em QUALQUER série do YouTube BLOQUEIA ─────────
    print("\n=== [3/3] Trava só-Instagram (todas as séries, independe do filtro) ===")
    try:
        so_ig, n_pecas = checar_distribuicao()
    except KeyboardInterrupt:
        raise
    except BaseException as e:  # noqa: BLE001 — revisão 2 (09/12/2026): um episodios*.py com sys.exit() no import
        # encerrava o gate com exit 0 depois de [1/3] e [2/3], sem RESULTADO; queda da trava é BLOQUEIO
        so_ig, n_pecas = [f"a trava só-Instagram caiu ({type(e).__name__}: {e}) — sem ela nada sai para o YouTube"], 0
    print(f"peças do caminho YouTube conferidas: {n_pecas} | presas ao Instagram ou sem prova: {len(so_ig)}")
    for x in so_ig:
        print(f"   [SO-IG] {x}")

    bloqueios = len(violacoes) + len(reprovados) + len(so_ig)
    avisos = len(revisar) + com_aviso

    print("\n################ RESULTADO ################")
    print(f"BLOQUEIOS (VIOLACAO CFM + SEO < 80 + SÓ-INSTAGRAM): {bloqueios}")
    print(f"avisos (REVISAR CFM + SEO 80-99, nao bloqueiam): {avisos}")
    if bloqueios == 0:
        global _PASSOU
        _PASSOU = True
        print(">>> PASS — metadados liberados para publicar/editar no YouTube.")
        sys.exit(0)
    print(">>> FAIL — corrigir os bloqueios antes de publicar no YouTube.")
    sys.exit(1)


_PASSOU = False      # só a linha do PASS liga; exit 0 sem ela é queda, não aprovação


if __name__ == "__main__":
    # revisão 2 (09/12/2026): sys.exit(0) de um módulo importado no meio do gate (episodios*.py ou outro, sem a guarda
    # de __main__) NÃO é aprovação: o exit 0 só sai da linha do PASS; o resto vira FAIL (falha fechado)
    try:
        main()
    except SystemExit as _e:
        if _e.code in (0, None) and not _PASSOU:
            print("\n>>> FAIL — o gate foi encerrado por sys.exit(0) de um módulo importado ANTES do RESULTADO: sem "
                  "RESULTADO não há PASS (trava só-Instagram).")
            sys.exit(1)
        raise
