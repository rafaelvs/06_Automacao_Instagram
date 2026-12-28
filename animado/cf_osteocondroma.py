# -*- coding: utf-8 -*-
"""COMO FUNCIONA - "CAROÇO DURO NO OSSO: / É TUMOR?". 1) a perna da criança com o caroço perto do joelho; 2) por dentro, o
galhinho de osso com a ponta de cartilagem; 3) a criança cresce, o galhinho cresce junto e os dois param; 4) acompanhar;
5) os três alertas; 6) a mão não fecha o diagnóstico, o exame sim. Nenhuma imagem de exame."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (ADULTO, AMBAR, CART, CART_L, CRIANCA, CX, EM_PE, MARFIM, MARFIM_L, PELE, VERDE, anc, boneco, brilho, chao, chip, e_inout, e_out, forma,
                     i_dor, i_lupa, joelho, lerp, linha, mao, montar, paint, prog, rrect, seta, silhueta_joelho, sinais, skia, visto, xis)

ANCORAS = anc("tumor", "osteocondroma", "benigno", "galhinho", "ponta", "crescer", "parar", "doem", "acompanhamento", "doi=dói", "rapido=rápido", "volta", "avaliacao=avaliação", "toque", "exame")
DESTAQUE = {"caroço", "osteocondroma", "benigno", "galhinho", "cartilagem", "crescer", "parar", "dói", "rápido", "avaliação", "exame"}


def galho(cv, x, y, k, a, luz_h=0.0, luz_c=0.0):
    """Galhinho saindo do osso para a esquerda e para baixo, em (x, y); k = tamanho."""
    if k <= 0:
        return
    cv.save(); cv.translate(x, y); cv.scale(k, k)
    if luz_h > 0:
        cv.drawCircle(-70, 20, 92, paint(AMBAR, int(80 * a * luz_h), blur=30))
    forma(cv, [(16, -44), (-50, -26), (-104, 6), (-132, 42), (-104, 82), (-62, 72), (-24, 50), (16, 46)], MARFIM, a, MARFIM_L)
    forma(cv, [(-94, -8), (-128, 10), (-158, 46), (-142, 92), (-102, 104), (-84, 88), (-112, 70), (-122, 42), (-100, 14)], CART if luz_c < .5 else "#BDE6F5", a, CART_L); cv.restore()


def perna(cv, t, T, a):
    d = e_inout(prog(t, T["osteocondroma"] - .2, T["osteocondroma"] + .5)); silhueta_joelho(cv, CX, 800, 1.35, a, 0, h=330)
    forma(cv, [(CX - 132, 560), (CX - 196, 610), (CX - 200, 672), (CX - 146, 716), (CX - 110, 640)], PELE, a)
    if d < 1:
        brilho(cv, CX - 168, 645, 64, a=a * (1 - d), t=t)
    if d > 0:
        joelho(cv, CX, 800, 1.05, a * d, 0, 330); galho(cv, CX - 58, 615, .72, a * d)
    chip(cv, "BENIGNO", 820, 520, a * prog(t, T["benigno"] - .1, T["benigno"] + .2), 56, VERDE, VERDE)


def zoom(cv, t, T, a):
    forma(cv, [(640, 380), (920, 380), (900, 640), (930, 900), (1010, 1150), (620, 1250), (600, 1100), (650, 900), (662, 640)], MARFIM, a, MARFIM_L, 5)
    galho(cv, 680, 740, 2.5, a, prog(t, T["galhinho"], T["galhinho"] + .3), prog(t, T["ponta"] - .1, T["ponta"] + .2))
    chip(cv, "GALHINHO DE OSSO", 440, 520, a * prog(t, T["galhinho"] - .1, T["galhinho"] + .2), 44); chip(cv, "PONTA DE CARTILAGEM", 372, 1130, a * prog(t, T["ponta"] - .1, T["ponta"] + .2), 42, borda=CART)


def cresce(cv, t, T, a):
    k = e_inout(prog(t, T["crescer"] - .1, T["parar"] - .1)); m = {c: lerp(CRIANCA[c], ADULTO[c], k) for c in ADULTO}; chao(cv, 1190, a)
    e = 1.5; boneco(cv, 320, 1172 - (m["coxa"] + m["perna"]) * e, EM_PE, a, e, m, roupa="#4FA0A8")
    s = lerp(.62, 1.0, k); cv.save(); cv.translate(770, 1180); cv.scale(s, s); joelho(cv, 0, -330, 1.0, a, 0, 330); galho(cv, -48, -508, .95, a); cv.restore()
    p = prog(t, T["parar"] - .1, T["parar"] + .2)
    if p < 1:
        seta(cv, 540, 1120, 540, lerp(1000, 620, k), 1, a * (1 - p))
    chip(cv, "PARAM JUNTOS", CX, 420, a * p, 50)


def acomp(cv, t, T, a):
    k = prog(t, T["acompanhamento"] - .3, T["acompanhamento"])
    for i in range(3):
        x = 230 + i * 310; cv.drawRRect(rrect(x - 125, 620, x + 125, 900, 24), paint("#F4F1EA", int(255 * a))); cv.drawRRect(rrect(x - 125, 620, x + 125, 690, 24), paint("#4FA0A8", int(255 * a)))
        cv.save(); cv.translate(x + 56, 800); cv.scale(.5, .5); joelho(cv, -80, 40, .55, a, 0, 260, fibula=False); galho(cv, -108, -70, .62, a); cv.restore()
        visto(cv, x + 88, 872, 40, a * prog(k, i * .25, i * .25 + .3))
    chip(cv, "ACOMPANHAR", CX, 1040, a * k, 56, VERDE, VERDE)


def i_rapido(cv, a, t=0):
    for i, h in enumerate((36, 74, 130)):
        cv.drawRRect(rrect(-78 + i * 54, 76 - h, -38 + i * 54, 76, 8), paint(AMBAR, int(255 * a)))
    seta(cv, -70, 0, 60, -84, 1, a, "#EAF2F8", 9)


def i_adulto(cv, a, t=0):
    boneco(cv, -34, -4, EM_PE, a, .5); seta(cv, 44, 74, 44, -70, .8 + .2 * math.sin(t * 4), a, AMBAR, 12)


def alerta(cv, t, T, a):
    sinais(cv, t, T, a, [("doi", i_dor, "DÓI"), ("rapido", i_rapido, "CRESCE RÁPIDO"), ("volta", i_adulto, "CRESCE NO ADULTO")], "AVALIAÇÃO SEM DEMORA", "avaliacao")


def exame(cv, t, T, a):
    for x, f, s, ch in ((300, lambda: mao(cv, 0, 0, 1.25, a), "TOQUE", "toque"), (780, lambda: (cv.scale(1.5, 1.5), i_lupa(cv, a)), "EXAME", "exame")):
        k = e_out(prog(t, T[ch] - .3, T[ch])); cv.drawRRect(rrect(x - 205, 560, x + 205, 1080, 30), paint("#12293A", int(255 * a * k)))
        if k > 0:
            cv.save(); cv.translate(x, 770); f(); cv.restore(); chip(cv, s, x, 1030, a * k, 46); (xis if ch == "toque" else visto)(cv, x + 160, 600, 48, a * prog(t, T[ch] + .1, T[ch] + .35))


render = montar(ANCORAS, DESTAQUE, [(None, perna), ("galhinho", zoom), ("crescer", cresce), ("doem", acomp), ("doi", alerta), ("toque", exame)], "osteocondroma", "COMO FUNCIONA",
                [("benigno", "ding", .4), ("galhinho", "whoosh", .3), ("ponta", "ping", .35), ("crescer", "shimmer", .35), ("parar", "pop", .4), ("acompanhamento", "pop", .3), ("doi", "click", .4), ("rapido", "click", .4), ("volta", "click", .4), ("exame", "ding", .35)])
