#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
checar_aprovacoes.py · Enforcement do gate de aprovação clínica (Aposta 3).

STATUS: EM VIGOR desde 30/08/2026 (promovido da minuta; regra de processo registrada em
APROVACOES.md). Executado em CI pelo workflow .github/workflows/gate-aprovacoes.yml com
escopo "id novo pós-30/08" (lote LEGADO-PRE-GATE isento via --isentar-lote até a
ratificação do Rafael — isenção declarada por flag, nunca silenciosa no código).

O QUE FAZ
  Compara a fila (reels.json) com o registro de aprovações (aprovacoes.json) e REPROVA
  (exit 1) se qualquer item da fila não tiver aprovação registrada com hash conferido.
  "Item sem registro não entra em reels.json" — este script é o verificador; o bloqueio
  de escrita acontece nos pontos de integração descritos no fim deste docstring.

DESENHO CONTRA AS LIÇÕES DA CASA
  1. Guardrail que aprova por omissão = guardrail morto → o check NÃO VALE enquanto não
     provar que sabe reprovar: o modo --auto-teste roda controles POSITIVOS semeados
     (órfão na fila, hash adulterado, universo vazio, registro-minuta, item sem id) e exige exit 1 de
     cada um, além de controles negativos que exigem exit 0. Só depois de observar as
     reprovações ele grava a prova (checar_aprovacoes.selftest.json) amarrada ao sha256
     DESTE arquivo. Sem prova, ou com o script editado depois da prova, toda execução
     normal REPROVA mandando rodar --auto-teste de novo (uma autorização não cobre o
     script editado — vale também para o próprio verificador).
  2. Zero itens verificados = FALHA, não sucesso (ausência exige medir o universo).
  3. A mensagem de erro LISTA os ids órfãos (dado verificável, não prosa).
  4. A suíte olha o EXIT CODE real de subprocessos — nunca a redação da mensagem
     (asserta apenas códigos e a presença do id semeado, que é dado).
  5. Hash é dimensão obrigatória (--fontes é exigido): checar só presença esconderia o
     ramo "aprovou o texto A, publicou o texto B".
  6. Falhas são AGREGADAS e todas reportadas — nenhum filtro silencioso.
  7. Registro com MINUTA_AGUARDA_AVAL=true reprova SEMPRE: minuta nunca passa por
     aprovação (artefato errado vira evidência).

TAXONOMIA DE EXIT (robô que publica falha ALTO)
  0 = todos os itens do universo têm aprovação registrada e hash conferido (universo > 0)
  1 = REPROVADO (órfãos, hash divergente, universo vazio, registro-minuta, sem prova de
      auto-teste) — em CI isso derruba o job ANTES de publicar
  2 = erro de ambiente/uso (arquivo ausente, JSON inválido, argumento errado)

USO
  python checar_aprovacoes.py --fila reels.json --aprovacoes aprovacoes.json \
         --publicados state_published.json --fontes <dir dos episodios_*.py>
  python checar_aprovacoes.py --auto-teste          # roda os controles semeados e grava a prova
  python checar_aprovacoes.py --hash <id> --fontes <dir>   # hash canônico p/ registrar aprovação
  Universo padrão: ids de reels.json AINDA NÃO publicados (state_published.json);
  --tudo verifica a biblioteca inteira. --isentar-lote <NOME> (repetível) tira do universo
  os ids do lote nomeado (escopo "id novo": LEGADO-PRE-GATE isento até ratificação) —
  a isenção é impressa e lote inexistente REPROVA (v1.5/M2). O lote LEGADO-PRE-GATE está
  CONGELADO em distribuicao_legado.json (trava só-Instagram, 09/12/2026; sha256 fixado em
  distribuicao.py): id novo posto nele REPROVA e não é isentado, e só se isenta id do lote que
  já estava em reels.json no congelamento (auto-teste T12/T13/T14).

PLANO DE INTEGRAÇÃO (apenas descrito — o motor NÃO foi tocado nesta rodada)
  Onde os arquivos moram: raiz do repo de produção do motor Instagram, ao lado de
  reels.json: APROVACOES.md (humano) + aprovacoes.json (máquina) + este script.
  Três pontos de acoplamento, em ordem de entrada em vigor:
  (1) ENFILEIRAMENTO (gate primário): toda sessão/ferramenta que edita reels.json roda
      este check ANTES do commit do arquivo editado — item novo só entra se o check do
      arquivo resultante sair 0. Vale para humano e para script de fila.
  (2) CI (rede de segurança): passo no início do workflow de publicação (o job que chama
      publish.py), antes de qualquer chamada de API:
        - run: python checar_aprovacoes.py --fila reels.json --aprovacoes aprovacoes.json
               --publicados state_published.json --fontes .
      exit != 0 derruba o job VERMELHO antes de publicar. Sem retry, sem continue-on-error.
  (3) publish.py (defesa em profundidade, fase 2): chamada interna antes de next_item()
      escolher um reel — reprovação vira o mesmo caminho de "BLOQUEADO CFM" já existente
      (fila não anda sozinha; estado gravado; exit != 0).
  PRIMEIRA EXECUÇÃO REAL: vai REPROVAR (hoje 45 itens não publicados sem registro) — é o
  gate funcionando, não um bug. Caminhos de saída: (a) Rafael ratifica lotes no pacote de
  revisão e as entradas viram status "aprovado"; (b) para reel04–reel30 (formato junho,
  mudos), decisão explícita do Rafael num lote "LEGADO-PRE-GATE" assinado — nunca
  isenção silenciosa no código.
  MÉTRICA DE PROVA da Aposta 3: "check reprovou 1× no teste semeado antes de valer" —
  cumprida pelo --auto-teste (T1 é exatamente essa reprovação observada e gravada).

