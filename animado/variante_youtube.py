# -*- coding: utf-8 -*-
"""Variante YOUTUBE de um episódio animado: `python -m animado.variante_youtube <id> [--previa] [--manter-vermelho]`.

Pedido p1795906700994 (chat do YouTube, com o OK do Dr. de 28/11/2026; Coordenação sem objeção em 29/11):
  * o vídeo do YouTube NÃO tem a frase narrada de envio ("Manda pra quem…"), nem o aviãozinho, nem o som
    dele: a cena é cortada no instante em que o cartão final do Instagram entraria;
  * no lugar entra um cartão de 2 s, sem narração, com nome, "Médico ortopedista", CRM-SP/RQE, o handle
    do canal ativo (@dr.rafaelvargas: o @rafaelvargasmd leva a um canal parado) e o aviso de conteúdo
    educativo/voz digital (regra de 09/11: identificação na tela);
  * nos 5 episódios que o chat do YouTube segurou (decisão do Dr. de 29/11), o vermelho DE ALERTA vira âmbar:
    só cores exatas da tabela TROCA_ALERTA (vermelho que é conteúdo clínico, vaso, coágulo, brinquedo, fica).

Por que é um módulo À PARTE e por PATCH EM TEMPO DE EXECUÇÃO: o hash do motor de cada reel do Instagram
(checar_entretenimento.hash_motor) é o dos módulos que a cena importa. Editar cf_comum/base/som para
ganhar um "modo YouTube" mudaria esse hash e obrigaria a re-renderizar a fila inteira. Este arquivo não
é importado por nenhuma cena; ele troca, NESTE processo e ANTES de importar a cena, `base.codificar`,
`som.mixar`, `cf_comum.interface` (só para ler a `nota`) e, quando pedido, `skia.ColorSetARGB`. O render do Instagram (animado.render) segue intocado.

Como acha o corte: o cartão final de TODA cena desenha "CRM-SP 226103 · RQE 137901 · @rafaelvargasmd"
(base.cartao_id, cf_comum.interface e as cópias das séries). O primeiro quadro que desenha esse texto é o
início do cartão = início da CTA. Sem esse texto em nenhum quadro, a variante ABORTA (não sai vídeo do
YouTube com a CTA do Instagram dentro).

Saída: reels/_yt_<id>.mp4 + reels/_yt_<id>.json (hash do episódio, hash do motor do IG + desta variante,
textos desenhados, so_instagram). NUNCA entra em reels.json (condição da Coordenação: viraria peça de todos os motores).

TRAVA SÓ-INSTAGRAM (09/12/2026; decisão do Dr. de 08/12, p1796784743445: regenerativa e rosto gravado só no
Instagram): logo depois de obter o episódio, a variante ABORTA (SystemExit) se ele tiver so_instagram true, familia
'regenerativa' ou formato 'gravado' (grafia normalizada; valor fora da lista fechada prende) — ou se for episódio novo
ou legado REESCRITO (hash diferente do congelado) sem so_instagram explícito, se houver outra cópia do id com conteúdo
diferente em algum episodios*.py, ou se o item de reels.json/posts.json de mesmo id disser so_instagram: true (regra
em distribuicao.recusar_fora_do_instagram).
"""
import argparse
import datetime as dt
import hashlib
import importlib
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8", errors="replace")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import numpy as np  # noqa: E402
import skia  # noqa: E402

HANDLE_IG = "@rafaelvargasmd"
HANDLE_YT = "@dr.rafaelvargas"
CARTAO_DUR = 2.0            # s de cartão sem narração
FADE_VOZ = 0.08             # s: rampa da voz antes do corte (sem estalo)
AMBAR = (255, 176, 32)      # #FFB020

TEXTOS_CARTAO = (
    "Dr. Rafael Vargas · Médico ortopedista",
    "CRM-SP 226103 · RQE 137901",
    f"YouTube {HANDLE_YT}",
    "Conteúdo educativo · não substitui avaliação médica · voz digital (IA)",
)


# ------------------------------------------------------------------ cor
# Troca SÓ as cores EXATAS de alerta (revisão de 29/11: a faixa HSV pegava a vermelhidão que o vídeo do pino
# ENSINA, vaso, coágulo e brinquedo, e piscava em interpolações). E só nos episódios que o chat do YouTube
# pediu (decisão do Dr. de 29/11), ou com --sem-vermelho. Cor fora desta tabela não muda.
EPISODIOS_SEM_VERMELHO = {"cf_crianca_mancando", "cf_regra_milimetro", "cf_fixador_circular", "cf_pernas_x_o",
                          "cf_osgood_sever"}
