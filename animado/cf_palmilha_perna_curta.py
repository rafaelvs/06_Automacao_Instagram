# -*- coding: utf-8 -*-
"""COMO FUNCIONA — "UMA PERNA MAIS CURTA: / QUANDO A PALMILHA BASTA?" (cf_palmilha_perna_curta; lote de
animação 28/11/2026).

Encenação (desenho esquemático visto de frente, no estilo das cenas de discrepância: osso marfim liso,
sem pele, nada translúcido, sem fundo preto ou filme — não simula exame):
  * quadro 0: bacia de desenho apoiada em DOIS ossos longos, cada um dentro de um tênis; o da direita
    é mais curto e a bacia INCLINA para o lado dele (linha da bacia âmbar contra a linha de nível
    tracejada); uma palmilha dourada paira em "palmilha";
  * "Diferença pequena": a diferença diminui, a bacia quase nivela (DIFERENÇA PEQUENA / É COMUM);
    "nada": nada entra no tênis;
  * "sintoma": a diferença volta, um raio de desconforto na lateral da bacia (QUANDO DÁ SINTOMA);
    "passo": a bacia balança (o passo alterado); "elevação": a palmilha desce para DENTRO do tênis
    da perna curta (ELEVAÇÃO NO CALÇADO) e em "compensa" o osso sobe com ela: a bacia NIVELA e a linha
    de nível fica dourada;
  * "dentro do tênis": a palmilha acende dentro do tênis (DENTRO DO TÊNIS); "sola": a palmilha sai e
    o tênis inteiro sobe numa sola mais alta (NA SOLA); "altura": uma cota SEM número na elevação;
  * "Não corrige o osso": o osso curto ganha contorno tracejado âmbar e uma cota mostra que ele
    continua do mesmo tamanho (NÃO CORRIGE O OSSO); "equilibra": apoio igual nos dois pés, bacia
    nivelada dourada (EQUILIBRA O APOIO);
  * "Diferença maior": a elevação sai, a diferença fica maior (DIFERENÇA MAIOR); "aumenta …
    crescimento": os dois ossos crescem, o curto menos — a diferença aumenta; "plano": cartão com
    prancheta e estetoscópio (PLANO COM O ORTOPEDISTA); CTA.
Nenhum número (nem de centímetro nem de milímetro) em lugar nenhum: as cotas são só traços.
Todo texto desenhado está em ep["tela"] (ou é o gancho / a interface comum). Cena acima de y≈1260.
A cena é PRESA ao roteiro pelas palavras-âncora (ANCORAS): roteiro sem elas = KeyError.
"""
import math

import skia

from .cf_alongamento import (BG_OUT, CX, F_BLACK, OSSO_B, OSSO_C, OSSO_L, OURO, W, C, clamp, e_back, e_inout,
                             e_out, larg_texto, lerp, lerpc, paint, prog, texto)
from .cf_comum import fazer_render, interface, selo_como_funciona
from .cf_placa_crescimento import BOT_L, OSSO, TOP_L
from .cf_mito_estalar_joelho import NAVY, estetoscopio, fundo_rapido, ico_raio, sombra

# ------------------------------------------------------------------ sincronia com a fala (prefixo sempre False)
ANCORAS = {
    "curta": ("curta", 1, False), "palmilha": ("palmilha", 1, False),
    "diferenca": ("diferença", 1, False), "pequena": ("pequena", 1, False), "comum": ("comum", 1, False),
    "nada": ("nada", 1, False),
    "quando2": ("quando", 2, False), "sintoma": ("sintoma", 1, False), "passo": ("passo", 1, False),
    "elevacao": ("elevação", 1, False), "calcado": ("calçado", 1, False), "compensa": ("compensa", 1, False),
    "dentro": ("dentro", 1, False), "tenis": ("tênis", 1, False), "sola": ("sola", 1, False),
    "altura": ("altura", 1, False),
    "corrige": ("corrige", 1, False), "osso": ("osso", 1, False), "equilibra": ("equilibra", 1, False),
    "apoio": ("apoio", 1, False),
    "diferenca3": ("diferença", 3, False), "maior": ("maior", 1, False), "aumenta": ("aumenta", 1, False),
    "crescimento": ("crescimento", 1, False), "plano": ("plano", 1, False),
    "ortopedista": ("ortopedista", 1, False), "manda": ("manda", 1, False),
}
DESTAQUE = {"curta", "palmilha", "pequena", "comum", "sintoma", "passo", "elevação", "compensa", "dentro",
            "tênis", "sola", "osso", "equilibra", "apoio", "maior", "aumenta", "crescimento", "plano", "ortopedista"}

