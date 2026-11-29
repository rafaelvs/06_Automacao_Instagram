# -*- coding: utf-8 -*-
"""MITO NA PROVA — "COLOU TORTO: / FICA ASSIM PRA SEMPRE?" (cf_mito_colou_torto, série do piloto
cf_mitonaprova_pinos / cf_mito_estalar_joelho; lote de animação 28/11/2026).

Mecânica da série: a crença em pergunta de sim/não no quadro 0 (o gancho); UM objeto grande (um osso
longo de criança, marfim liso, com um calo e um leve ângulo, eixo tracejado mostrando o desvio) que
encolhe em "Vamos"; claquete TESTE e selo "MITO OU VERDADE?" em "prova"; o teste é o TEMPO: em
"cresce" as duas placas de crescimento acendem e o osso cresce; em "refaz" osso novo dourado nasce no
lado côncavo do calo e o excesso do lado convexo some (tracejado); em "tempo" um calendário (sem
números) folheia enquanto o ângulo diminui, e em "alinhando" os dois eixos se juntam num só, dourado;
cartão do veredito com a pergunta + MITO | VERDADE (roleta), carimbo MITO na palavra e a faixa
"MITO, NA MAIORIA" em "maioria"; "mais nova" (pictograma de criança), a placa de baixo acesa com o
rótulo, "mais corrige" (o resto do ângulo zera); o asterisco sóbrio (cartão escuro de borda ÂMBAR):
um osso com GIRO (a faixa de referência da diáfise desencontra no calo + seta circular) e um com
DESVIO GRANDE; um calendário folheia embaixo de cada um e NADA muda; PRECISA DE AVALIAÇÃO; CTA.

Regras de desenho: osso de DESENHO (contorno único do cf_placa_crescimento), nada translúcido, nada
de fundo preto/negativo/filme (não simula exame), sem número em lugar nenhum (o ângulo é só um arco),
sem promessa de resultado (o veredito diz "na maioria"). Todo texto desenhado está em ep["tela"] (ou é
o gancho / a interface comum). Cena acima de y≈1226; abaixo, karaokê e rodapé CFM.

Helpers da série IMPORTADOS do cf_mito_estalar_joelho (fundo, claquete, selo, roleta, opções, marca e
objeto do carimbo, impacto, estetoscópio, pausa do veredito e mixagem); nenhum arquivo existente foi
editado. Render: passos do piloto (pontuação limpa, corte de silêncio com respiro 0,5 s antes da CTA)
+ 0,50 s de silêncio depois de "Veredito:" + trilha baixa no asterisco.
A cena é PRESA ao roteiro pelas palavras-âncora (ANCORAS): roteiro sem elas = KeyError.
"""
import math
import os
import re

import skia

from . import som, voz as _voz
from .base import codificar, previas as _previas
from .cf_alongamento import (BG_OUT, CX, F_BLACK, OSSO_B, OSSO_C, OSSO_L, OURO, VERMELHO, W, C, clamp, e_back,
                             e_in_back, e_inout, e_out, larg_texto, lerp, lerpc, paint, prog, texto)
from .cf_comum import alinhar, ancoras, comprimir, interface, montar_blocos
from .cf_placa_crescimento import BOT_L, OSSO, TOP_L
from .cf_mito_estalar_joelho import (CARTAO, NAVY, claquete, estetoscopio, fundo_rapido, impacto, inserir_pausa,
                                     marca_carimbo, mixar, opcao, roleta, selecao, selo_serie, sombra,
                                     carimbo_obj, larg_marca, brilhos_sobem)

# ------------------------------------------------------------------ sincronia com a fala (prefixo sempre False)
ANCORAS = {
    "osso": ("osso", 1, False), "colou": ("colou", 1, False), "torto": ("torto", 1, False),
    "vamos": ("vamos", 1, False), "prova": ("prova", 1, False),
    "osso2": ("osso", 2, False), "cresce": ("cresce", 1, False), "refaz": ("refaz", 1, False),
    "tempo": ("tempo", 1, False), "remodelando": ("remodelando", 1, False), "alinhando": ("alinhando", 1, False),
    "sozinho": ("sozinho", 1, False),
    "veredito": ("veredito", 1, False), "mito": ("mito", 1, False), "maioria": ("maioria", 1, False),
    "quanto": ("quanto", 1, False), "nova": ("nova", 1, False), "perto": ("perto", 1, False),
    "placa": ("placa", 1, False), "corrige": ("corrige", 1, False),
    "mas": ("mas", 1, False), "giro": ("giro", 1, False), "desvio": ("desvio", 1, False),
    "corrigem": ("corrigem", 1, False), "sozinhos": ("sozinhos", 1, False),
    "avaliacao": ("avaliação", 1, False), "manda": ("manda", 1, False),
}
# "mito" fica FORA: o karaokê o pinta de ouro só enquanto é dito, sem brigar com o vermelho do carimbo
DESTAQUE = {"torto", "cresce", "refaz", "tempo", "remodelando", "alinhando", "maioria", "nova", "placa",
            "crescimento", "corrige", "giro", "desvio", "grande", "avaliação"}

