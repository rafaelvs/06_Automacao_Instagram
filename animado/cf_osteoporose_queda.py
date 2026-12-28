# -*- coding: utf-8 -*-
"""COMO FUNCIONA - "QUEDA BOBA E QUEBROU: / É OSTEOPOROSE?". O tropeço da própria altura; a trama do osso cheia e a rala (esquema,
sem raio-X); o risco quase dobrado (barras sem número); o caminho em duas metades; a densitometria."""
import math

from .cf_cameralenta_skate_punho import P1, P2
from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CX, EM_PE, F_BLACK, MARFIM, VERDE, anc, boneco, brilho, chao, chip, e_inout, e_out, lerp, linha, mistura, montar, osso, paint, prog, rel, rrect, seta, skia, visto)

ANCORAS = anc("caiu", "punho", "aviso", "osteoporose", "doi=dói", "sinal", "fratura", "dobro", "colar", "metade", "outra", "investigar", "queda", "densitometria")
DESTAQUE = {"punho", "aviso", "osteoporose", "não", "dói", "fratura", "dobro", "metade", "investigar", "evitar", "queda", "densitometria"}


def tropeca(cv, t, T, a):
    u = rel(t, [(0, .5), (.3, .5), (T["caiu"] - .3, .2), (T["caiu"] + .7, 1)]); chao(cv, 1190, a); p = mistura(EM_PE, P1, prog(u, 0, .5)) if u < .5 else mistura(P1, P2, prog(u, .5, 1))
    j = boneco(cv, lerp(400, 480, u), lerp(890, 1006, e_inout(u) ** 1.6), p, a, 1.38, roupa="#8A7BA8", cabelo="#C9CED3", coque=True); linha(cv, [(330, 1184), (420, 1184), (450, 1168)], "#D9744F", 14, a)
    k = prog(t, T["punho"] - .2, T["punho"] + .1); brilho(cv, j["mao"][0] - 8, j["mao"][1] - 16, 50, a=a * k, t=t); q = prog(t, T["aviso"] - .2, T["aviso"] + .1)
    if q > 0:
        p = skia.Path(); p.moveTo(800, 470); p.lineTo(910, 660); p.lineTo(690, 660); p.close(); pt = paint(AMBAR, int(255 * a * q)); cv.drawPath(p, pt); b = paint(AMBAR, int(255 * a * q), "stroke", 24); b.setStrokeJoin(skia.Paint.kRound_Join); cv.drawPath(p, b)
        linha(cv, [(800, 540), (800, 600)], "#0B1824", 20, a * q); cv.drawCircle(800, 638, 12, paint("#0B1824", int(255 * a * q)))


def trama(cv, x, y, r, dens, a, borda):
    cv.save(); c = skia.Path(); c.addCircle(x, y, r); cv.clipPath(c, skia.ClipOp.kIntersect, True); cv.drawCircle(x, y, r, paint("#7A4A3A", int(255 * a))); L = 74
    P = lambda i, j: (x - r - 20 + i * L + 22 * math.sin(i * 3.1 + j * 1.7), y - r - 20 + j * L + 22 * math.cos(i * 1.3 + j * 2.9))
    for i in range(8):
        for j in range(8):
            h = (i * 7 + j * 13) % 10
            for q, z in ((P(i + 1, j), h), (P(i, j + 1), (h + 4) % 10)):
                if dens > .7 or z < 7:
                    linha(cv, [P(i, j), q], MARFIM, lerp(8, 27, dens), a)
    cv.restore(); cv.drawCircle(x, y, r, paint(borda, int(255 * a), "stroke", 12))


def dentro(cv, t, T, a):
    trama(cv, 295, 780, 205, 1.0, a, VERDE); trama(cv, 785, 780, 205, .1, a, AMBAR); chip(cv, "OSSO NORMAL", 295, 1080, a, 42, borda=VERDE, lmax=400); chip(cv, "OSTEOPOROSE", 785, 1080, a, 42, lmax=400)
    chip(cv, "NÃO DÓI", CX, 470, a * prog(t, T["doi"] - .2, T["doi"] + .1), 56)