# ------------------------------------------------------------------ textos de tela (todos em ep["tela"])
R_PEQ, R_COMUM = "DIFERENÇA PEQUENA", "É COMUM"
R_SINT = "QUANDO DÁ SINTOMA"
R_ELEV = "ELEVAÇÃO NO CALÇADO"
R_DENTRO, R_SOLA = "DENTRO DO TÊNIS", "NA SOLA"
R_NAO = "NÃO CORRIGE O OSSO"
R_EQUI = "EQUILIBRA O APOIO"
R_MAIOR = "DIFERENÇA MAIOR"
R_PLANO = "PLANO COM O ORTOPEDISTA"

AMBAR = "#FFB547"
TENIS_C, TENIS_B, TENIS_L = "#EAF0F6", "#B9C6D3", "#5E7186"
SOLA_C = "#4B5563"

# ------------------------------------------------------------------ geometria
Y_CHAO = 1196.0
SOLA_H = 18.0                     # sola do tênis
X_ESQ, X_DIR = CX - 140, CX + 140
S_OSSO = 0.62                     # escala horizontal dos ossos
L0 = (BOT_L - TOP_L) * S_OSSO     # altura do osso inteiro na tela (~550 px)
D_GRANDE, D_MED, D_PEQ, D_MAIOR, D_CRESC = 74.0, 44.0, 16.0, 78.0, 92.0
# teto da diferença: acima de ~95 px a bacia inclina tanto que a ponta do osso sai de baixo dela (revisão 29/11)
# a palmilha DENTRO do tênis compensa a diferença média; a maior vai NA SOLA ("conforme a altura")
Y_ROT = (360, 438)                # linhas dos rótulos (abaixo do selo e acima da bacia)


# ------------------------------------------------------------------ utilidades
def pulo(t, t0, dur=0.32):
    k = t - t0
    return math.sin(math.pi * k / dur) if 0 <= k <= dur else 0.0


def pop(k):
    return max(0.01, e_back(k)) if k < 1 else 1.0


def chaves(t, ks):
    if t <= ks[0][0]:
        return ks[0][1]
    for (t0, v0), (t1, v1) in zip(ks, ks[1:]):
        if t <= t1:
            return lerp(v0, v1, e_inout(prog(t, t0, t1))) if t1 > t0 else v1
    return ks[-1][1]


def texto_cabe(s, larg_max, tam):
    lw = larg_texto(s, F_BLACK, tam)
    return tam if lw <= larg_max else tam * larg_max / lw


def capa_ajustada(cv, t, t_sai, l1, l2):
    """Capa do cf_comum com o corpo AJUSTADO à largura ("QUANDO A PALMILHA BASTA?" a 78 px passa de 1080)."""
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


def rotulo_tempo(cv, t, s, x, y, t_in, t_out, tam=40, ouro=False):
    k = prog(t, t_in - 0.08, t_in + 0.22)
    a = clamp(k * 3) * (1 - prog(t, t_out - 0.2, t_out + 0.05))
    if ouro:
        pilula(cv, s, x, y, a, pop(k), tam=tam, fundo=OURO, cor=NAVY, borda="#FFFFFF")
    else:
        pilula(cv, s, x, y, a, pop(k), tam=tam)