# ------------------------------------------------------------------ textos de tela (todos em ep["tela"])
R_TESTE = "TESTE"
R_MITO, R_VERDADE = "MITO", "VERDADE"
R_CRESCE = "CRESCE E SE REFAZ"
R_TEMPO = "COM O TEMPO"
R_MAIORIA = "MITO, NA MAIORIA"
R_NOVA = "MAIS NOVA"
R_PLACA = "PLACA DE CRESCIMENTO"
R_CORRIGE = "MAIS CORRIGE"
R_GIRO, R_DESVIO = "GIRO TORTO", "DESVIO GRANDE"
R_AVALIA = "PRECISA DE AVALIAÇÃO"

AMBAR = "#FFB547"
AZUL_PLACA = "#9CC9FF"
H_TOT = BOT_L - TOP_L

# ------------------------------------------------------------------ geometria
PIV_Y = 872.0                       # o calo (coord. local do OSSO: 300..1186), terço de baixo da diáfise
PLACA_Y = (392.0, 1058.0)           # as duas placas de crescimento (local)
ANG0 = 15.0                         # o leve ângulo do calo (graus; só desenho, nunca número na tela)
YB = 1192.0                         # ponta de baixo do osso na tela
CAL = (858, 640)                    # centro do calendário
CARD = (100, 148, 980, 440)         # cartão do veredito
Q_Y = (223, 293)
SLOT_X = {"mito": 361, "verdade": 719}
SLOT_Y = 368
ALERTA = (60, 380, 1020, 1212)


# ------------------------------------------------------------------ utilidades
def pulo(t, t0, dur=0.32):
    k = t - t0
    return math.sin(math.pi * k / dur) if 0 <= k <= dur else 0.0


def pop(k):
    return max(0.01, e_back(k)) if k < 1 else 1.0


def texto_cabe(s, larg_max, tam):
    lw = larg_texto(s, F_BLACK, tam)
    return tam if lw <= larg_max else tam * larg_max / lw


def capa_ajustada(cv, t, t_sai, l1, l2):
    """Capa do cf_comum (2 linhas no topo, some a partir de `t_sai`), com o corpo AJUSTADO à largura:
    "FICA ASSIM PRA SEMPRE?" a 78 px passa de 1000 px."""
    sai = e_inout(prog(t, t_sai, t_sai + 0.5))
    if sai >= 1:
        return
    a = 1 - sai
    cv.drawRect(skia.Rect(0, 0, W, 360), paint(BG_OUT, 255, shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, 0), skia.Point(0, 360)], [C(BG_OUT, int(235 * a)), C(BG_OUT, 0)])))
    tam = min(texto_cabe(l1, 960, 78), texto_cabe(l2, 960, 78))
    pulso = 1 + 0.025 * math.sin(t * 5)
    cv.save(); cv.translate(CX, 205 - 60 * sai); cv.scale(pulso, pulso)
    texto(cv, l1, 0, 0, F_BLACK, tam, "#FFFFFF", int(255 * a), contorno=10)
    texto(cv, l2, 0, tam * 1.13, F_BLACK, tam, OURO, int(255 * a), contorno=10)
    cv.restore()


def pilula(cv, s, x, y, a, esc=1.0, tam=40, fundo=NAVY, cor="#FFFFFF", borda=OURO):
    if a <= 0 or esc <= 0.01:
        return
    lw = larg_texto(s, F_BLACK, tam)
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    rr = skia.RRect.MakeRectXY(skia.Rect(-lw / 2 - 26, -tam * 0.78, lw / 2 + 26, tam * 0.72), tam * 0.75, tam * 0.75)
    cv.drawRRect(rr, paint("#000000", int(80 * a), blur=10))
    cv.drawRRect(rr, paint(fundo, int(245 * a)))
    cv.drawRRect(rr, paint(borda, int(255 * a), "stroke", 3))
    texto(cv, s, 0, tam * 0.36, F_BLACK, tam, cor, int(255 * a))
    cv.restore()


def tracejada(cv, x0, y0, x1, y1, cor, a, larg=5, fase=0.0, traco=(18, 12)):
    if a <= 0:
        return
    p = paint(cor, int(255 * a), "stroke", larg)
    p.setPathEffect(skia.DashPathEffect.Make(list(traco), fase))
    cv.drawLine(x0, y0, x1, y1, p)


# ------------------------------------------------------------------ o osso torto
def _desenha_path(cv, s):
    sh = skia.GradientShader.MakeLinear([skia.Point(CX - 140, 0), skia.Point(CX + 140, 0)],
                                        [C(OSSO_B), C(OSSO_C), C(OSSO_C), C(OSSO_B)], [0.0, 0.42, 0.58, 1.0])
    cv.drawPath(OSSO, paint(OSSO_C, shader=sh))
    p = paint(OSSO_L, 170, "stroke", 2.6 / s); p.setStrokeJoin(skia.Paint.kRound_Join)
    cv.drawPath(OSSO, p)


