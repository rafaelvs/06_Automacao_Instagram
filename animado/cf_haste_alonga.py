# -*- coding: utf-8 -*-
"""COMO FUNCIONA — "Alongar o osso sem aparelho por fora?" (haste intramedular que alonga).

Mesmo estilo e mesmas peças das cenas aprovadas (tíbia marfim do cf_alongamento, osso novo dourado
com estrias pelo desenha_regenerado, anel/fio/haste/porca do fixador, brilhos, legenda karaokê, CTA
com aviãozinho). O que a cena mostra, cada coisa disparada pela palavra falada:
  * capa: a tíbia inteira; "aparelho": três anéis FANTASMA (só contorno tracejado) em volta dela;
    "fora": eles se apagam — a pergunta é sem aparelho por fora;
  * "haste": o osso vira um corte esquemático (canal em marfim mais escuro, nada de exame
    simulado: sem fundo preto, filme ou osso translúcido) e a haste desce pelo canal; dois
    parafusos de travamento em cima e dois embaixo; "dentro": HASTE POR DENTRO;
  * "cortado": tracejado âmbar piscando (nada de vermelho: sugeriria sangue/ferida) no meio da diáfise, clarão e fenda fina (sem sangue, sem
    fragmento); "planejado": CORTE PLANEJADO;
  * "abrindo … dia": a parte de baixo desce em passinhos (um clique cada, sem contador) e a parte
    interna da haste aparece, telescópica, saindo da parte externa; a junção brilha a cada passo;
    "milímetro": cartão 'cerca de' / 1 MM POR DIA com calendário (ritmo do método, já usado em
    cf_regra_milimetro; nenhum ganho total, nenhum centímetro);
  * "espaço": o vão pisca; "forma … novo": o vão se enche de osso novo dourado com estrias (a
    haste continua visível passando por ele) — OSSO NOVO; "fixador": um anel fantasma pulsa uma vez
    em volta do vão (a mesma biologia do fixador);
  * "indicação/depende": A INDICAÇÃO DEPENDE DE (título no alto); "osso", "idade", "caso": um chip por palavra (sem check);
  * "Fixador externo … haste": a cena vira um lado a lado — à esquerda a tíbia com fixador circular
    (FIXADOR EXTERNO), à direita a mesma tíbia com a haste (HASTE), as duas com o MESMO osso novo no
    vão; "biologia": os dois vãos brilham juntos — MESMA BIOLOGIA.
Nada de altura, estatura, ganho total ou promessa de resultado. Desenho ilustrativo.
Cena PRESA ao roteiro pelas palavras-âncora (roteiro sem elas = KeyError, não vídeo torto).
Todo texto desenhado está em ep["tela"] (o render recusa o vídeo se não estiver).
"""
import math

import skia

from .cf_alongamento import (BG_OUT, W, C, ACO, ACO_ESC, ACO_HL, CX, F_BLACK, F_SEMI, HASTE, NOVO_G, OSSO_B, OSSO_C,
                             OSSO_L, OURO, anel, brilhos, clamp, desenha_regenerado, e_back,
                             e_inout, e_out, fios, fundo, haste, larg_texto, lerp, paint, path_osso_inf,
                             path_osso_sup, porca, prog, sombra_osso, texto)
from .cf_comum import fazer_render, interface, selo_como_funciona
from .cf_fratura_cola import calendario

# ------------------------------------------------------------------ sincronia com a fala
ANCORAS = {
    "aparelho": ("aparelho", 1, False), "fora": ("fora", 1, False), "sim": ("sim", 1, False),
    "haste": ("haste", 1, False), "dentro": ("dentro", 1, False), "cortado": ("cortado", 1, False),
    "planejado": ("planejado", 1, False), "abrindo": ("abrindo", 1, False), "devagar": ("devagar", 1, False),
    "cerca": ("cerca", 1, False), "milimetro": ("milímetro", 1, False), "dia": ("dia", 1, False),
    "espaco": ("espaço", 1, False), "forma": ("forma", 1, False), "novo": ("novo", 1, False),
    "fixador": ("fixador", 1, False), "indicacao": ("indicação", 1, False), "osso5": ("osso", 5, False),
    "idade": ("idade", 1, False), "caso": ("caso", 1, False), "fixador2": ("fixador", 2, False),
    "haste3": ("haste", 3, False), "mesma": ("mesma", 1, False), "biologia": ("biologia", 1, False),
    "manda": ("manda", 1, False),
}
DESTAQUE = {"alongar", "haste", "dentro", "cortado", "planejado", "abrindo", "devagar", "milímetro", "dia",
            "novo", "fixador", "depende", "idade", "caso", "externo", "mesma", "biologia"}