# ------------------------------------------------------------------ estado no tempo
def estado(t, T):
    # diferença entre as pernas (px na tela)
    d = chaves(t, [(0.0, D_GRANDE), (T["diferenca"] - 0.1, D_GRANDE), (T["pequena"] + 0.35, D_PEQ),
                   (T["quando2"] - 0.25, D_PEQ), (T["quando2"] + 0.25, D_MED),
                   (T["sola"] - 0.05, D_MED), (T["sola"] + 0.4, D_GRANDE),
                   (T["diferenca3"] - 0.1, D_GRANDE), (T["maior"] + 0.3, D_MAIOR),
                   (T["aumenta"] - 0.05, D_MAIOR), (T["crescimento"] + 0.6, D_CRESC)])
    cres = e_inout(prog(t, T["aumenta"] - 0.05, T["crescimento"] + 0.6))          # os dois crescem
    # palmilha: paira em "palmilha", some; desce no tênis em "elevação" e encaixa em "compensa"; sai em "sola"
    desce = e_inout(prog(t, T["elevacao"], T["compensa"] - 0.05))
    encaixa = e_inout(prog(t, T["compensa"] - 0.1, T["compensa"] + 0.35))
    tira = e_inout(prog(t, T["sola"] - 0.05, T["sola"] + 0.4))        # mesma janela da sola: a bacia segue nivelada
    lift_in = D_MED * encaixa * (1 - tira)
    sola = e_inout(prog(t, T["sola"] - 0.05, T["sola"] + 0.4)) * (1 - e_inout(prog(t, T["diferenca3"] - 0.15, T["maior"] + 0.1)))
    lift_sola = D_GRANDE * sola
    return dict(d=d, cres=cres, desce=desce, encaixa=encaixa, tira=tira, lift_in=lift_in, lift_sola=lift_sola)


def geometria(e, t, T):
    L = L0 * (1 + 0.10 * e["cres"])
    yL = Y_CHAO - SOLA_H - L
    yR = Y_CHAO - e["lift_sola"] - SOLA_H - e["lift_in"] - (L - e["d"])
    # o passo alterado: a bacia balança duas vezes em "passo"
    bal = 0.0
    k = t - T["passo"]
    if 0 <= k <= 0.9:
        bal = 22 * math.sin(2 * math.pi * k / 0.45) * (1 - k / 0.9)
    return L, yL, yR + bal


# ------------------------------------------------------------------ desenho: osso, tênis, palmilha, bacia
def osso_perna(cv, x, y_baixo, alt, esp, contorno=0.0, t=0.0):
    """Osso longo com a ponta de baixo em (x, y_baixo) e altura `alt` (largura fixa: S_OSSO)."""
    sy = alt / (BOT_L - TOP_L)
    cv.save(); cv.translate(x, y_baixo); cv.scale(S_OSSO * esp, sy); cv.translate(-CX, -BOT_L)
    cv.drawPath(OSSO, paint("#000000", 70, blur=12))
    sh = skia.GradientShader.MakeLinear([skia.Point(CX - 140, 0), skia.Point(CX + 140, 0)],
                                        [C(OSSO_B), C(OSSO_C), C(OSSO_C), C(OSSO_B)], [0.0, 0.42, 0.58, 1.0])
    cv.drawPath(OSSO, paint(OSSO_C, shader=sh))
    p = paint(OSSO_L, 170, "stroke", 2.6 / S_OSSO); p.setStrokeJoin(skia.Paint.kRound_Join)
    cv.drawPath(OSSO, p)
    if contorno > 0:
        pt = paint(AMBAR, int(255 * contorno), "stroke", 7 / S_OSSO)
        pt.setPathEffect(skia.DashPathEffect.Make([22, 14], -t * 60))
        cv.drawPath(OSSO, pt)
    cv.restore()