TROCA_ALERTA = {
    (0xFF, 0x5A, 0x5F): (0xFF, 0xB0, 0x20),   # VERMELHO (base/cf_alongamento) e DOR do osgood -> âmbar
    (0xFF, 0x6A, 0x4D): (0xFF, 0xB0, 0x20),   # luz vermelha do semáforo (cf_crianca_mancando)
    (0xFF, 0x8A, 0x8D): (0xFF, 0xC8, 0x70),   # texto/contorno de alerta claro
    (0xFF, 0xA3, 0xA6): (0xFF, 0xD0, 0x8A),   # DOR_TXT (osgood)
    (0x3B, 0x1D, 0x23): (0x3D, 0x2E, 0x14),   # luz vermelha APAGADA do semáforo
}


# Por episódio, quando o âmbar apaga uma ESCALA de urgência (chat do YouTube, 29/11): no semáforo do
# cf_crianca_mancando o topo ("no mesmo dia") virava matiz 38°, menos quente que a luz do meio (LARANJA, 24°)
# e quase igual à de baixo (OURO, 41°). Lá o vermelho vira laranja-vermelho (235,95,35: matiz 18°, G>90,
# fora da régua de vermelho do YouTube), o mais quente dos três; os selos PEDE PRESSA / NO MESMO DIA também.
TROCA_POR_EPISODIO = {
    "cf_crianca_mancando": {
        (0xFF, 0x5A, 0x5F): (235, 95, 35),
        (0xFF, 0x6A, 0x4D): (235, 95, 35),
        (0xFF, 0x8A, 0x8D): (250, 150, 105),
        (0x3B, 0x1D, 0x23): (62, 30, 16),
    },
}


def trocar_vermelho(ep_id=""):
    orig = skia.ColorSetARGB
    tabela = {**TROCA_ALERTA, **TROCA_POR_EPISODIO.get(ep_id, {})}

    def color_set_argb(a, r, g, b):
        r, g, b = tabela.get((int(r), int(g), int(b)), (r, g, b))
        return orig(a, r, g, b)
    skia.ColorSetARGB = color_set_argb
    return orig


# ------------------------------------------------------------------ captura do pipeline da cena
class Captura:
    notas = set()       # `nota` passada a cf_comum.interface (ex.: atribuição de caso publicado)
    mixes = []          # [(fn_original, args, kwargs)] de cada mix pedido pela cena
    pedido = None       # (quadro_fn, total, wav, mp4) do codificar


def _embrulhar_mix(fn):
    """Na 1ª passada o mix só é ANOTADO (devolve silêncio do tamanho certo): o mix de verdade sai uma vez,
    já cortado, em remixar(). O som.mixar é o passo mais lento do render."""
    def mix(*a, **k):
        Captura.mixes.append((fn, a, k))
        from animado import som
        dur = a[1] if len(a) > 1 else k.get("dur")
        return np.zeros(int(float(dur) * som.SR))
    mix._yt = True
    return mix


def instalar(base, som):
    """Troca codificar e os mixadores ANTES de a cena ser importada (as cenas fazem `from .base import
    codificar`, que liga o nome no import)."""
    orig_cod = base.codificar

    def codificar(quadro_fn, total, wav, mp4, registro=None):
        Captura.pedido = (quadro_fn, total, wav, mp4)
    base.codificar = codificar
    som.mixar = _embrulhar_mix(som.mixar)
    return orig_cod


def embrulhar_interface():
    """cf_comum.interface(…, nota=…) põe uma linha extra no cartão final (cf_transporte_osseo: atribuição do caso).
    O cartão do YouTube tem de repetir essa linha. Instalar ANTES de importar a cena (from-import)."""
    from animado import cf_comum
    orig = cf_comum.interface

    def interface(cv, t, T, blocos, destaque, nota=""):
        if nota:
            Captura.notas.add(nota)
        return orig(cv, t, T, blocos, destaque, nota=nota)
    cf_comum.interface = interface


