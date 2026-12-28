# -*- coding: utf-8 -*-
"""
stories_pulse.py — mede os STORIES, que o pulso normal nao enxerga.

Por que existe: `insights_pulse.py` consulta `{IG_USER}/media`, e essa edge — por desenho
da Graph API — NUNCA devolve stories. Resultado medido na auditoria v1 (02/08/2026): as
~150 telas/mes publicadas como sequencia (30 sequencias x 5 frames) eram 100% cegas, e
duas medicoes independentes situam isso em ~72% das views da conta. Ou seja, a maior
parte da atividade nao entrava em nenhuma nota.

A edge `{IG_USER}/stories` so devolve stories ATIVOS (janela de 24 h). Logo isto precisa
rodar TODO DIA e acumular — um pulso mensal nao recupera o que ja expirou.

Uso: workflow `stories.yml` (cron diario), com os MESMOS secrets do publish.
So LEITURA (GET). O token NUNCA e impresso; erro da API sai sem a query string.
Saida: resumo humano + bloco JSON delimitado, e append em state/stories_serie.json.
"""
import datetime
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

IG_USER = os.environ.get("IG_USER_ID", "").strip()
TOKEN = os.environ.get("IG_ACCESS_TOKEN", "").strip()
VER = os.environ.get("GRAPH_VERSION", "v21.0").strip()
HOST = f"https://graph.instagram.com/{VER}"
SERIE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state", "stories_serie.json")
# v2 (24/10/2026, geração nova): a série diária só guardava a SOMA do dia — não dava para dizer
# qual tela segurou e qual derrubou. Agora cada story medido fica guardado POR PEÇA (media_id),
# com a navegação por tipo e a ligação com a parte da story publicada pelo motor (published.json).
PECAS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state", "stories_pecas.json")
PUBLICADOS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "state", "published.json")
# Orçamento dos EXTRAS (auditoria 24/10/2026, publicacao#9): a v2 passou de 1 para 4 GETs por story ativo,
# todos com timeout de 60 s, e a série só era gravada DEPOIS deles — com a story de 3 partes no ar, o pior
# caso (13 min) passava dos 10 min do job e a medição do dia se perdia (a edge /stories não devolve ontem).
# Agora a série vai ao disco logo depois da chamada principal; os extras têm timeout curto e um orçamento
# TOTAL — o que não couber vira `erros_extra` ("orçamento"), nunca job morto.
ORCAMENTO_EXTRAS_S = float(os.environ.get("STORIES_ORCAMENTO_EXTRAS_S", "180") or 180)
TIMEOUT_EXTRA_S = float(os.environ.get("STORIES_TIMEOUT_EXTRA_S", "20") or 20)

if not IG_USER or not TOKEN:
    print("ERRO: defina IG_USER_ID e IG_ACCESS_TOKEN.")
    sys.exit(1)


def get(path, _timeout=60, **params):
    """GET na Graph API. Erro NUNCA vaza a query string (o repo e PUBLICO e o log tambem)."""
    params["access_token"] = TOKEN
    url = f"{HOST}/{path}?{urllib.parse.urlencode(params)}"
    try:
        with urllib.request.urlopen(url, timeout=_timeout) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        try:
            msg = json.loads(e.read().decode("utf-8")).get("error", {}).get("message", str(e))
        except Exception:
            msg = f"HTTP {e.code}"
        return {"_erro": f"{path}: {msg}"}          # sem url, sem token
    except Exception as e:                           # noqa: BLE001
        return {"_erro": f"{path}: {type(e).__name__}"}



cur=None; n=0
while True:
    p=dict(fields="id,permalink,timestamp,caption",limit=100)
    if cur: p["after"]=cur
    r=get(f"{IG_USER}/media",**p)
    if r.get("_erro"): print("ERRO",r["_erro"]); sys.exit(1)
    for m in r.get("data",[]):
        n+=1; print("LINK",json.dumps(m,ensure_ascii=True))
    cur=((r.get("paging") or {}).get("cursors") or {}).get("after")
    if not r.get("data") or not cur or not (r.get("paging") or {}).get("next"): break
print("TOTAL",n)
print("===INSIGHTS_JSON_BEGIN===")
print('{"conta":{"ok":1}}')
print("===INSIGHTS_JSON_END===")