Env interno: CHECAR_APROVACOES_MODO_TESTE=1 é usado SÓ pelo harness do --auto-teste para
os subprocessos dos controles (pula a exigência de prova, senão o auto-teste não
conseguiria rodar antes de existir prova). Fora do harness o banner denuncia o modo.
"""

import argparse
import ast
import hashlib
import io
import json
import os
import secrets
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

EXIT_OK = 0
EXIT_REPROVADO = 1
EXIT_ERRO = 2

AQUI = os.path.dirname(os.path.abspath(__file__))
ME = os.path.abspath(__file__)
ARQ_PROVA = os.path.join(AQUI, "checar_aprovacoes.selftest.json")
ENV_TESTE = "CHECAR_APROVACOES_MODO_TESTE"


# ───────────────────────────── primitivas ─────────────────────────────

def sha256_arquivo(caminho):
    """sha256 do conteúdo com EOL normalizado a \\n (v1.5/M2): em repo multi-OS o checkout
    Windows materializa CRLF e o hash bruto divergiria do blob LF — a prova do auto-teste
    se AUTO-INVALIDARIA em clone Windows sem o script ter mudado uma letra."""
    with open(caminho, "rb") as f:
        dados = f.read()
    return hashlib.sha256(dados.replace(b"\r\n", b"\n")).hexdigest()


def hash_canonico(episodio):
    """sha256 do JSON canônico do dicionário do episódio (cobre vo, tela e caption)."""
    s = json.dumps(episodio, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(s.encode("utf-8")).hexdigest()


def carregar_json(caminho):
    with io.open(caminho, encoding="utf-8-sig") as f:  # JSONs da casa vêm com BOM
        return json.load(f)


# ─────────────────── fontes importadas num processo FILHO (trava só-Instagram, revisão 2b) ───────────────────
# Importar todo episodios*.py NO PROCESSO DO PORTÃO deixava qualquer um deles encerrar o portão com exit 0 e sem
# veredito — os._exit(0), atexit com os._exit, sys.exit trocado por no-op, thread que mata o processo (o SystemExit
# já era tratado). Regressão medida em 09/12/2026: na base 97c144c o gate_youtube e o checar_entretenimento não
# importavam todos os episodios*.py e saíam 1 com o defeito semeado; com a trava passaram a importar e saíam 0, mudos.
# Agora quem importa é um processo FILHO isolado (python -I, sem .pyc da árvore): ele devolve as listas de episódios
# como LITERAL Python (ascii; ast.literal_eval no pai — nada do filho é executado aqui) e termina com uma linha-sentinela
# com o nonce que o pai mandou pela entrada padrão. Filho que morre, trava, sai com código != 0 ou devolve saída que
# não se lê = NENHUMA fonte conferida: vira erro de fonte e o portão reprova (falha fechado). O que o módulo faz ao
# PROCESSO (os._exit, atexit, sys.exit trocado, thread) fica preso no filho.
FILHO_TIMEOUT_S = 120            # o import real leva ~0,5 s; import que trava não segura o portão mais que isto
_MARCA_FILHO = "[fontes-filho] importando "
_MARCA_FIM_IMPORTS = "[fontes-filho] varredura final"
# (o código do filho vai na linha de comando: só ASCII; as mensagens são montadas no pai, em _erro_do_filho)
_CODIGO_FILHO = r"""
import ast, importlib, os, sys


def _principal():
    nonce = sys.stdin.readline().strip()
    diretorio, nomes = sys.argv[1], sys.argv[2:]
    saida = os.dup(1)          # the result goes ONLY here; print/os.write of the modules (fd 1) go to stderr
    os.dup2(2, 1)
    escrever, sair = os.write, os._exit
    sys.dont_write_bytecode = True
    sys.path.insert(0, diretorio)
    vistos, modulos, erros = {}, {}, {}

    def varre(nome, mod):
        # module lists RIGHT AFTER the import (as the old scan) and again at the END (what another module added
        # later): the union, by reference; the content is serialized as it is after all imports
        tab = vistos.setdefault(nome, {})
        for var, valor in list(vars(mod).items()):
            if isinstance(valor, list):
                ent = tab.setdefault(id(valor), [[], valor, [], set()])
                if var not in ent[0]:
                    ent[0].append(var)
                for x in list(valor):
                    if id(x) not in ent[3]:
                        ent[3].add(id(x))
                        ent[2].append(x)

    for nome in nomes:
        sys.stderr.write("[fontes-filho] importando " + nome + "\n")
        sys.stderr.flush()
        try:
            mod = importlib.import_module(nome)
        except BaseException as e:   # SystemExit, KeyboardInterrupt and the rest: source that did not import
            if isinstance(e, SystemExit):
                erros[nome] = ("sysexit", repr(e.code))
            else:
                erros[nome] = ("excecao", type(e).__name__, str(e)[:300])
            continue
        modulos[nome] = mod
        varre(nome, mod)
    sys.stderr.write("[fontes-filho] varredura final\n")
    sys.stderr.flush()
    for nome, mod in modulos.items():
        varre(nome, mod)
    res = []
    for nome in nomes:
        if nome in erros:
            res.append((nome, erros[nome], [], []))
            continue
        listas, mistas, erro = [], [], None
        for nomes_var, _lista, refs, _ids in vistos.get(nome, {}).values():
            var = " = ".join(nomes_var)
            eps = [x for x in refs if isinstance(x, dict) and "id" in x]
            if refs and not eps:
                continue               # list of something else (strings, numbers, dicts without id): not a source
            fora = [x for x in refs if not (isinstance(x, dict) and "id" in x)]
            if fora:
                mistas.append((var, len(fora), ascii(fora[0])[:80]))
            for ep in eps:
                try:
                    ok = ast.literal_eval(ascii(ep)) == ep
                except BaseException:
                    ok = False
                if not ok:
                    erro = ("nao_literal", var, ascii(ep.get("id"))[:60])
                    break
            if erro:
                break
            listas.append((tuple(nomes_var), eps))
        res.append((nome, erro, [] if erro else listas, mistas))
    raiz = os.path.normcase(os.path.abspath(diretorio)) + os.sep
    arquivos = sorted({os.path.relpath(os.path.abspath(m.__file__), diretorio).replace(os.sep, "/")
                       for m in list(sys.modules.values())
                       if isinstance(getattr(m, "__file__", None), str) and m.__file__.endswith(".py")
                       and os.path.normcase(os.path.abspath(m.__file__)).startswith(raiz)})
    texto = ascii((res, arquivos))
    dados = ("INICIO %s %d\n%s\nFIM %s\n" % (nonce, len(texto), texto, nonce)).encode("ascii")
    while dados:
        dados = dados[escrever(saida, dados):]
    sys.stderr.flush()
    sair(0)                    # no atexit, no join of the modules' threads: the result is already out