def embrulhar_mixadores_da_cena(mod):
    """Séries com mix próprio (mixar_cl, mixar_jogo, mixar da série VAR): embrulha toda função `mixar*`
    dos módulos animado.* já carregados, para o corte refazer o mix com a voz cortada."""
    for nome, m in list(sys.modules.items()):
        if not nome.startswith("animado.") or m is None or nome.endswith("variante_youtube"):
            continue
        for attr in dir(m):
            if attr.startswith("mixar") and callable(getattr(m, attr)) and not getattr(getattr(m, attr), "_yt", False):
                f = _embrulhar_mix(getattr(m, attr)); f._yt = True
                setattr(m, attr, f)


# ------------------------------------------------------------------ corte e cartão
def textos_do_quadro(quadro_fn, t, base):
    surf = skia.Surface(base.W, base.H); reg = set()
    cv = surf.getCanvas(); cv.clear(base.C(base.BG_OUT))
    quadro_fn(base.CanvasRegistrador(cv, reg), t)
    return reg


def achar_corte(quadro_fn, total, base):
    """1º quadro com o handle do Instagram (início do cartão final). Varre de trás para a frente."""
    fps = base.FPS; n = int(total * fps)
    tem = lambda i: any(HANDLE_IG in s for s in textos_do_quadro(quadro_fn, i / fps, base))
    if not tem(n - 1):
        raise SystemExit("ABORTADO: o último quadro não desenha o cartão final do Instagram — não sei onde a CTA começa.")
    i = n - 1
    passo = fps // 3                       # 1/3 s para trás até sair do cartão, depois quadro a quadro
    while i - passo >= 0 and tem(i - passo):
        i -= passo
    while i - 1 >= 0 and tem(i - 1):
        i -= 1
    if i < fps * 5:
        raise SystemExit(f"ABORTADO: cartão final começaria em {i / fps:.2f}s — corte implausível.")
    return i / fps


FOLGA_CTA = 0.5            # s antes do início da VOZ da CTA


def inicio_voz_cta(som, t_cartao):
    """(início da fala da CTA, fim da fala anterior) na voz capturada. A CTA é o último trecho de voz que começa
    até 0,5 s depois do cartão do IG (o cartão entra em manda-0,15), depois de um silêncio de 0,15 s ou mais.
    O silêncio antes do "Manda" varia por série (1,6 s no cf_comum; 0,22 s no mito colou_torto)."""
    if not Captura.mixes:
        return None, None
    voz = np.abs(np.asarray(Captura.mixes[-1][1][0], dtype=float))
    jan = int(0.02 * som.SR)
    n = len(voz) // jan
    if n < 10:
        return None, None
    env = voz[:n * jan].reshape(n, jan).max(axis=1)
    idx = np.nonzero(env > 0.03 * env.max())[0]
    if len(idx) < 2:
        return None, None
    cortes = np.nonzero(np.diff(idx) * 0.02 >= 0.15)[0]
    pares = [(idx[g + 1] * 0.02, (idx[g] + 1) * 0.02) for g in cortes]     # (início do trecho, fim do anterior)
    antes = [x for x in pares if x[0] <= t_cartao + 0.5]
    return antes[-1] if antes else (None, None)


def cartao_yt(cv, a, base, nota=""):
    W = base.W
    rr = skia.RRect.MakeRectXY(skia.Rect(120, 760, W - 120, 1000 + (46 if nota else 0)), 30, 30)
    cv.drawRRect(rr, base.paint("#0B1824", int(235 * a)))
    cv.drawRRect(rr, base.paint(base.OURO, int(255 * a), "stroke", 3))
    base.texto(cv, TEXTOS_CARTAO[0], W / 2, 830, "black", 40, "#FFFFFF", int(255 * a))
    base.texto(cv, TEXTOS_CARTAO[1], W / 2, 880, "semi", 32, base.OURO, int(255 * a))
    base.texto(cv, TEXTOS_CARTAO[2], W / 2, 930, "semi", 32, "#FFFFFF", int(255 * a))
    base.texto(cv, TEXTOS_CARTAO[3], W / 2, 972, "reg", 22, "#FFFFFF", int(170 * a))
    if nota:
        base.texto(cv, nota, W / 2, 1018, "semi", 24, "#9CC9FF", int(230 * a))


# O fundo do cartão é o ÚLTIMO quadro antes do corte (continuidade). 29/11: congelar 0,45 s antes (para fugir do
# pré-escurecimento das cenas) fazia o quadro VOLTAR ao brilho pleno no corte e escurecer de novo — piscada que
# o chat do YouTube mediu (cf_fixador_circular: tíbia 96 → 44 → 96 → 43). O escurecimento segue de onde estava.