def tenis_frente(cv, x, y_base, a=1.0, transparente=0.0):
    """Tênis visto de frente (biqueira arredondada, cano baixo). `transparente` deixa ver a palmilha."""
    if a <= 0:
        return
    w, h = 96, 92
    p = skia.Path()
    p.moveTo(x - w, y_base - SOLA_H)
    p.cubicTo(x - w - 4, y_base - h * 0.55, x - w * 0.82, y_base - h, x - w * 0.55, y_base - h)
    p.lineTo(x + w * 0.55, y_base - h)
    p.cubicTo(x + w * 0.82, y_base - h, x + w + 4, y_base - h * 0.55, x + w, y_base - SOLA_H)
    p.close()
    al = a * (1 - 0.6 * transparente)
    cv.drawPath(p, paint(TENIS_C, int(255 * al), shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, y_base - h), skia.Point(0, y_base)], [C("#FFFFFF", int(255 * al)), C(TENIS_B, int(255 * al))])))
    cv.drawPath(p, paint(TENIS_L, int(255 * a), "stroke", 3))
    # cadarço
    for i in range(3):
        yy = y_base - h + 22 + 14 * i
        cv.drawLine(x - 24, yy, x + 24, yy + 4, paint(TENIS_L, int(200 * al), "stroke", 4))
    # sola
    r = skia.Rect(x - w - 6, y_base - SOLA_H, x + w + 6, y_base)
    cv.drawRRect(skia.RRect.MakeRectXY(r, 8, 8), paint(SOLA_C, int(255 * a)))


def palmilha(cv, x, y, larg, alt, a, brilho=0.0, tracejado=False, t=0.0):
    """Palmilha/elevação: placa dourada arredondada (y = topo)."""
    if a <= 0 or alt <= 0.5:
        return
    r = skia.Rect(x - larg / 2, y, x + larg / 2, y + alt)
    rr = skia.RRect.MakeRectXY(r, min(14, alt / 2), min(14, alt / 2))
    if brilho > 0:
        cv.drawRRect(rr, paint(OURO, int(150 * brilho * a), blur=16))
    cv.drawRRect(rr, paint(OURO, int(255 * a), shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, y), skia.Point(0, y + alt)], [C("#FFE3A0", int(255 * a)), C("#E0A22E", int(255 * a))])))
    if tracejado:
        pt = paint("#FFFFFF", int(230 * a), "stroke", 3)
        pt.setPathEffect(skia.DashPathEffect.Make([10, 7], -t * 30))
        cv.drawRRect(rr, pt)
    else:
        cv.drawRRect(rr, paint("#8A5A00", int(255 * a), "stroke", 3))


def _path_bacia():
    """Bacia de desenho (vista de frente), centrada em (0, 0) = meio entre os dois encaixes do quadril,
    que ficam em (±140, 0)."""
    asa_e = skia.Path(); asa_e.addOval(skia.Rect(-236, -170, -40, -14))
    asa_d = skia.Path(); asa_d.addOval(skia.Rect(40, -170, 236, -14))
    meio = skia.Path(); meio.addRRect(skia.RRect.MakeRectXY(skia.Rect(-70, -150, 70, 30), 40, 40))
    anel = skia.Path(); anel.addRRect(skia.RRect.MakeRectXY(skia.Rect(-170, -40, 170, 36), 36, 36))
    # encaixes do quadril: cobrem a ponta de cima de cada osso (os ossos ficam em (±140, -26) no local), para
    # o osso nunca parecer sair de baixo da bacia quando ela inclina (revisão 29/11)
    cups = []
    for xh in (-140, 140):
        c = skia.Path(); c.addOval(skia.Rect(xh - 92, -78, xh + 92, 30)); cups.append(c)
    out = asa_e
    for q in (asa_d, meio, anel, *cups):
        out = skia.Op(out, q, skia.PathOp.kUnion_PathOp) or out
    furo = skia.Path(); furo.addOval(skia.Rect(-62, -28, 62, 26))
    out = skia.Op(out, furo, skia.PathOp.kDifference_PathOp) or out
    return out


