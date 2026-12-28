# -*- coding: utf-8 -*-
"""COMO FUNCIONA - "O OSSO ABRIU A PELE: / O QUE FAZER ANTES?". Primeiros socorros em ordem: ligar 192, apertar com pano limpo
sem empurrar o osso, cobrir, não mexer, nada pela boca; no hospital, antibiótico e limpeza; o furinho também é urgência.
Sem sangue, sem osso para fora: a ferida é uma marca âmbar."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CX, F_BLACK, MARFIM, PELE, VERDE, anc, brilho, cartao, chao, chip, e_inout, e_out, forma, lerp, linha, mao, montar, osso, paint, prog, rrect, seta, skia, texto, visto, xis)

ANCORAS = anc("abriu", "fazer", "samu", "pano", "empurrar", "cubra", "dentro", "endireitar", "comer", "hospital", "antibiotico=antibiótico", "limpeza", "furinho", "urgencia=urgência")
DESTAQUE = {"pele", "socorro", "samu", "um", "nove", "dois", "pano", "limpo", "cubra", "não", "nada", "antibiótico", "cedo", "limpeza", "furinho", "urgência"}


def perna(cv, a, t, y=860, ferida=1.0, r=40, ossos=True, luz=True):
    """Perna deitada, de lado: joelho à esquerda, pé à direita."""
    chao(cv, y + 150, a); linha(cv, [(130, y - 26), (300, y - 10)], "#3C5A72", 214, a)
    forma(cv, [(240, y - 104), (440, y - 88), (640, y - 62), (800, y - 54), (858, y - 170), (900, y - 212), (936, y - 196), (930, y - 40), (902, y + 66), (820, y + 84), (640, y + 78), (440, y + 98), (240, y + 104)], PELE, a)
    if ossos:
        osso(cv, 250, y + 4, 548, y - 8, 46, a, 1.7, 1.0); osso(cv, 566, y + 18, 830, y + 14, 42, a, 1.0, 1.6)
    if ferida:
        cv.drawOval(skia.Rect(556 - r, y - 72 - r * .55, 556 + r, y - 72 + r * .55), paint("#B4541C", int(255 * a)))
        if luz:
            brilho(cv, 556, y - 72, 62, a=a * ferida, t=t)


def abre(cv, t, T, a):
    perna(cv, a, t)


def liga(cv, t, T, a):
    v = t - T["samu"]; j = 6 * math.sin(v * 40) * (1 - prog(v, .9, 1.2)) if v > .3 else 0
    cv.save(); cv.translate(CX + j, 800); cv.drawRRect(rrect(-205, -380, 205, 380, 52), paint("#0B1824", int(255 * a))); cv.drawRRect(rrect(-205, -380, 205, 380, 52), paint("#8FA6B8", int(255 * a), "stroke", 7))
    cv.drawRRect(rrect(-178, -330, 178, 330, 26), paint("#1B4258", int(255 * a))); texto(cv, "SAMU", 0, -190, F_BLACK, 74, "#FFFFFF", int(255 * a)); texto(cv, "192", 0, 10, F_BLACK, 170, "#F5C04A", int(255 * a))
    cv.drawCircle(0, 200, 74, paint(VERDE, int(255 * a))); p = skia.Path(); p.addArc(skia.Rect(-34, 172, 34, 240), 200, 140); cv.drawPath(p, paint("#0B1824", int(255 * a), "stroke", 17)); cv.restore()


def pano(cv, t, T, a):
    k = e_out(prog(t, T["pano"] - .3, T["pano"] + .15)); perna(cv, a, t, 900, 1 - k, 44); y = lerp(600, 800, k)
    cv.drawRRect(rrect(448, y - 34, 664, y + 30, 18), paint("#F4F8FB", int(255 * a))); linha(cv, [(470, y - 6), (640, y - 6)], "#C9D6E2", 5, a)
    cv.save(); cv.translate(556, y - 90); cv.rotate(180); mao(cv, 0, -26, .92, a); cv.restore(); linha(cv, [(556, y - 160), (610, 400)], "#4FA0A8", 96, a)
    chip(cv, "PANO LIMPO", 250, 620, a * k, 44, lmax=330); q = prog(t, T["empurrar"] - .1, T["empurrar"] + .2); chip(cv, "SEM EMPURRAR O OSSO", 560, 1150, a * q, 44)


def cobre(cv, t, T, a):
    k = e_out(prog(t, T["cubra"] - .2, T["cubra"] + .3)); perna(cv, a, t, 860, 1 - k, 44)
    for i in range(5):
        x = 462 + i * 48; linha(cv, [(x, 780), (x + 20, 950)], "#F4F8FB", 46, a * prog(k, i * .15, i * .15 + .3)); linha(cv, [(x + 24, 782), (x + 42, 948)], "#C9D6E2", 4, a * k)
    q = prog(t, T["dentro"] - .2, T["dentro"] + .1); seta(cv, 500, 480, 520, 650, q, a); xis(cv, 410, 560, 46, a * q); chip(cv, "NÃO PÔR PARA DENTRO", 330, 440, a * q, 32, lmax=430)
    q = prog(t, T["endireitar"] - .2, T["endireitar"] + .1); p = skia.Path(); p.addArc(skia.Rect(740, 500, 900, 660), 200, 230 * q); cv.drawPath(p, paint("#F5C04A", int(255 * a * q), "stroke", 14)); xis(cv, 820, 580, 46, a * q); chip(cv, "NÃO ENDIREITAR", 820, 440, a * q, 32, lmax=400)


def jejum(cv, t, T, a):
    cv.drawCircle(370, 800, 170, paint("#EAF2F8", int(255 * a))); cv.drawCircle(370, 800, 112, paint("#C9D6E2", int(255 * a), "stroke", 6)); linha(cv, [(160, 660), (160, 950)], "#A9BCCF", 20, a)
    for d in (-18, 0, 18):
        linha(cv, [(160 + d, 640), (160 + d, 720)], "#A9BCCF", 8, a)
    p = skia.Path(); [(p.moveTo if i == 0 else p.lineTo)(*q) for i, q in enumerate(((680, 640), (890, 640), (862, 960), (708, 960)))]; p.close(); cv.drawPath(p, paint("#DCEBF3", int(150 * a)))
    p = skia.Path(); [(p.moveTo if i == 0 else p.lineTo)(*q) for i, q in enumerate(((690, 730), (880, 730), (860, 956), (710, 956)))]; p.close(); cv.drawPath(p, paint("#6FD3F2", int(220 * a)))
    k = prog(t, T["comer"], T["comer"] + .25); xis(cv, 370, 800, 84, a * k); xis(cv, 785, 820, 84, a * prog(t, T["comer"] + .35, T["comer"] + .6)); chip(cv, "NADA DE COMER OU BEBER", CX, 1110, a * k, 50)


def hosp(cv, t, T, a):
    cv.drawRRect(rrect(330, 440, 750, 760, 18), paint("#DCE7EF", int(255 * a))); cv.drawRRect(rrect(480, 640, 600, 760, 8), paint("#4D7188", int(255 * a)))
    for r in ((512, 480, 568, 612), (474, 518, 606, 574)):
        cv.drawRRect(rrect(*r, 6), paint("#D9744F", int(255 * a)))
    for x in (380, 640):
        cv.drawRRect(rrect(x, 500, x + 58, 558, 6), paint("#6FA0B8", int(255 * a)))
    for ch, x, s in (("antibiotico", 310, "ANTIBIÓTICO CEDO"), ("limpeza", 770, "LIMPEZA")):
        k = e_out(prog(t, T[ch] - .2, T[ch] + .25))
        if k <= 0:
            continue
        cartao(cv, x, 980, 420, 330, k, a)
        if ch == "limpeza":
            for i, (dx, h) in enumerate(((-70, 0), (0, 26), (70, 0), (-36, 74), (36, 74))):
                y = -96 + h + 8 * math.sin(t * 5 + i); forma(cv, [(dx, y - 26), (dx + 19, y + 12), (dx, y + 32), (dx - 19, y + 12)], "#6FD3F2", a * k)
        else:
            cv.drawRRect(rrect(-58, -130, 58, 56, 22), paint("#DCEBF3", int(235 * a * k))); cv.drawRRect(rrect(-58, -50, 58, 56, 22), paint(VERDE, int(235 * a * k))); linha(cv, [(0, 56), (0, 82)], "#EAF2F8", 9, a * k); cv.drawRRect(rrect(-26, -146, 26, -124, 6), paint("#8FA6B8", int(255 * a * k)))
        texto(cv, s, 0, 134, F_BLACK, 36, "#FFFFFF", int(255 * a * k)); cv.restore()


def furo(cv, t, T, a):
    perna(cv, a, t, 860, 1, 11); k = prog(t, T["urgencia"] - .2, T["urgencia"] + .1); chip(cv, "SÓ UM FURINHO", 556, 640, a * (1 - k), 48)
    if k > 0:
        cv.drawRRect(rrect(90, 500, 990, 600, 24), paint("#B4541C", int(255 * a * k))); texto(cv, "TAMBÉM É URGÊNCIA", CX, 569, F_BLACK, 56, "#FFFFFF", int(255 * a * k))


render = montar(ANCORAS, DESTAQUE, [(None, abre), ("samu", liga), ("pano", pano), ("cubra", cobre), ("comer", jejum), ("hospital", hosp), ("furinho", furo)], "fazer", "COMO FUNCIONA",
                [("samu", "ping", .45), ("pano", "pop", .4), ("empurrar", "click", .35), ("cubra", "whoosh", .35), ("dentro", "thump", .4), ("endireitar", "thump", .4), ("comer", "thump", .4), ("antibiotico", "pop", .35), ("limpeza", "pop", .35), ("urgencia", "ding", .4)])