def osso_torto(cv, x, yb, s, ang, calo=1.0, placas=(0.0, 0.0), novo=0.0, reabs=0.0, faixa=None, t=0.0):
    """Osso longo com o calo em PIV_Y e a parte de baixo girada `ang` graus em torno do calo.
    placas: brilho (0-1) da placa de cima e da de baixo; novo: osso novo dourado no lado CÔNCAVO;
    reabs: o excesso do lado CONVEXO, tracejado, sumindo; faixa: (desvio_px, a) = a faixa de referência
    da diáfise (para o GIRO: a de baixo desencontra da de cima)."""
    cv.save(); cv.translate(x, yb); cv.scale(s, s); cv.translate(-CX, -BOT_L)
    # sombra (o osso inteiro, sem girar: suave e borrada, não denuncia a emenda)
    cv.drawPath(OSSO, paint("#000000", 70, blur=14 / s))
    # parte de cima
    cv.save(); cv.clipRect(skia.Rect(0, 0, W, PIV_Y + 2)); _desenha_path(cv, s); cv.restore()
    # parte de baixo, girada no calo
    cv.save(); cv.translate(CX, PIV_Y); cv.rotate(ang); cv.translate(-CX, -PIV_Y)
    cv.clipRect(skia.Rect(0, PIV_Y - 2, W, 2000)); _desenha_path(cv, s)
    cv.restore()
    # o calo: um anel um pouco mais largo que a diáfise, irregular
    if calo > 0:
        lar = 64 + 20 * calo
        p = skia.Path()
        p.addOval(skia.Rect(CX - lar, PIV_Y - 34 - 10 * calo, CX + lar, PIV_Y + 34 + 10 * calo))
        sh = skia.GradientShader.MakeLinear([skia.Point(CX - lar, 0), skia.Point(CX + lar, 0)],
                                            [C(OSSO_B), C(OSSO_C), C(OSSO_C), C(OSSO_B)], [0.0, 0.4, 0.6, 1.0])
        cv.drawPath(p, paint(OSSO_C, shader=sh))
        cv.drawPath(p, paint(OSSO_L, 170, "stroke", 2.6 / s))
    else:
        cv.drawRect(skia.Rect(CX - 62, PIV_Y - 3, CX + 62, PIV_Y + 3), paint(OSSO_C))
    # reabsorção: o bojo do lado convexo (direita) em tracejado que some
    if reabs > 0:
        pr = skia.Path(); pr.addOval(skia.Rect(CX + 44, PIV_Y - 50, CX + 104, PIV_Y + 50))
        pt = paint("#FFFFFF", int(220 * reabs), "stroke", 4 / s)
        pt.setPathEffect(skia.DashPathEffect.Make([12 / s, 9 / s], t * 30))
        cv.drawPath(pr, pt)
    # osso novo dourado do lado côncavo (esquerda)
    if novo > 0:
        for i, (dy, r) in enumerate(((-30, 26), (0, 32), (30, 26))):
            k = clamp(novo * 3 - i * 0.6)
            if k <= 0:
                continue
            cv.drawCircle(CX - 80, PIV_Y + dy, r * (0.6 + 0.4 * k), paint(OURO, int(120 * k), blur=10 / s))
            cv.drawCircle(CX - 76, PIV_Y + dy, r * 0.55 * k, paint(OURO, int(235 * k)))
    # placas de crescimento (faixas finas perto das pontas)
    for yy, br in zip(PLACA_Y, placas):
        if br <= 0:
            continue
        cv.save()
        if yy > PIV_Y:
            cv.translate(CX, PIV_Y); cv.rotate(ang); cv.translate(-CX, -PIV_Y)
        cv.save(); cv.clipPath(OSSO, skia.ClipOp.kIntersect, True)
        cv.drawRect(skia.Rect(CX - 160, yy - 16, CX + 160, yy + 16), paint(OURO, int(150 * br), blur=12 / s))
        cv.drawRect(skia.Rect(CX - 160, yy - 6, CX + 160, yy + 6), paint(lerpc(AZUL_PLACA, OURO, br), int(255 * br)))
        cv.restore()
        cv.restore()
    # faixa de referência (GIRO)
    if faixa:
        dx, a = faixa
        tracejada(cv, CX, 560, CX, PIV_Y - 40, AMBAR, a, larg=11 / s, traco=(22, 12))
        tracejada(cv, CX + dx, PIV_Y + 40, CX + dx, 1000, AMBAR, a, larg=11 / s, traco=(22, 12))
    cv.restore()


def no_osso(x, yb, s, ang, px, py):
    """Ponto local do OSSO (px, py) -> tela, com a parte de baixo girada."""
    if py > PIV_Y:
        r = math.radians(ang)
        dx, dy = px - CX, py - PIV_Y
        px, py = CX + dx * math.cos(r) - dy * math.sin(r), PIV_Y + dx * math.sin(r) + dy * math.cos(r)
    return x + s * (px - CX), yb + s * (py - BOT_L)


