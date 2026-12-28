# -*- coding: utf-8 -*-
"""COMO FUNCIONA - "OSSO DE ADULTO / AINDA SE RENOVA?". A "pedra" vira osso vivo; duas equipes de células (uma retira, outra
põe); a conta entra x sai na juventude e com a idade; carga reforça e parado perde; a mesma obra cola a fratura e enche o
espaço do alongamento. Esquema: células sem nome técnico e sem número."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CIANO, CX, EM_PE, MARFIM, MARFIM_B, MARFIM_L, SENTADO, VERDE, anc, boneco, chao, chip, clamp, e_inout, e_out, forma, lerp, linha, montar, osso, paint,
                     passo, prog, rrect, seta, skia, H, W)

ANCORAS = anc("pedra", "vivo", "obra", "retiram", "poem=põem", "juventude", "idade", "virar", "carga", "reforcar=reforçar", "parado", "perde", "capacidade", "cola", "alongar")
DESTAQUE = {"vivo", "obra", "retiram", "velho", "põem", "novo", "juventude", "idade", "carga", "movimento", "reforçar", "parado", "perde", "cola", "alongar"}


def cel(cv, x, y, r, cor, a, t, nuc=1):
    forma(cv, [(x + (r + 5 * math.sin(t * 3 + i * 1.7)) * math.cos(i * math.pi / 4), y + (r + 5 * math.sin(t * 3 + i * 1.7)) * .86 * math.sin(i * math.pi / 4)) for i in range(8)], cor, a)
    for i in range(nuc):
        cv.drawCircle(x + (i - (nuc - 1) / 2) * r * .5, y + (r * .12 if i % 2 else -r * .1), r * .2, paint("#0B1824", int(170 * a)))


def pedra(cv, t, T, a):
    k = e_inout(prog(t, T["vivo"] - .1, T["vivo"] + .5)); osso(cv, 330, 1090, 750, 480, 170, a, 1.6, 1.6)
    if k < 1:
        osso(cv, 330, 1090, 750, 480, 170, a * (1 - k) * .72, 1.6, 1.6, "#7F8C97", "#4B565F")
        for p in ([(420, 960), (470, 900), (452, 850)], [(610, 700), (660, 640), (640, 600), (690, 560)]):
            linha(cv, p, "#4B565F", 7, a * (1 - k))
    if k > 0:
        for i in range(9):
            u = i / 8; x, y = lerp(370, 710, u), lerp(1032, 538, u); cv.drawCircle(x, y, 13 + 5 * math.sin(t * 5 + i), paint(AMBAR, int(210 * a * k)))
    q = prog(t, T["obra"] - .1, T["obra"] + .3) * a
    for x, y in ((215, 1150), (900, 1150)):
        for h0, h1, c in ((0, 34, "#E8743B"), (34, 62, "#F4F8FB"), (62, 112, "#E8743B")):
            l0, l1 = 48 - h0 * .36, 48 - h1 * .36; p = skia.Path(); p.moveTo(x - l0, y - h0); p.lineTo(x + l0, y - h0); p.lineTo(x + l1, y - h1); p.lineTo(x - l1, y - h1); p.close()
            cv.drawPath(p, paint(c, int(255 * q)))
        cv.drawRRect(rrect(x - 66, y, x + 66, y + 14, 5), paint("#E8743B", int(255 * q)))


def equipe(cv, t, T, a):
    r = e_inout(prog(t, T["retiram"] - .4, T["poem"] - .1)); p = e_inout(prog(t, T["poem"] - .1, T["juventude"] - .3)); y0 = 820; x0, x1 = 250, lerp(250, 850, r)
    cv.drawRect(skia.Rect(0, y0, W, 1200), paint(MARFIM, int(255 * a)))
    for i in range(4):
        linha(cv, [(0, y0 + 130 + i * 62), (W, y0 + 130 + i * 62)], MARFIM_B, 5, a)
    if x1 > x0 + 30:
        forma(cv, [(x0 - 40, y0 - 6), (x0 + 30, y0 + 74), ((x0 + x1) / 2, y0 + 96), (x1 - 20, y0 + 74), (x1 + 40, y0 - 6), ((x0 + x1) / 2, y0 - 12)], "#17384C", a)
    xf = lerp(x0, 860, p)
    if p > .04:
        cv.save(); cv.clipRect(skia.Rect(0, y0 - 14, xf, 1250)); forma(cv, [(x0 - 40, y0 - 2), (x0 + 30, y0 + 74), (555, y0 + 96), (830, y0 + 74), (890, y0 - 2), (555, y0 - 2)], "#F5C04A", a); cv.restore()
    linha(cv, [(0, y0), (x0 - 30, y0)], MARFIM_L, 5, a); linha(cv, [(x1 + 40, y0), (W, y0)], MARFIM_L, 5, a)
    cel(cv, x1 + 6, y0 - 18, 88, "#C77BB0", a * (1 - prog(t, T["poem"], T["poem"] + .5)), t, 3)
    for i in range(4):
        cel(cv, xf - 30 - i * 92, y0 - 52, 42, "#5FD08A", a * prog(p, i * .12, i * .12 + .1), t + i)
    chip(cv, "RETIRAM O OSSO VELHO", CX, 520, a * prog(t, T["retiram"] - .1, T["retiram"] + .2) * (1 - prog(t, T["poem"] - .3, T["poem"])), 50, borda="#C77BB0")
    chip(cv, "PÕEM OSSO NOVO", CX, 520, a * prog(t, T["poem"], T["poem"] + .3), 50, borda=VERDE)


def conta(cv, t, T, a):
    v = e_inout(prog(t, T["virar"] - .3, T["virar"] + .5)); g = e_out(prog(t, T["juventude"] - .1, T["juventude"] + .5)); y = 1050; chao(cv, y + 6, a, 220, 860)
    for x, h, c, s in ((370, lerp(430, 270, v), VERDE, "ENTRA"), (710, lerp(290, 400, v), "#C77BB0", "SAI")):
        cv.drawRRect(rrect(x - 100, y - h * g, x + 100, y, 22), paint(c, int(255 * a))); chip(cv, s, x, y + 82, a, 46, borda=c)
    j = prog(t, T["idade"] - .1, T["idade"] + .2); chip(cv, "NA JUVENTUDE", CX, 500, a * (1 - j), 54); chip(cv, "COM A IDADE", CX, 500, a * j, 54)


def carga(cv, t, T, a):
    p = e_inout(prog(t, T["parado"] - .2, T["parado"] + .4)); f = e_inout(prog(t, T["reforcar"] - .2, T["reforcar"] + .4)); m = e_inout(prog(t, T["perde"] - .1, T["perde"] + .5)); chao(cv, 1190, a, 90, 600)
    boneco(cv, 330, 850, passo(t, 6), a * (1 - p), 1.55, roupa="#4FA0A8")
    if p > 0:
        cv.drawRRect(rrect(190, 1010, 470, 1186, 20), paint("#8A5A44", int(255 * a * p))); boneco(cv, 320, 980, SENTADO, a * p, 1.5, roupa="#4FA0A8")
    l = lerp(lerp(96, 128, f), 74, m); osso(cv, 800, 480, 800, 1070, l, a, 1.35, 1.35)
    for s in (-1, 1):
        if f > 0 and m < 1:
            linha(cv, [(800 + s * l * .42, 640), (800 + s * l * .42, 930)], "#F5C04A", 15, a * f * (1 - m))
    k = (1 - p) * a; b = 10 * math.sin(t * 6); seta(cv, 800, 372, 800, 446 + b, 1, k); chip(cv, "REFORÇA", 800, 1166, k * f, 42, borda=VERDE); chip(cv, "PERDE MASSA", 800, 1166, a * m, 42)


def cola(cv, t, T, a):
    for x, ch, s, vao in ((300, "cola", "COLA A FRATURA", 26), (780, "alongar", "ALONGA UM OSSO", 150)):
        k = e_inout(prog(t, T[ch] - .3, T[ch] + .7)); g = vao if ch == "cola" else lerp(16, vao, k); c = 780
        q = prog(k, .25, 1) if ch == "alongar" else k
        forma(cv, [(x - 54 * q - 8, c - g / 2 - 16), (x + 54 * q + 8, c - g / 2 - 16), (x + (72 if ch == "cola" else 46) * q + 6, c), (x + 54 * q + 8, c + g / 2 + 16), (x - 54 * q - 8, c + g / 2 + 16), (x - (72 if ch == "cola" else 46) * q - 6, c)], "#F5C04A", a * q)
        for s0, y1 in ((-1, 470), (1, 1090)):
            cv.save(); cv.clipRect(skia.Rect(0, 0, W, c - g / 2) if s0 < 0 else skia.Rect(0, c + g / 2, W, H)); cv.translate(0, s0 * g / 2); osso(cv, x, 500, x, 1060, 104, a, 1.45, 1.45); cv.restore()
        chip(cv, s, x, 1200, a * prog(t, T[ch] - .1, T[ch] + .2), 42, lmax=430)


render = montar(ANCORAS, DESTAQUE, [(None, pedra), ("retiram", equipe), ("juventude", conta), ("carga", carga), ("capacidade", cola)], "vivo", "COMO FUNCIONA",
                [("vivo", "shimmer", .4), ("obra", "click", .4), ("retiram", "crackle", .3), ("poem", "pop", .4), ("juventude", "whoosh", .3), ("virar", "pop", .35), ("reforcar", "ding", .3), ("perde", "pop", .3), ("cola", "ping", .35), ("alongar", "shimmer", .35)])