# ------------------------------------------------------------------ textos de tela (todos em ep["tela"])
T_DENTRO = "HASTE POR DENTRO"
T_CORTE = "CORTE PLANEJADO"
T_CERCA, T_MM = "cerca de", "1 MM POR DIA"
T_NOVO = "OSSO NOVO"
T_DEPENDE = "A INDICAÇÃO DEPENDE DE"
T_CHIPS = ("OSSO", "IDADE", "CASO")
T_FIX, T_HASTE = "FIXADOR EXTERNO", "HASTE"
T_BIO = "MESMA BIOLOGIA"
T_ILUS = "desenho ilustrativo"

FUNDO_CARTAO = "#0B1824"
AZUL = "#9CC9FF"
AMBAR = "#7A5420"
AMBAR_CL = "#FFC46B"                  # corte: âmbar claro (vermelho sugeriria sangue/ferida)
CANAL = "#C9B48D"

# ------------------------------------------------------------------ geometria (mundo, antes da câmera)
Y_TOPO, Y_CORTE, Y_BASE = 300, 735, 1150
GAP_MAX = 90                         # o quanto o vão abre na animação (esquemático; NÃO vai para a tela)
FENDA = 8
N_PASSOS = 12                         # passinhos (um clique cada; sem contador)
FOCO = 800
H2 = HASTE / 2
TUBO = (338, 800)                     # parte externa da haste (presa à parte de cima)
HASTE_W, MIOLO_W = 26, 16
MIOLO = (560, 1035)                   # parte interna (presa à parte de baixo; desce com ela)
PARAF_SUP, PARAF_INF = (420, 470), (985, 1030)
Y_AN = (390, 590, 880, 1080)          # anéis do fixador (vinheta do lado a lado)
X_COL = 820                           # centro da coluna de rótulos


# ------------------------------------------------------------------ tempo e câmera
def janela_abre(T):
    return T["abrindo"] + 0.05, T["dia"] + 0.35


def gap(t, T):
    """Afastamento das partes: fenda do corte + passinhos (anda e para)."""
    fenda = FENDA * e_out(prog(t, T["cortado"] + 0.05, T["cortado"] + 0.25))
    t0, t1 = janela_abre(T)
    k = prog(t, t0, t1) * N_PASSOS
    i = math.floor(k)
    passo = (GAP_MAX - FENDA) * (min(i, N_PASSOS) + (e_inout(clamp((k - i) / 0.45)) if i < N_PASSOS else 0)) / N_PASSOS
    return fenda + passo


def t_passo(T, i):
    t0, t1 = janela_abre(T)
    return lerp(t0, t1, i / N_PASSOS)


def camera(t, T):
    """-> (x na tela do eixo, y na tela do FOCO, escala). Capa: centrado; no "sim" vai para a esquerda
    (libera a coluna de rótulos); no "Fixador externo" vai para a vaga da direita do lado a lado."""
    a = e_inout(prog(t, T["sim"] - 0.1, T["sim"] + 0.7))
    b = e_inout(prog(t, T["fixador2"] - 0.2, T["fixador2"] + 0.7))
    tremor = 0.0
    k = t - (T["cortado"] + 0.1)
    if 0 <= k < 0.35:
        tremor = 8 * math.sin(k * 70) * (1 - k / 0.35)
    x = lerp(lerp(540, 390, a), 790, b) + tremor
    y = lerp(770, 700, b)
    s = lerp(0.80, 0.52, b)
    return x, y, s


def na_tela(cam, x, y):
    px, yc, s = cam
    return px + (x - CX) * s, yc + (y - FOCO) * s


# ------------------------------------------------------------------ desenho do osso
def peca(cv, pth):
    cv.drawPath(pth, paint("#000000", 70, blur=14))
    cv.drawPath(pth, paint(OSSO_C, shader=sombra_osso()))
    cv.drawPath(pth, paint(OSSO_L, 150, "stroke", 2.5))