BACIA = _path_bacia()


def bacia(cv, xm, ym, ang, a=1.0):
    cv.save(); cv.translate(xm, ym); cv.rotate(ang)
    cv.drawPath(BACIA, paint("#000000", int(70 * a), blur=12))
    sh = skia.GradientShader.MakeLinear([skia.Point(0, -170), skia.Point(0, 36)],
                                        [C(OSSO_C), C(OSSO_C), C(OSSO_B)], [0.0, 0.5, 1.0])
    cv.drawPath(BACIA, paint(OSSO_C, int(255 * a), shader=sh))
    p = paint(OSSO_L, int(170 * a), "stroke", 2.6); p.setStrokeJoin(skia.Paint.kRound_Join)
    cv.drawPath(BACIA, p)
    cv.restore()


def prancheta(cv, x, y, a):
    """Prancheta de traço (o plano)."""
    if a <= 0:
        return
    cv.save(); cv.translate(x, y)
    r = skia.Rect(-46, -58, 46, 62)
    cv.drawRRect(skia.RRect.MakeRectXY(r, 10, 10), paint("#FBF6EC", int(255 * a)))
    cv.drawRRect(skia.RRect.MakeRectXY(r, 10, 10), paint(NAVY, int(255 * a), "stroke", 4))
    cv.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-22, -70, 22, -46), 6, 6), paint(OURO, int(255 * a)))
    for i in range(4):
        yy = -24 + 20 * i
        cv.drawCircle(-26, yy, 4, paint(OURO, int(255 * a)))
        cv.drawLine(-14, yy, 28 - 10 * (i % 2), yy, paint("#5E7186", int(255 * a), "stroke", 5))
    cv.restore()


