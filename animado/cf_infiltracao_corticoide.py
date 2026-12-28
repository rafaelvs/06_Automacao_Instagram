# -*- coding: utf-8 -*-
"""COMO FUNCIONA - "INFILTRAÇÃO COM / CORTICOIDE: ADIANTA?". A injeção no joelho; a inflamação baixa e o tecido não muda; duas
curvas em ESQUEMA (forma do resultado, sem valores): joelho, a diferença some aos 6 meses (Cochrane 2015); cotovelo, melhor
no começo e pior em 1 ano que a injeção sem remédio (JAMA 2013); a escolha conversada."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CIANO, CX, EM_PE, PELE, VERDE, anc, boneco, chao, chip, e_inout, e_out, joelho, lerp, linha, montar, paint, prog, rrect, silhueta_joelho, skia)

ANCORAS = anc("corticoide", "aliviar", "semanas", "porem=porém", "acalma", "refaz", "joelho", "diminui", "meses", "cotovelo2=cotovelo/2", "comeco=começo", "ano", "pior", "escolha", "caso")
DESTAQUE = {"corticoide", "aliviar", "semanas", "porém", "acalma", "não", "refaz", "diminui", "seis", "meses", "começo", "ano", "pior", "conversada"}


def seringa(cv, x, y, g, a, emb=0.0, cor="#DCEBF3"):
    cv.save(); cv.translate(x, y); cv.rotate(g); linha(cv, [(0, 0), (120, 0)], "#C9D6E2", 6, a); cv.drawRRect(rrect(116, -16, 150, 16, 6), paint("#8FA6B8", int(255 * a)))
    cv.drawRRect(rrect(146, -40, 390, 40, 12), paint("#EAF2F8", int(190 * a))); cv.drawRRect(rrect(150, -34, lerp(330, 190, emb), 34, 8), paint(cor, int(255 * a))); cv.drawRRect(rrect(146, -40, 390, 40, 12), paint("#8FA6B8", int(255 * a), "stroke", 5))
    p = lerp(330, 190, emb); linha(cv, [(p + 8, -26), (p + 8, 26)], "#22384A", 16, a); linha(cv, [(p + 12, 0), (p + 160, 0)], "#5E7186", 14, a); linha(cv, [(p + 162, -34), (p + 162, 34)], "#5E7186", 16, a); cv.restore()


def injeta(cv, t, T, a):
    silhueta_joelho(cv, 400, 800, 1.25, a, .25); joelho(cv, 400, 800, .98, a, 0, 330); seringa(cv, 545, 780, -24, a, e_inout(prog(t, .3, T["aliviar"])))
    chip(cv, "ALIVIA POR SEMANAS", 760, 1150, a * prog(t, T["semanas"] - .2, T["semanas"] + .1) * (1 - prog(t, T["porem"] - .5, T["porem"] - .2)), 42, borda=VERDE, lmax=490); chip(cv, "MAS TEM UM PORÉM", 760, 1150, a * prog(t, T["porem"] - .2, T["porem"] + .1), 42, lmax=490)


def acalma(cv, t, T, a):
    k = e_inout(prog(t, T["acalma"] - .1, T["acalma"] + .9)); cv.drawCircle(CX, 800, 250, paint("#FF7A45", int(lerp(170, 45, k) * a), blur=70)); joelho(cv, CX, 800, 1.2, a, 0, 270)
    for i in range(14):
        w = i * 2.4 + t * .5; r = 175 + 34 * math.sin(i * 1.9); cv.drawCircle(CX + r * math.cos(w), 800 + r * .8 * math.sin(w), 14, paint("#FF7A45", int(255 * a * (1 - k if i % 4 else 1 - .55 * k))))
    q = prog(t, T["refaz"] - .2, T["refaz"] + .1); chip(cv, "ACALMA A INFLAMAÇÃO", CX, 430, a * prog(t, T["acalma"], T["acalma"] + .3) * (1 - q), 48, borda=VERDE); chip(cv, "NÃO REFAZ O TECIDO", CX, 430, a * q, 50)


def grafico(cv, a, k, f_med, f_sem, titulo, fim, k_fim, t, sem="INJEÇÃO SEM REMÉDIO"):
    x0, x1, y0 = 170, 920, 1090; linha(cv, [(x0, 560), (x0, y0), (x1 + 30, y0)], "#5E7F96", 8, a); chip(cv, titulo, CX, 440, a, 46); chip(cv, "ALÍVIO", 270, 545, a, 34)
    P = lambda f: [(lerp(x0 + 8, x1, i / 60), y0 - 40 - 420 * f(i / 60)) for i in range(int(60 * k) + 2) if i <= 60]
    s, m = P(f_sem), P(f_med); linha(cv, s, "#A9BCCF", 12, a, (22, 20)); linha(cv, m, AMBAR, 18, a); cv.drawCircle(*m[-1], 20, paint(AMBAR, int(255 * a)))
    chip(cv, "CORTICOIDE", 200, 1200, a, 30, borda=AMBAR, lmax=250); chip(cv, sem, 600, 1200, a, 30, borda="#A9BCCF", lmax=430)
    q = a * k_fim
    if q > 0:
        linha(cv, [(x1, 560), (x1, y0)], CIANO, 6, q, (12, 14)); chip(cv, fim, 890, 545, q, 40, borda=CIANO, lmax=230)


def g_joelho(cv, t, T, a):
    k = e_inout(prog(t, T["joelho"] + .3, T["meses"] + .2)); grafico(cv, a, k, lambda u: .30 * min(1, u * 6) + .55 * min(1, u * 9) * math.exp(-3.6 * u) * (1 - u) ** .6, lambda u: .30 * min(1, u * 6) if u < .17 else .30, "JOELHO COM ARTROSE", "6 MESES", prog(t, T["meses"] - .3, T["meses"]), t, "SEM CORTICOIDE")


def g_cotov(cv, t, T, a):
    k = e_inout(prog(t, T["cotovelo2"] + .3, T["ano"] + .4)); grafico(cv, a, k, lambda u: .72 * min(1, u * 8) - .30 * e_inout(min(1, max(0, (u - .15) / .5))) + .14 * u, lambda u: .78 * u ** .55, "COTOVELO DE TENISTA", "1 ANO", prog(t, T["ano"] - .2, T["ano"] + .1), t)


def conversa(cv, t, T, a):
    chao(cv, 1190, a); boneco(cv, 230, 868, dict(EM_PE, b2=(30, 80 + 8 * math.sin(t * 4))), a, 1.55, roupa="#F4F8FB", calca="#3C5A72"); boneco(cv, 850, 868, dict(EM_PE, b2=(18, 60 + 8 * math.sin(t * 4 + 2))), a, 1.55, roupa="#8A7BA8", cabelo="#C9CED3", coque=True, vira=True)
    for x, y, c, r, i in ((440, 530, "#EAF2F8", -1, 0), (640, 680, "#FFE7AE", 1, 1)):
        k = e_out(prog(t, T["escolha"] + i * .5, T["escolha"] + .3 + i * .5)) * a; cv.drawRRect(rrect(x - 105, y - 56, x + 105, y + 56, 34), paint(c, int(255 * k)))
        for d in (-42, 0, 42):
            cv.drawCircle(x + d, y + 4 * math.sin(t * 6 + d), 11, paint("#48657A", int(255 * k)))
    chip(cv, "CASO A CASO", CX, 420, a * prog(t, T["caso"] - .1, T["caso"] + .2), 48)


render = montar(ANCORAS, DESTAQUE, [(None, injeta), ("acalma", acalma), ("joelho", g_joelho), ("cotovelo2", g_cotov), ("escolha", conversa)], "aliviar", "COMO FUNCIONA",
                [("semanas", "ding", .3), ("porem", "pop", .4), ("acalma", "shimmer", .3), ("refaz", "thump", .35), ("joelho", "whoosh", .3), ("meses", "click", .4), ("cotovelo2", "whoosh", .3), ("ano", "click", .4), ("pior", "thump", .35), ("caso", "pop", .35)])