def canal(cv, pth, y0, y1, a):
    """Corte esquemático: o canal do osso em marfim mais escuro (não é imagem de exame)."""
    if a <= 0 or y1 <= y0:
        return
    cv.save(); cv.clipPath(pth, skia.ClipOp.kIntersect, True)
    cv.drawRect(skia.Rect(CX - 24, y0, CX + 24, y1), paint(CANAL, int(255 * a)))
    cv.drawLine(CX - 24, y0, CX - 24, y1, paint(OSSO_L, int(150 * a), "stroke", 2))
    cv.drawLine(CX + 24, y0, CX + 24, y1, paint(OSSO_L, int(150 * a), "stroke", 2))
    cv.restore()


def parafuso(cv, y, a):
    if a <= 0:
        return
    cv.drawLine(CX - 78, y, CX + 70, y, paint("#000000", int(80 * a), "stroke", 12, blur=4))
    cv.drawLine(CX - 78, y, CX + 70, y, paint("#8FA3B8", int(255 * a), "stroke", 9))
    xx = CX - 66
    while xx < CX + 66:
        cv.drawLine(xx, y - 4, xx + 3, y + 4, paint(ACO_ESC, int(200 * a), "stroke", 1.6)); xx += 9
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX - 92, y - 11, CX - 76, y + 11), 4, 4), paint(ACO, int(255 * a)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX - 92, y - 11, CX - 76, y + 11), 4, 4),
                 paint(ACO_ESC, int(255 * a), "stroke", 2))


def haste_dentro(cv, g, a, entra, junta):
    """A haste telescópica: tubo externo preso em cima, miolo interno preso embaixo (desce com g)."""
    if a <= 0:
        return
    dy = -820 * (1 - e_out(entra))
    m0, m1 = MIOLO[0] + g + dy, MIOLO[1] + g + dy
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX - MIOLO_W / 2, m0, CX + MIOLO_W / 2, m1), 7, 7),
                 paint("#8FA3B8", int(255 * a)))
    cv.drawLine(CX - 3, m0 + 6, CX - 3, m1 - 6, paint(ACO_HL, int(150 * a), "stroke", 2.5))
    t0, t1 = TUBO[0] + dy, TUBO[1] + dy
    r = skia.RRect.MakeRectXY(skia.Rect(CX - HASTE_W / 2, t0, CX + HASTE_W / 2, t1), 10, 10)
    cv.drawRRect(r, paint("#000000", int(70 * a), blur=5))
    cv.drawRRect(r, paint(ACO, int(255 * a)))
    cv.drawLine(CX - 6, t0 + 8, CX - 6, t1 - 8, paint(ACO_HL, int(170 * a), "stroke", 3))
    cv.drawRRect(r, paint(ACO_ESC, int(255 * a), "stroke", 2.5))
    if junta > 0:                                                    # a junção trabalhando
        cv.drawCircle(CX, t1, 26, paint(NOVO_G, int(170 * junta * a), blur=12))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(CX - HASTE_W / 2 - 2, t1 - 10, CX + HASTE_W / 2 + 2, t1), 4, 4),
                 paint(OURO, int(255 * a)))