# ------------------------------------------------------------------ quadro
def quadro(cv, t, T, blocos, ep):
    fundo_rapido(cv, t)
    e = estado(t, T)
    L, yL, yR = geometria(e, t, T)
    # chão
    cv.drawRect(skia.Rect(60, Y_CHAO, W - 60, Y_CHAO + 46), paint("#21455C", 255, shader=skia.GradientShader.MakeLinear(
        [skia.Point(0, Y_CHAO), skia.Point(0, Y_CHAO + 46)], [C("#2A5470"), C("#2A5470", 0)])))
    cv.drawLine(60, Y_CHAO, W - 60, Y_CHAO, paint("#6E93AE", 255, "stroke", 3))
    # apoio igual em "equilibra": brilho igual sob os dois pés
    ke = prog(t, T["equilibra"] - 0.08, T["equilibra"] + 0.25) * (1 - prog(t, T["diferenca3"] - 0.2, T["diferenca3"] + 0.1))
    if ke > 0:
        for x in (X_ESQ, X_DIR):
            yb = Y_CHAO
            cv.drawOval(skia.Rect(x - 120, yb - 12, x + 120, yb + 16), paint(OURO, int(150 * ke), blur=12))
            for dx in (-40, 40):
                y0 = yb + 22
                cv.drawLine(x + dx, y0, x + dx, y0 + 40 * ke, paint(OURO, int(255 * ke), "stroke", 6))
                cv.drawLine(x + dx, y0 + 40 * ke, x + dx - 10, y0 + 40 * ke - 12, paint(OURO, int(255 * ke), "stroke", 6))
                cv.drawLine(x + dx, y0 + 40 * ke, x + dx + 10, y0 + 40 * ke - 12, paint(OURO, int(255 * ke), "stroke", 6))
    # ossos
    ynao = prog(t, T["corrige"] - 0.1, T["corrige"] + 0.2) * (1 - prog(t, T["equilibra"] + 0.4, T["equilibra"] + 0.8))
    osso_perna(cv, X_ESQ, Y_CHAO - SOLA_H, L, 1)
    y_baixo_d = Y_CHAO - e["lift_sola"] - SOLA_H - e["lift_in"]
    osso_perna(cv, X_DIR, y_baixo_d, L - e["d"], -1, contorno=ynao, t=t)
    # sola mais alta (elevação na sola)
    if e["lift_sola"] > 0.5:
        r = skia.Rect(X_DIR - 102, Y_CHAO - e["lift_sola"], X_DIR + 102, Y_CHAO)
        bs = prog(t, T["sola"], T["sola"] + 0.3) * (1 - prog(t, T["altura"] + 0.8, T["altura"] + 1.2))
        cv.drawRRect(skia.RRect.MakeRectXY(r, 10, 10), paint(OURO, int(150 * bs), blur=14))
        cv.drawRRect(skia.RRect.MakeRectXY(r, 10, 10), paint("#3A424D"))
        cv.drawRRect(skia.RRect.MakeRectXY(r, 10, 10), paint(OURO, 255, "stroke", 4))
    # a palmilha: paira em "palmilha"; desce em "elevação"; encaixa em "compensa"; sai em "sola"
    vidro = prog(t, T["dentro"] - 0.1, T["dentro"] + 0.2) * (1 - prog(t, T["sola"] - 0.2, T["sola"]))
    kp = prog(t, T["palmilha"] - 0.1, T["palmilha"] + 0.2) * (1 - prog(t, T["diferenca"] - 0.1, T["diferenca"] + 0.2))
    if kp > 0:
        yy = 820 + 10 * math.sin(t * 4)
        palmilha(cv, X_DIR + 215, yy, 190, 36, kp, brilho=1.0)
    if t >= T["elevacao"] - 0.15 and e["tira"] < 1:
        ap = prog(t, T["elevacao"] - 0.15, T["elevacao"] + 0.05) * (1 - e["tira"])
        y_fim = Y_CHAO - SOLA_H - D_MED
        y_ini = 700.0
        y_top = lerp(y_ini, y_fim, e["desce"]) - 200 * e["tira"]
        brilho = max(prog(t, T["elevacao"], T["elevacao"] + 0.3) * (1 - e["encaixa"]), vidro)
        palmilha(cv, X_DIR, y_top, 176, D_MED, ap, brilho=brilho, tracejado=e["encaixa"] > 0.5, t=t)
    # tênis (por cima da palmilha; fica translúcido enquanto ela está DENTRO, para ela aparecer)
    tenis_frente(cv, X_ESQ, Y_CHAO)
    tenis_frente(cv, X_DIR, Y_CHAO - e["lift_sola"], transparente=max(vidro, 0.75 * e["encaixa"] * (1 - e["tira"])))
    # cota da elevação (sem número) em "altura"
    ka = prog(t, T["altura"] - 0.1, T["altura"] + 0.2) * (1 - prog(t, T["corrige"] - 0.3, T["corrige"]))
    if ka > 0 and e["lift_sola"] > 1:
        xx = X_DIR + 140
        y0, y1 = Y_CHAO - e["lift_sola"], Y_CHAO
        pc = paint(OURO, int(255 * ka), "stroke", 5)
        cv.drawLine(xx, y0, xx, y1, pc)
        cv.drawLine(xx - 16, y0, xx + 16, y0, pc); cv.drawLine(xx - 16, y1, xx + 16, y1, pc)
    # bacia
    xm, ym = (X_ESQ + X_DIR) / 2, (yL + yR) / 2 + 26
    ang = math.degrees(math.atan2(yR - yL, X_DIR - X_ESQ))
    bacia(cv, xm, ym, ang)
    # linha de nível (tracejada) e linha da bacia (âmbar quando inclinada; dourada quando nivela)
    nivel = abs(ang) < 1.2
    ylv = ym - 60
    a_lin = 1 - prog(t, T["plano"] - 0.3, T["plano"])
    ouro = (prog(t, T["compensa"] + 0.1, T["compensa"] + 0.4) * (1 - prog(t, T["diferenca3"] - 0.2, T["diferenca3"]))
            if nivel else 0.0)
    tracejada(cv, 140, ylv, 940, ylv, lerpc("#FFFFFF", OURO, ouro), 0.75 * a_lin, larg=4, fase=-t * 30)
    if not nivel:
        r = math.radians(ang)
        dx, dy = 330 * math.cos(r), 330 * math.sin(r)
        cv.drawLine(xm - dx, ylv - dy, xm + dx, ylv + dy, paint(AMBAR, int(255 * a_lin * clamp(abs(ang) / 2.5)), "stroke", 6))
    elif ouro > 0:
        cv.drawLine(140, ylv, 940, ylv, paint(OURO, int(120 * ouro * a_lin), "stroke", 14, blur=8))
    # cota do osso curto em "corrige": continua do mesmo tamanho (sem número)
    if ynao > 0:
        xx = X_DIR + 150
        y0, y1 = y_baixo_d - (L - e["d"]), y_baixo_d
        pc = paint(AMBAR, int(255 * ynao), "stroke", 5)
        cv.drawLine(xx, y0, xx, y1, pc)
        cv.drawLine(xx - 16, y0, xx + 16, y0, pc); cv.drawLine(xx - 16, y1, xx + 16, y1, pc)
    # raio do sintoma na lateral da bacia
    ks = prog(t, T["sintoma"] - 0.08, T["sintoma"] + 0.2) * (1 - prog(t, T["elevacao"] - 0.1, T["elevacao"] + 0.15))
    if ks > 0:
        cv.save(); cv.translate(xm + 290, ym - 120); s = pop(ks) * (0.9 + 0.08 * math.sin(t * 9)); cv.scale(s, s)
        ico_raio(cv, ks, t, ks)
        cv.restore()
    # setinhas de crescimento no topo dos ossos em "aumenta … crescimento"
    kc = prog(t, T["aumenta"] - 0.05, T["aumenta"] + 0.2) * (1 - prog(t, T["plano"] - 0.3, T["plano"]))
    if kc > 0:
        for x, y in ((X_ESQ - 105, yL + 150), (X_DIR + 105, yR + 150)):
            for j in range(2):
                yy = y + 30 - 26 * j - 16 * ((t * 2) % 1)
                cv.drawLine(x - 16, yy + 12, x, yy, paint(OURO, int(255 * kc), "stroke", 6))
                cv.drawLine(x, yy, x + 16, yy + 12, paint(OURO, int(255 * kc), "stroke", 6))

    # ---- rótulos (uma fila de cima, curta)
    rotulo_tempo(cv, t, R_PEQ, CX, Y_ROT[0], T["diferenca"], T["quando2"])
    rotulo_tempo(cv, t, R_COMUM, CX, Y_ROT[1], T["comum"], T["quando2"], tam=38, ouro=True)
    rotulo_tempo(cv, t, R_SINT, CX, Y_ROT[0], T["sintoma"], T["elevacao"])
    rotulo_tempo(cv, t, R_ELEV, CX, Y_ROT[0], T["elevacao"], T["dentro"])
    rotulo_tempo(cv, t, R_DENTRO, CX, Y_ROT[0], T["dentro"], T["sola"])
    rotulo_tempo(cv, t, R_SOLA, CX, Y_ROT[0], T["sola"], T["corrige"])
    rotulo_tempo(cv, t, R_NAO, CX, Y_ROT[0], T["corrige"], T["diferenca3"])
    rotulo_tempo(cv, t, R_EQUI, CX, Y_ROT[1], T["equilibra"], T["diferenca3"], tam=38, ouro=True)
    rotulo_tempo(cv, t, R_MAIOR, CX, Y_ROT[0], T["maior"], T["plano"])

    # ---- cartão do plano (véu escuro na cena + cartão creme)
    kq = prog(t, T["plano"] - 0.1, T["plano"] + 0.25)
    aq = clamp(kq * 3) * (1 - prog(t, T["manda"] - 0.45, T["manda"] - 0.15))
    if aq > 0:
        cv.drawRect(skia.Rect(0, 0, W, 1920), paint(NAVY, int(170 * aq)))
        s = pop(kq) + 0.04 * pulo(t, T["ortopedista"] + 0.2, 0.35)
        cv.save(); cv.translate(CX, 740); cv.scale(s, s)
        lw = larg_texto(R_PLANO, F_BLACK, 46)
        x0, x1 = -max(lw / 2 + 44, 300), max(lw / 2 + 44, 300)
        sombra(cv, x0, -190, x1, 160, 30, 20, 160 * aq / 255)
        rr = skia.RRect.MakeRectXY(skia.Rect(x0, -190, x1, 160), 30, 30)
        cv.drawRRect(rr, paint("#FBF6EC", int(255 * aq)))
        cv.drawRRect(rr, paint(OURO, int(255 * aq), "stroke", 6))
        prancheta(cv, -90, -60, aq)
        cv.save(); cv.translate(70, -60); cv.scale(2.6, 2.6)
        estetoscopio(cv, 0, 0, aq)
        cv.restore()
        texto(cv, R_PLANO, 0, 108, F_BLACK, 46, NAVY, int(255 * aq))
        cv.restore()

    vcta = 0.86 * prog(t, T["manda"] - 0.55, T["manda"] - 0.25)
    if vcta > 0:
        cv.drawRect(skia.Rect(0, 0, W, 1920), paint(NAVY, int(255 * vcta)))

    # ---- topo: gancho e selo
    capa_ajustada(cv, t, T["diferenca"] - 0.3, *ep["gancho"])
    selo_como_funciona(cv, prog(t, T["diferenca"] + 0.1, T["diferenca"] + 0.5) * (1 - prog(t, T["manda"] - 0.3, T["manda"])))
    interface(cv, t, T, blocos, DESTAQUE)


