# -*- coding: utf-8 -*-
"""CHAMA O VAR - "PLACA NO OSSO: APITA / NO AEROPORTO?". Quatro lances: o pórtico do aeroporto, a viagem, a ressonância e a
retirada do metal. O carimbo repete a resposta da fala (DEPENDE, VALIDADO, COM AVISO, NEM SEMPRE)."""
import math

from .cf_kit import *  # noqa: F401,F403
from .cf_kit import (AMBAR, CIANO, CX, EM_PE, VERDE, anc, boneco, brilho, chao, chip, e_inout, e_out, lances, lerp, linha, mistura, montar, osso, paint, passo,
                     prog, rrect, sinais, skia, visto, i_dor)

ANCORAS = anc("placa", "aeroporto", "depende", "pequena", "protese=prótese", "viajar", "validado", "avise", "ressonancia=ressonância", "muitas", "dados", "tirar", "nem", "idade", "lugar", "incomoda")
DESTAQUE = {"var", "placa", "parafuso", "depende", "prótese", "validado", "avise", "ressonância", "dados", "nem", "idade", "lugar", "incomoda"}


def placa(cv, x, y, h, a=1.0, l=34):
    cv.drawRRect(rrect(x - l / 2, y - h / 2, x + l / 2, y + h / 2, l / 2), paint("#A9BCCF", int(255 * a))); cv.drawRRect(rrect(x - l / 2, y - h / 2, x + l / 2, y + h / 2, l / 2), paint("#5E7186", int(255 * a), "stroke", 3))
    n = max(2, int(h / 48))
    for i in range(n):
        cv.drawCircle(x, y - h / 2 + h * (i + .5) / n, l * .27, paint("#5E7186", int(255 * a)))


def portico(cv, t, T, a, k):
    chao(cv, 1090, a); ap = prog(t, T["protese"] - .1, T["protese"] + .2)
    for x in (400, 700):
        cv.drawRRect(rrect(x - 30, 520, x + 30, 1088, 12), paint("#6E90A8", int(255 * a)))
    cv.drawRRect(rrect(370, 480, 730, 560, 16), paint("#4D7188", int(255 * a)))
    cv.drawCircle(CX + 10, 520, 24, paint(AMBAR if (ap and math.sin(t * 14) > 0) else (VERDE if t > T["pequena"] and not ap else "#22384A"), int(255 * a)))
    x = lerp(240, 560, e_inout(prog(t, .2, T["aeroporto"] + .3))); j = boneco(cv, x, 808, mistura(passo(t, 6), EM_PE, prog(t, T["aeroporto"], T["aeroporto"] + .4)), a, 1.32)
    m = ((j["joelho"][0] + j["torn"][0]) / 2, (j["joelho"][1] + j["torn"][1]) / 2); placa(cv, *m, 82, a, 20)
    for ch, y, h, s, ok in (("pequena", 700, 44, "PEQUENA", True), ("protese", 910, 140, "GRANDE", False)):
        q = prog(t, T[ch] - .15, T[ch] + .2) * a
        if q > 0:
            cv.drawRRect(rrect(770, y - 100, 980, y + 96, 20), paint("#0B1824", int(225 * q))); placa(cv, 875, y - 26, h, q, 26) if ok else placa(cv, 875, y - 22, 126, q, 40); chip(cv, s, 875, y + 82, q, 30, borda=VERDE if ok else AMBAR, lmax=180)


def viagem(cv, t, T, a, k):
    for x, y, r in ((230, 700, 46), (290, 690, 62), (360, 706, 44), (760, 960, 50), (830, 946, 66), (900, 962, 46)):
        cv.drawCircle(x - 20 * math.sin(t * .8), y, r, paint("#CFE0EB", int(150 * a)))
    cv.save(); cv.translate(CX, 780 + 12 * math.sin(t * 2)); cv.rotate(-12)
    cv.drawRRect(rrect(-250, -46, 250, 46, 46), paint("#F4F8FB", int(255 * a)))
    for pts, c in (([(-30, 20), (70, 20), (-60, 190), (-120, 190)], "#A9BCCF"), ([(-30, -30), (50, -30), (-40, -130), (-84, -130)], "#8FA6B8"), ([(-250, -20), (-190, -40), (-260, -140), (-300, -140)], "#D9744F")):
        p = skia.Path(); p.moveTo(*pts[0]); [p.lineTo(*q) for q in pts[1:]]; p.close(); cv.drawPath(p, paint(c, int(255 * a)))
    for i in range(6):
        cv.drawCircle(-120 + i * 52, -10, 11, paint("#4D7188", int(255 * a)))
    cv.restore(); chip(cv, "AVISE O AGENTE ANTES", CX, 1040, a * prog(t, T["avise"] - .1, T["avise"] + .2), 48)


def resson(cv, t, T, a, k):
    cv.drawCircle(700, 760, 230, paint("#DCE7EF", int(255 * a))); cv.drawCircle(700, 760, 128, paint("#0F2636", int(255 * a))); cv.drawCircle(700, 760, 128, paint("#8FA6B8", int(255 * a), "stroke", 10))
    cv.drawRRect(rrect(150, 800, 790, 846, 20), paint("#8FA6B8", int(255 * a))); cv.drawRRect(rrect(250, 846, 330, 1000, 10), paint("#6E90A8", int(255 * a)))
    linha(cv, [(330, 772), (520, 772)], "#5B8DB0", 58, a); linha(cv, [(520, 778), (740, 778)], "#3C5A72", 44, a); cv.drawCircle(262, 764, 38, paint("#E3C4A4", int(255 * a)))
    cv.save(); cv.translate(630, 776); cv.rotate(90); placa(cv, 0, 0, 96, a, 20); cv.restore()
    q = e_out(prog(t, T["dados"] - .2, T["dados"] + .2))
    if q > 0:
        cv.drawRRect(rrect(330, 880, 750, 1050, 18), paint("#F4F1EA", int(255 * a * q))); placa(cv, 390, 965, 120, a * q, 30); chip(cv, "DADOS DO IMPLANTE", 580, 980, a * q, 30, lmax=290)


def retirar(cv, t, T, a, k):
    osso(cv, 300, 480, 300, 1070, 92, a); placa(cv, 312, 790, 330, a, 44); it = (("idade", "IDADE", 600), ("lugar", "LUGAR", 780), ("incomoda", "SE INCOMODA", 960))
    for ch, s, y in it:
        q = prog(t, T[ch] - .15, T[ch] + .2); cv.drawCircle(520, y - 14, 34, paint("#0B1824", int(220 * a))); visto(cv, 520, y - 14, 34, a * q, CIANO); chip(cv, s, 760, y, a * q, 46, borda=CIANO, lmax=380)


render = montar(ANCORAS, DESTAQUE, lances([(None, "depende", "DEPENDE", portico), ("viajar", "validado", "VALIDADO", viagem), ("ressonancia", "muitas", "COM AVISO", resson), ("tirar", "nem", "NEM SEMPRE", retirar)]),
                "viajar", "CHAMA O VAR", [("depende", "thump", .5), ("protese", "ping", .4), ("viajar", "whoosh", .35), ("validado", "ding", .5), ("ressonancia", "whoosh", .35), ("muitas", "ding", .4), ("tirar", "whoosh", .35), ("nem", "thump", .45)])