def risco(cv, t, T, a):
    y = 1080; chao(cv, y + 6, a, 200, 880); k = e_out(prog(t, T["fratura"] + .2, T["fratura"] + .7)); q = e_out(prog(t, T["dobro"] - .3, T["dobro"] + .3))
    cv.drawRRect(rrect(260, y - 230 * k, 460, y, 20), paint("#6FD3F2", int(255 * a))); cv.drawRRect(rrect(620, y - 432 * q, 820, y, 20), paint(AMBAR, int(255 * a)))
    chip(cv, "NUNCA QUEBROU", 330, y + 84, a, 36, lmax=360); chip(cv, "JÁ QUEBROU", 740, y + 84, a, 36, lmax=360); chip(cv, "RISCO DE QUEBRAR DE NOVO", CX, 500, a * q, 46)


def caminho(cv, t, T, a):
    y = 800; linha(cv, [(150, y), (930, y)], "#2C4B5F", 40, a); k = e_inout(prog(t, T["colar"] - .1, T["metade"] + .2)); m = e_inout(prog(t, T["outra"], T["queda"] + .1)); linha(cv, [(150, y), (lerp(150, 540, k), y)], VERDE, 40, a)
    if m > 0:
        linha(cv, [(540, y), (lerp(540, 930, m), y)], AMBAR, 40, a)
    osso(cv, 345, 480, 345, 700, 62, a, 1.5, 1.5); cv.drawRRect(rrect(300, 566, 390, 606, 18), paint("#F5C04A", int(255 * a * k))); chip(cv, "COLAR O OSSO", 335, 920, a * k, 40, lmax=400)
    q = prog(t, T["investigar"] - .2, T["investigar"] + .1) * a; cv.drawCircle(720, 570, 66, paint("#CFE7F2", int(255 * q))); cv.drawCircle(720, 570, 66, paint("#EAF2F8", int(255 * q), "stroke", 15)); linha(cv, [(770, 622), (820, 676)], AMBAR, 26, q)
    chip(cv, "SABER POR QUÊ", 750, 920, q, 40, lmax=400); chip(cv, "EVITAR A PRÓXIMA QUEDA", CX, 1080, a * prog(t, T["queda"] - .2, T["queda"] + .1), 48, borda=VERDE)


def densito(cv, t, T, a):
    cv.drawRRect(rrect(130, 860, 950, 916, 24), paint("#DCE7EF", int(255 * a)))
    for x in (240, 800):
        cv.drawRRect(rrect(x, 916, x + 60, 1100, 8), paint("#8FA6B8", int(255 * a)))
    linha(cv, [(330, 822), (560, 822)], "#8A7BA8", 72, a); linha(cv, [(560, 830), (870, 830)], "#3C5A72", 56, a); cv.drawCircle(244, 812, 44, paint("#E3C4A4", int(255 * a))); cv.drawCircle(214, 800, 34, paint("#C9CED3", int(255 * a)))
    x = 560 + 230 * math.sin((t - T["densitometria"]) * 1.6); p = skia.Path(); p.moveTo(x - 20, 630); p.lineTo(x + 20, 630); p.lineTo(x + 62, 860); p.lineTo(x - 62, 860); p.close(); cv.drawPath(p, paint("#6FD3F2", int(90 * a)))
    cv.drawRRect(rrect(x - 90, 560, x + 90, 634, 20), paint("#4D7188", int(255 * a))); linha(cv, [(150, 596), (930, 596)], "#8FA6B8", 12, a); cv.drawRRect(rrect(x - 90, 560, x + 90, 634, 20), paint("#6FA0B8", int(255 * a)))
    chip(cv, "DENSITOMETRIA", CX, 480, a * prog(t, T["densitometria"] - .1, T["densitometria"] + .2), 54)


render = montar(ANCORAS, DESTAQUE, [(None, tropeca), ("osteoporose", dentro), ("fratura", risco), ("colar", caminho), ("densitometria", densito)], "punho", "COMO FUNCIONA",
                [("caiu", "whoosh", .4), ("punho", "thump", .4), ("aviso", "ding", .4), ("doi", "pop", .35), ("dobro", "ping", .4), ("metade", "pop", .35), ("investigar", "pop", .35), ("queda", "shimmer", .35), ("densitometria", "ping", .35)])