def eixos(cv, t, x, yb, s, ang, a, ouro=0.0):
    """Eixo de cima (prolongado, tracejado branco) e eixo de baixo (segue o ângulo) + arco do ângulo."""
    if a <= 0:
        return
    xt, yt = no_osso(x, yb, s, ang, CX, 420)
    xp, yp = no_osso(x, yb, s, ang, CX, PIV_Y)
    xr, yr = no_osso(x, yb, s, 0.0, CX, 1180)        # o eixo de cima prolongado (reto)
    xb, yb_ = no_osso(x, yb, s, ang, CX, 1180)       # o eixo da parte de baixo
    cor_ref = lerpc("#FFFFFF", OURO, ouro)
    tracejada(cv, xt, yt, xr, yr, cor_ref, a * 0.9, larg=5, fase=-t * 30)
    if ang > 0.6:
        cv.drawLine(xp, yp, xb, yb_, paint(AMBAR, int(255 * a * clamp(ang / 3)), "stroke", 6))
        r = 120 * s
        cv.drawArc(skia.Rect(xp - r, yp - r, xp + r, yp + r), 90, ang, False,
                   paint(AMBAR, int(255 * a * clamp(ang / 3)), "stroke", 6))
    if ouro > 0:
        cv.drawLine(xt, yt, xr, yr, paint(OURO, int(110 * ouro * a), "stroke", 16, blur=8))


# ------------------------------------------------------------------ estado do osso no tempo
def estado(t, T):
    u = e_inout(prog(t, T["vamos"], T["vamos"] + 0.55))
    s = lerp(0.95, 0.76, u)
    x = lerp(CX, 440, u)
    g = e_inout(prog(t, T["cresce"] - 0.05, T["refaz"] + 0.3))          # cresce
    s += 0.09 * g
    # o ângulo diminui do "tempo" até "alinhando" e o resto zera em "corrige"
    r1 = e_inout(prog(t, T["tempo"], T["alinhando"] + 0.35))
    r2 = e_inout(prog(t, T["corrige"] - 0.05, T["corrige"] + 0.5))
    ang = ANG0 * lerp(1.0, 0.16, r1) * (1 - r2)
    calo = lerp(1.0, 0.25, r1) * (1 - 0.25 * r2)
    pl_cres = prog(t, T["cresce"] - 0.08, T["cresce"] + 0.12) * (1 - prog(t, T["refaz"] + 0.3, T["refaz"] + 0.7))
    pl_baixo = prog(t, T["placa"] - 0.1, T["placa"] + 0.15) * (1 - prog(t, T["mas"] - 0.4, T["mas"] - 0.1))
    placas = (pl_cres, max(pl_cres, pl_baixo))
    novo = prog(t, T["refaz"] - 0.05, T["refaz"] + 0.45) * (1 - prog(t, T["sozinho"], T["sozinho"] + 0.6))
    reabs = prog(t, T["refaz"] - 0.05, T["refaz"] + 0.2) * (1 - prog(t, T["refaz"] + 0.5, T["alinhando"]))
    return dict(x=x, s=s, ang=ang, calo=calo, placas=placas, novo=novo, reabs=reabs)