def osso_completo(cv, t, g, est):
    """Desenha a tíbia no mundo: inteira (antes do corte) ou em duas partes afastadas por g, com o
    canal, o regenerado, a haste e/ou o fixador conforme `est`."""
    cortado = est.get("cortado", True)
    if not cortado:
        sup = skia.Op(path_osso_sup(Y_TOPO, Y_CORTE + 4), path_osso_inf(Y_CORTE - 4, Y_BASE), skia.PathOp.kUnion_PathOp)
        inf = None
    else:
        sup = path_osso_sup(Y_TOPO, Y_CORTE)
        inf = path_osso_inf(Y_CORTE + g, Y_BASE + g)
    fix = est.get("fix", 0.0)
    if fix > 0:
        y_an = [Y_AN[0], Y_AN[1], Y_AN[2] + g, Y_AN[3] + g]
        for y in y_an:
            anel(cv, y, 0, fix, "tras")
    peca(cv, sup)
    if inf is not None:
        peca(cv, inf)
    ca = est.get("canal", 0.0)
    canal(cv, sup, Y_TOPO + 60, Y_CORTE if inf is not None else Y_BASE - 160, ca)
    if inf is not None:
        canal(cv, inf, Y_CORTE + g, Y_BASE + g - 160, ca)
    # o vão: base âmbar + osso novo
    if inf is not None and g > FENDA + 2:
        dens = est.get("dens", 0.0)
        y0, y1 = Y_CORTE + 1, Y_CORTE + g - 1
        cv.drawRect(skia.Rect(CX - H2 + 2, y0, CX + H2 - 2, y1), paint(AMBAR, int(255 * clamp(0.25 + dens))))
        desenha_regenerado(cv, y0, y1, max(0.15, dens), est.get("brilho", 0.0), est.get("duro", 0.0), t)
        pis = est.get("pisca", 0.0)
        if pis > 0:
            r = skia.Rect(CX - H2 - 6, y0 - 4, CX + H2 + 6, y1 + 4)
            cv.drawRect(r, paint("#FFFFFF", int(230 * pis), "stroke", 5))
    hs = est.get("haste", 0.0)
    if hs > 0:
        cv.save()
        clip = skia.Path(sup)
        if inf is not None:
            clip = skia.Op(clip, inf, skia.PathOp.kUnion_PathOp)
            vao = skia.Path(); vao.addRect(skia.Rect(CX - H2, Y_CORTE - 2, CX + H2, Y_CORTE + g + 2))
            clip = skia.Op(clip, vao, skia.PathOp.kUnion_PathOp)
        cv.clipPath(clip, skia.ClipOp.kIntersect, True)
        haste_dentro(cv, g if inf is not None else 0, hs, est.get("entra", 1.0), est.get("junta", 0.0))
        cv.restore()
        pa = est.get("paraf", 0.0)
        for y in PARAF_SUP:
            parafuso(cv, y, pa)
        for y in PARAF_INF:
            parafuso(cv, y + (g if inf is not None else 0), pa)
    if fix > 0:
        y_an = [Y_AN[0], Y_AN[1], Y_AN[2] + g, Y_AN[3] + g]
        for y in y_an:
            fios(cv, y, 1.0, fix)
        for sx in (-1, 1):
            x = CX + sx * 204
            haste(cv, x, y_an[0], y_an[1], fix)
            haste(cv, x, y_an[1], y_an[2], fix, rosca=True, fase=-g * 0.6)
            haste(cv, x, y_an[2], y_an[3], fix)
            porca(cv, x, y_an[1] + 22, g * 3, fix)
            porca(cv, x, y_an[2] - 22, -g * 3, fix)
        for y in y_an:
            anel(cv, y, 0, fix, "frente")


def fantasma(cv, y, a, rx=232, ry=46):
    """Anel só de contorno tracejado (o 'aparelho por fora' da pergunta)."""
    if a <= 0:
        return
    p = paint("#FFFFFF", int(200 * a), "stroke", 5)
    p.setPathEffect(skia.DashPathEffect.Make([18, 12], 0.0))
    cv.drawOval(skia.Rect(CX - rx, y - ry, CX + rx, y + ry), p)


# ------------------------------------------------------------------ peças de tela
def etiqueta(cv, s, x, y, ancora, cor, a, tam=36):
    if a <= 0:
        return
    x += 26 * (1 - e_out(a))
    lw = larg_texto(s, F_BLACK, tam)
    xa, ya = ancora
    cv.drawLine(xa, ya, x - lw / 2 - 18, y - tam * 0.3, paint(cor, int(200 * a), "stroke", 2.5))
    cv.drawCircle(xa, ya, 6, paint(cor, int(255 * a)))
    rr = skia.RRect.MakeRectXY(skia.Rect(x - lw / 2 - 18, y - tam - 4, x + lw / 2 + 18, y + tam * 0.42), 14, 14)
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(225 * a)))
    cv.drawRRect(rr, paint(cor, int(255 * a), "stroke", 2.5))
    texto(cv, s, x, y, F_BLACK, tam, cor, int(255 * a))


def cartao_mm(cv, x, y, t, t0, a):
    if a <= 0:
        return
    dx = 24 * (1 - e_out(a))
    calendario(cv, x - 48 + dx, y - 128, t, t0, a)
    rr = skia.RRect.MakeRectXY(skia.Rect(x - 200 + dx, y - 20, x + 200 + dx, y + 116), 20, 20)
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(225 * a)))
    cv.drawRRect(rr, paint(OURO, int(255 * a), "stroke", 3))
    tam = min(48.0, 48.0 * 350 / larg_texto(T_MM, F_BLACK, 48))
    texto(cv, T_CERCA, x + dx, y + 28, F_SEMI, 32, AZUL, int(255 * a))
    texto(cv, T_MM, x + dx, y + 88, F_BLACK, tam, OURO, int(255 * a))


