# -*- coding: utf-8 -*-
"""COMO FUNCIONA - "ARTROSE NO JOELHO: / EXERCÍCIO PIORA?". A pessoa parada na poltrona levanta e caminha; a dor cai UM POUCO
(o medidor nunca zera); a cartilagem acende sem mudar (não cura e não gasta); o músculo da coxa trabalha; a carga sobe aos
poucos; joelho inchado, quente e muito dolorido vai ao pronto-socorro no mesmo dia (COM-89 e página Regenerativa)."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CX, EM_PE, SENTADO, VERDE, anc, boneco, chao, chip, clamp, e_inout, e_out, forma, i_dor, i_inchado, joelho,
                     lerp, linha, mistura, montar, paint, passo, prog, rrect, seta, silhueta_joelho, sinais, texto, visto, F_BLACK)

ANCORAS = anc("parar", "contrario=contrário", "aliviar", "dor", "tarefas", "estudos", "cartilagem", "musculo=músculo", "proteger", "comece", "aumente", "inchado", "quente", "dolorido", "pronto=pronto-socorro")
DESTAQUE = {"artrose", "contrário", "aliviar", "pouco", "cartilagem", "músculo", "leve", "poucos", "inchado", "quente", "dolorido", "pronto-socorro"}


def poltrona(cv, x, y, a):
    cv.drawRRect(rrect(x - 190, y - 330, x - 96, y + 70, 40), paint("#8A5A44", int(255 * a))); cv.drawRRect(rrect(x - 180, y + 10, x + 130, y + 110, 30), paint("#A46C52", int(255 * a)))
    for d in (-150, 100):
        linha(cv, [(x + d, y + 110), (x + d, y + 172)], "#5B3A2B", 20, a)


def parado(cv, t, T, a):
    chao(cv, 1190, a); poltrona(cv, 350, 1010, a); boneco(cv, 350, 990, SENTADO, a, 1.45, cabelo="#C9CED3", coque=True, roupa="#8A7BA8")
    joelho(cv, 770, 800, 1.0, a, prog(t, .2, .8) * .8)


def anda(cv, t, T, a):
    k = e_inout(prog(t, T["contrario"] - .1, T["contrario"] + .5)); chao(cv, 1190, a, 90, 650)
    boneco(cv, lerp(300, 380, k), 860, mistura(EM_PE, passo(t, 5.5), k), a, 1.5, cabelo="#C9CED3", coque=True, roupa="#8A7BA8")
    n = lerp(.82, .70, e_inout(prog(t, T["aliviar"], T["dor"] + .4))); m = prog(t, T["aliviar"] - .3, T["aliviar"])
    cv.drawRRect(rrect(770, 480, 850, 900, 30), paint("#0B1824", int(230 * a * m))); cv.drawRRect(rrect(780, 890 - 400 * n, 840, 890, 24), paint(AMBAR, int(255 * a * m)))
    chip(cv, "DOR", 810, 452, a * m, 44); seta(cv, 905, 520, 905, 640, prog(t, T["dor"] - .1, T["dor"] + .4), a, VERDE)
    q = prog(t, T["tarefas"] - .1, T["tarefas"] + .3)
    if q > 0:
        for i in range(4):
            cv.drawRect(rrect(700 + i * 62, 1190 - 34 * (i + 1), 948, 1190 - 34 * i, 0).rect(), paint(("#5E7F96", "#6E90A8")[i % 2], int(255 * a * q)))
        chip(cv, "TAREFAS DO DIA", 790, 1036 - 6, a * q, 36, lmax=380)


def cart(cv, t, T, a):
    m = e_out(prog(t, T["musculo"] - .2, T["musculo"] + .4)); joelho(cv, CX, 850, 1.45, a, prog(t, T["cartilagem"] - .4, T["cartilagem"]) * (1 - .8 * m), 236)
    if m > 0:
        c = 8 * math.sin(t * 5)
        for s, w in ((-1, 1), (1, 1)):
            forma(cv, [(CX + s * 20, 400), (CX + s * (118 + c), 470), (CX + s * (142 + c), 590), (CX + s * 96, 710), (CX + s * 40, 742), (CX + s * 26, 600)], "#C8615A", a * m * .92, "#8E3E3A")
        forma(cv, [(CX - 34, 740), (CX + 34, 740), (CX + 40, 800), (CX, 830), (CX - 40, 800)], "#F7EEDD", a * m, "#8C7656"); chip(cv, "MÚSCULO DA COXA", CX, 470, a * m, 46)
    else:
        k = prog(t, T["cartilagem"], T["cartilagem"] + .3); chip(cv, "CARTILAGEM", 800, 700, a * k, 44, lmax=320)


def carga(cv, t, T, a):
    chao(cv, 1190, a)
    for i in range(4):
        k = e_out(prog(t, T["comece"] - .1 + (0 if i == 0 else T["aumente"] - T["comece"] + (i - 1) * .28), T["comece"] + .3 + (0 if i == 0 else T["aumente"] - T["comece"] + (i - 1) * .28)))
        h = (120, 210, 300, 390)[i] * k; x = 210 + i * 220
        if k > 0:
            cv.drawRRect(rrect(x - 82, 1184 - h, x + 82, 1184, 18), paint(("#5FD08A", "#6FD3B0", "#6FD3F2", "#F5C04A")[i], int(255 * a)))
    chip(cv, "COMECE LEVE", 212, 1036, a * prog(t, T["comece"], T["comece"] + .3), 33); chip(cv, "AOS POUCOS", 700, 660, a * prog(t, T["aumente"] + .4, T["aumente"] + .7), 46)


def i_joelho_quente(cv, a, t=0):
    """Joelho avermelhado com ondas de calor: o termômetro lia como febre, e este alerta vale mesmo sem febre."""
    cv.save(); cv.scale(.5, .5); silhueta_joelho(cv, 0, 0, .62, a, .5, "#E8837A"); cv.restore()
    for s in (-1, 1):
        for k in (0, 1):
            f = t * 5 + k * 1.7
            linha(cv, [(s * (76 + 26 * k) + 7 * math.sin(j * .9 + f), 46 - 11 * j) for j in range(10)], "#FF8A45", 7, a * (1 - .25 * k))


def alerta(cv, t, T, a):
    sinais(cv, t, T, a, [("inchado", i_inchado, "INCHADO"), ("quente", i_joelho_quente, "QUENTE"), ("dolorido", i_dor, "MUITO DOLORIDO")], "PRONTO-SOCORRO NO MESMO DIA", "pronto")


render = montar(ANCORAS, DESTAQUE, [(None, parado), ("contrario", anda), ("estudos", cart), ("comece", carga), ("inchado", alerta)], "contrario", "COMO FUNCIONA",
                [("contrario", "whoosh", .35), ("dor", "ding", .3), ("cartilagem", "shimmer", .35), ("musculo", "pop", .4), ("comece", "pop", .35), ("aumente", "shimmer", .3)] + [(x, "click", .4) for x in ("inchado", "quente", "dolorido")])
