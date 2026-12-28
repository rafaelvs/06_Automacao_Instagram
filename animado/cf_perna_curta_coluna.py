# -*- coding: utf-8 -*-
"""COMO FUNCIONA - "UMA PERNA MAIS CURTA / ENTORTA A COLUNA?". Corpo de costas, em esquema: a bacia desce do lado curto e a
coluna compensa; sentado ou com calço a curva some; na escoliose a curva fica e as vértebras giram; o exame mede as pernas
e a bacia. Sem ângulo, sem medida e sem exame de paciente."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CIANO, CRIANCA, CX, MARFIM, MARFIM_L, VERDE, anc, boneco, chao, chip, e_inout, e_out, forma, lerp, linha, montar, osso, paint, passo, prog, rrect, seta, skia, W)

ANCORAS = anc("perna", "entorta", "bacia", "curva", "sentado", "calco=calço", "sumir", "escoliose", "continua", "giram", "mede", "pernas", "olha", "diferenca=diferença", "crianca=criança", "baixa", "avaliacao=avaliação")
DESTAQUE = {"curta", "bacia", "desce", "coluna", "curva", "sentado", "calço", "sumir", "escoliose", "continua", "giram", "mede", "diferença", "avaliação"}


def corpo(cv, x, y, esc, a, curto=0.0, curva=0.0, gira=0.0, calco=0.0, sentado=False, luz_b=0.0):
    """De costas; y = chão. curto 0-1: a perna da direita é mais curta. curva 0-1: curva da coluna; gira 0-1: rotação das vértebras."""
    cv.save(); cv.translate(x, y); cv.scale(esc, esc); d = 46 * curto * (1 - calco); L = 330; qy = -L - (0 if not sentado else -150); g = math.degrees(math.atan2(d, 120)) if not sentado else 0
    sil = "#2C5168"
    if sentado:
        cv.drawRRect(rrect(-170, qy + 62, 170, 0, 18), paint("#8A5A44", int(255 * a)))
        for s in (-1, 1):
            linha(cv, [(s * 58, qy + 20), (s * 66, qy + 44)], sil, 92, a)
    else:
        for s in (-1, 1):
            e = d if s > 0 else 0; k = 46 * curto * calco if s > 0 else 0; linha(cv, [(s * 58, qy + e), (s * 60, -34 - k)], sil, 88, a)
            osso(cv, s * 58, qy + e + 14, s * 60, qy + e + 156, 30, a, 1.6, 1.7); osso(cv, s * 60, qy + e + 164, s * 60, -34 - k, 27, a, 1.7, 1.3); cv.drawOval(skia.Rect(s * 62 - 40, -30 - k, s * 62 + 40, -k), paint("#F7EEDD", int(255 * a)))
        if calco > 0 and curto > 0:
            cv.drawRRect(rrect(14, -46 * curto * calco, 112, 0, 8), paint(VERDE, int(255 * a)))
    by = qy + d / 2; P = []
    for i in range(13):
        u = i / 12; P.append((curva * 44 * math.sin(u * math.pi) + math.sin(math.radians(g)) * 0, by - 44 - u * 330))
    linha(cv, [P[0], P[4], P[8], (P[12][0], P[12][1])], sil, 190, a); linha(cv, [(-110, P[10][1] + 6), (110, P[10][1] + 6)], sil, 74, a)
    for s in (-1, 1):
        linha(cv, [(s * 128, P[10][1] + 10), (s * 158, P[4][1]), (s * 150, P[0][1] + 40)], sil, 42, a)
    linha(cv, [P[12], (P[12][0], P[12][1] - 46)], sil, 60, a); cv.drawCircle(P[12][0], P[12][1] - 96, 66, paint(sil, int(255 * a)))
    cv.save(); cv.translate(0, by); cv.rotate(g)
    if luz_b > 0:
        linha(cv, [(-150, -10), (150, -10)], AMBAR, 8, a * luz_b, (18, 14))
    for s in (-1, 1):
        forma(cv, [(s * 12, -30), (s * 60, -62), (s * 104, -44), (s * 96, 0), (s * 62, 26), (s * 40, 52), (s * 14, 44), (s * 26, 6)], MARFIM, a, MARFIM_L)
    cv.restore()
    for i, (px, py) in enumerate(P):
        dx = (P[min(i + 1, 12)][0] - P[max(i - 1, 0)][0]); r = math.degrees(math.atan2(dx, 55)); m = math.sin(i / 12 * math.pi) * gira
        cv.save(); cv.translate(px, py); cv.rotate(r); w = lerp(25, 17, i / 12); cv.drawRRect(rrect(-w, -10, w, 10, 5), paint(MARFIM, int(255 * a))); cv.drawRRect(rrect(-w, -10, w, 10, 5), paint(MARFIM_L, int(255 * a), "stroke", 2))
        cv.drawCircle(m * w * .75, 0, 5, paint(AMBAR if gira > .1 else MARFIM_L, int(255 * a))); cv.restore()
    cv.restore()


def pe(cv, t, T, a):
    k = e_inout(prog(t, T["bacia"] - .2, T["bacia"] + .5)); c = e_inout(prog(t, T["curva"] - .4, T["curva"] + .3)); b = 0 if t > T["bacia"] - .2 else 1; f = max(k, b); g = max(c, b)
    chao(cv, 1190, a); corpo(cv, CX, 1186, .98, a, f, g, luz_b=prog(t, T["bacia"], T["bacia"] + .3)); q = prog(t, T["bacia"] - .1, T["bacia"] + .2); chip(cv, "BACIA DESCE", 850, 900, a * q, 38, lmax=300); chip(cv, "COLUNA COMPENSA", 245, 640, a * prog(t, T["curva"] - .2, T["curva"] + .1), 34, lmax=330)


def some(cv, t, T, a):
    chao(cv, 1190, a); k = e_inout(prog(t, T["calco"] - .1, T["calco"] + .5)); corpo(cv, 285, 1186, .82, a, 1, 1 - e_inout(prog(t, T["sentado"], T["sentado"] + .5)), sentado=True)
    corpo(cv, 790, 1186, .82, a, 1, 1 - k, calco=k); chip(cv, "SENTADO", 285, 440, a, 42); chip(cv, "COM CALÇO", 790, 440, a * prog(t, T["calco"] - .2, T["calco"] + .1), 42, borda=VERDE); chip(cv, "A CURVA SOME", CX, 1236, a * prog(t, T["sumir"] - .3, T["sumir"]), 44, borda=VERDE)


def esco(cv, t, T, a):
    chao(cv, 1190, a); r = e_inout(prog(t, T["giram"] - .3, T["giram"] + .3)); corpo(cv, 360, 1186, .98, a, 0, 1, .15 + .85 * r); q = prog(t, T["giram"] - .3, T["giram"])
    x, y = 800, 780; cv.drawCircle(x, y, 170, paint("#12293A", int(255 * a))); cv.drawCircle(x, y, 170, paint(AMBAR, int(255 * a), "stroke", 6)); cv.save(); cv.translate(x, y); cv.rotate(-24 * r)
    cv.drawOval(skia.Rect(-66, -86, 66, 16), paint(MARFIM, int(255 * a))); cv.drawOval(skia.Rect(-66, -86, 66, 16), paint(MARFIM_L, int(255 * a), "stroke", 4)); linha(cv, [(-42, 14), (0, 58), (42, 14)], MARFIM, 20, a); linha(cv, [(0, 58), (0, 112)], MARFIM, 20, a)
    for s in (-1, 1):
        linha(cv, [(s * 36, 24), (s * 104, 36)], MARFIM, 18, a)
    cv.restore(); chip(cv, "ESCOLIOSE", 800, 510, a, 48); chip(cv, "AS VÉRTEBRAS GIRAM", 790, 1040, a * q, 36, lmax=400); chip(cv, "A CURVA CONTINUA", 790, 1130, a * prog(t, T["continua"] - .2, T["continua"] + .1), 36, lmax=400)


def mede(cv, t, T, a):
    chao(cv, 1190, a); corpo(cv, 420, 1186, .98, a, .6, .6, luz_b=prog(t, T["olha"] - .1, T["olha"] + .2)); k = e_out(prog(t, T["pernas"] - .4, T["pernas"] + .2)); y0, y1 = 866, 1180
    cv.drawRRect(rrect(640, y0, 700, lerp(y0, y1, k), 8), paint("#F5C04A", int(255 * a * min(1, k * 4))))
    for i in range(12):
        y = y0 + 14 + i * 26
        if y < lerp(y0, y1, k):
            linha(cv, [(644, y), (672 if i % 2 else 684, y)], "#0B1824", 5, a)
    chip(cv, "AS PERNAS", 870, 1040, a * k, 42, lmax=280); chip(cv, "A BACIA", 870, 860, a * prog(t, T["olha"] - .1, T["olha"] + .2), 42, lmax=280); chip(cv, "DIFERENÇA PEQUENA É COMUM", CX, 1244, a * prog(t, T["diferenca"] - .1, T["diferenca"] + .2), 46, borda=VERDE)


def crianca(cv, t, T, a):
    chao(cv, 1190, a, 90, 600); p = passo(t, 4.6, .8); p["tr"] = 4 + 7 * math.sin(t * 4.6); boneco(cv, 320, 946 + 14 * math.sin(t * 4.6), p, a, 1.85, CRIANCA, roupa="#E8A33B", calca="#4FA0A8", cabelo="#5A4636")
    corpo(cv, 790, 1186, .82, a, 1, .8, luz_b=prog(t, T["baixa"] - .2, T["baixa"] + .1)); chip(cv, "MANCANDO", 320, 440, a, 42); chip(cv, "BACIA MAIS BAIXA", 790, 440, a * prog(t, T["baixa"] - .3, T["baixa"]), 38, lmax=400); chip(cv, "AVALIAÇÃO", CX, 1250, a * prog(t, T["avaliacao"] - .1, T["avaliacao"] + .2), 50)


render = montar(ANCORAS, DESTAQUE, [(None, pe), ("sentado", some), ("escoliose", esco), ("mede", mede), ("crianca", crianca)], "bacia", "COMO FUNCIONA",
                [("bacia", "whoosh", .35), ("curva", "pop", .35), ("sentado", "whoosh", .3), ("calco", "click", .4), ("sumir", "ding", .35), ("escoliose", "whoosh", .3), ("giram", "ping", .4), ("pernas", "click", .35), ("olha", "click", .35), ("avaliacao", "ding", .35)])