# ------------------------------------------------------------------ sons
def sons(T):
    ev = [(T["curta"], "tick", 0.35), (T["palmilha"], "shimmer", 0.35), (T["diferenca"], "whoosh", 0.25),
          (T["pequena"], "pop", 0.4), (T["comum"], "pop", 0.35), (T["quando2"], "whoosh", 0.25),
          (T["sintoma"], "pop", 0.45), (T["passo"], "thump", 0.3), (T["passo"] + 0.45, "thump", 0.25),
          (T["elevacao"], "whoosh", 0.3), (T["compensa"], "thump", 0.45), (T["compensa"] + 0.35, "ding", 0.4),
          (T["dentro"], "pop", 0.4), (T["sola"], "whoosh", 0.3), (T["sola"] + 0.35, "thump", 0.35),
          (T["altura"], "tick", 0.35), (T["corrige"], "pop", 0.45), (T["equilibra"], "ding", 0.45),
          (T["maior"], "whoosh", 0.3), (T["aumenta"], "shimmer", 0.3), (T["plano"], "pop", 0.5),
          (T["ortopedista"], "ding", 0.4), (T["manda"] - 0.4, "whoosh", 0.2), (T["manda"], "whoosh", 0.5)]
    return ev


def tempos_previa(T):
    return (0.0, T["palmilha"] + 0.3, T["pequena"] + 0.5, T["nada"] + 0.2, T["sintoma"] + 0.3, T["passo"] + 0.15,
            T["elevacao"] + 0.4, T["compensa"] + 0.5, T["dentro"] + 0.4, T["sola"] + 0.5, T["altura"] + 0.3,
            T["corrige"] + 0.4, T["equilibra"] + 0.4, T["maior"] + 0.4, T["crescimento"] + 0.6,
            T["plano"] + 0.5, T["manda"] - 0.3, T["manda"] + 2.0)


render = fazer_render(quadro, ANCORAS, sons, tempos_previa)