def quadro_cortado(quadro_fn, t_corte, base, nota=""):
    congelado = t_corte - 1.0 / base.FPS

    def q(cv, t):
        if t < t_corte:
            quadro_fn(cv, t); return
        quadro_fn(cv, congelado)
        a = base.prog(t, t_corte, t_corte + 0.35)
        cv.drawRect(skia.Rect(0, 0, base.W, base.H), base.paint(base.BG_OUT, int(190 * a)))
        cartao_yt(cv, a, base, nota)
    return q


def remixar(t_corte, total_novo, som):
    """Refaz o ÚLTIMO mix da cena com a voz cortada em t_corte (rampa) e sem efeitos a partir do corte."""
    if not Captura.mixes:
        raise SystemExit("ABORTADO: a cena não passou por nenhum mixador conhecido — não sei cortar a voz.")
    fn, a, k = Captura.mixes[-1]
    a = list(a)
    voz = np.array(a[0], dtype=float).copy()
    fim = int(t_corte * som.SR); rampa = int(FADE_VOZ * som.SR)
    if fim < len(voz):
        ini = max(0, fim - rampa)
        voz[ini:fim] *= np.linspace(1.0, 0.0, fim - ini)
        voz[fim:] = 0.0
    a[0] = voz
    a[1] = total_novo
    if len(a) > 2:
        a[2] = [e for e in a[2] if e[0] < t_corte - 0.05]
    elif "eventos" in k:
        k = dict(k, eventos=[e for e in k["eventos"] if e[0] < t_corte - 0.05])
    return fn(*a, **k)


def hash_variante(ep):
    import checar_entretenimento as ce
    h = hashlib.sha256(ce.hash_motor(ep).encode())
    h.update(open(os.path.abspath(__file__), "rb").read().replace(b"\r\n", b"\n"))
    return "sha256:" + h.hexdigest()