def chip(cv, s, x, y, w, t0, t, a_fim=1.0):
    k = t - t0
    if k < 0 or a_fim <= 0:
        return
    a = clamp(k / 0.15) * a_fim; esc = lerp(0.6, 1.0, e_back(clamp(k / 0.35)))
    acende = 1 - clamp(k / 0.9)
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    r = skia.Rect(-w / 2, -32, w / 2, 32)
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-w / 2 - 8, -40, w / 2 + 8, 40), 24, 24),
                 paint(NOVO_G, int(a * (40 + 140 * acende)), blur=16))
    cv.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), paint(FUNDO_CARTAO, int(225 * a)))
    cv.drawRRect(skia.RRect.MakeRectXY(r, 18, 18), paint(OURO, int(255 * a), "stroke", 3.5))
    texto(cv, s, 0, 14, F_BLACK, 40, "#FFFFFF", int(255 * a))
    cv.restore()


def rotulo_base(cv, s, x, y, cor, a):
    if a <= 0:
        return
    lw = larg_texto(s, F_BLACK, 38)
    rr = skia.RRect.MakeRectXY(skia.Rect(x - lw / 2 - 22, y - 42, x + lw / 2 + 22, y + 16), 16, 16)
    cv.drawRRect(rr, paint(FUNDO_CARTAO, int(230 * a)))
    cv.drawRRect(rr, paint(cor, int(255 * a), "stroke", 3))
    texto(cv, s, x, y, F_BLACK, 38, cor, int(255 * a))


