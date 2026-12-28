# -*- coding: utf-8 -*-
"""CÂMERA LENTA - "CARONA NA BICICLETA: / OLHA O PÉ DA CRIANÇA". O passeio visto de lado; na lentidão, a perna relaxa e o pé
chega ao raio (o filme congela antes de machucar); o pé por dentro; a ferida mais funda do que parece; as três proteções."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CRIANCA, CX, PELE, VERDE, anc, boneco, brilho, chao, chip, e_inout, e_out, forma, lerp, linha, montar, osso, paint, prog, rrect, sinais, skia, texto, F_BLACK)

ANCORAS = anc("camera=câmera", "pezinho", "cansa", "relaxa", "perto", "prende", "girando", "machuca", "pele", "calcanhar", "osso", "ferida", "funda", "pronto=pronto-socorro", "evitar", "cadeirinha", "protetor", "tenis=tênis")
DESTAQUE = {"pezinho", "cansa", "relaxa", "pé", "roda", "raio", "prende", "calcanhar", "osso", "funda", "pronto-socorro", "cadeirinha", "protetor", "tênis"}


def roda(cv, x, y, r, g, a, larg=14, n=12, cor="#DCE7EF"):
    cv.drawCircle(x, y, r, paint("#0B1824", int(255 * a), "stroke", larg * 1.7)); cv.drawCircle(x, y, r - larg, paint("#A9BCCF", int(255 * a), "stroke", larg * .5))
    for i in range(n):
        w = g + 2 * math.pi * i / n; linha(cv, [(x, y), (x + (r - larg) * math.cos(w), y + (r - larg) * math.sin(w))], cor, max(2.5, larg * .26), a)
    cv.drawCircle(x, y, larg * 1.2, paint("#8FA6B8", int(255 * a)))


def passeio(cv, t, T, a):
    v = 1 - .8 * prog(t, T["camera"], T["camera"] + .3); chao(cv, 1190, a); g = t * 5 if v == 1 else T["camera"] * 5 + (t - T["camera"]) * 1.4; b = 4 * math.sin(g * 2)
    xa, xb, y = 300, 800, 1040; F = [((xa, y), (470, y - 10)), ((470, y - 10), (430, 830)), ((430, 830), (xa, y)), ((430, 846), (720, 820)), ((720, 820), (470, y - 10)), ((706, 770), (xb, y))]
    linha(cv, [(xa - 70, 862), (440, 862)], "#5E7186", 14, a); linha(cv, [(xa - 40, 866), (xa, y)], "#5E7186", 8, a)
    cor = dict(corpo=CRIANCA, roupa="#E8A33B", calca="#4FA0A8", cabelo="#5A4636", sapato="#F4F8FB")
    p = boneco(cv, 284, 838 + b, dict(tr=8, cb=0, b1=(62, 80), b2=(66, 84), p1=(56, 6, 84), p2=(60, 8, 84)), a, 1.12, **cor)
    roda(cv, xa, y, 145, g, a); roda(cv, xb, y, 145, g, a)
    for q in F:
        linha(cv, q, "#D9744F", 17, a)
    linha(cv, [(400, 826), (470, 826)], "#0B1824", 24, a); linha(cv, [(706, 770), (694, 728), (650, 716)], "#5E7186", 13, a); s = math.sin(g)
    boneco(cv, 440, 806 + b, dict(tr=26, cb=-14, b1=(56, 74), b2=(60, 78), p1=(62 - 14 * s, -8 - 12 * s, 84), p2=(62 + 14 * s, -8 + 12 * s, 84)), a, 1.18, roupa="#5B8DB0", cabelo="#3A2C22")
    linha(cv, [(284, 838 + b), p["joelho"], p["torn"]], "#4FA0A8", 30, a); linha(cv, [p["torn"], p["pe"]], "#F4F8FB", 22, a)
    k = prog(t, T["pezinho"] - .3, T["pezinho"]); brilho(cv, p["torn"][0] + 12, p["torn"][1], 58, a=a * k, t=t)


def raio(cv, t, T, a):
    k = e_inout(prog(t, T["relaxa"] - .2, T["perto"] + .3)); pr = prog(t, T["prende"] - .1, T["prende"] + .15); base = T["cansa"]
    g = (t - base) * .9 if t < T["prende"] else (T["prende"] - base) * .9 + .16 * e_out(prog(t, T["prende"], T["prende"] + .8)); cx, cy = 720, 850
    roda(cv, cx, cy, 330, g, a, 30, 14); jx, jy = lerp(150, 250, k), 480; tx, ty = lerp(170, 452, k), lerp(900, 850, k)
    linha(cv, [(60, 440), (jx, jy)], "#4FA0A8", 118, a); linha(cv, [(jx, jy), (tx, ty)], "#4FA0A8", 96, a); m = .84; linha(cv, [(lerp(jx, tx, m), lerp(jy, ty, m)), (tx, ty)], PELE, 74, a)
    linha(cv, [(tx - 18, ty + 34), (tx + 128, ty + lerp(40, 14, k))], "#F4F8FB", 62, a); linha(cv, [(tx - 26, ty + 68), (tx + 136, ty + lerp(72, 46, k))], "#E8A33B", 12, a)
    if pr > 0:
        brilho(cv, tx + 70, ty + 24, 92, a=a * pr, t=t)
    chip(cv, "A PERNA RELAXA", 320, 1120, a * prog(t, T["relaxa"], T["relaxa"] + .3) * (1 - prog(t, T["prende"] - .3, T["prende"])), 44); q = prog(t, T["girando"] - .2, T["girando"] + .1)
    if q > 0:
        p = skia.Path(); p.addArc(skia.Rect(cx - 260, cy - 260, cx + 260, cy + 260), -80, 100 * q); cv.drawPath(p, paint(AMBAR, int(255 * a), "stroke", 14)); chip(cv, "A RODA CONTINUA", 660, 1230, a * q, 42)


def dentro(cv, t, T, a):
    forma(cv, [(400, 400), (580, 400), (590, 640), (640, 790), (800, 880), (910, 960), (916, 1030), (840, 1060), (420, 1062), (352, 1010), (350, 900), (396, 780), (404, 620)], PELE, a)
    osso(cv, 520, 420, 500, 830, 66, a, 1.1, 1.6); osso(cv, 442, 430, 440, 850, 26, a, 1.0, 1.6)
    forma(cv, [(440, 850), (560, 846), (590, 900), (520, 926), (440, 906)], "#F7EEDD", a, "#8C7656"); forma(cv, [(376, 950), (430, 914), (560, 930), (590, 980), (520, 1020), (400, 1028)], "#F7EEDD", a, "#8C7656"); osso(cv, 596, 922, 850, 1002, 42, a, 1.5, 1.2)
    for ch, x, y, s, lx, ly in (("pele", 398, 760, "PELE", 210, 700), ("calcanhar", 412, 986, "CALCANHAR", 215, 1150), ("osso", 500, 800, "OSSO", 780, 700)):
        q = prog(t, T[ch] - .15, T[ch] + .15); brilho(cv, x, y, 52, a=a * q, t=t); chip(cv, s, lx, ly, a * q, 44, lmax=330)


def funda(cv, t, T, a):
    k = e_inout(prog(t, T["funda"] - .5, T["funda"] + .2)); y = 640
    for h0, h1, c in ((0, 70, "#E3C4A4"), (70, 240, "#F1D79A"), (240, 400, "#C8615A"), (400, 520, "#F7EEDD")):
        cv.drawRect(skia.Rect(110, y + h0, 970, y + h1), paint(c, int(255 * a)))
    d = lerp(50, 330, k); l = lerp(40, 210, k); forma(cv, [(500, y + 2), (580, y + 2), (582, y + 40), (CX + l, y + d * .5 + 20), (CX + l * .7, y + d * .9), (CX, y + d), (CX - l * .7, y + d * .9), (CX - l, y + d * .5 + 20), (498, y + 40)], "#5B2A20", a)
    chip(cv, "POR FORA", 250, 600, a, 40); chip(cv, "POR DENTRO", 270, 1060, a * k, 40); q = prog(t, T["pronto"] - .1, T["pronto"] + .2)
    if q > 0:
        cv.drawRRect(rrect(90, 372, 990, 466, 24), paint("#B4541C", int(255 * a * q))); texto(cv, "PRONTO-SOCORRO", CX, 437, F_BLACK, 54, "#FFFFFF", int(255 * a * q))


def i_cadeira(cv, a, t=0):
    linha(cv, [(-40, -88), (-34, 20), (34, 20)], "#4FA0A8", 30, a); linha(cv, [(34, 20), (42, 74), (78, 74)], VERDE, 16, a); linha(cv, [(-42, -20), (26, -20)], AMBAR, 10, a)


def i_protetor(cv, a, t=0):
    roda(cv, 0, 0, 84, .2, a, 9, 10); p = skia.Path(); p.addArc(skia.Rect(-76, -76, 76, 76), 90, 180); p.close(); cv.drawPath(p, paint(VERDE, int(235 * a)))


def i_tenis(cv, a, t=0):
    forma(cv, [(-84, -46), (-34, -50), (-6, -14), (54, 8), (86, 32), (82, 46), (-84, 46)], "#F4F8FB", a); linha(cv, [(-84, 52), (82, 52)], VERDE, 15, a)
    for i in range(3):
        linha(cv, [(-24 + i * 22, -26 + i * 13), (-38 + i * 22, -4 + i * 13)], "#4D7188", 6, a)


def evita(cv, t, T, a):
    sinais(cv, t, T, a, [("cadeirinha", i_cadeira, "APOIO PARA OS PÉS"), ("protetor", i_protetor, "PROTETOR NA RODA"), ("tenis", i_tenis, "TÊNIS FECHADO")], borda=VERDE)


render = montar(ANCORAS, DESTAQUE, [(None, passeio), ("cansa", raio), ("machuca", dentro), ("ferida", funda), ("evitar", evita)], "camera", "CÂMERA LENTA",
                [("camera", "whoosh", .4), ("relaxa", "pop", .3), ("prende", "thump", .5), ("pele", "click", .35), ("calcanhar", "click", .35), ("osso", "click", .4), ("funda", "whoosh", .3), ("cadeirinha", "pop", .4), ("protetor", "pop", .4), ("tenis", "ding", .4)], ("camera", "machuca"))