def main():
    ap = argparse.ArgumentParser(description="Variante YouTube (sem CTA narrada, cartão com @dr.rafaelvargas).")
    ap.add_argument("id")
    ap.add_argument("--previa", action="store_true", help="só PNGs: 1 s antes do corte, o corte e o cartão")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--manter-vermelho", action="store_true", help="não troca o vermelho nem nos episódios da lista")
    g.add_argument("--sem-vermelho", action="store_true", help="troca o vermelho de alerta também fora da lista")
    ap.add_argument("--tmp", default="")
    ap.add_argument("--tempos", default="", help="com --previa: tempos extras em s, separados por vírgula")
    a = ap.parse_args()

    from animado import render as R
    import distribuicao as D
    ep = R.episodio(a.id)
    # TRAVA SÓ-INSTAGRAM (09/12/2026; decisão do Dr. de 08/12, p1796784743445): so_instagram true, familia
    # 'regenerativa' ou formato 'gravado' — no episódio, em QUALQUER cópia dele ou no item de fila de mesmo id —, ou
    # episódio novo/reescrito sem so_instagram explícito, NÃO vira vídeo do YouTube.
    # Logo depois de obter o episódio: nem portão CFM, nem cena, nem arquivo em reels/ (SystemExit).
    D.recusar_fora_do_instagram(ep, "YouTube")
    if ep["formato"] == "conversa":
        raise SystemExit("ERRO: CONVERSA está aposentada; a variante cobre as cenas.")
    R.portao_cfm(ep)
    sem_vermelho = not a.manter_vermelho and (a.sem_vermelho or ep["id"] in EPISODIOS_SEM_VERMELHO)
    if sem_vermelho:
        trocar_vermelho(ep["id"])
    from animado import base, som
    orig_cod = instalar(base, som)
    embrulhar_interface()
    mod = importlib.import_module(f"animado.{ep['cena']}")
    embrulhar_mixadores_da_cena(mod)

    tmp = a.tmp or os.path.join(ROOT, ".animado_tmp", "yt_" + ep["id"])
    os.makedirs(tmp, exist_ok=True)
    mp4 = os.path.join(ROOT, "reels", f"_yt_{ep['id']}.mp4")
    parcial = mp4 + ".parcial.mp4"
    mod.render(ep, parcial, tmp, previa=False)          # só captura: o codificar trocado não grava nada
    if not Captura.pedido:
        raise SystemExit("ABORTADO: a cena não chamou base.codificar.")
    quadro_fn, total, wav, _ = Captura.pedido
    t_cartao = achar_corte(quadro_fn, total, base)
    # 01/12 (chat do YouTube, cf_cameralenta_ponta_pes): a cena de CTA de algumas séries ENTRA antes do cartão
    # com o handle (pé grande e chão colorido de 29,10 s, cartão só em 29,37 s) — o 1º quadro com o handle não
    # basta. O corte vai para o que vier antes: o cartão ou FOLGA_CTA antes da voz do "Manda" (silêncio garantido).
    t_voz, fim_antes = inicio_voz_cta(som, t_cartao)
    if t_voz is None or not (t_cartao - 1.0 <= t_voz <= t_cartao + 0.5):
        raise SystemExit(f"ABORTADO: início da voz da CTA não achado/implausível ({t_voz}) perto do cartão ({t_cartao:.2f}s).")
    # nunca antes do fim da frase anterior (+ a rampa da voz): o corte não pode comer a última palavra
    t_corte = min(t_cartao, max(fim_antes + FADE_VOZ + 0.02, t_voz - FOLGA_CTA))
    t_corte = round(t_corte * base.FPS) / base.FPS
    print(f"  cartão do IG em {t_cartao:.2f}s · fala anterior até {fim_antes:.2f}s · voz da CTA em {t_voz:.2f}s "
          f"· corte em {t_corte:.2f}s")
    total_novo = t_corte + CARTAO_DUR
    print(f"{ep['id']}: IG {total:.2f}s → YouTube {total_novo:.2f}s (corte da CTA em {t_corte:.2f}s)")
    if len(Captura.notas) > 1:
        raise SystemExit(f"ABORTADO: mais de uma nota de cartão {sorted(Captura.notas)}")
    nota = next(iter(Captura.notas), "")
    q = quadro_cortado(quadro_fn, t_corte, base, nota)

    if a.previa:
        saidas = base.previas(q, [max(0, t_corte - 1.0), t_corte - 0.04, t_corte + 0.5, total_novo - 0.1]
                              + [float(x) for x in a.tempos.split(",") if x.strip()],
                              tmp, "yt_" + ep["id"])
        print("prévias:", *saidas, sep="\n  ")
        return 0

    wav_yt = os.path.join(tmp, f"{ep['id']}_yt.wav")
    som.gravar_wav(wav_yt, remixar(t_corte, total_novo, som))
    reg = set()
    try:
        orig_cod(q, total_novo, wav_yt, parcial, registro=reg)
        from checar_dur import duracao_mp4
        import checar_entretenimento as ce
        real = duracao_mp4(parcial)
        if not real or abs(real - total_novo) > 1.0:
            raise SystemExit(f"ERRO: o vídeo saiu com {real}s, esperado ~{total_novo:.1f}s")
        vaza = sorted(s for s in reg if HANDLE_IG in s)
        if vaza:
            raise SystemExit(f"ERRO: o handle do Instagram ainda aparece no vídeo do YouTube: {vaza}")
        fora = [s for s in ce.tela_fora_do_episodio(ep, sorted(reg)) if s not in TEXTOS_CARTAO and s != nota]
        if fora:
            raise SystemExit(f"ERRO: texto desenhado fora do episódio {fora[:8]}")
    except BaseException:
        if os.path.exists(parcial):
            os.remove(parcial)
        print(f"variante YouTube de {ep['id']} FALHOU — {mp4} ficou intocado")
        raise
    os.replace(parcial, mp4)
    irmao = mp4[:-4] + ".json"
    with open(irmao, "w", encoding="utf-8", newline="\n") as f:
        # so_instagram (09/12/2026): o resultado da trava para ESTE episódio (False — se fosse True a variante teria
        # parado no começo); o gate_youtube e quem consome reels/_yt_*.json conferem o campo
        json.dump({"id": ep["id"], "plataforma": "youtube", "so_instagram": D.so_instagram(ep),
                   "hash_episodio": ce.hash_episodio(ep),
                   "hash_motor_ig": ce.hash_motor(ep), "hash_variante": hash_variante(ep),
                   "corte_cta_s": round(t_corte, 2), "dur": round(real, 2), "sem_vermelho": sem_vermelho,
                   "textos_tela": sorted(reg),
                   "renderizado_em": dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")},
                  f, ensure_ascii=False, indent=1)
        f.write("\n")
    print(f"OK {mp4} | {real:.1f}s | {os.path.getsize(mp4) / 1e6:.1f} MB | irmão {os.path.basename(irmao)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