def capa(cv, t, t_sai, linha1, linha2):
    """Mesmo gancho do cf_comum.capa, com a letra ajustada à largura: a 2ª linha deste episódio
    (22 caracteres largos) passaria da borda com o corpo fixo de 78 px."""
    from .cf_alongamento import e_inout
    sai = e_inout(prog(t, t_sai, t_sai + 0.5))
    if sai >= 1:
        return
    a = 1 - sai
    tam = min(78.0, 78.0 * 960 / max(larg_texto(linha1, F_BLACK, 78), larg_texto(linha2, F_BLACK, 78)))
    cv.drawRect(skia.Rect(0, 0, W, 360), paint(BG_OUT, 255, shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, 0), skia.Point(0, 360)], [C(BG_OUT, int(235 * a)), C(BG_OUT, 0)])))
    pulso = 1 + 0.025 * math.sin(t * 5)
    cv.save(); cv.translate(540, 205 - 60 * sai); cv.scale(pulso, pulso)
    texto(cv, linha1, 0, 0, F_BLACK, tam, "#FFFFFF", int(255 * a), contorno=10)
    texto(cv, linha2, 0, 88, F_BLACK, tam, OURO, int(255 * a), contorno=10)
    cv.restore()


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep):
    fundo(cv, t)
    cam = camera(t, T)
    px, yc, s = cam
    t_cta = T["manda"] - 0.15
    g = gap(t, T)
    cortado = t >= T["cortado"] + 0.1

    t0a, t1a = janela_abre(T)
    dens = (0.15 + 0.2 * prog(t, t0a, t1a)) + 0.65 * e_inout(prog(t, T["forma"] - 0.1, T["novo"] + 0.4))
    bio = max(0.0, 1 - abs(t - (T["biologia"] + 0.3)) / 0.7) if t > T["biologia"] - 0.4 else 0.0
    brilho = max(prog(t, T["novo"] - 0.1, T["novo"] + 0.3) * (1 - prog(t, T["novo"] + 1.0, T["novo"] + 2.0)), bio)
    pisca = max(0.0, 1 - abs(t - (T["espaco"] + 0.15)) / 0.35) * (0.5 + 0.5 * math.sin(t * 18))
    t_pass = [t_passo(T, i) for i in range(N_PASSOS)]
    junta = max([max(0.0, 1 - abs(t - (tp + 0.15)) / 0.2) for tp in t_pass])
    est = dict(cortado=cortado, canal=prog(t, T["haste"] - 0.25, T["haste"] + 0.15),
               haste=prog(t, T["haste"] - 0.1, T["haste"] + 0.1), entra=prog(t, T["haste"], T["haste"] + 0.6),
               paraf=e_out(prog(t, T["haste"] + 0.6, T["haste"] + 0.9)), dens=dens if t >= T["abrindo"] else 0.0,
               brilho=brilho, duro=0.0, pisca=pisca, junta=junta)

    a_cena = 1 - 0.7 * prog(t, t_cta, t_cta + 0.35)
    cv.saveLayerAlpha(None, int(255 * a_cena)) if a_cena < 1 else cv.save()

    # ===== lado a lado: a tíbia com fixador entra pela esquerda
    b = e_inout(prog(t, T["fixador2"] - 0.2, T["fixador2"] + 0.7))
    if b > 0:
        cv.save()
        cv.translate(lerp(-300, 290, b), 700); cv.scale(0.52, 0.52); cv.translate(-CX, -FOCO)
        osso_completo(cv, t, GAP_MAX, dict(cortado=True, fix=1.0, dens=1.0, brilho=bio, duro=0.0))
        cv.restore()

    # ===== o osso principal (com a haste)
    cv.save(); cv.translate(px, yc); cv.scale(s, s); cv.translate(-CX, -FOCO)
    a_fan = prog(t, T["aparelho"] - 0.05, T["aparelho"] + 0.25) * (1 - prog(t, T["fora"] + 0.1, T["sim"]))
    for i, y in enumerate((420, 735, 1030)):
        fantasma(cv, y, a_fan * clamp((t - T["aparelho"] - 0.1 * i) / 0.2 + 0.001))
    osso_completo(cv, t, g if cortado else 0, est)
    # anel fantasma pulsando no vão ("como no fixador")
    k = t - T["fixador"]
    if 0 <= k < 1.2:
        fantasma(cv, Y_CORTE + g / 2, math.sin(math.pi * k / 1.2))
    # o corte: tracejado âmbar, clarão
    if T["cortado"] - 0.45 <= t < T["cortado"] + 0.1:
        pis = 0.5 + 0.5 * math.sin(t * 12)
        p = paint(AMBAR_CL, int((120 + 135 * pis) * prog(t, T["cortado"] - 0.45, T["cortado"] - 0.25)), "stroke", 7)
        p.setPathEffect(skia.DashPathEffect.Make([16, 12], 0.0))
        cv.drawLine(CX - 100, Y_CORTE, CX + 100, Y_CORTE, p)
    k = t - (T["cortado"] + 0.1)
    if 0 <= k < 1.0:
        a = 1 - k
        cv.drawLine(CX - 150, Y_CORTE + 4, CX + 150, Y_CORTE + 4, paint(AMBAR_CL, int(200 * a), "stroke", 16, blur=10))
        cv.drawLine(CX - 120 * e_out(clamp(k / 0.12)), Y_CORTE + 4, CX + 120 * e_out(clamp(k / 0.12)), Y_CORTE + 4,
                    paint("#FFFFFF", int(255 * a), "stroke", 4))
    brilhos(cv, CX, Y_CORTE + g / 2, t, T["novo"] + 0.05, n=16, raio=200)
    cv.restore()
    if bio > 0 or t >= T["biologia"]:
        for xx in (290, 790):
            yy = 700 + (Y_CORTE + GAP_MAX / 2 - FOCO) * 0.52
            brilhos(cv, xx, yy, t, T["biologia"] + 0.1, n=12, raio=120)
    cv.restore()

    # ===== rótulos (fora da câmera)
    a_col = 1 - prog(t, T["fixador2"] - 0.4, T["fixador2"] - 0.1)
    a = prog(t, T["dentro"] - 0.05, T["dentro"] + 0.25) * (1 - prog(t, T["cortado"] - 0.3, T["cortado"]))
    etiqueta(cv, T_DENTRO, X_COL, 560, na_tela(cam, CX + 8, 600), ACO_HL, a)
    a = prog(t, T["planejado"] - 0.05, T["planejado"] + 0.25) * (1 - prog(t, T["espaco"] - 0.3, T["espaco"]))
    etiqueta(cv, T_CORTE, X_COL, 520, na_tela(cam, CX + H2, Y_CORTE + 2), AMBAR_CL, a)
    a = prog(t, T["milimetro"] - 0.1, T["milimetro"] + 0.2) * (1 - prog(t, T["espaco"] + 0.1, T["espaco"] + 0.4))
    cartao_mm(cv, X_COL, 705, t, T["milimetro"], a)
    a = prog(t, T["novo"] - 0.05, T["novo"] + 0.25) * (1 - prog(t, T["indicacao"] - 0.3, T["indicacao"]))
    etiqueta(cv, T_NOVO, X_COL, 620, na_tela(cam, CX + H2 - 6, Y_CORTE + g / 2), OURO, a, tam=40)
    a = prog(t, T["indicacao"] - 0.05, T["indicacao"] + 0.25) * a_col
    if a > 0:
        texto(cv, T_DEPENDE, 540, 330 - 14 * (1 - e_out(a)), F_BLACK, 50, "#FFFFFF", int(255 * a), contorno=8)
    for i, (sx, chave) in enumerate(zip(T_CHIPS, ("osso5", "idade", "caso"))):
        chip(cv, sx, X_COL, 580 + 92 * i, 300, T[chave] - 0.05, t, a_col)

    # lado a lado: rótulos de base e título
    a_fim = 1 - prog(t, t_cta - 0.3, t_cta)
    rotulo_base(cv, T_FIX, 290, 1080, ACO_HL, prog(t, T["fixador2"] + 0.3, T["fixador2"] + 0.6) * a_fim)
    rotulo_base(cv, T_HASTE, 790, 1080, ACO_HL, prog(t, T["haste3"] - 0.05, T["haste3"] + 0.25) * a_fim)
    a = prog(t, T["mesma"] - 0.05, T["mesma"] + 0.25) * a_fim
    if a > 0:
        esc = lerp(1.4, 1.0, e_out(prog(t, T["mesma"] - 0.05, T["mesma"] + 0.3)))
        cv.save(); cv.translate(540, 340); cv.scale(esc, esc)
        texto(cv, T_BIO, 0, 0, F_BLACK, 60, OURO, int(255 * a), contorno=10)
        cv.restore()

    # aviso de ilustração (até a CTA)
    a_il = prog(t, T["sim"], T["sim"] + 0.4) * (1 - prog(t, t_cta - 0.3, t_cta))
    if a_il > 0:
        lw = larg_texto(T_ILUS, F_SEMI, 28)
        texto(cv, T_ILUS, 1036 - lw, 1236, F_SEMI, 28, AZUL, int(200 * a_il), centro=False, contorno=5)

    capa(cv, t, T["sim"] - 0.3, ep["gancho"][0], ep["gancho"][1])
    selo_como_funciona(cv, prog(t, T["sim"] + 0.2, T["sim"] + 0.6) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ som e prévias
def sons(T):
    ev = [(0.05, "whoosh", 0.4), (T["aparelho"], "pop", 0.5), (T["fora"] + 0.1, "whoosh", 0.35),
          (T["sim"], "ding", 0.45), (T["haste"], "whoosh", 0.6), (T["haste"] + 0.55, "thump", 0.6),
          (T["haste"] + 0.7, "click", 0.6), (T["haste"] + 0.85, "click", 0.6), (T["dentro"], "shimmer", 0.5),
          (T["cortado"] + 0.08, "tick", 1.0), (T["cortado"] + 0.1, "thump", 0.7), (T["planejado"], "pop", 0.55)]
    ev += [(tp + 0.1, "click", 0.55) for tp in (t_passo(T, i) for i in range(N_PASSOS))]
    ev += [(T["milimetro"], "pop", 0.55), (T["espaco"] + 0.1, "tick", 0.5), (T["novo"] - 0.05, "shimmer", 0.85),
           (T["fixador"], "ping", 0.45), (T["indicacao"], "whoosh", 0.35), (T["osso5"], "pop", 0.7),
           (T["idade"], "pop", 0.7), (T["caso"], "pop", 0.7), (T["fixador2"] - 0.1, "whoosh", 0.6),
           (T["haste3"], "ping", 0.5), (T["mesma"], "thump", 0.6), (T["biologia"] + 0.1, "shimmer", 0.8),
           (T["biologia"] + 0.3, "ding", 0.5), (T["manda"] + 0.05, "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return [0.0, T["fora"], T["haste"] + 0.4, T["dentro"] + 0.6, T["cortado"] + 0.2, T["planejado"] + 0.5,
            T["devagar"] + 0.3, T["dia"] + 0.4, T["novo"] + 0.4, T["fixador"] + 0.5, T["caso"] + 0.4,
            T["haste3"] + 0.4, T["biologia"] + 0.5, T["manda"] + 1.6]


render = fazer_render(quadro, ANCORAS, sons, tempos_previa, respiro_cta=2.0)