_principal()
"""


def _erro_do_filho(erro):
    """Texto do erro de UM módulo, devolvido pelo filho como tupla (o código do filho é só ASCII)."""
    if not erro:
        return None
    if erro[0] == "sysexit":
        return f"SystemExit({erro[1]}) no import — chamou sys.exit ao ser importado (falta a guarda de __main__?)"
    if erro[0] == "nao_literal":
        return (f"o episódio {erro[2]} da lista {erro[1]} tem valor que não é literal Python — não dá para conferi-lo "
                "fora do processo do import")
    if erro[0] == "excecao":
        return f"{erro[1]}: {erro[2]}"
    return f"erro desconhecido do processo filho {erro!r}"


def nomes_das_fontes(diretorio):
    """Os módulos de episódio de `diretorio` (episodios*.py e episodio_*.py), em ordem — a varredura de sempre."""
    return sorted(n[:-3] for n in os.listdir(diretorio)
                  if n.startswith(("episodios", "episodio_")) and n.endswith(".py"))


_CACHE_FILHO = {}


def _hash_arquivos(diretorio, rels):
    """sha256 do NOME e do CONTEÚDO de cada arquivo `rels` (relativo a `diretorio`); arquivo que sumiu entra marcado."""
    h = hashlib.sha256()
    for rel in rels:
        try:
            with open(os.path.join(diretorio, rel), "rb") as f:
                h.update(rel.encode("utf-8") + b"\0" + hashlib.sha256(f.read()).digest())
        except OSError:
            h.update(rel.encode("utf-8") + b"\0(ausente)")
    return h.hexdigest()


def importar_fontes_isolado(diretorio, nomes):
    """Importa os módulos `nomes` (na ordem) num processo FILHO isolado e devolve (modulos, arquivos, erro_do_filho):
    modulos = {nome: {"erro": texto | None, "listas": [((variáveis), [episódios])], "mistas": [(variável, n_fora,
    exemplo)]}}; arquivos = .py de `diretorio` carregados pelo filho (relativos, com '/'); erro_do_filho = texto quando
    o filho não terminou com a sentinela (aí `modulos` vem vazio: nenhuma fonte foi conferida). "listas": as listas do
    módulo com algum dict com 'id' (a varredura de sempre) e as vazias; "mistas": as que TAMBÉM têm elemento que não é
    dict com 'id' — a varredura antiga pulava a lista INTEIRA em silêncio. Os dicts são cópias novas a cada chamada.
    Cache por processo: o mesmo resultado só volta se NENHUM .py da raiz de `diretorio` e nenhum .py que o filho
    carregou de subpasta mudou de nome ou de conteúdo (dado lido de outro arquivo no import não entra na conta)."""
    diretorio = os.path.abspath(diretorio)
    nomes = list(nomes)
    chave = (diretorio, tuple(nomes), sys.executable, hashlib.sha256(_CODIGO_FILHO.encode("utf-8")).hexdigest())
    raiz_py = _hash_arquivos(diretorio, sorted(n for n in os.listdir(diretorio) if n.endswith(".py")))
    ent = _CACHE_FILHO.get(chave)
    if not (ent and ent[0] == raiz_py and ent[1] == _hash_arquivos(diretorio, ent[2])):
        texto, arquivos_ou_erro = _rodar_filho(diretorio, nomes)
        sub = [a for a in arquivos_ou_erro if "/" in a] if texto is not None else []
        ent = (raiz_py, _hash_arquivos(diretorio, sub), sub, texto, arquivos_ou_erro)
        _CACHE_FILHO[chave] = ent
    texto, arquivos_ou_erro = ent[3], ent[4]
    if texto is None:
        return {}, [], arquivos_ou_erro
    res, arquivos = ast.literal_eval(texto)          # literal: nada do que o filho escreveu é executado no pai
    modulos = {nome: {"erro": _erro_do_filho(erro), "listas": listas, "mistas": mistas}
               for nome, erro, listas, mistas in res}
    return modulos, list(arquivos), None


def _rodar_filho(diretorio, nomes):
    """-> (texto do literal, arquivos) se o filho terminou com a sentinela e código 0; (None, motivo) senão."""
    nonce = secrets.token_hex(16)
    sem_pyc = os.path.join(tempfile.gettempdir(), "trava_so_ig_sem_pyc_" + nonce)   # nunca criada (-B): sem .pyc velho
    cmd = [sys.executable, "-I", "-B", "-X", "utf8", "-X", "pycache_prefix=" + sem_pyc, "-c", _CODIGO_FILHO, diretorio,
           *nomes]
    try:
        r = subprocess.run(cmd, input=nonce + "\n", capture_output=True, text=True, encoding="utf-8",
                           errors="replace", timeout=FILHO_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return None, (f"o processo filho que importa as fontes passou de {FILHO_TIMEOUT_S} s (import travado?) — "
                      "nenhuma fonte foi conferida")
    except OSError as e:
        return None, f"o processo filho que importa as fontes não iniciou ({e}) — nenhuma fonte foi conferida"
    err = r.stderr or ""
    linhas = (r.stdout or "").split("\n")
    cab = linhas[0].split(" ")
    ok = (len(linhas) == 4 and linhas[3] == "" and linhas[2] == f"FIM {nonce}" and len(cab) == 3
          and cab[0] == "INICIO" and cab[1] == nonce and cab[2] == str(len(linhas[1])))
    if ok and r.returncode == 0:
        try:
            res, arquivos = ast.literal_eval(linhas[1])
            if isinstance(res, list) and isinstance(arquivos, list) and all(isinstance(a, str) for a in arquivos):
                return linhas[1], arquivos
        except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
            pass
        return None, "o processo filho que importa as fontes devolveu saída que não se lê — nenhuma fonte foi conferida"
    marcas = [x[len(_MARCA_FILHO):].strip() for x in err.splitlines() if x.startswith(_MARCA_FILHO)]
    onde = f" durante o import de {marcas[-1]}.py" if marcas and _MARCA_FIM_IMPORTS not in err else ""
    if ok:
        motivo = f"devolveu as fontes mas saiu com código {r.returncode}"
    else:
        motivo = (f"terminou SEM a linha-sentinela (código {r.returncode}){onde} — os._exit, thread ou sinal que "
                  "encerra o processo num episodios*.py?")
    cauda = " ".join(x.strip() for x in err.splitlines()[-3:] if x.strip() and not x.startswith("[fontes-filho]"))
    return None, (f"o processo filho que importa as fontes {motivo} — nenhuma fonte foi conferida"
                  + (f" (stderr: {cauda[-200:]})" if cauda else ""))


def carregar_fontes(diretorio, copias=None, arquivos=None):
    """Importa episodios*.py do diretório (num processo FILHO isolado) e devolve ({id: dict_do_episodio},
    duplicatas, erros).

    Varre variáveis de módulo que sejam listas de dicts com chave 'id'.
    Duplicata de id entre módulos: a primeira vence e a duplicata é reportada.
    Módulo que não importa NÃO derruba a varredura: vira erro reportado (alto),
    e os ids que dependiam dele reprovam por 'fonte não encontrada' — fail-closed.
    `copias` (dict, opcional; trava só-Instagram, 09/12/2026): recebe {id: [TODAS as cópias com
    conteúdo distinto, na ordem da varredura]} — a primeira cópia não esconde a segunda
    (distribuicao.py prende a peça se QUALQUER cópia for só do Instagram).
    Revisão 2b (09/12/2026): o import é num processo FILHO (importar_fontes_isolado) — os._exit, atexit, sys.exit
    trocado ou thread num episodios*.py não encerram mais o portão com exit 0; filho sem a sentinela = erro em TODAS as
    fontes. Lista que mistura episódio (dict com 'id') com elemento fora do padrão ({'nota': 'rascunho'}) é ERRO de
    fonte: a varredura antiga pulava a lista inteira em silêncio. Episódio com 'id' que não é texto também.
    `arquivos` (lista, opcional): recebe os .py de `diretorio` que o filho carregou (o --recongelar os exige
    commitados).
    """
    episodios, duplicatas, erros = {}, [], []
    nomes = nomes_das_fontes(diretorio)
    modulos, carregados, erro_filho = importar_fontes_isolado(diretorio, nomes)
    if arquivos is not None:
        arquivos += carregados
    if erro_filho:
        erros.append(f"episodios*.py ({len(nomes)} fonte(s), nenhuma conferida): {erro_filho}")
        return episodios, duplicatas, erros
    for nome_mod in nomes:
        nome = nome_mod + ".py"
        m = modulos.get(nome_mod)
        if m is None:
            erros.append(f"{nome}: o processo filho não devolveu este módulo")
            continue
        if m["erro"]:
            erros.append(f"{nome}: {m['erro']}")
            continue
        for var, n_fora, exemplo in m["mistas"]:
            erros.append(f"{nome}: a lista {var} mistura episódio (dict com 'id') com {n_fora} elemento(s) fora do padrão "
                         f"(ex.: {exemplo}) — a varredura pularia a lista INTEIRA em silêncio; tire o elemento ou "
                         "ponha 'id' nele")
        for _vars, eps in m["listas"]:
            for ep in eps:
                if not (isinstance(ep["id"], str) and ep["id"]):
                    erros.append(f"{nome}: episódio com 'id' que não é texto ({ascii(ep['id'])[:40]}) — não se indexa")
                    continue
                if copias is not None:
                    lst = copias.setdefault(ep["id"], [])
                    if not any(x is ep or x == ep for x in lst):
                        lst.append(ep)
                if ep["id"] in episodios:
                    # O agregador (episodios_pe_no_chao.EPISODES) reexporta os MESMOS
                    # dicts dos módulos-fonte: identidade ou igualdade de conteúdo não
                    # é ambiguidade. Ambíguo é id repetido com CONTEÚDO divergente.
                    if episodios[ep["id"]] is ep or episodios[ep["id"]] == ep:
                        continue
                    duplicatas.append(ep["id"])
                else:
                    episodios[ep["id"]] = ep
    return episodios, duplicatas, erros


def indice_aprovados(registro):
    """({id: (lote, hash)}, problemas) considerando SÓ lotes com status 'aprovado'.

    v1.5/M2: lote 'aprovado' sem `aprovado_por` E `evidencia` NÃO-VAZIOS não conta — o
    gate autenticava CONTEÚDO e não APROVAÇÃO (remover quem aprovou não mudava a saída).
    Fail-closed: os episódios do lote defeituoso viram órfãos e o defeito é reportado."""
    indice, problemas = {}, []
    for lote in registro.get("lotes", []):
        if lote.get("status") != "aprovado":
            continue
        faltando = [c for c in ("aprovado_por", "evidencia")
                    if not str(lote.get(c) or "").strip()]
        if faltando:
            problemas.append(f"LOTE 'aprovado' SEM {'+'.join(faltando)} não-vazio(s): "
                             f"'{lote.get('lote', '?')}' — aprovação sem autor/evidência não "
                             "autentica nada; os episódios dele NÃO contam (fail-closed)")
            continue
        for ep in lote.get("episodios", []):
            indice.setdefault(ep.get("id"), (lote.get("lote", "?"), ep.get("hash_roteiro")))
    return indice, problemas


def ids_congelados_do_lote_legado():
    """(ids do lote congelado, ids que estavam em reels.json no congelamento, problema|None) — lote LEGADO-PRE-GATE
    congelado em distribuicao_legado.json (trava só-Instagram, 09/12/2026). Lista ilegível/adulterada = conjuntos
    VAZIOS + problema: nada é isentado (falha fechado)."""
    import distribuicao
    try:
        leg = distribuicao.carregar_legado()
        return leg.lote_legado_pre_gate, leg.reels, None
    except distribuicao.LegadoInvalido as e:
        return frozenset(), frozenset(), (f"--isentar-lote '{distribuicao.LOTE_LEGADO_PRE_GATE}': lista congelada "
                                          f"inválida, nenhum id isentado — {e}")


def ids_isentos(registro, nomes_isentar):
    """(set de ids isentos, problemas, avisos) para --isentar-lote (v1.5/M2, escopo do gate).

    Isenta do universo os ids dos lotes NOMEADOS (ex.: LEGADO-PRE-GATE até a ratificação
    do Rafael) — isenção sempre DECLARADA na linha de comando e impressa, nunca embutida.
    Lote nomeado que não existe no registro é PROBLEMA (isenção fantasma = furo do gate).
    Trava só-Instagram (09/12/2026): o lote LEGADO-PRE-GATE está CONGELADO em distribuicao_legado.json (sha256 fixado
    em distribuicao.py) — id que não estava nele no commit da trava NÃO é isentado e REPROVA: a isenção não cresce
    sem mudar código. E só se isenta id do lote que JÁ estava em reels.json no congelamento: os do lote fora da fila
    (reel04–reel30, mudos, fora desde 13/09) não são legado de fila — voltar com um desses ids exige aprovação."""
    from distribuicao import LOTE_LEGADO_PRE_GATE
    isentos, problemas, avisos = set(), [], []
    por_nome = {l.get("lote"): l for l in registro.get("lotes", [])}
    for nome in nomes_isentar:
        lote = por_nome.get(nome)
        if lote is None:
            problemas.append(f"--isentar-lote '{nome}': lote INEXISTENTE no registro — "
                             "isenção de lote fantasma seria furo silencioso do gate")
            continue
        ids_l = {e.get("id") for e in lote.get("episodios", []) if e.get("id")}
        if nome == LOTE_LEGADO_PRE_GATE:
            congelados, na_fila, prob = ids_congelados_do_lote_legado()
            if prob:
                problemas.append(prob)
            novos = sorted(ids_l - congelados)
            if novos:
                problemas.append(f"--isentar-lote '{nome}': {len(novos)} id(s) NOVO(S) num lote CONGELADO "
                                 "(distribuicao_legado.json) — não são isentados:\n    " + "\n    ".join(novos))
            fora = sorted((ids_l & congelados) - na_fila)
            if fora:
                avisos.append(f"[isento] lote '{nome}': {len(fora)} id(s) do lote NÃO estavam em reels.json no "
                              f"congelamento ({fora[0]}…) — não são isentados (voltar à fila exige aprovação)")
            ids_l &= congelados & na_fila
        isentos |= ids_l
        avisos.append(f"[isento] lote '{nome}' (status {lote.get('status', '?')}): "
                      f"{len(ids_l)} id(s) fora do universo até ratificação (isenção por flag)")
    return isentos, problemas, avisos


# ───────────────────────────── o check ─────────────────────────────

def checar(args):
    problemas = []

    # prova do auto-teste (o check não vale enquanto não provou que sabe reprovar)
    if os.environ.get(ENV_TESTE) == "1":
        print("[banner] MODO_TESTE ativo: exigência de prova suspensa SÓ para o harness "
              "do --auto-teste. Uma execução assim NUNCA vale como gate.")
    else:
        if not os.path.exists(ARQ_PROVA):
            problemas.append("SEM PROVA DE AUTO-TESTE: este check ainda não demonstrou que "
                             "sabe reprovar. Rode: python checar_aprovacoes.py --auto-teste")
        else:
            try:
                prova = carregar_json(ARQ_PROVA)
            except (ValueError, OSError):
                prova = {}
            if prova.get("script_sha256") != sha256_arquivo(ME):
                problemas.append("PROVA DE AUTO-TESTE INVÁLIDA: o script foi editado depois "
                                 "da prova (uma autorização não cobre o script editado). "
                                 "Rode --auto-teste de novo.")

    # cargas
    try:
        fila_bruta = carregar_json(args.fila)
    except OSError as e:
        print(f"ERRO de ambiente: fila ilegível ({e})"); return EXIT_ERRO
    except ValueError as e:
        print(f"ERRO de ambiente: fila com JSON inválido ({e})"); return EXIT_ERRO
    if not isinstance(fila_bruta, list):
        print("ERRO de ambiente: a fila deveria ser uma lista de itens"); return EXIT_ERRO

    try:
        registro = carregar_json(args.aprovacoes)
    except OSError as e:
        print(f"ERRO de ambiente: registro de aprovações ilegível ({e})"); return EXIT_ERRO
    except ValueError as e:
        print(f"ERRO de ambiente: registro com JSON inválido ({e})"); return EXIT_ERRO

    publicados = set()
    if args.publicados:
        try:
            estado = carregar_json(args.publicados)
            for p in estado.get("published", []):
                publicados.add(p["id"] if isinstance(p, dict) else p)
        except OSError as e:
            print(f"ERRO de ambiente: state_published ilegível ({e})"); return EXIT_ERRO
        except ValueError as e:
            print(f"ERRO de ambiente: state_published com JSON inválido ({e})"); return EXIT_ERRO

    try:
        fontes, duplicatas, erros_import = carregar_fontes(args.fontes)
    except OSError as e:
        print(f"ERRO de ambiente: diretório de fontes ilegível ({e})")
        return EXIT_ERRO
    for erro in erros_import:
        problemas.append(f"FONTE NÃO IMPORTOU (os ids dela reprovarão por fonte ausente): {erro}")
    for dup in duplicatas:
        problemas.append(f"FONTE AMBÍGUA: id '{dup}' definido em mais de um módulo de episódios")

    # isenção declarada de lote (v1.5/M2) — escopo "id novo": legado nomeado sai do universo
    isentos, prob_isencao, avisos_isencao = ids_isentos(registro, args.isentar_lote or [])
    problemas.extend(prob_isencao)
    for aviso in avisos_isencao:
        print(aviso)

    # universo
    ids_fila = [item.get("id") for item in fila_bruta]
    sem_id = [f"posição {i}" for i, id_ in enumerate(ids_fila)
              if not (isinstance(id_, str) and id_)]
    if sem_id:
        problemas.append(f"{len(sem_id)} ITEM(NS) DA FILA SEM CAMPO 'id' legível "
                         f"(fila malformada): " + ", ".join(sem_id))
    ids_fila = [i for i in ids_fila if isinstance(i, str) and i]
    candidatos = ids_fila if args.tudo else [i for i in ids_fila if i not in publicados]
    universo = [i for i in candidatos if i not in isentos]
    n_isentados = len(candidatos) - len(universo)
    rotulo = "biblioteca inteira" if args.tudo else "itens ainda não publicados"
    if n_isentados:
        rotulo += f"; {n_isentados} isentado(s) por --isentar-lote"
    if len(candidatos) == 0:
        problemas.append(f"UNIVERSO VAZIO: 0 itens verificados ({rotulo}). Zero verificados "
                         "= FALHA, não sucesso — confira --fila/--publicados/--tudo.")
    elif len(universo) == 0:
        print(f"[aviso] 0 itens RESTANTES após a isenção ({n_isentados} isentado(s)) — "
              "universo foi medido; nada novo a verificar.")

    # registro-minuta nunca aprova
    if registro.get("MINUTA_AGUARDA_AVAL"):
        problemas.append("REGISTRO É MINUTA (MINUTA_AGUARDA_AVAL=true): aguarda aval do "
                         "Rafael; nenhum lote dele conta como aprovação.")
        indice = {}
    else:
        indice, prob_lotes = indice_aprovados(registro)
        problemas.extend(prob_lotes)
        if not indice:
            problemas.append("REGISTRO SEM NENHUM LOTE 'aprovado' válido: o gate não tem o que aceitar.")

    # órfãos + hashes
    orfaos, hash_ruim = [], []
    for id_ in universo:
        if id_ not in indice:
            orfaos.append(id_)
            continue
        lote, hash_registrado = indice[id_]
        if not hash_registrado:
            hash_ruim.append(f"{id_} (lote {lote}): aprovação registrada SEM hash — hash é obrigatório")
            continue
        ep = fontes.get(id_)
        if ep is None:
            hash_ruim.append(f"{id_} (lote {lote}): fonte do roteiro não encontrada em "
                             f"{args.fontes} — impossível conferir o hash")
            continue
        atual = hash_canonico(ep)
        if atual != hash_registrado:
            hash_ruim.append(f"{id_} (lote {lote}): hash divergente — aprovado "
                             f"{hash_registrado[:23]}…, fonte atual {atual[:23]}… "
                             "(a aprovação não cobre o roteiro editado)")

    if orfaos:
        problemas.append(f"{len(orfaos)} ITEM(NS) DA FILA SEM APROVAÇÃO REGISTRADA:\n    "
                         + "\n    ".join(sorted(orfaos)))
    for p in hash_ruim:
        problemas.append("HASH: " + p)

    # veredito
    print(f"Universo verificado: {len(universo)} item(ns) ({rotulo}); "
          f"aprovações válidas no registro: {len(indice)} id(s).")
    if problemas:
        print("\nREPROVADO — item sem registro não entra em reels.json. Motivos:")
        for i, p in enumerate(problemas, 1):
            print(f"  [{i}] {p}")
        return EXIT_REPROVADO
    print("OK: todos os itens do universo têm aprovação registrada e hash conferido.")
    return EXIT_OK


# ───────────────────────────── auto-teste semeado ─────────────────────────────

FIXTURE_EPS = '''# -*- coding: utf-8 -*-
# fixture do auto-teste de checar_aprovacoes.py — nunca publicar
EPS = [
 {"id": "ep_ok", "scenes": [{"k": "A", "vo": "controle negativo"}], "caption": "a"},
 {"id": "ep_hash_trocado", "scenes": [{"k": "B", "vo": "controle positivo de hash"}], "caption": "b"},
]
'''


def _roda(args_cli, env_extra=None):
    env = dict(os.environ)
    env[ENV_TESTE] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    if env_extra:
        env.update(env_extra)
    r = subprocess.run([sys.executable, ME] + args_cli,
                       capture_output=True, text=True, encoding="utf-8", env=env)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def auto_teste():
    """Controles semeados. O check só passa a valer depois que este harness OBSERVA as
    reprovações (exit 1) dos controles positivos e as aprovações (exit 0) dos negativos."""
    resultados = []
    falhas = []
    with tempfile.TemporaryDirectory() as tmp:
        fontes = os.path.join(tmp, "fontes")
        os.makedirs(fontes)
        with io.open(os.path.join(fontes, "episodios_fixture.py"), "w", encoding="utf-8") as f:
            f.write(FIXTURE_EPS)

        # hashes corretos vêm do PRÓPRIO caminho de CLI (valida --hash de quebra)
        rc, saida = _roda(["--hash", "ep_ok", "--fontes", fontes])
        if rc != 0:
            print("auto-teste ABORTADO: --hash ep_ok não rodou (exit %d)" % rc)
            return EXIT_REPROVADO
        hash_ok = saida.strip().splitlines()[-1].strip()
        rc, saida = _roda(["--hash", "ep_hash_trocado", "--fontes", fontes])
        if rc != 0:
            print("auto-teste ABORTADO: --hash ep_hash_trocado não rodou (exit %d)" % rc)
            return EXIT_REPROVADO

        def escreve(nome, obj):
            p = os.path.join(tmp, nome)
            with io.open(p, "w", encoding="utf-8") as f:
                json.dump(obj, f, ensure_ascii=False)
            return p

        def registro(lotes):
            return {"versao_schema": 1, "lotes": lotes}

        AVAL = {"aprovado_por": "Fixture Aprovador (auto-teste)",
                "evidencia": "fixture do --auto-teste — nunca publicar"}
        lote_ok = dict({"lote": "T-OK", "status": "aprovado",
                        "episodios": [{"id": "ep_ok", "hash_roteiro": hash_ok}]}, **AVAL)
        lote_legado = {"lote": "T-LEGADO", "status": "pendente_ratificacao",
                       "episodios": [{"id": "ep_legado_isento", "hash_roteiro": None}]}

        fila_ok = escreve("fila_ok.json", [{"id": "ep_ok"}])
        fila_orfao = escreve("fila_orfao.json", [{"id": "ep_ok"}, {"id": "teste_semeado_sem_aval"}])
        fila_hash = escreve("fila_hash.json", [{"id": "ep_hash_trocado"}])
        fila_vazia = escreve("fila_vazia.json", [])
        fila_sem_id = escreve("fila_sem_id.json", [{"id": "ep_ok"}, {"caption": "item sem id"}])
        fila_legado = escreve("fila_legado.json", [{"id": "ep_ok"}, {"id": "ep_legado_isento"}])
        fila_legado_e_orfao = escreve("fila_legado_e_orfao.json",
                                      [{"id": "ep_ok"}, {"id": "ep_legado_isento"},
                                       {"id": "teste_semeado_sem_aval"}])
        reg_ok = escreve("reg_ok.json", registro([lote_ok]))
        reg_hash_errado = escreve("reg_hash_errado.json", registro([
            dict({"lote": "T-HASH", "status": "aprovado",
                  "episodios": [{"id": "ep_hash_trocado", "hash_roteiro": hash_ok}]}, **AVAL)]))
        reg_minuta = escreve("reg_minuta.json",
                             dict(registro([lote_ok]), MINUTA_AGUARDA_AVAL=True))
        reg_extra = escreve("reg_extra.json", registro([lote_ok, dict({
            "lote": "T-EXTRA", "status": "aprovado",
            "episodios": [{"id": "ep_fora_da_fila", "hash_roteiro": hash_ok}]}, **AVAL)]))
        reg_sem_autor = escreve("reg_sem_autor.json", registro([
            {"lote": "T-SEM-AUTOR", "status": "aprovado",
             "episodios": [{"id": "ep_ok", "hash_roteiro": hash_ok}]}]))
        reg_com_legado = escreve("reg_com_legado.json", registro([lote_ok, lote_legado]))
        # trava só-Instagram (09/12/2026): o lote LEGADO-PRE-GATE está congelado em distribuicao_legado.json.
        # Um id REAL do lote congelado (lista inválida = LegadoInvalido aqui = auto-teste cai alto, sem prova).
        import distribuicao
        leg_real = distribuicao.carregar_legado()
        no_lote_e_na_fila = sorted(leg_real.lote_legado_pre_gate & leg_real.reels)
        if not no_lote_e_na_fila:
            # lista recongelada sem o lote em aprovacoes.json (estado válido): T12–T14 não se montam com id real
            print("auto-teste ABORTADO: o lote congelado LEGADO-PRE-GATE (distribuicao_legado.json) não tem nenhum id "
                  "que estava em reels.json no congelamento — os controles T12–T14 precisam de um. Se o lote saiu de "
                  "aprovacoes.json, tire também o --isentar-lote LEGADO-PRE-GATE do publish.yml/gate-aprovacoes.yml e "
                  "estes controles (decisão, não manutenção). Prova NÃO gravada.")
            return EXIT_REPROVADO
        congelado = no_lote_e_na_fila[0]                                       # do lote E da fila no congelamento
        fora_da_fila = sorted(leg_real.lote_legado_pre_gate - leg_real.reels)  # do lote, fora da fila (reel04…)
        nome_pre_gate = distribuicao.LOTE_LEGADO_PRE_GATE
        fila_pre_gate = escreve("fila_pre_gate.json", [{"id": "ep_ok"}, {"id": congelado}])
        reg_pre_gate_ok = escreve("reg_pre_gate_ok.json", registro([lote_ok, {
            "lote": nome_pre_gate, "status": "pendente_ratificacao",
            "episodios": [{"id": congelado, "hash_roteiro": None}]}]))
        # id do lote congelado que NÃO estava em reels.json (reel04–reel30): volta à fila sem aprovação -> reprova.
        # Sem lote fora da fila no congelamento, o controle usa um id sintético (o lote não o contém -> idem).
        volta = fora_da_fila[0] if fora_da_fila else "teste_id_fora_da_fila_no_congelamento"
        fila_pre_gate_volta = escreve("fila_pre_gate_volta.json", [{"id": "ep_ok"}, {"id": volta}])
        reg_pre_gate_volta = escreve("reg_pre_gate_volta.json", registro([lote_ok, {
            "lote": nome_pre_gate, "status": "pendente_ratificacao",
            "episodios": [{"id": congelado, "hash_roteiro": None}, {"id": volta, "hash_roteiro": None}]}]))
        # o id contrabandeado NÃO está na fila: sem a trava ele seria isentado em silêncio e o check passaria
        # (não é órfão) — só o congelamento do lote o reprova
        reg_pre_gate_novo = escreve("reg_pre_gate_novo.json", registro([lote_ok, {
            "lote": nome_pre_gate, "status": "pendente_ratificacao",
            "episodios": [{"id": congelado, "hash_roteiro": None},
                          {"id": "teste_id_novo_no_lote_congelado", "hash_roteiro": None}]}]))

        base = ["--fontes", fontes, "--aprovacoes"]

        # revisão 2b (09/12/2026): o import das fontes roda num processo FILHO. Um episodios*.py com os._exit(0) no
        # import encerrava o portão com exit 0 e sem veredito; uma lista que mistura episódio com elemento fora do
        # padrão sumia INTEIRA da varredura em silêncio. Cada controle tem a sua pasta de fontes (fixture + 1 módulo).
        def fontes_com(nome_mod, texto):
            pasta = os.path.join(tmp, "fontes_" + nome_mod)
            os.makedirs(pasta)
            for nome, conteudo in (("episodios_fixture.py", FIXTURE_EPS), (nome_mod + ".py", texto)):
                with io.open(os.path.join(pasta, nome), "w", encoding="utf-8") as f:
                    f.write(conteudo)
            return pasta
        fontes_saida = fontes_com("episodios_zz_saida", "import os\nos._exit(0)\n")
        fontes_mista = fontes_com("episodios_zz_mista", 'EPS_MISTA = [{"id": "ep_extra", "scenes": []}, '
                                                        '{"_nota": "separador"}]\n')

        # (rótulo, args, exit esperado, id semeado que deve aparecer na saída ou None)
        casos = [
            ("T1 controle POSITIVO: órfão semeado na fila TEM de reprovar",
             ["--fila", fila_orfao] + base + [reg_ok], EXIT_REPROVADO, "teste_semeado_sem_aval"),
            ("T2 controle POSITIVO: hash adulterado TEM de reprovar",
             ["--fila", fila_hash] + base + [reg_hash_errado], EXIT_REPROVADO, "ep_hash_trocado"),
            ("T3 controle POSITIVO: universo vazio TEM de reprovar",
             ["--fila", fila_vazia] + base + [reg_ok], EXIT_REPROVADO, None),
            ("T4 controle POSITIVO: registro-minuta TEM de reprovar",
             ["--fila", fila_ok] + base + [reg_minuta], EXIT_REPROVADO, None),
            ("T7 controle POSITIVO: item de fila sem campo 'id' TEM de reprovar",
             ["--fila", fila_sem_id] + base + [reg_ok], EXIT_REPROVADO, None),
            ("T8 controle POSITIVO (v1.5/M2): lote 'aprovado' sem aprovado_por+evidencia "
             "TEM de reprovar (gate autentica APROVAÇÃO, não só conteúdo)",
             ["--fila", fila_ok] + base + [reg_sem_autor], EXIT_REPROVADO, "T-SEM-AUTOR"),
            ("T9 controle POSITIVO (v1.5/M2): --isentar-lote NÃO absolve id novo órfão",
             ["--fila", fila_legado_e_orfao] + base + [reg_com_legado,
              "--isentar-lote", "T-LEGADO"], EXIT_REPROVADO, "teste_semeado_sem_aval"),
            ("T11 controle POSITIVO (v1.5/M2): --isentar-lote de lote INEXISTENTE reprova",
             ["--fila", fila_ok] + base + [reg_ok,
              "--isentar-lote", "T-FANTASMA"], EXIT_REPROVADO, "T-FANTASMA"),
            ("T12 controle POSITIVO (trava só-Instagram, 09/12/2026): id NOVO posto no lote congelado "
             "LEGADO-PRE-GATE reprova (a isenção não cresce sem mudar código)",
             ["--fila", fila_pre_gate] + base + [reg_pre_gate_novo,
              "--isentar-lote", nome_pre_gate], EXIT_REPROVADO, "teste_id_novo_no_lote_congelado"),
            ("T14 controle POSITIVO (trava só-Instagram, revisão 09/12/2026): id do lote congelado que NÃO estava "
             "em reels.json no congelamento (reel04–reel30) volta à fila sem aprovação e reprova (não é isentado)",
             ["--fila", fila_pre_gate_volta] + base + [reg_pre_gate_volta,
              "--isentar-lote", nome_pre_gate], EXIT_REPROVADO, volta),
            ("T15 controle POSITIVO (trava só-Instagram, revisão 2b): episodios*.py com os._exit(0) no import "
             "reprova e nomeia o módulo (antes: o portão saía 0, sem veredito)",
             ["--fila", fila_ok, "--fontes", fontes_saida, "--aprovacoes", reg_ok], EXIT_REPROVADO,
             "episodios_zz_saida"),
            ("T16 controle POSITIVO (trava só-Instagram, revisão 2b): lista que mistura episódio com elemento fora do "
             "padrão reprova e nomeia a lista (antes: a lista INTEIRA sumia da varredura em silêncio)",
             ["--fila", fila_ok, "--fontes", fontes_mista, "--aprovacoes", reg_ok], EXIT_REPROVADO, "EPS_MISTA"),
            ("T5 controle NEGATIVO: fila toda aprovada TEM de passar",
             ["--fila", fila_ok] + base + [reg_ok], EXIT_OK, None),
            ("T6 controle NEGATIVO segue válido: aprovação extra fora da fila não atrapalha",
             ["--fila", fila_ok] + base + [reg_extra], EXIT_OK, None),
            ("T10 controle NEGATIVO (v1.5/M2): legado isentado por flag passa até ratificação",
             ["--fila", fila_legado] + base + [reg_com_legado,
              "--isentar-lote", "T-LEGADO"], EXIT_OK, None),
            ("T13 controle NEGATIVO (trava só-Instagram): LEGADO-PRE-GATE só com ids congelados isenta e passa",
             ["--fila", fila_pre_gate] + base + [reg_pre_gate_ok,
              "--isentar-lote", nome_pre_gate], EXIT_OK, None),
        ]

        for rotulo, cli, esperado, semeado in casos:
            rc, saida = _roda(cli)
            ok = (rc == esperado) and (semeado is None or semeado in saida)
            resultados.append({"caso": rotulo, "exit_obtido": rc, "exit_esperado": esperado,
                               "id_semeado_visto": (semeado in saida) if semeado else None,
                               "passou": ok})
            print(("[passou] " if ok else "[FALHOU] ") + rotulo +
                  f"  (exit {rc}, esperado {esperado})")
            if not ok:
                falhas.append(rotulo)
                print("--- saída do caso que falhou ---")
                print(saida)
                print("--------------------------------")

    if falhas:
        print(f"\nAUTO-TESTE REPROVOU o próprio check ({len(falhas)} caso(s)). "
              "Prova NÃO gravada — o check continua sem valer.")
        return EXIT_REPROVADO

    n_pos = sum(1 for _, _, esperado, _ in casos if esperado == EXIT_REPROVADO)
    prova = {
        "script_sha256": sha256_arquivo(ME),
        "quando": datetime.now(timezone.utc).isoformat(),
        "resultados": resultados,
        "nota": (f"O check demonstrou reprovar os {n_pos} controles positivos semeados (exit 1 "
                 "observado em subprocesso real) e aprovar os negativos (exit 0). "
                 "Só a partir desta prova a execução normal passa a valer."),
    }
    with io.open(ARQ_PROVA, "w", encoding="utf-8") as f:
        json.dump(prova, f, ensure_ascii=False, indent=2)
    print(f"\nAUTO-TESTE OK: {len(casos)}/{len(casos)} controles com o exit esperado "
          f"({n_pos} reprovações observadas). Prova gravada em {ARQ_PROVA}.")
    return EXIT_OK


# ───────────────────────────── cli ─────────────────────────────

def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Gate de aprovação clínica: reprova (exit 1) item de fila sem aprovação registrada.")
    ap.add_argument("--fila", help="reels.json")
    ap.add_argument("--aprovacoes", help="aprovacoes.json")
    ap.add_argument("--publicados", help="state_published.json (universo = fila - publicados)")
    ap.add_argument("--fontes", help="diretório dos episodios_*.py (obrigatório: hash é dimensão do gate)")
    ap.add_argument("--tudo", action="store_true", help="verifica a biblioteca inteira, publicados inclusive")
    ap.add_argument("--isentar-lote", action="append", metavar="LOTE",
                    help="isenta do universo os ids do lote NOMEADO (ex.: LEGADO-PRE-GATE "
                         "até ratificação) — isenção declarada e impressa, nunca embutida; "
                         "repetível; lote inexistente REPROVA (v1.5/M2)")
    ap.add_argument("--auto-teste", action="store_true", help="roda os controles semeados e grava a prova")
    ap.add_argument("--hash", metavar="ID", help="imprime o hash canônico do episódio ID (exige --fontes)")
    args = ap.parse_args(argv)

    if args.auto_teste:
        return auto_teste()

    if args.hash:
        if not args.fontes:
            print("uso: --hash exige --fontes"); return EXIT_ERRO
        try:
            fontes, _, erros_import = carregar_fontes(args.fontes)
        except OSError as e:
            print(f"ERRO de ambiente ao importar fontes: {e}"); return EXIT_ERRO
        for erro in erros_import:
            print(f"[aviso] fonte não importou: {erro}", file=sys.stderr)
        ep = fontes.get(args.hash)
        if ep is None:
            print(f"id '{args.hash}' não encontrado nas fontes de {args.fontes}"); return EXIT_ERRO
        print(hash_canonico(ep))
        return EXIT_OK

    if not (args.fila and args.aprovacoes and args.fontes):
        ap.print_usage()
        print("erro: o check exige --fila, --aprovacoes e --fontes (hash é dimensão "
              "obrigatória do gate; checar só presença esconderia o ramo do texto editado)")
        return EXIT_ERRO
    return checar(args)


if __name__ == "__main__":
    sys.exit(main())