# ------------------------------------------------------------------ calendário (sem números)
def calendario(cv, x, y, esc, a, folhas, t):
    """Calendário de mesa: argolas, faixa dourada e uma grade de quadradinhos SEM números; cada folha
    que vira cai de cima (escala vertical) — o tempo passando."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    W2, H2 = 92, 104
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-W2 + 6, -H2 + 12, W2 + 6, H2 + 12), 18, 18), paint("#000000", int(90 * a), blur=12))

    def folha(alfa, sy=1.0):
        cv.save(); cv.translate(0, -H2 + 30); cv.scale(1, sy); cv.translate(0, H2 - 30)
        r = skia.Rect(-W2, -H2 + 30, W2, H2)
        cv.drawRRect(skia.RRect.MakeRectXY(r, 14, 14), paint("#FBF6EC", int(255 * alfa)))
        cv.drawRRect(skia.RRect.MakeRectXY(r, 14, 14), paint("#C9B99B", int(255 * alfa), "stroke", 3))
        for i in range(4):
            for j in range(3):
                cx, cy = -60 + 40 * i, -18 + 36 * j
                cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(cx - 14, cy - 11, cx + 14, cy + 11), 4, 4),
                             paint("#D9CCB2", int(255 * alfa)))
        cv.restore()
    folha(a)
    f = folhas % 1.0
    if folhas > 0 and f < 0.999:
        folha(a * (1 - f), sy=max(0.02, 1 - e_in_back(f)))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-W2, -H2, W2, -H2 + 40), 14, 14), paint(OURO, int(255 * a)))
    for xx in (-46, 46):
        cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(xx - 7, -H2 - 18, xx + 7, -H2 + 14), 7, 7), paint("#5E7186", int(255 * a)))
    cv.restore()


def folhas_cal(t, T):
    """Folhas viradas: começa em "tempo" e acelera até "sozinho"."""
    t0, t1 = T["tempo"] - 0.05, T["sozinho"] + 0.3
    if t <= t0:
        return 0.0
    return min(t, t1) - t0 + 0.0 if False else 5.0 * (min(t, t1) - t0)


# ------------------------------------------------------------------ pictograma de criança (traço)
def crianca_ico(cv, x, y, esc, a):
    if a <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(esc, esc)
    pt = paint("#FFFFFF", int(255 * a), "stroke", 7)
    cv.drawCircle(0, -58, 20, paint("#FFFFFF", int(255 * a)))
    cv.drawLine(0, -34, 0, 14, pt)
    cv.drawLine(0, -22, -26, 0, pt); cv.drawLine(0, -22, 26, 0, pt)
    cv.drawLine(0, 14, -18, 52, pt); cv.drawLine(0, 14, 18, 52, pt)
    cv.restore()


# ------------------------------------------------------------------ veredito (mesma aposta da série)
def cartao_pose(t, T):
    tv = T["veredito"]
    if t < tv - 0.05:
        return None
    u = e_back(prog(t, tv - 0.05, tv + 0.35), 1.1)
    sai = prog(t, T["quanto"] - 0.30, T["quanto"] + 0.02) ** 3
    return lerp(-460, 0, u) - 560 * sai, 1.0 if sai < 1 else 0.0


def t_bate(T):
    return T["mito"] + 0.12


def cartao_veredito(cv, t, T, ep):
    ps = cartao_pose(t, T)
    if not ps:
        return
    dy, a = ps
    if a <= 0:
        return
    cv.save(); cv.translate(0, dy)
    x0, y0, x1, y1 = CARD
    sombra(cv, x0, y0 + 14, x1, y1 + 14, 30, 20, 150 / 255)
    rr = skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 30, 30)
    cv.drawRRect(rr, paint(CARTAO))
    cv.drawRRect(rr, paint(NAVY, 255, "stroke", 6))
    g1, g2 = ep["gancho"]
    tq = min(texto_cabe(g1, 820, 62), texto_cabe(g2, 820, 62))
    texto(cv, g1, CX, Q_Y[0], F_BLACK, tq, NAVY)
    texto(cv, g2, CX, Q_Y[1], F_BLACK, tq, NAVY)
    tb = t_bate(T)
    sel, pul = selecao(t, T)
    bateu = t >= tb
    opcao(cv, R_MITO, SLOT_X["mito"], 1.0, 1.0 * (sel == 0), pul, 0.0)
    opcao(cv, R_VERDADE, SLOT_X["verdade"], 1.0, 1.0 * (sel == 1 and not bateu), pul, prog(t, tb, tb + 0.25))
    if bateu:
        marca_carimbo(cv, R_MITO, SLOT_X["mito"], SLOT_Y, -4, 1.0, esc=lerp(1.25, 1.0, e_out(clamp((t - tb) / 0.12))))
    cv.restore()
    # a faixa "MITO, NA MAIORIA" pendurada no cartão, em "maioria"
    km = prog(t, T["maioria"] - 0.08, T["maioria"] + 0.22)
    if km > 0:
        pilula(cv, R_MAIORIA, CX, y1 + 78 + dy, clamp(km * 3), pop(km) + 0.05 * pulo(t, T["maioria"] + 0.3),
               tam=46, fundo=OURO, cor=NAVY, borda="#FFFFFF")


def carimbo_pose(t, T):
    tb = t_bate(T)
    t_in = tb - 0.12
    if t < t_in or t > tb + 0.16:
        return None
    alvo = (SLOT_X["mito"], SLOT_Y, -4.0)
    if t < tb:
        u = clamp((t - t_in) / 0.12) ** 2
        return lerp(1180, alvo[0], u), lerp(-300, alvo[1], u), lerp(24.0, alvo[2], u), 0.0
    esm = math.sin(math.pi * clamp((t - tb) / 0.06))
    w = e_out(prog(t, tb + 0.03, tb + 0.16))
    return lerp(alvo[0], 1200, w), lerp(alvo[1], -420, w), lerp(alvo[2], 20.0, w), esm


# ------------------------------------------------------------------ o asterisco: giro e desvio grande
def cartao_asterisco(cv, t, T):
    t0 = T["mas"] + 0.04
    k = prog(t, t0, t0 + 0.32)
    if k <= 0:
        return
    sai = e_inout(prog(t, T["manda"] - 0.4, T["manda"]))
    a = clamp(k * 6) * (1 - sai)
    if a <= 0:
        return
    dy = 560 * (1 - e_out(k))
    x0, y0, x1, y1 = ALERTA
    cv.save(); cv.translate(0, dy)
    sombra(cv, x0, y0, x1, y1, 34, 20, 120 * a / 255)
    rr = skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), 34, 34)
    cv.drawRRect(rr, paint(NAVY, int(252 * a)))
    cv.drawRRect(rr, paint(AMBAR, int(255 * a), "stroke", 4))
    # tempo passando nas duas células (de "corrigem" a "precisam"): NADA muda
    tf0 = T["corrigem"] - 0.1
    fol = max(0.0, 4.5 * (min(t, T["sozinhos"] + 0.6) - tf0))
    celulas = ((300, "giro", R_GIRO), (780, "desvio", R_DESVIO))
    for n, (cx, chave, rot) in enumerate(celulas):
        p = prog(t, T[chave] - 0.1, T[chave] + 0.25)
        if p <= 0:
            continue
        ai = a * clamp(p * 2.5)
        es = pop(p)
        vez = prog(t, T[chave] - 0.06, T[chave] + 0.1) * (1 - prog(t, T["corrigem"] - 0.1, T["corrigem"] + 0.2))
        alarme = prog(t, T["corrigem"] - 0.05, T["corrigem"] + 0.2) * (1 - prog(t, T["avaliacao"] - 0.1, T["avaliacao"] + 0.2))
        box = skia.Rect(cx - 210, 420, cx + 210, 1040)
        cv.save(); cv.translate(cx, 730); cv.scale(es, es); cv.translate(-cx, -730)
        cv.drawRRect(skia.RRect.MakeRectXY(box, 26, 26), paint("#FFFFFF", int((16 + 14 * vez) * ai)))
        cor_b = lerpc(lerpc("#5E7186", OURO, vez), AMBAR, alarme)
        cv.drawRRect(skia.RRect.MakeRectXY(box, 26, 26), paint(cor_b, int(255 * ai), "stroke", lerp(3, 6, max(vez, alarme))))
        s = 0.56
        yb = 1010
        xo = cx - 40
        if chave == "giro":
            osso_torto(cv, xo, yb, s, 0.0, calo=0.8, faixa=(64, ai), t=t)
            # seta circular em volta da diáfise, no calo
            xp, yp = no_osso(xo, yb, s, 0.0, CX, PIV_Y)
            gira = 360 * e_inout(prog(t, T["giro"], T["giro"] + 0.7))
            cv.save(); cv.translate(xp, yp)
            r = skia.Rect(-84, -28, 84, 28)
            pa = paint(AMBAR, int(255 * ai), "stroke", 6)
            cv.drawArc(r, 200 + gira, 280, False, pa)
            ang = math.radians(200 + gira + 280)
            hx, hy = 84 * math.cos(ang), 28 * math.sin(ang)
            cv.drawCircle(hx, hy, 9, paint(AMBAR, int(255 * ai)))
            cv.restore()
        else:
            osso_torto(cv, xo, yb, s, 30.0, calo=1.0, t=t)
            eixos(cv, t, xo, yb, s, 30.0, ai * 0.9)
        calendario(cv, cx + 140, 505, 0.55, ai * clamp((t - tf0) * 4), fol + n * 0.37 if t > tf0 else 0.0, t)
        cv.restore()
        texto(cv, rot, cx, 1100, F_BLACK, 42, "#FFFFFF", int(255 * ai))
    ka = prog(t, T["avaliacao"] - 0.08, T["avaliacao"] + 0.22)
    if ka > 0:
        aa = a * clamp(ka * 2.5)
        lw = larg_texto(R_AVALIA, F_BLACK, 40)
        sc = pop(ka) * (1 + 0.06 * pulo(t, T["avaliacao"] + 0.3, 0.35))
        cv.save(); cv.translate(CX, 1168); cv.scale(sc, sc)
        lt = lw + 70
        pill = skia.RRect.MakeRectXY(skia.Rect(-lt / 2 - 28, -34, lt / 2 + 28, 34), 34, 34)
        cv.drawRRect(pill, paint(OURO, int(255 * aa)))
        cv.drawRRect(pill, paint("#FFFFFF", int(200 * aa), "stroke", 3))
        estetoscopio(cv, -lt / 2 + 18, -2, aa)
        texto(cv, R_AVALIA, -lt / 2 + 70, 14, F_BLACK, 40, NAVY, int(255 * aa), centro=False)
        cv.restore()
    cv.restore()


# ------------------------------------------------------------------ quadro
def tremor_cam(t, T):
    k = t - t_bate(T)
    return 8 * math.sin(k * 70) * (1 - k / 0.3) if 0 <= k < 0.3 else 0.0


def quadro(cv, t, T, blocos, ep):
    fundo_rapido(cv, t)
    tr = tremor_cam(t, T)
    cv.save(); cv.translate(tr, 0)
    e = estado(t, T)
    x, s, ang = e["x"], e["s"], e["ang"]
    a_cena = 1 - prog(t, T["mas"] - 0.2, T["mas"] + 0.1)
    if a_cena > 0:
        if a_cena < 1:
            p = skia.Paint(); p.setAlphaf(a_cena); cv.saveLayer(None, p)
        osso_torto(cv, x, YB, s, ang, e["calo"], e["placas"], e["novo"], e["reabs"], t=t)
        # eixos: aparecem em "torto", ficam até o veredito; voltam em "corrige"
        ae = prog(t, T["torto"] - 0.1, T["torto"] + 0.2) * (1 - prog(t, T["veredito"] - 0.2, T["veredito"]))
        ae = max(ae, prog(t, T["placa"] + 0.2, T["corrige"] - 0.1) * (1 - prog(t, T["mas"] - 0.5, T["mas"] - 0.2)))
        ae = max(ae, 0.55 * (1 - prog(t, T["torto"] - 0.4, T["torto"] - 0.1)) * (1 - prog(t, 0.0, 0.01) * 0))
        ouro = prog(t, T["alinhando"] - 0.05, T["alinhando"] + 0.3) * (1 - prog(t, T["sozinho"] + 0.4, T["sozinho"] + 0.8))
        ouro = max(ouro, prog(t, T["corrige"] + 0.2, T["corrige"] + 0.5))
        eixos(cv, t, x, YB, s, ang, ae, ouro)
        # brilho no calo em "sozinho" e em "corrige"
        xp, yp = no_osso(x, YB, s, ang, CX, PIV_Y)
        for tk in (T["sozinho"], T["corrige"] + 0.3):
            brilhos_sobem(cv, xp, yp, t, tk, n=8, dur=0.9, raio=110)
        # chip CRESCE E SE REFAZ
        kc = prog(t, T["cresce"] - 0.08, T["cresce"] + 0.22)
        ac = clamp(kc * 3) * (1 - prog(t, T["tempo"] - 0.2, T["tempo"] + 0.05))
        pilula(cv, R_CRESCE, CX, 330, ac, pop(kc) + 0.05 * pulo(t, T["refaz"]), tam=44)
        # calendário + COM O TEMPO
        kt = prog(t, T["tempo"] - 0.12, T["tempo"] + 0.18)
        at = clamp(kt * 3) * (1 - prog(t, T["veredito"] - 0.25, T["veredito"] - 0.05))
        calendario(cv, CAL[0], CAL[1], pop(kt) * 1.0, at, folhas_cal(t, T), t)
        pilula(cv, R_TEMPO, CAL[0], CAL[1] + 175, at, pop(kt), tam=36)
        # MAIS NOVA (pictograma de criança) / PLACA DE CRESCIMENTO / MAIS CORRIGE
        kn = prog(t, T["nova"] - 0.08, T["nova"] + 0.22)
        an = clamp(kn * 3) * (1 - prog(t, T["mas"] - 0.5, T["mas"] - 0.2))
        crianca_ico(cv, 860, 560, pop(kn) * 1.4, an)
        pilula(cv, R_NOVA, 860, 700, an, pop(kn), tam=38)
        kp = prog(t, T["placa"] - 0.08, T["placa"] + 0.22)
        ap = clamp(kp * 3) * (1 - prog(t, T["mas"] - 0.5, T["mas"] - 0.2))
        if ap > 0:
            px, py = no_osso(x, YB, s, ang, CX + 84, PLACA_Y[1])
            lx, ly = 790, 1000
            cv.drawLine(px + 8, py, lx - 150, ly - 20, paint(OURO, int(255 * ap), "stroke", 4))
            cv.drawCircle(px + 4, py, 8, paint(OURO, int(255 * ap)))
            pilula(cv, R_PLACA, lx, ly, ap, pop(kp), tam=34)
        kk = prog(t, T["corrige"] - 0.08, T["corrige"] + 0.22)
        ak = clamp(kk * 3) * (1 - prog(t, T["mas"] - 0.5, T["mas"] - 0.2))
        pilula(cv, R_CORRIGE, 860, 840, ak, pop(kk) + 0.05 * pulo(t, T["corrige"] + 0.3), tam=40, fundo=OURO,
               cor=NAVY, borda="#FFFFFF")
        if a_cena < 1:
            cv.restore()
    cartao_asterisco(cv, t, T)
    vcta = 0.86 * prog(t, T["manda"] - 0.55, T["manda"] - 0.25)
    if vcta > 0:
        cv.drawRect(skia.Rect(0, 0, W, 1920), paint(NAVY, int(255 * vcta)))
    cv.restore()

    # ---- topo: gancho, claquete, selo, cartão do veredito e carimbo
    capa_ajustada(cv, t, T["vamos"], *ep["gancho"])
    kq = t - T["prova"]
    if -0.35 < kq < 1.25:
        aq = prog(t, T["prova"] - 0.35, T["prova"] - 0.2) * (1 - prog(t, T["prova"] + 1.0, T["prova"] + 1.25))
        fecha = e_in_back(prog(t, T["prova"] - 0.3, T["prova"]))
        dx = -300 * (1 - e_out(prog(t, T["prova"] - 0.35, T["prova"] - 0.15))) - 320 * e_in_back(
            prog(t, T["prova"] + 0.95, T["prova"] + 1.25))
        claquete(cv, 48 + dx, 196, fecha, aq)
    ps0 = prog(t, T["prova"] + 0.15, T["prova"] + 0.5)
    a0 = clamp(ps0 * 4) * (1 - prog(t, T["mas"] - 0.3, T["mas"]))
    a0 *= 1 - prog(t, T["veredito"] - 0.1, T["veredito"] + 0.1) * (1 - prog(t, T["quanto"] + 0.1, T["quanto"] + 0.35))
    selo_serie(cv, t, a0, esc=pop(ps0),
               flash=prog(t, T["prova"] + 0.3, T["prova"] + 0.45) * (1 - prog(t, T["prova"] + 0.9, T["prova"] + 1.4)))
    cv.save(); cv.translate(tr, 0)
    cartao_veredito(cv, t, T, ep)
    impacto(cv, t, T)
    cp = carimbo_pose(t, T)
    if cp:
        cx, cy, rot, esm = cp
        carimbo_obj(cv, cx, cy, rot, 1.0, 1.0, esm, larg=larg_marca())
    cv.restore()

    interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ sons
def sons(T):
    ev = [(T["torto"], "tick", 0.35), (T["vamos"], "whoosh", 0.25), (T["prova"] - 0.01, "tick", 0.5),
          (T["prova"] + 0.03, "whoosh", 0.35)]
    ev += [(T["cresce"], "shimmer", 0.35), (T["refaz"], "pop", 0.45), (T["tempo"], "whoosh", 0.25)]
    t0, t1 = T["tempo"] - 0.05, T["sozinho"] + 0.3
    k = 1
    while t0 + k / 5.0 < t1:                                     # uma folha = um tique leve
        ev.append((t0 + k / 5.0, "tick", 0.12)); k += 1
    ev += [(T["alinhando"], "ding", 0.4), (T["sozinho"], "shimmer", 0.35), (T["veredito"], "whoosh", 0.4)]
    for i, ti in enumerate(roleta(T)):
        ev.append((ti, "tick", lerp(0.35, 0.7, i / 6)))
    ev += [(t_bate(T), "thump", 0.6), (t_bate(T) + 0.02, "crackle", 0.4), (T["maioria"], "pop", 0.5)]
    ev += [(T["nova"], "pop", 0.4), (T["placa"], "ding", 0.35), (T["corrige"], "pop", 0.45),
           (T["corrige"] + 0.3, "shimmer", 0.3)]
    ev += [(T["mas"], "whoosh", 0.25), (T["giro"], "pop", 0.5), (T["desvio"], "pop", 0.5)]
    ev += [(T["avaliacao"], "ding", 0.5), (T["manda"] - 0.4, "whoosh", 0.2), (T["manda"], "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return (0.0, T["torto"] + 0.3, T["vamos"] + 0.3, T["prova"] + 0.5, T["cresce"] + 0.3, T["refaz"] + 0.3,
            T["tempo"] + 0.3, T["remodelando"] + 0.2, T["alinhando"] + 0.3, T["sozinho"] + 0.4,
            T["veredito"] + 0.5, roleta(T)[5] + 0.05, t_bate(T) + 0.05, T["maioria"] + 0.4, T["nova"] + 0.3,
            T["placa"] + 0.4, T["corrige"] + 0.6, T["mas"] + 0.3, T["giro"] + 0.4, T["desvio"] + 0.3,
            T["sozinhos"] + 0.2, T["avaliacao"] + 0.4, T["manda"] - 0.3, T["manda"] + 2.0)


# ------------------------------------------------------------------ render (pausa do veredito da série)
_PONTA = re.compile(r"[.,:;!?—…]+$")
PAUSA_VEREDITO = 0.50
GANHO_TRILHA, GANHO_ALARME = 0.40, 0.15


def preparar(ep, tmp, respiro_cta=0.5):
    roteiro = "\n".join(ep["roteiro"])
    voz_bruta, palavras = _voz.narrar(roteiro, _voz.RITMO_COMO_FUNCIONA, os.path.join(tmp, "voz"))
    palavras = [dict(p, w=_PONTA.sub("", p["w"])) for p in palavras]
    voz_c, pal, tirado = comprimir(voz_bruta, palavras, respiro_cta=respiro_cta)
    pal = alinhar(pal, roteiro)
    voz_c, pal = inserir_pausa(voz_c, pal, "veredito", PAUSA_VEREDITO)
    T = ancoras(pal, ANCORAS)
    return voz_c, pal, T, tirado


def fazer_render_mito(quadro_fn, sons_fn, tempos_fn, respiro_cta=0.5):
    def render(ep, mp4, tmp, previa=False):
        voz_c, pal, T, tirado = preparar(ep, tmp, respiro_cta)
        print(f"{ep['id']}: silêncio cortado {tirado:.2f}s | pausa do veredito {PAUSA_VEREDITO:.2f}s | "
              f"duração final {T['total']:.2f}s")
        blocos = montar_blocos(pal)

        def quadro_t(cv, t):
            quadro_fn(cv, t, T, blocos, ep)

        if previa:
            return _previas(quadro_t, tempos_fn(T), tmp, ep["id"]), T["total"]
        wav = os.path.join(tmp, f"{ep['id']}_mix.wav")
        baixa = (T["mas"] - 0.3, T["manda"] - 0.1, GANHO_ALARME / GANHO_TRILHA)
        som.gravar_wav(wav, mixar(voz_c, T["total"], sons_fn(T), GANHO_TRILHA, baixa))
        codificar(quadro_t, T["total"], wav, mp4)
        return mp4, T["total"]
    return render


render = fazer_render_mito(quadro, sons, tempos_previa, respiro_cta=0.5)
